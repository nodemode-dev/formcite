import copy
import json
import sqlite3

from .db import new_id, now, row, rows, tx
from .errors import Invalid, NotFound
from .search import reindex_item

NAME_ROLES = (
    "author", "editor", "translator", "container-author", "collection-editor", "composer", "director",
    "editorial-director", "illustrator", "interviewer", "original-author", "recipient", "reviewed-author",
    "chair", "compiler", "contributor", "curator", "executive-producer", "guest", "host", "narrator",
    "organizer", "performer", "producer", "script-writer", "series-creator",
)
SORTS = {
    "updated": "i.updated_at",
    "created": "i.created_at",
    "title": "i.title COLLATE NOCASE",
    "year": "i.year",
    "creator": "i.first_creator COLLATE NOCASE",
    "type": "i.type",
}
MAX_LIMIT = 500


def _text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        return " ".join(str(v) for v in value)
    return str(value)


def _issued(csl: dict) -> tuple[str | None, int | None]:
    issued = csl.get("issued")
    if not isinstance(issued, dict):
        return None, None
    parts = issued.get("date-parts")
    if isinstance(parts, list) and parts and isinstance(parts[0], list) and parts[0]:
        first = [p for p in parts[0] if p not in (None, "")]
        try:
            nums = [int(p) for p in first]
        except (TypeError, ValueError):
            nums = []
        if nums:
            return "-".join(f"{n:04d}" if i == 0 else f"{n:02d}" for i, n in enumerate(nums)), nums[0]
    raw = issued.get("raw") or issued.get("literal")
    if raw:
        digits = "".join(ch for ch in str(raw)[:4] if ch.isdigit())
        return str(raw), int(digits) if len(digits) == 4 else None
    return None, None


def _creators(csl: dict) -> list[dict]:
    out = []
    for role in NAME_ROLES:
        names = csl.get(role)
        if names is None:
            continue
        if not isinstance(names, list):
            raise Invalid(f"{role} must be a list of names")
        for position, name in enumerate(names):
            if not isinstance(name, dict):
                raise Invalid(f"{role}[{position}] must be an object")
            family, given, literal = name.get("family"), name.get("given"), name.get("literal")
            if not (family or given or literal):
                raise Invalid(f"{role}[{position}] needs family, given or literal")
            out.append({"role": role, "position": position, "family": family, "given": given, "literal": literal})
    return out


def _display(creator: dict) -> str:
    return creator.get("literal") or creator.get("family") or creator.get("given") or ""


def from_csl(csl: dict) -> dict:
    if not isinstance(csl, dict):
        raise Invalid("CSL-JSON item must be an object")
    clean = copy.deepcopy(csl)
    clean.pop("id", None)
    item_type = clean.get("type") or "document"
    if not isinstance(item_type, str):
        raise Invalid("type must be a string")
    clean["type"] = item_type
    issued, year = _issued(clean)
    creators = _creators(clean)
    first = next((c for c in creators if c["role"] == "author"), creators[0] if creators else None)
    return {
        "type": item_type,
        "title": _text(clean.get("title")),
        "container_title": _text(clean.get("container-title")),
        "issued": issued,
        "year": year,
        "doi": clean.get("DOI"),
        "isbn": clean.get("ISBN"),
        "url": clean.get("URL"),
        "abstract": _text(clean.get("abstract")),
        "first_creator": _display(first) if first else "",
        "creators": creators,
        "csl": clean,
    }


def to_csl(item: dict) -> dict:
    csl = copy.deepcopy(item["csl"])
    csl["id"] = item["id"]
    return csl


def _write_creators(conn: sqlite3.Connection, item_id: str, creators: list[dict]) -> None:
    conn.execute("DELETE FROM creators WHERE item_id = ?", (item_id,))
    conn.executemany(
        "INSERT INTO creators(item_id, role, position, family, given, literal) VALUES (?, ?, ?, ?, ?, ?)",
        [(item_id, c["role"], c["position"], c["family"], c["given"], c["literal"]) for c in creators],
    )


