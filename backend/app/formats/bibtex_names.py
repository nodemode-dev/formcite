import re

from .bibtex_text import to_latex, to_unicode


def _split_top(text: str, sep: re.Pattern) -> list[str]:
    parts, depth, start, pos = [], 0, 0, 0
    while pos < len(text):
        ch = text[pos]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        elif depth == 0:
            match = sep.match(text, pos)
            if match:
                parts.append(text[start:pos])
                pos = start = match.end()
                continue
        pos += 1
    parts.append(text[start:])
    return [p.strip() for p in parts]


_AND = re.compile(r"\s+and\s+", re.IGNORECASE)
_COMMA = re.compile(r",")
_SPACE = re.compile(r"[\s~]+")


def _is_von(token: str) -> bool:
    depth = 0
    for i, ch in enumerate(token):
        if ch == "{":
            if depth == 0 and token[i + 1:i + 2] == "\\":
                rest = re.match(r"\{\\[A-Za-z]+\s*\{?\s*([A-Za-z])|\{\\[^A-Za-z]\s*\{?\s*([A-Za-z])", token[i:])
                if rest:
                    letter = rest.group(1) or rest.group(2)
                    return letter.islower()
            depth += 1
        elif ch == "}":
            depth -= 1
        elif depth == 0 and ch.isalpha():
            return ch.islower()
    return False


def _words(tokens: list[str]) -> str:
    return to_unicode(" ".join(tokens))


def _von_last(tokens: list[str]) -> tuple[list[str], list[str]]:
    von_end = 0
    for i, tok in enumerate(tokens[:-1]):
        if _is_von(tok):
            von_end = i + 1
    return tokens[:von_end], tokens[von_end:]


def parse_name(raw: str) -> dict | None:
    raw = raw.strip()
    if not raw:
        return None
    if raw.lower() == "others":
        return None
    if raw.startswith("{") and raw.endswith("}") and _split_top(raw, _SPACE) == [raw]:
        return {"literal": to_unicode(raw)}
    parts = _split_top(raw, _COMMA)
    if len(parts) == 1:
        tokens = [t for t in _split_top(parts[0], _SPACE) if t]
        if len(tokens) == 1:
            return {"family": _words(tokens)}
        first_von = next((i for i, t in enumerate(tokens[:-1]) if _is_von(t)), None)
        if first_von is None:
            first, von, last, jr = tokens[:-1], [], tokens[-1:], []
        else:
            first = tokens[:first_von]
            von, last = _von_last(tokens[first_von:])
            jr = []
    else:
        tokens = [t for t in _split_top(parts[0], _SPACE) if t]
        von, last = _von_last(tokens)
        jr = [parts[1]] if len(parts) >= 3 else []
        first = [parts[-1]] if parts[-1] else []
    name = {"family": _words(last)}
    if first:
        name["given"] = _words(first)
    if von:
        name["non-dropping-particle"] = _words(von)
    if jr and jr[0]:
        name["suffix"] = _words(jr)
    return name


def parse_names(raw: str) -> list[dict]:
    return [n for n in (parse_name(p) for p in _split_top(raw, _AND)) if n]


def dump_name(name: dict) -> str:
    if name.get("literal"):
        return "{" + to_latex(name["literal"]) + "}"
    family = to_latex(name.get("family") or "")
    if " " in family:
        family = "{" + family + "}"
    particle = name.get("non-dropping-particle") or name.get("dropping-particle")
    head = f"{to_latex(particle)} {family}" if particle else family
    pieces = [head]
    if name.get("suffix"):
        pieces.append(to_latex(name["suffix"]))
    if name.get("given"):
        pieces.append(to_latex(name["given"]))
    elif name.get("suffix"):
        pieces.append("")
    return ", ".join(pieces)


def dump_names(names: list[dict]) -> str:
    return " and ".join(dump_name(n) for n in names if isinstance(n, dict))
