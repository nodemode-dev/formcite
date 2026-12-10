import json
import sys
from typing import Any, Callable

from app.mcp import agent_paths, compact, consent, http
from app.mcp.tools_parity import PARITY_TOOLS
from app.services import formatting, library, lookup_jobs, transfer
from app.store import collections, files, libraries
from app.store.errors import Invalid, NotFound

TYPES = {"string": str, "integer": int, "array": list, "object": dict, "boolean": bool}
PATH_TOOLS = frozenset({"attach_file", "add_pdf", "import_file"})


class UnknownTool(LookupError):
    pass


def _schema(properties: dict, required: tuple[str, ...] = ()) -> dict:
    out: dict = {"type": "object", "properties": properties, "additionalProperties": False}
    if required:
        out["required"] = list(required)
    return out


def _check(schema: dict, args: dict) -> None:
    props = schema.get("properties", {})
    missing = [k for k in schema.get("required", []) if args.get(k) in (None, "", [])]
    if missing:
        raise Invalid(f"missing argument: {', '.join(missing)}")
    extra = [k for k in args if k not in props]
    if extra and schema.get("additionalProperties") is False:
        raise Invalid(f"unknown argument: {', '.join(extra)}")
    for key, value in args.items():
        want = TYPES.get(props.get(key, {}).get("type", ""))
        if value is None or want is None:
            continue
        if not isinstance(value, want) or (want is int and isinstance(value, bool)):
            raise Invalid(f"argument {key} must be a {props[key]['type']}")
        if want is int and not props[key].get("minimum", value) <= value <= props[key].get("maximum", value):
            raise Invalid(f"argument {key} must be between {props[key]['minimum']} and {props[key]['maximum']}")


def _line(item: dict) -> str:
    who = item.get("first_creator") or "no author"
    return f"{item['id']} · {who} ({item.get('year') or 'n.d.'}) {item.get('title') or 'untitled'}"


def _items_text(result: dict) -> str:
    found = result.get("items") or []
    head = f"{len(found)} of {result.get('total', len(found))} items."
    return "\n".join([head] + [_line(item) for item in found])


LIMIT = {"type": "integer", "minimum": 1, "maximum": 200, "description": "Most items to answer (default 20)."}
OFFSET = {"type": "integer", "minimum": 0, "maximum": 1000000, "description": "Items to skip first, for the next page (default 0)."}
SHAPE = {"fields": compact.FIELDS_SCHEMA, "full": compact.FULL_SCHEMA}


def _with_collections(found: list[dict]) -> list[dict]:
    with library.session() as (_, conn):
        for item in found:
            if "collections" not in item:
                item["collections"] = collections.for_item(conn, item["id"])
    return found


def _shaped(result: dict, args: dict) -> dict:
    found = _with_collections(list(result.get("items") or []))
    return {**result, "items": compact.items(found, args.get("fields"), bool(args.get("full")))}


def _search(args: dict) -> tuple[str, dict]:
    result = library.search_text(args["text"], args.get("limit") or 20, args.get("offset") or 0)
    return _items_text(result), _shaped(result, args)


def _get_item(args: dict) -> tuple[str, dict]:
    item = library.item_show(args["id"])
    return _line(item), compact.item(item, args.get("fields"), bool(args.get("full")))


def _list_items(args: dict) -> tuple[str, dict]:
    result = library.item_list(collection_id=_collection_id(args["collection"]) if args.get("collection") else None,
                               tag=args.get("tag"), limit=args.get("limit") or 20, offset=args.get("offset") or 0)
    return _items_text(result), _shaped(result, args)


def _collection_line(c: dict, names: dict[str, str]) -> str:
    parent = f", inside {names.get(c['parent_id'], c['parent_id'])}" if c.get("parent_id") else ""
    return f"{c['id']} · {c['name']} ({c.get('item_count', 0)} items{parent})"


def _list_collections(args: dict) -> tuple[str, dict]:
    found = library.collection_list(False)
    names = {c["id"]: c["name"] for c in found}
    lines = [_collection_line(c, names) for c in found]
    return "\n".join([f"{len(found)} collections."] + lines), {"collections": found}


