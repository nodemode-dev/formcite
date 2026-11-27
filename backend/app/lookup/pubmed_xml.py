import re
import xml.etree.ElementTree as ET

from app.net.errors import NetworkError

MAX_CHARS = 5 * 1024 * 1024
DECLARATION = re.compile(r"<!ENTITY", re.IGNORECASE)


def load(text: str) -> ET.Element:
    if not isinstance(text, str) or not text.strip():
        raise NetworkError("PubMed answered with an empty body.")
    if len(text) > MAX_CHARS:
        raise NetworkError("PubMed's answer was larger than 5 MB, so FormCite did not read it.")
    if DECLARATION.search(text):
        raise NetworkError("PubMed's answer declared its own XML entities, so FormCite did not read it.")
    try:
        return ET.fromstring(text)
    except ET.ParseError as exc:
        raise NetworkError(f"PubMed answered, but not with XML FormCite could read ({exc}).") from None