def _hydrate(conn: sqlite3.Connection, base: list[dict]) -> list[dict]:
    if not base:
        return []
    ids = [b["id"] for b in base]
    marks = ",".join("?" * len(ids))
    creators: dict[str, list] = {i: [] for i in ids}
    for c in conn.execute(
        f"SELECT item_id, role, position, family, given, literal FROM creators WHERE item_id IN ({marks}) "
        "ORDER BY item_id, role, position",
        ids,
    ):
        creators[c["item_id"]].append(
            {"role": c["role"], "position": c["position"], "family": c["family"], "given": c["given"], "literal": c["literal"]}
        )
    tags: dict[str, list] = {i: [] for i in ids}
    for t in conn.execute(
        f"SELECT it.item_id, t.name FROM item_tags it JOIN tags t ON t.id = it.tag_id WHERE it.item_id IN ({marks}) "
        "ORDER BY t.name COLLATE NOCASE",
        ids,
    ):
        tags[t["item_id"]].append(t["name"])
    counts: dict[str, dict] = {i: {"notes": 0, "attachments": 0} for i in ids}
    for table, key in (("notes", "notes"), ("attachments", "attachments")):
        for r in conn.execute(f"SELECT item_id, COUNT(*) AS n FROM {table} WHERE item_id IN ({marks}) GROUP BY item_id", ids):
            counts[r["item_id"]][key] = r["n"]
    out = []
    for b in base:
        item = dict(b)
        item["csl"] = json.loads(item["csl"])
        item["creators"] = creators[item["id"]]
        item["tags"] = tags[item["id"]]
        item["note_count"] = counts[item["id"]]["notes"]
        item["attachment_count"] = counts[item["id"]]["attachments"]
        out.append(item)
    return out


def get_many(conn: sqlite3.Connection, item_ids: list[str]) -> list[dict]:
    if not item_ids:
        return []
    marks = ",".join("?" * len(item_ids))
    base = rows(conn.execute(f"SELECT * FROM items WHERE id IN ({marks})", item_ids))
    order = {item_id: n for n, item_id in enumerate(item_ids)}
    base.sort(key=lambda b: order[b["id"]])
    return _hydrate(conn, base)


def get(conn: sqlite3.Connection, item_id: str) -> dict:
    found = get_many(conn, [item_id])
    if not found:
        raise NotFound(f"item {item_id}")
    return found[0]


def require(conn: sqlite3.Connection, item_id: str) -> None:
    if conn.execute("SELECT 1 FROM items WHERE id = ?", (item_id,)).fetchone() is None:
        raise NotFound(f"item {item_id}")


def create(conn: sqlite3.Connection, csl: dict, *, batch_id: str | None = None) -> dict:
    fields = from_csl(csl)
    if batch_id is None and not fields["title"].strip():
        raise Invalid("A title is required.")
    item_id = new_id()
    stamp = now()
    with tx(conn):
        conn.execute(
            "INSERT INTO items(id, type, title, container_title, issued, year, doi, isbn, url, abstract, first_creator, "
            "csl, batch_id, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                item_id, fields["type"], fields["title"], fields["container_title"], fields["issued"], fields["year"],
                fields["doi"], fields["isbn"], fields["url"], fields["abstract"], fields["first_creator"],
                json.dumps(fields["csl"], ensure_ascii=False), batch_id, stamp, stamp,
            ),
        )
        _write_creators(conn, item_id, fields["creators"])
        reindex_item(conn, item_id)
    return get(conn, item_id)


def update(conn: sqlite3.Connection, item_id: str, csl: dict) -> dict:
    fields = from_csl(csl)
    with tx(conn):
        require(conn, item_id)
        if not fields["title"].strip():
            held = conn.execute("SELECT title FROM items WHERE id = ?", (item_id,)).fetchone()
            if held is not None and str(held[0] or "").strip():
                raise Invalid("A title is required.")
        conn.execute(
            "UPDATE items SET type = ?, title = ?, container_title = ?, issued = ?, year = ?, doi = ?, isbn = ?, url = ?, "
            "abstract = ?, first_creator = ?, csl = ?, updated_at = ? WHERE id = ?",
            (
                fields["type"], fields["title"], fields["container_title"], fields["issued"], fields["year"],
                fields["doi"], fields["isbn"], fields["url"], fields["abstract"], fields["first_creator"],
                json.dumps(fields["csl"], ensure_ascii=False), now(), item_id,
            ),
        )
        _write_creators(conn, item_id, fields["creators"])
        reindex_item(conn, item_id)
    return get(conn, item_id)


