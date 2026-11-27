from typing import Any, Callable

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from app.net import overview
from app.store.errors import Invalid, NotFound

GROUP = "network"
router = APIRouter(prefix="/network", tags=[GROUP])


def _run(fn: Callable, *args, **kwargs) -> Any:
    try:
        return fn(*args, **kwargs)
    except NotFound as exc:
        raise HTTPException(404, f"not found: {exc}") from exc
    except Invalid as exc:
        raise HTTPException(422, str(exc)) from exc


class Switch(BaseModel):
    enabled: bool


@router.get("/services")
def services() -> dict:
    return _run(overview.listing)


@router.put("/services/{name}")
def set_service(name: str, body: Switch) -> dict:
    return _run(overview.set_service, name, body.enabled)


@router.put("/enabled")
def set_enabled(body: Switch) -> dict:
    return _run(overview.set_network, body.enabled)


class Contact(BaseModel):
    contact: str | None = None


@router.put("/contact")
def set_contact(body: Contact) -> dict:
    return _run(overview.set_contact, body.contact)


@router.get("/log")
def log(limit: int = Query(100, ge=1, le=5000)) -> dict:
    return _run(overview.log, limit)
