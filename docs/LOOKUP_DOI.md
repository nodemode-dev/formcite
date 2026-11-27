# Lookup by DOI

`backend/app/lookup/doi.py` turns a DOI into one CSL-JSON record. It runs only when a person or an agent asks for that DOI; nothing is fetched in the background. Every connection goes through `app.net` (see the net layer), which checks the network switch, the per-service switch and `FORMCITE_OFFLINE=1` before it opens anything, and logs each call.

Files: `doi.py` (services, routes, `fetch`), `doi_clean.py` (`clean`), `doi_shape.py` (shared shaping), `doi_crossref.py` and `doi_datacite.py` (the two mapping tables).

## Sources read

Fetched on 2026-11-27:

- DOI content negotiation, `https://citation.doi.org/docs.html` (the crosscite address `citation.crosscite.org/docs.html` now redirects there): the `Accept: application/vnd.citationstyles.csl+json` header, CSL-JSON supported by Crossref, DataCite and mEDRA, "Requests for a data type redirect to a registration agency's metadata service", 404 when the DOI does not exist, 406 when no requested type can be served, 204 when there is no metadata.
- DOI syntax: the IANA URN namespace registration for DOI (`https://www.iana.org/assignments/urn-namespaces/urn-formal/doi`), which follows ISO 26324 and the DOI Handbook: a prefix, a slash, a suffix; the prefix starts with the directory indicator `10`; characters outside printable ASCII or reserved in URIs are percent-encoded; `dx.doi.org` still works but `https://doi.org/` is recommended. The DOI Handbook section "General Characteristics of the DOI Syntax": a DOI name is case-insensitive and may hold any printable Unicode. The doi.org Handbook pages themselves refused the fetch, so these two came through the registration and a library mirror of the Handbook.
- Crossref REST API: "Access and authentication" (`https://www.crossref.org/documentation/retrieve-metadata/rest-api/access-and-authentication/`): public pool without identification, polite pool with an email in the `mailto` parameter, limits 5 requests and 1 at a time (public), 10 and 3 (polite), 429 when exceeded. "Tips for using the Crossref REST API": cache, avoid repeated identical requests. The Work object fields (`https://github.com/CrossRef/rest-api-doc/blob/master/api_format.md`). The type list from `https://api.crossref.org/types` (30 types).
- DataCite REST API: "Retrieve a single DOI" (`https://support.datacite.org/docs/api-get-doi`): `GET https://api.datacite.org/dois/{id}` and the shape of `data.attributes`. The DataCite Metadata Schema 4.6 appendix of `resourceTypeGeneral` values (32 values).

## Cleaning

`clean(value)` never touches the network. It accepts a bare DOI, `doi:` or `urn:doi:`, any `doi.org`, `dx.doi.org` or `www.doi.org` address with or without `https://`, percent-encoding, and surrounding quotes, brackets and sentence punctuation. A closing bracket at the end is kept when the DOI opened it. The result is lowercased and must read `10.`, a registrant code, `/`, a non-empty suffix without spaces. Anything else is `Invalid` with the sentence: "... is not a DOI: a DOI starts with 10., then the registrant code, a slash and a suffix, such as 10.1038/nature12373."

## Routes

| order | service | first address | when |
| --- | --- | --- | --- |
| 1 | `doi-org` | `https://doi.org/{doi}` with `Accept: application/vnd.citationstyles.csl+json` | always |
| 2 | `crossref` | `https://api.crossref.org/works/{doi}` | route 1 failed, or its record lacks a field `missing` names |
| 3 | `datacite` | `https://api.datacite.org/dois/{doi}` | route 2 answered 404 |

One real call on 2026-11-27 showed where route 1 lands: doi.org answered with a 302 to `https://api.crossref.org/v1/works/{doi}/transform` for a Crossref DOI and to `https://data.crosscite.org/{doi}` for a DataCite DOI. Both hosts are registered (`crossref` and `crosscite`), since the net layer follows a redirect only to a declared host. Other agencies (mEDRA and the rest) redirect elsewhere; those hosts are not declared, so for their DOIs route 1 stops at the redirect and routes 2 and 3 answer 404.

`missing` asks for `type`, `title`, `issued`, an author or editor, and `container-title` for the serial and in-book types of `docs/RECORD.md`.

Outcomes: doi.org 404 is final, `NotFound` ("No DOI registration agency knows the DOI ..."), and no agency is asked. Both agencies 404 after a failed route 1 is `NotFound`. A switch that is off, or `FORMCITE_OFFLINE=1`, is `NetworkOff` before any connection. Any other failure is `NetworkError`.

Merging: the record of the earlier route wins; a later route only adds fields the earlier one lacks. Then `DOI` is set to the cleaned DOI, the record goes through `normalize` and `validate`, and it is returned. `URL` is present only when a source sent one. No field is made up.

## Shaping, every route

Only the fields of `docs/RECORD.md` and `type` are kept. Names keep `family`, `given`, `literal`, the particles and `suffix`. An ORCID is moved to `note`, one line per person: `ORCID Given Family: https://orcid.org/0000-0000-0000-0000`. ISSN, ISBN and keyword lists become text joined with ", ". Any other list of strings keeps its first entry. A `license` list of objects becomes its URLs joined with ", "; any other object in a text field is dropped. A date keeps its first group; a date without a year is dropped. The abstract loses JATS markup: `jats:title` blocks go, paragraphs become line breaks, other tags go, entities are decoded.

