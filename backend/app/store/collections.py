import sqlite3

from .db import new_id, now, row, rows, tx
from .errors import Invalid, NotFound
from .items import require

_SELECT = (
    "SELECT c.id, c.parent_id, c.name, c.position, c.created_at, "
    "(SELECT COUNT(*) FROM collection_items ci JOIN items i ON i.id = ci.item_id "
    "WHERE ci.collection_id = c.id AND i.trashed_at IS NULL) AS item_count FROM collections c"
)


def get(conn: sqlite3.Connection, collection_id: str) -> dict:
    found = row(conn.execute(f"{_SELECT} WHERE c.id = ?", (collection_id,)))
    if found is None:
        raise NotFound(f"collection {collection_id}")
    return found


def _next_position(conn: sqlite3.Connection, parent_id: str | None) -> int:
    return conn.execute(
        "SELECT COALESCE(MAX(position) + 1, 0) FROM collections WHERE parent_id IS ?", (parent_id,)
    ).fetchone()[0]


def _ancestors(conn: sqlite3.Connection, collection_id: str) -> list[str]:
    return [
        r[0]
        for r in conn.execute(
            "WITH RECURSIVE up(id, parent_id) AS (SELECT id, parent_id FROM collections WHERE id = ? "
            "UNION SELECT c.id, c.parent_id FROM collections c JOIN up ON c.id = up.parent_id) SELECT id FROM up",
            (collection_id,),
        )
    ]


def create(conn: sqlite3.Connection, name: str, *, parent_id: str | None = None) -> dict:
    name = (name or "").strip()
    if not name:
        raise Invalid("collection name is empty")
    collection_id = new_id()
    with tx(conn):
        if parent_id is not None:
            get(conn, parent_id)
        conn.execute(
            "INSERT INTO collections(id, parent_id, name, position, created_at) VALUES (?, ?, ?, ?, ?)",
            (collection_id, parent_id, name, _next_position(conn, parent_id), now()),
        )
    return get(conn, collection_id)


def rename(conn: sqlite3.Connection, collection_id: str, name: str) -> dict:
    name = (name or "").strip()
    if not name:
        raise Invalid("collection name is empty")
    with tx(conn):
        get(conn, collection_id)
        conn.execute("UPDATE collections SET name = ? WHERE id = ?", (name, collection_id))
    return get(conn, collection_id)


def move(conn: sqlite3.Connection, collection_id: str, *, parent_id: str | None, position: int | None = None) -> dict:
    with tx(conn):
        get(conn, collection_id)
        if parent_id is not None:
            get(conn, parent_id)
            if collection_id in _ancestors(conn, parent_id):
                raise Invalid("a collection cannot move inside itself")
        siblings = [
            r[0]
            for r in conn.execute(
                "SELECT id FROM collections WHERE parent_id IS ? AND id <> ? ORDER BY position, name", (parent_id, collection_id)
            )
        ]
        index = len(siblings) if position is None else max(0, min(int(position), len(siblings)))
        siblings.insert(index, collection_id)
        conn.execute("UPDATE collections SET parent_id = ? WHERE id = ?", (parent_id, collection_id))
        conn.executemany("UPDATE collections SET position = ? WHERE id = ?", [(n, s) for n, s in enumerate(siblings)])
    return get(conn, collection_id)


def delete(conn: sqlite3.Connection, collection_id: str) -> None:
    with tx(conn):
        if conn.execute("DELETE FROM collections WHERE id = ?", (collection_id,)).rowcount == 0:
            raise NotFound(f"collection {collection_id}")


def list_collections(conn: sqlite3.Connection) -> list[dict]:
    return rows(conn.execute(f"{_SELECT} ORDER BY c.parent_id IS NOT NULL, c.parent_id, c.position, c.name"))


def tree(conn: sqlite3.Connection) -> list[dict]:
    flat = list_collections(conn)
    by_id = {c["id"]: {**c, "children": []} for c in flat}
    roots = []
    for c in flat:
        node = by_id[c["id"]]
        parent = by_id.get(c["parent_id"]) if c["parent_id"] else None
        (parent["children"] if parent else roots).append(node)
    for node in by_id.values():
        node["children"].sort(key=lambda n: (n["position"], n["name"].lower()))
    roots.sort(key=lambda n: (n["position"], n["name"].lower()))
    return roots


def add_items(conn: sqlite3.Connection, collection_id: str, item_ids: list[str]) -> dict:
    with tx(conn):
        get(conn, collection_id)
        start = conn.execute(
            "SELECT COALESCE(MAX(position) + 1, 0) FROM collection_items WHERE collection_id = ?", (collection_id,)
        ).fetchone()[0]
        stamp = now()
        for n, item_id in enumerate(item_ids):
            require(conn, item_id)
            conn.execute(
                "INSERT OR IGNORE INTO collection_items(collection_id, item_id, position, added_at) VALUES (?, ?, ?, ?)",
                (collection_id, item_id, start + n, stamp),
            )
    return get(conn, collection_id)


def remove_items(conn: sqlite3.Connection, collection_id: str, item_ids: list[str]) -> dict:
    with tx(conn):
        get(conn, collection_id)
        conn.executemany(
            "DELETE FROM collection_items WHERE collection_id = ? AND item_id = ?",
            [(collection_id, item_id) for item_id in item_ids],
        )
    return get(conn, collection_id)


def for_item(conn: sqlite3.Connection, item_id: str) -> list[dict]:
    return rows(
        conn.execute(
            "SELECT c.id, c.parent_id, c.name FROM collection_items ci JOIN collections c ON c.id = ci.collection_id "
            "WHERE ci.item_id = ? ORDER BY c.name COLLATE NOCASE",
            (item_id,),
        )
    )
