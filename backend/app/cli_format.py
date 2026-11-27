import os
from pathlib import Path

from app.services import formatting
from app.store.errors import Invalid


def _pick(entry: dict, html: bool) -> str:
    return entry["html"] if html else entry["text"]


def _style_text(path: str) -> str:
    target = Path(path)
    if not target.is_absolute():
        target = Path(os.environ.get("FORMCITE_CALLER_DIR") or ".") / target
    try:
        return target.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        raise Invalid(f"cannot read the style file {path}: {getattr(exc, 'strerror', None) or exc}") from exc


def _format_run(args) -> dict:
    if bool(args.style) == bool(args.style_file):
        raise Invalid("give exactly one of --style and --style-file")
    if args.style_file:
        both = formatting.format_with_style(args.ids, _style_text(args.style_file), args.locale)
    else:
        both = formatting.format_both(args.ids, args.style, args.locale)
    cite, bib = both["citation"], both["bibliography"]
    return {
        "engine": cite["engine"],
        "style": cite["style"],
        "locale": cite["locale"],
        "citation": _pick(cite, args.html),
        "bibliography": [{"id": e["id"], "entry": _pick(e, args.html)} for e in bib["entries"]],
    }


def _format_say(result: dict, args) -> str:
    lines = [f"{result['style']} ({result['engine']}, {result['locale']})", f"Citation: {result['citation']}", "Bibliography:"]
    lines.extend(f"  {e['entry']}" for e in result["bibliography"])
    return "\n".join(lines)


def _styles_run(args) -> list[str]:
    found = formatting.styles()
    return found["styles"] if args.all else found["common"]


def _styles_say(result: list[str], args) -> str:
    if args.all:
        return f"{len(result)} styles."
    return f"{len(result)} common styles; --all lists every name. FormTxt's apa, mla, chicago and ieee are accepted too."


def register(sub) -> None:
    fmt = sub.add_parser("format", help="format a citation and bibliography entries for items in a citation style")
    fmt.add_argument("--style", default=None, metavar="NAME", help="engine style name (./formcite cli styles), or apa, mla, chicago, ieee")
    fmt.add_argument("--style-file", default=None, metavar="PATH", help="your own independent .csl style file, instead of --style")
    fmt.add_argument("--ids", required=True, nargs="+", metavar="ID", help="item ids, cited together in this order")
    fmt.add_argument("--locale", default=None, metavar="L", help="locale such as en-US (default) or de-DE")
    fmt.add_argument("--html", action="store_true", help="print the simple HTML instead of plain text")
    fmt.set_defaults(run=_format_run, say=_format_say)
    sty = sub.add_parser("styles", help="list citation styles the engine knows, the common ones first")
    sty.add_argument("--all", action="store_true", help="list every style name, not only the common ones")
    sty.set_defaults(run=_styles_run, say=_styles_say)
    loc = sub.add_parser("locales", help="list the locales the citation style engine bundles")
    loc.set_defaults(run=lambda args: formatting.locales(), say=lambda result, args: f"{len(result['locales'])} locales; the default is {result['default']}.")
