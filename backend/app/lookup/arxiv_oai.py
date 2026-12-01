import re
import xml.etree.ElementTree as ET

from app.store.errors import Invalid, NotFound

from .arxiv_id import base

OAI = "{http://www.openarchives.org/OAI/2.0/}"
META = "{http://arxiv.org/OAI/arXiv/}"
MAX_BYTES = 2_000_000
FORBIDDEN = re.compile(r"<!(?:DOCTYPE|ENTITY)", re.IGNORECASE)
NEW_ID = re.compile(r"^(\d{2})(\d{2})\.")
OLD_ID = re.compile(r"^[a-z.-]+/(\d{2})(\d{2})", re.IGNORECASE)


def _fold(text: str | None) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _root(xml_text: str) -> ET.Element:
    if len(xml_text.encode("utf-8", errors="replace")) > MAX_BYTES:
        raise Invalid("arXiv's OAI service answered with more than 2 MB, which is far more than one record; FormCite did not read it.")
    if FORBIDDEN.search(xml_text):
        raise Invalid("arXiv's OAI answer declared a document type or entities, which FormCite does not read.")
    try:
        return ET.fromstring(xml_text, parser=ET.XMLParser())
    except ET.ParseError as exc:
        raise Invalid(f"arXiv's OAI answer was not XML FormCite could read: {exc}.") from None


def _month_of(identifier: str) -> tuple[int, int] | None:
    found = NEW_ID.match(identifier) or OLD_ID.match(identifier)
    if not found:
        return None
    yy, mm = int(found.group(1)), int(found.group(2))
    return (1900 + yy if yy >= 91 else 2000 + yy), mm


def _published(created: str, identifier: str) -> str:
    month = _month_of(identifier)
    stamp = re.match(r"^(\d{4})-(\d{2})-\d{2}", created or "")
    if stamp and (month is None or (int(stamp.group(1)), int(stamp.group(2))) == month):
        return stamp.group(0)
    if month is None:
        return ""
    return f"{month[0]:04d}-{month[1]:02d}-01"


def _name(author: ET.Element) -> str:
    parts = [_fold(author.findtext(f"{META}{tag}")) for tag in ("forenames", "keyname")]
    return " ".join(p for p in parts if p)


def parse(xml_text: str, identifier: str) -> dict:
    root = _root(xml_text)
    if root.tag != f"{OAI}OAI-PMH":
        raise Invalid("arXiv's OAI answer was not an OAI-PMH document.")
    error = root.find(f"{OAI}error")
    if error is not None:
        if error.get("code") == "idDoesNotExist":
            raise NotFound(f"arXiv has no article with the identifier {identifier}.")
        raise Invalid(f"arXiv's OAI service refused the identifier {identifier}: {_fold(error.text) or error.get('code', 'no message')}.")
    node = root.find(f"{OAI}GetRecord/{OAI}record/{OAI}metadata/{META}arXiv")
    if node is None:
        raise NotFound(f"arXiv has no article with the identifier {identifier}.")
    found = _fold(node.findtext(f"{META}id"))
    if base(found) != base(identifier):
        raise NotFound(f"arXiv has no article with the identifier {identifier}.")
    categories = _fold(node.findtext(f"{META}categories")).split()
    return {
        "id": found,
        "arxiv_id": found,
        "error": False,
        "title": _fold(node.findtext(f"{META}title")),
        "summary": _fold(node.findtext(f"{META}abstract")),
        "authors": [{"name": _name(a), "affiliations": []} for a in node.findall(f"{META}authors/{META}author") if _name(a)],
        "published": _published(_fold(node.findtext(f"{META}created")), found),
        "updated": _fold(node.findtext(f"{META}updated")),
        "primary_category": categories[0] if categories else "",
        "categories": categories,
        "journal_ref": _fold(node.findtext(f"{META}journal-ref")),
        "comment": _fold(node.findtext(f"{META}comments")),
        "doi": _fold(node.findtext(f"{META}doi")),
        "links": [],
    }
