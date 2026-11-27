from app import net
from app.record.normalize import normalize, validate
from app.store.errors import Invalid, NotFound

from .arxiv_atom import parse
from .arxiv_id import base, clean
from .arxiv_map import to_csl

KIND = "arxiv"
SERVICE = "arxiv"
SERVICES = (SERVICE,)
HOST = "export.arxiv.org"
QUERY_URL = f"https://{HOST}/api/query"
INTERVAL_SECONDS = 3.0

net.register(
    SERVICE,
    HOST,
    "Look up a preprint's title, authors, dates, abstract and categories by its arXiv identifier.",
    "https://info.arxiv.org/help/api/user-manual.html",
    interval=INTERVAL_SECONDS,
)

__all__ = ["KIND", "SERVICES", "clean", "fetch"]


def _pick(entries: list[dict], identifier: str) -> dict:
    wanted = base(identifier)
    for entry in entries:
        if base(entry.get("arxiv_id", "")) == wanted and entry.get("title"):
            return entry
    raise NotFound(f"arXiv has no article with the identifier {identifier}.")


def fetch(value: str) -> dict:
    identifier = clean(value)
    answer = parse(net.fetch_text(SERVICE, QUERY_URL, params={"id_list": identifier, "max_results": "1"}))
    errors = [e for e in answer["entries"] if e["error"]]
    if errors:
        message = errors[0]["summary"] or "no message"
        raise Invalid(f"arXiv refused the identifier {identifier}: {message}.")
    record = normalize(to_csl(_pick(answer["entries"], identifier), identifier))
    validate(record)
    return record
