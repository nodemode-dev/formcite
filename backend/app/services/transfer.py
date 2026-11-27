import importlib
import sqlite3
from pathlib import Path
from typing import Callable

from app import formats
from app.services.library import _session
from app.store import batches, db, items
from app.store.errors import Invalid

ON_DUPLICATE = ("skip", "add")
PAGE = items.MAX_LIMIT


def _optional(module: str, attr: str) -> Callable | None:
    try:
        found = importlib.import_module(module)
    except ModuleNotFoundError as exc:
        if exc.name is not None and module.startswith(exc.name):
            return None
        raise
    target = getattr(found, attr, None)
    if target is not None and not callable(target):
        target = getattr(target, attr, None)
    return target if callable(target) else None


def _normalizer() -> Callable[[dict], dict] | None:
    return _optional("app.record.normalize", "normalize")


def _finder() -> Callable[[sqlite3.Connection, dict], list[str]] | None:
    return _optional("app.services.duplicates", "find_for")


def _title(csl: dict) -> str:
    return str(csl.get("title") or "").strip()


def import_text(conn: sqlite3.Connection, text: str, format: str, *, on_duplicate: str = "skip",
                label: str | None = None) -> dict:
    if on_duplicate not in ON_DUPLICATE:
        raise Invalid(f"on_duplicate must be one of {', '.join(ON_DUPLICATE)}")
    module = formats.get(format)
    records = module.parse(text)
    if not records and text.strip():
        raise Invalid(f"no {module.NAME} records found in the text; if it is in another format, name it ({', '.join(formats.names())})")
    normalize = _normalizer()
    find_for = _finder() if on_duplicate == "skip" else None
    added: list[str] = []
    skipped: list[dict] = []
    failed: list[dict] = []
    with db.tx(conn):
        batch = batches.create(conn, module.NAME, label)
        for index, csl in enumerate(records):
            try:
                with db.tx(conn):
                    record = normalize(csl) if normalize else csl
                    matches = find_for(conn, record) if find_for else []
                    if matches:
                        skipped.append({"index": index, "title": _title(record), "duplicate_of": matches[0]})
                        continue
                    added.append(items.create(conn, record, batch_id=batch["id"])["id"])
            except Invalid as exc:
                failed.append({"index": index, "title": _title(csl) if isinstance(csl, dict) else "", "error": str(exc)})
    return {
        "batch_id": batch["id"],
        "format": module.NAME,
        "added": added,
        "skipped": skipped,
        "failed": failed,
        "duplicates_checked": find_for is not None,
    }


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except FileNotFoundError as exc:
        raise Invalid(f"no file at {path}") from exc
    except UnicodeDecodeError as exc:
        raise Invalid(f"{path.name} is not UTF-8 text") from exc
    except OSError as exc:
        raise Invalid(f"cannot read {path}: {exc.strerror or exc}") from exc


def import_file(conn: sqlite3.Connection, path: str | Path, format: str | None = None, *,
                on_duplicate: str = "skip", label: str | None = None) -> dict:
    path = Path(path).expanduser()
    text = _read(path)
    chosen = format or formats.detect(path, text)
    return import_text(conn, text, chosen, on_duplicate=on_duplicate, label=label or path.name)


def _all_ids(conn: sqlite3.Connection, **query) -> list[str]:
    ids: list[str] = []
    offset = 0
    while True:
        page = items.list_items(conn, sort="created", descending=False, limit=PAGE, offset=offset, **query)
        ids.extend(item["id"] for item in page["items"])
        offset += len(page["items"])
        if not page["items"] or offset >= page["total"]:
            return ids


def export(conn: sqlite3.Connection, ids: list[str] | None = None, format: str = "bibtex", *,
           collection_id: str | None = None, tag: str | None = None) -> str:
    module = formats.get(format)
    if ids:
        for item_id in ids:
            items.require(conn, item_id)
        chosen = list(dict.fromkeys(ids))
    else:
        chosen = _all_ids(conn, collection_id=collection_id, tag=tag)
    return module.dump([items.to_csl(item) for item in items.get_many(conn, chosen)])


def batch_trash(conn: sqlite3.Connection, batch_id: str) -> dict:
    with db.tx(conn):
        batches.get(conn, batch_id)
        ids = [r[0] for r in conn.execute("SELECT id FROM items WHERE batch_id = ? AND trashed_at IS NULL", (batch_id,))]
        for item_id in ids:
            items.trash(conn, item_id)
        batches.delete(conn, batch_id)
    return {"id": batch_id, "deleted": True, "trashed": ids}


def run_import_text(text: str, format: str, on_duplicate: str = "skip") -> dict:
    with _session() as (_, conn):
        return import_text(conn, text, format, on_duplicate=on_duplicate)


def run_import_file(path: str, format: str | None = None, on_duplicate: str = "skip") -> dict:
    with _session() as (_, conn):
        return import_file(conn, path, format, on_duplicate=on_duplicate)


def run_export(ids: list[str] | None = None, format: str = "bibtex", collection_id: str | None = None,
               tag: str | None = None) -> str:
    with _session() as (_, conn):
        return export(conn, ids, format, collection_id=collection_id, tag=tag)


def format_list() -> list[dict]:
    return formats.describe()


def batch_list() -> list[dict]:
    with _session() as (_, conn):
        return batches.list_batches(conn)


def batch_delete(batch_id: str) -> dict:
    with _session() as (_, conn):
        return batch_trash(conn, batch_id)
