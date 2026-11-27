import sqlite3

from app.store import items, matchkeys


def _live(conn: sqlite3.Connection, column: str, value: str) -> list[dict]:
    return [
        dict(r)
        for r in conn.execute(
            f"SELECT m.item_id, m.doi_key FROM match_keys m JOIN items i ON i.id = m.item_id "
            f"WHERE m.{column} = ? AND i.trashed_at IS NULL ORDER BY i.created_at, i.id",
            (value,),
        )
    ]


def find_for(conn: sqlite3.Connection, csl: dict) -> list[str]:
    fields = items.from_csl(csl)
    doi, title = matchkeys.keys(fields["title"], fields["year"], fields["doi"], fields["first_creator"])
    matchkeys.refresh(conn)
    if doi:
        found = _live(conn, "doi_key", doi)
        if found:
            return [r["item_id"] for r in found]
    if title:
        return [r["item_id"] for r in _live(conn, "title_key", title) if not (doi and r["doi_key"] and r["doi_key"] != doi)]
    return []
