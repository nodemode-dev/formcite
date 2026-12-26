from app.core import config
from app.record import formtxt
from app.services import filetext, formatting
from app.services import library as svc
from app.store import items

API = 1
FEATURES = ["file-text", "file-search", "by-file", "sent-items", "short-locales"]
MAX_LIMIT = 100


def status(host: str, scope: str) -> dict:
    current = svc.library_current()
    engine = formatting.status()
    return {
        "api": API,
        "app": config.APP_TITLE,
        "version": config.VERSION,
        "library": {"name": current["name"], "counts": current["counts"]},
        "style_engine": {"available": engine["available"], "name": engine["engine"], "version": engine["version"]},
        "caller": {"host": host, "scope": scope},
        "features": list(FEATURES),
    }


def cap(limit: int) -> int:
    return min(limit, MAX_LIMIT)


def _name(creator: dict) -> str:
    return creator.get("family") or creator.get("literal") or creator.get("given") or ""


def creators_short(creators: list[dict]) -> str:
    if not creators:
        return ""
    role = "author" if any(c.get("role") == "author" for c in creators) else creators[0].get("role")
    authors = [c for c in creators if c.get("role") == role]
    names = [n for n in (_name(c) for c in authors) if n]
    if len(names) > 2:
        return f"{names[0]} et al."
    return " and ".join(names)


def summary(item: dict) -> dict:
    return {
        "id": item["id"],
        "type": item["type"],
        "title": item.get("title") or "",
        "creators": creators_short(item.get("creators") or []),
        "year": item.get("year"),
        "container_title": item.get("container_title") or "",
        "doi": item.get("doi"),
    }


def search(q: str, limit: int, offset: int) -> dict:
    found = svc.search_text(q, cap(limit), offset)
    hits = [{**summary(item), "snippet": item.get("snippet", "")} for item in found["items"]]
    return {"query": found["query"], "total": found["total"], "limit": cap(limit), "offset": offset, "items": hits}


def search_files(q: str, limit: int, offset: int) -> dict:
    found = filetext.search(q, cap(limit), offset)
    passages = []
    for hit in found["hits"]:
        item = found["items"].get(hit["item_id"])
        if item is None:
            continue
        head = summary(item)
        passages.append({**hit, "title": head["title"], "creators": head["creators"], "year": head["year"]})
    return {"query": q, "in": "files", "total": found["total"], "limit": cap(limit), "offset": offset,
            "passages": passages, "files": found["files"]}


def item_text(item_id: str, start: int, count: int, attachment_id: str | None) -> dict:
    return filetext.text(item_id, start, cap(count), attachment_id)


def items_by_file(sha256: str) -> dict:
    found = filetext.by_file(sha256, MAX_LIMIT)
    return {**found, "items": [{**summary(item), "attachment_id": attachment_id} for item, attachment_id in found["items"]]}


def _formtxt(found: list[dict]) -> list[dict]:
    return formtxt.to_sources([items.to_csl(item) for item in found])


def item_list(collection: str | None, tag: str | None, sort: str, desc: bool, limit: int, offset: int, as_: str | None) -> dict:
    found = svc.item_list(collection_id=collection, tag=tag, sort=sort, descending=desc, limit=cap(limit), offset=offset)
    page = {"total": found["total"], "limit": found["limit"], "offset": found["offset"]}
    if as_ == "formtxt":
        return {**page, "sources": _formtxt(found["items"])}
    rows = [{**summary(i), "tags": i["tags"], "note_count": i["note_count"], "attachment_count": i["attachment_count"]} for i in found["items"]]
    return {**page, "items": rows}


def attachment(row: dict, scope: str) -> dict:
    out = {
        "id": row["id"],
        "name": row["name"],
        "type": row["mime"],
        "size": row["size"],
        "sha256": row["sha256"],
        "mode": row["mode"],
        "present": row["present"],
        "created_at": row["created_at"],
    }
    if scope == "write":
        out["path"] = row["path"]
    return out


def attachment_list(item_id: str, scope: str) -> list[dict]:
    return [attachment(row, scope) for row in svc.attachment_list(item_id)]


def item_show(item_id: str, scope: str, as_: str | None) -> dict:
    found = svc.item_show(item_id)
    if as_ == "formtxt":
        return _formtxt([found])[0]
    found.pop("notes", None)
    found["attachments"] = attachment_list(item_id, scope)
    return found


def item_csl(item_id: str, as_: str | None) -> dict:
    csl = svc.item_csl(item_id)
    return formtxt.to_sources([csl])[0] if as_ == "formtxt" else csl
