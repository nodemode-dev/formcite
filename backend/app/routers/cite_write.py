from typing import Any, Callable

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

from app.service import auth, writelog
from app.service.auth import Caller, require
from app.services import formatting, library, lookup, transfer
from app.store import libraries
from app.store.errors import Invalid, NotFound

GROUP = "cite_write"
router = APIRouter(prefix="/cite/v1", tags=[GROUP])
reader = require("read")


def _run(fn: Callable, *args, **kwargs) -> Any:
    try:
        return fn(*args, **kwargs)
    except (NotFound, libraries.UnknownLibrary) as exc:
        raise HTTPException(404, f"not found: {exc}") from exc
    except (Invalid, libraries.LibraryError) as exc:
        raise HTTPException(422, str(exc)) from exc


class CiteBody(BaseModel):
    ids: list[str] | None = None
    items: list[dict[str, Any]] | None = None
    style: str
    locale: str | None = None
    locators: dict[str, Any] | None = None


class BibliographyBody(BaseModel):
    ids: list[str] | None = None
    items: list[dict[str, Any]] | None = None
    style: str
    locale: str | None = None


@router.post("/cite")
def cite(body: CiteBody, caller: Caller = Depends(reader)) -> dict:
    return _run(formatting.format_cite, body.ids, body.style, body.locale, body.locators, body.items)


@router.post("/bibliography")
def bibliography(body: BibliographyBody, caller: Caller = Depends(reader)) -> dict:
    return _run(formatting.format_bibliography, body.ids, body.style, body.locale, body.items)


class PreviewBody(BaseModel):
    items: list[dict[str, Any]]
    style: str
    locale: str | None = None


@router.post("/preview")
def preview(body: PreviewBody, caller: Caller = Depends(reader)) -> dict:
    return _run(formatting.preview, body.items, body.style, body.locale)


class OwnStyleBody(BaseModel):
    ids: list[str]
    style_xml: str
    locale: str | None = None


@router.post("/own-style")
def own_style(body: OwnStyleBody, caller: Caller = Depends(reader)) -> dict:
    return _run(formatting.format_with_style, body.ids, body.style_xml, body.locale)


class Citation(BaseModel):
    ids: list[str]
    locators: dict[str, Any] | None = None


class DocumentBody(BaseModel):
    citations: list[Citation]
    items: list[dict[str, Any]] | None = None
    style: str
    locale: str | None = None


@router.post("/document")
def document(body: DocumentBody, caller: Caller = Depends(reader)) -> dict:
    citations = [c.model_dump() for c in body.citations]
    return _run(formatting.format_document, citations, body.style, body.locale, body.items)


def writer(request: Request) -> Caller:
    token = auth.bearer(request)
    try:
        return auth.check(token, "write")
    except auth.Forbidden as exc:
        try:
            holder = auth.check(token, "read")
        except auth.Forbidden:
            holder = None
        if holder is not None:
            writelog.record(holder, f"{request.method} {request.url.path}", outcome="refused", error=str(exc))
        raise HTTPException(403, str(exc)) from None


def _write(caller: Caller, route: str, made: Callable[[Any], tuple[list[str], list[str]]], fn: Callable, *args, **kwargs) -> Any:
    try:
        result = _run(fn, *args, **kwargs)
    except HTTPException as exc:
        writelog.record(caller, route, outcome="refused", error=str(exc.detail))
        raise
    created, changed = made(result)
    writelog.record(caller, route, outcome="ok", created=created, changed=changed)
    return result


class ItemBody(BaseModel):
    csl: dict[str, Any] | None = None
    fields: dict[str, Any] | None = None


@router.post("/items", status_code=201)
def item_add(body: ItemBody, caller: Caller = Depends(writer)) -> dict:
    if body.csl is None and body.fields is None:
        writelog.record(caller, "POST /api/cite/v1/items", outcome="refused", error="give csl or fields")
        raise HTTPException(422, "give csl or fields")
    return _write(caller, "POST /api/cite/v1/items", lambda r: ([r["id"]], []),
                  library.item_add, body.fields, body.csl)


class IdentifierBody(BaseModel):
    text: str
    on_duplicate: str = "skip"


@router.post("/items/from-identifier", status_code=201)
def item_from_identifier(body: IdentifierBody, caller: Caller = Depends(writer)) -> dict:
    return _write(caller, "POST /api/cite/v1/items/from-identifier",
                  lambda r: ([r["item"]["id"]] if r.get("added") else [], []),
                  lookup.add, body.text, on_duplicate=body.on_duplicate)


class ImportBody(BaseModel):
    text: str
    format: str
    on_duplicate: str = "skip"
    keywords_as_tags: bool = False


@router.post("/import", status_code=201)
def import_records(body: ImportBody, caller: Caller = Depends(writer)) -> dict:
    return _write(caller, "POST /api/cite/v1/import", lambda r: (list(r["added"]), []),
                  transfer.run_import_text, body.text, body.format, body.on_duplicate, body.keywords_as_tags)


class TagNames(BaseModel):
    names: list[str]


@router.post("/items/{item_id}/tags")
def tag_add(item_id: str, body: TagNames, caller: Caller = Depends(writer)) -> dict:
    return _write(caller, f"POST /api/cite/v1/items/{item_id}/tags", lambda r: ([], [item_id]),
                  library.tag_add, item_id, body.names)
