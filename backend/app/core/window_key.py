import hashlib
import hmac
import json
import os
import posixpath
import re
import secrets
import sys

HEADER = "x-formcite-window-key"
LAUNCH_ENV = "FORMCITE_LAUNCH_CODE"
REFUSED = "Only the FormCite window can do this"
OPEN = ("/api/window/key", "/api/health")
GUARDED = "/api/"
SERVICE_PREFIX = "/api/cite/v1/"
MCP_PATH = "/mcp"
CLAIM_LINE = "formcite window: open "
_COLLECTION = r"^/api/library/collections/[A-Za-z0-9_-]+"
AGENT_WRITES = (
    ("POST", re.compile(r"^/api/library/collections$")),
    ("PATCH", re.compile(_COLLECTION + r"$")),
    ("POST", re.compile(_COLLECTION + r"/items$")),
    ("DELETE", re.compile(_COLLECTION + r"/items$")),
)
KEY = secrets.token_urlsafe(32)
GRANTED = 200
WRONG_CODE = 403
CLOSED = 404
TAKEN = 409


def _digest(value: str) -> bytes:
    return hashlib.sha256(value.encode("utf-8")).digest()


_GIVEN = os.environ.pop(LAUNCH_ENV, "").strip()
_CLAIM: dict = {"given": bool(_GIVEN), "digest": _digest(_GIVEN) if _GIVEN else None, "announced": False}
del _GIVEN
_KEY_DIGEST = _digest(KEY)
STATE = {"claimed": False}


def mode() -> str:
    return "launch" if _CLAIM["given"] else "dev"


def _same(given, digest: bytes | None) -> bool:
    return digest is not None and isinstance(given, str) and bool(given) and hmac.compare_digest(_digest(given), digest)


def valid(value) -> bool:
    return _same(value, _KEY_DIGEST)


def _tty() -> bool:
    try:
        return sys.stderr.isatty()
    except (AttributeError, ValueError):
        return False


def announce(base: str) -> bool:
    if _CLAIM["given"] or _CLAIM["announced"] or not _tty():
        return False
    code = secrets.token_urlsafe(18)
    _CLAIM.update(digest=_digest(code), announced=True)
    print(f"{CLAIM_LINE}{base}/#launch={code}", file=sys.stderr, flush=True)
    return True


def claim(code=None) -> tuple[str | None, int]:
    if _CLAIM["digest"] is None:
        return None, CLOSED
    if not _same(code, _CLAIM["digest"]):
        return None, WRONG_CODE
    if STATE["claimed"]:
        return None, TAKEN
    STATE["claimed"] = True
    return KEY, GRANTED


def normal(path: str) -> str:
    if not path:
        return "/"
    clean = posixpath.normpath("/" + path.lstrip("/"))
    return clean if clean != "//" else "/"


def token_checked(path: str) -> bool:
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


async def _refuse(send, detail: str) -> None:
    body = json.dumps({"detail": detail}).encode("utf-8")
    await send({"type": "http.response.start", "status": 403, "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
    await send({"type": "http.response.body", "body": body})


class WindowKeyGuard:
    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        raw = str(scope.get("path", ""))
        path = normal(raw)
        if not (path.startswith(GUARDED) or path == MCP_PATH):
            await self.app(scope, receive, send)
            return
        if raw != path or "\\" in raw:
            await _refuse(send, REFUSED)
            return
        if scope.get("method") == "OPTIONS" or path in OPEN or token_checked(path):
            await self.app(scope, receive, send)
            return
        given = next((v.decode("latin-1") for k, v in scope.get("headers", []) if k.decode("latin-1").lower() == HEADER), None)
        if valid(given):
            await self.app(scope, receive, send)
            return
        refused = REFUSED
        if agent_write(str(scope.get("method", "")), path):
            refused = await _as_agent(self.app, scope, receive, send)
            if refused is None:
                return
        await _refuse(send, refused)
