import re

from app.store.errors import Invalid

from .bibtex_lex import read
from .bibtex_map import base_key, csl_to_fields, entry_to_csl

NAME = "bibtex"
EXTENSIONS = (".bib", ".bibtex")
KEY_OK = re.compile(r"[A-Za-z0-9_:.+/-]+")


def parse(text: str) -> list[dict]:
    if not isinstance(text, str):
        raise Invalid("BibTeX input must be text")
    return [entry_to_csl(entry) for entry in read(text.lstrip("﻿"))]


def _suffix(n: int) -> str:
    out = ""
    while True:
        out = chr(ord("a") + n % 26) + out
        n = n // 26 - 1
        if n < 0:
            return out


def _own_key(item: dict) -> str | None:
    key = str(item.get("citation-key") or "").strip()
    return key if KEY_OK.fullmatch(key) else None


def _keys(items: list[dict]) -> list[str]:
    own = [_own_key(item) for item in items]
    bases = [key if key and own.count(key) == 1 else base_key(item) for key, item in zip(own, items)]
    taken: set[str] = set()
    keys = []
    for base in bases:
        if bases.count(base) == 1 and base not in taken:
            key = base
        else:
            n = 0
            while base + _suffix(n) in taken or base + _suffix(n) in bases:
                n += 1
            key = base + _suffix(n)
        taken.add(key)
        keys.append(key)
    return keys


def dump(items: list[dict]) -> str:
    if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
        raise Invalid("BibTeX export takes a list of CSL-JSON objects")
    blocks = []
    for key, item in zip(_keys(items), items):
        bib_type, fields = csl_to_fields(item)
        width = max((len(name) for name in fields), default=0)
        lines = [f"  {name.ljust(width)} = {value}," for name, value in fields.items()]
        blocks.append("@" + bib_type + "{" + key + ",\n" + "\n".join(lines) + "\n}\n")
    return "\n".join(blocks)
