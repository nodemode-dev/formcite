from __future__ import annotations

import importlib
import json
from types import ModuleType
from typing import Any, Callable

from app.style import dates
from app.style.engine import StyleEngineUnavailable

UNAVAILABLE = "The citation style engine is not installed: run ./formcite install (setup/build_style --from-source builds it with Rust)."


def _call(render: Callable[..., str], style: str, locale: str, items: list[dict[str, Any]], citations: list[dict[str, Any]]) -> dict[str, Any]:
    asked = json.dumps(citations)
    fitted, words = dates.fit(items, style, asked)
    try:
        out = render(style, locale, json.dumps(fitted), asked)
    except Exception:
        raise
    except BaseException as exc:
        if type(exc).__name__ != "PanicException":
            raise
        raise ValueError(f"the citation style engine could not format these items: {exc}") from exc
    return dates.put_back(json.loads(out), words)


class HayagrivaEngine:
    name = "hayagriva"

    def __init__(self) -> None:
        self._module: ModuleType | None = None
        self._tried = False

    def _load(self) -> ModuleType | None:
        if not self._tried:
            self._tried = True
            try:
                self._module = importlib.import_module("formcite_style")
            except ImportError:
                self._module = None
        return self._module

    def _require(self) -> ModuleType:
        module = self._load()
        if module is None:
            raise StyleEngineUnavailable(UNAVAILABLE)
        return module

    def available(self) -> bool:
        return self._load() is not None

    def unavailable_reason(self) -> str | None:
        return None if self.available() else UNAVAILABLE

    def version(self) -> str | None:
        module = self._load()
        return module.engine_version() if module else None

    def styles(self) -> list[str]:
        module = self._load()
        return list(module.styles()) if module else []

    def render(
        self,
        style: str,
        items: list[dict[str, Any]],
        citations: list[dict[str, Any]],
        locale: str = "en-US",
    ) -> dict[str, Any]:
        return _call(self._require().render, style, locale, items, citations)

    def locales(self) -> list[str]:
        module = self._load()
        return list(module.bundled_locales()) if module else []

    def render_with_style(
        self,
        style_xml: str,
        items: list[dict[str, Any]],
        citations: list[dict[str, Any]],
        locale: str = "en-US",
    ) -> dict[str, Any]:
        return _call(self._require().render_with_style, style_xml, locale, items, citations)
