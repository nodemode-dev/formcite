from typing import Any, Callable

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel

from app.services import transfer as svc
from app.store import libraries
from app.store.errors import Invalid, NotFound

GROUP = "transfer"
router = APIRouter(prefix="/library", tags=[GROUP])
MEDIA_TYPES = {
    "bibtex": "application/x-bibtex",
    "ris": "application/x-research-info-systems",
    "csljson": "application/vnd.citationstyles.csl+json",
}
SUFFIXES = {"bibtex": "bib", "ris": "ris", "csljson": "json"}


def _run(fn: Callable, *args, **kwargs) -> Any:
    try:
        return fn(*args, **kwargs)
    except (NotFound, libraries.UnknownLibrary) as exc:
        raise HTTPException(404, str(exc) or "not found") from exc
    except (Invalid, libraries.LibraryError) as exc:
        raise HTTPException(422, str(exc)) from exc


class ImportBody(BaseModel):
    text: str | None = None
    path: str | None = None
    format: str | None = None
    on_duplicate: str = "skip"
    keywords_as_tags: bool = False


class FromKeywordsBody(BaseModel):
    collection: str | None = None
    dry_run: bool = False


@router.post("/import", status_code=201)
def import_records(body: ImportBody) -> dict:
    if (body.text is None) == (body.path is None):
        raise HTTPException(422, "give either text or path")
    if body.path is not None:
        return _run(svc.run_import_file, body.path, body.format, body.on_duplicate, body.keywords_as_tags)
    if not body.format:
        found = svc.formats.sniff(body.text)
        if found is None:
            raise HTTPException(422, "cannot tell the format of the text; pass format")
        body.format = found
    return _run(svc.run_import_text, body.text, body.format, body.on_duplicate, body.keywords_as_tags)


@router.post("/tags/from-keywords")
def tags_from_keywords(body: FromKeywordsBody) -> dict:
    return _run(svc.run_tags_from_keywords, body.collection, body.dry_run)


@router.get("/export")
def export_records(
    format: str = "bibtex",
    ids: str | None = None,
    collection: str | None = None,
    tag: str | None = None,
) -> Response:
    chosen = [part.strip() for part in ids.split(",") if part.strip()] if ids else None
    text = _run(svc.run_export, chosen, format, collection, tag)
    key = format.strip().lower()
    return Response(
        content=text,
        media_type=f"{MEDIA_TYPES.get(key, 'text/plain')}; charset=utf-8",
        headers={"content-disposition": f'inline; filename="formcite.{SUFFIXES.get(key, "txt")}"'},
    )


@router.get("/formats")
def format_list() -> list[dict]:
    return _run(svc.format_list)


@router.get("/batches")
def batch_list() -> list[dict]:
    return _run(svc.batch_list)


@router.delete("/batches/{batch_id}")
def batch_delete(batch_id: str) -> dict:
    return _run(svc.batch_delete, batch_id)