def _find_collection(ref: str) -> dict:
    wanted = str(ref or "").strip()
    found = library.collection_list(False)
    by_id = [c for c in found if c["id"] == wanted]
    if by_id:
        return by_id[0]
    named = [c for c in found if c["name"].casefold() == wanted.casefold()]
    if len(named) == 1:
        return named[0]
    if named:
        raise Invalid(f"{len(named)} collections are named {wanted!r}; give the id instead: {', '.join(c['id'] for c in named)}")
    raise NotFound(f"no collection has the id or name {wanted!r}; list_collections shows them all")


def _collection_id(ref: str) -> str:
    return _find_collection(ref)["id"]


COLLECTION = {"type": "string", "description": "A collection id, or its exact name (case does not matter) when only one collection has it."}
ITEM_IDS = {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 500, "description": "Item ids."}


def _create_collection(args: dict) -> tuple[str, dict]:
    parent = _collection_id(args["parent"]) if args.get("parent") else None
    name = str(args["name"]).strip()
    held = [c for c in library.collection_list(False) if c["parent_id"] == parent and c["name"].casefold() == name.casefold()]
    if held:
        return f"A collection named {held[0]['name']} is already there: {held[0]['id']}. Nothing new was made.", {"created": False, "collection": held[0]}
    made = library.collection_new(name, parent)
    return f"Created the collection {made['name']}: {made['id']}.", {"created": True, "collection": made}


def _add_to_collection(args: dict) -> tuple[str, dict]:
    target = _find_collection(args["collection"])
    out = library.collection_add(target["id"], args["ids"])
    return f"{target['name']} ({target['id']}) now holds {out['item_count']} items.", {"collection": out}


def _remove_from_collection(args: dict) -> tuple[str, dict]:
    target = _find_collection(args["collection"])
    out = library.collection_remove(target["id"], args["ids"])
    return f"{target['name']} ({target['id']}) now holds {out['item_count']} items. The items stay in the library.", {"collection": out}


def _rename_collection(args: dict) -> tuple[str, dict]:
    target = _find_collection(args["collection"])
    out = library.collection_edit(target["id"], name=str(args["name"]).strip())
    return f"Renamed {target['name']} to {out['name']} ({out['id']}).", {"collection": out, "old_name": target["name"]}


def _delete_collection(args: dict) -> tuple[str, dict]:
    target = _find_collection(args["collection"])
    if str(args["confirm"]).strip() != target["name"]:
        raise Invalid(f"confirm must be the collection's exact name, {target['name']!r}, to delete it. "
                      "Ask the person first; nothing was deleted")
    children = [c for c in library.collection_list(False) if c["parent_id"] == target["id"]]
    if children:
        raise Invalid(f"{target['name']} holds {len(children)} sub-collections ({', '.join(c['name'] for c in children)}); "
                      "delete or move those first. Nothing was deleted")
    library.collection_delete(target["id"])
    return (f"Deleted the collection {target['name']} ({target['id']}). Its {target['item_count']} items stay in the library.",
            {"deleted": True, "collection": target})


