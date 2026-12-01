import re
from urllib.parse import unquote

from app.store.errors import Invalid

PREFIX = re.compile(r"^\s*(doi|arxiv|isbn|pmid|pubmed)(?:\s*[=:]\s*|\s+)(.+?)\s*$", re.IGNORECASE)
DOI_URL = re.compile(r"^(?:https?://)?(?:dx\.)?doi\.org/(.+)$", re.IGNORECASE)
DOI = re.compile(r"^10\.\d{4,9}/\S+$")
ARXIV_URL = re.compile(r"^(?:https?://)?(?:www\.|export\.)?arxiv\.org/(?:abs|pdf)/(.+?)(?:\.pdf)?/?$", re.IGNORECASE)
ARXIV_NEW = re.compile(r"^\d{4}\.\d{4,5}(?:v\d+)?$")
ARXIV_OLD = re.compile(r"^[a-z][a-z.-]*(?:\.[A-Z]{2})?/\d{7}(?:v\d+)?$", re.IGNORECASE)
PUBMED_URL = re.compile(r"^(?:https?://)?(?:www\.)?(?:pubmed\.ncbi\.nlm\.nih\.gov|ncbi\.nlm\.nih\.gov/pubmed)/(\d{1,8})/?$", re.IGNORECASE)
PMID = re.compile(r"^\d{1,8}$")
ISBN_SHAPE = re.compile(r"^(?:ISBN(?:-1[03])?:?\s*)?([0-9][0-9 -]{8,15}[0-9Xx])$", re.IGNORECASE)
KINDS = {"doi": "doi", "arxiv": "arxiv", "isbn": "isbn", "pmid": "pubmed", "pubmed": "pubmed"}


def _isbn_ok(digits: str) -> bool:
    if len(digits) == 10 and digits[:9].isdigit() and (digits[9].isdigit() or digits[9] in "Xx"):
        total = sum((10 - i) * int(c) for i, c in enumerate(digits[:9]))
        total += 10 if digits[9] in "Xx" else int(digits[9])
        return total % 11 == 0
    if len(digits) == 13 and digits.isdigit():
        return sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(digits)) % 10 == 0
    return False


def _clean(kind: str, value: str) -> str:
    from app import lookup
    module = lookup._load(kind)
    if module is not None:
        return module.clean(value)
    if kind == "doi":
        found = DOI_URL.match(value)
        value = unquote(found.group(1)) if found else value
        if not DOI.match(value):
            raise Invalid(f"{value!r} is not a DOI; a DOI starts with 10. and has a slash, such as 10.1038/nature12373")
        return value
    if kind == "arxiv":
        found = ARXIV_URL.match(value)
        value = found.group(1) if found else re.sub(r"^arxiv:", "", value, flags=re.IGNORECASE)
        if not (ARXIV_NEW.match(value) or ARXIV_OLD.match(value)):
            raise Invalid(f"{value!r} is not an arXiv id, such as 2301.00001 or hep-th/9901001")
        return value
    if kind == "isbn":
        digits = re.sub(r"[\s-]", "", re.sub(r"^ISBN(?:-1[03])?:?", "", value, flags=re.IGNORECASE)).upper()
        if not _isbn_ok(digits):
            raise Invalid(f"{value!r} is not an ISBN; an ISBN has 10 or 13 digits and a check digit that holds")
        return digits
    found = PUBMED_URL.match(value)
    value = found.group(1) if found else value
    if not PMID.match(value):
        raise Invalid(f"{value!r} is not a PubMed ID; a PMID is 1 to 8 digits")
    return value


def guess(text: str) -> tuple[str, str]:
    raw = (text or "").strip()
    if not raw:
        raise Invalid("give an identifier to look up, such as doi=10.1038/nature12373")
    found = PREFIX.match(raw)
    if found:
        kind = KINDS[found.group(1).lower()]
        return kind, _clean(kind, found.group(2))
    pmid = re.match(r"^PMID\s*:?\s*(\d+)$", raw, re.IGNORECASE)
    if pmid:
        return "pubmed", _clean("pubmed", pmid.group(1))
    if DOI_URL.match(raw) or raw.startswith("10."):
        return "doi", _clean("doi", raw)
    if ARXIV_URL.match(raw) or ARXIV_NEW.match(raw) or ARXIV_OLD.match(raw):
        return "arxiv", _clean("arxiv", raw)
    if PUBMED_URL.match(raw):
        return "pubmed", _clean("pubmed", raw)
    if PMID.match(raw):
        raise Invalid(f"{raw} could be a PubMed ID or something else; write pmid={raw} if it is a PubMed ID")
    shape = ISBN_SHAPE.match(raw)
    if shape and _isbn_ok(re.sub(r"[\s-]", "", shape.group(1)).upper()):
        return "isbn", _clean("isbn", raw)
    if shape:
        raise Invalid(f"{raw} looks like a number but is not a valid ISBN (the check digit does not hold); write the kind, such as isbn= or pmid=")
    raise Invalid(f"cannot tell what kind of identifier {raw!r} is; write it as doi=, arxiv=, isbn= or pmid=")
