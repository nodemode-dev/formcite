from .ris_types import BOOK_TYPES, JOURNAL_TYPES, csl_type, ris_type
from .ris_values import format_date, format_name, isxn_kind, parse_date, parse_name, split_page

NAME_TAGS = {"AU": "author", "A1": "author", "A2": "editor", "ED": "editor", "A3": "collection-editor"}
TEXT_TAGS = {
    "ID": "citation-key",
    "T3": "collection-title",
    "VL": "volume",
    "IS": "issue",
    "ET": "edition",
    "PB": "publisher",
    "CY": "publisher-place",
    "CP": "publisher-place",
    "DO": "DOI",
    "UR": "URL",
    "N2": "abstract",
    "AB": "abstract",
}
TITLE_TAGS = ("TI", "T1")
CONTAINER_TAGS = ("T2", "JF")
SHORT_TAGS = ("JO", "JA", "J1", "J2")
DATE_TAGS = ("PY", "Y1")


def to_csl(record: dict) -> dict:
    ris_type = record["type"].upper()
    csl: dict = {"type": csl_type(ris_type)}
    keywords: list[str] = []
    notes: list[str] = []
    start = end = None
    for tag, value, _ in record["fields"]:
        if not value:
            continue
        if tag in NAME_TAGS:
            csl.setdefault(NAME_TAGS[tag], []).append(parse_name(value))
        elif tag in TITLE_TAGS:
            csl.setdefault("title", value)
        elif tag == "BT":
            csl.setdefault("title" if ris_type in BOOK_TYPES else "container-title", value)
        elif tag in CONTAINER_TAGS:
            csl.setdefault("container-title", value)
        elif tag in SHORT_TAGS:
            csl.setdefault("container-title-short", value)
        elif tag in DATE_TAGS:
            date = parse_date(value)
            if date:
                csl.setdefault("issued", date)
        elif tag == "DA":
            date = parse_date(value)
            if date and "issued" not in csl:
                csl["issued"] = date
        elif tag == "SP":
            start = start or value
        elif tag == "EP":
            end = end or value
        elif tag == "SN":
            csl.setdefault(isxn_kind(value, ris_type in BOOK_TYPES or ris_type == "CHAP"), value)
        elif tag == "KW":
            keywords.append(value)
        elif tag == "N1":
            notes.append(value)
        elif tag in TEXT_TAGS:
            csl.setdefault(TEXT_TAGS[tag], value)
    if "container-title-short" in csl and "container-title" not in csl:
        csl["container-title"] = csl["container-title-short"]
    if start:
        csl["page"] = f"{start}-{end}" if end else start
    if keywords:
        csl["keyword"] = ", ".join(keywords)
    if notes:
        csl["note"] = "\n".join(notes)
    return csl


def _one_line(value) -> str:
    if isinstance(value, list):
        value = " ".join(str(v) for v in value)
    return " ".join(str(value).split())


def from_csl(csl: dict) -> tuple[str, list[tuple[str, str]]]:
    ris = ris_type(csl.get("type"))
    fields: list[tuple[str, str]] = []

    def put(tag: str, key: str) -> None:
        if csl.get(key) not in (None, ""):
            fields.append((tag, _one_line(csl[key])))

    put("ID", "citation-key")
    put("TI", "title")
    for role, tag in (("author", "AU"), ("editor", "A2"), ("collection-editor", "A3")):
        for name in csl.get(role) or []:
            text = format_name(name) if isinstance(name, dict) else None
            if text and text.strip():
                fields.append((tag, _one_line(text)))
    issued = csl.get("issued")
    if isinstance(issued, dict) and format_date(issued):
        fields.append(("PY", format_date(issued)))
    put("ET", "edition")
    put("JF" if ris in JOURNAL_TYPES else "T2", "container-title")
    put("JO", "container-title-short")
    put("T3", "collection-title")
    put("VL", "volume")
    put("IS", "issue")
    if csl.get("page"):
        start, end = split_page(_one_line(csl["page"]))
        fields.append(("SP", start))
        if end:
            fields.append(("EP", end))
    put("CY", "publisher-place")
    put("PB", "publisher")
    put("SN", "ISBN")
    put("SN", "ISSN")
    put("DO", "DOI")
    put("UR", "URL")
    put("N2", "abstract")
    for word in str(csl.get("keyword") or "").split(","):
        if word.strip():
            fields.append(("KW", " ".join(word.split())))
    for line in str(csl.get("note") or "").split("\n"):
        if line.strip():
            fields.append(("N1", " ".join(line.split())))
    return ris, fields
