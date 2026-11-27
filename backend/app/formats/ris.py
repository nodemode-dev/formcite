from .ris_reader import records
from .ris_tags import to_csl

NAME = "ris"
EXTENSIONS = (".ris",)


def parse(text: str) -> list[dict]:
    return [to_csl(record) for record in records(text)]
