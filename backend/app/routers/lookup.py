from typing import Any, Callable

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services import lookup as svc
from app.store import libraries
from app.store.errors import Invalid, NotFound

GROUP = "lookup"
router = APIRouter(prefix="/library", tags=[GROUP])


def _run(fn: Callable, *args, **kwargs) -> Any:
    try:
        return fn(*args, **kwargs)
    except (NotFound, libraries.UnknownLibrary) as exc:
        raise HTTPException(404, str(exc) or "not found") from exc
    except (Invalid, libraries.LibraryError) as exc:
        raise HTTPException(422, str(exc)) from exc


class LookupBody(BaseModel):
    text: str
    kind: str | None = None


class AddBody(LookupBody):
    on_duplicate: str = "skip"


@router.get("/lookup/kinds")
def lookup_kinds() -> list[dict]:
    return _run(svc.kinds)


@router.post("/lookup")
def lookup_preview(body: LookupBody) -> dict:
    return _run(svc.preview, body.text, body.kind)


@router.post("/items/from-identifier", status_code=201)
def add_from_identifier(body: AddBody) -> dict:
    return _run(svc.add, body.text, on_duplicate=body.on_duplicate, kind=body.kind)
