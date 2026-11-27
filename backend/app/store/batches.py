import sqlite3

from .db import new_id, now, row, rows, tx
from .errors import Invalid, NotFound

_SELECT = (
    "SELECT b.id, b.source, b.label, b.created_at, COUNT(i.id) AS item_count "
    "FROM batches b LEFT JOIN items i ON i.batch_id = b.id"
)


def create(conn: sqlite3.Connection, source: str, label: str | None = None) -> dict:
    if not (source or "").strip():
        raise Invalid("batch source is empty")
    batch_id = new_id()
    with tx(conn):
        conn.execute(
            "INSERT INTO batches(id, source, label, created_at) VALUES (?, ?, ?, ?)",
            (batch_id, source.strip(), label, now()),
        )
    return get(conn, batch_id)


def get(conn: sqlite3.Connection, batch_id: str) -> dict:
    found = row(conn.execute(f"{_SELECT} WHERE b.id = ? GROUP BY b.id", (batch_id,)))
    if found is None:
        raise NotFound(f"batch {batch_id}")
    return found


def list_batches(conn: sqlite3.Connection) -> list[dict]:
    return rows(conn.execute(f"{_SELECT} GROUP BY b.id ORDER BY b.created_at DESC, b.id"))


def delete(conn: sqlite3.Connection, batch_id: str) -> None:
    with tx(conn):
        if conn.execute("DELETE FROM batches WHERE id = ?", (batch_id,)).rowcount == 0:
            raise NotFound(f"batch {batch_id}")
