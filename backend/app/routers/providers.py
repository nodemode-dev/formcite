import secrets
import threading
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.routers.service import window_only
from app.services import providers as svc

GROUP = "providers"
router = APIRouter(tags=[GROUP], dependencies=[Depends(window_only)])
SYSTEM = ("You are the Assistant inside FormCite, a person's citation library. You act only through the tools given, each one a "
          "command of the FormCite window the person has open, and you say plainly what you did. When a request needs something "
          "no tool does, say so in one sentence instead of guessing.")
ROUNDS = 12
_talks: dict[str, dict] = {}
_lock = threading.Lock()


Rows = list[dict[str, Any]]


class ProvidersBody(BaseModel):
    active: str = Field(max_length=48)
    list: Rows = Field(max_length=64)


class KeyBody(BaseModel):
    key: str = Field(min_length=1, max_length=4096)


class AssistantBody(BaseModel):
    enabled: bool


class Tool(BaseModel):
    name: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    description: str = Field(max_length=1024)
    schema_: dict[str, Any] = Field(alias="schema")


class TurnBody(BaseModel):
    question: str = Field(min_length=1, max_length=20_000)
    tools: list[Tool] = Field(default_factory=list, max_length=128)


class Result(BaseModel):
    id: str = Field(max_length=200)
    text: str = Field(max_length=100_000)


class AnswerBody(BaseModel):
    results: list[Result] = Field(max_length=64)


def _fail(exc: svc.ProviderError, status: int = 422) -> HTTPException:
    return HTTPException(status, str(exc))


def _view(data: dict) -> dict:
    try:
        keys = svc.key_views(data)
    except svc.ProviderError as exc:
        raise _fail(exc, 409) from None
    have = {k["id"] for k in keys if k["present"]}
    ready = [p["id"] for p in data["list"] if p.get("base_url") and p.get("model") and (svc.preset_local(p) or p["id"] in have)]
    return {"providers": data, "keys": keys, "assistant": {"enabled": svc.assistant_enabled()}, "ready": ready}


@router.get("/providers")
def read_providers() -> dict:
    return _view(svc.stored())


@router.put("/providers")
def write_providers(body: ProvidersBody) -> dict:
    try:
        return _view(svc.save(body.model_dump()))
    except svc.ProviderError as exc:
        raise _fail(exc) from None


@router.put("/providers/{pid}/key")
def set_key(pid: str, body: KeyBody) -> dict:
    if svc.find(svc.stored(), pid) is None:
        raise HTTPException(404, f"There is no provider {pid}.")
    try:
        svc.key_set(pid, body.key)
    except svc.ProviderError as exc:
        raise _fail(exc) from None
    return _view(svc.stored())


@router.delete("/providers/{pid}/key")
def clear_key(pid: str) -> dict:
    try:
        svc.key_clear(pid)
    except svc.ProviderError as exc:
        raise _fail(exc, 409) from None
    return _view(svc.stored())


@router.get("/providers/{pid}/models")
def list_models(pid: str) -> dict:
    p = svc.find(svc.stored(), pid)
    if p is None:
        raise HTTPException(404, f"There is no provider {pid}.")
    try:
        return {"models": svc.models(p)}
    except svc.ProviderError as exc:
        raise _fail(exc, 502) from None


@router.put("/assistant")
def switch_assistant(body: AssistantBody) -> dict:
    return {"enabled": svc.set_assistant(body.enabled)}


def _said(talk: dict) -> dict:
    try:
        text, calls = talk["conversation"].step()
    except svc.ProviderError as exc:
        _drop(talk["id"])
        raise _fail(exc, 502) from None
    talk["rounds"] += 1
    talk["calls"] = calls
    if not calls or talk["rounds"] >= ROUNDS:
        _drop(talk["id"])
        calls = []
    return {"id": talk["id"], "text": text, "calls": calls}


def _drop(tid: str) -> None:
    with _lock:
        _talks.pop(tid, None)


@router.post("/assistant/turn")
def start_turn(body: TurnBody) -> dict:
    if not svc.assistant_enabled():
        raise HTTPException(409, "The Assistant is off. Turn it on in Preferences, Providers.")
    data = svc.stored()
    p = svc.find(data)
    try:
        usable = p is not None and svc.ready(p)
    except svc.ProviderError as exc:
        raise _fail(exc, 409) from None
    if not usable:
        raise HTTPException(409, "Choose a provider with an address, a model and, for a hosted one, a key in Preferences, Providers.")
    tools = [{"name": t.name, "description": t.description, "schema": t.schema_} for t in body.tools]
    try:
        conversation = svc.Conversation(p, SYSTEM, body.question, tools)
    except svc.ProviderError as exc:
        raise _fail(exc, 409) from None
    talk = {"id": "talk_" + secrets.token_hex(6), "conversation": conversation, "rounds": 0, "calls": []}
    with _lock:
        while len(_talks) >= svc.TURNS_KEPT:
            _talks.pop(next(iter(_talks)))
        _talks[talk["id"]] = talk
    return _said(talk) | {"provider": p["name"], "model": p["model"]}


@router.post("/assistant/turn/{tid}")
def answer_turn(tid: str, body: AnswerBody) -> dict:
    with _lock:
        talk = _talks.get(tid)
    if talk is None:
        raise HTTPException(404, "That conversation has ended. Ask again.")
    given = {r.id: r.text for r in body.results}
    talk["conversation"].answer([(c, given.get(c["id"], "The window did not run this command.")) for c in talk["calls"]])
    return _said(talk)
