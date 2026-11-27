import copy
import re

from app.store.errors import Invalid

from .fields import DATE_FIELDS, NAME_FIELDS, NUMBER_FIELDS

KEEP_LINES = ("abstract", "note")
NAME_PARTS = ("family", "given", "literal", "dropping-particle", "non-dropping-particle", "suffix")
DOI_PREFIX = re.compile(r"^\s*(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", re.IGNORECASE)
ISO_DATE = re.compile(r"^(\d{4})(?:-(\d{1,2})(?:-(\d{1,2}))?)?$")
RANGE_DASH = re.compile(r"\s*[-‐‑‒–—−]+\s*")


def _squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _name(value) -> dict | None:
    if isinstance(value, str):
        text = _squash(value)
        if not text:
            return None
        if "," in text:
            family, given = text.split(",", 1)
            return {k: v for k, v in (("family", family.strip()), ("given", given.strip())) if v}
        return {"literal": text}
    if not isinstance(value, dict):
        return value
    out = {}
    for key, part in value.items():
        if isinstance(part, str):
            part = _squash(part)
            if not part and key in NAME_PARTS:
                continue
        out[key] = part
    return out or None


def _names(value):
    if isinstance(value, (str, dict)):
        value = [value]
    if not isinstance(value, list):
        return value
    return [n for n in (_name(v) for v in value) if n is not None]


def _parts_from_text(text: str) -> list[int] | None:
    found = ISO_DATE.match(text.strip())
    if not found:
        return None
    return [int(p) for p in found.groups() if p is not None]


def _int_part(part):
    if isinstance(part, str) and part.strip().lstrip("-").isdigit():
        return int(part.strip())
    return part


def _date(value):
    if isinstance(value, int):
        return {"date-parts": [[value]]}
    if isinstance(value, str):
        text = _squash(value)
        parts = _parts_from_text(text)
        return {"date-parts": [parts]} if parts else {"raw": text}
    if not isinstance(value, dict):
        return value
    out = dict(value)
    parts = out.get("date-parts")
    if isinstance(parts, list):
        out["date-parts"] = [
            [_int_part(p) for p in group if p not in (None, "")] if isinstance(group, list) else group for group in parts
        ]
    elif isinstance(out.get("raw"), str):
        parts = _parts_from_text(out["raw"])
        if parts:
            out.pop("raw")
            out["date-parts"] = [parts]
        else:
            out["raw"] = _squash(out["raw"])
    return out


def _doi(value):
    if not isinstance(value, str):
        return value
    return DOI_PREFIX.sub("", value).strip().lower()


def _page(value):
    if isinstance(value, int):
        return str(value)
    if not isinstance(value, str):
        return value
    return ",".join(RANGE_DASH.sub("-", part.strip()) for part in value.split(",") if part.strip())


def _text(key: str, value):
    if isinstance(value, str):
        return value.strip() if key in KEEP_LINES else _squash(value)
    if isinstance(value, list) and all(isinstance(v, str) for v in value) and key not in NAME_FIELDS:
        return [_squash(v) for v in value]
    return value


def normalize(csl: dict) -> dict:
    if not isinstance(csl, dict):
        raise Invalid("a record must be an object")
    out = {}
    for key, value in copy.deepcopy(csl).items():
        if key in NAME_FIELDS:
            value = _names(value)
        elif key in DATE_FIELDS:
            value = _date(value)
        elif key == "DOI":
            value = _doi(value)
        elif key == "page":
            value = _page(value)
        elif key in NUMBER_FIELDS and isinstance(value, str):
            value = _squash(value)
        else:
            value = _text(key, value)
        if value in ("", [], None):
            continue
        out[key] = value
    return out
