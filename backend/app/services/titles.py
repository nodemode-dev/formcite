import re
import sqlite3
from pathlib import PurePath

from app import lookup
from app.services.library import session
from app.store import attachments, items, notes
from app.store.errors import Invalid

MAX = 5
TITLE_LEN = 90
LOOKUP_FIELDS = (("DOI", "doi"), ("ISBN", "isbn"), ("arXiv", "arxiv"), ("PMID", "pmid"))
_NOISE = re.compile(
    r"\b(final|draft|copy|v\d+|rev\d*|version\d*|new|old|edited|scan(ned)?|print|preprint|ocr|[0-9a-f]{8,}|\d{8,})\b",
    re.I,
)
_SMALL = {"a", "an", "and", "as", "at", "by", "for", "in", "of", "on", "or", "the", "to", "with"}
_TAGS = re.compile(r"<[^>]+>")


def _blank(value) -> bool:
    return not str(value or "").strip()


def _key(text: str) -> str:
    return re.sub(r"[\W_]+", "", text.casefold())


def _text(value) -> str:
    if isinstance(value, list):
        value = value[0] if value else ""
    return re.sub(r"\s+", " ", _TAGS.sub(" ", str(value or ""))).strip()


def _cut(text: str, limit: int = TITLE_LEN) -> str:
    text = text.strip().rstrip(".;:,")
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(".;:,")
    return cut or text[:limit]


def _sentence(text: str) -> str:
    text = _text(text)
    if not text:
        return ""
    first = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text, maxsplit=1)[0]
    return _cut(first)


def _capital(word: str, first: bool) -> str:
    if word.isupper() and len(word) > 1:
        return word
    if not first and word.lower() in _SMALL:
        return word.lower()
    return word[:1].upper() + word[1:]


def clean_file_name(name: str) -> str:
    stem = PurePath(name or "").stem
    stem = re.sub(r"[_\-.+]+", " ", stem)
    stem = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", stem)
    stem = _NOISE.sub(" ", stem)
    words = [w for w in stem.split() if w]
    if not words or not any(re.search(r"[A-Za-z]{3,}", w) for w in words):
        return ""
    lowered = [w if w.isupper() and len(w) > 1 else w.lower() for w in words]
    return _cut(" ".join(_capital(w, n == 0) for n, w in enumerate(lowered)))


def _family(item: dict) -> str:
    for c in item.get("creators") or []:
        if c.get("role") == "author":
            return c.get("family") or c.get("literal") or ""
    first = (item.get("creators") or [{}])[0] if item.get("creators") else {}
    return first.get("family") or first.get("literal") or ""


def _type_word(item_type: str) -> str:
    return {
        "article-journal": "article", "paper-conference": "conference paper", "chapter": "chapter",
        "book": "book", "thesis": "thesis", "report": "report", "webpage": "web page",
        "manuscript": "manuscript", "document": "document", "article": "article",
    }.get(item_type or "", (item_type or "document").replace("-", " "))


def identifiers(csl: dict) -> list[dict]:
    out = []
    for field, kind in LOOKUP_FIELDS:
        value = _text(csl.get(field))
        if value:
            out.append({"kind": kind, "field": field, "value": value})
    return out


def _brief(conn: sqlite3.Connection, item: dict) -> dict:
    files = [a.get("name") or PurePath(a.get("rel_path") or "").name for a in attachments.for_item(conn, item["id"])]
    csl = item.get("csl") or {}
    return {
        "id": item["id"],
        "type": item.get("type"),
        "creators": [
            " ".join(x for x in (c.get("given"), c.get("family")) if x) or c.get("literal") or ""
            for c in item.get("creators") or []
        ],
        "year": item.get("year"),
        "container": item.get("container_title") or "",
        "identifiers": identifiers(csl),
        "files": [f for f in files if f],
        "added": item.get("created_at"),
        "batch_id": item.get("batch_id"),
    }


def _untitled_where() -> str:
    return "trashed_at IS NULL AND TRIM(COALESCE(title, ''), ' ' || char(9) || char(10) || char(13)) = ''"


