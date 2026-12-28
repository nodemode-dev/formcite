import json
import sqlite3

from .db import new_id, now, row, rows, tx
from .errors import Invalid, NotFound
from .items import list_items
from .search import fts_query

TEXT_COLUMNS = {"title": "i.title", "container_title": "i.container_title", "abstract": "i.abstract", "doi": "i.doi", "url": "i.url"}
FIELDS = ("text", "title", "container_title", "abstract", "doi", "url", "creator", "tag", "collection", "type", "year", "added", "has_attachment", "has_note")
OPS = ("contains", "is", "is_not", "gte", "lte")
UNORDERED = ("collection", "has_attachment", "has_note")


def parse_rules(spec, *, stored: bool = False) -> dict:
    if isinstance(spec, str):
        try:
            spec = json.loads(spec)
        except json.JSONDecodeError as exc:
            raise Invalid(f"rules are not valid JSON: {exc}") from exc
    if not isinstance(spec, dict):
        raise Invalid("rules must be an object")
    match = spec.get("match", "all")
    if match not in ("all", "any"):
        raise Invalid("match must be all or any")
    rules = spec.get("rules")
    if not isinstance(rules, list) or not rules:
        raise Invalid("rules must be a non-empty list")
    clean = []
    for n, rule in enumerate(rules):
        if not isinstance(rule, dict):
            raise Invalid(f"rule {n} must be an object")
        field, op = rule.get("field"), rule.get("op", "contains")
        if field not in FIELDS:
            raise Invalid(f"rule {n}: field must be one of {FIELDS}")
        if op not in OPS:
            raise Invalid(f"rule {n}: op must be one of {OPS}")
        value = rule.get("value")
        if not stored and op in ("gte", "lte") and field in UNORDERED:
            raise Invalid(f"rule {n}: {field} has no order, so op must be contains, is or is_not")
        if not stored and field != "text" and isinstance(value, (list, dict)):
            raise Invalid(f"rule {n}: {field} needs one value, not a list or an object")
        clean.append({"field": field, "op": op, "value": value})
    return {"match": match, "rules": clean}


