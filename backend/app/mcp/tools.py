import json
import sys
from typing import Any, Callable

from app.services import formatting, library, lookup, transfer
from app.store import files, libraries
from app.store.errors import Invalid, NotFound

TYPES = {"string": str, "integer": int, "array": list, "object": dict, "boolean": bool}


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


def _search(args: dict) -> tuple[str, dict]:
    result = library.search_text(args["text"], args.get("limit") or 20)
    return _items_text(result), result


def _get_item(args: dict) -> tuple[str, dict]:
    item = library.item_show(args["id"])
    return _line(item), item


def _list_items(args: dict) -> tuple[str, dict]:
    result = library.item_list(collection_id=args.get("collection"), tag=args.get("tag"), limit=args.get("limit") or 20)
    return _items_text(result), result


def _list_collections(args: dict) -> tuple[str, dict]:
    found = library.collection_list(False)
    lines = [f"{c['id']} · {c['name']}" for c in found]
    return "\n".join([f"{len(found)} collections."] + lines), {"collections": found}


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


def _lookup_preview(args: dict) -> tuple[str, dict]:
    out = lookup.preview(args["identifier"])
    dupes = out.get("duplicates") or []
    tail = f" Already in the library as {dupes[0]['id']}." if dupes else " Not in the library yet."
    return _record_line(out.get("record") or {}) + "." + tail, out


def _add_item(args: dict) -> tuple[str, dict]:
    if not args.get("csl") and not args.get("fields"):
        raise Invalid("give csl (a CSL-JSON record) or fields (such as title, author, year)")
    item = library.item_add(args.get("fields"), args.get("csl"))
    return "Added " + _line(item), item


def _add_by_identifier(args: dict) -> tuple[str, dict]:
    out = lookup.add(args["identifier"], on_duplicate=args.get("on_duplicate") or "skip")
    verb = "Added " if out.get("added") else "Already in the library: "
    return verb + _line(out["item"]), out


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
        "description": "Fetch the record for a DOI, arXiv id, ISBN or PubMed ID from its public service without adding it, and say whether the library already holds it. Reaches the network only when the person's network switches allow that service.",
        "input_schema": _schema({"identifier": IDENTIFIER}, ("identifier",)),
        "read_only": True,
        "open_world": True,
        "run": _lookup_preview,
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
        "description": "Look up a DOI, arXiv id, ISBN or PubMed ID and add the record to the library unless it is already there. Reaches the network under the person's network switches.",
        "input_schema": _schema({"identifier": IDENTIFIER, "on_duplicate": ON_DUPLICATE}, ("identifier",)),
        "read_only": False,
        "open_world": True,
        "run": _add_by_identifier,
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
        "description": "Full-text search of the current FormCite library over titles, creators, notes and tags. Answers matching items with their ids.",
        "input_schema": _schema({"text": {"type": "string", "description": "Words to look for."}, "limit": LIMIT}, ("text",)),
        "read_only": True,
        "run": _search,
    },
    {
        "name": "get_item",
        "title": "Get one item",
        "description": "One item of the library by id, with its CSL-JSON record, notes, attachments and collections.",
        "input_schema": _schema({"id": {"type": "string", "description": "The item id."}}, ("id",)),
        "read_only": True,
        "run": _get_item,
    },
    {
        "name": "list_items",
        "title": "List items",
        "description": "Items of the library, most recently changed first, optionally only those in one collection or with one tag.",
        "input_schema": _schema({
            "collection": {"type": "string", "description": "A collection id."},
            "tag": {"type": "string", "description": "A tag name."},
            "limit": LIMIT,
        }),
        "read_only": True,
        "run": _list_items,
    },
    {
        "name": "list_collections",
        "title": "List collections",
        "description": "Every collection of the library with its id, name and parent.",
        "input_schema": _schema({}),
        "read_only": True,
        "run": _list_collections,
    },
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
]


def _find(name: str) -> dict | None:
    return next((tool for tool in TOOLS if tool["name"] == name), None)


def _describe(tool: dict) -> dict:
    annotations = {"title": tool["title"], "readOnlyHint": tool["read_only"], "openWorldHint": tool.get("open_world", False)}
    if not tool["read_only"]:
        annotations["destructiveHint"] = False
        annotations["idempotentHint"] = tool.get("idempotent", False)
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
    tool = _find(name)
    if tool is None:
        raise UnknownTool(name)
    if not tool["read_only"] and not allow_write:
        return _result(f"The tool {name} changes the library, and this connection to FormCite is read-only. "
                       "Ask the person to allow writing: over stdio by starting the server with --allow-write, "
                       "over HTTP by approving a token that may write.", error=True)
    run: Callable[[dict], tuple[str, dict]] = tool["run"]
    args = arguments or {}
    try:
        _check(tool["input_schema"], args)
        text, data = run(args)
    except (NotFound, libraries.UnknownLibrary) as exc:
        return _result(_sentence(f"Not found: {exc}"), error=True)
    except (Invalid, files.FileStoreError, libraries.LibraryError) as exc:
        return _result(_sentence(str(exc)), error=True)
    except Exception as exc:
        print(f"[formcite mcp] {name} failed: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
        return _result(f"The tool {name} failed inside FormCite ({type(exc).__name__}).", error=True)
    return _result(text, data)
