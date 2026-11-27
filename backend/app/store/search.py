import re
import sqlite3

from .db import rows, tx

_WORD = re.compile(r"\w+", re.UNICODE)


def fts_query(text: str) -> str:
    words = _WORD.findall(text or "")
    return " ".join(f'"{w}"*' for w in words)


def reindex_item(conn: sqlite3.Connection, item_id: str) -> None:
    conn.execute("DELETE FROM items_fts WHERE item_id = ?", (item_id,))
    item = conn.execute(
        "SELECT id, title, container_title, abstract FROM items WHERE id = ? AND trashed_at IS NULL",
        (item_id,),
    ).fetchone()
    if item is None:
        return
    creators = " ".join(
        " ".join(p for p in (r["given"], r["family"], r["literal"]) if p)
        for r in conn.execute(
            "SELECT family, given, literal FROM creators WHERE item_id = ? ORDER BY role, position", (item_id,)
        )
    )
    notes = "\n".join(r["body"] for r in conn.execute("SELECT body FROM notes WHERE item_id = ?", (item_id,)))
    tags = " ".join(
        r["name"]
        for r in conn.execute(
            "SELECT t.name FROM item_tags it JOIN tags t ON t.id = it.tag_id WHERE it.item_id = ?", (item_id,)
        )
    )
    conn.execute(
        "INSERT INTO items_fts(item_id, title, creators, container_title, abstract, notes, tags) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (item_id, item["title"], creators, item["container_title"], item["abstract"], notes, tags),
    )


def rebuild(conn: sqlite3.Connection) -> int:
    with tx(conn):
        conn.execute("DELETE FROM items_fts")
        ids = [r[0] for r in conn.execute("SELECT id FROM items WHERE trashed_at IS NULL")]
        for item_id in ids:
            reindex_item(conn, item_id)
    return len(ids)


def search(conn: sqlite3.Connection, query: str, *, limit: int = 50, offset: int = 0) -> dict:
    from .items import get_many

    match = fts_query(query)
    if not match:
        return {"items": [], "total": 0, "query": query}
    hits = rows(
        conn.execute(
            "SELECT f.item_id AS id, snippet(items_fts, -1, '[', ']', ' ... ', 12) AS snippet "
            "FROM items_fts f JOIN items i ON i.id = f.item_id "
            "WHERE items_fts MATCH ? AND i.trashed_at IS NULL ORDER BY rank LIMIT ? OFFSET ?",
            (match, limit, offset),
        )
    )
    total = conn.execute(
        "SELECT COUNT(*) FROM items_fts f JOIN items i ON i.id = f.item_id "
        "WHERE items_fts MATCH ? AND i.trashed_at IS NULL",
        (match,),
    ).fetchone()[0]
    items = get_many(conn, [h["id"] for h in hits])
    snippets = {h["id"]: h["snippet"] for h in hits}
    for item in items:
        item["snippet"] = snippets.get(item["id"], "")
    return {"items": items, "total": total, "query": query}
