from typing import Any, Callable

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel

from app.core import window_key
from app.service import pairing, store
from app.store.errors import Invalid, NotFound

GROUP = "pair"
router = APIRouter(prefix="/cite/v1/pair", tags=[GROUP])


def _run(fn: Callable, *args, **kwargs) -> Any:
    try:
        return fn(*args, **kwargs)
    except NotFound as exc:
        raise HTTPException(404, f"not found: {exc}") from exc
    except pairing.WrongSecret as exc:
        raise HTTPException(403, str(exc)) from exc
    except store.TooMany as exc:
        raise HTTPException(429, str(exc)) from exc
    except Invalid as exc:
        raise HTTPException(422, str(exc)) from exc


class Ask(BaseModel):
    host: str
    name: str | None = None
    scope: str = "read"


@router.post("")
def ask(body: Ask) -> dict:
    return _run(pairing.ask, body.host, body.name, body.scope)


@router.get("/approved/waiting")
def approved_waiting(x_formcite_window_key: str | None = Header(default=None)) -> dict:
    if not window_key.valid(x_formcite_window_key):
        raise HTTPException(403, window_key.REFUSED)
    rows = [r for r in _run(pairing.listing, True) if r["status"] == "approved"]
    return {"requests": rows}


@router.get("/{request_id}")
def collect(request_id: str, x_formcite_pair_secret: str | None = Header(default=None)) -> dict:
    return _run(pairing.collect, request_id, x_formcite_pair_secret)
