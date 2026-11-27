# Lookup by identifier

FormCite can add an item from an identifier: a DOI, an arXiv id, an ISBN or a PubMed ID. It looks the identifier up at a public service and stores the record it gets back.

Nothing is looked up unless a person or an agent asks for exactly that lookup. FormCite never fetches anything in the background, and with the network off (`FORMCITE_OFFLINE=1`, or the network or one service turned off) a lookup fails with a plain sentence and adds nothing.

## Kinds

| Kind | Written as | Page |
|---|---|---|
| `doi` | `doi=10.1038/nature12373` | [LOOKUP_DOI.md](LOOKUP_DOI.md) |
| `arxiv` | `arxiv=2301.00001` | [LOOKUP_ARXIV.md](LOOKUP_ARXIV.md) |
| `isbn` | `isbn=978-0-262-03384-8` | [LOOKUP_ISBN.md](LOOKUP_ISBN.md) |
| `pubmed` | `pmid=23193287` (also `pubmed=`) | [LOOKUP_PUBMED.md](LOOKUP_PUBMED.md) |

Each kind is a module in `backend/app/lookup/` with `KIND`, `SERVICES`, `clean(value)` and `fetch(value)`. The registry in `backend/app/lookup/__init__.py` loads each module the first time it is needed. A kind whose module is missing answers "lookup by KIND is not available". `GET /api/library/lookup/kinds` and `./formcite cli lookup-kinds` say which kinds are available and which services each one calls. Each kind's page names its service, the addresses it calls and that service's usage rules. The only code that opens a connection is `backend/app/net`.

## What guess reads

`guess(text)` in `backend/app/lookup/guess.py` decides the kind from a free string, without the network:

- A prefix: `doi=`, `arxiv=`, `isbn=`, `pmid=` or `pubmed=`, or the same with a colon (`doi:10.1038/nature12373`, `arXiv:2301.00001`, `PMID: 23193287`).
- A DOI: a `doi.org` or `dx.doi.org` address, or a string starting `10.` followed by a slash part.
- An arXiv id: an `arxiv.org/abs/` or `arxiv.org/pdf/` address, or the bare new-style form `2301.00001` (with an optional version such as `v2`). An old-style id such as `hep-th/9901001` needs the `arxiv=` prefix or an address.
- A PubMed ID: `PMID 123`, `PMID: 123`, or a `pubmed.ncbi.nlm.nih.gov/123` address.
- An ISBN: 10 or 13 digits, with hyphens or spaces and an optional `ISBN:` or `ISBN-13:` label, only when the check digit holds.

It refuses, and never guesses:

- A bare run of 1 to 8 digits: it could be a PubMed ID or something else, so it asks for `pmid=`.
- A 10 or 13 digit number whose check digit does not hold.
- Anything else it cannot place; the sentence asks for one of the prefixes.

When a kind's module is present, its `clean` gives the canonical value and its own sentence for a malformed one.

## The flow

1. `guess` gives the kind and the cleaned value, or a refusal.
2. `resolve` calls that kind's `fetch`, which calls its service through `backend/app/net` and answers one CSL-JSON record. The answer carries the record plus `{kind, value, services}`, so the caller can say where it came from.
3. Preview stops here and reports the items already in the library that the record would match (by DOI, else by title, year and first author).
4. Add checks duplicates with `duplicates.find_for`. With `skip` (the default) a match adds nothing and answers the existing item. Otherwise it creates one import batch whose source is the lookup kind and whose label is the identifier, and the item in that batch. The batch is listed by `GET /api/library/batches` and can be undone with `DELETE /api/library/batches/{id}`, like any import.

The lookup runs before the library is opened for writing, so any network error leaves the library as it was.

## Routes

All under `/api/library`.

| Method and path | Body | Answer |
|---|---|---|
| `GET /lookup/kinds` | none | `[{kind, available, services}]` |
| `POST /lookup` | `{text, kind?}` | `{record, source: {kind, value, services}, duplicates: [{id, title, year}]}` |
| `POST /items/from-identifier` | `{text, kind?, on_duplicate?}` (`skip` or `add`) | 201 with `{added, duplicate_of, batch_id, item, source}` |

`POST /lookup` changes nothing, but like every POST it needs the window key in the `x-formcite-window-key` header; without it the engine answers 403. A refusal or a network error answers 422 with the plain sentence; a service that has no such record answers 404.

## Verbs

```
./formcite cli add doi=10.1038/nature12373
./formcite cli add arxiv=2301.00001
./formcite cli add isbn=978-0-262-03384-8
./formcite cli add pmid=23193287
./formcite cli add 10.1038/nature12373
./formcite cli add doi=10.1038/nature12373 --duplicates add
./formcite cli lookup arXiv:2301.00001
./formcite cli lookup-kinds
```

`add` is a top-level verb; `item add key=value` stays the way to type an item in by hand. `lookup` prints the record and its duplicates and adds nothing. Each verb prints JSON on stdout and one sentence on stderr, and exits 1 with the sentence when the lookup is refused or fails.
