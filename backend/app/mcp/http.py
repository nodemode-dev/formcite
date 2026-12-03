import json
import time
from contextvars import ContextVar
from urllib.parse import urlsplit

from app.core.local_guard import LOOPBACK

REVISION = "2025-11-25"
UNSTATED_VERSION = "2025-03-26"
VERSION_HEADER = "mcp-protocol-version"
SESSION_HEADER = "mcp-session-id"
MAX_BODY = 1024 * 1024
CALL_SECONDS = 30.0
ANSWER_MARGIN = 8.0
WORKERS = 64
ARRIVED: ContextVar[float | None] = ContextVar("formcite_mcp_arrived", default=None)


def budget(asked: float) -> float:
    arrived = ARRIVED.get()
    if arrived is None:
        return asked
    left = CALL_SECONDS - ANSWER_MARGIN - (time.monotonic() - arrived)
    return max(0.0, min(asked, left))

PARSE_ERROR = -32700
INVALID_REQUEST = -32600
INTERNAL_ERROR = -32603

ACCEPTED = 202
BAD_REQUEST = 400
FORBIDDEN = 403
NOT_ALLOWED = 405
NOT_ACCEPTABLE = 406
TOO_LARGE = 413

NO_STREAM = "FormCite offers no event stream and no sessions at /mcp: send each JSON-RPC message as its own POST."
FOREIGN_ORIGIN = "FormCite answers MCP clients on this computer only, and this request came from a web page elsewhere."
TOO_BIG = f"The message is larger than {MAX_BODY // 1024} KiB, the most FormCite reads in one request."
NOT_JSON = "The request body is not valid JSON."
BATCH = f"Send one JSON-RPC message per POST: revision {REVISION} of the MCP transport has no batches."
NOT_MESSAGE = "The request body is not a JSON-RPC 2.0 message."
WANTS_OTHER = "This endpoint answers application/json, which the Accept header does not allow."


class Refused(Exception):
    def __init__(self, status: int, message: str, code: int = INVALID_REQUEST, msg_id=None) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.msg_id = msg_id


def error(msg_id, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}


def origin_ok(origin: str | None) -> bool:
    if origin is None:
        return True
    try:
        parts = urlsplit(origin.strip())
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and (parts.hostname or "").lower() in LOOPBACK


def accepts_json(accept: str | None) -> bool:
    if not accept or not accept.strip():
        return True
    kinds = {part.split(";", 1)[0].strip().lower() for part in accept.split(",")}
    return bool(kinds & {"application/json", "application/*", "*/*"})


def parse(body: bytes) -> dict:
    try:
        message = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        raise Refused(BAD_REQUEST, NOT_JSON, PARSE_ERROR) from None
    if isinstance(message, list):
        raise Refused(BAD_REQUEST, BATCH)
    if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
        raise Refused(BAD_REQUEST, NOT_MESSAGE)
    if "method" in message and not isinstance(message["method"], str):
        raise Refused(BAD_REQUEST, NOT_MESSAGE, msg_id=message.get("id"))
    if "method" not in message and "id" not in message:
        raise Refused(BAD_REQUEST, NOT_MESSAGE)
    return message


def too_slow(seconds: float) -> str:
    return f"The call took longer than {seconds:g} seconds and was given up."


def is_request(message: dict) -> bool:
    return "method" in message and "id" in message


def check_version(header: str | None, message: dict, supported: tuple[str, ...]) -> None:
    if message.get("method") == "initialize" and not header:
        return
    version = (header or "").strip() or UNSTATED_VERSION
    if version not in supported:
        said = f"version {version}" if header else f"version {UNSTATED_VERSION}, which a request without an MCP-Protocol-Version header is read as"
        raise Refused(BAD_REQUEST, f"FormCite does not speak MCP protocol {said}; it speaks {', '.join(supported)}.", msg_id=message.get("id"))