def untitled(conn: sqlite3.Connection, limit: int = 50, offset: int = 0) -> dict:
    total = conn.execute(f"SELECT COUNT(*) FROM items WHERE {_untitled_where()}").fetchone()[0]
    ids = [r[0] for r in conn.execute(
        f"SELECT id FROM items WHERE {_untitled_where()} ORDER BY created_at DESC, rowid DESC LIMIT ? OFFSET ?",
        (max(1, min(limit, 500)), max(0, offset)),
    )]
    return {"total": total, "limit": limit, "offset": offset,
            "items": [_brief(conn, item) for item in items.get_many(conn, ids)]}


def suggest(conn: sqlite3.Connection, item_id: str) -> dict:
    item = items.get(conn, item_id)
    csl = item.get("csl") or {}
    year = item.get("year")
    family = _family(item)
    container = _text(item.get("container_title"))
    found: list[dict] = []

    def put(text: str, reason: str) -> None:
        text = _cut(_text(text))
        if not text or not _key(text) or len(found) >= MAX:
            return
        if any(_key(text) == _key(s["title"]) for s in found):
            return
        found.append({"title": text, "reason": reason})

    put(csl.get("title-short") or csl.get("shortTitle"), "the short title held on the entry")
    put(_sentence(item.get("abstract") or csl.get("abstract")), "the first sentence of the abstract")
    for a in attachments.for_item(conn, item_id):
        put(clean_file_name(a.get("name") or a.get("rel_path") or ""), f"cleaned from the attached file {a.get('name')}")
    for field, label in (("event-title", "event"), ("event", "event"), ("collection-title", "series"),
                         ("booktitle", "book title"), ("container-title-short", "short container title")):
        value = _text(csl.get(field))
        if value and _key(value) != _key(container):
            put(value, f"the {label} field")
    if container:
        put(f"{container}, {year}" if year else container, "the journal or book it appeared in" + (" with the year" if year else ""))
    for n in notes.for_item(conn, item_id):
        put(_sentence(n.get("body") or ""), "the first sentence of a note")
    if family:
        bits = [family, str(year) if year else "", _type_word(item.get("type"))]
        put(" ".join(b for b in bits[:2] if b) + f", {bits[2]}", "the first creator's family name" + (" with the year and type" if year else " with the type"))
    publisher = _text(csl.get("publisher") or csl.get("authority"))
    if publisher and not family:
        put(f"{publisher} {_type_word(item.get('type'))}" + (f", {year}" if year else ""), "the publisher or institution with the type")
    key = _text(csl.get("citation-key"))
    plain = _key(f"{family}{year or ''}")
    placeholder = re.fullmatch(r"(empty|untitled|entry|item|ref|misc|doc|doi|filed?|zz+)\d*", key, re.I)
    if key and re.search(r"[A-Za-z]{3,}", key) and _key(key) != plain and not placeholder:
        spaced = re.sub(r"(?<=[a-z])(?=[A-Z0-9])|(?<=\d)(?=[A-Za-z])|[_:\-]+", " ", key)
        put(" ".join(_capital(w, n == 0) for n, w in enumerate(spaced.split())), f"the citation key {key} from the import")
    return {"id": item_id, "suggestions": found[:MAX], "identifiers": identifiers(csl)}


def lookup_title(item: dict) -> dict:
    item_id = item["id"]
    ids = identifiers(item.get("csl") or {})
    if not ids:
        raise Invalid("This entry has no DOI, ISBN, arXiv id or PMID to look up")
    first = ids[0]
    found = lookup.resolve(first["value"], first["kind"])
    title = _cut(_text(found["record"].get("title")), 300)
    if not title:
        raise Invalid(f"{', '.join(found['source']['services']) or first['kind']} has no title for {first['value']}")
    service = ", ".join(found["source"]["services"]) or first["kind"]
    return {"id": item_id, "title": title, "service": service, "reason": f"looked up {first['field']} {first['value']} at {service}"}


def untitled_list(limit: int = 50, offset: int = 0) -> dict:
    with session() as (_, conn):
        return untitled(conn, limit, offset)


def suggestions(item_id: str) -> dict:
    with session() as (_, conn):
        return suggest(conn, item_id)


def look_up(item_id: str) -> dict:
    with session() as (_, conn):
        item = items.get(conn, item_id)
    return lookup_title(item)
