import json

from ..store.errors import Invalid
from ..store.items import NAME_ROLES

NAME = "csljson"
EXTENSIONS = (".json", ".csljson")
DATE_FIELDS = ("accessed", "available-date", "event-date", "issued", "original-date", "submitted")
NAME_FIELDS = tuple(NAME_ROLES) + ("container-author", "reviewed-author")


def _line(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def _skip(text: str, pos: int) -> int:
    while pos < len(text) and text[pos] in " \t\r\n":
        pos += 1
    return pos


def _split(text: str) -> list[tuple[object, int]]:
    decoder = json.JSONDecoder()
    try:
        pos = _skip(text, 0)
        if pos < len(text) and text[pos] == "[":
            out: list[tuple[object, int]] = []
            pos = _skip(text, pos + 1)
            if pos < len(text) and text[pos] == "]":
                pos += 1
            else:
                while True:
                    start = pos
                    value, pos = decoder.raw_decode(text, pos)
                    out.append((value, _line(text, start)))
                    pos = _skip(text, pos)
                    if pos < len(text) and text[pos] == ",":
                        pos = _skip(text, pos + 1)
                        continue
                    if pos < len(text) and text[pos] == "]":
                        pos += 1
                        break
                    raise Invalid(f"line {_line(text, pos)}: expected ',' or ']' after a record")
        else:
            start = pos
            value, pos = decoder.raw_decode(text, pos)
            out = [(value, _line(text, start))]
    except json.JSONDecodeError as exc:
        raise Invalid(f"line {exc.lineno}: not valid JSON: {exc.msg}") from None
    if _skip(text, pos) != len(text):
        raise Invalid(f"line {_line(text, _skip(text, pos))}: text after the end of the JSON")
    return out


def _check_date(field: str, value) -> str | None:
    if not isinstance(value, dict):
        return f"{field} must be an object"
    parts = value.get("date-parts")
    if parts is not None:
        if not (isinstance(parts, list) and parts and all(isinstance(p, list) and p for p in parts)):
            return f"{field} date-parts must be a list of non-empty lists"
        return None
    if value.get("raw") or value.get("literal"):
        return None
    return f"{field} needs date-parts, raw or literal"


def _check(record) -> str | None:
    if not isinstance(record, dict):
        return "must be an object"
    if not isinstance(record.get("type"), str) or not record["type"]:
        return "type is missing"
    for field in NAME_FIELDS:
        if field in record:
            names = record[field]
            if not isinstance(names, list) or not all(isinstance(n, dict) for n in names):
                return f"{field} must be a list of name objects"
    for field in DATE_FIELDS:
        if field in record:
            problem = _check_date(field, record[field])
            if problem:
                return problem
    return None


def parse(text: str) -> list[dict]:
    if text.startswith("﻿"):
        text = text[1:]
    out = []
    for index, (record, line) in enumerate(_split(text), 1):
        problem = _check(record)
        if problem:
            label = f" (id {record['id']})" if isinstance(record, dict) and "id" in record else ""
            raise Invalid(f"line {line}: record {index}{label}: {problem}")
        out.append(record)
    return out


def _sorted(value):
    if isinstance(value, dict):
        return {k: _sorted(value[k]) for k in sorted(value)}
    if isinstance(value, list):
        return [_sorted(v) for v in value]
    return value


def _ordered(item: dict) -> dict:
    head = {k: item[k] for k in ("id", "type") if k in item}
    rest = _sorted({k: v for k, v in item.items() if k not in head})
    return {**head, **rest}


def dump(items: list[dict]) -> str:
    for index, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise Invalid(f"item {index}: must be an object")
    return json.dumps([_ordered(item) for item in items], ensure_ascii=False, indent=2) + "\n"