def _compare(column: str, op: str, value) -> tuple[str, list]:
    if op == "contains":
        return f"{column} LIKE ? ESCAPE '\\'", ["%" + str(value).replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"]
    if op == "is":
        return f"{column} = ? COLLATE NOCASE", [value]
    if op == "is_not":
        return f"({column} IS NULL OR {column} <> ? COLLATE NOCASE)", [value]
    if op == "gte":
        return f"{column} >= ?", [value]
    return f"{column} <= ?", [value]


def _negate(op: str, sql: str) -> str:
    return f"NOT ({sql})" if op == "is_not" else sql


def _year(value) -> int:
    try:
        year = int(value)
    except (TypeError, ValueError, OverflowError):
        year = None
    if year is None or year.bit_length() > 63:
        raise Invalid(f"year rule needs a whole number, not {value!r:.40}")
    return year


def _creator(op: str, value) -> tuple[str, list]:
    if op == "contains":
        return _compare("COALESCE(c.family, '') || ' ' || COALESCE(c.given, '') || ' ' || COALESCE(c.literal, '')", op, value)
    if op in ("gte", "lte"):
        return _compare("COALESCE(c.family, c.literal, c.given) COLLATE NOCASE", op, value)
    names = (
        "COALESCE(c.family, c.literal, c.given), c.literal, c.family || ' ' || c.given, "
        "c.given || ' ' || c.family, c.family || ', ' || c.given"
    )
    return f"? COLLATE NOCASE IN ({names})", [str(value).strip()]


def _clause(rule: dict) -> tuple[str, list]:
    field, op, value = rule["field"], rule["op"], rule["value"]
    if field == "text":
        query = fts_query(str(value or ""))
        if not query:
            raise Invalid("text rule needs at least one word")
        return _negate(op, "i.id IN (SELECT item_id FROM items_fts WHERE items_fts MATCH ?)"), [query]
    if field in TEXT_COLUMNS:
        return _compare(TEXT_COLUMNS[field], op, value)
    if field == "type":
        return _compare("i.type", op, value)
    if field == "year":
        return _compare("i.year", "is" if op == "contains" else op, _year(value))
    if field == "added":
        return _compare("i.created_at", "is" if op == "contains" else op, str(value))
    if field == "creator":
        inner, params = _creator(op, value)
        return _negate(op, f"i.id IN (SELECT c.item_id FROM creators c WHERE {inner})"), params
    if field == "tag":
        inner, params = _compare("t.name", "is" if op == "is_not" else op, value)
        return _negate(op, f"i.id IN (SELECT it.item_id FROM item_tags it JOIN tags t ON t.id = it.tag_id WHERE {inner})"), params
    if field == "collection":
        return _negate(op, "i.id IN (SELECT item_id FROM collection_items WHERE collection_id = ?)"), [value]
    table = "attachments" if field == "has_attachment" else "notes"
    sql = f"EXISTS (SELECT 1 FROM {table} x WHERE x.item_id = i.id)"
    wanted = value in (True, 1, "true", "yes", None)
    return (sql if wanted != (op == "is_not") else f"NOT {sql}"), []


def compile_rules(spec, *, stored: bool = False) -> tuple[str, list]:
    parsed = parse_rules(spec, stored=stored)
    parts, params = [], []
    for n, rule in enumerate(parsed["rules"]):
        sql, extra = _clause(rule)
        if any(isinstance(p, (list, dict)) or (isinstance(p, int) and p.bit_length() > 63) for p in extra):
            raise Invalid(f"rule {n}: {rule['field']} cannot be compared with {rule['value']!r:.40}")
        parts.append(f"({sql})")
        params.extend(extra)
    joiner = " AND " if parsed["match"] == "all" else " OR "
    return "(" + joiner.join(parts) + ")", params


def run_rules(
    conn: sqlite3.Connection, spec, *, stored: bool = False, sort: str = "updated", descending: bool = True, limit: int = 50, offset: int = 0
) -> dict:
    return list_items(conn, where=compile_rules(spec, stored=stored), sort=sort, descending=descending, limit=limit, offset=offset)


def _load(found: dict) -> dict:
    found["rules"] = json.loads(found["rules"])
    return found


def get(conn: sqlite3.Connection, search_id: str) -> dict:
    found = row(conn.execute("SELECT * FROM saved_searches WHERE id = ?", (search_id,)))
    if found is None:
        raise NotFound(f"saved search {search_id}")
    return _load(found)


def create(conn: sqlite3.Connection, name: str, rules) -> dict:
    name = (name or "").strip()
    if not name:
        raise Invalid("saved search name is empty")
    parsed = parse_rules(rules)
    compile_rules(parsed)
    search_id = new_id()
    stamp = now()
    with tx(conn):
        conn.execute(
            "INSERT INTO saved_searches(id, name, rules, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            (search_id, name, json.dumps(parsed), stamp, stamp),
        )
    return get(conn, search_id)


def update(conn: sqlite3.Connection, search_id: str, *, name: str | None = None, rules=None) -> dict:
    with tx(conn):
        current = get(conn, search_id)
        new_name = current["name"] if name is None else name.strip()
        if not new_name:
            raise Invalid("saved search name is empty")
        parsed = current["rules"]
        if rules is not None:
            parsed = parse_rules(rules)
            compile_rules(parsed)
        conn.execute(
            "UPDATE saved_searches SET name = ?, rules = ?, updated_at = ? WHERE id = ?",
            (new_name, json.dumps(parsed), now(), search_id),
        )
    return get(conn, search_id)


def delete(conn: sqlite3.Connection, search_id: str) -> None:
    with tx(conn):
        if conn.execute("DELETE FROM saved_searches WHERE id = ?", (search_id,)).rowcount == 0:
            raise NotFound(f"saved search {search_id}")


def list_searches(conn: sqlite3.Connection) -> list[dict]:
    return [_load(r) for r in rows(conn.execute("SELECT * FROM saved_searches ORDER BY name COLLATE NOCASE"))]


def run(conn: sqlite3.Connection, search_id: str, *, sort: str = "updated", descending: bool = True, limit: int = 50, offset: int = 0) -> dict:
    found = get(conn, search_id)
    result = run_rules(conn, found["rules"], stored=True, sort=sort, descending=descending, limit=limit, offset=offset)
    result["search"] = {"id": found["id"], "name": found["name"]}
    return result
