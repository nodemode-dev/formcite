import queue
import threading
import time
from dataclasses import dataclass, field

from app import lookup
from app.services import fulltext, library
from app.services import lookup as adding
from app.store.db import new_id
from app.store.errors import Invalid, NotFound

MOST_IDS = 50
KEEP_JOBS = 200
WAIT_SECONDS = 20.0
KINDS = ("add", "preview")
FINISHED = ("added", "existing", "found", "failed")


@dataclass
class Job:
    id: str
    kind: str
    rows: list[dict]
    on_duplicate: str = "skip"
    collection_id: str | None = None
    tags: list[str] = field(default_factory=list)
    state: str = "queued"
    created: float = field(default_factory=time.time)
    records: threading.Event = field(default_factory=threading.Event)
    done: threading.Event = field(default_factory=threading.Event)


_JOBS: dict[str, Job] = {}
_QUEUE: "queue.Queue[Job]" = queue.Queue()
_PDF_QUEUE: "queue.Queue[Job]" = queue.Queue()
_LOCK = threading.Lock()
_WORKER: list[threading.Thread] = []


def _clean_ids(identifiers: list[str]) -> list[str]:
    out: list[str] = []
    for raw in identifiers:
        text = str(raw or "").strip()
        if text and text not in out:
            out.append(text)
    if not out:
        raise Invalid("give at least one identifier")
    if len(out) > MOST_IDS:
        raise Invalid(f"give at most {MOST_IDS} identifiers in one call; send the rest in another call")
    return out


def _same_waiting(kind: str, ids: list[str], on_duplicate: str, collection_id: str | None, tags: list[str]) -> Job | None:
    for job in _JOBS.values():
        if job.kind == kind and job.state != "done" and [r["identifier"] for r in job.rows] == ids \
                and job.on_duplicate == on_duplicate and job.collection_id == collection_id and job.tags == tags:
            return job
    return None


def _ensure_worker() -> None:
    if _WORKER and all(w.is_alive() for w in _WORKER):
        return
    _WORKER[:] = [threading.Thread(target=_work, name="formcite-lookups", daemon=True),
                  threading.Thread(target=_work_pdfs, name="formcite-lookup-pdfs", daemon=True)]
    for worker in _WORKER:
        worker.start()


def _forget_old() -> None:
    done = [j for j in _JOBS.values() if j.state == "done"]
    for job in sorted(done, key=lambda j: j.created)[: max(0, len(_JOBS) - KEEP_JOBS)]:
        _JOBS.pop(job.id, None)


def submit(kind: str, identifiers: list[str], *, on_duplicate: str = "skip", collection_id: str | None = None,
           tags: list[str] | None = None) -> Job:
    if kind not in KINDS:
        raise Invalid(f"kind must be one of {', '.join(KINDS)}")
    if on_duplicate not in adding.ON_DUPLICATE:
        raise Invalid(f"on_duplicate must be one of {', '.join(adding.ON_DUPLICATE)}")
    ids = _clean_ids(identifiers)
    wanted_tags = [t.strip() for t in tags or [] if str(t).strip()]
    with _LOCK:
        held = _same_waiting(kind, ids, on_duplicate, collection_id, wanted_tags)
        if held is not None:
            return held
        _forget_old()
        job = Job(new_id(), kind, [{"identifier": i, "status": "queued"} for i in ids], on_duplicate, collection_id, wanted_tags)
        _JOBS[job.id] = job
        _ensure_worker()
    _QUEUE.put(job)
    return job


def get(job_id: str) -> Job:
    job = _JOBS.get(str(job_id or "").strip())
    if job is None:
        raise NotFound(f"lookup job {job_id}; jobs are kept until FormCite's engine restarts")
    return job


def wait(job: Job, seconds: float) -> Job:
    job.records.wait(max(0.0, min(seconds, WAIT_SECONDS)))
    return job


def ahead_of(job: Job) -> int:
    with _LOCK:
        return sum(len(j.rows) for j in _JOBS.values() if j.state != "done" and j.created < job.created)


def _prefetch(job: Job) -> None:
    arxiv_values = []
    for row in job.rows:
        try:
            key, value = lookup.identify(row["identifier"])
        except Invalid as exc:
            row.update(status="failed", error=str(exc))
            continue
        if key == "arxiv":
            arxiv_values.append(value)
    if len(arxiv_values) < 2:
        return
    module = lookup.get("arxiv")
    for value, record in module.fetch_many(arxiv_values).items():
        lookup.remember("arxiv", value, record)


def _file(job: Job, item_id: str) -> None:
    if job.collection_id:
        library.collection_add(job.collection_id, [item_id])
    if job.tags:
        library.tag_add(item_id, job.tags)


def _one(job: Job, row: dict) -> None:
    row["status"] = "working"
    try:
        if job.kind == "preview":
            out = adding.preview(row["identifier"])
            dupes = out.get("duplicates") or []
            row.update(status="found", record=out.get("record") or {}, existing=dupes[0]["id"] if dupes else None)
            return
        out = adding.add(row["identifier"], on_duplicate=job.on_duplicate, fetch_pdf=False)
        item = out["item"]
        row.update(status="added" if out.get("added") else "existing", item=item,
                   kind=(out.get("source") or {}).get("kind"))
        try:
            _file(job, item["id"])
            if job.collection_id or job.tags:
                row["item"] = library.item_show(item["id"])
        except (Invalid, NotFound) as exc:
            row["filing_error"] = str(exc)
    except (Invalid, NotFound) as exc:
        row.update(status="failed", error=str(exc))
    except Exception as exc:
        row.update(status="failed", error=f"FormCite failed inside ({type(exc).__name__})")


def _pdfs(job: Job) -> None:
    for row in job.rows:
        if row.get("status") != "added" or row.get("kind") != "arxiv":
            continue
        row["pdf"] = "attaching"
        got = fulltext.try_fetch_pdf(row["item"]["id"])
        row["pdf"] = "attached" if got.get("attached") else f"not attached: {got.get('error') or 'unknown reason'}"


def _finish(job: Job) -> None:
    job.state = "done"
    job.records.set()
    job.done.set()


def _run(job: Job) -> None:
    job.state = "running"
    try:
        _prefetch(job)
        for row in job.rows:
            if row["status"] == "queued":
                _one(job, row)
    finally:
        job.records.set()
    if job.kind == "add" and any(r["status"] == "added" and r.get("kind") == "arxiv" for r in job.rows):
        job.state = "attaching_pdfs"
        for row in job.rows:
            if row["status"] == "added" and row.get("kind") == "arxiv":
                row["pdf"] = "queued"
        _PDF_QUEUE.put(job)
        return
    _finish(job)


def _drain(source: "queue.Queue[Job]", step) -> None:
    while True:
        job = source.get()
        try:
            step(job)
        except Exception:
            _finish(job)
        finally:
            source.task_done()


def _attach(job: Job) -> None:
    try:
        _pdfs(job)
    finally:
        _finish(job)


def _work() -> None:
    _drain(_QUEUE, _run)


def _work_pdfs() -> None:
    _drain(_PDF_QUEUE, _attach)
