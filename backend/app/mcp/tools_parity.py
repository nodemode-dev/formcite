from app.net import overview
from app.services import duplicates, fulltext, identify, library, titles, transfer, window_bridge
from app.store.errors import Invalid

ID = {"type": "string", "description": "The item id."}
IDS = {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 200, "description": "Item ids."}
CONFIRM = {"type": "boolean", "description": "Must be true: the person asked for this, and it cannot be undone."}
LIMIT = {"type": "integer", "minimum": 1, "maximum": 200, "description": "Most rows to answer (default 20)."}
EXPORT_CAP = 200_000


def _schema(properties: dict, required: tuple[str, ...] = ()) -> dict:
    out: dict = {"type": "object", "properties": properties, "additionalProperties": False}
    if required:
        out["required"] = list(required)
    return out


def _brief(item: dict) -> dict:
    return {k: item.get(k) for k in ("id", "title", "first_creator", "year", "type") if item.get(k) not in (None, "")}


def _line(item: dict) -> str:
    return f"{item.get('id')} · {item.get('first_creator') or 'no author'} ({item.get('year') or 'n.d.'}) {item.get('title') or 'untitled'}"


def _confirmed(args: dict, what: str) -> None:
    if args.get("confirm") is not True:
        raise Invalid(f"{what} cannot be undone; ask the person, then call again with confirm: true")


def _each(ids: list[str], fn) -> tuple[list[str], list[dict]]:
    done, failed = [], []
    for item_id in ids:
        try:
            fn(item_id)
            done.append(item_id)
        except Exception as exc:
            failed.append({"id": item_id, "error": str(exc) or type(exc).__name__})
    return done, failed


def _tally(verb: str, done: list[str], failed: list[dict]) -> tuple[str, dict]:
    said = f"{verb} {len(done)} item{'s' if len(done) != 1 else ''}."
    if failed:
        said += f" {len(failed)} failed: " + "; ".join(f"{f['id']}: {f['error']}" for f in failed[:5])
    return said, {"done": done, "failed": failed}


def _edit_item(args: dict) -> tuple[str, dict]:
    if not args.get("fields") and not args.get("csl"):
        raise Invalid("give fields (such as title, author, year, container, doi, url, type, abstract) or a full csl record")
    item = library.item_edit(args["id"], args.get("fields"), args.get("csl"))
    return "Edited " + _line(item), _brief(item)


def _trash_items(args: dict) -> tuple[str, dict]:
    return _tally("Moved to Trash", *_each(args["ids"], library.item_trash))


def _restore_items(args: dict) -> tuple[str, dict]:
    return _tally("Restored", *_each(args["ids"], library.item_restore))


def _delete_forever(args: dict) -> tuple[str, dict]:
    _confirmed(args, "Deleting items forever")
    return _tally("Deleted forever", *_each(args["ids"], library.item_purge))


def _empty_trash(args: dict) -> tuple[str, dict]:
    _confirmed(args, "Emptying the Trash")
    out = library.trash_empty()
    gone = [entry.get("id") for entry in out.get("purged") or []]
    return f"Emptied the Trash: {len(gone)} items deleted forever.", {"purged": gone}


def _list_trash(args: dict) -> tuple[str, dict]:
    out = library.item_list(trashed=True, limit=args.get("limit") or 20)
    found = out.get("items") or []
    return "\n".join([f"{len(found)} of {out.get('total', len(found))} items in the Trash."] + [_line(i) for i in found]), \
        {"total": out.get("total"), "items": [_brief(i) for i in found]}


def _notes(args: dict) -> tuple[str, dict]:
    found = library.note_list(args["id"])
    lines = [f"{n['id']} · {(n.get('body') or '')[:120]}" for n in found]
    return "\n".join([f"{len(found)} notes."] + lines), {"notes": found}


def _add_note(args: dict) -> tuple[str, dict]:
    note = library.note_add(args["id"], args["body"])
    return f"Added note {note['id']} to {args['id']}.", {"id": note["id"], "item_id": args["id"]}


def _edit_note(args: dict) -> tuple[str, dict]:
    note = library.note_edit(args["note_id"], args["body"])
    return f"Edited note {note['id']}.", {"id": note["id"]}


