import re
import unicodedata

from .bibtex_lex import MONTHS, Entry
from .bibtex_names import dump_names, parse_names
from .bibtex_text import read_marks, to_latex, to_unicode

TYPES_IN = {
    "article": "article-journal",
    "book": "book",
    "booklet": "pamphlet",
    "inbook": "chapter",
    "incollection": "chapter",
    "inproceedings": "paper-conference",
    "conference": "paper-conference",
    "proceedings": "book",
    "manual": "report",
    "mastersthesis": "thesis",
    "phdthesis": "thesis",
    "techreport": "report",
    "misc": "document",
    "unpublished": "manuscript",
    "online": "webpage",
    "electronic": "webpage",
    "www": "webpage",
}
TYPES_OUT = {
    "article-journal": "article",
    "article-magazine": "article",
    "article-newspaper": "article",
    "book": "book",
    "pamphlet": "booklet",
    "paper-conference": "inproceedings",
    "report": "techreport",
    "manuscript": "unpublished",
    "webpage": "online",
    "post-weblog": "online",
}
THESIS_GENRE = {"phdthesis": "PhD thesis", "mastersthesis": "Master's thesis"}
TEXT_FIELDS = {
    "title": "title",
    "edition": "edition",
    "series": "collection-title",
    "volume": "volume",
    "chapter": "chapter-number",
    "address": "publisher-place",
    "type": "genre",
    "abstract": "abstract",
    "note": "note",
    "annote": "annote",
    "howpublished": "medium",
    "language": "language",
}
RAW_FIELDS = {"doi": "DOI", "url": "URL", "isbn": "ISBN", "issn": "ISSN"}
NAME_FIELDS = ("author", "editor")
MONTH_NAMES = {name: i + 1 for i, name in enumerate(MONTHS)}
ORDER = (
    "author", "editor", "title", "journal", "booktitle", "chapter", "edition", "series", "volume", "number",
    "pages", "publisher", "school", "institution", "address", "type", "howpublished", "year", "month",
    "doi", "isbn", "issn", "url", "urldate", "language", "keywords", "abstract", "note", "annote",
)


def _raw(value: str) -> str:
    text = re.sub(r"\\([&%$#_{}~])", r"\1", read_marks(value))
    return re.sub(r"\s+", " ", text.replace("{", "").replace("}", "")).strip()


def _month(value: str) -> list[int]:
    text = to_unicode(value).lower()
    words = re.findall(r"[a-z]+", text)
    numbers = [int(n) for n in re.findall(r"\d+", text)]
    month = next((MONTH_NAMES[w[:3]] for w in words if w[:3] in MONTH_NAMES), None)
    if month is None:
        return [numbers[0]] if len(numbers) == 1 and 1 <= numbers[0] <= 12 else []
    day = next((n for n in numbers if 1 <= n <= 31), None)
    return [month, day] if day else [month]


def _issued(fields: dict) -> dict | None:
    year = _raw(fields.get("year", ""))
    if not year:
        return None
    if not year.isdigit():
        return {"raw": year}
    return {"date-parts": [[int(year)] + _month(fields.get("month", ""))]}


def _accessed(value: str) -> dict | None:
    match = re.fullmatch(r"(\d{4})(?:-(\d{1,2})(?:-(\d{1,2}))?)?", _raw(value))
    if not match:
        return {"raw": _raw(value)} if _raw(value) else None
    return {"date-parts": [[int(p) for p in match.groups() if p]]}


def entry_to_csl(entry: Entry) -> dict:
    fields = entry.fields
    csl = {"type": TYPES_IN.get(entry.type, "document"), "citation-key": entry.key}
    for role in NAME_FIELDS:
        if fields.get(role):
            names = parse_names(fields[role])
            if names:
                csl[role] = names
    for bib, var in TEXT_FIELDS.items():
        if fields.get(bib):
            csl[var] = to_unicode(fields[bib])
    for bib, var in RAW_FIELDS.items():
        if fields.get(bib):
            csl[var] = _raw(fields[bib])
    container = fields.get("journal") or fields.get("booktitle")
    if container:
        csl["container-title"] = to_unicode(container)
    publisher = fields.get("publisher") or fields.get("school") or fields.get("institution") or fields.get("organization")
    if publisher:
        csl["publisher"] = to_unicode(publisher)
    if fields.get("number"):
        csl["issue" if csl["type"] == "article-journal" else "number"] = to_unicode(fields["number"])
    if fields.get("pages"):
        csl["page"] = re.sub(r"\s*[-–—]+\s*", "-", to_unicode(fields["pages"]))
    if fields.get("keywords"):
        words = [w.strip() for w in re.split(r"[,;]", to_unicode(fields["keywords"])) if w.strip()]
        csl["keyword"] = ", ".join(words)
    if entry.type in THESIS_GENRE and "genre" not in csl:
        csl["genre"] = THESIS_GENRE[entry.type]
    issued = _issued(fields)
    if issued:
        csl["issued"] = issued
    if fields.get("urldate"):
        accessed = _accessed(fields["urldate"])
        if accessed:
            csl["accessed"] = accessed
    return csl


