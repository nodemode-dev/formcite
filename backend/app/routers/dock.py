import asyncio
import json
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field

from app.core import config
from app.routers.service import window_only
from app.services import agent_programs, terminal

GROUP = "dock"
MAX_SOCKETS = 24
NO_QUESTIONS = ("FormCite does not ask in the dock: an outside agent pairs once, the person approves the pairing "
                "under Connections, and the agent then holds its own service token.")
router = APIRouter(tags=[GROUP], dependencies=[Depends(window_only)])
stream = APIRouter(tags=[GROUP])
_sockets = {"open": 0}


class OpenBody(BaseModel):
    cols: int = Field(100, ge=1, le=10_000)
    rows: int = Field(30, ge=1, le=10_000)


class ClaudeBody(OpenBody):
    prompt: str | None = Field(None, max_length=100_000)
    resume: str | None = Field(None, max_length=200)


class AgentBody(OpenBody):
    kind: Literal["codex", "opencode", "grok", "cursor", "antigravity", "ollama"]


class InstallBody(OpenBody):
    kind: Literal["claude", "codex", "opencode", "grok", "cursor", "antigravity", "ollama"]


class ResultBody(BaseModel):
    id: str = Field(max_length=80)
    result: dict = Field(default_factory=dict)


def _port(request: Request) -> int:
    server = request.scope.get("server")
    return int(server[1]) if server and server[1] else config.port()


def _known(sid: str) -> terminal.Session:
    try:
        return terminal.get(sid)
    except KeyError:
        raise HTTPException(404, "There is no such terminal.") from None


@router.get("/terminal")
def list_terminals() -> dict:
    return {"terminals": terminal.listing()}


@router.post("/terminal")
def open_terminal(body: OpenBody) -> dict:
    try:
        return terminal.open_session(cols=body.cols, rows=body.rows).describe()
    except OSError as exc:
        raise HTTPException(500, f"The shell could not start: {exc}") from None


@router.post("/terminal/ticket")
async def stream_ticket() -> dict:
    terminal.bind(asyncio.get_running_loop())
    return {"ticket": terminal.ticket(), "seconds": terminal.TICKET_SECONDS}


@router.post("/terminal/claude")
def open_claude(body: ClaudeBody, request: Request) -> dict:
    try:
        return agent_programs.open_claude(_port(request), *terminal.clamp(body.cols, body.rows), body.prompt, body.resume)
    except LookupError as exc:
        raise HTTPException(409, str(exc)) from None
    except OSError as exc:
        raise HTTPException(500, f"Claude Code could not start: {exc}") from None


@router.post("/terminal/agent")
def open_agent(body: AgentBody, request: Request) -> dict:
    try:
        return agent_programs.open_program(body.kind, _port(request), *terminal.clamp(body.cols, body.rows))
    except LookupError as exc:
        raise HTTPException(409, str(exc)) from None
    except OSError as exc:
        raise HTTPException(500, f"The program could not start: {exc}") from None


@router.post("/agents/install")
def install_agent(body: InstallBody) -> dict:
    try:
        return agent_programs.install_tab(body.kind, *terminal.clamp(body.cols, body.rows))
    except LookupError as exc:
        raise HTTPException(400, str(exc)) from None
    except OSError as exc:
        raise HTTPException(500, f"The installer could not start: {exc}") from None


@router.post("/terminal/{sid}/restart")
def restart_terminal(sid: str) -> dict:
    _known(sid)
    try:
        return terminal.restart(sid).describe()
    except OSError as exc:
        raise HTTPException(500, f"The program could not start again: {exc}") from None


@router.delete("/terminal/{sid}")
def close_terminal(sid: str) -> dict:
    terminal.close(sid)
    return {"ok": True}


@router.get("/agent/status")
def agent_status(fresh: bool = False) -> dict:
    return agent_programs.status(fresh)


@router.get("/mcp/bridge/questions")
def bridge_questions() -> dict:
    return {"questions": [], "asks": False, "detail": NO_QUESTIONS}


@router.post("/mcp/bridge/result")
def bridge_result(body: ResultBody) -> dict:
    raise HTTPException(409, NO_QUESTIONS)


@stream.websocket("/terminal/{sid}/stream")
async def attach(ws: WebSocket, sid: str) -> None:
    if not terminal.spend(ws.query_params.get("ticket")):
        await ws.close(code=4403)
        return
    if _sockets["open"] >= MAX_SOCKETS:
        await ws.close(code=4429)
        return
    try:
        session = terminal.get(sid)
    except KeyError:
        await ws.close(code=4404)
        return
    terminal.bind(asyncio.get_running_loop())
    _sockets["open"] += 1
    await ws.accept()
    queue: asyncio.Queue = asyncio.Queue()
    session.subscribers.add(queue)
    exit_frame = json.dumps({"type": "exit"}).encode()

    async def outbound() -> None:
        await ws.send_text(session.scrollback())
        if not session.alive:
            await ws.send_bytes(exit_frame)
        while True:
            text = await queue.get()
            if text is None:
                await ws.send_bytes(exit_frame)
            else:
                await ws.send_text(text)

    sender = asyncio.create_task(outbound())
    try:
        while True:
            try:
                msg = json.loads(await ws.receive_text())
            except ValueError:
                continue
            if not isinstance(msg, dict):
                continue
            if msg.get("type") == "input" and session.alive:
                terminal.write(sid, str(msg.get("data", "")))
            elif msg.get("type") == "resize":
                try:
                    terminal.resize(sid, int(msg.get("cols", 80)), int(msg.get("rows", 24)))
                except (TypeError, ValueError, KeyError):
                    continue
    except (WebSocketDisconnect, RuntimeError):
        pass
    finally:
        _sockets["open"] = max(0, _sockets["open"] - 1)
        sender.cancel()
        session.subscribers.discard(queue)


mounted = APIRouter()
mounted.include_router(router)
mounted.include_router(stream)
