import importlib
from pathlib import Path
from types import ModuleType

from app.store.errors import Invalid

MODULES = ("csljson", "bibtex", "ris", "formtxt")
FORMATS: dict[str, ModuleType | None] = {name: None for name in MODULES}
SNIFF_BYTES = 4096


def _load(name: str) -> ModuleType | None:
    loaded = FORMATS.get(name)
    if loaded is not None:
        return loaded
    try:
        module = importlib.import_module(f"{__name__}.{name}")
    except ModuleNotFoundError as exc:
        if exc.name != f"{__name__}.{name}":
            raise
        return None
    if not all(callable(getattr(module, attr, None)) for attr in ("parse", "dump")):
        return None
    FORMATS[name] = module
    return module


def available() -> dict[str, ModuleType]:
    return {name: module for name in MODULES if (module := _load(name)) is not None}


def names() -> list[str]:
    return list(available())


def describe() -> list[dict]:
    out = []
    for name in MODULES:
        module = _load(name)
        out.append({
            "name": name,
            "available": module is not None,
            "extensions": list(getattr(module, "EXTENSIONS", ())) if module else [],
        })
    return out


def get(name: str) -> ModuleType:
    key = (name or "").strip().lower()
    if key not in FORMATS:
        raise Invalid(f"unknown format {name!r}; known formats: {', '.join(MODULES)}")
    module = _load(key)
    if module is None:
        raise Invalid(f"format not available: {key}")
    return module


def _by_extension(path: Path) -> str | None:
    suffix = path.suffix.lower()
    for name, module in available().items():
        if suffix in (ext.lower() for ext in getattr(module, "EXTENSIONS", ())):
            return name
    return None


def sniff(text: str) -> str | None:
    head = text.lstrip("﻿ \t\r\n")[:SNIFF_BYTES]
    if head.startswith("[") or head.startswith("{"):
        guess = "csljson"
    elif head.startswith("@"):
        guess = "bibtex"
    elif head.startswith("TY  -"):
        guess = "ris"
    else:
        return None
    return guess if _load(guess) is not None else None


def detect(path: str | Path, text: str | None = None) -> str:
    path = Path(path)
    found = _by_extension(path)
    if found:
        return found
    if text is None:
        try:
            text = path.read_text(encoding="utf-8-sig", errors="replace")[:SNIFF_BYTES]
        except OSError as exc:
            raise Invalid(f"cannot read {path}: {exc.strerror or exc}") from exc
    found = sniff(text)
    if found is None:
        raise Invalid(f"cannot tell the format of {path.name}; pass a format ({', '.join(names()) or 'none available'})")
    return found
