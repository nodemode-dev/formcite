import re
import threading
from pathlib import Path

from app.lookup import pdf_text
from app.services import library
from app.store import attachments, files, filetext, items
from app.store.errors import Invalid, NotFound
from app.store.libraries import Library

TEXT_WAIT = 15.0
SEARCH_WAIT = 3.0
SWEEP_PAUSE = 0.005
AT_ONCE = 2
SHA256 = re.compile(r"[0-9a-f]{64}")
CHANGED = "The file has changed since it was attached, so its text is not given."
CLOSED = "FormCite could not open this file."
MISSING = "The file is not on disk now."

_guard = threading.Lock()
_slots = threading.Semaphore(AT_ONCE)
_reading: dict[tuple[Path, str], threading.Event] = {}
_sweeps: dict[Path, threading.Event] = {}
_skipped: dict[tuple[str, int, int, str], str] = {}


class StillReading(Exception):
    pass


def _mark(path: Path, sha256: str) -> tuple[str, int, int, str] | None:
    try:
        found = path.stat()
    except OSError:
        return None
    return (str(path), found.st_mtime_ns, found.st_size, sha256)


def _trouble(lib: Library, row: dict) -> str | None:
    try:
        path = files.abs_path(lib, row)
    except files.FileStoreError:
        return MISSING
    mark = _mark(path, row["sha256"])
    return MISSING if mark is None else _skipped.get(mark)


def _take_in(lib: Library, row: dict, pause: float) -> None:
    try:
        path = files.abs_path(lib, row)
    except files.FileStoreError:
        return
    sha256 = row["sha256"]
    mark = _mark(path, sha256)
    if mark is None:
        return
    try:
        if files.sha256_of(path) != sha256:
            _skipped[mark] = CHANGED
            return
        found = pdf_text.read(path, pause)
    except Invalid as exc:
        said = str(exc)
        reason = said[:1].upper() + said[1:] + "." if str(path.parent) not in said else CLOSED
        with filetext.session(lib) as conn:
            filetext.refuse(conn, sha256, reason)
        return
    except Exception:
        _skipped[mark] = CLOSED
        return
    with filetext.session(lib) as conn:
        filetext.keep(conn, sha256, found)


def _claim(lib: Library, sha256: str) -> tuple[threading.Event, bool]:
    key = (lib.root, sha256)
    with _guard:
        found = _reading.get(key)
        if found is not None:
            return found, False
        _reading[key] = threading.Event()
        return _reading[key], True


def _work(lib: Library, row: dict, done: threading.Event, pause: float) -> None:
    try:
        _take_in(lib, row, pause)
    except Exception:
        pass
    finally:
        with _guard:
            _reading.pop((lib.root, row["sha256"]), None)
        done.set()


def _asked(lib: Library, row: dict, done: threading.Event) -> None:
    with _slots:
        _work(lib, row, done, 0.0)


def _pdfs(lib: Library, conn) -> list[dict]:
    return [
        dict(r)
        for r in conn.execute(
            "SELECT a.* FROM attachments a JOIN items i ON i.id = a.item_id "
            f"WHERE i.trashed_at IS NULL AND {filetext.IS_PDF} ORDER BY a.created_at DESC, a.id"
        )
    ]


def _tally(lib: Library, found: list[dict]) -> tuple[dict, list[dict]]:
    with filetext.session(lib) as conn:
        known = filetext.states(conn)
    by_hash: dict[str, list[dict]] = {}
    for row in found:
        by_hash.setdefault(row["sha256"], []).append(row)
    count = {"total": len(by_hash), "read": 0, "unreadable": 0, "missing": 0, "waiting": 0}
    waiting = []
    for sha256, same in by_hash.items():
        if sha256 in known:
            count[known[sha256]] += 1
            continue
        troubles = [_trouble(lib, row) for row in same]
        if None in troubles:
            count["waiting"] += 1
            waiting.append(same[troubles.index(None)])
        else:
            count["missing" if all(t == MISSING for t in troubles) else "unreadable"] += 1
    return count, waiting


def _sweep(lib: Library, waiting: list[dict], done: threading.Event) -> None:
    try:
        for row in waiting:
            event, mine = _claim(lib, row["sha256"])
            if mine:
                _work(lib, row, event, SWEEP_PAUSE)
            else:
                event.wait()
    finally:
        with _guard:
            _sweeps.pop(lib.root, None)
        done.set()


