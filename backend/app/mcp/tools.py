from typing import Any, Callable

from app.services import library


def _search(args: dict) -> dict:
    limit = int(args.get("limit") or 20)
    return library.item_list(q=args["text"], limit=limit)


TOOLS: list[dict] = [
    {
        "name": "search",
        "title": "Search the library",
        "description": "Search the current FormCite library by text and answer matching items.",
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Words to look for."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 200},
            },
            "required": ["text"],
            "additionalProperties": False,
        },
        "read_only": True,
        "run": _search,
    },
]


def _find(name: str) -> dict | None:
    return next((tool for tool in TOOLS if tool["name"] == name), None)


def _describe(tool: dict) -> dict:
    annotations = {"title": tool["title"], "readOnlyHint": tool["read_only"]}
    return {"name": tool["name"], "title": tool["title"], "description": tool["description"],
            "inputSchema": tool["input_schema"], "annotations": annotations}


def listing(allow_write: bool) -> list[dict]:
    return [_describe(tool) for tool in TOOLS if tool["read_only"] or allow_write]


def _result(text: str, data: Any = None, error: bool = False) -> dict:
    out: dict = {"content": [{"type": "text", "text": text}], "isError": error}
    if data is not None:
        out["structuredContent"] = data if isinstance(data, dict) else {"result": data}
    return out


def call(name: str, arguments: dict, *, allow_write: bool) -> dict:
    tool = _find(name)
    if tool is None:
        return _result(f"There is no tool named {name}.", error=True)
    if not tool["read_only"] and not allow_write:
        return _result(f"The tool {name} changes the library, and this server was started read-only.", error=True)
    run: Callable[[dict], Any] = tool["run"]
    data = run(arguments or {})
    return _result("Done.", data)
