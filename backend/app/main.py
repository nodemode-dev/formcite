import html
import json
import mimetypes
import os
import re
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.core import agent_key, config, look_store, window_key
from app.core.local_guard import LocalGuard
from app.core.origin import OriginStamp
from app.core.window_key import WindowKeyGuard
from app.routers import registry

mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/javascript", ".mjs")
mimetypes.add_type("text/css", ".css")


def _write_discovery() -> None:
    info = {"port": config.port(), "pid": os.getpid(), "version": config.VERSION, "desktop": config.is_desktop(), "started": time.time()}
    try:
        config.write_json(config.discovery_path(), info)
    except OSError:
        pass


def _clear_discovery() -> None:
    try:
        info = json.loads(config.discovery_path().read_text(encoding="utf-8"))
        if info.get("pid") == os.getpid():
            config.discovery_path().unlink()
    except (OSError, ValueError):
        pass


@asynccontextmanager
async def lifespan(_: FastAPI):
    look_store.settle()
    _write_discovery()
    agent_key.issue()
    window_key.announce(f"http://127.0.0.1:{config.port()}")
    yield
    agent_key.withdraw()
    _clear_discovery()


app = FastAPI(title=config.APP_TITLE, version=config.VERSION, lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=config.cors_origins(), allow_methods=["*"], allow_headers=["*"])
app.add_middleware(OriginStamp)
app.add_middleware(WindowKeyGuard)
app.add_middleware(LocalGuard, origins=config.cors_origins())
registry.mount(app)

_HTML_TAG = re.compile(r"<html\b[^>]*>", re.IGNORECASE)
_NO_STORE = {"Cache-Control": "no-store", "Pragma": "no-cache"}


def _served_index(dist: Path) -> str:
    page = (dist / "index.html").read_text(encoding="utf-8")
    look = look_store.state()
    if not look["saved"]:
        return page
    attrs = "".join(f' data-fc-{k.replace("_", "-")}="{html.escape(str(look[k]), quote=True)}"' for k in look_store.DEFAULTS)
    match = _HTML_TAG.search(page)
    if match is None:
        return page
    tag = match.group(0)
    return page[: match.start()] + tag[:-1] + attrs + ' data-fc-saved="1">' + page[match.end():]


_dist = config.dist_dir()
if _dist is not None:
    def _index(dist: Path = _dist) -> HTMLResponse:
        return HTMLResponse(_served_index(dist), headers=_NO_STORE)

    app.add_api_route("/", _index, methods=["GET"], include_in_schema=False)
    app.add_api_route("/index.html", _index, methods=["GET"], include_in_schema=False)
    app.mount("/", StaticFiles(directory=str(_dist), html=True), name="frontend")
