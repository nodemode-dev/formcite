from __future__ import annotations

from app.style.engine import StyleEngine, StyleEngineUnavailable
from app.style.hayagriva_engine import HayagrivaEngine

_engine: StyleEngine | None = None


def get_engine() -> StyleEngine:
    global _engine
    if _engine is None:
        _engine = HayagrivaEngine()
    return _engine


__all__ = ["StyleEngine", "StyleEngineUnavailable", "get_engine"]
