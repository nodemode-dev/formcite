import re

from app.store.errors import Invalid

KIND = "pubmed"
SERVICES = ("pubmed",)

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
