import sqlite3

from .db import new_id, now, row, rows, tx
from .errors import Invalid, NotFound
from .items import require, touch

MODES = ("copy", "move", "link")


def record(
    conn: sqlite3.Connection,
    item_id: str,
    *,
    sha256: str,
    name: str,
    mime: str,
    size: int,
    mode: str,
    rel_path: str | None,
    source_path: str | None,
) -> dict:
    if mode not in MODES:
        raise Invalid(f"mode must be one of {MODES}")
    if mode == "link" and not source_path:
        raise Invalid("a linked attachment needs source_path")
    if mode != "link" and not rel_path:
        raise Invalid("a copied or moved attachment needs rel_path")
    attachment_id = new_id()
    with tx(conn):
        require(conn, item_id)
        conn.execute(
            "INSERT INTO attachments(id, item_id, sha256, name, mime, size, mode, rel_path, source_path, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (attachment_id, item_id, sha256, name, mime, int(size), mode, rel_path, source_path, now()),
        )
        touch(conn, item_id)
    return get(conn, attachment_id)


def get(conn: sqlite3.Connection, attachment_id: str) -> dict:
    found = row(conn.execute("SELECT * FROM attachments WHERE id = ?", (attachment_id,)))
    if found is None:
        raise NotFound(f"attachment {attachment_id}")
    return found


def for_item(conn: sqlite3.Connection, item_id: str) -> list[dict]:
    return rows(conn.execute("SELECT * FROM attachments WHERE item_id = ? ORDER BY created_at, id", (item_id,)))


def by_sha256(conn: sqlite3.Connection, sha256: str) -> list[dict]:
    return rows(conn.execute("SELECT * FROM attachments WHERE sha256 = ? ORDER BY created_at, id", (sha256,)))


def remove(conn: sqlite3.Connection, attachment_id: str) -> dict:
    with tx(conn):
        found = get(conn, attachment_id)
        conn.execute("DELETE FROM attachments WHERE id = ?", (attachment_id,))
        touch(conn, found["item_id"])
    return found
