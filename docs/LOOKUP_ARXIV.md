# Lookup by arXiv identifier

`backend/app/lookup/arxiv.py` turns an arXiv identifier into one CSL-JSON record. It calls arXiv only when a person or an agent asks for that identifier, and only through `app.net`.

- `arxiv_id.py` · `clean(value)`: the canonical identifier, no network.
- `arxiv_atom.py` · `parse(xml_text)`: the API's Atom answer as plain values.
- `arxiv_map.py` · `to_csl(entry, asked)`: one entry as a CSL-JSON record.
- `arxiv.py` · `KIND = "arxiv"`, `SERVICES = ("arxiv",)`, `clean`, `fetch`, and the `net.register` call.

## Sources

Every fact below was read from these pages on 2026-11-27:

1. arXiv, "Understanding the arXiv identifier", https://info.arxiv.org/help/arxiv_identifier.html · the new form, four digits from 0704 to 1412, five from 1501, the `vV` version suffix starting at v1, an id without a version meaning the latest version.
2. arXiv, "arXiv identifier scheme · information for interacting services", https://info.arxiv.org/help/arxiv_identifier_for_services.html · the old form with examples `hep-th/9901001` and `math.CA/0611800v2`, whose preferred external form is `arXiv:math/0611800v2` (the subject class dropped), and the `/abs/id` and `/pdf/id.pdf` address patterns.
3. Bioregistry, the `arxiv` entry, https://bioregistry.io/arxiv · an independent registry whose identifier pattern, `^(\w+(\-\w+)?(\.\w+)?\/?)?\d{4,7}(\.\d+(v\d+)?)?$`, agrees with the two forms above (an archive, an optional subject class and a slash before seven digits, or digits, a dot, digits and an optional version) and whose example address is `https://arxiv.org/abs/0807.4956v1`.
4. arXiv, "arXiv API User's Manual", https://info.arxiv.org/help/api/user-manual.html · the query address `export.arxiv.org/api/query`, `id_list` as a comma-separated list of ids, the Atom answer, the `http://arxiv.org/schemas/atom` namespace with `primary_category`, `comment`, `journal_ref`, `doi` and `affiliation`, `published` as the date of version 1 and `updated` as the date of the version returned, the `alternate` and `related` links, and the error entry whose `id` holds `http://arxiv.org/api/errors#` and whose `summary` holds the message.
5. arXiv, "Terms of Use for arXiv APIs", https://info.arxiv.org/help/api/tou.html · no more than one request every three seconds, on a single connection at a time.

## Identifier forms

| Given | Canonical |
| --- | --- |
| `2301.00001` | `2301.00001` |
| `2301.00001v2` | `2301.00001v2` |
| `arXiv:2301.00001` | `2301.00001` |
| `0706.0001` (four digits, before 1501) | `0706.0001` |
| `hep-th/9901001` | `hep-th/9901001` |
| `math.CA/0611800v2` | `math/0611800v2` |
| `https://arxiv.org/abs/1706.03762v5` | `1706.03762v5` |
| `arxiv.org/pdf/1706.03762.pdf` | `1706.03762` |

`clean` refuses with a plain sentence: a month outside 01 to 12, a new-form id before 0704, four digits after the dot from 1501 on or five before, an old-form year outside 1991 to 2007, and anything else that matches neither form. A well-formed id may still not exist; only `fetch` can tell.

## The call

One GET to `https://export.arxiv.org/api/query?id_list=ID&max_results=1`, through `net.fetch_text("arxiv", ...)`. The manual writes the address with `http://`; FormCite's network layer is https only, and the https address answered when this was checked. The service is registered as `arxiv`, host `export.arxiv.org`, with `interval=3.0` seconds, the rate arXiv's terms ask for.

The answer is read with the standard library's XML parser. An answer over 2 MB, or one that declares a document type or entities, is refused before parsing.

| arXiv answers | `fetch` raises |
| --- | --- |
| an error entry | `Invalid` with arXiv's own message |
| a feed with no entry (a well-formed id that does not exist) | `NotFound` |
| no answer, a time-out, a bad status | `net.NetworkError` |
| nothing, because the network or the `arxiv` service is off, or `FORMCITE_OFFLINE=1` | `net.NetworkOff` |

## Mapping to CSL-JSON

| arXiv | CSL-JSON | notes |
| --- | --- | --- |
| (fixed) | `type` `article` | CSL's type for a preprint |
| (fixed) | `publisher` `arXiv`, `genre` `Preprint` | |
| the identifier | `number` `arXiv:ID` | see below |
| `title` | `title` | line breaks folded |
| `author/name` | `author` | split at the last space into `given` and `family`; one word is `literal` |
| `published` | `issued` | the first version's date |
| (the identifier) | `URL` | `https://arxiv.org/abs/ID` |
| `summary` | `abstract` | line breaks folded |
| `arxiv:primary_category`, `category` | `keyword` | primary first, then the rest, joined with `, ` |
| `arxiv:journal_ref` | `note` | as `Journal reference: ...` |
| `arxiv:comment` | `note` | as `Comment: ...`, one line after the journal reference |
| `arxiv:doi` | `DOI` | when present |

The identifier is kept in `number` because `docs/RECORD.md` offers `number` on every type and maps it to FormTxt's `number`, so it survives the round trip to a FormTxt document; `archive_location` would be lost. The version is kept in `number` and `URL` only when the person asked for one; otherwise the record names the article, not a version.

When the entry carries a DOI, it is the DOI of the published version. The record stays the preprint: to get the journal version's record, look the DOI up with the DOI lookup.

`updated`, the links and author affiliations are read by the parser but not written to the record.

## Limits

- Names come as one string, so a particle (`van der`) or a family name of two words lands in `given`. Check such names by hand.
- `issued` is the date of version 1 even when a later version is asked for.
- arXiv may answer an unknown id with a feed with no entry; that is the behaviour seen on 2026-11-27 for `2301.99999`. The manual itself does not describe it.
- Nothing here searches arXiv by title or author; only an identifier is looked up.
- No route or command-line verb is in this module. They come through `app.lookup` and the lookup service.
