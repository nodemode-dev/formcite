import copy
import re

from app.store.errors import Invalid

from .fields import DATE_FIELDS, ITEM_TYPES, NAME_FIELDS, NUMBER_FIELDS, TEXT_FIELDS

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
        if not text:
            return None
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
        elif key in NUMBER_FIELDS and isinstance(value, (str, int)) and not isinstance(value, bool):
            value = _squash(str(value))
        else:
            value = _text(key, value)
        if value in ("", [], None):
            continue
        out[key] = value
    return out


def _check_names(key: str, value) -> None:
    if not isinstance(value, list):
        raise Invalid(f"{key} must be a list of names")
    for n, name in enumerate(value, 1):
        if not isinstance(name, dict):
            raise Invalid(f"{key} name {n} must be an object with family, given or literal")
        if not any(isinstance(name.get(p), str) and name.get(p) for p in ("family", "given", "literal")):
            raise Invalid(f"{key} name {n} has no family, given or literal name")


def _check_date(key: str, value) -> None:
    if not isinstance(value, dict):
        raise Invalid(f"{key} must be a date object")
    parts = value.get("date-parts")
    if parts is None:
        if not (value.get("raw") or value.get("literal")):
            raise Invalid(f"{key} needs date-parts, raw or literal")
        return
    if not isinstance(parts, list) or not 1 <= len(parts) <= 2:
        raise Invalid(f"{key} date-parts must hold one date, or two for a range")
    for group in parts:
        if not isinstance(group, list) or not 1 <= len(group) <= 3 or not all(isinstance(p, int) for p in group):
            raise Invalid(f"{key} date-parts must be [year, month, day] whole numbers")
        if len(group) > 1 and not 1 <= group[1] <= 21:
            raise Invalid(f"{key} month must be 1 to 12, or 13 to 21 for a season")
        if len(group) > 2 and not 1 <= group[2] <= 31:
            raise Invalid(f"{key} day must be 1 to 31")


def validate(csl: dict) -> None:
    if not isinstance(csl, dict):
        raise Invalid("a record must be an object")
    item_type = csl.get("type")
    if item_type is not None and item_type not in ITEM_TYPES:
        raise Invalid(f"unknown item type {item_type!r}")
    for key in TEXT_FIELDS:
        value = csl.get(key)
        if value is not None and not isinstance(value, (str, int, float)) and not (
            isinstance(value, list) and all(isinstance(v, str) for v in value)
        ):
            raise Invalid(f"{key} must be text")
    for key in NUMBER_FIELDS:
        if key in csl and (isinstance(csl[key], bool) or not isinstance(csl[key], (str, int))):
            raise Invalid(f"{key} must be a number or text")
    for key in NAME_FIELDS:
        if key in csl:
            _check_names(key, csl[key])
    for key in DATE_FIELDS:
        if key in csl:
            _check_date(key, csl[key])
    doi = csl.get("DOI")
    if isinstance(doi, str) and doi and not doi.startswith("10."):
        raise Invalid(f"DOI {doi!r} does not start with 10.")
