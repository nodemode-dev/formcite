from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core import config, window_key

GROUP = "system"
router = APIRouter()

REFUSALS = {
    window_key.WRONG_CODE: "That launch code is not this engine's; open FormCite again",
    window_key.CLOSED: "This engine hands its window key only to the window it opened: open the address FormCite printed in its terminal, or the app",
    window_key.TAKEN: "Another window already holds this engine's window key; use that window, or restart FormCite",
}


class Exchange(BaseModel):
    code: str | None = None


@router.get("/health")
def health() -> dict:
    return {"status": "ok", "app": config.APP_NAME, "version": config.VERSION, "window": window_key.mode(), "platform": "android" if config.on_android() else "desktop"}


@router.post("/window/key")
def claim_window_key(given: Exchange | None = None) -> dict:
    key, status = window_key.claim(given.code if given else None)
    if key is None:
        raise HTTPException(status, REFUSALS[status])
    return {"key": key}


@router.post("/system/ping")
def ping() -> dict:
    return {"status": "ok", "group": GROUP, "pong": True}
