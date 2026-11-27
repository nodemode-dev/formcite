from dataclasses import dataclass

from fastapi import HTTPException, Request

SCOPES = ("read", "write")


class Forbidden(Exception):
    pass


@dataclass(frozen=True)
class Caller:
    host: str
    name: str
    scope: str
    token_id: str


def check(token: str | None, scope: str = "read") -> Caller:
    if scope not in SCOPES:
        raise ValueError(f"unknown scope {scope!r}")
    if not token:
        raise Forbidden("This needs a FormCite service token, and none was sent.")
    raise Forbidden("This service token is not known to FormCite.")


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
