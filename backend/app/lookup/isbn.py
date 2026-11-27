import re

from app import net
from app.record.normalize import normalize, validate
from app.store.errors import Invalid, NotFound

from .isbn_digits import check10, check13, to10, to13
from .isbn_map import to_csl

KIND = "isbn"
SERVICE = "openlibrary"
SERVICES: tuple[str, ...] = (SERVICE,)
BOOKS_URL = "https://openlibrary.org/api/books"

net.register(
    SERVICE,
    "openlibrary.org",
    "Book records by ISBN, through the Open Library Books API, only when a person or an agent asks for that ISBN.",
    "https://openlibrary.org/dev/docs/api/books",
    interval=1.0,
)

PREFIX = re.compile(r"^\s*ISBN(?:-1[03])?\s*:?\s*", re.IGNORECASE)
SEPARATORS = re.compile(r"[\s\-‐‑‒–]+")


def clean(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise Invalid("an ISBN is needed, such as 978-0-306-40615-7")
    raw = value.strip()
    digits = SEPARATORS.sub("", PREFIX.sub("", raw)).upper()
    if re.fullmatch(r"\d{9}[\dX]", digits):
        expected = check10(digits[:9])
        if digits[9] != expected:
            raise Invalid(f"{raw!r} is not a valid ISBN-10: its check digit is {digits[9]}, but the first nine digits need {expected}")
        return to13(digits)
    if re.fullmatch(r"\d{13}", digits):
        if digits[:3] not in ("978", "979"):
            raise Invalid(f"{raw!r} is not an ISBN: an ISBN-13 starts with 978 or 979")
        expected = check13(digits[:12])
        if digits[12] != expected:
            raise Invalid(f"{raw!r} is not a valid ISBN-13: its check digit is {digits[12]}, but the first twelve digits need {expected}")
        return digits
    raise Invalid(f"{raw!r} is not an ISBN: an ISBN has 10 digits (the last may be X) or 13 digits, with or without hyphens")


def fetch(value: str) -> dict:
    isbn13 = clean(value)
    keys = [f"ISBN:{isbn13}"]
    isbn10 = to10(isbn13)
    if isbn10:
        keys.append(f"ISBN:{isbn10}")
    answer = net.fetch_json(SERVICE, BOOKS_URL, params={"bibkeys": ",".join(keys), "jscmd": "data", "format": "json"})
    book = next((answer[k] for k in keys if isinstance(answer, dict) and isinstance(answer.get(k), dict)), None)
    if book is None:
        raise NotFound(f"Open Library has no book with ISBN {isbn13}")
    csl = normalize(to_csl(book, isbn13))
    validate(csl)
    return csl
