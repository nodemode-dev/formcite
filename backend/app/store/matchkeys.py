import re
import sqlite3
import unicodedata

from .db import tx

SEP = "\x1f"
SOURCE_SQL = (
    "(i.title || char(31) || COALESCE(CAST(i.year AS TEXT), '') || char(31) || COALESCE(CAST(i.doi AS TEXT), '') "
    "|| char(31) || i.first_creator)"
)
ARTICLES = {"the", "a", "an", "le", "la", "les", "l", "der", "die", "das", "el", "los", "las"}
_DOI_PREFIX = re.compile(r"^(?:https?://)?(?:dx\.)?doi\.org/|^doi:\s*", re.IGNORECASE)
_MARKUP = re.compile(r"<[^>]*>")
_NOT_WORD = re.compile(r"[\W_]+", re.UNICODE)


def fold(text) -> str:
    if text is None:
        return ""
    plain = unicodedata.normalize("NFKD", _MARKUP.sub(" ", str(text)))
    plain = "".join(ch for ch in plain if not unicodedata.combining(ch)).casefold()
    return " ".join(_NOT_WORD.sub(" ", plain).split())


def doi_key(doi) -> str | None:
    if doi is None:
        return None
    text = str(doi).strip()
    while True:
        stripped = _DOI_PREFIX.sub("", text, count=1).strip()
        if stripped == text:
            break
        text = stripped
    text = text.lower()
    return text if text.startswith("10.") and "/" in text else None


def title_words(title) -> str:
    words = fold(title).split()
    if len(words) > 1 and words[0] in ARTICLES:
        words = words[1:]
    return " ".join(words)


def title_key(title, year, author) -> str | None:
    words = title_words(title)
    if not words or year in (None, ""):
        return None
    return f"{words}|{int(year)}|{fold(author)}"


def source(title, year, doi, first_creator) -> str:
    return SEP.join(("" if v is None else str(v)) for v in (title or "", year, doi, first_creator or ""))


def keys(title, year, doi, first_creator) -> tuple[str | None, str | None]:
    return doi_key(doi), title_key(title, year, first_creator)


def refresh(conn: sqlite3.Connection) -> int:
    stale = conn.execute(
        "SELECT i.id, i.title, i.year, i.doi, i.first_creator FROM items i "
        "LEFT JOIN match_keys m ON m.item_id = i.id "
        f"WHERE m.item_id IS NULL OR m.source IS NOT {SOURCE_SQL}"
    ).fetchall()
    if not stale:
        return 0
    with tx(conn):
        _write(conn, stale)
    return len(stale)


def _write(conn: sqlite3.Connection, stale: list) -> None:
    conn.executemany(
        "INSERT INTO match_keys(item_id, doi_key, title_key, source) VALUES (?, ?, ?, ?) "
        "ON CONFLICT(item_id) DO UPDATE SET doi_key = excluded.doi_key, title_key = excluded.title_key, "
        "source = excluded.source",
        [
            (r["id"], *keys(r["title"], r["year"], r["doi"], r["first_creator"]),
             source(r["title"], r["year"], r["doi"], r["first_creator"]))
            for r in stale
        ],
    )
