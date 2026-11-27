from fastapi import APIRouter, FastAPI

from app.routers import library, system

PREFIX = "/api"
GROUPS: dict[str, APIRouter] = {}


def register(name: str, router: APIRouter) -> None:
    if name in GROUPS:
        raise ValueError(f"duplicate command group: {name}")
    GROUPS[name] = router


def mount(app: FastAPI) -> None:
    for router in GROUPS.values():
        app.include_router(router, prefix=PREFIX)


register(system.GROUP, system.router)
register(library.GROUP, library.router)
