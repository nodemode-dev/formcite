from app.services import lookup as svc
from app.services.lookup import ON_DUPLICATE

IDENTIFIER_HELP = "doi=VALUE, arxiv=VALUE, isbn=VALUE, pmid=VALUE, or a bare identifier such as 10.1038/nature12373 or arXiv:2301.00001"


def _where(source: dict) -> str:
    services = ", ".join(source.get("services") or []) or "none named"
    return f"{source['kind']} {source['value']} (lookup services: {services})"


def _added(result: dict, args) -> str:
    title = result["item"].get("title") or "untitled"
    if not result["added"]:
        return f"Skipped: {title!r} is already in the library as item {result['duplicate_of']} ({_where(result['source'])})."
    return f"Added item {result['item']['id']}, {title!r}, by {_where(result['source'])} (batch {result['batch_id']})."


def _previewed(result: dict, args) -> str:
    title = result["record"].get("title") or "untitled"
    dupes = len(result["duplicates"])
    tail = f"; it matches {dupes} item(s) already in the library" if dupes else "; nothing in the library matches it"
    return f"Found {title!r} by {_where(result['source'])}{tail}. Nothing was added."


def register(sub) -> None:
    add = sub.add_parser("add", help="add an item by looking up an identifier (DOI, arXiv, ISBN, PubMed ID)",
                         description=f"Looks the identifier up online and adds the record. {IDENTIFIER_HELP}.")
    add.add_argument("text", metavar="IDENTIFIER")
    add.add_argument("--duplicates", choices=ON_DUPLICATE, default="skip", help="skip (default) or add an item already in the library")
    add.set_defaults(run=lambda a: svc.add(a.text, on_duplicate=a.duplicates), say=_added)
    look = sub.add_parser("lookup", help="look an identifier up and show the record without adding it",
                          description=f"Looks the identifier up online and prints the record and any duplicates; adds nothing. {IDENTIFIER_HELP}.")
    look.add_argument("text", metavar="IDENTIFIER")
    look.set_defaults(run=lambda a: svc.preview(a.text), say=_previewed)
    sub.add_parser("lookup-kinds", help="list lookup kinds and whether each is available").set_defaults(
        run=lambda a: svc.kinds(),
        say=lambda r, a: f"Lookup kinds available: {', '.join(k['kind'] for k in r if k['available']) or 'none'}.")