def _bib_type(csl: dict) -> str:
    kind = csl.get("type") or "document"
    if kind == "chapter":
        return "incollection" if csl.get("container-title") else "inbook"
    if kind == "thesis":
        return "mastersthesis" if "master" in str(csl.get("genre", "")).lower() else "phdthesis"
    return TYPES_OUT.get(kind, "misc")


def _text(value) -> str:
    if isinstance(value, list):
        value = ", ".join(str(v) for v in value)
    return str(value)


def _date_fields(issued) -> dict:
    if not isinstance(issued, dict):
        return {}
    parts = issued.get("date-parts")
    if isinstance(parts, list) and parts and isinstance(parts[0], list) and parts[0]:
        out = {"year": "{" + str(parts[0][0]) + "}"}
        if len(parts[0]) > 1 and str(parts[0][1]).isdigit() and 1 <= int(parts[0][1]) <= 12:
            out["month"] = MONTHS[int(parts[0][1]) - 1]
            if len(parts[0]) > 2 and str(parts[0][2]).isdigit():
                out["month"] += ' # "~' + str(int(parts[0][2])) + '"'
        return out
    raw = issued.get("raw") or issued.get("literal")
    return {"year": "{" + to_latex(str(raw)) + "}"} if raw else {}


def _accessed_field(accessed) -> str | None:
    if not isinstance(accessed, dict):
        return None
    parts = accessed.get("date-parts")
    if isinstance(parts, list) and parts and isinstance(parts[0], list) and parts[0]:
        numbers: list[int] = []
        for part in parts[0]:
            try:
                numbers.append(int(part))
            except (TypeError, ValueError, OverflowError):
                break
        if numbers:
            return "-".join(f"{n:04d}" if i == 0 else f"{n:02d}" for i, n in enumerate(numbers))
    raw = accessed.get("raw")
    return str(raw) if raw else None


def csl_to_fields(csl: dict) -> tuple[str, dict]:
    bib_type = _bib_type(csl)
    out: dict[str, str] = {}
    for role in NAME_FIELDS:
        if isinstance(csl.get(role), list) and csl[role]:
            out[role] = "{" + dump_names(csl[role]) + "}"
    for bib, var in TEXT_FIELDS.items():
        if csl.get(var) not in (None, ""):
            out[bib] = "{" + to_latex(_text(csl[var])) + "}"
    for bib, var in RAW_FIELDS.items():
        if csl.get(var):
            out[bib] = "{" + _text(csl[var]) + "}"
    if csl.get("container-title"):
        out["journal" if bib_type == "article" else "booktitle"] = "{" + to_latex(_text(csl["container-title"])) + "}"
    if csl.get("publisher"):
        target = {"phdthesis": "school", "mastersthesis": "school", "techreport": "institution"}.get(bib_type, "publisher")
        out[target] = "{" + to_latex(_text(csl["publisher"])) + "}"
    number = csl.get("issue") if bib_type == "article" else csl.get("number")
    if number not in (None, ""):
        out["number"] = "{" + to_latex(_text(number)) + "}"
    if csl.get("page"):
        out["pages"] = "{" + re.sub(r"\s*[-–]\s*", "--", _text(csl["page"])) + "}"
    if csl.get("keyword"):
        out["keywords"] = "{" + to_latex(_text(csl["keyword"])) + "}"
    out.update(_date_fields(csl.get("issued")))
    accessed = _accessed_field(csl.get("accessed"))
    if accessed:
        out["urldate"] = "{" + accessed + "}"
    return bib_type, {k: out[k] for k in ORDER if k in out}


def _ascii_word(text: str) -> str:
    text = text.replace("ß", "ss").replace("æ", "ae").replace("ø", "o").replace("ł", "l")
    folded = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]", "", folded.lower())


def base_key(csl: dict) -> str:
    names = csl.get("author") or csl.get("editor") or []
    family = ""
    if isinstance(names, list) and names and isinstance(names[0], dict):
        first = names[0]
        family = first.get("family") or (first.get("literal") or "").split(" ")[0] or first.get("given") or ""
    year = ""
    issued = csl.get("issued")
    if isinstance(issued, dict):
        parts = issued.get("date-parts")
        if isinstance(parts, list) and parts and isinstance(parts[0], list) and parts[0]:
            year = str(parts[0][0])
        else:
            year = re.sub(r"\D", "", str(issued.get("raw") or issued.get("literal") or ""))[:4]
    words = [_ascii_word(w) for w in str(csl.get("title") or "").split()]
    word = next((w for w in words if w), "")
    return (_ascii_word(family) + year + word) or "item"
