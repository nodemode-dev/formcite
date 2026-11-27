import json
import os
import threading
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from app.core.config import data_dir

FILE_NAME = "service-log.jsonl"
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


def record(caller, route: str, *, outcome: str, created: list[str] | None = None,
           changed: list[str] | None = None, error: str | None = None) -> None:
    entry = {
        "time": datetime.now(EASTERN).isoformat(timespec="seconds"),
        "host": getattr(caller, "host", ""),
        "name": getattr(caller, "name", ""),
        "token_id": getattr(caller, "token_id", ""),
        "route": route,
        "created": list(created or []),
        "changed": list(changed or []),
        "outcome": outcome,
        "error": error,
    }
    line = json.dumps(entry, ensure_ascii=False) + "\n"
    with _LOCK:
        target = path()
        target.parent.mkdir(parents=True, exist_ok=True)
        _rotate(target)
        with target.open("a", encoding="utf-8") as handle:
            handle.write(line)


def recent(limit: int = 50) -> dict:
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
    return {"file": str(path()), "entries": out}
