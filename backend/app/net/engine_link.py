import json
import urllib.error
import urllib.request

from app.core import agent_key, config

HOST = "127.0.0.1"
WAIT_SECONDS = 150.0
NOT_RUNNING = ("This tool changes the library, and changes go through the running FormCite engine, which asks the person in its window. "
               "FormCite is not running: ask the person to start it, then retry.")


class EngineAway(Exception):
    pass


def _port() -> int:
    try:
        info = json.loads(config.discovery_path().read_text(encoding="utf-8"))
        port = int(info.get("port"))
    except (OSError, ValueError, TypeError) as exc:
        raise EngineAway(NOT_RUNNING) from exc
    if not 0 < port < 65536:
        raise EngineAway(NOT_RUNNING)
    return port


def post_mcp(message: dict, version: str) -> dict:
    key = agent_key.read()
    if not key:
        raise EngineAway(NOT_RUNNING)
    body = json.dumps(message, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(f"http://{HOST}:{_port()}/mcp", data=body, method="POST", headers={
        "content-type": "application/json", "accept": "application/json", "authorization": f"Bearer {key}",
        "mcp-protocol-version": version})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(request, timeout=WAIT_SECONDS) as answer:
            return json.loads(answer.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 403:
            raise EngineAway("The running FormCite engine did not accept this connection's key; FormCite may have restarted. Retry.") from exc
        raise EngineAway(f"The FormCite engine answered {exc.code}.") from exc
    except (urllib.error.URLError, OSError, ValueError) as exc:
        raise EngineAway(NOT_RUNNING) from exc
