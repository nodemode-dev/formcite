from typing import Any, Callable

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from app.routers.service import window_only
from app.services import window_bridge
from app.store.errors import Invalid, NotFound

GROUP = "window_bridge"
router = APIRouter(prefix="/window/commands", tags=[GROUP], dependencies=[Depends(window_only)])


def _run(fn: Callable, *args, **kwargs) -> Any:
    try:
        return fn(*args, **kwargs)
    except NotFound as exc:
        raise HTTPException(404, f"not found: {exc}") from exc
    except Invalid as exc:
        raise HTTPException(422, str(exc)) from exc


class Catalog(BaseModel):
    commands: list[dict] = Field(default_factory=list, max_length=400)


class Outcome(BaseModel):
    ok: bool
    result: dict | None = None
    error: str | None = Field(None, max_length=2000)


@router.put("")
def publish(body: Catalog) -> dict:
    return window_bridge.publish(body.commands)


@router.get("")
def listing() -> dict:
    return window_bridge.catalog()


@router.get("/next")
def next_run(wait: float = Query(20.0, ge=0, le=window_bridge.MAX_WAIT), session: str = Query("", max_length=64)) -> dict:
    return {"run": window_bridge.next_run(wait, session)}


@router.post("/runs/{run_id}")
def finish(run_id: str, body: Outcome) -> dict:
    return _run(window_bridge.finish, run_id, body.ok, body.result, body.error)
