import re

from app.store.errors import Invalid

from .isbn_digits import check10, check13, to13

KIND = "isbn"
SERVICES: tuple[str, ...] = ()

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
