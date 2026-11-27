import argparse
import json
import os
import sys
from pathlib import Path

from app import cli_duplicates
from app.services import library as svc
from app.store import files, libraries
from app.store.errors import Invalid, NotFound

PROG = "./formcite cli"
CALLER_ENV = "FORMCITE_CALLER_DIR"
FIELDS_HELP = (
    "fields as key=value: title, author (\"Family, Given\", repeat the key or separate with ;), "
    "editor, year, type, container, doi, url, isbn, or any CSL-JSON field; an empty value clears a field on edit"
)


def _from_caller(path: str) -> str:
    return str(Path(os.environ.get(CALLER_ENV) or os.getcwd()) / Path(path).expanduser())


def _items_of(result: dict) -> str:
    return f"{len(result['items'])} of {result['total']} items"


def _library(sub) -> None:
    group = sub.add_parser("library", help="list, create and switch libraries")
    verbs = group.add_subparsers(dest="verb", required=True, metavar="VERB")
    verbs.add_parser("list", help="list libraries").set_defaults(
        run=lambda a: svc.library_list(), say=lambda r, a: f"{len(r)} libraries")
    new = verbs.add_parser("new", help="create a library")
    new.add_argument("name")
    new.add_argument("--root", help="folder for the library (default: inside the data folder)")
    new.set_defaults(run=lambda a: svc.library_create(a.name, a.root), say=lambda r, a: f"Created library {r['name']}.")
    use = verbs.add_parser("use", help="make a library the current one")
    use.add_argument("name")
    use.set_defaults(run=lambda a: svc.library_use(a.name), say=lambda r, a: f"Now using library {r['name']}.")


def _item(sub) -> None:
    group = sub.add_parser("item", help="add, show, list, edit, trash, restore and attach items")
    verbs = group.add_subparsers(dest="verb", required=True, metavar="VERB")
    add = verbs.add_parser("add", help="add an item", description=FIELDS_HELP)
    add.add_argument("fields", nargs="+", metavar="key=value")
    add.set_defaults(run=lambda a: svc.item_add(svc.pairs_to_fields(a.fields)), say=lambda r, a: f"Added item {r['id']}.")
    show = verbs.add_parser("show", help="show one item with its notes, attachments and collections")
    show.add_argument("id")
    show.set_defaults(run=lambda a: svc.item_show(a.id), say=lambda r, a: f"Item {r['id']}: {r['title']}")
    lst = verbs.add_parser("list", help="list items")
    lst.add_argument("--collection", metavar="ID")
    lst.add_argument("--tag", metavar="NAME")
    lst.add_argument("--trashed", action="store_true", help="list the trash instead")
    lst.add_argument("--limit", type=int, default=50, metavar="N")
    lst.set_defaults(
        run=lambda a: svc.item_list(collection_id=a.collection, tag=a.tag, trashed=a.trashed, limit=a.limit),
        say=lambda r, a: f"Listed {_items_of(r)}.",
    )
    edit = verbs.add_parser("edit", help="change fields of an item", description=FIELDS_HELP)
    edit.add_argument("id")
    edit.add_argument("fields", nargs="+", metavar="key=value")
    edit.set_defaults(run=lambda a: svc.item_edit(a.id, svc.pairs_to_fields(a.fields)), say=lambda r, a: f"Edited item {r['id']}.")
    for verb, fn, done, text in (
        ("trash", svc.item_trash, "Moved item {} to the trash.", "move an item to the trash"),
        ("restore", svc.item_restore, "Restored item {}.", "bring an item back from the trash"),
        ("purge", svc.item_purge, "Deleted item {} for good.", "delete an item and its unshared files for good"),
    ):
        p = verbs.add_parser(verb, help=text)
        p.add_argument("id")
        p.set_defaults(run=lambda a, fn=fn: fn(a.id), say=lambda r, a, done=done: done.format(a.id))
    attach = verbs.add_parser("attach", help="attach a file to an item (copied into the library by default)")
    attach.add_argument("id")
    attach.add_argument("path")
    how = attach.add_mutually_exclusive_group()
    how.add_argument("--move", dest="mode", action="store_const", const="move", help="move the file into the library")
    how.add_argument("--link", dest="mode", action="store_const", const="link", help="link the file where it is")
    attach.set_defaults(
        mode="copy",
        run=lambda a: svc.attachment_add(a.id, _from_caller(a.path), a.mode),
        say=lambda r, a: f"Attached {r['name']} ({r['mode']}) to item {a.id}, sha256 {r['sha256']}.",
    )


def _collection(sub) -> None:
    group = sub.add_parser("collection", help="create and fill collections")
    verbs = group.add_subparsers(dest="verb", required=True, metavar="VERB")
    new = verbs.add_parser("new", help="create a collection")
    new.add_argument("name")
    new.add_argument("--parent", metavar="ID")
    new.set_defaults(run=lambda a: svc.collection_new(a.name, a.parent), say=lambda r, a: f"Created collection {r['id']}.")
    lst = verbs.add_parser("list", help="list collections as a tree")
    lst.set_defaults(run=lambda a: svc.collection_list(True), say=lambda r, a: f"{len(r)} top-level collections")
    for verb, fn, done in (
        ("add", svc.collection_add, "Added {} items to collection {}."),
        ("remove", svc.collection_remove, "Removed {} items from collection {}."),
    ):
        p = verbs.add_parser(verb, help=f"{verb} items {'to' if verb == 'add' else 'from'} a collection")
        p.add_argument("id")
        p.add_argument("items", nargs="+", metavar="ITEM")
        p.set_defaults(run=lambda a, fn=fn: fn(a.id, a.items), say=lambda r, a, done=done: done.format(len(a.items), a.id))


