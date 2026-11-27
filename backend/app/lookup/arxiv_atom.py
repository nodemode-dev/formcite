import re
import xml.etree.ElementTree as ET

from app.store.errors import Invalid

ATOM = "{http://www.w3.org/2005/Atom}"
ARXIV = "{http://arxiv.org/schemas/atom}"
ERROR_ID = "arxiv.org/api/errors"
MAX_BYTES = 2_000_000
FORBIDDEN = re.compile(r"<!(?:DOCTYPE|ENTITY)", re.IGNORECASE)


def _fold(text: str | None) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _text(node: ET.Element, tag: str) -> str:
    return _fold(node.findtext(tag))


def _root(xml_text: str) -> ET.Element:
    if len(xml_text.encode("utf-8", errors="replace")) > MAX_BYTES:
        raise Invalid("arXiv answered with more than 2 MB, which is far more than one record; FormCite did not read it.")
    if FORBIDDEN.search(xml_text):
        raise Invalid("arXiv's answer declared a document type or entities, which FormCite does not read.")
    try:
        return ET.fromstring(xml_text, parser=ET.XMLParser())
    except ET.ParseError as exc:
        raise Invalid(f"arXiv's answer was not XML FormCite could read: {exc}.") from None


def _entry(node: ET.Element) -> dict:
    entry_id = _text(node, f"{ATOM}id")
    primary = node.find(f"{ARXIV}primary_category")
    return {
        "id": entry_id,
        "arxiv_id": entry_id.split("/abs/", 1)[1] if "/abs/" in entry_id else "",
        "error": ERROR_ID in entry_id,
        "title": _text(node, f"{ATOM}title"),
        "summary": _text(node, f"{ATOM}summary"),
        "authors": [
            {
                "name": _text(author, f"{ATOM}name"),
                "affiliations": [_fold(a.text) for a in author.findall(f"{ARXIV}affiliation") if _fold(a.text)],
            }
            for author in node.findall(f"{ATOM}author")
            if _text(author, f"{ATOM}name")
        ],
        "published": _text(node, f"{ATOM}published"),
        "updated": _text(node, f"{ATOM}updated"),
        "primary_category": primary.get("term", "") if primary is not None else "",
        "categories": [c.get("term", "") for c in node.findall(f"{ATOM}category") if c.get("term")],
        "journal_ref": _text(node, f"{ARXIV}journal_ref"),
        "comment": _text(node, f"{ARXIV}comment"),
        "doi": _text(node, f"{ARXIV}doi"),
        "links": [
            {"href": link.get("href", ""), "rel": link.get("rel", ""), "title": link.get("title", ""), "type": link.get("type", "")}
            for link in node.findall(f"{ATOM}link")
            if link.get("href")
        ],
    }


def parse(xml_text: str) -> dict:
    root = _root(xml_text)
    if root.tag != f"{ATOM}feed":
        raise Invalid("arXiv's answer was not an Atom feed.")
    total = _text(root, "{http://a9.com/-/spec/opensearch/1.1/}totalResults")
    return {
        "total": int(total) if total.isdigit() else None,
        "entries": [_entry(node) for node in root.findall(f"{ATOM}entry")],
    }
