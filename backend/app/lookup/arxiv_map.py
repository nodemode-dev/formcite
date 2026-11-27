import re

from .arxiv_id import base

ABS_URL = "https://arxiv.org/abs/"


def _person(name: str) -> dict:
    parts = name.rsplit(" ", 1)
    if len(parts) == 1:
        return {"literal": name}
    return {"given": parts[0], "family": parts[1]}


def _date(stamp: str) -> dict | None:
    found = re.match(r"^(\d{4})-(\d{2})-(\d{2})", stamp or "")
    if not found:
        return None
    return {"date-parts": [[int(p) for p in found.groups()]]}


def _categories(entry: dict) -> list[str]:
    seen = [entry["primary_category"]] if entry.get("primary_category") else []
    for term in entry.get("categories", []):
        if term not in seen:
            seen.append(term)
    return seen


def _note(entry: dict) -> str:
    lines = []
    if entry.get("journal_ref"):
        lines.append(f"Journal reference: {entry['journal_ref']}")
    if entry.get("comment"):
        lines.append(f"Comment: {entry['comment']}")
    return "\n".join(lines)


def to_csl(entry: dict, asked: str) -> dict:
    identifier = asked if re.search(r"v\d+$", asked) else base(entry.get("arxiv_id") or asked)
    csl = {
        "type": "article",
        "title": entry.get("title", ""),
        "author": [_person(a["name"]) for a in entry.get("authors", [])],
        "issued": _date(entry.get("published", "")),
        "publisher": "arXiv",
        "genre": "Preprint",
        "number": f"arXiv:{identifier}",
        "URL": ABS_URL + identifier,
        "abstract": entry.get("summary", ""),
        "keyword": ", ".join(_categories(entry)),
        "note": _note(entry),
        "DOI": entry.get("doi", ""),
    }
    return {k: v for k, v in csl.items() if v not in ("", [], None)}
