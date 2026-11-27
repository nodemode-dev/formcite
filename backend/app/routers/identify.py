from typing import Any, Callable

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services import identify as svc
from app.store import files, libraries
from app.store.errors import Invalid, NotFound

GROUP = "identify"
router = APIRouter(prefix="/library", tags=[GROUP])


def _run(fn: Callable, *args, **kwargs) -> Any:
    try:
        return fn(*args, **kwargs)
    except (NotFound, libraries.UnknownLibrary) as exc:
        raise HTTPException(404, str(exc) or "not found") from exc
    except (Invalid, files.FileStoreError, libraries.LibraryError) as exc:
        raise HTTPException(422, str(exc)) from exc


class IdentifyBody(BaseModel):
    path: str
    attach: str = "copy"
    add: bool = True
    on_duplicate: str = "skip"


class ScanBody(BaseModel):
    path: str


@router.post("/identify")
def identify_file(body: IdentifyBody) -> dict:
    return _run(svc.identify_file, body.path, attach=body.attach, on_duplicate=body.on_duplicate, add=body.add)


@router.post("/identify/scan")
def identify_scan(body: ScanBody) -> dict:
    return _run(svc.scan, body.path)
