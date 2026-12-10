import asyncio
import contextvars
import functools
import time
from concurrent.futures import ThreadPoolExecutor

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, Response

from app.core import agent_key
from app.mcp import consent, http, protocol
from app.service import auth

GROUP = "mcp"
PATH = "/mcp"
AGENT_HOST = "outside agent"
AGENT_NAME = "agent"
AGENT_SCOPE = "agent"
router = APIRouter(tags=[GROUP])
_POOL = ThreadPoolExecutor(max_workers=http.WORKERS, thread_name_prefix="formcite-mcp")


def _refusal(status: int, message: str, headers: dict | None = None) -> JSONResponse:
    return JSONResponse({"detail": message}, status_code=status, headers=headers)


def _rpc_error(exc: http.Refused) -> JSONResponse:
    return JSONResponse(http.error(exc.msg_id, exc.code, str(exc)), status_code=exc.status)


def _caller(request: Request) -> auth.Caller | JSONResponse:
    if not http.origin_ok(request.headers.get("origin")):
        return _refusal(http.FORBIDDEN, http.FOREIGN_ORIGIN)
    token = auth.bearer(request)
    if agent_key.valid(token):
        return auth.Caller(host=AGENT_HOST, name=AGENT_NAME, scope=AGENT_SCOPE, token_id="")
    try:
        return auth.check(token, "read", for_mcp=True)
    except auth.Forbidden as exc:
        return _refusal(http.FORBIDDEN, str(exc))


def _who(caller: auth.Caller, request: Request) -> consent.Who:
    from app.services import agent_programs
    inapp = caller.host == agent_programs.TAB_HOST and caller.token_id in agent_programs.live_tabs()
    return consent.Who(name=caller.name, inapp=inapp, may_write=caller.scope in ("write", AGENT_SCOPE))


async def _body(request: Request) -> bytes:
    declared = request.headers.get("content-length", "")
    if declared.isdigit() and int(declared) > http.MAX_BODY:
        raise http.Refused(http.TOO_LARGE, http.TOO_BIG)
    chunks, size = [], 0
    async for chunk in request.stream():
        size += len(chunk)
        if size > http.MAX_BODY:
            raise http.Refused(http.TOO_LARGE, http.TOO_BIG)
        chunks.append(chunk)
    return b"".join(chunks)


@router.post(PATH)
async def mcp_post(request: Request) -> Response:
    arrived = time.monotonic()
    caller = _caller(request)
    if isinstance(caller, JSONResponse):
        return caller
    if not http.accepts_json(request.headers.get("accept")):
        return _refusal(http.NOT_ACCEPTABLE, http.WANTS_OTHER)
    try:
        message = http.parse(await _body(request))
        http.check_version(request.headers.get(http.VERSION_HEADER), message, protocol.SUPPORTED_VERSIONS)
    except http.Refused as exc:
        return _rpc_error(exc)
    if "method" not in message:
        return Response(status_code=http.ACCEPTED)
    http.ARRIVED.set(arrived)
    who = _who(caller, request)
    consent.CALLER.set(who)
    context = contextvars.copy_context()
    work = functools.partial(context.run, protocol.handle, message, allow_write=who.may_write)
    try:
        left = max(0.1, http.CALL_SECONDS + consent.CONSENT_WAIT - (time.monotonic() - arrived))
        answer = await asyncio.wait_for(asyncio.get_running_loop().run_in_executor(_POOL, work), left)
    except asyncio.TimeoutError:
        answer = http.error(message.get("id"), http.INTERNAL_ERROR, http.too_slow(http.CALL_SECONDS)) if http.is_request(message) else None
    if answer is None:
        return Response(status_code=http.ACCEPTED)
    return JSONResponse(answer)


@router.api_route(PATH, methods=["GET", "DELETE"])
async def mcp_no_stream(request: Request) -> Response:
    caller = _caller(request)
    if isinstance(caller, JSONResponse):
        return caller
    return _refusal(http.NOT_ALLOWED, http.NO_STREAM, {"Allow": "POST"})