COLLECTION_TOOLS: list[dict] = [
    {
        "name": "create_collection",
        "title": "Create a collection",
        "description": "Make a new collection, optionally inside another. If one with the same name is already there, answers that one and makes nothing.",
        "input_schema": _schema({"name": {"type": "string", "description": "The new collection's name."},
                                 "parent": {"type": "string", "description": "The id or exact name of the collection to put it in. Leave out for the top level."}},
                                ("name",)),
        "read_only": False,
        "idempotent": True,
        "run": _create_collection,
    },
    {
        "name": "add_to_collection",
        "title": "Add items to a collection",
        "description": "Put library items into a collection. Items already in it stay where they are.",
        "input_schema": _schema({"collection": COLLECTION, "ids": ITEM_IDS}, ("collection", "ids")),
        "read_only": False,
        "idempotent": True,
        "run": _add_to_collection,
    },
    {
        "name": "remove_from_collection",
        "title": "Remove items from a collection",
        "description": "Take items out of a collection. The items stay in the library and in their other collections.",
        "input_schema": _schema({"collection": COLLECTION, "ids": ITEM_IDS}, ("collection", "ids")),
        "read_only": False,
        "idempotent": True,
        "destructive": True,
        "run": _remove_from_collection,
    },
    {
        "name": "rename_collection",
        "title": "Rename a collection",
        "description": "Give a collection a new name. Its items and place stay the same.",
        "input_schema": _schema({"collection": COLLECTION, "name": {"type": "string", "description": "The new name."}}, ("collection", "name")),
        "read_only": False,
        "idempotent": True,
        "run": _rename_collection,
    },
    {
        "name": "delete_collection",
        "title": "Delete a collection",
        "description": "Delete one collection that has no sub-collections. Its items stay in the library. Ask the person before using it, "
                       "and pass the collection's exact name as confirm.",
        "input_schema": _schema({"collection": COLLECTION,
                                 "confirm": {"type": "string", "description": "The collection's exact current name, as the person agreed to delete it."}},
                                ("collection", "confirm")),
        "read_only": False,
        "destructive": True,
        "run": _delete_collection,
    },
]


def _list_tags(args: dict) -> tuple[str, dict]:
    found = library.tag_list()
    lines = [f"{t['name']} ({t['item_count']})" for t in found]
    return "\n".join([f"{len(found)} tags."] + lines), {"tags": found}


IDS = {"type": "array", "items": {"type": "string"}, "minItems": 1, "description": "Item ids, in order."}
STYLE = {"type": "string", "description": "A style id from list_styles, such as apa or chicago-author-date."}
LOCALE = {"type": "string", "description": "A locale such as en-US (default en-US)."}


def _cite(args: dict) -> tuple[str, dict]:
    out = formatting.format_cite(args["ids"], args["style"], args.get("locale"), args.get("locators"))
    return out.get("text") or "(empty citation)", out


def _bibliography(args: dict) -> tuple[str, dict]:
    out = formatting.format_bibliography(args["ids"], args["style"], args.get("locale"))
    return out.get("text") or "(empty bibliography)", out


def _format_document(args: dict) -> tuple[str, dict]:
    out = formatting.format_document(args["citations"], args["style"], args.get("locale"))
    lines = [f"[{n}] {c['text']}" for n, c in enumerate(out.get("citations") or [], 1)]
    return "\n".join(lines + ["", out["bibliography"]["text"]]), out


def _list_styles(args: dict) -> tuple[str, dict]:
    out = formatting.styles()
    return f"{len(out['styles'])} styles. Common: {', '.join(out['common'])}.", out


FORMAT_TOOLS: list[dict] = [
    {
        "name": "cite",
        "title": "Format one citation",
        "description": "Format one in-text citation of one or more library items in a citation style.",
        "input_schema": _schema({
            "ids": IDS,
            "style": STYLE,
            "locale": LOCALE,
            "locators": {"type": "object", "description": "Map of item id to a page locator such as \"12\" (the style adds its own label), or {\"label\": \"chapter\", \"locator\": \"3\"}."},
        }, ("ids", "style")),
        "read_only": True,
        "run": _cite,
    },
    {
        "name": "bibliography",
        "title": "Format a bibliography",
        "description": "Format the bibliography entries of library items in a citation style.",
        "input_schema": _schema({"ids": IDS, "style": STYLE, "locale": LOCALE}, ("ids", "style")),
        "read_only": True,
        "run": _bibliography,
    },
    {
        "name": "format_document",
        "title": "Format a document's citations",
        "description": "Format several citations in document order and the bibliography they make, so numbering and disambiguation follow the style.",
        "input_schema": _schema({
            "citations": {"type": "array", "minItems": 1, "description": "Citations in document order, each {\"ids\": [...], \"locators\": {...}}.",
                          "items": {"type": "object"}},
            "style": STYLE,
            "locale": LOCALE,
        }, ("citations", "style")),
        "read_only": True,
        "run": _format_document,
    },
    {
        "name": "list_styles",
        "title": "List citation styles",
        "description": "The citation styles FormCite can format with, the common ones first.",
        "input_schema": _schema({}),
        "read_only": True,
        "run": _list_styles,
    },
]


