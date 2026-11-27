import hmac
import json
import os
import secrets

HEADER = "x-formcite-window-key"
LAUNCH_ENV = "FORMCITE_LAUNCH_CODE"
REFUSED = "Only the FormCite window can do this"
READS = ("GET", "HEAD", "OPTIONS")
OPEN = ("/api/window/key",)
SERVICE_PREFIX = "/api/cite/v1/"
MCP_PATH = "/mcp"
KEY = secrets.token_urlsafe(32)
LAUNCH_CODE = os.environ.pop(LAUNCH_ENV, "").strip()
STATE = {"claimed": False}
GRANTED = 200
WRONG_CODE = 403
TAKEN = 409


def mode() -> str:
    return "launch" if LAUNCH_CODE else "dev"


def _same(given, expected: str) -> bool:
    return isinstance(given, str) and bool(given) and hmac.compare_digest(given.encode("utf-8"), expected.encode("utf-8"))


def valid(value) -> bool:
    return _same(value, KEY)


def claim(code=None) -> tuple[str | None, int]:
    if STATE["claimed"]:
        return None, TAKEN
    if LAUNCH_CODE and not _same(code, LAUNCH_CODE):
        return None, WRONG_CODE
    STATE["claimed"] = True
    return KEY, GRANTED


def token_checked(path: str) -> bool:
    if "/." in path or "//" in path or "\\" in path:
        return False
    return path.startswith(SERVICE_PREFIX) or path == MCP_PATH


class WindowKeyGuard:
    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] == "http" and token_checked(str(scope.get("path", ""))):
            await self.app(scope, receive, send)
            return
        if scope["type"] != "http" or scope.get("method") in READS or str(scope.get("path", "")) in OPEN:
            await self.app(scope, receive, send)
            return
        given = next((v.decode("latin-1") for k, v in scope.get("headers", []) if k.decode("latin-1").lower() == HEADER), None)
        if valid(given):
            await self.app(scope, receive, send)
            return
        body = json.dumps({"detail": REFUSED}).encode("utf-8")
        await send({"type": "http.response.start", "status": 403, "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
        await send({"type": "http.response.body", "body": body})
