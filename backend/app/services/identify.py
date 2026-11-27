import importlib
from pathlib import Path

from app.lookup import pdf
from app.services import duplicates
from app.services.library import detail, session
from app.store import attachments, batches, db, files, items
from app.store.errors import Invalid, NotFound

ATTACH_MODES = files.MODES
ON_DUPLICATE = ("skip", "add")
OFFLINE = "The network is off, so nothing was looked up and nothing was added; the identifiers found in the file are listed."
NO_ID = "No identifier was found in the file; nothing was added."
NO_MATCH = "None of the identifiers found in the file could be looked up; nothing was added."


def _lookup():
    return importlib.import_module("app.lookup")


def _network_off() -> type[Exception]:
    try:
        return importlib.import_module("app.net.errors").NetworkOff
    except ModuleNotFoundError:
        return type("NetworkOffMissing", (Exception,), {})


def scan(path: str) -> dict:
    return pdf.identify(path)


def _resolve(identifiers: list[dict]) -> tuple[dict | None, list[dict]]:
    lookup = _lookup()
    tried: list[dict] = []
    for hit in identifiers:
        try:
            lookup.get(hit["kind"])
        except Invalid as exc:
            tried.append({**hit, "result": str(exc)})
            continue
        try:
            found = lookup.resolve(hit["value"], hit["kind"])
        except NotFound as exc:
            tried.append({**hit, "result": str(exc) or "not found"})
            continue
        tried.append({**hit, "result": "found"})
        return found, tried
    return None, tried


def _release(lib, conn, stored: dict) -> None:
    if stored.get("mode") == "link":
        return
    if not [r for r in attachments.by_sha256(conn, stored["sha256"]) if r["mode"] != "link"]:
        files.remove(lib, stored)


def _store(lib, path: str, mode: str) -> dict:
    stored = files.store(lib, path, "copy" if mode == "move" else mode)
    return {**stored, "mode": mode}


def _finish(lib, path: str, mode: str, attached: dict) -> dict:
    if mode == "move":
        Path(path).unlink(missing_ok=True)
    return {**attached, "path": str(files.abs_path(lib, attached))}


def _already(lib, conn, item_id: str, path: str) -> dict | None:
    sha = files.sha256_of(path)
    for found in attachments.for_item(conn, item_id):
        if found["sha256"] == sha:
            return {**found, "path": str(files.abs_path(lib, found))}
    return None


def _attach(lib, conn, item_id: str, path: str, mode: str) -> dict:
    stored = None
    try:
        with db.tx(conn):
            stored = _store(lib, path, mode)
            made = attachments.record(conn, item_id, **stored)
    except BaseException:
        if stored is not None:
            _release(lib, conn, stored)
        raise
    return _finish(lib, path, mode, made)


def _create(lib, conn, record: dict, source: dict, path: str, mode: str) -> tuple[dict, dict]:
    stored = None
    try:
        with db.tx(conn):
            batch = batches.create(conn, source["kind"], source["value"])
            made = items.create(conn, record, batch_id=batch["id"])
            stored = _store(lib, path, mode)
            attached = attachments.record(conn, made["id"], **stored)
    except BaseException:
        if stored is not None:
            _release(lib, conn, stored)
        raise
    return made, _finish(lib, path, mode, attached)


def identify_file(path: str, *, attach: str = "copy", on_duplicate: str = "skip", add: bool = True) -> dict:
    if attach not in ATTACH_MODES:
        raise Invalid(f"attach must be one of {', '.join(ATTACH_MODES)}")
    if on_duplicate not in ON_DUPLICATE:
        raise Invalid(f"on_duplicate must be one of {', '.join(ON_DUPLICATE)}")
    path = str(Path(path).expanduser().resolve())
    found = pdf.identify(path)
    base = {"file": found["file"], "identifiers": found["identifiers"], "added": False, "attached": None}
    if not found["identifiers"]:
        return {**base, "found": False, "text_sample": found["text_sample"], "message": NO_ID}
    try:
        resolved, tried = _resolve(found["identifiers"])
    except _network_off():
        return {**base, "found": True, "message": OFFLINE}
    if resolved is None:
        return {**base, "found": True, "tried": tried, "message": NO_MATCH}
    source = resolved["source"]
    with session() as (lib, conn):
        matches = duplicates.find_for(conn, resolved["record"])
        if not add:
            return {**base, "found": True, "source": source, "record": resolved["record"],
                    "duplicates": matches, "message": "Looked up; nothing was added."}
        if matches and on_duplicate == "skip":
            held = _already(lib, conn, matches[0], path)
            attached = held or _attach(lib, conn, matches[0], path, attach)
            said = "this file was already attached to it, so nothing was changed" if held else "the file was attached to it"
            return {**base, "found": True, "source": source, "duplicate_of": matches[0], "attached": attached,
                    "item": detail(conn, matches[0]),
                    "message": f"The item is already in the library as {matches[0]}; {said}."}
        made, attached = _create(lib, conn, resolved["record"], source, path, attach)
        return {**base, "found": True, "added": True, "source": source, "duplicate_of": None, "attached": attached,
                "item": detail(conn, made["id"]),
                "message": f"Added item {made['id']} from {source['kind']} {source['value']} with the file attached."}
