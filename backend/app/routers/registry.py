from fastapi import APIRouter, FastAPI, HTTPException

from app.routers import library, system
from app.routers import transfer
from app.routers import duplicates
from app.routers import format as format_routes
from app.routers import lookup as lookup_routes
from app.routers import network
from app.routers import identify as identify_routes
from app.routers import cite_read

PREFIX = "/api"
GROUPS: dict[str, APIRouter] = {}


def register(name: str, router: APIRouter) -> None:
    if name in GROUPS:
        raise ValueError(f"duplicate command group: {name}")
    GROUPS[name] = router


def _unknown(rest: str) -> None:
    raise HTTPException(404, "Not Found")


def mount(app: FastAPI) -> None:
    for router in GROUPS.values():
        app.include_router(router, prefix=PREFIX)
    app.include_router(__import__("app.routers.mcp_http", fromlist=["router"]).router)
    app.include_router(__import__("app.routers.look", fromlist=["router"]).router)
    app.add_api_route(
        PREFIX + "/{rest:path}", _unknown, include_in_schema=False,
        methods=["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    )


register(system.GROUP, system.router)
register(library.GROUP, library.router)
register(transfer.GROUP, transfer.router)
register(duplicates.GROUP, duplicates.router)
register(format_routes.GROUP, format_routes.router)
register(lookup_routes.GROUP, lookup_routes.router)
register(network.GROUP, network.router)
register(identify_routes.GROUP, identify_routes.router)
register(cite_read.GROUP, cite_read.router)
register("pair", __import__("app.routers.pair", fromlist=["router"]).router)
register("service", __import__("app.routers.service", fromlist=["router"]).router)
register("cite_write", __import__("app.routers.cite_write", fromlist=["router"]).router)
register("window", __import__("app.routers.window", fromlist=["router"]).router)
register("upload", __import__("app.routers.upload", fromlist=["router"]).router)
register("titles", __import__("app.routers.titles", fromlist=["router"]).router)
register("dock", __import__("app.routers.dock", fromlist=["mounted"]).mounted)
register("changes", __import__("app.routers.changes", fromlist=["router"]).router)
register("window_bridge", __import__("app.routers.window_bridge", fromlist=["router"]).router)
register("providers", __import__("app.routers.providers", fromlist=["router"]).router)
