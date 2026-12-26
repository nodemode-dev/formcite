import re
import sqlite3
from typing import Any

from app.record.fields import DATE_FIELDS, KIND_OF
from app.record.normalize import normalize, validate
from app.services import library
from app.store import items
from app.store.errors import Invalid, NotFound
from app.style import StyleEngineUnavailable, get_engine

DEFAULT_LOCALE = "en-US"
MAX_SENT = 2000
PLAIN_DATE = re.compile(r"\d{4}(-\d{2}(-\d{2})?)?")
YEAR = re.compile(r"(?<!\d)\d{4}(?!\d)")
USUAL = {"en": "en-US", "zh": "zh-CN", "zh-hans": "zh-CN", "zh-hant": "zh-TW", "no": "nb-NO", "iw": "he-IL"}
COMMON = (
    "apa",
    "modern-language-association",
    "chicago-author-date",
    "chicago-notes",
    "ieee",
    "harvard-cite-them-right",
    "nlm-citation-sequence",
    "american-medical-association",
    "nature",
)
FORMTXT = {"apa": "apa", "mla": "modern-language-association", "chicago": "chicago-author-date", "ieee": "ieee"}


def status() -> dict:
    engine = get_engine()
    up = engine.available()
    return {
        "available": up,
        "engine": engine.name,
        "version": engine.version() if up else None,
        "reason": engine.unavailable_reason(),
        "style_count": len(engine.styles()) if up else 0,
    }


def _ready():
    engine = get_engine()
    if not engine.available():
        raise Invalid((engine.unavailable_reason() or "the citation style engine is not available").rstrip("."))
    return engine


def styles() -> dict:
    known = _ready().styles()
    common = [name for name in COMMON if name in known]
    rest = sorted(name for name in known if name not in common)
    return {"common": common, "styles": common + rest, "formtxt": dict(FORMTXT)}


def locales() -> dict:
    return {"default": DEFAULT_LOCALE, "locales": sorted(_ready().locales())}


def resolve(style: str) -> str:
    name = (style or "").strip()
    if not name:
        raise Invalid("no style given")
    known = _ready().styles()
    if name in known:
        return name
    mapped = FORMTXT.get(name.lower())
    if mapped in known:
        return mapped
    raise Invalid(f"unknown style {name!r}; ./formcite cli styles --all lists the {len(known)} names")


def resolve_locale(locale: str | None) -> str:
    asked = (locale or DEFAULT_LOCALE).strip().replace("_", "-")
    known = sorted(_ready().locales())
    lower = {code.lower(): code for code in known}
    key = asked.lower()
    language = key.partition("-")[0]
    for code in (key, USUAL.get(key, "").lower(), USUAL.get(language, "").lower(), f"{language}-{language}", language):
        if code in lower:
            return lower[code]
    return next((code for code in known if code.lower().startswith(f"{language}-")), asked) if language else asked


def _date(value: dict) -> dict | None:
    parts = value.get("date-parts")
    if isinstance(parts, list) and parts:
        return {**value, "date-parts": parts[:1]}
    said = str(value.get("raw") or value.get("literal") or "").strip()
    if PLAIN_DATE.fullmatch(said):
        return {"raw": said}
    year = YEAR.search(said)
    return {"date-parts": [[int(year.group())]]} if year else None


def _plain(record: dict) -> dict:
    out = {}
    for key, value in record.items():
        if isinstance(value, dict):
            value = _date(value) if key in DATE_FIELDS else None
        elif isinstance(value, list) and not all(isinstance(v, dict) for v in value):
            value = ", ".join(v for v in value if isinstance(v, str)) if key in KIND_OF else None
        elif isinstance(value, (bool, float)):
            value = None
        if value is not None:
            out[key] = value
    return out


def _render(style: str, records: list[dict], citations: list[dict], locale: str | None) -> dict:
    engine = _ready()
    name = resolve(style)
    try:
        return engine.render(name, [_plain(r) for r in records], citations, resolve_locale(locale))
    except StyleEngineUnavailable as exc:
        raise Invalid(str(exc).rstrip(".")) from exc
    except ValueError as exc:
        raise Invalid(str(exc)) from exc


