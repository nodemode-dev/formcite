import sqlite3

from .db import now, rows, tx
from .errors import Invalid
from .items import require

KINDS = ("cites", "related")


def add(conn: sqlite3.Connection, from_id: str, to_id: str, kind: str) -> dict:
    if kind not in KINDS:
        raise Invalid(f"kind must be one of {KINDS}")
    if from_id == to_id:
        raise Invalid("an item cannot relate to itself")
    with tx(conn):
        require(conn, from_id)
        require(conn, to_id)
        conn.execute(
            "INSERT OR IGNORE INTO relations(from_id, to_id, kind, created_at) VALUES (?, ?, ?, ?)",
            (from_id, to_id, kind, now()),
        )
    return {"from_id": from_id, "to_id": to_id, "kind": kind}


def remove(conn: sqlite3.Connection, from_id: str, to_id: str, kind: str) -> bool:
    with tx(conn):
        cur = conn.execute("DELETE FROM relations WHERE from_id = ? AND to_id = ? AND kind = ?", (from_id, to_id, kind))
    return cur.rowcount > 0


def for_item(conn: sqlite3.Connection, item_id: str) -> dict:
    outgoing = rows(
        conn.execute(
            "SELECT r.to_id AS item_id, r.kind, r.created_at, i.title FROM relations r JOIN items i ON i.id = r.to_id "
            "WHERE r.from_id = ? ORDER BY r.created_at",
            (item_id,),
        )
    )
    incoming = rows(
        conn.execute(
            "SELECT r.from_id AS item_id, r.kind, r.created_at, i.title FROM relations r JOIN items i ON i.id = r.from_id "
            "WHERE r.to_id = ? ORDER BY r.created_at",
            (item_id,),
        )
    )
    return {"outgoing": outgoing, "incoming": incoming}
