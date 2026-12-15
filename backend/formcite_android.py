import importlib
import logging
import os
import socket
import threading
import time
from pathlib import Path

START_LIMIT = 90.0
STOP_LIMIT = 10.0
_HELD: dict = {}


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def _environment(home: str, dist: str, port: int) -> Path:
    data = Path(home) / "FormCite"
    resources = Path(importlib.import_module("formcite_res").__file__).resolve().parent
    os.environ["HOME"] = home
    os.environ["FORMCITE_DATA_DIR"] = str(data)
    os.environ["FORMCITE_ENGINE_PORT"] = str(port)
    os.environ["FORMCITE_PLATFORM"] = "android"
    os.environ["FORMCITE_DESKTOP"] = "1"
    os.environ["FORMCITE_DIST"] = dist or str(resources / "frontend_dist")
    os.environ.setdefault("TMPDIR", str(Path(home) / "tmp"))
    Path(os.environ["TMPDIR"]).mkdir(parents=True, exist_ok=True)
    data.mkdir(parents=True, exist_ok=True)
    return data


def start(home: str, dist: str = "", secrets_key: str = "") -> str:
    if _HELD.get("address"):
        return _HELD["address"]
    port = _free_port()
    data = _environment(home, dist, port)
    if secrets_key:
        from app.services import providers

        providers.use_secrets_key(bytes.fromhex(secrets_key))

    import uvicorn

    from app.core import runtime

    try:
        runtime.start_logging(data)
    except OSError:
        pass
    log = logging.getLogger("formcite")
    from app.core import window_key
    from app.main import app

    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, loop="asyncio", http="h11", ws="wsproto",
                                           lifespan="on", log_level="info", access_log=False))
    failure: list[BaseException] = []

    def serve() -> None:
        try:
            server.run()
        except BaseException as err:
            failure.append(err)
            log.exception("the engine stopped on an error")

    thread = threading.Thread(target=serve, name="formcite-engine", daemon=True)
    thread.start()
    deadline = time.monotonic() + START_LIMIT
    while not server.started:
        if failure or not thread.is_alive():
            raise RuntimeError(f"the engine stopped before it served: {failure[0] if failure else 'no reason given'}")
        if time.monotonic() > deadline:
            server.should_exit = True
            raise RuntimeError(f"the engine did not start within {int(START_LIMIT)} seconds")
        time.sleep(0.05)
    log.info("android engine serving on 127.0.0.1:%s with data in %s", port, data)
    _HELD.update(server=server, thread=thread, address=f"http://127.0.0.1:{port}\n{window_key.KEY}")
    return _HELD["address"]


def alive() -> bool:
    thread = _HELD.get("thread")
    server = _HELD.get("server")
    return bool(thread and thread.is_alive() and server and not server.should_exit)


def stop() -> None:
    server = _HELD.get("server")
    thread = _HELD.get("thread")
    if server is not None:
        server.should_exit = True
    if thread is not None:
        thread.join(STOP_LIMIT)
    _HELD.clear()
