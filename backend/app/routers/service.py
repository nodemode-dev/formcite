from typing import Any, Callable

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel

from app.core import window_key
from app.service import pairing, store
from app.store.errors import Invalid, NotFound


def window_only(x_formcite_window_key: str | None = Header(default=None)) -> None:
    if not window_key.valid(x_formcite_window_key):
        raise HTTPException(403, window_key.REFUSED)


GROUP = "service"
router = APIRouter(prefix="/service", tags=[GROUP], dependencies=[Depends(window_only)])


def _run(fn: Callable, *args, **kwargs) -> Any:
    try:
        return fn(*args, **kwargs)
    except NotFound as exc:
        raise HTTPException(404, f"not found: {exc}") from exc
    except Invalid as exc:
        raise HTTPException(422, str(exc)) from exc


class Approval(BaseModel):
    scope: str | None = None


@router.get("/requests")
def requests() -> dict:
    return {"requests": _run(pairing.listing)}


@router.post("/requests/{request_id}/approve")
def approve(request_id: str, body: Approval | None = None) -> dict:
    return _run(pairing.approve, request_id, body.scope if body else None)


@router.post("/requests/{request_id}/deny")
def deny(request_id: str) -> dict:
    return _run(pairing.deny, request_id)


@router.post("/requests/{request_id}/withdraw")
def withdraw(request_id: str) -> dict:
    return _run(pairing.withdraw, request_id)


@router.get("/tokens")
def tokens() -> dict:
    return {"tokens": _run(store.tokens)}


@router.delete("/tokens/{token_id}")
def revoke(token_id: str) -> dict:
    return _run(store.revoke, token_id)
