import html
import re

from app.record.fields import DATE_FIELDS, FIELDS, ITEM_TYPES, NAME_FIELDS, TEXT_FIELDS

KNOWN = {name for name, _, _ in FIELDS} | {"type"}
NAME_KEEP = ("family", "given", "literal", "dropping-particle", "non-dropping-particle", "suffix")
JOINED = ("ISSN", "ISBN", "keyword")
JATS_TITLE = re.compile(r"<jats:title[^>]*>.*?</jats:title>", re.IGNORECASE | re.DOTALL)
PARAGRAPH = re.compile(r"</?(?:jats:)?p[^>]*>", re.IGNORECASE)
TAG = re.compile(r"<[^>]+>")
ORCID_ID = re.compile(r"(\d{4}-\d{4}-\d{4}-\d{3}[\dX])", re.IGNORECASE)


def strip_markup(text: str) -> str:
    text = JATS_TITLE.sub(" ", text)
    text = PARAGRAPH.sub("\n", text)
    text = TAG.sub("", text)
    text = html.unescape(text)
    lines = [re.sub(r"[ \t\r\f\v]+", " ", line).strip() for line in text.split("\n")]
    return "\n".join(line for line in lines if line)


def orcid(value) -> str:
    if not isinstance(value, str):
        return ""
    found = ORCID_ID.search(value)
    return f"https://orcid.org/{found.group(1).upper()}" if found else ""


def date_or_none(value):
    if not isinstance(value, dict):
        return None
    parts = value.get("date-parts")
    if isinstance(parts, list) and parts and isinstance(parts[0], list):
        group = [p for p in parts[0] if isinstance(p, int) or (isinstance(p, str) and p.strip().isdigit())]
        return {"date-parts": [[int(p) for p in group]]} if group else None
    raw = value.get("raw") or value.get("literal")
    return {"raw": raw} if isinstance(raw, str) and raw.strip() else None


def _display(name: dict) -> str:
    if name.get("literal"):
        return name["literal"]
    return " ".join(p for p in (name.get("given"), name.get("family")) if p)


def name_parts(name: dict) -> dict:
    return {k: v for k, v in name.items() if k in NAME_KEEP and isinstance(v, str) and v.strip()}


def orcid_lines(record: dict) -> list[str]:
    lines = []
    for role in NAME_FIELDS:
        for name in record.get(role) or []:
            if not isinstance(name, dict):
                continue
            found = orcid(name.get("ORCID") or name.get("orcid") or "")
            if found and _display(name):
                lines.append(f"ORCID {_display(name)}: {found}")
    return lines


def tidy(record: dict) -> dict:
    out = {}
    for key, value in record.items():
        if key not in KNOWN:
            continue
        if key in NAME_FIELDS:
            if not isinstance(value, list):
                continue
            value = [n for n in (name_parts(v) for v in value if isinstance(v, dict)) if n]
        elif key in JOINED and isinstance(value, list):
            value = ", ".join(dict.fromkeys(v.strip() for v in value if isinstance(v, str) and v.strip()))
        elif isinstance(value, list) and value and all(isinstance(v, str) for v in value):
            value = value[0]
        elif key == "type" and value not in ITEM_TYPES:
            continue
        elif key in DATE_FIELDS:
            value = date_or_none(value)
        elif key == "license" and isinstance(value, list):
            value = ", ".join(dict.fromkeys(v["URL"] for v in value if isinstance(v, dict) and isinstance(v.get("URL"), str)))
        elif key in TEXT_FIELDS and not isinstance(value, (str, int)):
            continue
        if key == "abstract" and isinstance(value, str):
            value = strip_markup(value)
        if value in ("", [], None, {}):
            continue
        out[key] = value
    return out


def with_orcids(record: dict, source: dict) -> dict:
    lines = orcid_lines(source)
    if lines:
        note = record.get("note")
        record["note"] = "\n".join(([note] if isinstance(note, str) and note else []) + lines)
    return record
