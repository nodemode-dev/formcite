from typing import Any, Callable

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.service.auth import Caller, require
from app.services import formatting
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
    ids: list[str]
    style: str
    locale: str | None = None
    locators: dict[str, Any] | None = None


class BibliographyBody(BaseModel):
    ids: list[str]
    style: str
    locale: str | None = None


@router.post("/cite")
def cite(body: CiteBody, caller: Caller = Depends(reader)) -> dict:
    return _run(formatting.format_cite, body.ids, body.style, body.locale, body.locators)


@router.post("/bibliography")
def bibliography(body: BibliographyBody, caller: Caller = Depends(reader)) -> dict:
    return _run(formatting.format_bibliography, body.ids, body.style, body.locale)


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
    style: str
    locale: str | None = None


@router.post("/document")
def document(body: DocumentBody, caller: Caller = Depends(reader)) -> dict:
    citations = [c.model_dump() for c in body.citations]
    return _run(formatting.format_document, citations, body.style, body.locale)