def touch(conn: sqlite3.Connection, item_id: str) -> None:
    conn.execute("UPDATE items SET updated_at = ? WHERE id = ?", (now(), item_id))


def list_items(
    conn: sqlite3.Connection,
    *,
    collection_id: str | None = None,
    recursive: bool = False,
    tag: str | None = None,
    batch_id: str | None = None,
    trashed: bool = False,
    sort: str = "updated",
    descending: bool = True,
    limit: int = 50,
    offset: int = 0,
    where: tuple[str, list] | None = None,
) -> dict:
    if sort not in SORTS:
        raise Invalid(f"sort must be one of {sorted(SORTS)}")
    clauses = ["i.trashed_at IS NOT NULL" if trashed else "i.trashed_at IS NULL"]
    params: list = []
    if collection_id is not None:
        if recursive:
            clauses.append(
                "i.id IN (SELECT ci.item_id FROM collection_items ci WHERE ci.collection_id IN ("
                "WITH RECURSIVE sub(id) AS (SELECT ? UNION SELECT c.id FROM collections c JOIN sub ON c.parent_id = sub.id) "
                "SELECT id FROM sub))"
            )
        else:
            clauses.append("i.id IN (SELECT item_id FROM collection_items WHERE collection_id = ?)")
        params.append(collection_id)
    if tag is not None:
        clauses.append(
            "i.id IN (SELECT it.item_id FROM item_tags it JOIN tags t ON t.id = it.tag_id WHERE t.name = ? COLLATE NOCASE)"
        )
        params.append(tag)
    if batch_id is not None:
        clauses.append("i.batch_id = ?")
        params.append(batch_id)
    if where is not None:
        clauses.append(where[0])
        params.extend(where[1])
    limit = max(1, min(int(limit), MAX_LIMIT))
    offset = max(0, int(offset))
    condition = " AND ".join(clauses)
    direction = "DESC" if descending else "ASC"
    total = conn.execute(f"SELECT COUNT(*) FROM items i WHERE {condition}", params).fetchone()[0]
    base = rows(
        conn.execute(
            f"SELECT i.* FROM items i WHERE {condition} ORDER BY {SORTS[sort]} {direction}, i.id LIMIT ? OFFSET ?",
            [*params, limit, offset],
        )
    )
    return {"items": _hydrate(conn, base), "total": total, "limit": limit, "offset": offset}


def trash(conn: sqlite3.Connection, item_id: str) -> dict:
    with tx(conn):
        require(conn, item_id)
        stamp = now()
        conn.execute(
            "UPDATE items SET trashed_at = COALESCE(trashed_at, ?), updated_at = ? WHERE id = ?", (stamp, stamp, item_id)
        )
        reindex_item(conn, item_id)
    return get(conn, item_id)


def restore(conn: sqlite3.Connection, item_id: str) -> dict:
    with tx(conn):
        require(conn, item_id)
        conn.execute("UPDATE items SET trashed_at = NULL, updated_at = ? WHERE id = ?", (now(), item_id))
        reindex_item(conn, item_id)
    return get(conn, item_id)


def purge(conn: sqlite3.Connection, item_id: str) -> dict:
    with tx(conn):
        require(conn, item_id)
        attachments = rows(conn.execute("SELECT * FROM attachments WHERE item_id = ? ORDER BY created_at", (item_id,)))
        conn.execute("DELETE FROM items_fts WHERE item_id = ?", (item_id,))
        conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    return {"id": item_id, "attachments": attachments}


def empty_trash(conn: sqlite3.Connection) -> dict:
    ids = [r[0] for r in conn.execute("SELECT id FROM items WHERE trashed_at IS NOT NULL")]
    purged = []
    with tx(conn):
        for item_id in ids:
            purged.append(purge(conn, item_id))
    return {"purged": purged}


def count(conn: sqlite3.Connection) -> dict:
    found = row(
        conn.execute(
            "SELECT SUM(trashed_at IS NULL) AS active, SUM(trashed_at IS NOT NULL) AS trashed FROM items"
        )
    )
    return {"active": found["active"] or 0, "trashed": found["trashed"] or 0}
