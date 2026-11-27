import os
from pathlib import Path

from app.services import identify as svc

CALLER_ENV = "FORMCITE_CALLER_DIR"


def _from_caller(path: str) -> str:
    return str(Path(os.environ.get(CALLER_ENV) or os.getcwd()) / Path(path).expanduser())


def _said(result: dict) -> str:
    found = ", ".join(f"{h['kind']} {h['value']} ({h['where']})" for h in result["identifiers"]) or "none"
    return f"Identifiers: {found}. {result['message']}"


def _scanned(result: dict) -> str:
    found = ", ".join(f"{h['kind']} {h['value']} ({h['where']})" for h in result["identifiers"]) or "none"
    return f"Read {len(result['text_pages'])} pages with text of {result['pages']}. Identifiers: {found}."


def register(sub) -> None:
    p = sub.add_parser("identify", help="read a PDF, find its identifier, look it up and attach the file")
    p.add_argument("path", metavar="FILE")
    p.add_argument("--no-add", dest="add", action="store_false", help="look up only; add nothing")
    p.add_argument("--scan", action="store_true", help="only list the identifiers in the file; no network")
    p.add_argument("--add-duplicate", dest="on_duplicate", action="store_const", const="add", default="skip",
                   help="add a new item even when the library already holds it")
    how = p.add_mutually_exclusive_group()
    how.add_argument("--move", dest="mode", action="store_const", const="move", help="move the file into the library")
    how.add_argument("--link", dest="mode", action="store_const", const="link", help="link the file where it is")
    p.set_defaults(
        mode="copy",
        run=lambda a: svc.scan(_from_caller(a.path)) if a.scan else svc.identify_file(
            _from_caller(a.path), attach=a.mode, on_duplicate=a.on_duplicate, add=a.add),
        say=lambda r, a: _scanned(r) if a.scan else _said(r),
    )
