import hmac
import json
import os
import re
import secrets

HEADER = "x-formcite-window-key"
LAUNCH_ENV = "FORMCITE_LAUNCH_CODE"
REFUSED = "Only the FormCite window can do this"
READS = ("GET", "HEAD", "OPTIONS")
OPEN = ("/api/window/key",)
SERVICE_PREFIX = "/api/cite/v1/"
MCP_PATH = "/mcp"
_COLLECTION = r"^/api/library/collections/[A-Za-z0-9_-]+"
AGENT_WRITES = (
    ("POST", re.compile(r"^/api/library/collections$")),
    ("PATCH", re.compile(_COLLECTION + r"$")),
    ("POST", re.compile(_COLLECTION + r"/items$")),
    ("DELETE", re.compile(_COLLECTION + r"/items$")),
)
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


def agent_write(method: str, path: str) -> bool:
    return any(method == want and shape.match(path) for want, shape in AGENT_WRITES)


def _bearer(scope) -> str | None:
    value = next((v.decode("latin-1") for k, v in scope.get("headers", []) if k.decode("latin-1").lower() == "authorization"), "")
    kind, _, token = value.partition(" ")
    return token.strip() if kind.lower() == "bearer" and token.strip() else None


async def _as_agent(app, scope, receive, send) -> str | None:
    from app.service import auth, writelog

    route = f"{scope.get('method')} {scope.get('path')}"
    try:
        caller = auth.check(_bearer(scope), "write")
    except auth.Forbidden as exc:
        return f"{REFUSED}, or an app holding a service token that may write. {exc}"
    status = {"code": 500}

    async def noted(message) -> None:
        if message.get("type") == "http.response.start":
            status["code"] = int(message.get("status", 500))
        await send(message)

    await app(scope, receive, noted)
    ok = status["code"] < 400
    writelog.record(caller, route, outcome="ok" if ok else "refused", error=None if ok else f"status {status['code']}")
    return None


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
        refused = REFUSED
        if agent_write(str(scope.get("method", "")), str(scope.get("path", ""))):
            refused = await _as_agent(self.app, scope, receive, send)
            if refused is None:
                return
        body = json.dumps({"detail": refused}).encode("utf-8")
        await send({"type": "http.response.start", "status": 403, "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
        await send({"type": "http.response.body", "body": body})
