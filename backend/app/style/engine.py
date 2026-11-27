from __future__ import annotations

from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class StyleEngine(Protocol):
    name: str

    def available(self) -> bool: ...

    def unavailable_reason(self) -> str | None: ...

    def version(self) -> str | None: ...

    def styles(self) -> list[str]: ...

    def render(
        self,
        style: str,
        items: list[dict[str, Any]],
        citations: list[dict[str, Any]],
        locale: str = "en-US",
    ) -> dict[str, Any]: ...

    def locales(self) -> list[str]: ...

    def render_with_style(
        self,
        style_xml: str,
        items: list[dict[str, Any]],
        citations: list[dict[str, Any]],
        locale: str = "en-US",
    ) -> dict[str, Any]: ...


class StyleEngineUnavailable(RuntimeError):
    pass
