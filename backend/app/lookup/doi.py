import os
import urllib.parse

from app import net
from app.lookup import doi_crossref, doi_datacite
from app.lookup.doi_clean import clean
from app.lookup.doi_shape import tidy, with_orcids
from app.record.fields import IN_BOOK, SERIAL
from app.record.normalize import normalize, validate
from app.store.errors import NotFound

KIND = "doi"
SERVICES = ("doi-org", "crossref", "crosscite", "datacite")
CSL_ACCEPT = "application/vnd.citationstyles.csl+json"
CONTACT_ENV = "FORMCITE_CONTACT_EMAIL"

net.register(
    "doi-org", "doi.org",
    "Look up a DOI by content negotiation for CSL-JSON; doi.org redirects to the agency that registered it.",
    "https://citation.doi.org/docs.html",
)
net.register(
    "crossref", "api.crossref.org",
    "Metadata of a Crossref DOI: the CSL-JSON doi.org redirects to, and the REST API works route.",
    "https://www.crossref.org/documentation/retrieve-metadata/rest-api/",
)
net.register(
    "crosscite", "data.crosscite.org",
    "CSL-JSON of a DataCite DOI, where doi.org redirects a content negotiation request.",
    "https://citation.doi.org/docs.html",
)
net.register(
    "datacite", "api.datacite.org",
    "Metadata of a DataCite DOI through the DataCite REST API dois route.",
    "https://support.datacite.org/docs/api-get-doi",
)

__all__ = ["KIND", "SERVICES", "clean", "fetch"]


def contact() -> str | None:
    value = os.environ.get(CONTACT_ENV, "").strip()
    if "@" in value and not any(c.isspace() for c in value):
        return value
    return None


def _path(doi: str) -> str:
    return urllib.parse.quote(doi, safe="/")


def _negotiated(doi: str) -> dict:
    answer = net.fetch_json("doi-org", f"https://doi.org/{_path(doi)}", headers={"Accept": CSL_ACCEPT})
    return with_orcids(tidy(answer), answer) if isinstance(answer, dict) else {}


def _crossref(doi: str) -> dict:
    mailto = contact()
    answer = net.fetch_json(
        "crossref", f"https://api.crossref.org/works/{_path(doi)}", params={"mailto": mailto} if mailto else None
    )
    return doi_crossref.to_csl(answer.get("message") if isinstance(answer, dict) else None)


def _datacite(doi: str) -> dict:
    return doi_datacite.to_csl(net.fetch_json("datacite", f"https://api.datacite.org/dois/{_path(doi)}"))
