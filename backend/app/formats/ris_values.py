import re

ISXN_CHARS = re.compile(r"[^0-9Xx]")


def parse_name(value: str) -> dict:
    parts = [p.strip() for p in value.split(",")]
    if len(parts) == 1 or not parts[0]:
        return {"literal": value.strip()}
    name = {"family": parts[0]}
    if parts[1]:
        name["given"] = parts[1]
    if len(parts) > 2 and parts[2]:
        name["suffix"] = ", ".join(p for p in parts[2:] if p)
    return name


def format_name(name: dict) -> str | None:
    if name.get("literal"):
        return str(name["literal"])
    family = " ".join(str(name[k]) for k in ("non-dropping-particle", "family") if name.get(k))
    given = " ".join(str(name[k]) for k in ("given", "dropping-particle") if name.get(k))
    if not (family or given):
        return None
    text = f"{family}, {given}" if given else family
    if name.get("suffix"):
        text += f", {name['suffix']}"
    return text


def parse_date(value: str) -> dict | None:
    value = value.strip()
    if not value:
        return None
    pieces = value.split("/")
    numbers: list[int] = []
    for piece in pieces[:3]:
        piece = piece.strip()
        if not piece.isdigit():
            break
        numbers.append(int(piece))
    other = "/".join(pieces[3:]).strip() if len(pieces) > 3 else ""
    if numbers and 1 <= numbers[0] <= 9999:
        if len(numbers) > 1 and not 1 <= numbers[1] <= 12:
            numbers = numbers[:1]
        elif len(numbers) > 2 and not 1 <= numbers[2] <= 31:
            numbers = numbers[:2]
        return {"date-parts": [numbers]}
    raw = other or value
    return {"raw": raw} if raw else None


def format_date(date: dict) -> str | None:
    parts = date.get("date-parts")
    if isinstance(parts, list) and parts and isinstance(parts[0], list) and parts[0]:
        try:
            nums = [int(p) for p in parts[0][:3]]
        except (TypeError, ValueError):
            nums = []
        if nums:
            nums += [None] * (3 - len(nums))
            return "/".join(
                "" if n is None else (f"{n:04d}" if i == 0 else f"{n:02d}") for i, n in enumerate(nums)
            ) + "/"
    text = date.get("raw") or date.get("literal")
    return f"///{text}" if text else None


def split_page(page: str) -> tuple[str, str | None]:
    for sep in ("--", "-", "–"):
        if sep in page:
            start, end = page.split(sep, 1)
            return start.strip(), end.strip() or None
    return page.strip(), None


def isxn_kind(value: str, prefer_isbn: bool) -> str:
    digits = ISXN_CHARS.sub("", value)
    if len(digits) == 8:
        return "ISSN"
    if len(digits) in (10, 13):
        return "ISBN"
    return "ISBN" if prefer_isbn else "ISSN"
