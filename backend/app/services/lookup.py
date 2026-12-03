import threading

from app import lookup
from app.services import duplicates, fulltext
from app.services.library import detail, session
from app.store import batches, db, items
from app.store.errors import Invalid

ON_DUPLICATE = ("skip", "add")
_ADDING = threading.Lock()


def _brief(conn, item_ids: list[str]) -> list[dict]:
    return [
        {"id": item["id"], "title": item.get("title"), "year": item.get("year")}
        for item in items.get_many(conn, item_ids)
    ]


def kinds() -> list[dict]:
    return lookup.describe()


def preview(text: str, kind: str | None = None) -> dict:
    found = lookup.resolve(text, kind)
    with session() as (_, conn):
        matches = duplicates.find_for(conn, found["record"])
        return {**found, "duplicates": _brief(conn, matches)}


def add(text: str, *, on_duplicate: str = "skip", kind: str | None = None, fetch_pdf: bool = True) -> dict:
    if on_duplicate not in ON_DUPLICATE:
        raise Invalid(f"on_duplicate must be one of {', '.join(ON_DUPLICATE)}")
    found = lookup.resolve(text, kind)
    source = found["source"]
    with _ADDING, session() as (_, conn):
        if on_duplicate == "skip":
            matches = duplicates.find_for(conn, found["record"])
            if matches:
                return {"added": False, "duplicate_of": matches[0], "batch_id": None,
                        "item": detail(conn, matches[0]), "source": source}
        with db.tx(conn):
            batch = batches.create(conn, source["kind"], source["value"])
            made = items.create(conn, found["record"], batch_id=batch["id"])
    pdf = fulltext.try_fetch_pdf(made["id"]) if source["kind"] == "arxiv" and fetch_pdf else None
    with session() as (_, conn):
        return {"added": True, "duplicate_of": None, "batch_id": batch["id"],
                "item": detail(conn, made["id"]), "source": source, "pdf": pdf}
