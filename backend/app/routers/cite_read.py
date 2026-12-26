from typing import Any, Callable

from fastapi import APIRouter, Depends, HTTPException, Query

from app.service.auth import Caller, require
from app.services import cite_view as view
from app.services import filetext, formatting
from app.services import library as svc
from app.store import files, libraries
from app.store.errors import Invalid, NotFound

GROUP = "cite_read"
router = APIRouter(prefix="/cite/v1", tags=[GROUP])
reader = require("read")
AS_PATTERN = "^formtxt$"
IN_PATTERN = "^(library|files)$"
MAX_OFFSET = 2**53


def _run(fn: Callable, *args, **kwargs) -> Any:
    try:
        return fn(*args, **kwargs)
    except (NotFound, libraries.UnknownLibrary) as exc:
        raise HTTPException(404, str(exc) or "not found") from exc
    except (Invalid, files.FileStoreError, libraries.LibraryError) as exc:
        raise HTTPException(422, str(exc)) from exc
    except filetext.StillReading as exc:
        raise HTTPException(503, str(exc), headers={"Retry-After": "2"}) from exc


@router.get("/status")
def status(caller: Caller = Depends(reader)) -> dict:
    return _run(view.status, caller.host, caller.scope)


@router.get("/search")
def search(
    q: str = Query(..., min_length=1),
    limit: int = Query(25, ge=1),
    offset: int = Query(0, ge=0, le=MAX_OFFSET),
    in_: str = Query("library", alias="in", pattern=IN_PATTERN),
    caller: Caller = Depends(reader),
) -> dict:
    return _run(view.search_files if in_ == "files" else view.search, q, limit, offset)


@router.get("/items")
def item_list(
    collection: str | None = None,
    tag: str | None = None,
    sort: str = "updated",
    desc: bool = True,
    limit: int = Query(25, ge=1),
    offset: int = Query(0, ge=0),
    as_: str | None = Query(None, alias="as", pattern=AS_PATTERN),
    caller: Caller = Depends(reader),
) -> dict:
    return _run(view.item_list, collection, tag, sort, desc, limit, offset, as_)


@router.get("/items/by-file")
def items_by_file(sha256: str = Query(..., min_length=1), caller: Caller = Depends(reader)) -> dict:
    return _run(view.items_by_file, sha256)


@router.get("/items/{item_id}/text")
def item_text(
    item_id: str,
    from_: int = Query(0, alias="from", ge=0, le=MAX_OFFSET),
    count: int = Query(50, ge=1),
    attachment: str | None = None,
    caller: Caller = Depends(reader),
) -> dict:
    return _run(view.item_text, item_id, from_, count, attachment)


@router.get("/items/{item_id}")
def item_show(
    item_id: str,
    as_: str | None = Query(None, alias="as", pattern=AS_PATTERN),
    caller: Caller = Depends(reader),
) -> dict:
    return _run(view.item_show, item_id, caller.scope, as_)


@router.get("/items/{item_id}/csl")
def item_csl(
    item_id: str,
    as_: str | None = Query(None, alias="as", pattern=AS_PATTERN),
    caller: Caller = Depends(reader),
) -> dict:
    return _run(view.item_csl, item_id, as_)


@router.get("/items/{item_id}/attachments")
def attachment_list(item_id: str, caller: Caller = Depends(reader)) -> list[dict]:
    return _run(view.attachment_list, item_id, caller.scope)


@router.get("/collections")
def collection_list(tree: bool = False, caller: Caller = Depends(reader)) -> list[dict]:
    return _run(svc.collection_list, tree)


@router.get("/tags")
def tag_list(caller: Caller = Depends(reader)) -> list[dict]:
    return _run(svc.tag_list)


def _engine(fn: Callable) -> dict:
    found = formatting.status()
    if not found["available"]:
        raise HTTPException(503, found["reason"] or "the citation style engine is not available")
    return _run(fn)


@router.get("/styles")
def styles(caller: Caller = Depends(reader)) -> dict:
    return _engine(formatting.styles)


@router.get("/locales")
def locales(caller: Caller = Depends(reader)) -> dict:
    return _engine(formatting.locales)
