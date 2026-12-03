from app import net
from app.record.normalize import normalize, validate
from app.store.errors import Invalid, NotFound

from . import arxiv_oai
from .arxiv_atom import parse
from .arxiv_id import base, clean
from .arxiv_map import to_csl

KIND = "arxiv"
SERVICE = "arxiv"
OAI_SERVICE = "arxiv-oai"
PDF_SERVICE = "arxiv-pdf"
SERVICES = (SERVICE, OAI_SERVICE, PDF_SERVICE)
HOST = "export.arxiv.org"
OAI_HOST = "oaipmh.arxiv.org"
PDF_HOST = "arxiv.org"
QUERY_URL = f"https://{HOST}/api/query"
OAI_URL = f"https://{OAI_HOST}/oai"
PDF_URL = f"https://{PDF_HOST}/pdf/"
ABS_URL = f"https://{PDF_HOST}/abs/"
INTERVAL_SECONDS = 3.0
PACE_GROUP = "arxiv.org"
BATCH_MOST = 50

net.register(
    SERVICE,
    HOST,
    "Look up a preprint's title, authors, dates, abstract and categories by its arXiv identifier.",
    "https://info.arxiv.org/help/api/user-manual.html",
    interval=INTERVAL_SECONDS,
    group=PACE_GROUP,
)
net.register(
    OAI_SERVICE,
    OAI_HOST,
    "Look up the same preprint record from arXiv's OAI-PMH service when arXiv's search API refuses or is busy.",
    "https://info.arxiv.org/help/oa/index.html",
    interval=INTERVAL_SECONDS,
    group=PACE_GROUP,
)
net.register(
    PDF_SERVICE,
    PDF_HOST,
    "Download a preprint's open-access PDF from arXiv to attach it to the item, only while the arxiv service is also on.",
    "https://info.arxiv.org/help/bulk_data.html",
    interval=INTERVAL_SECONDS,
    group=PACE_GROUP,
)

__all__ = ["KIND", "SERVICES", "clean", "fetch"]


def _pick(entries: list[dict], identifier: str) -> dict:
    wanted = base(identifier)
    for entry in entries:
        if base(entry.get("arxiv_id", "")) == wanted and entry.get("title"):
            return entry
    raise NotFound(f"arXiv has no article with the identifier {identifier}.")


def _from_oai(identifier: str, first: Exception) -> dict:
    try:
        text = net.fetch_text(OAI_SERVICE, OAI_URL, params={"verb": "GetRecord", "identifier": f"oai:arXiv.org:{base(identifier)}", "metadataPrefix": "arXiv"})
    except net.NetworkOff:
        raise first from None
    except net.NetworkError as exc:
        raise net.NetworkError(f"{first} The OAI service did not answer either: {exc}") from None
    return arxiv_oai.parse(text, identifier)


def _from_api(identifier: str) -> dict:
    answer = parse(net.fetch_text(SERVICE, QUERY_URL, params={"id_list": identifier, "max_results": "1"}))
    errors = [e for e in answer["entries"] if e["error"]]
    if errors:
        message = errors[0]["summary"] or "no message"
        raise Invalid(f"arXiv refused the identifier {identifier}: {message}.")
    return _pick(answer["entries"], identifier)


def fetch(value: str) -> dict:
    identifier = clean(value)
    try:
        entry = _from_api(identifier)
    except net.NetworkError as exc:
        entry = _from_oai(identifier, exc)
    record = normalize(to_csl(entry, identifier))
    validate(record)
    return record


def fetch_many(values: list[str]) -> dict[str, dict]:
    wanted: list[str] = []
    for value in values:
        try:
            identifier = clean(value)
        except Invalid:
            continue
        if identifier not in wanted:
            wanted.append(identifier)
    found: dict[str, dict] = {}
    for start in range(0, len(wanted), BATCH_MOST):
        chunk = wanted[start:start + BATCH_MOST]
        try:
            answer = parse(net.fetch_text(SERVICE, QUERY_URL, params={"id_list": ",".join(chunk), "max_results": str(len(chunk))}, timeout=20.0))
        except (net.NetworkError, Invalid):
            continue
        for identifier in chunk:
            try:
                record = normalize(to_csl(_pick(answer["entries"], identifier), identifier))
                validate(record)
            except (Invalid, NotFound):
                continue
            found[identifier] = record
    return found
