from fastapi import APIRouter, Query

from app.routers.library import _run
from app.services import titles as svc

GROUP = "titles"
router = APIRouter(prefix="/library", tags=[GROUP])


@router.get("/untitled")
def untitled_list(limit: int = Query(50, ge=1, le=500), offset: int = Query(0, ge=0)) -> dict:
    return _run(svc.untitled_list, limit, offset)


@router.get("/items/{item_id}/title-suggestions")
def title_suggestions(item_id: str) -> dict:
    return _run(svc.suggestions, item_id)


@router.post("/items/{item_id}/title-lookup")
def title_lookup(item_id: str) -> dict:
    return _run(svc.look_up, item_id)