def _tag(sub) -> None:
    group = sub.add_parser("tag", help="tag items")
    verbs = group.add_subparsers(dest="verb", required=True, metavar="VERB")
    for verb, fn in (("add", svc.tag_add), ("remove", svc.tag_remove)):
        p = verbs.add_parser(verb, help=f"{verb} tags on an item")
        p.add_argument("item")
        p.add_argument("names", nargs="+", metavar="NAME")
        p.set_defaults(run=lambda a, fn=fn: fn(a.item, a.names), say=lambda r, a: f"Item {a.item} has tags: {', '.join(r['tags']) or 'none'}.")
    verbs.add_parser("list", help="list tags with their item counts").set_defaults(
        run=lambda a: svc.tag_list(), say=lambda r, a: f"{len(r)} tags")


def _note(sub) -> None:
    group = sub.add_parser("note", help="write notes on items")
    verbs = group.add_subparsers(dest="verb", required=True, metavar="VERB")
    add = verbs.add_parser("add", help="add a note to an item")
    add.add_argument("item")
    add.add_argument("text")
    add.set_defaults(run=lambda a: svc.note_add(a.item, a.text), say=lambda r, a: f"Added note {r['id']} to item {a.item}.")
    lst = verbs.add_parser("list", help="list the notes of an item")
    lst.add_argument("item")
    lst.set_defaults(run=lambda a: svc.note_list(a.item), say=lambda r, a: f"Item {a.item} has {len(r)} notes.")


def _search(sub) -> None:
    p = sub.add_parser("search", help="full-text search over titles, creators, notes and tags")
    p.add_argument("text", nargs="+")
    p.add_argument("--limit", type=int, default=50, metavar="N")
    p.set_defaults(run=lambda a: svc.search_text(" ".join(a.text), a.limit), say=lambda r, a: f"Found {_items_of(r)}.")


def _titles(sub) -> None:
    titles = __import__("app.services.titles", fromlist=["suggest"])
    group = sub.add_parser("titles", help="find entries without a title and give them one")
    verbs = group.add_subparsers(dest="verb", required=True, metavar="VERB")
    lst = verbs.add_parser("list", help="list live entries whose title is empty")
    lst.add_argument("--limit", type=int, default=50, metavar="N")
    lst.add_argument("--offset", type=int, default=0, metavar="N")
    lst.set_defaults(run=lambda a: titles.untitled_list(a.limit, a.offset),
                     say=lambda r, a: f"{r['total']} entries need a title; showing {len(r['items'])}.")
    sug = verbs.add_parser("suggest", help="suggest up to five titles from what the entry already holds")
    sug.add_argument("item_id", metavar="ID")
    sug.set_defaults(run=lambda a: titles.suggestions(a.item_id), say=lambda r, a: "\n".join(
        [f"{len(r['suggestions'])} suggestions for {r['id']}"] + [f"  {n}. {s['title']}  ({s['reason']})" for n, s in enumerate(r["suggestions"], 1)]))
    put = verbs.add_parser("set", help="give an entry its title")
    put.add_argument("item_id", metavar="ID")
    put.add_argument("title", metavar="TITLE")
    def _set(a):
        if not a.title.strip():
            raise Invalid("A title is required")
        return svc.item_edit(a.item_id, {"title": a.title.strip()})

    put.set_defaults(run=_set, say=lambda r, a: f"Item {r['id']} is now titled {r['title']!r}.")


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(
        prog=PROG,
        description="Work on the current FormCite library without the engine. Prints JSON on stdout and a sentence on stderr.",
    )
    sub = top.add_subparsers(dest="group", required=True, metavar="GROUP")
    for build in (_library, _item, _collection, _tag, _note, _search, _titles, cli_duplicates.register):
        build(sub)
    __import__("app.cli_format", fromlist=["register"]).register(sub)
    __import__("app.cli_transfer", fromlist=["register"]).register(sub)
    __import__("app.cli_lookup", fromlist=["register"]).register(sub)
    __import__("app.cli_network", fromlist=["register"]).register(sub)
    __import__("app.cli_identify", fromlist=["register"]).register(sub)
    __import__("app.cli_service", fromlist=["register"]).register(sub)
    __import__("app.cli_servicelog", fromlist=["register"]).register(sub)
    return top


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        result = args.run(args)
    except (NotFound, libraries.UnknownLibrary) as exc:
        return _fail(f"Not found: {exc}.")
    except (Invalid, files.FileStoreError, libraries.LibraryError) as exc:
        return _fail(f"{exc}.")
    finally:
        svc.close_all()
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    print(args.say(result, args), file=sys.stderr)
    return 0


def _fail(sentence: str) -> int:
    while sentence.endswith(".."):
        sentence = sentence[:-1]
    print(sentence[0].upper() + sentence[1:], file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