def _delete_note(args: dict) -> tuple[str, dict]:
    library.note_delete(args["note_id"])
    return f"Deleted note {args['note_id']}.", {"id": args["note_id"], "deleted": True}


def _untag(args: dict) -> tuple[str, dict]:
    out = library.tag_remove(args["id"], args["tags"])
    return f"Took {', '.join(args['tags'])} off {args['id']}.", out


def _tag_id(text: str) -> str:
    for tag in library.tag_list():
        if text in (tag["id"], tag["name"]):
            return tag["id"]
    raise Invalid(f"there is no tag {text}; list_tags names them")


def _rename_tag(args: dict) -> tuple[str, dict]:
    out = library.tag_rename(_tag_id(args["tag"]), args["name"])
    return f"Renamed the tag to {out.get('name', args['name'])}.", {"id": out.get("id"), "name": out.get("name")}


def _delete_tag(args: dict) -> tuple[str, dict]:
    tag_id = _tag_id(args["tag"])
    library.tag_delete(tag_id)
    return f"Deleted the tag {args['tag']} from every item.", {"id": tag_id, "deleted": True}


def _attachments(args: dict) -> tuple[str, dict]:
    found = library.attachment_list(args["id"])
    keep = ("id", "name", "mime", "mode", "path", "present", "size")
    rows = [{k: a.get(k) for k in keep} for a in found]
    lines = [f"{a['id']} · {a.get('name')} ({a.get('mime')}) {'' if a.get('present') else 'missing '}{a.get('path')}" for a in rows]
    return "\n".join([f"{len(rows)} attachments."] + lines), {"attachments": rows}


def _attach_file(args: dict) -> tuple[str, dict]:
    made = library.attachment_add(args["id"], args["path"], args.get("mode") or "copy", args.get("name"))
    return f"Attached {made.get('name')} to {args['id']} as {made['id']}.", {"id": made["id"], "item_id": args["id"], "path": made.get("path")}


def _remove_attachment(args: dict) -> tuple[str, dict]:
    out = library.attachment_remove(args["attachment_id"])
    return f"Removed attachment {args['attachment_id']}.", {"id": args["attachment_id"], "removed_files": out.get("removed_files") or []}


def _fulltext(args: dict) -> tuple[str, dict]:
    item = library.item_show(args["id"])
    out = fulltext.links(item)
    pdf = next((a for a in library.attachment_list(args["id"]) if a.get("id") == out.get("pdf_attachment_id")), None)
    out["pdf_path"] = pdf.get("path") if pdf else None
    if out["pdf_path"]:
        said = f"The PDF is at {out['pdf_path']}; read it from there."
    elif out["can_fetch_pdf"]:
        said = f"No PDF yet; fetch_pdf can download it from arXiv ({out['arxiv_id']})."
    else:
        said = "No PDF and no arXiv identifier; attach_file can attach one the person has."
    return said, out


def _fetch_pdf(args: dict) -> tuple[str, dict]:
    out = fulltext.fetch_pdf(args["id"])
    found = out.get("attachment") or {}
    said = "The PDF was already attached." if out.get("already") else f"Downloaded and attached the PDF as {found.get('id')}."
    return said, {"attachment_id": found.get("id"), "already": bool(out.get("already"))}


def _add_pdf(args: dict) -> tuple[str, dict]:
    out = identify.identify_file(args["path"], attach=args.get("mode") or "copy", on_duplicate=args.get("on_duplicate") or "skip")
    item = out.get("item") or {}
    return out.get("message") or "Done.", {"added": out.get("added"), "found": out.get("found"),
                                           "duplicate_of": out.get("duplicate_of"), "item": _brief(item) if item else None}


def _relations(args: dict) -> tuple[str, dict]:
    out = library.relation_list(args["id"])
    return f"Relations of {args['id']}.", out


def _relate(args: dict) -> tuple[str, dict]:
    out = library.relation_add(args["id"], args["to"], args.get("kind") or "related")
    return f"{args['id']} {args.get('kind') or 'related'} {args['to']}.", out


