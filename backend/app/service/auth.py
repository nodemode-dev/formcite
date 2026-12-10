from dataclasses import dataclass

from fastapi import HTTPException, Request

from app.service import store

SCOPES = store.SCOPES
TAB_HOST = "FormCite dock"


class Forbidden(Exception):
    pass


@dataclass(frozen=True)
class Caller:
    host: str
    name: str
    scope: str
    token_id: str


def check(token: str | None, scope: str = "read", for_mcp: bool = False) -> Caller:
    if scope not in SCOPES:
        raise ValueError(f"unknown scope {scope!r}")
    if not token:
        raise Forbidden("This needs a FormCite service token, and none was sent.")
    rec = store.find(token) if token.startswith(store.PREFIX) else None
    if rec is None:
        raise Forbidden("This service token is not known to FormCite.")
    if rec.get("revoked"):
        raise Forbidden("This service token was revoked by the person who uses FormCite.")
    if rec["host"] == TAB_HOST and not for_mcp:
        raise Forbidden("A dock tab's token reaches FormCite's MCP server only.")
    if scope == "write" and rec["scope"] != "write":
        raise Forbidden("This service token may only read, and this asks to write.")
    return Caller(host=rec["host"], name=rec["name"], scope=rec["scope"], token_id=rec["id"])


def bearer(request: Request) -> str | None:
    value = request.headers.get("authorization", "")
    kind, _, token = value.partition(" ")
    if kind.lower() != "bearer" or not token.strip():
        return None
    return token.strip()


def require(scope: str = "read"):
    if scope not in SCOPES:
        raise ValueError(f"unknown scope {scope!r}")

    def dependency(request: Request) -> Caller:
        try:
            return check(bearer(request), scope)
        except Forbidden as exc:
            raise HTTPException(status_code=403, detail=str(exc)) from None

    return dependency
