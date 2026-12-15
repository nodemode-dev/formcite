import asyncio
import os
import secrets
import shutil
import threading
import time
import uuid
from collections import deque

from app.core import child_env, config

if os.name == "nt":
    from winpty import PtyProcess
else:
    from ptyprocess import PtyProcessUnicode as PtyProcess

SCROLLBACK = 256 * 1024
MIN_COLS, MAX_COLS = 10, 500
MIN_ROWS, MAX_ROWS = 4, 200
QUEUE_LIMIT = 4000
TICKET_SECONDS = 60
KINDS = ("shell", "claude", "codex", "opencode", "grok", "cursor", "antigravity", "ollama")
SECRET_ENV = ("FORMCITE_LAUNCH_CODE", "FORMCITE_MCP_TOKEN")


class Session:
    def __init__(self, sid: str, title: str, cwd: str, proc, kind: str, argv: list[str] | None, env: dict | None) -> None:
        self.id = sid
        self.title = title
        self.cwd = cwd
        self.proc = proc
        self.kind = kind
        self.argv = argv
        self.env = env
        self.chunks: deque[str] = deque()
        self.size = 0
        self.alive = proc is not None
        self.subscribers: set[asyncio.Queue] = set()
        self.lock = threading.Lock()
        self.gen = 0
        self.cols = 100
        self.rows = 30
        self.on_close: list = []

    def describe(self) -> dict:
        return {"id": self.id, "title": self.title, "alive": self.alive, "kind": self.kind, "tip": self.cwd}

    def keep(self, text: str) -> None:
        with self.lock:
            self.chunks.append(text)
            self.size += len(text)
            while self.size > SCROLLBACK and len(self.chunks) > 1:
                self.size -= len(self.chunks.popleft())

    def scrollback(self) -> str:
        with self.lock:
            return "".join(self.chunks)


SESSIONS: dict[str, Session] = {}
TICKETS: dict[str, float] = {}
_loop: asyncio.AbstractEventLoop | None = None


def bind(loop: asyncio.AbstractEventLoop) -> None:
    global _loop
    _loop = loop


def clamp(cols: int, rows: int) -> tuple[int, int]:
    return max(MIN_COLS, min(MAX_COLS, int(cols))), max(MIN_ROWS, min(MAX_ROWS, int(rows)))


def ticket() -> str:
    now = time.time()
    for old in [t for t, at in TICKETS.items() if now - at > TICKET_SECONDS]:
        TICKETS.pop(old, None)
    value = secrets.token_urlsafe(24)
    TICKETS[value] = now
    return value


def spend(value: str | None) -> bool:
    at = TICKETS.pop(value, None) if value else None
    return at is not None and time.time() - at <= TICKET_SECONDS


def login_shell() -> list[str]:
    if os.name == "nt":
        chosen = os.environ.get("COMSPEC", "").strip().strip('"')
        if chosen and os.path.isfile(chosen):
            return [chosen]
        return [shutil.which("powershell.exe") or shutil.which("pwsh.exe") or "cmd.exe"]
    shell = os.environ.get("SHELL") or shutil.which("bash") or "/bin/sh"
    return [shell, "-l"]


def home_folder() -> str:
    return str(config.data_dir())


def base_env(extra: dict | None = None) -> dict:
    env = {k: v for k, v in child_env.for_system().items() if k not in SECRET_ENV}
    env["TERM"] = "xterm-256color"
    env["COLORTERM"] = "truecolor"
    env["FORMCITE_TERMINAL"] = "1"
    env["FORMCITE_ENGINE_URL"] = f"http://127.0.0.1:{config.port()}"
    return env | (extra or {})


def _deliver(session: Session, text: str | None) -> None:
    for q in list(session.subscribers):
        if q.qsize() < QUEUE_LIMIT:
            q.put_nowait(text)


def _send(session: Session, text: str | None) -> None:
    if _loop is not None and not _loop.is_closed():
        _loop.call_soon_threadsafe(_deliver, session, text)


def _pump(session: Session, proc, gen: int) -> None:
    while True:
        try:
            text = proc.read(65536)
        except (EOFError, OSError):
            break
        if not text:
            continue
        if session.gen != gen:
            return
        session.keep(text)
        _send(session, text)
    if session.gen != gen:
        return
    session.alive = False
    _send(session, None)


def _spawn(cwd: str, cols: int, rows: int, argv: list[str] | None, env: dict | None):
    return PtyProcess.spawn(argv or login_shell(), cwd=cwd, env=env or base_env(), dimensions=(rows, cols))


def open_session(cwd: str | None = None, cols: int = 100, rows: int = 30, title: str | None = None,
                 argv: list[str] | None = None, env: dict | None = None, kind: str = "shell") -> Session:
    if kind not in KINDS:
        raise ValueError(f"No terminal kind called {kind}")
    if config.on_android():
        raise OSError("on Android, FormCite opens no terminal of its own; agents start in Termux from the dock's Termux tab")
    where = cwd or home_folder()
    if not os.path.isdir(where):
        raise FileNotFoundError(f"There is no folder {where}.")
    cols, rows = clamp(cols, rows)
    proc = _spawn(where, cols, rows, argv, env)
    sid = uuid.uuid4().hex[:12]
    shells = sum(1 for s in SESSIONS.values() if s.kind == "shell")
    session = Session(sid, title or f"Terminal {shells + 1}", where, proc, kind, argv, env)
    session.cols, session.rows = cols, rows
    SESSIONS[sid] = session
    threading.Thread(target=_pump, args=(session, proc, 0), name=f"pty-{sid}", daemon=True).start()
    return session


def restart(sid: str) -> Session:
    session = get(sid)
    session.gen += 1
    gen = session.gen
    try:
        session.proc.terminate(force=True)
    except Exception:
        pass
    where = session.cwd if os.path.isdir(session.cwd) else home_folder()
    proc = _spawn(where, session.cols, session.rows, session.argv, session.env)
    with session.lock:
        session.chunks.clear()
        session.size = 0
    session.proc = proc
    session.alive = True
    _send(session, "\x1bc")
    threading.Thread(target=_pump, args=(session, proc, gen), name=f"pty-{sid}-{gen}", daemon=True).start()
    return session


def write(sid: str, data: str) -> None:
    session = get(sid)
    if session.proc is not None and session.alive:
        session.proc.write(data)


def resize(sid: str, cols: int, rows: int) -> None:
    session = get(sid)
    session.cols, session.rows = clamp(cols, rows)
    if session.alive and session.proc is not None:
        session.proc.setwinsize(session.rows, session.cols)


def close(sid: str) -> None:
    session = SESSIONS.pop(sid, None)
    if session is None:
        return
    session.gen += 1
    if session.proc is not None:
        try:
            session.proc.terminate(force=True)
        except Exception:
            pass
    for done in session.on_close:
        try:
            done()
        except Exception:
            pass
    _send(session, None)


def get(sid: str) -> Session:
    session = SESSIONS.get(sid)
    if session is None:
        raise KeyError(sid)
    return session


def live(kind: str) -> Session | None:
    return next((s for s in SESSIONS.values() if s.kind == kind and s.alive), None)


def listing() -> list[dict]:
    return [s.describe() for s in SESSIONS.values()]


def close_all() -> None:
    for sid in list(SESSIONS):
        close(sid)
