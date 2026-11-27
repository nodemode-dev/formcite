import os
import re

from app import net
from app.record.normalize import normalize
from app.store.errors import Invalid, NotFound

from . import pubmed_csl, pubmed_xml

KIND = "pubmed"
SERVICES = ("pubmed",)
HOST = "eutils.ncbi.nlm.nih.gov"
EFETCH = f"https://{HOST}/entrez/eutils/efetch.fcgi"
TOOL = "formcite"
INTERVAL = 0.4
CONTACT_ENV = "FORMCITE_CONTACT_EMAIL"

net.register(
    "pubmed",
    HOST,
    "PubMed records by PubMed ID (NCBI E-utilities EFetch), only when a person or an agent asks",
    "https://www.ncbi.nlm.nih.gov/books/NBK25499/",
    interval=INTERVAL,
)

ADDRESS = re.compile(
    r"^(?:https?://)?(?:www\.)?(?:pubmed\.ncbi\.nlm\.nih\.gov/|ncbi\.nlm\.nih\.gov/pubmed/)(\d+)/?(?:[?#].*)?$",
    re.IGNORECASE,
)
LABELLED = re.compile(r"^pmid\s*:?\s*(\d+)$", re.IGNORECASE)
PMC = re.compile(r"^(?:pmcid\s*:?\s*)?pmc\d+$", re.IGNORECASE)
MAX_DIGITS = 19


def clean(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise Invalid("A PubMed ID is needed, such as 23903748 or PMID: 23903748.")
    text = value.strip()
    if PMC.match(text):
        raise Invalid(
            f"{text} is a PubMed Central id (PMCID), not a PubMed ID. Look the article up by its PMID or its DOI."
        )
    found = ADDRESS.match(text) or LABELLED.match(text)
    digits = found.group(1) if found else text
    if not digits.isdigit() or not digits.isascii():
        raise Invalid(f"{value.strip()!r} is not a PubMed ID: a PubMed ID is a whole number, such as 23903748.")
    digits = digits.lstrip("0")
    if not digits:
        raise Invalid("0 is not a PubMed ID: a PubMed ID is a whole number above zero.")
    if len(digits) > MAX_DIGITS:
        raise Invalid(f"{value.strip()!r} is too long to be a PubMed ID.")
    return digits


def params(pmid: str) -> dict:
    out = {"db": "pubmed", "id": pmid, "retmode": "xml", "tool": TOOL}
    email = os.environ.get(CONTACT_ENV, "").strip()
    if email and "@" in email and not any(c.isspace() for c in email):
        out["email"] = email
    return out


def fetch(value: str) -> dict:
    pmid = clean(value)
    root = pubmed_xml.load(net.fetch_text("pubmed", EFETCH, params=params(pmid)))
    for entry in root.iter("PubmedArticle"):
        parsed = pubmed_xml.article(entry)
        if parsed["pmid"].lstrip("0") == pmid:
            return normalize(pubmed_csl.to_csl(parsed))
    if root.find("PubmedBookArticle") is not None:
        raise Invalid(
            f"PubMed ID {pmid} is a book or book chapter record, and FormCite reads only journal articles from PubMed. "
            "Add it by its ISBN or by hand."
        )
    raise NotFound(f"PubMed has no article with the PubMed ID {pmid}.")
