import hashlib
import json
import re
import threading
import time
import unicodedata
from contextvars import ContextVar
from dataclasses import dataclass

from app.services import window_bridge
from app.store.errors import Invalid

CONSENT_WAIT = 90.0
MAX_WAITING = 4
DECLINE_PAUSE = 120.0
ASK_MAX = 20_000
NAME_MAX = 60
ANSWERS = ("deny", "once", "always")
ASK_COMMAND = "consent.ask"
HIDDEN = frozenset({"Cc", "Cf", "Zl", "Zp", "Co", "Cs", "Cn"})
SECRET_WORDS = frozenset({"token", "secret", "password", "passwd", "credential", "credentials", "auth", "bearer", "cookie", "apikey"})
SECRET_PAIRS = frozenset({"api", "access", "secret", "private", "signing"})
SECRET_FLAT = (SECRET_WORDS - {"auth"}) | {"accesskey", "privatekey", "secretkey", "signingkey", "session", "authorization"}
NO_ALWAYS = frozenset({"window_command_run", "delete_items_forever", "empty_trash", "use_library", "create_library"})


@dataclass(frozen=True)
class Who:
    name: str
    inapp: bool
    may_write: bool


CALLER: ContextVar[Who | None] = ContextVar("formcite_mcp_caller", default=None)
ALWAYS_TOOLS: set[str] = set()
_declined: dict[str, float] = {}
_lock = threading.Lock()
_waiting = [0]


def shown(value) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, default=str)
    return "".join(f"\\u{{{ord(ch):04x}}}" if unicodedata.category(ch) in HIDDEN else ch for ch in text)


def shown_path(path) -> str:
    return "".join(f"\\u{{{ord(ch):04x}}}" if unicodedata.category(ch).startswith("M") else ch for ch in shown(str(path)))


def secret_name(name: object) -> bool:
    words = [w.lower() for w in re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+", re.sub(r"[_\-]", " ", str(name)))]
    flat = re.sub(r"[^a-z0-9]", "", str(name).lower())
    return (any(w in SECRET_WORDS for w in words) or any(a in SECRET_PAIRS and b == "key" for a, b in zip(words, words[1:]))
            or any(w in flat for w in SECRET_FLAT))


def carries_secret(args: object) -> bool:
    if isinstance(args, dict):
        return any(secret_name(k) or carries_secret(v) for k, v in args.items())
    if isinstance(args, list):
        return any(carries_secret(v) for v in args)
    return False


def _fingerprint(value) -> str:
    return "<hidden, " + hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode("utf-8")).hexdigest()[:8] + ">"


def _masked(value):
    if isinstance(value, dict):
        return {k: _fingerprint(v) if secret_name(k) else _masked(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_masked(v) for v in value]
    return value


def describe_args(args: dict) -> str:
    parts = [f"{shown(k)}={_fingerprint(v) if secret_name(k) else shown(_masked(v))}" for k, v in args.items()]
    return ", ".join(parts) if parts else "no arguments"


def label(who: Who) -> str:
    if who.inapp:
        return who.name
    name = shown(unicodedata.normalize("NFKC", str(who.name or "agent")))
    return f"Outside agent: {name[:NAME_MAX]}"


def asked(tool: str, args: dict, paths: list | None = None) -> str:
    head = f"use {', '.join(shown_path(p) for p in paths)} with {tool.replace('_', ' ')} (outside the folders agents may use)" if paths else f"use {tool.replace('_', ' ')}"
    return f"{head} (tool {tool}: {describe_args(args)})"


def _ask(who: Who, tool: str, what: str, offers: list[str]) -> str | None:
    question = {"agent": label(who), "tool": tool, "what": what, "answers": offers, "expires": int((time.time() + CONSENT_WAIT) * 1000)}
    try:
        run = window_bridge.ask(ASK_COMMAND, question)
    except Invalid:
        return None
    deadline = time.monotonic() + CONSENT_WAIT
    while True:
        state = window_bridge.wait(run["id"], max(0.0, min(window_bridge.MAX_WAIT, deadline - time.monotonic())))
        if state["state"] == "done":
            choice = (state.get("result") or {}).get("choice")
            return choice if choice in ANSWERS else None
        if state["state"] not in ("queued", "sent") or time.monotonic() >= deadline:
            window_bridge.withdraw(run["id"])
            return None


def refusal(tool: str, args: dict, paths: list | None = None) -> str | None:
    who = CALLER.get()
    if who is None:
        return (f"{tool} changes the library, and this connection reaches it directly. Changes go through the running FormCite engine, "
                "which asks the person in its window: start FormCite, then retry.")
    if who.inapp and not paths and tool not in NO_ALWAYS:
        return None
    always_ok = not paths and tool not in NO_ALWAYS and not carries_secret(args)
    if always_ok and tool in ALWAYS_TOOLS:
        return None
    if not window_bridge.window_open():
        return f"No FormCite window is open to ask the person whether you may use {tool}. Ask them to open FormCite, then retry."
    what = asked(tool, args, paths)
    if len(what) > ASK_MAX:
        return f"The arguments to {tool} are too long to show the person in full ({len(what):,} characters, at most {ASK_MAX:,}). Split the work into smaller calls."
    key = f"{tool} outside" if paths else tool
    with _lock:
        if time.monotonic() < _declined.get(key, 0.0):
            return f"The person did not allow agents to use {tool} just now. Do not retry unless they ask you to."
        if _waiting[0] >= MAX_WAITING:
            return "FormCite already has questions waiting for the person. Wait for them to answer, then retry."
        _waiting[0] += 1
    try:
        choice = _ask(who, tool, what, list(ANSWERS) if always_ok else ["deny", "once"])
    finally:
        with _lock:
            _waiting[0] -= 1
    if choice is None:
        return "FormCite asked the person in its window, and nobody answered in time. Ask them to answer in the FormCite window, then retry."
    if choice == "deny":
        with _lock:
            _declined[key] = time.monotonic() + DECLINE_PAUSE
        return f"The person did not allow agents to use {tool}. Do not retry unless they ask you to."
    if choice == "always" and always_ok:
        ALWAYS_TOOLS.add(tool)
    return None
