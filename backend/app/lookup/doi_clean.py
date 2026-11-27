import re
import urllib.parse

from app.store.errors import Invalid

SCHEME = re.compile(r"^(?:urn:doi:|doi:)\s*", re.IGNORECASE)
ADDRESS = re.compile(r"^(?:https?://)?(?:dx\.|www\.)?doi\.org/", re.IGNORECASE)
SHAPE = re.compile(r"^10\.[^/\s]+/\S+$")
LEADING = "\"'`<([{«“‘ "
TRAILING = ".,;:!?\"'`»”’ "
PAIRS = {")": "(", "]": "[", "}": "{", ">": "<"}


def _trim_end(text: str) -> str:
    while text:
        last = text[-1]
        if last in TRAILING:
            text = text[:-1]
        elif last in PAIRS and text.count(PAIRS[last]) < text.count(last):
            text = text[:-1]
        else:
            break
    return text


def clean(value: str) -> str:
    if not isinstance(value, str):
        raise Invalid("A DOI must be given as text.")
    text = value.strip().lstrip(LEADING)
    text = _trim_end(text)
    text = SCHEME.sub("", text)
    text = ADDRESS.sub("", text)
    if "%" in text:
        text = urllib.parse.unquote(text)
    text = _trim_end(text.strip().lstrip(LEADING)).lower()
    if not SHAPE.match(text):
        shown = value.strip()[:80]
        raise Invalid(
            f"{shown!r} is not a DOI: a DOI starts with 10., then the registrant code, a slash and a suffix, such as 10.1038/nature12373."
        )
    return text