def _unrelate(args: dict) -> tuple[str, dict]:
    out = library.relation_remove(args["id"], args["to"], args.get("kind") or "related")
    return f"Removed the {args.get('kind') or 'related'} link from {args['id']} to {args['to']}.", out


def _saved_searches(args: dict) -> tuple[str, dict]:
    found = library.saved_list()
    rows = [{"id": s["id"], "name": s["name"], "rules": s.get("rules")} for s in found]
    return "\n".join([f"{len(rows)} saved searches."] + [f"{s['id']} · {s['name']}" for s in rows]), {"searches": rows}


def _run_saved(args: dict) -> tuple[str, dict]:
    if args.get("search"):
        out = library.saved_run(args["search"], limit=args.get("limit") or 20)
    elif args.get("rules"):
        out = library.search_rules(args["rules"], limit=args.get("limit") or 20)
    else:
        raise Invalid("give search (a saved search id) or rules")
    found = out.get("items") or []
    return "\n".join([f"{len(found)} of {out.get('total', len(found))} items."] + [_line(i) for i in found]), \
        {"total": out.get("total"), "items": [_brief(i) for i in found]}


def _save_search(args: dict) -> tuple[str, dict]:
    out = library.saved_new(args["name"], args["rules"])
    return f"Saved the search {out['name']} as {out['id']}.", {"id": out["id"], "name": out["name"]}


def _edit_search(args: dict) -> tuple[str, dict]:
    out = library.saved_edit(args["search"], args.get("name"), args.get("rules"))
    return f"Edited the saved search {out['id']}.", {"id": out["id"], "name": out["name"]}


def _delete_search(args: dict) -> tuple[str, dict]:
    library.saved_delete(args["search"])
    return f"Deleted the saved search {args['search']}.", {"id": args["search"], "deleted": True}


def _find_duplicates(args: dict) -> tuple[str, dict]:
    out = duplicates.duplicates_list()
    lines = [" = ".join(f"{m['id']} ({m.get('year') or 'n.d.'}) {(m.get('title') or '')[:60]}" for m in g) for g in out["groups"][:50]]
    return "\n".join([f"{out['count']} groups of likely duplicates."] + lines), out


def _merge(args: dict) -> tuple[str, dict]:
    out = duplicates.duplicates_merge(args["keep"], args["others"])
    return f"Merged {len(args['others'])} into {args['keep']}; the others are in the Trash.", \
        {"keep": args["keep"], "merged": args["others"], "item": _brief(out.get("item") or {})}


def _export(args: dict) -> tuple[str, dict]:
    text = transfer.run_export(args.get("ids"), args.get("format") or "bibtex", args.get("collection"), args.get("tag"))
    if len(text) > EXPORT_CAP:
        raise Invalid(f"the export is {len(text)} characters, more than {EXPORT_CAP}; narrow it with ids, collection or tag")
    return text or "(nothing to export)", {"format": args.get("format") or "bibtex", "chars": len(text)}


def _import_file(args: dict) -> tuple[str, dict]:
    out = transfer.run_import_file(args["path"], args.get("format"), args.get("on_duplicate") or "skip", bool(args.get("keywords_as_tags")))
    counts = {k: len(v) if isinstance(v, list) else v for k, v in out.items() if k in ("added", "skipped", "failed")}
    return (f"Imported {out.get('format')} as batch {out.get('batch_id')}: added {counts.get('added')}, "
            f"skipped {counts.get('skipped')}, failed {counts.get('failed')}."), {"batch_id": out.get("batch_id"), **counts}


def _batches(args: dict) -> tuple[str, dict]:
    found = transfer.batch_list()[: args.get("limit") or 20]
    lines = [f"{b['id']} · {b.get('source') or ''} {b.get('label') or ''} ({b.get('item_count')} items) {b.get('created_at') or ''}" for b in found]
    return "\n".join([f"{len(found)} import batches."] + lines), {"batches": found}


def _undo_import(args: dict) -> tuple[str, dict]:
    out = transfer.batch_delete(args["batch_id"])
    return f"Undid import {args['batch_id']}: {len(out['trashed'])} items moved to the Trash.", out


