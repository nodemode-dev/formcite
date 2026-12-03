import asyncio
import json
import signal
import time

from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse

from app.core.origin import WINDOW
from app.routers.service import window_only
from app.store import changes, db, libraries

GROUP = "changes"
router = APIRouter(prefix="/changes", tags=[GROUP], dependencies=[Depends(window_only)])

TICK_S = 0.25
LIBRARY_CHECK_S = 2.0
PING_S = 15.0
LIFETIME_S = 30.0


def _frame(message: dict) -> str:
    return f"data: {json.dumps(message, separators=(',', ':'))}\n\n"


def _exiting() -> bool:
    server = getattr(signal.getsignal(signal.SIGINT), "__self__", None)
    return bool(getattr(server, "should_exit", False))


def _compact(found: list[tuple]) -> list[list]:
    return [[seq, kind, item_id, ref_id, origin or ""] for seq, kind, item_id, ref_id, origin in found if origin != WINDOW]


async def _feed(request: Request, since: int | None, lib_name: str):
    lib = libraries.current()
    conn = db.open(lib.db_path)
    try:
        oldest, latest = changes.bounds(conn)
        same = lib_name == lib.name and since is not None
        stale = not same or changes.behind(conn, since)
        cursor = latest if stale else since
        yield _frame({"t": "hello", "lib": lib.name, "seq": cursor, "stale": stale and lib_name != "", "switched": bool(lib_name) and lib_name != lib.name})
        seen = -1
        started = pinged = checked = time.monotonic()
        while not await request.is_disconnected():
            now = time.monotonic()
            if now - started > LIFETIME_S or _exiting():
                return
            if now - checked > LIBRARY_CHECK_S:
                checked = now
                if libraries.current().name != lib.name:
                    yield _frame({"t": "switch"})
                    return
            version = changes.version(conn)
            if version != seen:
                seen = version
                found = changes.after(conn, cursor)
                if len(found) >= changes.BATCH:
                    cursor = changes.bounds(conn)[1]
                    yield _frame({"t": "stale", "lib": lib.name, "seq": cursor})
                    pinged = now
                elif found:
                    cursor = found[-1][0]
                    yield _frame({"t": "changes", "lib": lib.name, "seq": cursor, "ch": _compact(found)})
                    pinged = now
            if now - pinged > PING_S:
                pinged = now
                yield ": ping\n\n"
            await asyncio.sleep(TICK_S)
    finally:
        conn.close()


@router.get("/stream")
def stream(request: Request, since: int | None = None, lib: str = "") -> StreamingResponse:
    return StreamingResponse(
        _feed(request, since, lib),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
    )
