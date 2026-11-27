import sqlite3

from app.store import items, matchkeys


def _live(conn: sqlite3.Connection, column: str, value: str) -> list[dict]:
    return [
        dict(r)
        for r in conn.execute(
            f"SELECT m.item_id, m.doi_key FROM match_keys m JOIN items i ON i.id = m.item_id "
            f"WHERE m.{column} = ? AND i.trashed_at IS NULL ORDER BY i.created_at, i.rowid",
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


def _buckets(conn: sqlite3.Connection, column: str) -> list[list[dict]]:
    found: dict[str, list[dict]] = {}
    for r in conn.execute(
        f"SELECT m.item_id, m.doi_key, m.{column} AS k FROM match_keys m JOIN items i ON i.id = m.item_id "
        f"WHERE i.trashed_at IS NULL AND m.{column} IN (SELECT m2.{column} FROM match_keys m2 "
        f"JOIN items i2 ON i2.id = m2.item_id WHERE i2.trashed_at IS NULL AND m2.{column} IS NOT NULL "
        f"GROUP BY m2.{column} HAVING COUNT(*) > 1)"
    ):
        found.setdefault(r["k"], []).append(dict(r))
    return list(found.values())


def groups(conn: sqlite3.Connection) -> list[list[str]]:
    matchkeys.refresh(conn)
    parent: dict[str, str] = {}

    def root(x: str) -> str:
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def join(ids: list[str]) -> None:
        for other in ids[1:]:
            parent[root(other)] = root(ids[0])

    for bucket in _buckets(conn, "doi_key"):
        join([r["item_id"] for r in bucket])
    for bucket in _buckets(conn, "title_key"):
        dois = {r["doi_key"] for r in bucket if r["doi_key"]}
        if len(dois) <= 1:
            join([r["item_id"] for r in bucket])
        else:
            join([r["item_id"] for r in bucket if not r["doi_key"]])
    sets: dict[str, list[str]] = {}
    for item_id in parent:
        sets.setdefault(root(item_id), []).append(item_id)
    multi = [s for s in sets.values() if len(s) > 1]
    if not multi:
        return []
    order = {
        r[0]: (r[1], r[2])
        for r in conn.execute(
            f"SELECT id, created_at, rowid FROM items WHERE id IN ({','.join('?' * len(parent))})", list(parent)
        )
    }
    out = [sorted(s, key=order.__getitem__) for s in multi]
    return sorted(out, key=lambda s: order[s[0]])