def _keywords_to_tags(args: dict) -> tuple[str, dict]:
    out = transfer.run_tags_from_keywords(args.get("collection"), bool(args.get("dry_run")))
    return f"Keywords to tags{' (dry run)' if args.get('dry_run') else ''}: {out}.", out


def _libraries(args: dict) -> tuple[str, dict]:
    found = library.library_list()
    current = library.library_current()
    rows = [{"name": lib["name"], "root": lib.get("root"), "current": lib["name"] == current["name"]} for lib in found]
    return "\n".join([f"{len(rows)} libraries; current: {current['name']}."] + [f"{r['name']}{' (current)' if r['current'] else ''}" for r in rows]), \
        {"libraries": rows, "current": current["name"], "counts": current.get("counts")}


def _create_library(args: dict) -> tuple[str, dict]:
    out = library.library_create(args["name"])
    return f"Created the library {out['name']}; use_library switches to it.", {"name": out["name"], "root": out.get("root")}


def _use_library(args: dict) -> tuple[str, dict]:
    out = library.library_use(args["name"])
    window_bridge.notify("library.use", {"name": out["name"]})
    return f"Switched to the library {out['name']}; the open window follows.", {"name": out["name"]}


def _untitled(args: dict) -> tuple[str, dict]:
    out = titles.untitled_list(args.get("limit") or 20, 0)
    found = out.get("items") or []
    lines = [f"{i['id']} · {', '.join(i.get('creators') or []) or 'no author'} ({i.get('year') or 'n.d.'}) {', '.join(i.get('files') or [])}" for i in found]
    return "\n".join([f"{len(found)} of {out.get('total', len(found))} items need a title."] + lines), out


def _title_suggestions(args: dict) -> tuple[str, dict]:
    out = titles.suggestions(args["id"])
    sugg = out.get("suggestions") or []
    return "\n".join([f"{len(sugg)} suggested titles for {args['id']}."] + [str(s.get("title") if isinstance(s, dict) else s) for s in sugg]), out


def _title_lookup(args: dict) -> tuple[str, dict]:
    out = titles.look_up(args["id"])
    return f"Found the title {out['title']!r} ({out['reason']}); edit_item sets it.", out


def _network_status(args: dict) -> tuple[str, dict]:
    out = overview.listing()
    off = [s["name"] for s in out.get("services") or [] if not s.get("enabled")]
    log = overview.log(args.get("limit") or 10).get("entries") or []
    said = ("Network lookups are " + ("held off on this computer" if out.get("forced_offline") else "on" if out.get("enabled") else "off")
            + (f"; services off: {', '.join(off)}" if off else "") + ". Only the person turns these switches, in Preferences, Network.")
    return said, {"enabled": out.get("enabled"), "forced_offline": out.get("forced_offline"), "services_off": off, "recent": log}


def _window_commands(args: dict) -> tuple[str, dict]:
    out = window_bridge.catalog(args.get("group"))
    words = str(args.get("query") or "").lower().split()
    if words:
        out["commands"] = [c for c in out["commands"] if all(w in f"{c['id']} {c['title']}".lower() for w in words)]
    if not out["window_open"]:
        return window_bridge.NO_WINDOW, out
    lines = []
    for c in out["commands"]:
        params = ", ".join(f"{n}{'' if a['required'] else '?'}: {'|'.join(a['enum']) if 'enum' in a else a['type']}" for n, a in c["args"].items())
        lines.append(f"{c['id']}({params}) · {c['title']}{' [changes the library]' if c['write'] else ''}")
    return "\n".join([f"{len(lines)} window commands."] + lines), out


def _run_line(run: dict) -> str:
    if run["state"] == "done":
        return f"Ran {run['command']} in the window ({run['id']})." + (f" {run['result'].get('said')}" if (run.get("result") or {}).get("said") else "")
    if run["state"] in ("queued", "sent"):
        return f"{run['command']} is still running in the window; ask window_command_result with run_id {run['id']}."
    return f"{run['command']} {run['state']}: {run.get('error')}"


def _run_compact(run: dict) -> dict:
    return {k: run.get(k) for k in ("id", "command", "state", "result", "error")}


