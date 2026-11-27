from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel

from app.routers.library import _run
from app.services import duplicates as svc

GROUP = "duplicates"
router = APIRouter(prefix="/library/duplicates", tags=[GROUP])


class CheckBody(BaseModel):
    csl: dict[str, Any]


class MergeBody(BaseModel):
    keep: str
    others: list[str]


@router.get("")
def duplicates_list() -> dict:
    return _run(svc.duplicates_list)


@router.post("/check")
def duplicates_check(body: CheckBody) -> dict:
    return _run(svc.duplicates_check, body.csl)


@router.post("/merge")
def duplicates_merge(body: MergeBody) -> dict:
    return _run(svc.duplicates_merge, body.keep, body.others)
