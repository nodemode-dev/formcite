from typing import Any, Callable

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services import formatting as svc
from app.store.errors import Invalid, NotFound

GROUP = "format"
router = APIRouter(prefix="/format", tags=[GROUP])


def _run(fn: Callable, *args, **kwargs) -> Any:
    try:
        return fn(*args, **kwargs)
    except NotFound as exc:
        raise HTTPException(404, f"not found: {exc}") from exc
    except Invalid as exc:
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


class PreviewBody(BaseModel):
    items: list[dict[str, Any]]
    style: str
    locale: str | None = None


class OwnStyleBody(BaseModel):
    ids: list[str]
    style_xml: str
    locale: str | None = None


@router.get("/status")
def status() -> dict:
    return svc.status()


@router.get("/styles")
def styles() -> dict:
    return _run(svc.styles)


@router.get("/locales")
def locales() -> dict:
    return _run(svc.locales)


@router.post("/cite")
def cite(body: CiteBody) -> dict:
    return _run(svc.format_cite, body.ids, body.style, body.locale, body.locators)


@router.post("/bibliography")
def bibliography(body: BibliographyBody) -> dict:
    return _run(svc.format_bibliography, body.ids, body.style, body.locale)


@router.post("/preview")
def preview(body: PreviewBody) -> dict:
    return _run(svc.preview, body.items, body.style, body.locale)


@router.post("/own-style")
def own_style(body: OwnStyleBody) -> dict:
    return _run(svc.format_with_style, body.ids, body.style_xml, body.locale)