def _window_command_run(args: dict) -> tuple[str, dict]:
    run = window_bridge.submit(args["command"], args.get("args") or {}, "agent")
    seconds = args.get("wait_seconds")
    run = window_bridge.wait(run["id"], 8 if seconds is None else seconds)
    if run["state"] == "failed":
        raise Invalid(_run_line(run))
    return _run_line(run), _run_compact(run)


def _window_command_result(args: dict) -> tuple[str, dict]:
    run = window_bridge.wait(args["run_id"], args.get("wait_seconds") or 0)
    return _run_line(run), _run_compact(run)


TAG = {"type": "string", "description": "A tag id or name."}
SEARCH = {"type": "string", "description": "A saved search id."}
RULES = {"type": "object", "description": "{\"match\": \"all\"|\"any\", \"rules\": [{\"field\": ..., \"op\": \"contains\"|\"is\"|\"is_not\"|\"gte\"|\"lte\", \"value\": ...}]}; fields are those of docs/SCHEMA.md saved searches (text, title, creator, year, type, tag, collection, ...)."}
FORMAT = {"type": "string", "enum": ["bibtex", "ris", "csljson", "formtxt"], "description": "The format (default bibtex)."}
NOTE = {"type": "string", "description": "The note id."}
ON_DUPLICATE = {"type": "string", "enum": ["skip", "add"], "description": "skip (default) keeps the item already in the library; add adds anyway."}
KIND = {"type": "string", "enum": ["related", "cites"], "description": "related (default) or cites."}


def _tool(name: str, title: str, description: str, run, props: dict | None = None, required: tuple[str, ...] = (), *,
          read_only: bool = False, destructive: bool = False, idempotent: bool = False, open_world: bool = False) -> dict:
    out = {"name": name, "title": title, "description": description, "input_schema": _schema(props or {}, required),
           "read_only": read_only, "run": run}
    if destructive:
        out["destructive"] = True
    if idempotent:
        out["idempotent"] = True
    if open_world:
        out["open_world"] = True
    return out


