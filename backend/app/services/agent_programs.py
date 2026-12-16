import atexit
import json
import os
import secrets
import subprocess
import sys
import threading
import time
from pathlib import Path

from app.core import config
from app.service import auth, store
from app.services import agent_lookup, providers, terminal


def _again(key: str, title: str | None = None, names: tuple | None = None) -> None:
    spec = dict(agent_lookup.PROGRAMS[key])
    had_title, had_names = spec.pop("title"), spec.pop("names")
    agent_lookup.register(key, title or had_title, names or had_names, **spec)


_again("cursor", names=("cursor-agent", "agent", "cursor"))
_again("antigravity", names=("agy", "antigravity"))
_again("grok", title="Grok Build")
agent_lookup.register("opencode", "OpenCode", ("opencode",), setting="opencodeBin", install="curl -fsSL https://opencode.ai/install | bash",
                      install_windows="npm install -g opencode-ai", home=(".opencode/bin",), windows=("home:.opencode/bin",))
agent_lookup.register("ollama", "Ollama", ("ollama",), setting="ollamaBin",
                      install="brew install ollama" if sys.platform == "darwin" else "curl -fsSL https://ollama.com/install.sh | sh",
                      install_windows="winget install --id Ollama.Ollama", windows=("local:Programs/Ollama",),
                      mac_files=("Ollama.app/Contents/Resources/ollama",))

CONTRACT = "2.3.1"
CACHE_SECONDS = 30
CHECK_WAIT = 15.0
SHELL_WAIT = 10.0
TOKEN_VAR = "FORMCITE_MCP_TOKEN"
URL_VAR = "FORMCITE_MCP_URL"
TAB_HOST = auth.TAB_HOST
TAB_ENTRY = "formcite_tab"
KINDS = ("claude", "codex", "opencode", "grok", "cursor", "antigravity", "ollama")
OVERRIDES = {kind: (f"FORMCITE_{kind.upper()}_BIN",) for kind in KINDS}
TITLES = {kind: agent_lookup.PROGRAMS[kind]["title"] for kind in KINDS}
TABS = ("codex", "opencode", "grok", "cursor", "antigravity", "ollama")
TAB_FILES = {"antigravity": (".agents", "mcp_config.json"), "grok": (".mcp.json",), "opencode": ("opencode.json",)}
OPENCODE_SCHEMA = "https://opencode.ai/config.json"
NO_OLLAMA_MODEL = "Ollama has no model on this computer yet: run ollama pull and a model name in a terminal, then open Ollama again.\r\n"
TAB_NOTE = ("You are running inside FormCite's terminal dock. FormCite's MCP server is connected as formcite; "
            "use its tools to read and change the person's citation library.")
BESIDE = ".formcite-tab"
PASTE = ("\x1b[200~", "\x1b[201~")
TYPE_QUIET, TYPE_LIMIT = 0.8, 30.0
_files: dict[str, list[Path]] = {}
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
        server = _ollama()
        if not value["ollama"].get("installed") and server.get("base_url") and providers.answers(server):
            value["ollama"]["server"] = server["base_url"]
            value["ollama"]["note"] = f"An Ollama server answers at {server['base_url']}; choose Ollama in Preferences, Providers to use its models in the Assistant."
        _cache["value"], _cache["at"] = value, time.time()
        _sweep()
        return value


def _ollama() -> dict:
    return providers.find(providers.stored(), "ollama") or {}


def _ollama_words(path: str) -> tuple[list[str], str]:
    model = str(_ollama().get("model") or "")
    if not model:
        try:
            listed = subprocess.run([path, "list"], capture_output=True, text=True, timeout=CHECK_WAIT, stdin=subprocess.DEVNULL, env=child_env(path))
            rows = [line.split()[0] for line in (listed.stdout or "").splitlines()[1:] if line.strip()]
            model = rows[0] if rows else ""
        except (OSError, subprocess.SubprocessError):
            model = ""
    return ([path, "run", model], "") if model else ([path, "list"], NO_OLLAMA_MODEL)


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
    opencode = path.name == "opencode.json"
    outer = (data.get("mcp", {}) if opencode else data) if isinstance(data, dict) else None
    held = outer.get("servers" if opencode else "mcpServers", {}) if isinstance(outer, dict) else None
    if not isinstance(held, dict):
        raise OSError(f"{path} is not an MCP servers file FormCite can read, so it was left alone")
    return data


