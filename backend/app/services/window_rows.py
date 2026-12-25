import json
import sqlite3

from app.services.library import session
from app.store import search
from app.store.errors import Invalid, NotFound

SCOPES = ("all", "unfiled", "collection", "tag", "batch")
SORTS = {
    "title": "i.title COLLATE NOCASE",
    "creator": "i.first_creator COLLATE NOCASE",
    "year": "i.year IS NULL, i.year",
    "type": "i.type",
    "added": "i.created_at",
    "updated": "i.updated_at",
}
MAX_LIMIT = 500

LEAD_ROLE = "(SELECT r.role FROM creators r WHERE r.item_id = i.id ORDER BY r.role <> 'author', r.rowid LIMIT 1)"
COLUMNS = (
    "SELECT i.id, i.type, i.title, i.first_creator, i.year, i.container_title, i.created_at, i.updated_at, "
    f"(SELECT COUNT(*) FROM creators c WHERE c.item_id = i.id AND c.role = {LEAD_ROLE}) AS n_authors, "
    f"(SELECT COALESCE(c.family, c.literal, '') FROM creators c WHERE c.item_id = i.id AND c.role = {LEAD_ROLE} "
    "AND c.position = 1) AS second, "
    "(SELECT COUNT(*) FROM attachments a WHERE a.item_id = i.id) AS n_attachments, "
    "(SELECT json_group_array(t.name) FROM (SELECT t.name FROM item_tags it JOIN tags t ON t.id = it.tag_id "
    "WHERE it.item_id = i.id ORDER BY t.name COLLATE NOCASE) t) AS tag_names "
    "FROM items i"
)


def _creator(first: str, count: int, second: str | None) -> str:
    if not first:
        return ""
    if count == 2 and second:
        return f"{first} and {second}"
    if count > 2:
        return f"{first} et al."
    return first


def _row(r: sqlite3.Row) -> dict:
    return {
        "id": r["id"],
        "type": r["type"],
        "title": r["title"],
        "creator": _creator(r["first_creator"], r["n_authors"], r["second"]),
        "year": r["year"],
        "container": r["container_title"],
        "added": r["created_at"],
        "updated": r["updated_at"],
        "attachments": r["n_attachments"],
        "tags": json.loads(r["tag_names"] or "[]"),
    }


def _where(scope: str, scope_id: str | None, q: str | None) -> tuple[list[str], list]:
    if scope not in SCOPES:
        raise Invalid(f"scope must be one of {', '.join(SCOPES)}")
    clauses, args = ["i.trashed_at IS NULL"], []
    if scope in ("collection", "tag", "batch") and not scope_id:
        raise Invalid(f"scope {scope} needs an id")
    if scope == "unfiled":
        clauses.append("NOT EXISTS (SELECT 1 FROM collection_items ci WHERE ci.item_id = i.id)")
    elif scope == "collection":
        clauses.append("i.id IN (SELECT ci.item_id FROM collection_items ci WHERE ci.collection_id = ?)")
        args.append(scope_id)
    elif scope == "tag":
        clauses.append("i.id IN (SELECT it.item_id FROM item_tags it WHERE it.tag_id = ?)")
        args.append(scope_id)
    elif scope == "batch":
        clauses.append("i.batch_id = ?")
        args.append(scope_id)
    text = (q or "").strip()
    if text:
        match = search.fts_query(text)
        if not match:
            clauses.append("0")
        else:
            clauses.append("i.id IN (SELECT f.item_id FROM items_fts f WHERE items_fts MATCH ?)")
            args.append(match)
    return clauses, args


def rows(
    conn: sqlite3.Connection,
    *,
    scope: str = "all",
    scope_id: str | None = None,
    q: str | None = None,
    sort: str = "title",
    desc: bool = False,
    offset: int = 0,
    limit: int = 200,
) -> dict:
    if sort not in SORTS:
        raise Invalid(f"sort must be one of {', '.join(SORTS)}")
    if offset < 0:
        raise Invalid("offset must not be negative")
    if limit < 1 or limit > MAX_LIMIT:
        raise Invalid(f"limit must be between 1 and {MAX_LIMIT}")
    clauses, args = _where(scope, scope_id, q)
    where = " WHERE " + " AND ".join(clauses)
    total = conn.execute("SELECT COUNT(*) FROM items i" + where, args).fetchone()[0]
    direction = "DESC" if desc else "ASC"
    order = f" ORDER BY {SORTS[sort]} {direction}, i.id {direction} LIMIT ? OFFSET ?"
    found = conn.execute(COLUMNS + where + order, [*args, limit, offset]).fetchall()
    return {"total": total, "offset": offset, "rows": [_row(r) for r in found]}


def position(
    conn: sqlite3.Connection,
    item_id: str,
    *,
    scope: str = "all",
    scope_id: str | None = None,
    q: str | None = None,
    sort: str = "title",
    desc: bool = False,
    include_trashed: bool = False,
) -> dict:
    if sort not in SORTS:
        raise Invalid(f"sort must be one of {', '.join(SORTS)}")
    if conn.execute("SELECT 1 FROM items WHERE id = ?", (item_id,)).fetchone() is None:
        raise NotFound(f"no item {item_id}")
    clauses, args = _where(scope, scope_id, q)
    where = " WHERE " + " AND ".join(clauses)
    total = conn.execute("SELECT COUNT(*) FROM items i" + where, args).fetchone()[0]
    direction = "DESC" if desc else "ASC"
    ranked_where, ranked_args = where, args
    if include_trashed:
        ranked_where = " WHERE " + " AND ".join(["(i.trashed_at IS NULL OR i.id = ?)", *clauses[1:]])
        ranked_args = [item_id, *args]
    ranked = (
        f"SELECT n FROM (SELECT i.id AS id, ROW_NUMBER() OVER (ORDER BY {SORTS[sort]} {direction}, "
        f"i.id {direction}) - 1 AS n FROM items i{ranked_where}) WHERE id = ?"
    )
    found = conn.execute(ranked, [*ranked_args, item_id]).fetchone()
    answer = {"index": found[0] if found else -1, "total": total}
    if include_trashed:
        answer["include_trashed"] = True
    return answer


def row_position(item_id: str, **kwargs) -> dict:
    with session() as (_, conn):
        return position(conn, item_id, **kwargs)


def row(conn: sqlite3.Connection, item_id: str) -> dict:
    found = conn.execute(COLUMNS + " WHERE i.id = ?", (item_id,)).fetchone()
    if found is None:
        raise NotFound(f"no item {item_id}")
    return _row(found)


def list_rows(**kwargs) -> dict:
    with session() as (_, conn):
        return rows(conn, **kwargs)


def one_row(item_id: str) -> dict:
    with session() as (_, conn):
        return row(conn, item_id)
