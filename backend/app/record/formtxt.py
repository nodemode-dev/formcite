from app.store.errors import Invalid

from .normalize import normalize

SOURCE_TYPES = ("book", "chapter", "article", "newspaper", "conference", "website", "report", "thesis")
TO_SOURCE_TYPE = {
    "book": "book",
    "chapter": "chapter",
    "article-journal": "article",
    "article-newspaper": "newspaper",
    "article-magazine": "newspaper",
    "paper-conference": "conference",
    "webpage": "website",
    "post-weblog": "website",
    "post": "website",
    "report": "report",
    "thesis": "thesis",
}
FROM_SOURCE_TYPE = {
    "book": "book",
    "chapter": "chapter",
    "article": "article-journal",
    "newspaper": "article-newspaper",
    "conference": "paper-conference",
    "website": "webpage",
    "report": "report",
    "thesis": "thesis",
}
TEXT_MAP = (
    ("title", "title"),
    ("container", "container-title"),
    ("publisher", "publisher"),
    ("place", "publisher-place"),
    ("edition", "edition"),
    ("volume", "volume"),
    ("issue", "issue"),
    ("pages", "page"),
    ("url", "URL"),
    ("doi", "DOI"),
)
SOURCE_KEYS = (
    "title", "year", "month", "day", "container", "publisher", "place", "edition", "volume", "issue", "pages",
    "number", "url", "doi", "accessed",
)


def _blank(source_id: str) -> dict:
    return {"id": source_id, "type": "book", "authors": [], **{k: "" for k in SOURCE_KEYS}}


def _person(name: dict) -> dict:
    family = " ".join(p for p in (name.get("non-dropping-particle"), name.get("family") or name.get("literal")) if p)
    given = " ".join(p for p in (name.get("given"), name.get("dropping-particle")) if p)
    return {"family": family, "given": given}


def _first_date(value) -> list:
    parts = value.get("date-parts") if isinstance(value, dict) else None
    if isinstance(parts, list) and parts and isinstance(parts[0], list):
        return parts[0]
    return []


def _date_text(value) -> str:
    parts = _first_date(value)
    if parts:
        return "-".join(f"{p:04d}" if i == 0 else f"{p:02d}" for i, p in enumerate(parts) if isinstance(p, int))
    if isinstance(value, dict):
        return str(value.get("raw") or value.get("literal") or "")
    return ""


def _to_source(csl: dict) -> dict:
    record = normalize(csl)
    source_id = str(csl.get("id") or "")
    if not source_id:
        raise Invalid("a record needs an id to become a FormTxt source")
    source = _blank(source_id)
    source["type"] = TO_SOURCE_TYPE.get(record.get("type", ""), "book")
    for key, variable in TEXT_MAP:
        value = record.get(variable)
        if value is not None:
            source[key] = " ".join(value) if isinstance(value, list) else str(value)
    source["authors"] = [p for p in (_person(n) for n in record.get("author", [])) if p["family"] or p["given"]]
    parts = _first_date(record.get("issued"))
    if parts:
        for key, part in zip(("year", "month", "day"), parts):
            source[key] = str(part)
    elif isinstance(record.get("issued"), dict):
        source["year"] = _date_text(record["issued"])
    number = record.get("genre") if source["type"] == "thesis" else record.get("number")
    source["number"] = str(number) if number is not None else ""
    source["accessed"] = _date_text(record.get("accessed"))
    return source


def to_sources(items: list[dict]) -> list[dict]:
    return [_to_source(csl) for csl in items]


def _issued(source: dict):
    year, month, day = (str(source.get(k) or "").strip() for k in ("year", "month", "day"))
    if not year:
        return None
    if not year.isdigit():
        return {"raw": year}
    parts = [int(year)]
    if month.isdigit():
        parts.append(int(month))
        if day.isdigit():
            parts.append(int(day))
    return {"date-parts": [parts]}


def _from_source(source: dict) -> dict:
    if not isinstance(source, dict):
        raise Invalid("a FormTxt source must be an object")
    source_id = str(source.get("id") or "")
    if not source_id:
        raise Invalid("a FormTxt source needs an id")
    source_type = source.get("type") if source.get("type") in SOURCE_TYPES else "book"
    csl = {"id": source_id, "type": FROM_SOURCE_TYPE[source_type]}
    for key, variable in TEXT_MAP:
        csl[variable] = str(source.get(key) or "")
    authors = source.get("authors") if isinstance(source.get("authors"), list) else []
    csl["author"] = [
        {"family": str(a.get("family") or ""), "given": str(a.get("given") or "")} for a in authors if isinstance(a, dict)
    ]
    csl["issued"] = _issued(source)
    csl["genre" if source_type == "thesis" else "number"] = str(source.get("number") or "")
    csl["accessed"] = str(source.get("accessed") or "")
    record = normalize(csl)
    record["id"] = source_id
    return record


def from_sources(sources: list[dict]) -> list[dict]:
    return [_from_source(s) for s in sources]
