from .ris_types import BOOK_TYPES, csl_type
from .ris_values import isxn_kind, parse_date, parse_name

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
