# Lookup by PubMed ID

`backend/app/lookup/pubmed.py` turns a PubMed ID into one CSL-JSON record. It is called only when a person or an agent asks for that ID; nothing is fetched in the background. Helpers: `pubmed_xml.py` (guarded XML reading) and `pubmed_csl.py` (the mapping).

## Sources

Every fact about the service below comes from these pages, read on 2026-11-27:

- NCBI, Entrez Programming Utilities Help (NCBI Bookshelf), "A General Introduction to the E-utilities": https://www.ncbi.nlm.nih.gov/books/NBK25497/ · the base address `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/`, the limit of three requests a second without an API key, and the `tool` and `email` parameters.
- NCBI, Entrez Programming Utilities Help, "The E-utilities In-Depth: Parameters, Syntax and More": https://www.ncbi.nlm.nih.gov/books/NBK25499/ · `efetch.fcgi`, `db`, `id`, `retmode`, and the example `efetch.fcgi?db=pubmed&id=...&retmode=xml`.
- National Library of Medicine, PubMed DTD element documentation (2019 DTD): https://dtd.nlm.nih.gov/ncbi/pubmed/doc/out/190101/index.html, element pages `el-ArticleTitle`, `el-Author`, `el-CollectiveName`, `el-PubDate`, `el-Month`, `el-MedlineDate`, `el-AbstractText`, `el-ELocationID`, `el-ArticleId` and `el-PubmedBookArticle`.

The NLM page "MEDLINE/PubMed XML Element Descriptions and their Attributes" (`nlm.nih.gov/bsd/licensee/elements_descriptions.html`) now says it is no longer maintained and points to an archived copy that could not be read, so the DTD element pages above were used in its place.

## What it accepts

`clean(value)` takes `23903748`, `PMID: 23903748`, `pmid23903748`, `https://pubmed.ncbi.nlm.nih.gov/23903748/` and the older `ncbi.nlm.nih.gov/pubmed/23903748` address. The canonical form is the digits without leading zeros. Anything else is refused with a plain sentence and no call. A PMCID such as `PMC4221854` is refused with a sentence saying it is a PubMed Central id, not a PubMed ID: the EFetch documentation offers no one-call conversion, so none was added.

## The call

One GET to `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi` with `db=pubmed`, `id=<PMID>`, `retmode=xml` and `tool=formcite`, through `app.net` (service name `pubmed`). No API key is used or asked for. Without a key NCBI allows no more than three requests a second, so the service is registered with an interval of 0.4 seconds between calls.

## What leaves the machine

The PubMed ID, the fixed parameters above, FormCite's `User-Agent`, and, only if a person has set a contact address (`./formcite cli network contact`, or the environment variable `FORMCITE_CONTACT_EMAIL`; see `NETWORK.md`), that address as `email`. NCBI asks that `email` be the software developer's address, not an end user's, and that `tool` and `email` be registered with NCBI. FormCite has not registered `formcite` with NCBI. The call is written to the net layer's call log; `FORMCITE_OFFLINE=1` or the `pubmed` switch stops it before any connection.

## Mapping to CSL-JSON

| PubMed XML | CSL-JSON |
| --- | --- |
| `PublicationTypeList` | `type`: `article-journal`, unless exactly one of `Preprint` (`article`), `Newspaper Article` (`article-newspaper`), `Dataset` (`dataset`) is present |
| `ArticleTitle` (inline `b`, `i`, `sup`, `sub`, `u`, `mml:math` flattened to text) | `title` |
| `AuthorList/Author`: `LastName`, `ForeName` (else `Initials`), `Suffix` | `author` `{family, given, suffix}` in order |
| `Author/CollectiveName` | `author` `{literal}` |
| `Author` or `ELocationID` with `ValidYN="N"` | left out |
| `Journal/Title`, `Journal/ISOAbbreviation` | `container-title`, `container-title-short` |
| `JournalIssue/Volume`, `Issue` | `volume`, `issue` |
| `Pagination/MedlinePgn` (as given, such as `54-8`), else `ELocationID EIdType="pii"` | `page` |
| `JournalIssue/PubDate`: `Year`, `Month` (number or three-letter name), `Day` | `issued` date-parts |
| `PubDate/Season` | `issued` year with `season` |
| `PubDate/MedlineDate` (such as `1998 Dec-1999 Jan`) | `issued` `{raw}` |
| `Abstract/AbstractText`, with `Label` | `abstract`, sections as `LABEL: text` joined by a blank line |
| first `Language` (three-letter code, such as `eng`, kept as given) | `language` |
| `ArticleIdList` `doi`, else `ELocationID EIdType="doi"` | `DOI` (lowercased by `normalize`) |
| `PMID` | `PMID` |
| `ArticleIdList` `pmc` | `PMCID` |
| (fixed) | `source`: `PubMed` |

`URL` is left out on purpose: the `PMID` already names the record, and a style that prints `URL` would add a PubMed address the person did not choose. The record goes through `app.record.normalize.normalize` before it is returned.

## Answers

- No `PubmedArticle` with that PMID in the answer: `NotFound`, "PubMed has no article with the PubMed ID N."
- A `PubmedBookArticle` (a book or book chapter record): refused with `Invalid` and a sentence pointing to lookup by ISBN or entry by hand. It is not mapped as a chapter, because the DTD documents the book record's chapter parts only by example.
- Network off, unreachable, a bad status, or a body that is not readable XML: the net layer's `NetworkOff` or `NetworkError`.

## Limits

- One PMID per call; no search, no batch.
- XML is read with the standard library only after refusing any `<!ENTITY` declaration and any body over 5 MB.
- MeSH terms, keywords, affiliations, grants, references and `OtherAbstract` are not read.
- The `language` value is PubMed's three-letter code, not a BCP 47 tag.
- Abbreviated page ranges such as `54-8` are kept as PubMed gives them.
