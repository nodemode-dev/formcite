import sys

from app import __version__
from app.mcp import tools

PROTOCOL_VERSION = "2025-11-25"
SUPPORTED_VERSIONS = (PROTOCOL_VERSION, "2025-06-18")
SERVER_INFO = {
    "name": "formcite",
    "title": "FormCite",
    "version": __version__,
    "description": "The reference library and citation formatter on this computer.",
}
INSTRUCTIONS = (
    "FormCite holds the person's reference library. Find items with search or list_items, "
    "then format them with cite or bibliography using the item ids. Write tools appear only "
    "when the person allowed writing: --allow-write over stdio, or a token that may write over HTTP. "
    "Collections: make one with create_collection, fill it with add_to_collection (or pass collection to add_by_identifiers), "
    "and check it with list_collections and list_items with collection. "
    "Lookups by identifier are queued and rate limited (arXiv allows about one request every 3 seconds): "
    "to add several papers send them in one add_by_identifiers call, never many parallel add_by_identifier or lookup_preview calls. "
    "A lookup that is not finished answers a job_id; poll lookup_status and do not resend the identifiers. "
    "Results are compact by default; ask for fields such as abstract, or full, only when needed. "
    "Everything else a person does has a tool too (edit_item, notes, trash, attachments, saved searches, duplicates, export, libraries); "
    "to show the person something in the open window, list window_commands and run one with window_command_run. "
    "When any part of the person's request could not be done, say so in the first line of the reply, before what was done."
)

PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603


def _ok(msg_id, result: dict) -> dict:
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def error(msg_id, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}


def _initialize(params: dict) -> dict:
    asked = params.get("protocolVersion")
    version = asked if asked in SUPPORTED_VERSIONS else PROTOCOL_VERSION
    return {
        "protocolVersion": version,
        "capabilities": {"tools": {"listChanged": False}},
        "serverInfo": SERVER_INFO,
        "instructions": INSTRUCTIONS,
    }


def _call(msg_id, params: dict, allow_write: bool) -> dict:
    name = params.get("name")
    arguments = params.get("arguments", {})
    if not isinstance(name, str) or not name:
        return error(msg_id, INVALID_PARAMS, "tools/call needs params.name, the tool's name")
    if arguments is None:
        arguments = {}
    if not isinstance(arguments, dict):
        return error(msg_id, INVALID_PARAMS, "tools/call params.arguments must be an object")
    try:
        return _ok(msg_id, tools.call(name, arguments, allow_write=allow_write))
    except tools.UnknownTool:
        return error(msg_id, INVALID_PARAMS, f"Unknown tool: {name}")


def _dispatch(msg_id, method: str, params: dict, allow_write: bool) -> dict:
    if method == "initialize":
        return _ok(msg_id, _initialize(params))
    if method == "ping":
        return _ok(msg_id, {})
    if method == "tools/list":
        return _ok(msg_id, {"tools": tools.listing(allow_write)})
    if method == "tools/call":
        return _call(msg_id, params, allow_write)
    return error(msg_id, METHOD_NOT_FOUND, f"Method not found: {method}")


def handle(message: dict, *, allow_write: bool) -> dict | None:
    if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
        return error(None, INVALID_REQUEST, "Send one JSON-RPC 2.0 object")
    method = message.get("method")
    if "id" not in message:
        return None
    msg_id = message.get("id")
    if not isinstance(method, str):
        if "result" in message or "error" in message:
            return None
        return error(msg_id, INVALID_REQUEST, "A request needs a method")
    params = message.get("params")
    if params is None:
        params = {}
    if not isinstance(params, dict):
        return error(msg_id, INVALID_PARAMS, "params must be an object")
    try:
        return _dispatch(msg_id, method, params, allow_write)
    except Exception as exc:
        print(f"[formcite mcp] {method} failed: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
        return error(msg_id, INTERNAL_ERROR, "FormCite could not answer this request")