IDENTIFIER = {"type": "string", "description": "A DOI, doi.org address, arXiv id, ISBN or PubMed ID, such as 10.1000/xyz or arXiv:2301.00001."}
ON_DUPLICATE = {"type": "string", "enum": ["skip", "add"], "description": "skip (default) keeps the item already in the library; add adds anyway."}


def _record_line(record: dict) -> str:
    year = ((record.get("issued") or {}).get("date-parts") or [[None]])[0][0]
    names = record.get("author") or record.get("editor") or [{}]
    who = names[0].get("family") or names[0].get("literal") or "no author"
    return f"{who} ({year or 'n.d.'}) {record.get('title') or 'untitled'}"


def _record_brief(record: dict) -> dict:
    year = ((record.get("issued") or {}).get("date-parts") or [[None]])[0][0]
    people = record.get("author") or record.get("editor") or []
    who, count = compact.authors({"csl": {"author": people}})
    return {"title": record.get("title") or "", "year": year, "authors": who, "author_count": count,
            "identifiers": {k: v for k, v in (("doi", record.get("DOI")), ("number", record.get("number")), ("url", record.get("URL"))) if v}}


def _row_out(row: dict, args: dict) -> dict:
    out = {"identifier": row["identifier"], "status": row["status"]}
    if row.get("item"):
        out["item"] = compact.item(row["item"], args.get("fields"), bool(args.get("full")))
    if row.get("record") is not None:
        out["record"] = row["record"] if args.get("full") else _record_brief(row["record"])
        out["in_library_as"] = row.get("existing")
    for key in ("pdf", "error", "filing_error"):
        if row.get(key):
            out[key] = row[key]
    return out


def _job_out(job: lookup_jobs.Job, args: dict) -> dict:
    counts: dict[str, int] = {}
    for row in job.rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    out = {"job_id": job.id, "kind": job.kind, "state": job.state, "counts": counts,
           "rows": [_row_out(r, args) for r in job.rows]}
    if job.state == "queued":
        out["identifiers_ahead"] = lookup_jobs.ahead_of(job)
    return out


def _row_line(row: dict) -> str:
    if row.get("item"):
        verb = "added" if row["status"] == "added" else "already in the library"
        pdf = f", PDF {row['pdf']}" if row.get("pdf") else ""
        return f"{row['identifier']}: {verb} as {_line(row['item'])}{pdf}"
    if row.get("record") is not None:
        held = f" Already in the library as {row['existing']}." if row.get("existing") else " Not in the library yet."
        return f"{row['identifier']}: {_record_line(row['record'])}.{held}"
    if row["status"] == "failed":
        return f"{row['identifier']}: failed. {row.get('error') or ''}".rstrip()
    return f"{row['identifier']}: {row['status']}"


def _job_text(job: lookup_jobs.Job) -> str:
    unfinished = [r for r in job.rows if r["status"] not in lookup_jobs.FINISHED]
    if unfinished:
        head = (f"Not finished yet: {len(unfinished)} of {len(job.rows)} lookups are still queued or running (job {job.id}). "
                f"Call lookup_status with job_id {job.id} in a few seconds; do not send these identifiers again.")
    else:
        failed = sum(1 for r in job.rows if r["status"] == "failed")
        head = f"Done: {len(job.rows) - failed} of {len(job.rows)} lookups succeeded" + (f", {failed} failed." if failed else ".")
        if job.state == "attaching_pdfs":
            head += f" The items are in the library; their PDFs are being attached in the background (job {job.id})."
    return "\n".join([head] + [_row_line(r) for r in job.rows])


def _wait_for(args: dict) -> float:
    asked = args.get("wait_seconds")
    return http.budget(lookup_jobs.WAIT_SECONDS if asked is None else float(asked))


def _job_answer(job: lookup_jobs.Job, args: dict) -> tuple[str, dict]:
    lookup_jobs.wait(job, _wait_for(args))
    return _job_text(job), _job_out(job, args)


