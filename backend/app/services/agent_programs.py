import atexit
import json
import os
import shutil
import subprocess
import threading
import time
from pathlib import Path

from app.core import config
from app.service import auth, store
from app.services import terminal

CONTRACT = "2.2.1"
CACHE_SECONDS = 30
CHECK_WAIT = 6
TOKEN_VAR = "FORMCITE_MCP_TOKEN"
URL_VAR = "FORMCITE_MCP_URL"
TAB_HOST = auth.TAB_HOST
TAB_ENTRY = "formcite_tab"
WINDOWS = os.name == "nt"
PROGRAMS = {
    "claude": {"title": "Claude Code", "names": ("claude",), "home": (".claude/local", ".claude/bin", ".local/bin"),
               "install": "curl -fsSL https://claude.ai/install.sh | bash", "install_windows": "irm https://claude.ai/install.ps1 | iex"},
    "codex": {"title": "Codex", "names": ("codex",), "home": (".local/bin", ".npm-global/bin"),
              "install": "npm install -g @openai/codex", "install_windows": "npm install -g @openai/codex"},
    "cursor": {"title": "Cursor", "names": ("cursor-agent",), "home": (".local/bin",),
               "install": "curl https://cursor.com/install -fsS | bash", "install_windows": ""},
    "antigravity": {"title": "Antigravity", "names": ("agy",), "home": (".local/bin",),
                    "install": "curl -fsSL https://antigravity.google/cli/install.sh | bash", "install_windows": "irm https://antigravity.google/cli/install.ps1 | iex"},
}
TABS = ("codex", "cursor", "antigravity")
TAB_NOTE = ("You are running inside FormCite's terminal dock. FormCite's MCP server is connected as formcite; "
            "use its tools to read and change the person's citation library.")
_cache: dict = {"at": 0.0, "value": None}
_versions: dict[str, tuple[str, str | None]] = {}
_lock = threading.Lock()
_open_lock = threading.Lock()
_live: set[str] = set()


def _search_path() -> str:
    home = Path.home()
    extra = [str(home / sub) for p in PROGRAMS.values() for sub in p["home"]]
    if not WINDOWS:
        extra += ["/opt/homebrew/bin", "/usr/local/bin", "/usr/bin", "/snap/bin", "/home/linuxbrew/.linuxbrew/bin"]
    seen: list[str] = []
    for part in os.environ.get("PATH", "").split(os.pathsep) + extra:
        if part and part not in seen:
            seen.append(part)
    return os.pathsep.join(seen)


def find(kind: str) -> str | None:
    where = _search_path()
    for name in PROGRAMS[kind]["names"]:
        path = shutil.which(name, path=where)
        if path:
            return path
    return None


def install_line(kind: str) -> str:
    p = PROGRAMS[kind]
    return p["install_windows"] if WINDOWS else p["install"]


def _run(argv: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(argv, capture_output=True, text=True, timeout=CHECK_WAIT, env=terminal.base_env({"PATH": _search_path()}),
                          stdin=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def _version(path: str) -> str | None:
    try:
        stamp = str(os.stat(path).st_mtime)
    except OSError:
        return None
    known = _versions.get(path)
    if known and known[0] == stamp:
        return known[1]
    try:
        out = _run([path, "--version"])
        text = (out.stdout or out.stderr).strip().splitlines()
        value = text[0].strip()[:60] if out.returncode == 0 and text else None
    except (OSError, subprocess.SubprocessError):
        value = None
    _versions[path] = (stamp, value)
    return value


def _signed_in(path: str) -> bool | None:
    if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        return True
    try:
        data = json.loads(_run([path, "auth", "status"]).stdout)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    return bool(data.get("loggedIn")) if isinstance(data, dict) and "loggedIn" in data else None


def _one(kind: str) -> dict:
    path = find(kind)
    version = _version(path) if path else None
    runs = path is not None and version is not None
    out = {"installed": runs, "version": version, "install": "" if runs else install_line(kind), "signedIn": None, "label": PROGRAMS[kind]["title"]}
    if path and not runs:
        out["note"] = f"{PROGRAMS[kind]['title']} was found at {path} but does not start."
    if kind == "claude" and runs:
        out["signedIn"] = _signed_in(path)
    return out


def status(fresh: bool = False) -> dict:
    with _lock:
        if not fresh and _cache["value"] is not None and time.time() - _cache["at"] < CACHE_SECONDS:
            return _cache["value"]
        value = {kind: _one(kind) for kind in PROGRAMS} | {"contract": CONTRACT}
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
    rec = store.issue(TAB_HOST, f"{PROGRAMS[kind]['title']} tab", "write")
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


def _entry_file(folder: Path) -> Path:
    return folder / ".agents" / "mcp_config.json"


def write_tab_entry(folder: Path, port: int, token: str) -> None:
    path = _entry_file(folder)
    data = _servers(path)
    data.setdefault("mcpServers", {})[TAB_ENTRY] = {"serverUrl": mcp_url(port), "headers": {"Authorization": f"Bearer {token}"}}
    _write_private(path, data)


def remove_tab_entry(folder: Path, token: str) -> None:
    path = _entry_file(folder)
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


def _start(argv: list[str]) -> list[str]:
    if WINDOWS and argv[0].lower().endswith((".cmd", ".bat")):
        return [os.environ.get("COMSPEC", "cmd.exe"), "/c", *argv]
    return argv


def _launch(kind: str, port: int, cols: int, rows: int, argv: list[str], folder: str, title: str, own: Path | None = None) -> dict:
    token_id, token = _tab_token(kind)
    env = terminal.base_env({TOKEN_VAR: token, URL_VAR: mcp_url(port), "PATH": _search_path()})
    try:
        if own is not None:
            write_tab_entry(own, port, token)
        session = terminal.open_session(folder, cols, rows, title, _start(argv), env, kind)
    except Exception:
        _forget(token_id)
        if own is not None:
            remove_tab_entry(own, token)
        raise
    session.on_close.append(lambda: _forget(token_id))
    if own is not None:
        session.on_close.append(lambda: remove_tab_entry(own, token))
    return session.describe()


def open_claude(port: int, cols: int, rows: int, prompt: str | None = None, resume: str | None = None) -> dict:
    with _open_lock:
        running = terminal.live("claude")
        if running is not None and not resume:
            if prompt:
                terminal.write(running.id, prompt.replace("\r\n", "\n").replace("\r", "\n") + "\r")
            return running.describe()
        path = find("claude")
        if path is None or _version(path) is None:
            raise LookupError(f"Claude Code is not installed. Install it with: {install_line('claude')}")
        argv = [path, "--mcp-config", claude_config(port), "--append-system-prompt", TAB_NOTE]
        if resume:
            argv += ["--resume", resume]
        if prompt:
            argv += ["--", prompt]
        return _launch("claude", port, cols, rows, argv, terminal.home_folder(), "Claude Code (resumed)" if resume else "Claude Code")


def open_program(kind: str, port: int, cols: int, rows: int) -> dict:
    if kind not in TABS:
        raise ValueError(f"No agent program called {kind}")
    path = find(kind)
    if path is None or _version(path) is None:
        raise LookupError(f"{PROGRAMS[kind]['title']} is not installed. Install it with: {install_line(kind)}")
    own = tab_folder(kind) if kind == "antigravity" else None
    folder = str(own) if own is not None else terminal.home_folder()
    return _launch(kind, port, cols, rows, [path], folder, PROGRAMS[kind]["title"], own)


atexit.register(_leave)
