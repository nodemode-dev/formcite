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


def flat(element: ET.Element | None) -> str:
    if element is None:
        return ""
    return re.sub(r"\s+", " ", "".join(element.itertext())).strip()


def _author(element: ET.Element) -> dict | None:
    if element.get("ValidYN", "Y") == "N":
        return None
    collective = flat(element.find("CollectiveName"))
    if collective:
        return {"literal": collective}
    family = flat(element.find("LastName"))
    given = flat(element.find("ForeName")) or flat(element.find("Initials"))
    suffix = flat(element.find("Suffix"))
    person = {k: v for k, v in (("family", family), ("given", given), ("suffix", suffix)) if v}
    return person or None


def authors(article: ET.Element) -> list[dict]:
    found = (_author(a) for a in article.findall("AuthorList/Author"))
    return [a for a in found if a]


def journal(article: ET.Element) -> dict:
    issue = article.find("Journal/JournalIssue")
    elocations = {}
    for loc in article.findall("ELocationID"):
        kind = loc.get("EIdType", "")
        if loc.get("ValidYN", "Y") != "N" and kind and kind not in elocations and flat(loc):
            elocations[kind] = flat(loc)
    return {
        "title": flat(article.find("Journal/Title")),
        "abbreviation": flat(article.find("Journal/ISOAbbreviation")),
        "volume": flat(issue.find("Volume")) if issue is not None else "",
        "issue": flat(issue.find("Issue")) if issue is not None else "",
        "pages": flat(article.find("Pagination/MedlinePgn")),
        "elocations": elocations,
    }