def _lookup_preview(args: dict) -> tuple[str, dict]:
    return _job_answer(lookup_jobs.submit("preview", [args["identifier"]]), args)


def _add_item(args: dict) -> tuple[str, dict]:
    if not args.get("csl") and not args.get("fields"):
        raise Invalid("give csl (a CSL-JSON record) or fields (such as title, author, year)")
    item = library.item_add(args.get("fields"), args.get("csl"))
    return "Added " + _line(item), compact.item(item)


def _add_by_identifier(args: dict) -> tuple[str, dict]:
    job = lookup_jobs.submit("add", [args["identifier"]], on_duplicate=args.get("on_duplicate") or "skip")
    return _job_answer(job, args)


def _add_by_identifiers(args: dict) -> tuple[str, dict]:
    target = _collection_id(args["collection"]) if args.get("collection") else None
    job = lookup_jobs.submit("add", args["identifiers"], on_duplicate=args.get("on_duplicate") or "skip",
                             collection_id=target, tags=args.get("tags"))
    return _job_answer(job, args)


def _lookup_status(args: dict) -> tuple[str, dict]:
    return _job_answer(lookup_jobs.get(args["job_id"]), {**args, "wait_seconds": args.get("wait_seconds") or 0})


WAIT = {"type": "integer", "minimum": 0, "maximum": 20, "description": "Seconds to wait for the lookups before answering (default 20). "
        "Unfinished lookups go on in the background; poll lookup_status with the job_id."}


def _import_references(args: dict) -> tuple[str, dict]:
    out = transfer.run_import_text(args["text"], args["format"], args.get("on_duplicate") or "skip",
                                   bool(args.get("keywords_as_tags")))
    counts = {k: len(v) if isinstance(v, list) else v for k, v in out.items() if k in ("added", "skipped", "failed")}
    said = f"Imported from {out['format']}: added {counts['added']}, skipped {counts['skipped']}, failed {counts['failed']}."
    if out["keywords_as_tags"]:
        said += f" Tags: {out['tags_created']} created, {out['tags_reused']} reused, {out['items_tagged']} items tagged."
    return said, out


def _tag_item(args: dict) -> tuple[str, dict]:
    out = library.tag_add(args["id"], args["tags"])
    return f"Tagged {args['id']} with {', '.join(args['tags'])}.", out


NET_TOOLS: list[dict] = [
    {
        "name": "lookup_preview",
        "title": "Look up an identifier",
        "description": "Fetch the record for a DOI, arXiv id, ISBN or PubMed ID from its public service without adding it, and say whether the library already holds it. "
                       "Lookups are queued and rate limited (arXiv allows about one request every 3 seconds), so do not send many of these at once: "
                       "to add several papers use add_by_identifiers. Answers within wait_seconds; if the lookup is still queued it answers a job_id for lookup_status. "
                       "Reaches the network only when the person's network switches allow that service.",
        "input_schema": _schema({"identifier": IDENTIFIER, "wait_seconds": WAIT, "full": compact.FULL_SCHEMA}, ("identifier",)),
        "read_only": True,
        "open_world": True,
        "run": _lookup_preview,
    },
    {
        "name": "lookup_status",
        "title": "Check queued lookups",
        "description": "The state of a lookup job from add_by_identifiers, add_by_identifier or lookup_preview: each identifier's status "
                       "(queued, working, added, existing, found, failed) with the compact item, and whether its PDF was attached.",
        "input_schema": _schema({"job_id": {"type": "string", "description": "The job_id a lookup answered."}, "wait_seconds": WAIT, **SHAPE}, ("job_id",)),
        "read_only": True,
        "run": _lookup_status,
    },
]

