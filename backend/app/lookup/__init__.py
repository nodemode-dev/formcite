import copy
import importlib
import threading
import time
from types import ModuleType

from app.lookup.guess import guess
from app.store.errors import Invalid

MODULES = ("doi", "arxiv", "isbn", "pubmed")
KINDS: dict[str, ModuleType | None] = {name: None for name in MODULES}
ALIASES = {"pmid": "pubmed", "pubmed": "pubmed", "doi": "doi", "arxiv": "arxiv", "isbn": "isbn"}
CACHE_SECONDS = 3600.0
CACHE_MOST = 500
_CACHE: dict[tuple[str, str], tuple[float, dict]] = {}
_CACHE_LOCK = threading.Lock()


def _load(kind: str) -> ModuleType | None:
    loaded = KINDS.get(kind)
    if loaded is not None:
        return loaded
    try:
        module = importlib.import_module(f"{__name__}.{kind}")
    except ModuleNotFoundError as exc:
        if exc.name != f"{__name__}.{kind}":
            raise
        return None
    if not all(callable(getattr(module, attr, None)) for attr in ("clean", "fetch")):
        return None
    KINDS[kind] = module
    return module


def available() -> dict[str, ModuleType]:
    return {kind: module for kind in MODULES if (module := _load(kind)) is not None}


def describe() -> list[dict]:
    out = []
    for kind in MODULES:
        module = _load(kind)
        out.append({
            "kind": kind,
            "available": module is not None,
            "services": list(getattr(module, "SERVICES", ())) if module else [],
        })
    return out


def get(kind: str) -> ModuleType:
    key = ALIASES.get((kind or "").strip().lower())
    if key is None:
        raise Invalid(f"unknown lookup kind {kind!r}; known kinds: {', '.join(MODULES)}")
    module = _load(key)
    if module is None:
        raise Invalid(f"lookup by {key} is not available")
    return module


def _cache_key(key: str, value: str) -> tuple[str, str]:
    return key, str(get(key).clean(value))


def remember(key: str, value: str, record: dict) -> None:
    with _CACHE_LOCK:
        _CACHE[_cache_key(key, value)] = (time.monotonic(), copy.deepcopy(record))
        while len(_CACHE) > CACHE_MOST:
            _CACHE.pop(next(iter(_CACHE)))


def _cached(key: str, value: str) -> dict | None:
    with _CACHE_LOCK:
        held = _CACHE.get(_cache_key(key, value))
        if held is None or time.monotonic() - held[0] > CACHE_SECONDS:
            return None
        return copy.deepcopy(held[1])


def identify(text: str) -> tuple[str, str]:
    key, value = guess(text)
    get(key)
    return key, value


def resolve(text: str, kind: str | None = None) -> dict:
    if kind:
        module = get(kind)
        value = module.clean(text)
        key = ALIASES[kind.strip().lower()]
    else:
        key, value = guess(text)
        module = get(key)
    record = _cached(key, value)
    if record is None:
        record = module.fetch(value)
        remember(key, value, record)
    return {
        "record": record,
        "source": {"kind": key, "value": value, "services": list(getattr(module, "SERVICES", ()))},
    }
