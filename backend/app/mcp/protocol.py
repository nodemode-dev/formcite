from app import __version__
from app.mcp import tools

PROTOCOL_VERSION = "2025-06-18"
SUPPORTED_VERSIONS = (PROTOCOL_VERSION,)
SERVER_INFO = {"name": "formcite", "title": "FormCite", "version": __version__}

METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603


def _ok(msg_id, result: dict) -> dict:
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def _error(msg_id, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}


def _initialize(params: dict) -> dict:
    asked = params.get("protocolVersion")
    version = asked if asked in SUPPORTED_VERSIONS else PROTOCOL_VERSION
    return {"protocolVersion": version, "capabilities": {"tools": {"listChanged": False}}, "serverInfo": SERVER_INFO}


def handle(message: dict, *, allow_write: bool) -> dict | None:
    method = message.get("method")
    msg_id = message.get("id")
    params = message.get("params") or {}
    if "id" not in message:
        return None
    if method == "initialize":
        return _ok(msg_id, _initialize(params))
    if method == "ping":
        return _ok(msg_id, {})
    if method == "tools/list":
        return _ok(msg_id, {"tools": tools.listing(allow_write)})
    if method == "tools/call":
        return _ok(msg_id, tools.call(params.get("name", ""), params.get("arguments") or {}, allow_write=allow_write))
    return _error(msg_id, METHOD_NOT_FOUND, f"Method not found: {method}")
