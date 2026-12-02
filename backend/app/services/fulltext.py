import os
import re
import tempfile
import threading
from pathlib import Path

from app import net
from app.lookup import arxiv
from app.lookup.arxiv_id import base, clean
from app.services import library
from app.store.errors import Invalid, NotFound

MAX_BYTES = 100 * 1024 * 1024
PDF_MIME = "application/pdf"
PDF_MAGIC = b"%PDF-"
ARXIV_DOI = re.compile(r"^10\.48550/arxiv\.(.+)$", re.IGNORECASE)
ARXIV_ADDRESS = re.compile(r"arxiv\.org/(?:abs|pdf)/", re.IGNORECASE)
PDF_HOSTS = ("arxiv.org", "export.arxiv.org")
_LOCKS: dict[str, threading.Lock] = {}
_LOCKS_GUARD = threading.Lock()


def _candidates(item: dict) -> list[str]:
    csl = item.get("csl") or {}
    out = []
    number = str(csl.get("number") or "")
    if number.lower().startswith("arxiv:"):
        out.append(number)
    for url in (csl.get("URL"), item.get("url")):
        if isinstance(url, str) and ARXIV_ADDRESS.search(url):
            out.append(url)
    for doi in (csl.get("DOI"), item.get("doi")):
        found = ARXIV_DOI.match(str(doi or "").strip())
        if found:
            out.append(found.group(1))
    return out


def arxiv_id(item: dict) -> str | None:
    for text in _candidates(item):
        try:
            return clean(text)
        except Invalid:
            continue
    return None


def _has_pdf(item: dict) -> dict | None:
    for found in item.get("attachments") or []:
        if found.get("mime") == PDF_MIME:
            return found
    return None


def _item(item_id: str) -> dict:
    with library.session() as (_, conn):
        return library.detail(conn, item_id)


def links(item: dict) -> dict:
    identifier = arxiv_id(item)
    pdf = _has_pdf(item)
    return {
        "arxiv_id": identifier,
        "arxiv_url": f"{arxiv.ABS_URL}{identifier}" if identifier else None,
        "pdf_attachment_id": pdf["id"] if pdf else None,
        "can_fetch_pdf": bool(identifier) and pdf is None,
    }


def _item_lock(item_id: str) -> threading.Lock:
    with _LOCKS_GUARD:
        return _LOCKS.setdefault(item_id, threading.Lock())


def fetch_pdf(item_id: str) -> dict:
    with _item_lock(item_id):
        return _fetch_pdf(item_id)


def _fetch_pdf(item_id: str) -> dict:
    item = _item(item_id)
    held = _has_pdf(item)
    if held is not None:
        return {"attached": True, "attachment": held, "already": True}
    identifier = arxiv_id(item)
    if identifier is None:
        raise NotFound("this item has no arXiv identifier, so there is no open-access PDF FormCite knows where to find")
    net.check(arxiv.SERVICE)
    name = f"arXiv-{base(identifier).replace('/', '-')}.pdf"
    fd, staged = tempfile.mkstemp(prefix="formcite-pdf-", suffix=".pdf")
    os.close(fd)
    try:
        net.fetch_to_file(arxiv.PDF_SERVICE, f"{arxiv.PDF_URL}{identifier}", staged, limit=MAX_BYTES, want_type=PDF_MIME, hosts=PDF_HOSTS)
        with open(staged, "rb") as handle:
            if handle.read(len(PDF_MAGIC)) != PDF_MAGIC:
                raise net.NetworkError(f"arXiv did not answer with a PDF for {identifier}")
        made = library.attachment_add(item_id, staged, "copy", name)
    finally:
        Path(staged).unlink(missing_ok=True)
    return {"attached": True, "attachment": made, "already": False}


def try_fetch_pdf(item_id: str) -> dict:
    try:
        return fetch_pdf(item_id)
    except (Invalid, NotFound) as exc:
        return {"attached": False, "error": str(exc)}
