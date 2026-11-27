import json
import os
import tempfile
import threading
from pathlib import Path
from typing import Any

from app.core.config import data_dir
from app.net import services
from app.net.errors import NetworkOff
from app.store.errors import Invalid

FILE_NAME = "network.json"
OFFLINE_ENV = "FORMCITE_OFFLINE"
CONTACT_ENV = "FORMCITE_CONTACT_EMAIL"

_LOCK = threading.Lock()


def path() -> Path:
    return data_dir() / FILE_NAME


def forced_offline() -> bool:
    return os.environ.get(OFFLINE_ENV, "").strip() == "1"


def _read() -> dict[str, Any]:
    try:
        data = json.loads(path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _write(data: dict[str, Any]) -> None:
    target = path()
    fd, tmp = tempfile.mkstemp(prefix=".network.", suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, target)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def state() -> dict[str, Any]:
    data = _read()
    off = data.get("services_off")
    return {
        "enabled": data.get("enabled", True) is not False,
        "forced_offline": forced_offline(),
        "services_off": sorted(str(n) for n in off) if isinstance(off, list) else [],
        "contact": _valid_contact(data.get("contact")) or _valid_contact(os.environ.get(CONTACT_ENV)),
    }


def _valid_contact(value: Any) -> str | None:
    text = str(value or "").strip()
    name, at, domain = text.partition("@")
    if not at or not name or "." not in domain or any(c.isspace() or c in "<>()," for c in text) or len(text) > 254:
        return None
    return text


def contact() -> str | None:
    return state()["contact"]


def set_contact(value: str | None) -> dict[str, Any]:
    text = str(value or "").strip()
    if text and _valid_contact(text) is None:
        raise Invalid(f"{text!r} is not an email address FormCite can send as a contact.")
    with _LOCK:
        data = _read()
        if text:
            data["contact"] = text
        else:
            data.pop("contact", None)
        _write(data)
    return state()


def service_enabled(name: str) -> bool:
    return name not in state()["services_off"]


def set_network(enabled: bool) -> dict[str, Any]:
    with _LOCK:
        data = _read()
        data["enabled"] = bool(enabled)
        _write(data)
    return state()


def set_service(name: str, enabled: bool) -> dict[str, Any]:
    services.get(name)
    with _LOCK:
        data = _read()
        off = set(data.get("services_off") or [])
        if enabled:
            off.discard(name)
        else:
            off.add(name)
        data["services_off"] = sorted(off)
        _write(data)
    return state()


def check(name: str) -> None:
    now = state()
    if now["forced_offline"]:
        raise NetworkOff(f"FormCite is offline ({OFFLINE_ENV}=1 is set), so it did not call {name}.")
    if not now["enabled"]:
        raise NetworkOff(f"The network is switched off in FormCite, so it did not call {name}. Turn it on with ./formcite cli network on.")
    if name in now["services_off"]:
        raise NetworkOff(f"The service {name} is switched off in FormCite. Turn it on with ./formcite cli network enable {name}.")
