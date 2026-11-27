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


MONTHS = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")


def _month(text: str) -> int | None:
    text = text.strip().lower()
    if text.isdigit() and 1 <= int(text) <= 12:
        return int(text)
    return MONTHS.index(text[:3]) + 1 if text[:3] in MONTHS else None


def pub_date(article: ET.Element) -> dict:
    date = article.find("Journal/JournalIssue/PubDate")
    if date is None:
        return {}
    medline = flat(date.find("MedlineDate"))
    if medline:
        return {"raw": medline}
    year = flat(date.find("Year"))
    if not year.isdigit():
        return {}
    parts = [int(year)]
    month = _month(flat(date.find("Month")))
    day = flat(date.find("Day"))
    if month:
        parts.append(month)
        if day.isdigit() and 1 <= int(day) <= 31:
            parts.append(int(day))
    out = {"date-parts": [parts]}
    season = flat(date.find("Season"))
    if season and not month:
        out["season"] = season
    return out


def abstract(article: ET.Element) -> str:
    sections = []
    for part in article.findall("Abstract/AbstractText"):
        text = flat(part)
        if not text:
            continue
        label = (part.get("Label") or "").strip()
        sections.append(f"{label}: {text}" if label else text)
    return "\n\n".join(sections)


def article_ids(entry: ET.Element) -> dict:
    ids = {}
    for found in entry.findall("PubmedData/ArticleIdList/ArticleId"):
        kind = found.get("IdType", "pubmed")
        if kind not in ids and flat(found):
            ids[kind] = flat(found)
    return ids


def article(entry: ET.Element) -> dict:
    citation = entry.find("MedlineCitation")
    body = citation.find("Article") if citation is not None else None
    if body is None:
        raise NetworkError("PubMed's answer held a PubmedArticle without an Article, so FormCite could not read it.")
    return {
        "pmid": flat(citation.find("PMID")),
        "title": flat(body.find("ArticleTitle")),
        "authors": authors(body),
        "journal": journal(body),
        "date": pub_date(body),
        "abstract": abstract(body),
        "languages": [flat(lang) for lang in body.findall("Language") if flat(lang)],
        "types": [flat(t) for t in body.findall("PublicationTypeList/PublicationType") if flat(t)],
        "ids": article_ids(entry),
    }
