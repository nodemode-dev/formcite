import threading
from dataclasses import dataclass

from app.store.errors import Invalid


@dataclass(frozen=True)
class Service:
    name: str
    host: str
    purpose: str
    docs: str
    interval: float = 1.0
    group: str = ""

    @property
    def pace_key(self) -> str:
        return self.group or self.name


_LOCK = threading.Lock()
_SERVICES: dict[str, Service] = {}


def register(name: str, host: str, purpose: str, docs: str, *, interval: float = 1.0, group: str = "") -> None:
    name = name.strip()
    host = host.strip().lower()
    if not name or not host or "/" in host or ":" in host:
        raise Invalid(f"A service needs a name and a bare host name, not {host!r}.")
    with _LOCK:
        _SERVICES[name] = Service(name, host, purpose.strip(), docs.strip(), max(0.0, float(interval)), group.strip())


def get(name: str) -> Service:
    service = _SERVICES.get(name)
    if service is None:
        raise Invalid(f"The network service {name!r} is not registered, so FormCite will not call it.")
    return service


def all_services() -> list[Service]:
    with _LOCK:
        return sorted(_SERVICES.values(), key=lambda s: s.name)


def by_host(host: str) -> list[Service]:
    wanted = host.strip().lower()
    with _LOCK:
        return sorted((s for s in _SERVICES.values() if s.host == wanted), key=lambda s: s.name)


def hosts() -> set[str]:
    with _LOCK:
        return {s.host for s in _SERVICES.values()}