## Crossref works to CSL

| Crossref | CSL |
| --- | --- |
| `title[0]` | `title` |
| `author`, `editor` (`family`, `given`, `suffix`, or `name` as `literal`; `ORCID`) | `author`, `editor` (ORCID to `note`) |
| `container-title[0]` | `container-title` |
| `short-container-title[0]` | `container-title-short` |
| `volume`, `issue`, `page` | same |
| first with a year of `published`, `issued`, `published-print`, `published-online` | `issued` |
| `publisher`, `publisher-location` | `publisher`, `publisher-place` |
| `ISSN`, `ISBN` | `ISSN`, `ISBN` |
| `abstract` (JATS) | `abstract` (plain) |
| `article-number` | `number` |
| `URL`, `language` | same |

| Crossref type | CSL type |
| --- | --- |
| `journal-article` | `article-journal` |
| `journal`, `journal-issue`, `journal-volume` | `periodical` |
| `book`, `monograph`, `edited-book`, `reference-book`, `book-set`, `book-series`, `proceedings`, `proceedings-series` | `book` |
| `book-chapter`, `book-section`, `book-part`, `book-track` | `chapter` |
| `reference-entry` | `entry` |
| `proceedings-article` | `paper-conference` |
| `report`, `report-component`, `report-series` | `report` |
| `standard` | `standard` |
| `dissertation` | `thesis` |
| `dataset`, `database` | `dataset` |
| `posted-content` | `article` |
| `peer-review` | `review` |
| `component`, `grant`, `other` | `document` |
| any type not listed | no `type` |

## DataCite dois to CSL

| DataCite `data.attributes` | CSL |
| --- | --- |
| `titles`: the one without `titleType`, else the first | `title` |
| `creators`: `familyName`, `givenName`; `Organizational` or no parts uses `name` | `author` (`literal` for organisations) |
| `creators[].nameIdentifiers` with scheme ORCID | `note` |
| `publisher.name` (or a plain string) | `publisher` |
| `dates` entry of type `Issued`, else `publicationYear` | `issued` |
| `descriptions` entry of type `Abstract` | `abstract` |
| `url` | `URL` |
| `language` | `language` |
| `container.title`, `volume`, `issue`, `firstPage`-`lastPage` | `container-title`, `volume`, `issue`, `page` |

| `resourceTypeGeneral` | CSL type |
| --- | --- |
| `JournalArticle`, `DataPaper` | `article-journal` |
| `Book`, `ConferenceProceeding` | `book` |
| `BookChapter` | `chapter` |
| `Collection` | `collection` |
| `ConferencePaper` | `paper-conference` |
| `Dataset` | `dataset` |
| `Dissertation` | `thesis` |
| `Event` | `event` |
| `Image` | `graphic` |
| `Audiovisual` | `motion_picture` |
| `Sound` | `song` |
| `InteractiveResource` | `webpage` |
| `Journal` | `periodical` |
| `PeerReview` | `review` |
| `Preprint` | `article` |
| `Report` | `report` |
| `Software`, `ComputationalNotebook`, `Workflow` | `software` |
| `Standard` | `standard` |
| `Award`, `Instrument`, `Model`, `OutputManagementPlan`, `PhysicalObject`, `Project`, `Service`, `StudyRegistration`, `Text`, `Other` | `document`, or DataCite's own `types.citeproc` when that is a CSL type |

## What leaves the machine

Per lookup, only after a person or an agent asked for it:

- To `doi.org`, and on its redirect to `api.crossref.org` or `data.crosscite.org`: the DOI in the path, the `Accept` header above, `Accept-Encoding: gzip`, and the net layer's `User-Agent` naming FormCite, its version and its project address.
- To `api.crossref.org/works` (route 2 only): the DOI in the path, the same headers, and `mailto=ADDRESS` only when `FORMCITE_CONTACT_EMAIL` is set to an address with an `@` and no spaces. Crossref asks for this to place calls in its polite pool. Nothing personal is sent by default; the net layer offers no contact setting, so the environment variable is the only way to set it.
- To `api.datacite.org/dois` (route 3 only): the DOI in the path and the same headers.

No cookie, token, library content or file name is sent. Each call is written to the net layer's call log.

## Limits

- The per-service switch is checked for the service a call starts with: a redirect from `doi-org` reaches `api.crossref.org` or `data.crosscite.org` even when the `crossref` or `crosscite` switch is off. Turning off `doi-org` skips route 1.
- DOIs of agencies other than Crossref and DataCite are found only when their doi.org redirect lands on a declared host, which today none does.
- When route 1 is incomplete for a DataCite DOI, route 2 (Crossref) is asked first and answers 404 before DataCite is asked: one extra call.
- A date range keeps only its start. The DataCite `version`, related identifiers and funding are not mapped.
- Answers are not cached; asking twice calls twice.

## Checked on 2026-11-27

Six real lookups' worth of calls were spent: two header-only requests to doi.org to see the redirects, then four lookups (a Nature article, a Springer chapter, a Zenodo record, a DOI that does not exist). The Zenodo record came back as a `software` item with its authors from route 1 alone; the missing DOI was `NotFound` after one call to doi.org; offline failed with `NetworkOff` and no call logged; a malformed DOI was `Invalid` with no call. The article and the chapter first failed `validate` on Crossref's `license` objects; the fix was checked offline with a record of the same shape, not with another real call.
