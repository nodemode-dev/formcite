from typing import Any, Callable

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from app.services import fulltext
from app.services import library as svc
from app.store import files, libraries
from app.store.errors import Invalid, NotFound

GROUP = "library"
router = APIRouter(prefix="/library", tags=[GROUP])


def _run(fn: Callable, *args, **kwargs) -> Any:
    try:
        return fn(*args, **kwargs)
    except (NotFound, libraries.UnknownLibrary) as exc:
        raise HTTPException(404, str(exc) or "not found") from exc
    except libraries.DuplicateLibrary as exc:
        raise HTTPException(409, str(exc)) from exc
    except (Invalid, files.FileStoreError, libraries.LibraryError) as exc:
        raise HTTPException(422, str(exc)) from exc


class LibraryNew(BaseModel):
    name: str
    root: str | None = None


class LibraryPick(BaseModel):
    name: str


class ItemBody(BaseModel):
    fields: dict[str, Any] | None = None
    csl: dict[str, Any] | None = None


class AttachBody(BaseModel):
    path: str
    mode: str = "copy"
    name: str | None = None


class CollectionNew(BaseModel):
    name: str
    parent_id: str | None = None


class CollectionEdit(BaseModel):
    name: str | None = None
    move: bool = False
    parent_id: str | None = None
    position: int | None = None


class ItemIds(BaseModel):
    item_ids: list[str]


class TagNames(BaseModel):
    names: list[str]


class TagRename(BaseModel):
    name: str


class NoteBody(BaseModel):
    body: str


class RelationBody(BaseModel):
    to_id: str
    kind: str = "related"


class SavedNew(BaseModel):
    name: str
    rules: Any


class SavedEdit(BaseModel):
    name: str | None = None
    rules: Any = None


def _page(sort: str, desc: bool, limit: int, offset: int) -> dict:
    return {"sort": sort, "descending": desc, "limit": limit, "offset": offset}


@router.get("/libraries")
def library_list() -> list[dict]:
    return _run(svc.library_list)


@router.get("/libraries/current")
def library_current() -> dict:
    return _run(svc.library_current)


@router.post("/libraries", status_code=201)
def library_new(body: LibraryNew) -> dict:
    return _run(svc.library_create, body.name, body.root)


@router.post("/libraries/current")
def library_use(body: LibraryPick) -> dict:
    return _run(svc.library_use, body.name)


@router.get("/items")
def item_list(
    collection: str | None = None,
    recursive: bool = False,
    tag: str | None = None,
    batch: str | None = None,
    trashed: bool = False,
    sort: str = "updated",
    desc: bool = True,
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
) -> dict:
    return _run(
        svc.item_list, collection_id=collection, recursive=recursive, tag=tag, batch_id=batch, trashed=trashed,
        **_page(sort, desc, limit, offset),
    )


@router.post("/items", status_code=201)
def item_add(body: ItemBody) -> dict:
    return _run(svc.item_add, body.fields, body.csl)


@router.get("/items/{item_id}")
def item_show(item_id: str) -> dict:
    return _run(svc.item_show, item_id)


@router.get("/items/{item_id}/csl")
def item_csl(item_id: str) -> dict:
    return _run(svc.item_csl, item_id)


@router.patch("/items/{item_id}")
def item_edit(item_id: str, body: ItemBody) -> dict:
    return _run(svc.item_edit, item_id, body.fields, body.csl)


@router.post("/items/{item_id}/trash")
def item_trash(item_id: str) -> dict:
    return _run(svc.item_trash, item_id)


@router.post("/items/{item_id}/restore")
def item_restore(item_id: str) -> dict:
    return _run(svc.item_restore, item_id)


@router.delete("/items/{item_id}")
def item_purge(item_id: str) -> dict:
    return _run(svc.item_purge, item_id)


@router.delete("/trash")
def trash_empty() -> dict:
    return _run(svc.trash_empty)


@router.get("/items/{item_id}/attachments")
def attachment_list(item_id: str) -> list[dict]:
    return _run(svc.attachment_list, item_id)


@router.post("/items/{item_id}/attachments", status_code=201)
def attachment_add(item_id: str, body: AttachBody) -> dict:
    return _run(svc.attachment_add, item_id, body.path, body.mode, body.name)


@router.delete("/attachments/{attachment_id}")
def attachment_remove(attachment_id: str) -> dict:
    return _run(svc.attachment_remove, attachment_id)


@router.get("/items/{item_id}/fulltext")
def item_fulltext(item_id: str) -> dict:
    return _run(lambda: fulltext.links(svc.item_show(item_id)))


