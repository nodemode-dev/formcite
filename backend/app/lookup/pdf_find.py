import re

KIND_ORDER = ("doi", "arxiv", "pubmed", "isbn")
DOI_CHARS = r"[-._;()/:A-Za-z0-9<>\[\]]"
DOI_RE = re.compile(r"\b(10\.\d{4,9}/" + DOI_CHARS + r"+)")
DOI_TRAIL = ".,;:"
DOI_OPEN_END = "-./_:"
ARXIV_NEW = r"\d{4}\.\d{4,5}(?:v\d+)?"
ARXIV_OLD = r"[a-z]+(?:-[a-z]+)?(?:\.[A-Z]{2})?/\d{7}(?:v\d+)?"
ARXIV_ARCHIVES = (
    "astro-ph", "cond-mat", "gr-qc", "hep-ex", "hep-lat", "hep-ph", "hep-th", "math-ph", "nlin",
    "nucl-ex", "nucl-th", "physics", "quant-ph", "math", "cs", "q-bio", "q-fin", "stat",
)
ARXIV_PREFIXED = re.compile(r"(?i:arxiv)\s*:\s*(" + ARXIV_NEW + "|" + ARXIV_OLD + r")")
ARXIV_URL = re.compile(r"arxiv\.org/(?:abs|pdf)/(" + ARXIV_NEW + "|" + ARXIV_OLD + r")", re.IGNORECASE)
ARXIV_BARE_OLD = re.compile(r"(?<![\w/.-])((?:" + "|".join(re.escape(a) for a in ARXIV_ARCHIVES) + r")(?:\.[A-Z]{2})?/\d{7})(?:v\d+)?\b")
ISBN_RE = re.compile(r"\bISBN(?:-1[03])?\s*:?\s*([0-9][0-9\- ]{8,15}[0-9Xx])\b")
PMID_RE = re.compile(r"\bPMID\s*:?\s*(\d{1,8})\b")


def _trim_doi(value: str) -> str:
    while value:
        last = value[-1]
        if last in DOI_TRAIL:
            value = value[:-1]
        elif last in ")]>" and value.count({")": "(", "]": "[", ">": "<"}[last]) < value.count(last):
            value = value[:-1]
        else:
            break
    return value


def _rejoin(text: str) -> str:
    lines = text.split("\n")
    out: list[str] = []
    for line in lines:
        if out:
            prev = out[-1].rstrip()
            tail = DOI_RE.search(prev)
            head = re.match(DOI_CHARS + r"+", line.lstrip())
            if (tail and tail.end() == len(prev) and prev[-1] in DOI_OPEN_END and head
                    and " " not in head.group(0)):
                out[-1] = prev + line.lstrip()
                continue
        out.append(line)
    return "\n".join(out)


def find_doi(text: str) -> list[str]:
    seen: list[str] = []
    for match in DOI_RE.finditer(_rejoin(text)):
        value = _trim_doi(match.group(1))
        if "/" in value and value.split("/", 1)[1] and value not in seen:
            seen.append(value)
    return seen


def find_arxiv(text: str) -> list[str]:
    seen: list[str] = []
    for pattern in (ARXIV_PREFIXED, ARXIV_URL, ARXIV_BARE_OLD):
        for match in pattern.finditer(text):
            value = re.sub(r"v\d+$", "", match.group(1))
            if value not in seen:
                seen.append(value)
    return seen


def isbn_ok(digits: str) -> bool:
    if len(digits) == 10:
        if not digits[:9].isdigit() or not (digits[9].isdigit() or digits[9] == "X"):
            return False
        total = sum((10 - i) * (10 if c == "X" else int(c)) for i, c in enumerate(digits))
        return total % 11 == 0
    if len(digits) == 13 and digits.isdigit():
        total = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(digits))
        return total % 10 == 0
    return False


def find_isbn(text: str) -> list[str]:
    seen: list[str] = []
    for match in ISBN_RE.finditer(text):
        digits = re.sub(r"[\s-]", "", match.group(1)).upper()
        if isbn_ok(digits) and digits not in seen:
            seen.append(digits)
    return seen


def find_pmid(text: str) -> list[str]:
    seen: list[str] = []
    for match in PMID_RE.finditer(text):
        value = match.group(1).lstrip("0")
        if value and value not in seen:
            seen.append(value)
    return seen


FINDERS = (("doi", find_doi), ("arxiv", find_arxiv), ("pubmed", find_pmid), ("isbn", find_isbn))


def find_all(text: str, where: str) -> list[dict]:
    return [{"kind": kind, "value": value, "where": where} for kind, finder in FINDERS for value in finder(text)]


def _where_rank(where: str) -> int:
    if where == "metadata":
        return 0
    return 1 if where == "page 1" else 2


def rank(hits: list[dict]) -> list[dict]:
    order = sorted(
        enumerate(hits),
        key=lambda pair: (_where_rank(pair[1]["where"]), KIND_ORDER.index(pair[1]["kind"]), pair[0]),
    )
    out: list[dict] = []
    seen: set[tuple[str, str]] = set()
    for _, hit in order:
        key = (hit["kind"], hit["value"].lower())
        if key not in seen:
            seen.add(key)
            out.append(hit)
    return out
