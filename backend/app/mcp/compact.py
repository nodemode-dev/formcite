from app.lookup.arxiv_id import clean as arxiv_clean
from app.store.errors import Invalid

NAMES_SHOWN = 3
EXTRA_FIELDS = ("abstract", "container_title", "issued", "type", "url", "csl", "creators", "notes", "attachments",
                "relations", "snippet", "created_at", "updated_at", "batch_id")
FIELDS_SCHEMA = {
    "type": "array",
    "items": {"type": "string", "enum": list(EXTRA_FIELDS)},
    "description": "Extra fields to include beyond the compact default (id, title, year, authors, identifiers, tags, collections), such as [\"abstract\"].",
}
FULL_SCHEMA = {"type": "boolean", "description": "Answer the whole stored item (CSL record, every creator, abstract, notes, attachments). Large: only when the person needs it."}


def _name(person: dict) -> str:
    return str(person.get("family") or person.get("literal") or person.get("given") or "").strip()


def authors(item: dict) -> tuple[str, int]:
    people = [c for c in item.get("creators") or [] if c.get("role") in (None, "author")]
    if not people:
        people = list((item.get("csl") or {}).get("author") or [])
    names = [n for n in (_name(p) for p in people) if n]
    if not names:
        return "", 0
    shown = ", ".join(names[:NAMES_SHOWN])
    more = len(names) - NAMES_SHOWN
    return (f"{shown} and {more} more" if more > 0 else shown), len(names)


def _arxiv(item: dict) -> str | None:
    csl = item.get("csl") or {}
    for value in (csl.get("number"), item.get("url"), csl.get("URL")):
        text = str(value or "")
        if "arxiv" not in text.lower():
            continue
        try:
            return arxiv_clean(text)
        except Invalid:
            continue
    return None


def identifiers(item: dict) -> dict:
    csl = item.get("csl") or {}
    found = {
        "doi": item.get("doi") or csl.get("DOI"),
        "arxiv": _arxiv(item),
        "isbn": item.get("isbn") or csl.get("ISBN"),
        "pmid": csl.get("PMID"),
        "url": item.get("url") or csl.get("URL"),
    }
    return {k: v for k, v in found.items() if v}


def _tag_names(item: dict) -> list[str]:
    return [t.get("name", "") if isinstance(t, dict) else str(t) for t in item.get("tags") or []]


def item(full_item: dict, fields: list[str] | None = None, full: bool = False) -> dict:
    if full:
        return full_item
    who, count = authors(full_item)
    out = {
        "id": full_item.get("id"),
        "title": full_item.get("title") or "",
        "year": full_item.get("year"),
        "authors": who,
        "author_count": count,
        "identifiers": identifiers(full_item),
        "tags": _tag_names(full_item),
    }
    if "collections" in full_item:
        out["collections"] = [{"id": c.get("id"), "name": c.get("name")} for c in full_item.get("collections") or []]
    if full_item.get("attachment_count") is not None:
        out["attachment_count"] = full_item.get("attachment_count")
    for name in fields or []:
        if name in EXTRA_FIELDS and name in full_item:
            out[name] = full_item[name]
    return out


def items(found: list[dict], fields: list[str] | None = None, full: bool = False) -> list[dict]:
    return [item(i, fields, full) for i in found]
