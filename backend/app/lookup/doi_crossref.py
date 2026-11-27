from app.lookup.doi_shape import date_or_none, tidy, with_orcids

TYPES = {
    "journal-article": "article-journal",
    "journal-issue": "periodical",
    "journal-volume": "periodical",
    "journal": "periodical",
    "book": "book",
    "monograph": "book",
    "edited-book": "book",
    "reference-book": "book",
    "book-set": "book",
    "book-series": "book",
    "book-chapter": "chapter",
    "book-section": "chapter",
    "book-part": "chapter",
    "book-track": "chapter",
    "reference-entry": "entry",
    "proceedings-article": "paper-conference",
    "proceedings": "book",
    "proceedings-series": "book",
    "report": "report",
    "report-component": "report",
    "report-series": "report",
    "standard": "standard",
    "dissertation": "thesis",
    "dataset": "dataset",
    "database": "dataset",
    "posted-content": "article",
    "peer-review": "review",
    "component": "document",
    "grant": "document",
    "other": "document",
}

DATE_ORDER = ("published", "issued", "published-print", "published-online")
SAME = ("volume", "issue", "page", "publisher", "ISSN", "ISBN", "abstract", "URL", "language")


def _names(people) -> list[dict]:
    out = []
    for person in people or []:
        if not isinstance(person, dict):
            continue
        name = {k: person[k] for k in ("family", "given", "suffix") if isinstance(person.get(k), str)}
        if not name and isinstance(person.get("name"), str):
            name = {"literal": person["name"]}
        if isinstance(person.get("ORCID"), str):
            name["ORCID"] = person["ORCID"]
        if name:
            out.append(name)
    return out


def _first(value):
    if isinstance(value, list):
        return next((v for v in value if isinstance(v, str) and v.strip()), None)
    return value if isinstance(value, str) else None


def to_csl(message: dict) -> dict:
    if not isinstance(message, dict):
        return {}
    raw = {key: message.get(key) for key in SAME}
    raw["type"] = TYPES.get(message.get("type") or "")
    raw["title"] = _first(message.get("title"))
    raw["container-title"] = _first(message.get("container-title"))
    raw["container-title-short"] = _first(message.get("short-container-title"))
    raw["publisher-place"] = message.get("publisher-location")
    raw["number"] = message.get("article-number")
    raw["author"] = _names(message.get("author"))
    raw["editor"] = _names(message.get("editor"))
    raw["issued"] = next((d for d in (date_or_none(message.get(k)) for k in DATE_ORDER) if d), None)
    return with_orcids(tidy(raw), raw)
