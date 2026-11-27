import re

from app.store.errors import Invalid

NEW_ID = re.compile(r"^(\d{2})(\d{2})\.(\d{4,5})(v[1-9]\d*)?$")
OLD_ID = re.compile(r"^([a-z]+(?:-[a-z]+)?)(?:\.[a-z-]+)?/(\d{2})(\d{2})(\d{3})(v[1-9]\d*)?$", re.IGNORECASE)
PREFIX = re.compile(r"^arxiv\s*:\s*", re.IGNORECASE)
ADDRESS = re.compile(r"^(?:https?://)?(?:www\.|export\.)?arxiv\.org/(?:abs|pdf)/", re.IGNORECASE)


def _strip(value: str) -> str:
    text = value.strip()
    if ADDRESS.match(text):
        text = ADDRESS.sub("", text)
        text = re.split(r"[?#]", text, maxsplit=1)[0].rstrip("/")
        if text.lower().endswith(".pdf"):
            text = text[:-4]
    return PREFIX.sub("", text).strip()


def _new(found: re.Match) -> str:
    yy, mm, seq, version = found.groups()
    yymm = int(yy + mm)
    if not 1 <= int(mm) <= 12:
        raise Invalid(f"The arXiv identifier {found.string!r} has a month {mm} that does not exist.")
    if yymm < 704:
        raise Invalid(f"The arXiv identifier {found.string!r} is in the new form, which began in April 2007 (0704).")
    if yymm < 1501 and len(seq) != 4:
        raise Invalid(f"The arXiv identifier {found.string!r} needs four digits after the dot before 2015.")
    if yymm >= 1501 and len(seq) != 5:
        raise Invalid(f"The arXiv identifier {found.string!r} needs five digits after the dot from 2015 on.")
    return f"{yy}{mm}.{seq}{version or ''}"


def _old(found: re.Match) -> str:
    archive, yy, mm, seq, version = found.groups()
    if not 1 <= int(mm) <= 12:
        raise Invalid(f"The arXiv identifier {found.string!r} has a month {mm} that does not exist.")
    if not (91 <= int(yy) <= 99 or 0 <= int(yy) <= 7):
        raise Invalid(f"The arXiv identifier {found.string!r} is in the old form, which ran from 1991 to March 2007.")
    return f"{archive.lower()}/{yy}{mm}{seq}{(version or '').lower()}"


def clean(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise Invalid("An arXiv identifier is needed, such as 2301.00001 or hep-th/9901001.")
    text = _strip(value)
    found = NEW_ID.match(text)
    if found:
        return _new(found)
    found = OLD_ID.match(text)
    if found:
        return _old(found)
    raise Invalid(
        f"{value.strip()!r} is not an arXiv identifier: use the form 2301.00001 (with an optional v2) "
        "or the older archive/YYMMNNN, such as hep-th/9901001."
    )


def base(identifier: str) -> str:
    return re.sub(r"v\d+$", "", identifier)