@router.post("/items/{item_id}/fulltext/pdf")
def item_fetch_pdf(item_id: str) -> dict:
    return _run(fulltext.fetch_pdf, item_id)


@router.get("/collections")
def collection_list(tree: bool = False) -> list[dict]:
    return _run(svc.collection_list, tree)


@router.post("/collections", status_code=201)
def collection_new(body: CollectionNew) -> dict:
    return _run(svc.collection_new, body.name, body.parent_id)


@router.patch("/collections/{collection_id}")
def collection_edit(collection_id: str, body: CollectionEdit) -> dict:
    return _run(svc.collection_edit, collection_id, body.name, body.parent_id, body.move, body.position)


@router.delete("/collections/{collection_id}")
def collection_delete(collection_id: str) -> dict:
    return _run(svc.collection_delete, collection_id)


@router.post("/collections/{collection_id}/items")
def collection_add(collection_id: str, body: ItemIds) -> dict:
    return _run(svc.collection_add, collection_id, body.item_ids)


@router.delete("/collections/{collection_id}/items")
def collection_remove(collection_id: str, body: ItemIds) -> dict:
    return _run(svc.collection_remove, collection_id, body.item_ids)


@router.get("/tags")
def tag_list() -> list[dict]:
    return _run(svc.tag_list)


@router.patch("/tags/{tag_id}")
def tag_rename(tag_id: str, body: TagRename) -> dict:
    return _run(svc.tag_rename, tag_id, body.name)


@router.delete("/tags/{tag_id}")
def tag_delete(tag_id: str) -> dict:
    return _run(svc.tag_delete, tag_id)


@router.post("/items/{item_id}/tags")
def tag_add(item_id: str, body: TagNames) -> dict:
    return _run(svc.tag_add, item_id, body.names)


@router.delete("/items/{item_id}/tags")
def tag_remove(item_id: str, body: TagNames) -> dict:
    return _run(svc.tag_remove, item_id, body.names)


@router.get("/items/{item_id}/notes")
def note_list(item_id: str) -> list[dict]:
    return _run(svc.note_list, item_id)


@router.post("/items/{item_id}/notes", status_code=201)
def note_add(item_id: str, body: NoteBody) -> dict:
    return _run(svc.note_add, item_id, body.body)


@router.patch("/notes/{note_id}")
def note_edit(note_id: str, body: NoteBody) -> dict:
    return _run(svc.note_edit, note_id, body.body)


@router.delete("/notes/{note_id}")
def note_delete(note_id: str) -> dict:
    return _run(svc.note_delete, note_id)


@router.get("/items/{item_id}/relations")
def relation_list(item_id: str) -> dict:
    return _run(svc.relation_list, item_id)


@router.post("/items/{item_id}/relations", status_code=201)
def relation_add(item_id: str, body: RelationBody) -> dict:
    return _run(svc.relation_add, item_id, body.to_id, body.kind)


@router.delete("/items/{item_id}/relations")
def relation_remove(item_id: str, body: RelationBody) -> dict:
    return _run(svc.relation_remove, item_id, body.to_id, body.kind)


@router.get("/search")
def search_text(q: str, limit: int = Query(50, ge=1, le=500), offset: int = Query(0, ge=0)) -> dict:
    return _run(svc.search_text, q, limit, offset)


@router.get("/searches")
def saved_list() -> list[dict]:
    return _run(svc.saved_list)


@router.get("/searches/preview")
def saved_preview(
    rules: str, sort: str = "updated", desc: bool = True,
    limit: int = Query(50, ge=1, le=500), offset: int = Query(0, ge=0),
) -> dict:
    return _run(svc.search_rules, rules, **_page(sort, desc, limit, offset))


@router.post("/searches", status_code=201)
def saved_new(body: SavedNew) -> dict:
    return _run(svc.saved_new, body.name, body.rules)


@router.get("/searches/{search_id}")
def saved_get(search_id: str) -> dict:
    return _run(svc.saved_get, search_id)


@router.get("/searches/{search_id}/items")
def saved_run(
    search_id: str, sort: str = "updated", desc: bool = True,
    limit: int = Query(50, ge=1, le=500), offset: int = Query(0, ge=0),
) -> dict:
    return _run(svc.saved_run, search_id, **_page(sort, desc, limit, offset))


@router.patch("/searches/{search_id}")
def saved_edit(search_id: str, body: SavedEdit) -> dict:
    return _run(svc.saved_edit, search_id, body.name, body.rules)


@router.delete("/searches/{search_id}")
def saved_delete(search_id: str) -> dict:
    return _run(svc.saved_delete, search_id)
