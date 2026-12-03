from app.core import window_key
from app.store.db import ORIGIN

WINDOW = "window"
AGENT = "agent"


class OriginStamp:
    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        given = next((v.decode("latin-1") for k, v in scope.get("headers", []) if k.decode("latin-1").lower() == window_key.HEADER), None)
        token = ORIGIN.set(WINDOW if window_key.valid(given) else AGENT)
        try:
            await self.app(scope, receive, send)
        finally:
            ORIGIN.reset(token)
