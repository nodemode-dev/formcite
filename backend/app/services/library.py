import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.store import attachments, collections, db, files, filetext, items, libraries, notes, relations, search, searches, tags
from app.store.errors import Invalid

NAME_SPLIT = ";"
FIELD_ALIASES = {
    "container": "container-title",
    "journal": "container-title",
    "doi": "DOI",
    "url": "URL",
    "isbn": "ISBN",
    "issn": "ISSN",
    "pmid": "PMID",
    "pmcid": "PMCID",
}
NAME_FIELDS = set(items.NAME_ROLES)

_lock = threading.RLock()
_conns: dict[Path, sqlite3.Connection] = {}


def _connection(lib: libraries.Library) -> sqlite3.Connection:
    conn = _conns.get(lib.db_path)
    if conn is None:
        conn = db.open(lib.db_path)
        _conns[lib.db_path] = conn
    return conn


@contextmanager
def _session() -> Iterator[tuple[libraries.Library, sqlite3.Connection]]:
    with _lock:
        lib = libraries.current()
        yield lib, _connection(lib)


session = _session


def close_all() -> None:
    with _lock:
        for conn in _conns.values():
            conn.close()
        _conns.clear()


def parse_name(text: str) -> dict:
    text = text.strip()
    if not text:
        raise Invalid("a name is empty")
    if "," in text:
        family, given = (part.strip() for part in text.split(",", 1))
        return {k: v for k, v in (("family", family), ("given", given)) if v}
    return {"literal": text}


def _names(value) -> list[dict]:
    if isinstance(value, str):
        value = [value]
    out = []
    for entry in value:
        if isinstance(entry, dict):
            out.append(entry)
            continue
        out.extend(parse_name(part) for part in str(entry).split(NAME_SPLIT) if part.strip())
    return out


def _year(value) -> dict:
    text = str(value).strip()
    parts = text.split("-")
    try:
        return {"date-parts": [[int(p) for p in parts if p]]}
    except ValueError:
        return {"raw": text}


def pairs_to_fields(pairs: list[str]) -> dict:
    fields: dict = {}
    for pair in pairs:
        if "=" not in pair:
            raise Invalid(f"{pair!r} is not key=value")
        key, value = pair.split("=", 1)
        key = key.strip()
        if not key:
            raise Invalid(f"{pair!r} has no key")
        if key in fields and key in NAME_FIELDS:
            existing = fields[key] if isinstance(fields[key], list) else [fields[key]]
            fields[key] = existing + [value]
        else:
            fields[key] = value
    return fields


def fields_to_csl(fields: dict, base: dict | None = None) -> dict:
    csl = dict(base or {})
    for raw_key, value in fields.items():
        key = FIELD_ALIASES.get(raw_key.lower(), raw_key)
        if key in ("year", "date", "issued"):
            key, value = "issued", (value if isinstance(value, dict) or value in (None, "") else _year(value))
        elif key in NAME_FIELDS and value not in (None, ""):
            value = _names(value)
        if value is None or value == "":
            csl.pop(key, None)
        else:
            csl[key] = value
    return csl


def _detail(conn: sqlite3.Connection, item_id: str) -> dict:
    item = items.get(conn, item_id)
    item["notes"] = notes.for_item(conn, item_id)
    item["attachments"] = attachments.for_item(conn, item_id)
    item["collections"] = collections.for_item(conn, item_id)
    item["relations"] = relations.for_item(conn, item_id)
    return item


detail = _detail


def _release_files(lib: libraries.Library, conn: sqlite3.Connection, rows: list[dict]) -> list[str]:
    removed = []
    for found in rows:
        if found.get("mode") == "link":
            continue
        sharing = [r for r in attachments.by_sha256(conn, found["sha256"]) if r["mode"] != "link"]
        if not sharing and files.remove(lib, found):
            removed.append(found["rel_path"])
    filetext.forget(lib, [h for h in {r["sha256"] for r in rows} if not attachments.by_sha256(conn, h)])
    return removed


def library_list() -> list[dict]:
    with _lock:
        return libraries.listing()


def library_create(name: str, root: str | None = None) -> dict:
    with _lock:
        lib = libraries.create(name, root)
        _connection(lib)
        return lib.as_dict()


def library_use(name: str) -> dict:
    with _lock:
        lib = libraries.use(name)
        _connection(lib)
        return lib.as_dict()


def library_current() -> dict:
    with _session() as (lib, conn):
        return {**lib.as_dict(), "counts": items.count(conn)}


def item_add(fields: dict | None = None, csl: dict | None = None) -> dict:
    with _session() as (_, conn):
        made = items.create(conn, fields_to_csl(fields or {}, csl))
        return _detail(conn, made["id"])


def item_show(item_id: str) -> dict:
    with _session() as (_, conn):
        return _detail(conn, item_id)


def item_csl(item_id: str) -> dict:
    with _session() as (_, conn):
        return items.to_csl(items.get(conn, item_id))


def item_list(**query) -> dict:
    with _session() as (_, conn):
        return items.list_items(conn, **query)


def item_edit(item_id: str, fields: dict | None = None, csl: dict | None = None) -> dict:
    with _session() as (_, conn):
        base = csl if csl is not None else items.get(conn, item_id)["csl"]
        items.update(conn, item_id, fields_to_csl(fields or {}, base))
        return _detail(conn, item_id)


def item_trash(item_id: str) -> dict:
    with _session() as (_, conn):
        return items.trash(conn, item_id)


def item_restore(item_id: str) -> dict:
    with _session() as (_, conn):
        return items.restore(conn, item_id)


