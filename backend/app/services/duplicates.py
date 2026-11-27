import sqlite3

from app.services import library
from app.store import collections, items, matchkeys, tags
from app.store.db import tx
from app.store.errors import Invalid
from app.store.search import reindex_item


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


def _empty(value) -> bool:
    return value is None or value == "" or value == [] or value == {}


def _check(conn: sqlite3.Connection, keep_id: str, other_ids: list[str]) -> list[str]:
    others = list(dict.fromkeys(other_ids))
    if not others:
        raise Invalid("name at least one item to merge into the kept one")
    if keep_id in others:
        raise Invalid("the kept item cannot also be merged away")
    kept = items.get(conn, keep_id)
    if kept["trashed_at"]:
        raise Invalid(f"item {keep_id} is in the trash; restore it first")
    for other in others:
        items.require(conn, other)
    return others


def _fill(conn: sqlite3.Connection, keep_id: str, others: list[str]) -> dict:
    csl = items.get(conn, keep_id)["csl"]
    filled = {}
    for other in items.get_many(conn, others):
        for key, value in other["csl"].items():
            if key != "id" and _empty(csl.get(key)) and not _empty(value):
                csl[key] = value
                filled[key] = other["id"]
    if filled:
        items.update(conn, keep_id, csl)
    return filled


def _move_tags(conn: sqlite3.Connection, keep_id: str, marks: str, others: list[str]) -> list[str]:
    before = set(tags.for_item(conn, keep_id))
    conn.execute(
        f"INSERT OR IGNORE INTO item_tags(item_id, tag_id) SELECT ?, tag_id FROM item_tags WHERE item_id IN ({marks})",
        [keep_id, *others],
    )
    conn.execute(f"DELETE FROM item_tags WHERE item_id IN ({marks})", others)
    return [t for t in tags.for_item(conn, keep_id) if t not in before]


def _move_collections(conn: sqlite3.Connection, keep_id: str, marks: str, others: list[str]) -> list[str]:
    before = {c["id"] for c in collections.for_item(conn, keep_id)}
    conn.execute(
        "INSERT OR IGNORE INTO collection_items(collection_id, item_id, position, added_at) "
        f"SELECT collection_id, ?, position, added_at FROM collection_items WHERE item_id IN ({marks})",
        [keep_id, *others],
    )
    conn.execute(f"DELETE FROM collection_items WHERE item_id IN ({marks})", others)
    return [c["id"] for c in collections.for_item(conn, keep_id) if c["id"] not in before]


def _move_rows(conn: sqlite3.Connection, table: str, keep_id: str, marks: str, others: list[str]) -> list[str]:
    moved = [r[0] for r in conn.execute(f"SELECT id FROM {table} WHERE item_id IN ({marks}) ORDER BY created_at, id", others)]
    conn.execute(f"UPDATE {table} SET item_id = ? WHERE item_id IN ({marks})", [keep_id, *others])
    return moved


def _move_relations(conn: sqlite3.Connection, keep_id: str, marks: str, others: list[str]) -> list[dict]:
    group = [keep_id, *others]
    moved = []
    for r in conn.execute(
        f"SELECT from_id, to_id, kind, created_at FROM relations WHERE from_id IN ({marks}) OR to_id IN ({marks})",
        [*others, *others],
    ).fetchall():
        src = keep_id if r["from_id"] in others else r["from_id"]
        dst = keep_id if r["to_id"] in others else r["to_id"]
        if src in group and dst in group:
            continue
        added = conn.execute(
            "INSERT OR IGNORE INTO relations(from_id, to_id, kind, created_at) VALUES (?, ?, ?, ?)",
            (src, dst, r["kind"], r["created_at"]),
        ).rowcount
        if added:
            moved.append({"from_id": src, "to_id": dst, "kind": r["kind"]})
    conn.execute(f"DELETE FROM relations WHERE from_id IN ({marks}) OR to_id IN ({marks})", [*others, *others])
    return moved


def merge(conn: sqlite3.Connection, keep_id: str, other_ids: list[str]) -> dict:
    with tx(conn):
        others = _check(conn, keep_id, other_ids)
        marks = ",".join("?" * len(others))
        filled = _fill(conn, keep_id, others)
        moved = {
            "tags": _move_tags(conn, keep_id, marks, others),
            "collections": _move_collections(conn, keep_id, marks, others),
            "notes": _move_rows(conn, "notes", keep_id, marks, others),
            "attachments": _move_rows(conn, "attachments", keep_id, marks, others),
            "relations": _move_relations(conn, keep_id, marks, others),
        }
        for other in others:
            items.trash(conn, other)
        items.touch(conn, keep_id)
        reindex_item(conn, keep_id)
    return {"kept": keep_id, "trashed": others, "filled": filled, **moved}


SUMMARY = ("id", "title", "year", "first_creator", "doi", "created_at")


def _summaries(conn: sqlite3.Connection, ids: list[str]) -> list[dict]:
    return [{k: found[k] for k in SUMMARY} for found in items.get_many(conn, ids)]


def duplicates_list() -> dict:
    with library._session() as (_, conn):
        found = groups(conn)
        return {"groups": [_summaries(conn, g) for g in found], "count": len(found)}


def duplicates_check(csl: dict) -> dict:
    with library._session() as (_, conn):
        ids = find_for(conn, csl)
        return {"matches": _summaries(conn, ids)}


def duplicates_merge(keep_id: str, other_ids: list[str]) -> dict:
    with library._session() as (_, conn):
        result = merge(conn, keep_id, other_ids)
        result["item"] = library._detail(conn, keep_id)
        return result
