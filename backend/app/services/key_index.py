import json
import os
import tempfile
import threading
from pathlib import Path

from app.core import config

FILE_NAME = "keys.json"

_held: dict[str, str] = {}
_lock = threading.RLock()


def path() -> Path:
    return config.data_dir() / FILE_NAME


def exists() -> bool:
    return path().is_file()


def _read() -> dict:
    try:
        data = json.loads(path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _write(data: dict) -> None:
    fd, tmp = tempfile.mkstemp(prefix=".keys-", suffix=".tmp", dir=path().parent)
    try:
        os.chmod(tmp, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle)
        os.replace(tmp, path())
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def begin(entries: dict[str, dict]) -> None:
    with _lock:
        if not exists():
            _write(entries)


def entry(key: str, kept: str) -> dict:
    return {"last4": key[-4:] if len(key) >= 8 else "", "kept": kept}


def note(pid: str, key: str, kept: str) -> None:
    with _lock:
        _held[pid] = key
        data = _read()
        wanted = entry(key, kept)
        if data.get(pid) != wanted:
            _write({**data, pid: wanted})


def drop(pid: str) -> None:
    with _lock:
        _held.pop(pid, None)
        data = _read()
        if data.pop(pid, None) is not None:
            _write(data)


def held(pid: str) -> str | None:
    return _held.get(pid)


def summary(pid: str) -> dict | None:
    found = _read().get(pid)
    return found if isinstance(found, dict) else None
