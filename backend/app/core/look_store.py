import json
import os
import re
import tempfile
import threading
from pathlib import Path
from typing import Any

from app.core.config import data_dir

FILE_NAME = "window-look.json"
MODES = ("system", "light", "dark")
DARK = ("form-dark", "default", "studio", "night", "graphite", "midnight", "forest", "ember", "violet", "slate", "mono", "ocean", "rose", "terminal",
        "amoled", "contrast", "dusk", "fjord", "aurora")
LIGHT = ("default", "paper", "sand", "sage", "mist", "blossom", "contrast")
TITLE_FIELDS = ("fixed", "grow")
CHOICES: dict[str, tuple[str, ...]] = {"home": ("launch", "off"), "menus": ("bar", "window"), "dock": ("shown", "hidden")}
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
DEFAULTS: dict[str, str] = {"mode": "system", "dark": "default", "light": "default", "accent": "", "title_field": "fixed", "home": "launch", "menus": "bar", "dock": "hidden"}
NEW_USER: dict[str, str] = DEFAULTS | {"mode": "dark", "dark": "form-dark", "accent": "#ff7f66"}

_LOCK = threading.Lock()


def path() -> Path:
    return data_dir() / FILE_NAME


def _clean(key: str, value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    if key == "mode":
        return value if value in MODES else None
    if key == "dark":
        return value if value in DARK else None
    if key == "light":
        return value if value in LIGHT else None
    if key == "title_field":
        return value if value in TITLE_FIELDS else None
    if key in CHOICES:
        return value if value in CHOICES[key] else None
    if key == "accent":
        return value.lower() if value == "" or HEX.match(value) else None
    return None


def _read() -> dict[str, Any] | None:
    try:
        data = json.loads(path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _write(data: dict[str, str]) -> None:
    target = path()
    fd, tmp = tempfile.mkstemp(prefix=".window-look.", suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, target)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def settle() -> None:
    from app.store.libraries import registry_path

    with _LOCK:
        if path().exists():
            return
        try:
            _write(dict(DEFAULTS if registry_path().exists() else NEW_USER))
        except OSError:
            return


def state() -> dict[str, Any]:
    raw = _read()
    out: dict[str, Any] = dict(DEFAULTS)
    if raw is not None:
        for key in DEFAULTS:
            value = _clean(key, raw.get(key))
            if value is not None:
                out[key] = value
    out["saved"] = raw is not None
    return out


def update(patch: dict[str, Any]) -> dict[str, Any]:
    with _LOCK:
        current = {k: v for k, v in state().items() if k in DEFAULTS}
        for key in DEFAULTS:
            if key in patch:
                value = _clean(key, patch[key])
                if value is not None:
                    current[key] = value
        _write(current)
    return state()
