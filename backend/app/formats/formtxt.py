import json

from app.record.formtxt import from_sources, to_sources
from app.store.errors import Invalid

NAME = "formtxt"
EXTENSIONS: tuple[str, ...] = ()


def parse(text: str) -> list[dict]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise Invalid(f"line {exc.lineno}: not valid JSON: {exc.msg}") from exc
    if isinstance(data, dict):
        data = data.get("sources")
    if not isinstance(data, list) or not all(isinstance(source, dict) for source in data):
        raise Invalid("line 1: expected a list of FormTxt sources, or an object with a sources list")
    return from_sources(data)


def dump(items: list[dict]) -> str:
    return json.dumps(to_sources(items), ensure_ascii=False, indent=2) + "\n"
