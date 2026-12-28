import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.store.libraries import Library
from app.store.search import fts_query

from .db import BUSY_TIMEOUT_MS, now, row, rows, tx
from .errors import Invalid

FILE_NAME = "filetext.sqlite"
READER = 1
IS_PDF = "(lower(a.mime) = 'application/pdf' OR lower(a.name) LIKE '%.pdf')"
SCHEMA = f"""
BEGIN IMMEDIATE;
DROP TABLE IF EXISTS files;
DROP TABLE IF EXISTS pieces;
DROP TABLE IF EXISTS passages;
CREATE TABLE files(
  sha256 TEXT PRIMARY KEY,
  state TEXT NOT NULL CHECK(state IN ('read', 'unreadable')),
  reason TEXT,
  pages INTEGER NOT NULL DEFAULT 0,
  paragraphs INTEGER NOT NULL DEFAULT 0,
  truncated INTEGER NOT NULL DEFAULT 0,
  read_at TEXT NOT NULL
);
CREATE TABLE pieces(
  id INTEGER PRIMARY KEY,
  sha256 TEXT NOT NULL,
  n INTEGER NOT NULL,
  page INTEGER NOT NULL,
  UNIQUE(sha256, n)
);
CREATE VIRTUAL TABLE passages USING fts5(text, tokenize = 'unicode61 remove_diacritics 2');
PRAGMA user_version = {READER};
COMMIT;
"""
LINKED = (
    "(SELECT a.item_id, a.sha256, MIN(a.id) AS attachment_id FROM lib.attachments a "
    "JOIN lib.items i ON i.id = a.item_id "
    f"WHERE i.trashed_at IS NULL AND {IS_PDF} GROUP BY a.item_id, a.sha256)"
)


def path(library: Library) -> Path:
    return library.root / FILE_NAME


def _connect(library: Library) -> sqlite3.Connection:
    conn = sqlite3.connect(path(library), isolation_level=None, timeout=BUSY_TIMEOUT_MS / 1000)
    try:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        if conn.execute("PRAGMA user_version").fetchone()[0] != READER:
            conn.executescript(SCHEMA)
    except BaseException:
        conn.close()
        raise
    return conn


def _discard(library: Library) -> None:
    for tail in ("", "-wal", "-shm"):
        Path(f"{path(library)}{tail}").unlink(missing_ok=True)


@contextmanager
def session(library: Library) -> Iterator[sqlite3.Connection]:
    try:
        try:
            conn = _connect(library)
        except sqlite3.OperationalError:
            raise
        except sqlite3.DatabaseError:
            _discard(library)
            conn = _connect(library)
    except (sqlite3.Error, OSError) as exc:
        raise Invalid("FormCite could not open its store of PDF text for this library.") from exc
    try:
        yield conn
    finally:
        conn.close()


def get(conn: sqlite3.Connection, sha256: str) -> dict | None:
    return row(conn.execute("SELECT * FROM files WHERE sha256 = ?", (sha256,)))


def states(conn: sqlite3.Connection) -> dict[str, str]:
    return {r["sha256"]: r["state"] for r in conn.execute("SELECT sha256, state FROM files")}


def _drop(conn: sqlite3.Connection, sha256: str) -> None:
    conn.execute("DELETE FROM passages WHERE rowid IN (SELECT id FROM pieces WHERE sha256 = ?)", (sha256,))
    conn.execute("DELETE FROM pieces WHERE sha256 = ?", (sha256,))
    conn.execute("DELETE FROM files WHERE sha256 = ?", (sha256,))


def keep(conn: sqlite3.Connection, sha256: str, found: dict) -> None:
    with tx(conn):
        _drop(conn, sha256)
        for n, (page, text) in enumerate(found["paragraphs"]):
            made = conn.execute("INSERT INTO pieces(sha256, n, page) VALUES (?, ?, ?)", (sha256, n, page))
            conn.execute("INSERT INTO passages(rowid, text) VALUES (?, ?)", (made.lastrowid, text))
        conn.execute(
            "INSERT INTO files(sha256, state, pages, paragraphs, truncated, read_at) VALUES (?, 'read', ?, ?, ?, ?)",
            (sha256, found["pages"], len(found["paragraphs"]), int(found["truncated"]), now()),
        )


def refuse(conn: sqlite3.Connection, sha256: str, reason: str) -> None:
    with tx(conn):
        _drop(conn, sha256)
        conn.execute(
            "INSERT INTO files(sha256, state, reason, read_at) VALUES (?, 'unreadable', ?, ?)", (sha256, reason, now())
        )


def forget(library: Library, hashes: list[str]) -> None:
    if not hashes or not path(library).is_file():
        return
    try:
        with session(library) as conn, tx(conn):
            for sha256 in hashes:
                _drop(conn, sha256)
    except (Invalid, sqlite3.Error):
        return


def pages(conn: sqlite3.Connection, sha256: str, start: int, count: int) -> list[dict]:
    return rows(
        conn.execute(
            "SELECT p.n, p.page, t.text FROM pieces p JOIN passages t ON t.rowid = p.id "
            "WHERE p.sha256 = ? AND p.n >= ? ORDER BY p.n LIMIT ?",
            (sha256, start, count),
        )
    )


def search(conn: sqlite3.Connection, library: Library, text: str, limit: int, offset: int) -> dict:
    match = fts_query(text)
    if not match:
        return {"total": 0, "hits": []}
    conn.execute("ATTACH DATABASE ? AS lib", (str(library.db_path),))
    source = f"FROM passages JOIN pieces p ON p.id = passages.rowid JOIN {LINKED} l ON l.sha256 = p.sha256 WHERE passages MATCH ?"
    total = conn.execute(f"SELECT COUNT(*) {source}", (match,)).fetchone()[0]
    hits = rows(
        conn.execute(
            "SELECT l.item_id, l.attachment_id, p.page, p.n AS paragraph, "
            f"snippet(passages, 0, '[', ']', ' ... ', 40) AS snippet {source} "
            "ORDER BY passages.rank, p.id, l.item_id LIMIT ? OFFSET ?",
            (match, limit, offset),
        )
    )
    return {"total": total, "hits": hits}
