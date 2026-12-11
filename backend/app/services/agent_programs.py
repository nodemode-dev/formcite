import atexit
import json
import os
import subprocess
import threading
import time
from pathlib import Path

from app.core import config
from app.service import auth, store
from app.services import agent_lookup, terminal

CONTRACT = "2.3.0"
CACHE_SECONDS = 30
CHECK_WAIT = 15.0
SHELL_WAIT = 10.0
TOKEN_VAR = "FORMCITE_MCP_TOKEN"
URL_VAR = "FORMCITE_MCP_URL"
TAB_HOST = auth.TAB_HOST
TAB_ENTRY = "formcite_tab"
KINDS = ("claude", "codex", "cursor", "antigravity", "grok")
OVERRIDES = {kind: (f"FORMCITE_{kind.upper()}_BIN",) for kind in KINDS}
TITLES = {kind: agent_lookup.PROGRAMS[kind]["title"] for kind in KINDS}
TABS = ("codex", "cursor", "antigravity", "grok")
TAB_FILES = {"antigravity": (".agents", "mcp_config.json"), "grok": (".mcp.json",)}
TAB_NOTE = ("You are running inside FormCite's terminal dock. FormCite's MCP server is connected as formcite; "
            "use its tools to read and change the person's citation library.")
_cache: dict = {"at": 0.0, "value": None}
_lock = threading.Lock()
_open_lock = threading.Lock()
_live: set[str] = set()


def child_env(path: str | None = None, extra: dict | None = None) -> dict:
    return agent_lookup.child_env(path, base=terminal.base_env(), extra=extra, shell_timeout=SHELL_WAIT)


def located(kind: str, fresh: bool = False) -> agent_lookup.Found:
    found = agent_lookup.find(kind, setting=None, override_vars=OVERRIDES[kind], shell_timeout=SHELL_WAIT, fresh=fresh)
    return agent_lookup.check(found, child_env(found.path), CHECK_WAIT, fresh)


def usable(kind: str) -> agent_lookup.Found:
    found = located(kind)
    return found if found.state == "runs" else located(kind, fresh=True)


def said(found: agent_lookup.Found) -> str:
    return agent_lookup.sentence(found, agent_lookup.install(found.program), "")


def _signed_in(path: str) -> bool | None:
    if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        return True
    try:
        data = json.loads(agent_lookup.run([path, "auth", "status"], child_env(path), CHECK_WAIT).stdout)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    return bool(data.get("loggedIn")) if isinstance(data, dict) and "loggedIn" in data else None


def _one(kind: str, fresh: bool) -> dict:
    found = located(kind, fresh)
    runs = found.state == "runs"
    install = agent_lookup.install(kind)
    out = agent_lookup.answer(found, install, "") | {"install": "" if runs else install, "signedIn": None, "label": TITLES[kind]}
    if found.state == "broken":
        out["note"] = out["said"]
    if kind == "claude" and runs and found.path:
        out["signedIn"] = _signed_in(found.path)
    return out


def status(fresh: bool = False) -> dict:
    with _lock:
        if not fresh and _cache["value"] is not None and time.time() - _cache["at"] < CACHE_SECONDS:
            return _cache["value"]
        value = {kind: _one(kind, fresh) for kind in KINDS} | {"contract": CONTRACT}
        _cache["value"], _cache["at"] = value, time.time()
        _sweep()
        return value


def mcp_url(port: int) -> str:
    return f"http://127.0.0.1:{port}/mcp"


def _sweep() -> None:
    for rec in store.tokens():
        if rec["host"] == TAB_HOST and not rec["revoked"] and rec["id"] not in _live:
            _forget(rec["id"])


def _tab_token(kind: str) -> tuple[str, str]:
    _sweep()
    rec = store.issue(TAB_HOST, f"{TITLES[kind]} tab", "write")
    _live.add(rec["id"])
    return rec["id"], rec["token"]


def live_tabs() -> frozenset[str]:
    return frozenset(_live)


def _forget(token_id: str) -> None:
    _live.discard(token_id)
    try:
        store.revoke(token_id)
    except Exception:
        pass


