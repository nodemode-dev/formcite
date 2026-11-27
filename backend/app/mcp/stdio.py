import argparse
import json
import sys

from app import __version__
from app.mcp import protocol, tools
from app.services import library
from app.store import libraries

PROG = "formcite mcp"


def _log(text: str) -> None:
    print(f"[{PROG}] {text}", file=sys.stderr, flush=True)


def _pin(name: str) -> None:
    lib = libraries.get(name)
    libraries.current = lambda: libraries._prepare(lib)


def answer(line: str, allow_write: bool) -> dict | None:
    try:
        message = json.loads(line)
    except ValueError:
        return protocol.error(None, protocol.PARSE_ERROR, "Parse error: each line must be one JSON-RPC message")
    return protocol.handle(message, allow_write=allow_write)


def serve(allow_write: bool) -> int:
    out = sys.stdout
    sys.stdout = sys.stderr
    for line in sys.stdin:
        if not line.strip():
            continue
        reply = answer(line, allow_write)
        if reply is not None:
            out.write(json.dumps(reply, ensure_ascii=False, separators=(",", ":")) + "\n")
            out.flush()
    return 0


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(prog=PROG, description="FormCite's MCP server on stdin and stdout. Read-only unless --allow-write is given.")
    top.add_argument("--allow-write", action="store_true", help="also offer the tools that add items, import and tag")
    top.add_argument("--library", metavar="NAME", help="serve this library instead of the current one (the current one is not changed)")
    top.add_argument("--version", action="store_true", help="print the version, then exit")
    return top


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = parser().parse_args(argv)
    if args.version:
        print(f"formcite {__version__}")
        return 0
    try:
        if args.library:
            _pin(args.library)
        lib = libraries.current()
    except (libraries.UnknownLibrary, libraries.LibraryError) as exc:
        _log(f"cannot open the library: {exc}")
        return 1
    mode = "read and write" if args.allow_write else "read-only"
    names = ", ".join(t["name"] for t in tools.listing(args.allow_write))
    _log(f"serving library {lib.name!r} {mode}, MCP {protocol.PROTOCOL_VERSION}; tools: {names}")
    try:
        return serve(args.allow_write)
    except KeyboardInterrupt:
        return 0
    finally:
        library.close_all()
        _log("input closed; stopped")


if __name__ == "__main__":
    sys.exit(main())