def _start_sweep(lib: Library, waiting: list[dict]) -> threading.Event:
    with _guard:
        running = _sweeps.get(lib.root)
        if running is not None:
            return running
        done = _sweeps[lib.root] = threading.Event()
    threading.Thread(target=_sweep, args=(lib, waiting, done), name="formcite-filetext", daemon=True).start()
    return done


def search(q: str, limit: int, offset: int) -> dict:
    with library.session() as (lib, conn):
        found = _pdfs(lib, conn)
    count, waiting = _tally(lib, found)
    if waiting:
        _start_sweep(lib, waiting).wait(SEARCH_WAIT)
        count, _ = _tally(lib, found)
    with filetext.session(lib) as conn:
        out = filetext.search(conn, lib, q, limit, offset)
    with library.session() as (_, conn):
        known = {item["id"]: item for item in items.get_many(conn, list({h["item_id"] for h in out["hits"]}))}
    return {**out, "items": known, "files": count}


def _choose(lib: Library, item_id: str, found: list[dict], attachment_id: str | None) -> dict:
    if attachment_id:
        found = [row for row in found if row["id"] == attachment_id]
        if not found:
            raise NotFound(f"item {item_id} has no PDF attachment {attachment_id}")
    if not found:
        raise NotFound(f"item {item_id} has no PDF")
    return next((row for row in found if _trouble(lib, row) is None), found[0])


def text(item_id: str, start: int, count: int, attachment_id: str | None = None) -> dict:
    with library.session() as (lib, conn):
        items.require(conn, item_id)
        rows = attachments.for_item(conn, item_id)
    pdfs = [r for r in rows if r["mime"].lower() == "application/pdf" or r["name"].lower().endswith(".pdf")]
    row = _choose(lib, item_id, pdfs, attachment_id)
    with filetext.session(lib) as conn:
        state = filetext.get(conn, row["sha256"])
    if state is None:
        trouble = _trouble(lib, row)
        if trouble == MISSING:
            raise NotFound(MISSING)
        if trouble:
            raise Invalid(trouble)
        done, mine = _claim(lib, row["sha256"])
        if mine:
            threading.Thread(target=_asked, args=(lib, row, done), name="formcite-filetext-one", daemon=True).start()
        finished = done.wait(TEXT_WAIT)
        with filetext.session(lib) as conn:
            state = filetext.get(conn, row["sha256"])
        if state is None and not finished:
            raise StillReading("FormCite is still reading this PDF; ask again in a moment.")
        if state is None:
            raise Invalid(_trouble(lib, row) or CLOSED)
    if state["state"] == "unreadable":
        raise Invalid(state["reason"])
    with filetext.session(lib) as conn:
        found = filetext.pages(conn, row["sha256"], start, count)
    after = start + len(found)
    return {
        "item_id": item_id,
        "attachment": {"id": row["id"], "name": row["name"], "sha256": row["sha256"]},
        "pages": state["pages"],
        "truncated": bool(state["truncated"]),
        "total": state["paragraphs"],
        "from": start,
        "count": count,
        "next": after if found and after < state["paragraphs"] else None,
        "paragraphs": found,
    }


def by_file(sha256: str, limit: int) -> dict:
    wanted = sha256.strip().lower()
    if not SHA256.fullmatch(wanted):
        raise Invalid("sha256 must be the 64 hexadecimal digits of the file's SHA-256")
    with library.session() as (_, conn):
        held = conn.execute(
            "SELECT a.item_id, MIN(a.id) AS attachment_id FROM attachments a JOIN items i ON i.id = a.item_id "
            "WHERE a.sha256 = ? AND i.trashed_at IS NULL GROUP BY a.item_id ORDER BY MIN(a.created_at), a.item_id",
            (wanted,),
        ).fetchall()
        ids = {r["item_id"]: r["attachment_id"] for r in held[:limit]}
        found = {item["id"]: item for item in items.get_many(conn, list(ids))}
    return {"sha256": wanted, "total": len(held), "items": [(found[i], a) for i, a in ids.items() if i in found]}
