import importlib
import logging
from pathlib import Path

from app.lookup import pdf_find
from app.store.errors import Invalid

MAX_BYTES = 100 * 1024 * 1024
FIRST_PAGES = 5
SAMPLE_CHARS = 400
HEADER_WINDOW = 1024
INFO_KEYS = ("/Title", "/Subject", "/Keywords", "/doi", "/DOI", "/WPS-ARTICLEDOI", "/prism:doi")

logging.getLogger("pypdf").setLevel(logging.CRITICAL)


def _check_file(path: str) -> Path:
    file = Path(path).expanduser()
    if not file.is_file():
        raise Invalid(f"no file at {str(file)!r}")
    size = file.stat().st_size
    if size > MAX_BYTES:
        raise Invalid(f"the file {file.name} is larger than {MAX_BYTES // (1024 * 1024)} MB")
    with open(file, "rb") as handle:
        if b"%PDF-" not in handle.read(HEADER_WINDOW):
            raise Invalid(f"the file {file.name} is not a PDF")
    return file


def _open(file: Path):
    from pypdf import PdfReader
    try:
        reader = PdfReader(str(file), strict=False)
        if reader.is_encrypted and not reader.decrypt(""):
            raise Invalid(f"the file {file.name} is encrypted and cannot be read")
        len(reader.pages)
    except Invalid:
        raise
    except Exception as exc:
        raise Invalid(f"the file {file.name} could not be read as a PDF") from exc
    return reader


def _info_text(reader) -> str:
    try:
        info = reader.metadata or {}
    except Exception:
        return ""
    parts = []
    for key in INFO_KEYS:
        try:
            value = info.get(key)
        except Exception:
            continue
        if value:
            parts.append(str(value))
    return "\n".join(parts)


def _xmp_text(reader) -> str:
    try:
        stream = reader.trailer["/Root"].get("/Metadata")
        if stream is None:
            return ""
        return stream.get_object().get_data().decode("utf-8", "replace")
    except Exception:
        return ""


def _page_numbers(count: int) -> list[int]:
    numbers = list(range(min(FIRST_PAGES, count)))
    if count > FIRST_PAGES:
        numbers.append(count - 1)
    return numbers


def _page_text(reader, index: int) -> str:
    try:
        return reader.pages[index].extract_text() or ""
    except Exception:
        return ""


def _checked(hit: dict) -> dict | None:
    try:
        lookup = importlib.import_module("app.lookup")
        module = lookup.get(hit["kind"])
    except Exception:
        return {**hit, "checked": False}
    try:
        return {**hit, "value": module.clean(hit["value"]), "checked": True}
    except Invalid:
        return None
    except Exception:
        return {**hit, "checked": False}


def identify(path: str) -> dict:
    file = _check_file(path)
    reader = _open(file)
    count = len(reader.pages)
    hits = pdf_find.find_all(_info_text(reader) + "\n" + _xmp_text(reader), "metadata")
    text_pages: list[int] = []
    sample = ""
    for index in _page_numbers(count):
        text = _page_text(reader, index)
        if not text.strip():
            continue
        text_pages.append(index + 1)
        if not sample:
            sample = " ".join(text.split())[:SAMPLE_CHARS]
        hits.extend(pdf_find.find_all(text, f"page {index + 1}"))
    identifiers = [found for hit in pdf_find.rank(hits) if (found := _checked(hit)) is not None]
    return {
        "file": str(file),
        "pages": count,
        "identifiers": identifiers,
        "text_pages": text_pages,
        "text_sample": sample,
    }