def _ids(ids: list[str]) -> list[str]:
    out = list(dict.fromkeys(str(i).strip() for i in ids or [] if str(i).strip()))
    if not out:
        raise Invalid("no item ids given")
    return out


def _sent(raw: list[dict] | None) -> dict[str, dict]:
    if raw is not None and not isinstance(raw, list):
        raise Invalid("items must be a list of CSL-JSON items")
    if len(raw or []) > MAX_SENT:
        raise Invalid(f"at most {MAX_SENT} items can be sent with one call")
    out: dict[str, dict] = {}
    for n, one in enumerate(raw or [], 1):
        try:
            record = normalize(one)
            validate(record)
        except Invalid as exc:
            raise Invalid(f"sent item {n}: {exc}") from exc
        record_id = str(one.get("id") or "").strip() or f"sent-{n}"
        if record_id in out:
            raise Invalid(f"sent items repeat the id {record_id!r}")
        out[record_id] = {"type": "document", **record, "id": record_id}
    return out


def _records(conn: sqlite3.Connection, ids: list[str], sent: dict[str, dict] | None = None) -> list[dict]:
    sent = sent or {}
    wanted = _ids(ids or list(sent))
    held = {f["id"]: items.to_csl(f) for f in items.get_many(conn, [i for i in wanted if i not in sent])}
    missing = [i for i in wanted if i not in sent and i not in held]
    if missing:
        raise NotFound(f"item {', '.join(missing)}")
    return [sent[i] if i in sent else held[i] for i in wanted]


def _cite_entry(item_id: str, locator: Any) -> dict:
    entry: dict[str, Any] = {"id": item_id}
    if isinstance(locator, dict):
        if locator.get("locator"):
            entry["locator"] = str(locator["locator"])
        if locator.get("label"):
            entry["label"] = str(locator["label"])
    elif locator not in (None, ""):
        entry["locator"] = str(locator)
    return entry


def _group(ids: list[str], locators: dict | None) -> list[dict]:
    if locators is not None and not isinstance(locators, dict):
        raise Invalid("locators must map an item id to a locator")
    unknown = [k for k in locators or {} if k not in ids]
    if unknown:
        raise Invalid(f"a locator names an item that is not cited: {', '.join(unknown)}")
    return [{"items": [_cite_entry(i, (locators or {}).get(i)) for i in ids]}]


def _head(out: dict) -> dict:
    return {"engine": out.get("engine"), "style": out.get("style"), "locale": out.get("locale")}


def _bib(entries: list[dict]) -> dict:
    return {
        "entries": entries,
        "text": "\n".join(e["text"] for e in entries),
        "html": "<div class=\"csl-bib-body\">" + "".join(f"<div class=\"csl-entry\">{e['html']}</div>" for e in entries) + "</div>",
    }


def cite(conn: sqlite3.Connection, ids: list[str] | None, style: str, locale: str = DEFAULT_LOCALE, *,
         locators: dict | None = None, sent: list[dict] | None = None) -> dict:
    records = _records(conn, ids, _sent(sent))
    order = [r["id"] for r in records]
    out = _render(style, records, _group(order, locators), locale)
    first = (out.get("citations") or [{"text": "", "html": ""}])[0]
    return {**_head(out), "ids": order, "text": first["text"], "html": first["html"]}


def bibliography(conn: sqlite3.Connection, ids: list[str] | None, style: str, locale: str = DEFAULT_LOCALE, *,
                 sent: list[dict] | None = None) -> dict:
    out = _render(style, _records(conn, ids, _sent(sent)), [], locale)
    return {**_head(out), **_bib(out.get("bibliography") or [])}


