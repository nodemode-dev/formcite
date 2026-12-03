import sqlite3

BATCH = 1000


def bounds(conn: sqlite3.Connection) -> tuple[int, int]:
    latest = conn.execute("SELECT COALESCE(MAX(seq), 0) FROM sqlite_sequence WHERE name = 'changes'").fetchone()[0]
    oldest = conn.execute("SELECT MIN(seq) FROM changes").fetchone()[0]
    return (latest + 1 if oldest is None else oldest), latest


def behind(conn: sqlite3.Connection, since: int) -> bool:
    oldest, latest = bounds(conn)
    return since > latest or since < oldest - 1


def after(conn: sqlite3.Connection, since: int, limit: int = BATCH) -> list[tuple]:
    return conn.execute(
        "SELECT seq, kind, item_id, ref_id, origin FROM changes WHERE seq > ? ORDER BY seq LIMIT ?", (since, limit)
    ).fetchall()


def version(conn: sqlite3.Connection) -> int:
    return conn.execute("PRAGMA data_version").fetchone()[0]
