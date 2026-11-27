from typing import Any, Callable

from fastapi import APIRouter, Depends, HTTPException, Query

from app.service.auth import Caller, require
from app.services import cite_view as view
from app.store import files, libraries
from app.store.errors import Invalid, NotFound

GROUP = "cite_read"
router = APIRouter(prefix="/cite/v1", tags=[GROUP])
reader = require("read")


def _run(fn: Callable, *args, **kwargs) -> Any:
    try:
        return fn(*args, **kwargs)
    except (NotFound, libraries.UnknownLibrary) as exc:
        raise HTTPException(404, str(exc) or "not found") from exc
    except (Invalid, files.FileStoreError, libraries.LibraryError) as exc:
        raise HTTPException(422, str(exc)) from exc


@router.get("/status")
def status(caller: Caller = Depends(reader)) -> dict:
    return _run(view.status, caller.host, caller.scope)


@router.get("/search")
def search(
    q: str = Query(..., min_length=1),
    limit: int = Query(25, ge=1),
    offset: int = Query(0, ge=0),
    caller: Caller = Depends(reader),
) -> dict:
    return _run(view.search, q, limit, offset)