WRITE_TOOLS: list[dict] = [
    {
        "name": "add_item",
        "title": "Add an item",
        "description": "Add one item to the library from a CSL-JSON record or from simple fields (title, author as \"Family, Given\" or a list of them, year, container, doi, url, type).",
        "input_schema": _schema({
            "csl": {"type": "object", "description": "A CSL-JSON record."},
            "fields": {"type": "object", "description": "Simple fields, such as {\"title\": \"...\", \"author\": \"Family, Given\", \"year\": \"2020\"}."},
        }),
        "read_only": False,
        "run": _add_item,
    },
    {
        "name": "add_by_identifier",
        "title": "Add an item by identifier",
        "description": "Look up one DOI, arXiv id, ISBN or PubMed ID and add the record to the library unless it is already there; "
                       "a repeated call answers the item already added and never makes a second one. For more than one paper use add_by_identifiers. "
                       "Answers within wait_seconds; if the lookup is still queued it answers a job_id for lookup_status. Reaches the network under the person's network switches.",
        "input_schema": _schema({"identifier": IDENTIFIER, "on_duplicate": ON_DUPLICATE, "wait_seconds": WAIT, **SHAPE}, ("identifier",)),
        "read_only": False,
        "open_world": True,
        "idempotent": True,
        "run": _add_by_identifier,
    },
    {
        "name": "add_by_identifiers",
        "title": "Add several items by identifier",
        "description": "Add up to 50 papers in one call from DOIs, arXiv ids, ISBNs or PubMed IDs, optionally straight into a collection and with tags. "
                       "arXiv ids are fetched together in one request, and every lookup goes through FormCite's polite rate limit, so use this instead of many parallel single calls. "
                       "Answers within wait_seconds with each identifier's status; whatever is unfinished goes on in the background under the returned job_id (poll lookup_status). "
                       "Items already in the library are reported as existing, never added twice. arXiv PDFs are attached afterwards in the background.",
        "input_schema": _schema({
            "identifiers": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": lookup_jobs.MOST_IDS, "description": "The identifiers, such as [\"arXiv:2407.01489\", \"10.1000/xyz\"]."},
            "collection": {"type": "string", "description": "A collection id or exact name to put every added or existing item in (make it first with create_collection)."},
            "tags": {"type": "array", "items": {"type": "string"}, "description": "Tags to put on every added or existing item."},
            "on_duplicate": ON_DUPLICATE,
            "wait_seconds": WAIT,
            **SHAPE,
        }, ("identifiers",)),
        "read_only": False,
        "open_world": True,
        "idempotent": True,
        "run": _add_by_identifiers,
    },
    {
        "name": "import_references",
        "title": "Import references",
        "description": "Import references from text in BibTeX, RIS or CSL-JSON into the library as one import batch.",
        "input_schema": _schema({
            "text": {"type": "string", "description": "The references, as text."},
            "format": {"type": "string", "enum": ["bibtex", "ris", "csljson", "formtxt"], "description": "The format of the text."},
            "on_duplicate": ON_DUPLICATE,
            "keywords_as_tags": {"type": "boolean", "description": "Also add each entry's keywords as tags on the new item. Off unless the person asks."},
        }, ("text", "format")),
        "read_only": False,
        "run": _import_references,
    },
    {
        "name": "tag_item",
        "title": "Tag an item",
        "description": "Add one or more tags to an item.",
        "input_schema": _schema({
            "id": {"type": "string", "description": "The item id."},
            "tags": {"type": "array", "items": {"type": "string"}, "minItems": 1, "description": "Tag names."},
        }, ("id", "tags")),
        "read_only": False,
        "idempotent": True,
        "run": _tag_item,
    },
]


