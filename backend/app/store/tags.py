import sqlite3

from .db import new_id, now, row, rows, tx
from .errors import Invalid, NotFound
from .items import require, touch
from .search import reindex_item


def _clean(name: str) -> str:
    name = (name or "").strip()
    if not name:
        raise Invalid("tag name is empty")
    return name


def ensure(conn: sqlite3.Connection, name: str) -> dict:
    name = _clean(name)
    found = row(conn.execute("SELECT id, name FROM tags WHERE name = ?", (name,)))
    if found:
        return found
    tag_id = new_id()
    conn.execute("INSERT INTO tags(id, name, created_at) VALUES (?, ?, ?)", (tag_id, name, now()))
    return {"id": tag_id, "name": name}


def add(conn: sqlite3.Connection, item_id: str, names: list[str]) -> list[str]:
    with tx(conn):
        require(conn, item_id)
        for name in names:
            tag = ensure(conn, name)
            conn.execute("INSERT OR IGNORE INTO item_tags(item_id, tag_id) VALUES (?, ?)", (item_id, tag["id"]))
        touch(conn, item_id)
        reindex_item(conn, item_id)
    return for_item(conn, item_id)


def remove(conn: sqlite3.Connection, item_id: str, names: list[str]) -> list[str]:
    with tx(conn):
        require(conn, item_id)
        for name in names:
            conn.execute(
                "DELETE FROM item_tags WHERE item_id = ? AND tag_id IN (SELECT id FROM tags WHERE name = ?)",
                (item_id, _clean(name)),
            )
        touch(conn, item_id)
        reindex_item(conn, item_id)
    return for_item(conn, item_id)


def for_item(conn: sqlite3.Connection, item_id: str) -> list[str]:
    return [
        r["name"]
        for r in conn.execute(
            "SELECT t.name FROM item_tags it JOIN tags t ON t.id = it.tag_id WHERE it.item_id = ? "
            "ORDER BY t.name COLLATE NOCASE",
            (item_id,),
        )
    ]


def list_tags(conn: sqlite3.Connection) -> list[dict]:
    return rows(
        conn.execute(
            "SELECT t.id, t.name, COUNT(i.id) AS item_count FROM tags t "
            "LEFT JOIN item_tags it ON it.tag_id = t.id "
            "LEFT JOIN items i ON i.id = it.item_id AND i.trashed_at IS NULL "
            "GROUP BY t.id ORDER BY t.name COLLATE NOCASE"
        )
    )


def _items_of(conn: sqlite3.Connection, tag_id: str) -> list[str]:
    return [r[0] for r in conn.execute("SELECT item_id FROM item_tags WHERE tag_id = ?", (tag_id,))]


def rename(conn: sqlite3.Connection, tag_id: str, name: str) -> dict:
    name = _clean(name)
    with tx(conn):
        if conn.execute("SELECT 1 FROM tags WHERE id = ?", (tag_id,)).fetchone() is None:
            raise NotFound(f"tag {tag_id}")
        other = row(conn.execute("SELECT id FROM tags WHERE name = ? AND id <> ?", (name, tag_id)))
        if other:
            conn.execute(
                "INSERT OR IGNORE INTO item_tags(item_id, tag_id) SELECT item_id, ? FROM item_tags WHERE tag_id = ?",
                (other["id"], tag_id),
            )
            conn.execute("DELETE FROM tags WHERE id = ?", (tag_id,))
            tag_id = other["id"]
        conn.execute("UPDATE tags SET name = ? WHERE id = ?", (name, tag_id))
        for item_id in _items_of(conn, tag_id):
            reindex_item(conn, item_id)
    return {"id": tag_id, "name": name}


def delete(conn: sqlite3.Connection, tag_id: str) -> None:
    with tx(conn):
        item_ids = _items_of(conn, tag_id)
        if conn.execute("DELETE FROM tags WHERE id = ?", (tag_id,)).rowcount == 0:
            raise NotFound(f"tag {tag_id}")
        for item_id in item_ids:
            reindex_item(conn, item_id)
