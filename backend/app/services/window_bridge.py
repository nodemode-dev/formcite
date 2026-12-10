import secrets
import threading
import time
from collections import deque

from app.store.errors import Invalid, NotFound

SEEN_SECONDS = 45.0
RUN_SECONDS = 60.0
SENT_SECONDS = 30.0
KEEP_RUNS = 200
ASK_SECONDS = 95.0
MAX_WAIT = 25.0
REFUSED_PREFIXES = ("connections.", "consent.", "engine.", "edit.", "network.", "service.", "window.close")
ARG_TYPES = {"string": str, "number": (int, float), "integer": int, "boolean": bool}
NO_WINDOW = ("No FormCite window is connected, so window commands cannot run: the window is closed, or this MCP server "
             "runs apart from the engine (./formcite mcp on stdio), while window commands need the engine's /mcp, as the dock's agent tabs have. "
             "The headless tools change the library without a window, and an open window shows those changes live.")

_cond = threading.Condition()
_state: dict = {"commands": {}, "seen": 0.0, "published": 0.0, "session": ""}
_queue: deque[str] = deque()
_runs: dict[str, dict] = {}


def refused(command_id: str) -> bool:
    return any(command_id == p or command_id.startswith(p) for p in REFUSED_PREFIXES)


def _clean_spec(raw: dict) -> dict | None:
    cid = str(raw.get("id") or "").strip()
    if not cid or len(cid) > 80 or refused(cid):
        return None
    args = raw.get("args") if isinstance(raw.get("args"), dict) else {}
    clean_args = {}
    for name, spec in list(args.items())[:12]:
        if not isinstance(spec, dict) or spec.get("type") not in ARG_TYPES:
            continue
        one = {"type": spec["type"], "required": bool(spec.get("required"))}
        if isinstance(spec.get("enum"), list):
            one["enum"] = [str(v) for v in spec["enum"][:40]]
        if spec.get("description"):
            one["description"] = str(spec["description"])[:200]
        clean_args[str(name)[:40]] = one
    return {"id": cid, "title": str(raw.get("title") or cid)[:120], "args": clean_args,
            "write": bool(raw.get("write")), "group": str(raw.get("group") or cid.split(".", 1)[0])[:40]}


def publish(commands: list) -> dict:
    found = {}
    for raw in commands[:400]:
        spec = _clean_spec(raw) if isinstance(raw, dict) else None
        if spec:
            found[spec["id"]] = spec
    with _cond:
        _state["commands"] = found
        _state["published"] = _state["seen"] = time.time()
    return {"commands": len(found)}


def window_open() -> bool:
    return time.time() - _state["seen"] < SEEN_SECONDS


def catalog(group: str | None = None) -> dict:
    commands = sorted(_state["commands"].values(), key=lambda c: c["id"])
    if group:
        commands = [c for c in commands if c["group"] == group]
    return {"window_open": window_open(), "commands": commands}


def _check_args(spec: dict, args: dict) -> dict:
    out = {}
    for key in args:
        if key not in spec["args"]:
            raise Invalid(f"{spec['id']} takes no argument {key}; it takes {', '.join(spec['args']) or 'none'}")
    for name, want in spec["args"].items():
        value = args.get(name)
        if value is None or value == "":
            if want["required"]:
                raise Invalid(f"{spec['id']} needs the argument {name}")
            continue
        kind = ARG_TYPES[want["type"]]
        if not isinstance(value, kind) or (want["type"] != "boolean" and isinstance(value, bool)):
            raise Invalid(f"argument {name} of {spec['id']} must be a {want['type']}")
        if "enum" in want and str(value) not in want["enum"]:
            raise Invalid(f"argument {name} of {spec['id']} must be one of {', '.join(want['enum'])}")
        out[name] = value
    return out