TOOLS: list[dict] = [
    {
        "name": "search",
        "title": "Search the library",
        "description": "Full-text search of the current FormCite library over titles, creators, notes and tags. Answers matching items in compact form "
                       "(id, title, year, authors, identifiers, tags, collections); ask for more with fields or full.",
        "input_schema": _schema({"text": {"type": "string", "description": "Words to look for."}, "limit": LIMIT, "offset": OFFSET, **SHAPE}, ("text",)),
        "read_only": True,
        "run": _search,
    },
    {
        "name": "get_item",
        "title": "Get one item",
        "description": "One item of the library by id, in compact form with its collections. Ask for its abstract, notes or attachments with fields, or for the whole stored record with full.",
        "input_schema": _schema({"id": {"type": "string", "description": "The item id."}, **SHAPE}, ("id",)),
        "read_only": True,
        "run": _get_item,
    },
    {
        "name": "list_items",
        "title": "List items",
        "description": "Items of the library, most recently changed first, optionally only those in one collection or with one tag, in compact form. "
                       "Answers total, limit and offset; page with offset.",
        "input_schema": _schema({
            "collection": COLLECTION,
            "tag": {"type": "string", "description": "A tag name."},
            "limit": LIMIT,
            "offset": OFFSET,
            **SHAPE,
        }),
        "read_only": True,
        "run": _list_items,
    },
    {
        "name": "list_collections",
        "title": "List collections",
        "description": "Every collection of the library with its id, name, parent and number of items.",
        "input_schema": _schema({}),
        "read_only": True,
        "run": _list_collections,
    },
    *COLLECTION_TOOLS,
    {
        "name": "list_tags",
        "title": "List tags",
        "description": "Every tag of the library with the number of items that carry it.",
        "input_schema": _schema({}),
        "read_only": True,
        "run": _list_tags,
    },
    *FORMAT_TOOLS,
    *NET_TOOLS,
    *WRITE_TOOLS,
    *PARITY_TOOLS,
]


def find(name: str) -> dict | None:
    return next((tool for tool in TOOLS if tool["name"] == name), None)


def _describe(tool: dict) -> dict:
    annotations = {"title": tool["title"], "readOnlyHint": bool(tool["read_only"]), "destructiveHint": bool(tool.get("destructive", False)),
                   "idempotentHint": bool(tool.get("idempotent", tool["read_only"])), "openWorldHint": bool(tool.get("open_world", False))}
    return {"name": tool["name"], "title": tool["title"], "description": tool["description"],
            "inputSchema": tool["input_schema"], "annotations": annotations}


def listing(allow_write: bool) -> list[dict]:
    return [_describe(tool) for tool in TOOLS if tool["read_only"] or allow_write]


def _sentence(text: str) -> str:
    text = str(text).strip().rstrip(".") or "the tool failed"
    return text[0].upper() + text[1:] + "."


def _result(text: str, data: dict | None = None, error: bool = False) -> dict:
    content = [{"type": "text", "text": text}]
    out: dict = {"content": content, "isError": error}
    if data is not None:
        content.append({"type": "text", "text": json.dumps(data, ensure_ascii=False)})
        out["structuredContent"] = data
    return out


def call(name: str, arguments: dict, *, allow_write: bool) -> dict:
    tool = find(name)
    if tool is None:
        raise UnknownTool(name)
    if not tool["read_only"] and not allow_write:
        return _result(f"The tool {name} changes the library, and this connection to FormCite is read-only. "
                       "Ask the person to allow writing: over stdio by starting the server with --allow-write, "
                       "over HTTP by approving a token that may write.", error=True)
    run: Callable[[dict], tuple[str, dict]] = tool["run"]
    args = arguments or {}
    copied = None
    try:
        _check(tool["input_schema"], args)
        planned = agent_paths.plan(args["path"]) if name in PATH_TOOLS else None
        if not tool["read_only"]:
            refused = consent.refusal(name, args, [planned.real] if planned and planned.outside else None)
            if refused:
                return _result(refused, error=True)
        if planned is not None:
            if (args.get("mode") or "copy") == "link":
                args = {**args, "path": str(agent_paths.verified(planned))}
            else:
                copied, kept = agent_paths.snapshot(planned)
                args = {**args, "path": str(kept)}
        text, data = run(args)
    except (NotFound, libraries.UnknownLibrary) as exc:
        return _result(_sentence(f"Not found: {exc}"), error=True)
    except (Invalid, files.FileStoreError, libraries.LibraryError) as exc:
        return _result(_sentence(str(exc)), error=True)
    except Exception as exc:
        print(f"[formcite mcp] {name} failed: {type(exc).__name__}", file=sys.stderr, flush=True)
        return _result(f"The tool {name} failed inside FormCite ({type(exc).__name__}).", error=True)
    finally:
        agent_paths.drop(copied)
    return _result(text, data)