def item_purge(item_id: str) -> dict:
    with _session() as (lib, conn):
        gone = items.purge(conn, item_id)
        gone["removed_files"] = _release_files(lib, conn, gone["attachments"])
        return gone


def trash_empty() -> dict:
    with _session() as (lib, conn):
        gone = items.empty_trash(conn)
        removed = []
        for entry in gone["purged"]:
            removed.extend(_release_files(lib, conn, entry["attachments"]))
        gone["removed_files"] = removed
        return gone


def attachment_add(item_id: str, path: str, mode: str = "copy", name: str | None = None) -> dict:
    with _session() as (lib, conn):
        items.require(conn, item_id)
        stored: dict | None = None
        try:
            with db.tx(conn):
                stored = files.store(lib, path, mode, name)
                made = attachments.record(conn, item_id, **stored)
        except BaseException:
            if stored is not None:
                _release_files(lib, conn, [stored])
            raise
        made["path"] = str(files.abs_path(lib, made))
        return made


def attachment_list(item_id: str) -> list[dict]:
    with _session() as (lib, conn):
        items.require(conn, item_id)
        out = []
        for found in attachments.for_item(conn, item_id):
            path = files.abs_path(lib, found)
            out.append({**found, "path": str(path), "present": path.is_file()})
        return out


def attachment_remove(attachment_id: str) -> dict:
    with _session() as (lib, conn):
        found = attachments.remove(conn, attachment_id)
        found["removed_files"] = _release_files(lib, conn, [found])
        return found


def collection_list(as_tree: bool = False) -> list[dict]:
    with _session() as (_, conn):
        return collections.tree(conn) if as_tree else collections.list_collections(conn)


def collection_new(name: str, parent_id: str | None = None) -> dict:
    with _session() as (_, conn):
        return collections.create(conn, name, parent_id=parent_id)


def collection_edit(collection_id: str, name: str | None = None, parent_id: str | None = None,
                    move: bool = False, position: int | None = None) -> dict:
    with _session() as (_, conn):
        with db.tx(conn):
            if name is not None:
                collections.rename(conn, collection_id, name)
            if move:
                collections.move(conn, collection_id, parent_id=parent_id, position=position)
        return collections.get(conn, collection_id)


def collection_delete(collection_id: str) -> dict:
    with _session() as (_, conn):
        collections.delete(conn, collection_id)
        return {"id": collection_id, "deleted": True}


def collection_add(collection_id: str, item_ids: list[str]) -> dict:
    with _session() as (_, conn):
        return collections.add_items(conn, collection_id, item_ids)


def collection_remove(collection_id: str, item_ids: list[str]) -> dict:
    with _session() as (_, conn):
        return collections.remove_items(conn, collection_id, item_ids)


def tag_list() -> list[dict]:
    with _session() as (_, conn):
        return tags.list_tags(conn)


def tag_add(item_id: str, names: list[str]) -> dict:
    with _session() as (_, conn):
        return {"item_id": item_id, "tags": tags.add(conn, item_id, names)}


def tag_remove(item_id: str, names: list[str]) -> dict:
    with _session() as (_, conn):
        return {"item_id": item_id, "tags": tags.remove(conn, item_id, names)}


def tag_rename(tag_id: str, name: str) -> dict:
    with _session() as (_, conn):
        return tags.rename(conn, tag_id, name)


def tag_delete(tag_id: str) -> dict:
    with _session() as (_, conn):
        tags.delete(conn, tag_id)
        return {"id": tag_id, "deleted": True}


def note_add(item_id: str, body: str) -> dict:
    with _session() as (_, conn):
        return notes.create(conn, item_id, body)


def note_list(item_id: str) -> list[dict]:
    with _session() as (_, conn):
        items.require(conn, item_id)
        return notes.for_item(conn, item_id)


def note_edit(note_id: str, body: str) -> dict:
    with _session() as (_, conn):
        return notes.update(conn, note_id, body)


def note_delete(note_id: str) -> dict:
    with _session() as (_, conn):
        notes.delete(conn, note_id)
        return {"id": note_id, "deleted": True}


def relation_list(item_id: str) -> dict:
    with _session() as (_, conn):
        items.require(conn, item_id)
        return relations.for_item(conn, item_id)


def relation_add(from_id: str, to_id: str, kind: str) -> dict:
    with _session() as (_, conn):
        return relations.add(conn, from_id, to_id, kind)


def relation_remove(from_id: str, to_id: str, kind: str) -> dict:
    with _session() as (_, conn):
        return {"from_id": from_id, "to_id": to_id, "kind": kind, "removed": relations.remove(conn, from_id, to_id, kind)}


def search_text(text: str, limit: int = 50, offset: int = 0) -> dict:
    with _session() as (_, conn):
        return search.search(conn, text, limit=limit, offset=offset)


def search_rules(rules, **query) -> dict:
    with _session() as (_, conn):
        return searches.run_rules(conn, rules, **query)


def saved_list() -> list[dict]:
    with _session() as (_, conn):
        return searches.list_searches(conn)


def saved_new(name: str, rules) -> dict:
    with _session() as (_, conn):
        return searches.create(conn, name, rules)


def saved_get(search_id: str) -> dict:
    with _session() as (_, conn):
        return searches.get(conn, search_id)


def saved_edit(search_id: str, name: str | None = None, rules=None) -> dict:
    with _session() as (_, conn):
        return searches.update(conn, search_id, name=name, rules=rules)


def saved_delete(search_id: str) -> dict:
    with _session() as (_, conn):
        searches.delete(conn, search_id)
        return {"id": search_id, "deleted": True}


def saved_run(search_id: str, **query) -> dict:
    with _session() as (_, conn):
        return searches.run(conn, search_id, **query)
