from typing import Any, Callable

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.routers.service import window_only
from app.services import opener, window_rows
from app.store.errors import Invalid, NotFound

GROUP = "window"
router = APIRouter(prefix="/library", tags=[GROUP])


def _run(fn: Callable, *args, **kwargs) -> Any:
    try:
        return fn(*args, **kwargs)
    except NotFound as exc:
        raise HTTPException(404, str(exc) or "not found") from exc
    except Invalid as exc:
        raise HTTPException(422, str(exc)) from exc


class UrlBody(BaseModel):
    url: str


@router.get("/rows")
def rows(
    scope: str = "all",
    id: str | None = None,
    q: str | None = None,
    sort: str = "title",
    desc: bool = False,
    offset: int = Query(0, ge=0),
    limit: int = Query(200, ge=1, le=window_rows.MAX_LIMIT),
) -> dict:
    return _run(
        window_rows.list_rows,
        scope=scope,
        scope_id=id,
        q=q,
        sort=sort,
        desc=desc,
        offset=offset,
        limit=limit,
    )


@router.get("/rows/{item_id}/position")
def row_position(
    item_id: str,
    scope: str = "all",
    id: str | None = None,
    q: str | None = None,
    sort: str = "title",
    desc: bool = False,
    include_trashed: bool = False,
) -> dict:
    return _run(
        window_rows.row_position,
        item_id,
        scope=scope,
        scope_id=id,
        q=q,
        sort=sort,
        desc=desc,
        include_trashed=include_trashed,
    )


@router.get("/rows/{item_id}")
def row(item_id: str) -> dict:
    return _run(window_rows.one_row, item_id)


@router.post("/attachments/{attachment_id}/open", dependencies=[Depends(window_only)])
def open_attachment(attachment_id: str) -> dict:
    return _run(opener.open_attachment, attachment_id)


@router.get("/attachments/{attachment_id}/file", dependencies=[Depends(window_only)])
def attachment_file(attachment_id: str) -> FileResponse:
    path = _run(opener.stored_pdf, attachment_id)
    return FileResponse(path, media_type="application/pdf", headers={"cache-control": "no-store", "x-content-type-options": "nosniff"})


@router.post("/open-url", dependencies=[Depends(window_only)])
def open_url(body: UrlBody) -> dict:
    return _run(opener.open_url, body.url)


@router.post("/items/{item_id}/open-arxiv", dependencies=[Depends(window_only)])
def open_arxiv(item_id: str) -> dict:
    return _run(opener.open_arxiv, item_id)
