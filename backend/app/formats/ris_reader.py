import re

from ..store.errors import Invalid

TAG_LINE = re.compile(r"^([A-Z][A-Z0-9])  -(?: (.*))?$")


def _lines(text: str) -> list[str]:
    if text.startswith("﻿"):
        text = text[1:]
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def records(text: str) -> list[dict]:
    out: list[dict] = []
    current: dict | None = None
    for number, raw in enumerate(_lines(text), 1):
        line = raw.rstrip()
        if not line.strip():
            continue
        match = TAG_LINE.match(line)
        if match is None:
            if current is None:
                raise Invalid(f"line {number}: text outside a record, expected 'TY  - '")
            if not current["fields"]:
                raise Invalid(f"line {number}: not a tag line and no field to continue")
            tag, value, at = current["fields"][-1]
            current["fields"][-1] = (tag, f"{value} {line.strip()}".strip(), at)
            continue
        tag, value = match.group(1), (match.group(2) or "").strip()
        if tag == "TY":
            if current is not None:
                raise Invalid(f"line {number}: TY before ER closed the record that began on line {current['line']}")
            if not value:
                raise Invalid(f"line {number}: TY has no reference type")
            current = {"type": value, "line": number, "fields": []}
        elif tag == "ER":
            if current is None:
                raise Invalid(f"line {number}: ER without a TY")
            out.append(current)
            current = None
        elif current is None:
            raise Invalid(f"line {number}: {tag} outside a record, expected 'TY  - '")
        else:
            current["fields"].append((tag, value, number))
    if current is not None:
        raise Invalid(f"line {current['line']}: record has no ER")
    return out


def render(records_out: list[tuple[str, list[tuple[str, str]]]]) -> str:
    blocks = []
    for ris_type, fields in records_out:
        lines = [f"TY  - {ris_type}"]
        lines += [f"{tag}  - {value}" for tag, value in fields]
        lines.append("ER  - ")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + ("\n" if blocks else "")