def _table(kind: str, data: dict) -> dict:
    if kind == "opencode":
        data.setdefault("$schema", OPENCODE_SCHEMA)
        return data.setdefault("mcp", {}).setdefault("servers", {})
    return data.setdefault("mcpServers", {})


def _entry_file(kind: str, folder: Path) -> Path:
    return folder.joinpath(*TAB_FILES[kind])


def tab_entry(kind: str, port: int, token: str) -> dict:
    if kind == "opencode":
        return {"type": "remote", "url": mcp_url(port), "oauth": False, "headers": {"Authorization": f"Bearer {token}"}}
    if kind == "grok":
        return {"type": "http", "url": mcp_url(port), "headers": {"Authorization": f"Bearer {token}"}}
    return {"serverUrl": mcp_url(port), "headers": {"Authorization": f"Bearer {token}"}}


def write_tab_entry(kind: str, folder: Path, port: int, token: str) -> None:
    path = _entry_file(kind, folder)
    data = _servers(path)
    _table(kind, data)[TAB_ENTRY] = tab_entry(kind, port, token)
    _write_private(path, data)


def remove_tab_entry(kind: str, folder: Path, token: str) -> None:
    path = _entry_file(kind, folder)
    try:
        data = _servers(path)
        table = _table(kind, data)
        entry = table.get(TAB_ENTRY)
        if not isinstance(entry, dict) or (entry.get("headers") or {}).get("Authorization") != f"Bearer {token}":
            return
        del table[TAB_ENTRY]
        _write_private(path, data)
    except (OSError, ValueError):
        return


def claude_config(port: int) -> str:
    return json.dumps({"mcpServers": {"formcite": {"type": "http", "url": mcp_url(port), "headers": {"Authorization": "Bearer ${" + TOKEN_VAR + "}"}}}}, indent=2) + "\n"


def _new_private(path: Path, text: str) -> Path:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as f:
        f.write(text)
    return path


def private_file(token_id: str, suffix: str, text: str) -> str:
    path = _new_private(config.data_dir() / "agent-tabs" / "files" / f"{secrets.token_hex(8)}{suffix}", text)
    _files.setdefault(token_id, []).append(path)
    return str(path)


def beside(folder: Path, token_id: str, *paths: str) -> list[str]:
    out = []
    for path in paths:
        copy = _new_private(folder / BESIDE / f"{secrets.token_hex(8)}{Path(path).suffix}", Path(path).read_text(encoding="utf-8"))
        _files.setdefault(token_id, []).append(copy)
        out.append(os.path.join(BESIDE, copy.name))
    return out


def drop_files(token_id: str) -> None:
    for path in _files.pop(token_id, []):
        try:
            path.unlink()
            if path.parent.name == BESIDE:
                path.parent.rmdir()
        except OSError:
            continue


def claude_argv(path: str, tail: list[str], port: int, token_id: str, folder: Path, env: dict) -> list[str]:
    def words(mcp: str, how: list[str]) -> list[str]:
        return [path, "--mcp-config", mcp, *how, *tail]

    mcp = private_file(token_id, ".json", claude_config(port))
    try:
        return agent_lookup.start_argv(words(mcp, ["--append-system-prompt", TAB_NOTE]), env)
    except agent_lookup.CommandLineRefused:
        if not agent_lookup.windows():
            raise
    note = private_file(token_id, ".txt", TAB_NOTE)
    try:
        return agent_lookup.start_argv(words(mcp, ["--append-system-prompt-file", note]), env)
    except agent_lookup.CommandLineRefused:
        mcp, note = beside(folder, token_id, mcp, note)
    return agent_lookup.start_argv(words(mcp, ["--append-system-prompt-file", note]), env)


def claude_words(path: str, port: int, token_id: str, prompt: str | None, resume: str | None, folder: Path, env: dict) -> tuple[list[str], list[str], str | None]:
    tail = ["--resume", resume] if resume else []
    again = claude_argv(path, tail, port, token_id, folder, env)
    if not prompt:
        return again, again, None
    try:
        return claude_argv(path, [*tail, "--", prompt], port, token_id, folder, env), again, None
    except agent_lookup.CommandLineRefused:
        return again, again, prompt


