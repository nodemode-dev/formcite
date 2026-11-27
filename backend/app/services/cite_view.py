from app.core import config
from app.services import formatting
from app.services import library as svc

API = 1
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
