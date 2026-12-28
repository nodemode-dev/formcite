import contextlib
import hashlib
import hmac
import json
import os
import re
import secrets
import tempfile
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Iterator
from zoneinfo import ZoneInfo

from app.core.config import data_dir
from app.store.errors import Invalid, NotFound

try:
    import fcntl
except ImportError:
    fcntl = None

FILE_NAME = "service.json"
LOCK_NAME = "service.lock"
PREFIX = "fc_"
TOKEN_BYTES = 32
SCOPES = ("read", "write")
TOUCH_SECONDS = 60
EXPIRY_SECONDS = 15 * 60
KEEP_SECONDS = 24 * 60 * 60
MAX_PENDING = 10
LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9 ._-]{0,63}")
HOST_NAMES = {"formpdf": "FormPDF", "formmd": "form.md"}
EASTERN = ZoneInfo("America/New_York")

_LOCK = threading.Lock()


class TooMany(Invalid):
    pass


def path() -> Path:
    return data_dir() / FILE_NAME


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def stamp(seconds: int | None) -> str | None:
    if not seconds:
        return None
    return datetime.fromtimestamp(seconds, EASTERN).isoformat(timespec="seconds")


@contextlib.contextmanager
def _locked() -> Iterator[None]:
    with _LOCK:
        if fcntl is None:
            yield
            return
        with open(data_dir() / LOCK_NAME, "a") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(handle, fcntl.LOCK_UN)


def _read() -> dict[str, Any]:
    try:
        data = json.loads(path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    data.setdefault("tokens", [])
    data.setdefault("requests", [])
    return data


def _write(data: dict[str, Any]) -> None:
    target = path()
    fd, tmp = tempfile.mkstemp(prefix=".service.", suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, target)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def label(value: Any, what: str) -> str:
    text = " ".join(str(value or "").split())
    if not LABEL.fullmatch(text):
        raise Invalid(f"The {what} must be 1 to 64 letters, digits, spaces, dots, dashes or underscores, starting with a letter or digit.")
    return text


def name_of(name: Any, host: str) -> str:
    return label(name or HOST_NAMES.get(host, host), "name")


def scope_of(value: Any) -> str:
    text = str(value or "read").strip().lower()
    if text not in SCOPES:
        raise Invalid(f"The scope must be read or write, not {text!r}.")
    return text


def public_token(rec: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": rec["id"],
        "host": rec["host"],
        "name": rec["name"],
        "scope": rec["scope"],
        "created_at": stamp(rec["created"]),
        "last_used_at": stamp(rec.get("last_used")),
        "revoked": bool(rec.get("revoked")),
    }


def _new_token(data: dict[str, Any], host: str, name: str, scope: str) -> tuple[dict[str, Any], str]:
    token = PREFIX + secrets.token_urlsafe(TOKEN_BYTES)
    rec = {
        "id": "tok_" + secrets.token_hex(6),
        "hash": digest(token),
        "host": host,
        "name": name,
        "scope": scope,
        "created": int(time.time()),
        "last_used": None,
        "revoked": False,
    }
    data["tokens"].append(rec)
    return rec, token


def issue(host: str, name: str | None = None, scope: str = "read") -> dict[str, Any]:
    host = label(host, "host")
    name = name_of(name, host)
    scope = scope_of(scope)
    with _locked():
        data = _read()
        rec, token = _new_token(data, host, name, scope)
        _write(data)
    return {**public_token(rec), "token": token}


def tokens() -> list[dict[str, Any]]:
    return [public_token(rec) for rec in reversed(_read()["tokens"])]


def revoke(token_id: str) -> dict[str, Any]:
    with _locked():
        data = _read()
        rec = next((r for r in data["tokens"] if r["id"] == token_id), None)
        if rec is None:
            raise NotFound(f"token {token_id}")
        rec["revoked"] = True
        _write(data)
    return public_token(rec)


def find(token: str) -> dict[str, Any] | None:
    wanted = digest(token)
    data = _read()
    found = None
    for rec in data["tokens"]:
        if hmac.compare_digest(rec["hash"], wanted):
            found = rec
    if found is None:
        return None
    now = int(time.time())
    if not found.get("revoked") and now - (found.get("last_used") or 0) >= TOUCH_SECONDS:
        with _locked():
            fresh = _read()
            rec = next((r for r in fresh["tokens"] if r["id"] == found["id"]), None)
            if rec is not None:
                rec["last_used"] = now
                _write(fresh)
    return dict(found)
