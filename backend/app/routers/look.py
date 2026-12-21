from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core import look_store
from app.routers.service import window_only

GROUP = "look"
router = APIRouter(prefix="/api/window", tags=[GROUP], dependencies=[Depends(window_only)])


class LookPatch(BaseModel):
    mode: str | None = None
    dark: str | None = None
    light: str | None = None
    accent: str | None = None
    title_field: str | None = None
    home: str | None = None
    titlebar: str | None = None
    dock: str | None = None
    tour: str | None = None


@router.get("/look")
def read_look() -> dict:
    return look_store.state()


@router.put("/look")
def write_look(body: LookPatch) -> dict:
    return look_store.update(body.model_dump(exclude_none=True))