def _leave() -> None:
    for token_id in list(_live):
        _forget(token_id)
    terminal.close_all()


def tab_folder(kind: str) -> Path:
    folder = config.data_dir() / "agent-tabs" / kind
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _write_private(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + f".part-{os.getpid()}")
    with os.fdopen(os.open(part, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
        f.write(json.dumps(data, indent=2) + "\n")
    os.replace(part, path)


def _servers(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8") or "{}") if path.exists() else {}
    except ValueError:
        data = None
    if not isinstance(data, dict) or not isinstance(data.get("mcpServers", {}), dict):
        raise OSError(f"{path} is not an MCP servers file FormCite can read, so it was left alone")
    return data


def _entry_file(kind: str, folder: Path) -> Path:
    return folder.joinpath(*TAB_FILES[kind])


def tab_entry(kind: str, port: int, token: str) -> dict:
    if kind == "grok":
        return {"type": "http", "url": mcp_url(port), "headers": {"Authorization": f"Bearer {token}"}}
    return {"serverUrl": mcp_url(port), "headers": {"Authorization": f"Bearer {token}"}}


def write_tab_entry(kind: str, folder: Path, port: int, token: str) -> None:
    path = _entry_file(kind, folder)
    data = _servers(path)
    data.setdefault("mcpServers", {})[TAB_ENTRY] = tab_entry(kind, port, token)
    _write_private(path, data)


def remove_tab_entry(kind: str, folder: Path, token: str) -> None:
    path = _entry_file(kind, folder)
    try:
        data = _servers(path)
        entry = data.get("mcpServers", {}).get(TAB_ENTRY)
        if not isinstance(entry, dict) or (entry.get("headers") or {}).get("Authorization") != f"Bearer {token}":
            return
        del data["mcpServers"][TAB_ENTRY]
        _write_private(path, data)
    except (OSError, ValueError):
        return


def claude_config(port: int) -> str:
    return json.dumps({"mcpServers": {"formcite": {"type": "http", "url": mcp_url(port), "headers": {"Authorization": "Bearer ${" + TOKEN_VAR + "}"}}}})


def _launch(kind: str, port: int, cols: int, rows: int, argv: list[str], folder: str, title: str, own: Path | None = None) -> dict:
    token_id, token = _tab_token(kind)
    env = child_env(argv[0], {TOKEN_VAR: token, URL_VAR: mcp_url(port)})
    try:
        if own is not None:
            write_tab_entry(kind, own, port, token)
        session = terminal.open_session(folder, cols, rows, title, agent_lookup.start_argv(argv, env), env, kind)
    except Exception:
        _forget(token_id)
        if own is not None:
            remove_tab_entry(kind, own, token)
        raise
    session.on_close.append(lambda: _forget(token_id))
    if own is not None:
        session.on_close.append(lambda: remove_tab_entry(kind, own, token))
    return session.describe()


def open_claude(port: int, cols: int, rows: int, prompt: str | None = None, resume: str | None = None) -> dict:
    with _open_lock:
        running = terminal.live("claude")
        if running is not None and not resume:
            if prompt:
                terminal.write(running.id, prompt.replace("\r\n", "\n").replace("\r", "\n") + "\r")
            return running.describe()
        found = usable("claude")
        if found.state != "runs" or not found.path:
            raise LookupError(said(found))
        path = found.path
        argv = [path, "--mcp-config", claude_config(port), "--append-system-prompt", TAB_NOTE]
        if resume:
            argv += ["--resume", resume]
        if prompt:
            argv += ["--", prompt]
        return _launch("claude", port, cols, rows, argv, terminal.home_folder(), "Claude Code (resumed)" if resume else "Claude Code")


def open_program(kind: str, port: int, cols: int, rows: int) -> dict:
    if kind not in TABS:
        raise ValueError(f"No agent program called {kind}")
    found = usable(kind)
    if found.state != "runs" or not found.path:
        raise LookupError(said(found))
    own = tab_folder(kind) if kind in TAB_FILES else None
    folder = str(own) if own is not None else terminal.home_folder()
    return _launch(kind, port, cols, rows, [found.path], folder, TITLES[kind], own)


atexit.register(_leave)
