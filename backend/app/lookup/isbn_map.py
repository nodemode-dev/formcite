import re

KEYWORD_CAP = 10
MONTHS = {m: n for n, names in enumerate((
    ("jan", "january"), ("feb", "february"), ("mar", "march"), ("apr", "april"), ("may",), ("jun", "june"),
    ("jul", "july"), ("aug", "august"), ("sep", "sept", "september"), ("oct", "october"), ("nov", "november"),
    ("dec", "december"),
), 1) for m in names}
MONTH_DAY_YEAR = re.compile(r"^([A-Za-z]+)\.?\s+(\d{1,2}),?\s+(\d{4})$")
DAY_MONTH_YEAR = re.compile(r"^(\d{1,2})\s+([A-Za-z]+)\.?,?\s+(\d{4})$")
MONTH_YEAR = re.compile(r"^([A-Za-z]+)\.?,?\s+(\d{4})$")


def _names(entries) -> list[str]:
    if not isinstance(entries, list):
        return []
    return [e["name"].strip() for e in entries if isinstance(e, dict) and isinstance(e.get("name"), str) and e["name"].strip()]


def _person(name: str) -> dict:
    if "," in name:
        family, given = name.split(",", 1)
        return {"family": family.strip(), "given": given.strip()}
    parts = name.rsplit(" ", 1)
    if len(parts) == 1:
        return {"literal": name}
    return {"family": parts[1], "given": parts[0]}


def _date(text: str):
    text = text.strip()
    found = MONTH_DAY_YEAR.match(text)
    if found and found.group(1).lower() in MONTHS:
        return {"date-parts": [[int(found.group(3)), MONTHS[found.group(1).lower()], int(found.group(2))]]}
    found = DAY_MONTH_YEAR.match(text)
    if found and found.group(2).lower() in MONTHS:
        return {"date-parts": [[int(found.group(3)), MONTHS[found.group(2).lower()], int(found.group(1))]]}
    found = MONTH_YEAR.match(text)
    if found and found.group(1).lower() in MONTHS:
        return {"date-parts": [[int(found.group(2)), MONTHS[found.group(1).lower()]]]}
    return text


def to_csl(book: dict, isbn13: str) -> dict:
    title = (book.get("title") or "").strip()
    subtitle = (book.get("subtitle") or "").strip()
    csl = {"type": "book", "title": f"{title}: {subtitle}" if title and subtitle else title, "ISBN": isbn13}
    if title and subtitle:
        csl["title-short"] = title
    authors = _names(book.get("authors"))
    if authors:
        csl["author"] = [_person(a) for a in authors]
    publishers = _names(book.get("publishers"))
    if publishers:
        csl["publisher"] = "; ".join(publishers)
    places = _names(book.get("publish_places"))
    if places:
        csl["publisher-place"] = "; ".join(places)
    if isinstance(book.get("publish_date"), str) and book["publish_date"].strip():
        csl["issued"] = _date(book["publish_date"])
    pages = book.get("number_of_pages")
    if isinstance(pages, int) and not isinstance(pages, bool) and pages > 0:
        csl["number-of-pages"] = str(pages)
    subjects = _names(book.get("subjects"))[:KEYWORD_CAP]
    if subjects:
        csl["keyword"] = "; ".join(subjects)
    csl["source"] = "Open Library"
    return csl
