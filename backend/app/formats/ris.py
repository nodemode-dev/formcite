from ..store.errors import Invalid
from .ris_reader import records, render
from .ris_tags import from_csl, to_csl

NAME = "ris"
EXTENSIONS = (".ris",)


def parse(text: str) -> list[dict]:
    return [to_csl(record) for record in records(text)]


def dump(items: list[dict]) -> str:
    out = []
    for index, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise Invalid(f"item {index}: must be an object")
        out.append(from_csl(item))
    return render(out)
