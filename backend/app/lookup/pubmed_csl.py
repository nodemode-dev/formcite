TYPES = (
    ("Preprint", "article"),
    ("Newspaper Article", "article-newspaper"),
    ("Dataset", "dataset"),
)


def item_type(types: list[str]) -> str:
    found = {csl_type for name, csl_type in TYPES if name in types}
    return found.pop() if len(found) == 1 else "article-journal"


def to_csl(parsed: dict) -> dict:
    journal = parsed.get("journal") or {}
    ids = parsed.get("ids") or {}
    elocations = journal.get("elocations") or {}
    pmid = parsed.get("pmid") or ids.get("pubmed", "")
    csl = {
        "type": item_type(parsed.get("types") or []),
        "title": parsed.get("title", ""),
        "author": parsed.get("authors") or [],
        "container-title": journal.get("title", ""),
        "container-title-short": journal.get("abbreviation", ""),
        "volume": journal.get("volume", ""),
        "issue": journal.get("issue", ""),
        "page": journal.get("pages") or elocations.get("pii", ""),
        "issued": parsed.get("date") or None,
        "abstract": parsed.get("abstract", ""),
        "language": (parsed.get("languages") or [""])[0],
        "DOI": ids.get("doi") or elocations.get("doi", ""),
        "PMID": pmid,
        "PMCID": ids.get("pmc", ""),
        "source": "PubMed",
    }
    return {k: v for k, v in csl.items() if v not in ("", [], None)}