def _prune(now: float) -> None:
    for run in _runs.values():
        if run.get("asks"):
            if run["state"] in ("queued", "sent") and now - run["at"] > ASK_SECONDS:
                run["state"], run["error"] = "expired", "Nobody answered in time."
            continue
        if run["state"] == "queued" and now - run["at"] > RUN_SECONDS:
            run["state"], run["error"] = "expired", "The window did not pick the command up in time."
        elif run["state"] == "sent" and now - run.get("sent_at", now) > SENT_SECONDS:
            run["state"], run["error"] = "expired", "The window took the command but did not answer; it may have been reloaded or closed. Run it again."
    if len(_runs) > KEEP_RUNS:
        for rid in sorted(_runs, key=lambda r: _runs[r]["at"])[: len(_runs) - KEEP_RUNS]:
            if _runs[rid]["state"] not in ("queued", "sent"):
                _runs.pop(rid, None)


def _enqueue(command_id: str, args: dict, by: str) -> dict:
    now = time.time()
    run = {"id": "run_" + secrets.token_hex(5), "command": command_id, "args": args, "by": by,
           "state": "queued", "at": now, "result": None, "error": None}
    with _cond:
        _prune(now)
        _runs[run["id"]] = run
        _queue.append(run["id"])
        _cond.notify_all()
    return run


def submit(command_id: str, args: dict | None = None, by: str = "agent") -> dict:
    if refused(command_id):
        raise Invalid(f"{command_id} is kept for the person in the window and is not offered to agents")
    if not window_open():
        raise Invalid(NO_WINDOW)
    spec = _state["commands"].get(command_id)
    if spec is None:
        raise NotFound(f"window command {command_id}; window_commands lists the ones the open window offers")
    return _enqueue(command_id, _check_args(spec, args or {}), by)


def ask(command_id: str, question: dict) -> dict:
    if not window_open():
        raise Invalid(NO_WINDOW)
    run = _enqueue(command_id, question, "engine")
    with _cond:
        run["asks"] = True
    return run


def withdraw(run_id: str) -> None:
    with _cond:
        run = _runs.get(run_id)
        if run is not None and run["state"] in ("queued", "sent"):
            run["state"], run["error"] = "expired", "Nobody answered in time."
            _cond.notify_all()


def notify(command_id: str, args: dict | None = None) -> dict | None:
    if not window_open() or command_id not in _state["commands"]:
        return None
    return _enqueue(command_id, args or {}, "engine")


def _adopt(session: str) -> None:
    if not session or session == _state["session"]:
        return
    _state["session"] = session
    for run in sorted(_runs.values(), key=lambda r: r["at"], reverse=True):
        if run["state"] == "sent" and run.get("session") != session:
            run["state"] = "queued"
            run.pop("sent_at", None)
            _queue.appendleft(run["id"])
    _cond.notify_all()


def next_run(wait: float, session: str = "") -> dict | None:
    deadline = time.time() + max(0.0, min(wait, MAX_WAIT))
    with _cond:
        _state["seen"] = time.time()
        _adopt(session)
        while True:
            if session and _state["session"] != session:
                return None
            while _queue:
                run = _runs.get(_queue.popleft())
                if run and run["state"] == "queued":
                    run["state"], run["sent_at"], run["session"] = "sent", time.time(), session
                    return {"id": run["id"], "command": run["command"], "args": run["args"]}
            left = deadline - time.time()
            if left <= 0:
                return None
            _cond.wait(left)
            _state["seen"] = time.time()


def finish(run_id: str, ok: bool, result: dict | None, error: str | None) -> dict:
    with _cond:
        run = _runs.get(run_id)
        if run is None:
            raise NotFound(f"run {run_id}")
        if run["state"] not in ("queued", "sent"):
            raise Invalid(f"run {run_id} is already {run['state']}")
        run["state"] = "done" if ok else "failed"
        run["result"] = result if isinstance(result, dict) else None
        run["error"] = None if ok else (str(error or "The window could not run the command."))[:400]
        run["done_at"] = time.time()
        _cond.notify_all()
        return {"id": run_id, "state": run["state"]}


def wait(run_id: str, seconds: float) -> dict:
    deadline = time.time() + max(0.0, min(seconds, MAX_WAIT))
    with _cond:
        run = _runs.get(run_id)
        if run is None:
            raise NotFound(f"run {run_id}")
        while run["state"] in ("queued", "sent"):
            left = deadline - time.time()
            if left <= 0:
                break
            _cond.wait(left)
        _prune(time.time())
        return dict(run)