def as_typed(text: str) -> str:
    return PASTE[0] + text.replace("\r\n", "\n").replace("\r", "\n") + PASTE[1] + "\r"


def type_when_ready(session: terminal.Session, text: str) -> None:
    def wait() -> None:
        start = time.monotonic()
        seen, still = -1, start
        while time.monotonic() - start < TYPE_LIMIT and session.alive and terminal.SESSIONS.get(session.id) is session:
            if session.size != seen:
                seen, still = session.size, time.monotonic()
            elif seen > 0 and time.monotonic() - still >= TYPE_QUIET:
                terminal.write(session.id, as_typed(text))
                return
            time.sleep(0.1)

    threading.Thread(target=wait, name=f"first-message-{session.id}", daemon=True).start()


def _launch(kind: str, port: int, cols: int, rows: int, build, folder: Path, title: str, path: str, own: Path | None = None) -> dict:
    token_id, token = _tab_token(kind)
    env = child_env(path, {TOKEN_VAR: token, URL_VAR: mcp_url(port)})
    try:
        argv, again, typed = build(token_id, env)
        if own is not None:
            write_tab_entry(kind, own, port, token)
        session = terminal.open_session(str(folder), cols, rows, title, argv, env, kind)
    except Exception:
        _forget(token_id)
        drop_files(token_id)
        if own is not None:
            remove_tab_entry(kind, own, token)
        raise
    session.argv = again
    if typed:
        type_when_ready(session, typed)
    session.on_close.append(lambda: _forget(token_id))
    session.on_close.append(lambda: drop_files(token_id))
    if own is not None:
        session.on_close.append(lambda: remove_tab_entry(kind, own, token))
    return session.describe()


def open_claude(port: int, cols: int, rows: int, prompt: str | None = None, resume: str | None = None) -> dict:
    with _open_lock:
        running = terminal.live("claude")
        if running is not None and not resume:
            if prompt:
                terminal.write(running.id, as_typed(prompt))
            return running.describe()
        found = usable("claude")
        if found.state != "runs" or not found.path:
            raise LookupError(said(found))
        path, folder = found.path, Path(terminal.home_folder())
        return _launch("claude", port, cols, rows, lambda token_id, env: claude_words(path, port, token_id, prompt, resume, folder, env),
                       folder, "Claude Code (resumed)" if resume else "Claude Code", path)


def open_program(kind: str, port: int, cols: int, rows: int) -> dict:
    if kind not in TABS:
        raise ValueError(f"No agent program called {kind}")
    found = usable(kind)
    if found.state != "runs" or not found.path:
        raise LookupError(said(found))
    own = tab_folder(kind) if kind in TAB_FILES else None
    folder = own if own is not None else Path(terminal.home_folder())
    path = found.path
    words, first = [path], ""
    if kind == "cursor" and Path(path).stem.lower() == "cursor":
        words.append("agent")
    if kind == "ollama":
        words, first = _ollama_words(path)

    def build(_token_id: str, env: dict) -> tuple[list[str], list[str], None]:
        argv = agent_lookup.start_argv(words, env)
        return argv, argv, None

    described = _launch(kind, port, cols, rows, build, folder, TITLES[kind], path, own)
    if first:
        terminal.get(described["id"]).keep(first)
    return described


def _forget_when_done(session: terminal.Session) -> None:
    def wait() -> None:
        while session.alive and terminal.SESSIONS.get(session.id) is session:
            time.sleep(1.0)
        agent_lookup.forget()
        _cache["value"] = None

    threading.Thread(target=wait, name=f"install-{session.id}", daemon=True).start()


def install_tab(kind: str, cols: int, rows: int) -> dict:
    if kind not in KINDS:
        raise ValueError(f"No agent program called {kind}")
    argv = agent_lookup.install_argv(kind, terminal.base_env())
    if not argv:
        raise LookupError(f"FormCite has no install command for {TITLES[kind]} on this computer.")
    title = f"Install {TITLES[kind]}"
    with _open_lock:
        running = next((s for s in terminal.SESSIONS.values() if s.kind == "shell" and s.alive and s.title == title), None)
        if running is not None:
            return running.describe()
        session = terminal.open_session(str(Path.home()), cols, rows, title, argv, terminal.base_env(), "shell")
    _forget_when_done(session)
    return session.describe() | {"install": agent_lookup.install(kind)}


atexit.register(_leave)
