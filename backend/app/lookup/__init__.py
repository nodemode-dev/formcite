import importlib
from types import ModuleType

from app.store.errors import Invalid

MODULES = ("doi", "arxiv", "isbn", "pubmed")
KINDS: dict[str, ModuleType | None] = {name: None for name in MODULES}
ALIASES = {"pmid": "pubmed", "pubmed": "pubmed", "doi": "doi", "arxiv": "arxiv", "isbn": "isbn"}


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


def guess(text: str) -> tuple[str, str]:
    from app.lookup.guess import guess as _guess
    return _guess(text)


def resolve(text: str, kind: str | None = None) -> dict:
    if kind:
        module = get(kind)
        value = module.clean(text)
        key = ALIASES[kind.strip().lower()]
    else:
        key, value = guess(text)
        module = get(key)
    record = module.fetch(value)
    return {
        "record": record,
        "source": {"kind": key, "value": value, "services": list(getattr(module, "SERVICES", ()))},
    }
