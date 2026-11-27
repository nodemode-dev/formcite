import json
import os
import threading
import urllib.parse
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from app.core.config import data_dir

FILE_NAME = "network-log.jsonl"
MAX_BYTES = 1_048_576
EASTERN = ZoneInfo("America/New_York")

_LOCK = threading.Lock()


def path() -> Path:
    return data_dir() / FILE_NAME


def _rotate(target: Path) -> None:
    try:
        if target.stat().st_size >= MAX_BYTES:
            os.replace(target, target.with_name(FILE_NAME + ".1"))
    except FileNotFoundError:
        pass


def record(service: str, url: str, *, status: int | None, error: str | None, ms: float) -> None:
    parts = urllib.parse.urlsplit(url)
    entry = {
        "time": datetime.now(EASTERN).isoformat(timespec="seconds"),
        "service": service,
        "host": parts.hostname or "",
        "path": parts.path + (f"?{parts.query}" if parts.query else ""),
        "status": status,
        "error": error,
        "ms": round(ms),
    }
    line = json.dumps(entry, ensure_ascii=False) + "\n"
    with _LOCK:
        target = path()
        _rotate(target)
        with target.open("a", encoding="utf-8") as handle:
            handle.write(line)


def recent(limit: int = 100) -> list[dict]:
    limit = max(1, min(int(limit), 5000))
    lines: list[str] = []
    for name in (FILE_NAME + ".1", FILE_NAME):
        try:
            lines.extend((data_dir() / name).read_text(encoding="utf-8").splitlines())
        except OSError:
            continue
    out = []
    for line in lines[-limit:]:
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    out.reverse()
    return out