def preview(csl_list: list[dict], style: str, locale: str = DEFAULT_LOCALE) -> dict:
    if not isinstance(csl_list, list) or not csl_list:
        raise Invalid("preview needs a non-empty list of CSL-JSON items")
    records = []
    for n, raw in enumerate(csl_list, 1):
        if not isinstance(raw, dict):
            raise Invalid(f"preview item {n} is not a CSL-JSON object")
        records.append({**raw, "id": str(raw.get("id") or f"preview-{n}")})
    order = list(dict.fromkeys(r["id"] for r in records))
    if len(order) != len(records):
        raise Invalid("preview items repeat an id")
    out = _render(style, records, _group(order, None), locale)
    first = (out.get("citations") or [{"text": "", "html": ""}])[0]
    return {**_head(out), "citation": {"text": first["text"], "html": first["html"]}, **_bib(out.get("bibliography") or [])}


def format_cite(ids: list[str] | None, style: str, locale: str | None = None, locators: dict | None = None,
                sent: list[dict] | None = None) -> dict:
    with library.session() as (_, conn):
        return cite(conn, ids, style, locale or DEFAULT_LOCALE, locators=locators, sent=sent)


def format_bibliography(ids: list[str] | None, style: str, locale: str | None = None, sent: list[dict] | None = None) -> dict:
    with library.session() as (_, conn):
        return bibliography(conn, ids, style, locale or DEFAULT_LOCALE, sent=sent)


def format_both(ids: list[str], style: str, locale: str | None = None) -> dict:
    with library.session() as (_, conn):
        loc = locale or DEFAULT_LOCALE
        return {"citation": cite(conn, ids, style, loc), "bibliography": bibliography(conn, ids, style, loc)}


def document(conn: sqlite3.Connection, citations: list[dict], style: str, locale: str = DEFAULT_LOCALE, *,
             sent: list[dict] | None = None) -> dict:
    if not isinstance(citations, list) or not citations:
        raise Invalid("a document needs a non-empty list of citations")
    groups: list[dict] = []
    cited: list[str] = []
    for n, raw in enumerate(citations, 1):
        if not isinstance(raw, dict):
            raise Invalid(f"citation {n} is not an object with ids")
        ids = list(dict.fromkeys(str(i).strip() for i in raw.get("ids") or [] if str(i).strip()))
        if not ids:
            raise Invalid(f"citation {n} names no item ids")
        try:
            groups.extend(_group(ids, raw.get("locators")))
        except Invalid as exc:
            raise Invalid(f"citation {n}: {exc}") from exc
        cited.extend(i for i in ids if i not in cited)
    records = _records(conn, cited, _sent(sent))
    out = _render(style, records, groups, locale)
    rendered = out.get("citations") or []
    answers = [
        {"ids": [e["id"] for e in g["items"]], "text": c.get("text", ""), "html": c.get("html", "")}
        for g, c in zip(groups, rendered)
    ]
    return {**_head(out), "citations": answers, "bibliography": _bib(out.get("bibliography") or [])}


def format_document(citations: list[dict], style: str, locale: str | None = None, sent: list[dict] | None = None) -> dict:
    with library.session() as (_, conn):
        return document(conn, citations, style, locale or DEFAULT_LOCALE, sent=sent)


def format_with_style(ids: list[str], style_xml: str, locale: str | None = None) -> dict:
    if not isinstance(style_xml, str) or not style_xml.strip():
        raise Invalid("no style file text given")
    engine = _ready()
    with library.session() as (_, conn):
        records = _records(conn, ids)
    order = [r["id"] for r in records]
    try:
        out = engine.render_with_style(style_xml, [_plain(r) for r in records],_group(order, None), resolve_locale(locale))
    except StyleEngineUnavailable as exc:
        raise Invalid(str(exc).rstrip(".")) from exc
    except ValueError as exc:
        raise Invalid(str(exc)) from exc
    first = (out.get("citations") or [{"text": "", "html": ""}])[0]
    head = _head(out)
    return {
        "citation": {**head, "ids": order, "text": first["text"], "html": first["html"]},
        "bibliography": {**head, **_bib(out.get("bibliography") or [])},
    }
