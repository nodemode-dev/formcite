import sqlite3

from .db import new_id, now, row, rows, tx
from .errors import NotFound
from .items import require, touch
from .search import reindex_item


def get(conn: sqlite3.Connection, note_id: str) -> dict:
    found = row(conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)))
    if found is None:
        raise NotFound(f"note {note_id}")
    return found


def create(conn: sqlite3.Connection, item_id: str, body: str) -> dict:
    note_id = new_id()
    stamp = now()
    with tx(conn):
        require(conn, item_id)
        conn.execute(
            "INSERT INTO notes(id, item_id, body, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            (note_id, item_id, body or "", stamp, stamp),
        )
        touch(conn, item_id)
        reindex_item(conn, item_id)
    return get(conn, note_id)


def update(conn: sqlite3.Connection, note_id: str, body: str) -> dict:
    with tx(conn):
        note = get(conn, note_id)
        conn.execute("UPDATE notes SET body = ?, updated_at = ? WHERE id = ?", (body or "", now(), note_id))
        touch(conn, note["item_id"])
        reindex_item(conn, note["item_id"])
    return get(conn, note_id)


def delete(conn: sqlite3.Connection, note_id: str) -> None:
    with tx(conn):
        note = get(conn, note_id)
        conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        touch(conn, note["item_id"])
        reindex_item(conn, note["item_id"])


def for_item(conn: sqlite3.Connection, item_id: str) -> list[dict]:
    return rows(conn.execute("SELECT * FROM notes WHERE item_id = ? ORDER BY created_at, id", (item_id,)))
