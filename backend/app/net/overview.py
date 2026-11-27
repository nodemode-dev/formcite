import importlib
import logging

from app.net import calllog, services, switches


def load_declared() -> None:
    try:
        importlib.import_module("app.lookup").available()
    except Exception as exc:
        logging.getLogger("formcite").warning("a lookup module could not be loaded to list its services: %s", exc)


def listing() -> dict:
    load_declared()
    now = switches.state()
    rows = [
        {
            "name": s.name,
            "host": s.host,
            "purpose": s.purpose,
            "docs": s.docs,
            "interval": s.interval,
            "enabled": s.name not in now["services_off"],
        }
        for s in services.all_services()
    ]
    return {**now, "services": rows}


def set_network(enabled: bool) -> dict:
    switches.set_network(enabled)
    return listing()


def set_service(name: str, enabled: bool) -> dict:
    load_declared()
    switches.set_service(name, enabled)
    return listing()


def set_contact(value: str | None) -> dict:
    switches.set_contact(value)
    return listing()


def log(limit: int = 100) -> dict:
    entries = calllog.recent(limit)
    return {"file": str(calllog.path()), "entries": entries}