PARITY_TOOLS: list[dict] = [
    _tool("edit_item", "Edit an item", "Change any field of an item: fields such as title, author (\"Family, Given\" or a list), editor, year, issued, container, volume, issue, page, publisher, doi, isbn, url, type, abstract, language; or a whole csl record that replaces the old one.",
          _edit_item, {"id": ID, "fields": {"type": "object", "description": "Fields to change; others are kept."}, "csl": {"type": "object", "description": "A whole CSL-JSON record."}}, ("id",), idempotent=True, destructive=True),
    _tool("trash_items", "Move items to the Trash", "Move items to the Trash, as the window's Move to Trash does. restore_items brings them back.",
          _trash_items, {"ids": IDS}, ("ids",), idempotent=True),
    _tool("restore_items", "Restore items from the Trash", "Bring items back from the Trash.", _restore_items, {"ids": IDS}, ("ids",), idempotent=True),
    _tool("list_trash", "List the Trash", "Items in the Trash, newest first.", _list_trash, {"limit": LIMIT}, read_only=True),
    _tool("delete_items_forever", "Delete items forever", "Delete items and their stored files for good. Only when the person asked; needs confirm: true.",
          _delete_forever, {"ids": IDS, "confirm": CONFIRM}, ("ids", "confirm"), destructive=True),
    _tool("empty_trash", "Empty the Trash", "Delete every item in the Trash for good. Only when the person asked; needs confirm: true.",
          _empty_trash, {"confirm": CONFIRM}, ("confirm",), destructive=True),
    _tool("list_notes", "List an item's notes", "The notes of one item with their ids.", _notes, {"id": ID}, ("id",), read_only=True),
    _tool("add_note", "Add a note", "Add a note (plain text or Markdown) to an item.", _add_note, {"id": ID, "body": {"type": "string", "description": "The note text."}}, ("id", "body")),
    _tool("edit_note", "Edit a note", "Replace the text of a note.", _edit_note, {"note_id": NOTE, "body": {"type": "string", "description": "The new text."}}, ("note_id", "body"), idempotent=True, destructive=True),
    _tool("delete_note", "Delete a note", "Delete a note for good.", _delete_note, {"note_id": NOTE}, ("note_id",), destructive=True),
    _tool("untag_item", "Take tags off an item", "Remove one or more tags from an item.", _untag,
          {"id": ID, "tags": {"type": "array", "items": {"type": "string"}, "minItems": 1, "description": "Tag names."}}, ("id", "tags"), idempotent=True, destructive=True),
    _tool("rename_tag", "Rename a tag", "Rename a tag on every item that carries it.", _rename_tag, {"tag": TAG, "name": {"type": "string", "description": "The new name."}}, ("tag", "name"), idempotent=True),
    _tool("delete_tag", "Delete a tag", "Delete a tag and take it off every item.", _delete_tag, {"tag": TAG}, ("tag",), destructive=True),
    _tool("list_attachments", "List an item's attachments", "Attachments of an item with their file paths, so an agent can read the PDF.", _attachments, {"id": ID}, ("id",), read_only=True),
    _tool("attach_file", "Attach a file", "Attach a file on this computer to an item: copy (default) stores a copy in the library, link keeps a link to the file where it is.",
          _attach_file, {"id": ID, "path": {"type": "string", "description": "An absolute path."}, "mode": {"type": "string", "enum": ["copy", "link"]}, "name": {"type": "string", "description": "The name to show."}}, ("id", "path")),
    _tool("remove_attachment", "Remove an attachment", "Remove an attachment from its item; a stored copy no other item uses is deleted.",
          _remove_attachment, {"attachment_id": {"type": "string", "description": "The attachment id."}}, ("attachment_id",), destructive=True),
    _tool("get_fulltext", "Find an item's full text", "Where an item's PDF is on disk, or whether fetch_pdf can download it from arXiv.", _fulltext, {"id": ID}, ("id",), read_only=True),
    _tool("fetch_pdf", "Fetch the PDF", "Download an item's open-access PDF from arXiv and attach it. Reaches the network under the person's network switches.",
          _fetch_pdf, {"id": ID}, ("id",), idempotent=True, open_world=True),
    _tool("add_pdf", "Add a PDF", "Identify a PDF on this computer by the DOI or arXiv id in it, add the item and attach the file, as dropping a PDF on the window does. Reaches the network under the person's network switches.",
          _add_pdf, {"path": {"type": "string", "description": "An absolute path to a PDF."}, "mode": {"type": "string", "enum": ["copy", "link"]}, "on_duplicate": ON_DUPLICATE}, ("path",), open_world=True),
    _tool("list_relations", "List an item's relations", "Items this item cites or is related to, both ways.", _relations, {"id": ID}, ("id",), read_only=True),
    _tool("relate_items", "Relate two items", "Record that one item is related to or cites another.", _relate, {"id": ID, "to": {"type": "string", "description": "The other item id."}, "kind": KIND}, ("id", "to"), idempotent=True),
    _tool("unrelate_items", "Remove a relation", "Remove a related or cites link between two items.", _unrelate, {"id": ID, "to": {"type": "string", "description": "The other item id."}, "kind": KIND}, ("id", "to"), idempotent=True),
    _tool("list_saved_searches", "List saved searches", "The library's saved searches with their rules.", _saved_searches, read_only=True),
    _tool("run_search", "Run a saved or rule search", "Items matching a saved search, or matching rules given here, without saving them.",
          _run_saved, {"search": SEARCH, "rules": RULES, "limit": LIMIT}, read_only=True),
    _tool("save_search", "Save a search", "Save rules as a named search.", _save_search, {"name": {"type": "string"}, "rules": RULES}, ("name", "rules")),
    _tool("edit_saved_search", "Edit a saved search", "Rename a saved search or change its rules.", _edit_search, {"search": SEARCH, "name": {"type": "string"}, "rules": RULES}, ("search",), idempotent=True),
    _tool("delete_saved_search", "Delete a saved search", "Delete a saved search; the items stay.", _delete_search, {"search": SEARCH}, ("search",), destructive=True),
    _tool("find_duplicates", "Find duplicates", "Groups of items that are likely the same work, as the Duplicates view shows.", _find_duplicates, read_only=True),
    _tool("merge_duplicates", "Merge duplicates", "Merge items into the one to keep: empty fields are filled, tags, collections, notes, attachments and relations move to it, and the others go to the Trash.",
          _merge, {"keep": ID, "others": IDS}, ("keep", "others"), destructive=True),
    _tool("export_references", "Export references", "Export items as BibTeX, RIS, CSL-JSON or FormTxt text: the given ids, a collection, a tag, or the whole library.",
          _export, {"format": FORMAT, "ids": {**IDS, "maxItems": 5000}, "collection": {"type": "string", "description": "A collection id."}, "tag": {"type": "string", "description": "A tag name."}}, read_only=True),
    _tool("import_file", "Import a file", "Import a BibTeX, RIS, CSL-JSON or FormTxt file on this computer as one import batch.", _import_file,
          {"path": {"type": "string", "description": "An absolute path."}, "format": FORMAT, "on_duplicate": ON_DUPLICATE, "keywords_as_tags": {"type": "boolean"}}, ("path",)),
    _tool("list_import_batches", "List import batches", "Each import and each add by identifier, newest first, with its batch id.", _batches, {"limit": LIMIT}, read_only=True),
    _tool("undo_import", "Undo an import", "Move every item of one import batch to the Trash and forget the batch.", _undo_import, {"batch_id": {"type": "string"}}, ("batch_id",), destructive=True),
    _tool("keywords_to_tags", "Make tags from keywords", "Add each item's keywords as tags, for the whole library or one collection.", _keywords_to_tags,
          {"collection": {"type": "string", "description": "A collection id."}, "dry_run": {"type": "boolean", "description": "Only count what would change."}}),
    _tool("list_libraries", "List libraries", "The libraries in the data folder and which one is open.", _libraries, read_only=True),
    _tool("create_library", "Create a library", "Make a new, empty library in the data folder.", _create_library, {"name": {"type": "string"}}, ("name",)),
    _tool("use_library", "Switch library", "Open another library; the window switches with it.", _use_library, {"name": {"type": "string"}}, ("name",), idempotent=True),
    _tool("list_untitled", "List items that need a title", "Items without a title, as the Needs a title view shows.", _untitled, {"limit": LIMIT}, read_only=True),
    _tool("title_suggestions", "Suggest titles", "Titles FormCite can suggest for an untitled item from its file names and fields.", _title_suggestions, {"id": ID}, ("id",), read_only=True),
    _tool("title_lookup", "Look up a title", "Look up an untitled item's title by its identifier. Reaches the network under the person's network switches.",
          _title_lookup, {"id": ID}, ("id",), read_only=True, open_world=True),
    _tool("network_status", "Network switches and recent calls", "Whether lookups may reach the network, which services are off, and the latest calls, as Preferences, Network shows. Read-only: the switches are the person's.",
          _network_status, {"limit": {**LIMIT, "description": "Recent calls to answer (default 10)."}}, read_only=True),
    _tool("window_commands", "List window commands", "The commands the open FormCite window offers, with typed arguments: views, selection, search, sort, scope, the reader, dialogs, appearance and the rest of what a person does with menus and buttons.",
          _window_commands, {"group": {"type": "string", "description": "Only one group, such as view, item, list, reader, prefs, collection."},
                             "query": {"type": "string", "description": "Only commands whose id or title holds these words, such as collection or theme."}}, read_only=True),
    _tool("window_command_run", "Run a window command", "Run one command of window_commands in the open window, where the person sees it. Answers when it finished, or a run id to ask window_command_result about.",
          _window_command_run, {"command": {"type": "string", "description": "A command id from window_commands."}, "args": {"type": "object", "description": "Its arguments."},
                                "wait_seconds": {"type": "integer", "minimum": 0, "maximum": 20, "description": "How long to wait for it (default 8)."}}, ("command",), destructive=True),
    _tool("window_command_result", "Get a window command's result", "The state and result of a window command run.", _window_command_result,
          {"run_id": {"type": "string"}, "wait_seconds": {"type": "integer", "minimum": 0, "maximum": 20}}, ("run_id",), read_only=True),
]
