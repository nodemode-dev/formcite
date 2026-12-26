# The cite service

The cite service is FormCite's local HTTP API for other programs on the same computer: the Form family apps (FormTxt first, then FormCel, form.md, FormSubstrate, FormPDF, and FormAT from its 0.41.0, which pairs as host `format` and uses search, items, cite, bibliography, add by identifier and the two collection routes a write token may call) and a person's own agents. It lets them search the library, read items, collections, tags and attachments, and list citation styles, without the FormCite window.

Two of these apps also translate documents, and use the routes that read the text of a stored PDF:

| Host | Shown in Connections as | Uses |
|---|---|---|
| `formpdf` | FormPDF | search, in the library and in the PDFs, the item of an open PDF, `/document` and `/bibliography`, add by identifier |
| `formmd` | form.md | the same, with `items` sent along for a page whose library is on another computer |

These two hosts get that name when they send none. Any other host that sends no name is shown by its host.

Nothing is answered without a service token a person approved. The engine listens on this computer only (`127.0.0.1`), and that does not change.

## Base address and token

- Base address: `http://127.0.0.1:8330/api/cite/v1` (8330 is the engine's default port; `FORMCITE_ENGINE_PORT` changes it).
- Every request, `GET` included, carries the token in the `Authorization` header: `Authorization: Bearer fc_...`.
- A token is per host and has a scope, `read` or `write`. The read and formatting routes on this page need `read`, and a `write` token can read too; the routes that add to the library need `write`, and each says so.
- A host gets a token by pairing (a person approves it in the FormCite window or with `./formcite cli service approve ID`), or a person at the terminal issues one with `./formcite cli service issue HOST`.

```
curl -s -H "Authorization: Bearer $TOKEN" "http://127.0.0.1:8330/api/cite/v1/search?q=graph&limit=2"
```

## Versioning

`v1` in the address is the API version, and `/status` answers it as `"api": 1`. Inside `v1`:

- fields may be added to any answer, and new routes and new optional parameters may appear;
- no field is ever removed or renamed, and no field changes its type or meaning;
- a change that would break a caller gets a new address, `/api/cite/v2`, and `v1` keeps answering alongside it.

A caller should ignore fields it does not know.

`/status` lists the later additions this engine has in `features`. A FormCite of 0.20.1 or older sends no `features`; it ignores a parameter it does not know, so `in=files` there searches the library as usual. Look at `features` first.

| Feature | What it adds |
|---|---|
| `file-text` | `GET /items/{id}/text` |
| `file-search` | `GET /search?in=files` |
| `by-file` | `GET /items/by-file` |
| `sent-items` | `items` on `/cite`, `/bibliography` and `/document` |
| `short-locales` | `locale` as a language alone, such as `de` |

## Errors

Every answer, errors included, is JSON. An error has a `detail`.

| Status | When | `detail` |
|---|---|---|
| 403 | no token, an unknown or revoked token, or a token without the scope | a plain sentence, such as `This needs a FormCite service token, and none was sent.` |
| 404 | an unknown item id, or an item with no PDF to read | a plain sentence naming the id, such as `item nope` |
| 422 | a bad parameter: an empty `q`, a `limit` below 1, a negative `offset`, an unknown `sort`, an `as` other than `formtxt` | a sentence, or the list of the parameters that failed with where and why |
| 503 | `/styles` or `/locales` while the style engine is not available | the engine's own reason |
| 503 | `/items/{id}/text` while a long PDF is still being read, with a `Retry-After` in seconds | `FormCite is still reading this PDF; ask again in a moment.` |

`limit` is capped at 100: a larger value is not refused, it answers 100 rows and says `"limit": 100`. Without a `limit` a page is 25 rows. `count` on `/items/{id}/text` is capped the same way, and is 50 when not given.

## Routes

### GET /status

The service, the current library and the caller. Only the current library's name and counts: no path of the library or any other library.

```
{"api": 1, "app": "FormCite", "version": "0.5.0",
 "library": {"name": "Library", "counts": {"active": 5, "trashed": 0}},
 "style_engine": {"available": true, "name": "hayagriva", "version": "hayagriva 0.10.1"},
 "caller": {"host": "formtxt", "scope": "read"},
 "features": ["file-text", "file-search", "by-file", "sent-items", "short-locales"]}
```

### GET /search?q=&limit=&offset=&in=

The library's full-text search over titles, creators, container titles, abstracts, notes and tags. `q` is required. Each hit is the short item shape plus the matching `snippet` (matches in square brackets). `creators` is a display string: one or two family names, or the first with `et al.` from three on.

```
{"query": "graph", "total": 3, "limit": 2, "offset": 0,
 "items": [{"id": "p5ixcpm45c", "type": "chapter", "title": "Graphs of thought",
            "creators": "Mbeki and Ruiz", "year": 2020,
            "container_title": "Handbook of Reasoning", "doi": null,
            "snippet": "[Graphs] of thought"}]}
```

`in` is `library` (the default, as above) or `files`. With `in=files` the search looks through the text of the PDFs attached to items that are not in the trash, and the answer carries `passages` in place of `items`, best match first. `page` counts from 1. `paragraph` is the number `/items/{id}/text` takes as `from`. A PDF attached to two items answers once for each.

```
{"query": "dredged twice", "in": "files", "total": 10, "limit": 1, "offset": 0,
 "passages": [{"item_id": "zabhnddpr6", "attachment_id": "4kkqgj6ivm", "page": 1, "paragraph": 2,
               "snippet": " ... The harbour at Vellmoor was [dredged] [twice] before the council ... ",
               "title": "Tides of Vellmoor", "creators": "Lind", "year": 2020}],
 "files": {"total": 2, "read": 2, "unreadable": 0, "missing": 0, "waiting": 0}}
```

FormCite reads a PDF once, the first time it is asked for, and keeps its text beside the library. The first search of a large library starts that work, waits up to three seconds and answers from what is read so far. `files` counts the different PDFs: `read`, `unreadable` (encrypted, damaged, or changed since it was attached), `missing` from the disk, and `waiting`. While `waiting` is above 0 the answer is not complete, so ask again later. A word matches from its start; Chinese and Japanese, written without spaces, match only from the start of a run of characters.

### GET /items?collection=&tag=&sort=&desc=&limit=&offset=&as=

Items not in the trash. `collection` is a collection id, `tag` a tag name. `sort` is one of `updated` (the default), `created`, `title`, `year`, `creator`, `type`; `desc` is `true` (the default) or `false`. Each row is the short item shape plus `tags`, `note_count` and `attachment_count`.

```
{"total": 2, "limit": 25, "offset": 0,
 "items": [{"id": "4zafmxiud4", "type": "article-journal",
            "title": "Deep learning for citation graphs", "creators": "Okafor et al.",
            "year": 2021, "container_title": "Journal of Graphs", "doi": "10.1000/xyz123",
            "tags": ["graphs", "ml"], "note_count": 1, "attachment_count": 1}]}
```

With `as=formtxt` the page carries `sources` in place of `items`, each in FormTxt's source shape (see [RECORD.md](RECORD.md)), with the FormCite item id as the source id.

### GET /items/{id}?as=

One item: the stored record (`type`, `title`, `container_title`, `issued`, `year`, `doi`, `isbn`, `url`, `abstract`, `first_creator`, `creators`, the full CSL-JSON as `csl`, times), its `tags`, `note_count`, `attachment_count`, `attachments` (as below), `collections` and `relations`. The text of notes is not answered. With `as=formtxt`, the one FormTxt source.

### GET /items/{id}/csl?as=

The item as one CSL-JSON object with its id. With `as=formtxt`, the one FormTxt source.

```
{"type": "article-journal", "title": "Deep learning for citation graphs",
 "author": [{"family": "Okafor", "given": "Ada"}, {"family": "Lind", "given": "Bo"}, {"family": "Chen", "given": "Wei"}],
 "issued": {"date-parts": [[2021]]}, "container-title": "Journal of Graphs",
 "DOI": "10.1000/xyz123", "id": "4zafmxiud4"}
```

### GET /items/{id}/attachments

The item's files: `id`, `name`, `type` (the MIME type), `size` in bytes, `sha256`, `mode` (`copy`, `move` or `link`), `present` (whether the file is on disk now) and `created_at`.

```
[{"id": "iwysmjigmb", "name": "c2paper.pdf", "type": "application/pdf", "size": 14,
  "sha256": "d11d6c5f...", "mode": "copy", "present": true,
  "created_at": "2026-11-27T05:29:32Z"}]
```

A `write` token also gets `path`, the file's absolute path. A `read` token does not, bc a path tells a caller where the person keeps their files and lets it open them outside FormCite; reading the library through the service should not grant that. A program the person trusted to change the library is trusted with the path too.

### GET /items/{id}/text?from=&count=&attachment=

The text of the item's PDF in paragraphs, for looking something up in a reference document. `from` is the number of the first paragraph (0 when not given) and `count` how many. `next` is the `from` of the next call, or null at the end. An item with several PDFs answers its first one that can be opened, unless `attachment` names another by id.

```
{"item_id": "zabhnddpr6",
 "attachment": {"id": "4kkqgj6ivm", "name": "spaced.pdf", "sha256": "03e0e2c2..."},
 "pages": 2, "truncated": false, "total": 12, "from": 1, "count": 2, "next": 3,
 "paragraphs": [{"n": 1, "page": 1, "text": "1 Introduction"},
                {"n": 2, "page": 1, "text": "Paragraph 1 opens here. The harbour at Vellmoor ..."}]}
```

A PDF holds placed letters, not paragraphs, so FormCite works them out from the spacing, the indents and the line lengths. A word broken at a line end is joined again. A paragraph that runs over a page comes as two, page headers and numbers are kept as text, and tables come line by line. A paragraph holds at most 4,000 characters and a longer one is cut in two. Only the first 2,000 pages and 50,000 paragraphs of a file are read, and `truncated` is true when that left something out. A scanned PDF with no text layer answers `"total": 0`.

No PDF, or one that is not on disk now, is 404. An encrypted or damaged one, or a linked file that has changed since it was attached, is 422 with a sentence. A PDF that takes longer than 15 seconds to read is 503; the reading goes on, so ask again.

### GET /items/by-file?sha256=

The items, not in the trash, that hold a file with this SHA-256 (64 hexadecimal digits), for finding the item of a PDF that is open in another app. Each is the short item shape plus `attachment_id`. When no item holds the file, `total` is 0 and the status is still 200. At most 100 are listed.

```
{"sha256": "dcbe6fb9...", "total": 1,
 "items": [{"id": "rdzbpyzgsw", "type": "article-journal", "title": "Pilots and depth",
            "creators": "Okafor", "year": 2021, "container_title": "Journal of Harbours",
            "doi": null, "attachment_id": "jmzxzwjpnc"}]}
```

### GET /collections?tree=

The collections as a flat list (`id`, `parent_id`, `name`, `position`, `created_at`, `item_count`), or with `tree=true` nested, each with `children`.

```
[{"id": "ccpenknzn4", "parent_id": null, "name": "Thesis", "position": 0,
  "created_at": "2026-11-27T05:29:31Z", "item_count": 3, "children": []}]
```

### GET /tags

Every tag with the number of items (not in the trash) that carry it.

```
[{"id": "xonjpb44bl", "name": "graphs", "item_count": 2}]
```

### GET /styles

The citation styles the style engine knows: `common` (the usual ones first), `styles` (all), and `formtxt` (FormTxt's style names and the FormCite style each maps to).

```
{"common": ["apa", "modern-language-association", "chicago-author-date", ...],
 "styles": ["apa", ...], "formtxt": {"apa": "apa", "mla": "modern-language-association", ...}}
```

### GET /locales

The locales the style engine bundles and the default.

```
{"default": "en-US", "locales": ["af-ZA", "ar", ...]}
```

## Formatting and writes

These routes take a JSON body (`Content-Type: application/json`) and live in `backend/app/routers/cite_write.py`. The four formatting routes and `/document` change nothing and need a `read` token. The four write routes need a `write` token; a `read` token gets 403. Formatting goes through `backend/app/services/formatting.py` only, so the answers are the same as the window's `/api/format` routes (see `FORMATTING.md`). `style` is any name `/styles` lists, or one of FormTxt's short names (`apa`, `mla`, `chicago`, `ieee`); `locale` defaults to `en-US`; it may be a code `/locales` lists, or a language alone or with another region (`de`, `pt_BR`, `de-LU`), which takes the nearest one listed, and the answer's `locale` says which was used. A language FormCite has no locale for is 422. When the style engine is not available, a formatting route answers 422 with the engine's reason.

What a token cannot do in this phase: delete an item, move it to the trash or restore it, edit an item's fields, remove a tag, or attach a file. Those stay with the window and the command line.

### References sent with the call

`/cite`, `/bibliography` and `/document` also take `items`, a list of CSL-JSON records, for a page whose library is on another computer. An id is looked up among the sent `items` first and in the library after that, so both can be in one call. `/cite` and `/bibliography` take all the sent records, in order, when `ids` is left out. A record without an `id` gets `sent-1`, `sent-2` and so on by its place in the list; one without a `type` is a `document`. At most 2,000 records go in one call. Nothing is stored. A record that is not sound is 422 naming its place, and a repeated id is 422 too. Fields the style engine cannot take, such as `custom` and `categories`, are left out, and of a date range only the first date is shown.

The words of a record are not escaped in any `html` answer, whether the record was sent or is in the library: a title that holds markup comes back as markup. An app that shows a reference on a page cleans `html` first, or uses `text`.

```
curl -s -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"style":"apa","locale":"de","items":[{"id":"far1","type":"article-journal","title":"Elsewhere","author":[{"family":"Mbeki","given":"T"},{"family":"Ruiz","given":"C"}],"issued":{"date-parts":[[2019]]},"container-title":"Far Journal"}]}' \
  http://127.0.0.1:8330/api/cite/v1/cite
```

### POST /cite · read

`{ids, style, locale?, locators?, items?}`: one in-text citation of the given items. `locators` maps an item id to a locator string (a page) or to `{locator, label}`.

```
curl -s -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"ids":["gwjrootdx5","yoay7b3fhl"],"style":"apa","locators":{"gwjrootdx5":"4"}}' \
  http://127.0.0.1:8330/api/cite/v1/cite
```
```
{"engine": "hayagriva 0.10.1", "style": "apa", "locale": "en-US", "ids": ["gwjrootdx5", "yoay7b3fhl"],
 "text": "(LeCun, 2015, p. 4; Vaswani, 2017)", "html": "(LeCun, 2015, p. 4; Vaswani, 2017)"}
```

### POST /bibliography · read

`{ids, style, locale?, items?}`: a bibliography of the given items, each entry as text and html, plus the whole list as `text` and `html`.

```
curl -s -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"ids":["gwjrootdx5","yoay7b3fhl"],"style":"ieee"}' http://127.0.0.1:8330/api/cite/v1/bibliography
```
```
{"engine": "hayagriva 0.10.1", "style": "ieee", "locale": "en-US",
 "entries": [{"id": "gwjrootdx5", "text": "[1] Y. LeCun, “Deep Learning,” Nature, 2015.", "html": "..."}, ...],
 "text": "[1] Y. LeCun, ...\n[2] A. Vaswani, ...", "html": "<div class=\"csl-bib-body\">...</div>"}
```

### POST /preview · read

`{items, style, locale?}`: formats CSL-JSON records the caller sends, which need not be in the library. Nothing is stored.

```
curl -s -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"items":[{"type":"book","title":"Preview Book","author":[{"family":"Doe","given":"Jane"}],"issued":{"date-parts":[[2020]]}}],"style":"apa"}' \
  http://127.0.0.1:8330/api/cite/v1/preview
```
```
{"engine": "hayagriva 0.10.1", "style": "apa", "locale": "en-US", "citation": {"text": "(Doe, 2020)", "html": "(Doe, 2020)"},
 "entries": [{"id": "preview-1", "text": "Doe, J. (2020). Preview Book.", "html": "..."}], "text": "...", "html": "..."}
```

### POST /own-style · read

`{ids, style_xml, locale?}`: formats library items with an independent CSL style the caller sends as the file's text. The `style` field of the answer is the file's own title. A file that does not parse, or a dependent style, is 422.

```
curl -s -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d "$(jq -n --rawfile x my-style.csl '{ids:["gwjrootdx5"],style_xml:$x}')" http://127.0.0.1:8330/api/cite/v1/own-style
```
```
{"citation": {"engine": "hayagriva 0.10.1", "style": "FormCite Plain Author-Date", "locale": "en-US", "ids": ["gwjrootdx5"],
  "text": "[LeCun 2015]", "html": "[LeCun 2015]"},
 "bibliography": {"engine": "hayagriva 0.10.1", "style": "FormCite Plain Author-Date", "locale": "en-US", "entries": [...], "text": "...", "html": "..."}}
```

### POST /document · read

`{citations: [{ids, locators?}], style, locale?, items?}`: the call a writing app needs most. It answers every in-text citation of a document, in the order sent, plus one bibliography of everything cited, all from one render. Because the whole document is rendered at once, a numeric style numbers sources in order of first citation and a repeated source keeps its number, and an author-date style disambiguates across the whole document. Formatting the citations one by one with `/cite` would restart both.

```
curl -s -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"style":"ieee","citations":[{"ids":["gwjrootdx5"]},{"ids":["yoay7b3fhl","l7zjqc4qmd"],"locators":{"l7zjqc4qmd":"12"}},{"ids":["gwjrootdx5"]}]}' \
  http://127.0.0.1:8330/api/cite/v1/document
```
```
{"engine": "hayagriva 0.10.1", "style": "ieee", "locale": "en-US",
 "citations": [{"ids": ["gwjrootdx5"], "text": "[1]", "html": "[1]"},
               {"ids": ["yoay7b3fhl", "l7zjqc4qmd"], "text": "[2], [3, p. 12]", "html": "[2], [3, p. 12]"},
               {"ids": ["gwjrootdx5"], "text": "[1]", "html": "[1]"}],
 "bibliography": {"entries": [...], "text": "[1] Y. LeCun, “Deep Learning,” Nature, 2015.\n[2] A. Vaswani, ...\n[3] C. Shannon, ...", "html": "..."}}
```

The same three citations in `apa` answer `(LeCun, 2015)`, `(Shannon, 1948, p. 12; Vaswani, 2017)`, `(LeCun, 2015)`. An empty `citations`, a citation with no ids, or a locator for an item that citation does not cite is 422 naming the citation's position; an unknown id is 404.

### POST /items · write

`{csl}` (a CSL-JSON record) or `{fields}` (the window's field names: `title`, `author`, `year`, `type`, `container`, `doi`, ...). Answers 201 with the new item.

```
curl -s -H "Authorization: Bearer $WRITE_TOKEN" -H "Content-Type: application/json" \
  -d '{"csl":{"type":"book","title":"Written By Token","author":[{"family":"Roe","given":"Ann"}]}}' \
  http://127.0.0.1:8330/api/cite/v1/items
```
```
{"id": "dtqxwrjgon", "type": "book", "title": "Written By Token", "first_creator": "Roe", "csl": {...}, ...}
```

### POST /items/from-identifier · write

`{text, on_duplicate?}`: looks up a DOI, arXiv id, ISBN or PubMed id (`text` as `LOOKUP.md` describes) and adds the record. This route can reach the network: it calls the public lookup services, and only under the person's own network switches (`./formcite cli network list`). With the network or that service off, or `FORMCITE_OFFLINE=1`, it answers 422 with a plain sentence and adds nothing. Every outbound call is in the network log. `on_duplicate` is `skip` (default: a match answers `"added": false` and the existing item) or `add`.

```
curl -s -H "Authorization: Bearer $WRITE_TOKEN" -H "Content-Type: application/json" \
  -d '{"text":"10.1038/nature14539"}' http://127.0.0.1:8330/api/cite/v1/items/from-identifier
```
```
{"added": true, "duplicate_of": null, "batch_id": "...", "item": {...}, "source": {"kind": "doi", "value": "10.1038/nature14539", ...}}
```
Offline: `{"detail": "FormCite is offline (FORMCITE_OFFLINE=1 is set), so it did not call doi-org."}` with 422.

### POST /import · write

`{text, format, on_duplicate?}`: imports BibTeX, RIS or CSL-JSON text (`format` is `bibtex`, `ris` or `csljson`) as one import batch, as `IMPORT_EXPORT.md` describes. Files on disk are not read by this route.

```
curl -s -H "Authorization: Bearer $WRITE_TOKEN" -H "Content-Type: application/json" \
  -d '{"text":"@article{k1, title={Imported Paper}, author={Poe, Edgar}, year={2019}, journal={J}}","format":"bibtex"}' \
  http://127.0.0.1:8330/api/cite/v1/import
```
```
{"batch_id": "wsbdvp6s6j", "format": "bibtex", "added": ["3rhyueycz3"], "skipped": [], "failed": [], "duplicates_checked": true}
```

### POST /items/{id}/tags · write

`{names}`: adds tags to an item and answers its tags.

```
curl -s -H "Authorization: Bearer $WRITE_TOKEN" -H "Content-Type: application/json" \
  -d '{"names":["draft","chapter-2"]}' http://127.0.0.1:8330/api/cite/v1/items/gwjrootdx5/tags
```
```
{"item_id": "gwjrootdx5", "tags": ["chapter-2", "draft"]}
```

A `read` token on any write route:

```
{"detail": "This service token may only read, and this asks to write."}
```

### The write log

Every write by a token holder is recorded, whether it succeeded or was refused, in an append-only JSON lines file in the data folder: `service-log.jsonl`, rotated once to `service-log.jsonl.1` at 1 MiB. A line holds the time in US Eastern, the caller's host and name, the token's id (never the token), the route, the ids created or changed, the outcome (`ok` or `refused`) and the refusal's sentence. A write refused because the token may only read is logged under that token's holder; a request with no token or an unknown token has no holder and is not logged. Formatting routes are not logged, as they change nothing.

```
./formcite cli service-log --limit 3
```
```
3 writes by token holders, newest first, from <data folder>/service-log.jsonl
  2026-11-27T00:31:49-05:00  formtxt (formtxt, tok_6a77f681335f)  POST /api/cite/v1/items  q3gul754m7  ok
  2026-11-27T00:31:49-05:00  formtxt (formtxt, tok_a2a333e740c2)  POST /api/cite/v1/items  -  refused: This service token may only read, and this asks to write.
  2026-11-27T00:30:45-05:00  formtxt (FormTxt, tok_write1)  POST /api/cite/v1/items/gwjrootdx5/tags  gwjrootdx5  ok
```

The JSON on stdout is `{"file", "entries": [{"time", "host", "name", "token_id", "route", "created", "changed", "outcome", "error"}]}`.

## What a host maps, and what FormCite itself answers

The cite service speaks plain HTTP with JSON bodies, not JSON-RPC. A host that offers its add-ons a JSON-RPC call into FormCite (form.ext's `fcite.call`) turns these answers into its own error codes. form.ext 0.12.0 does it this way: a permission or service the person did not allow in the host is -32001 and never reaches FormCite; a host without `fcite.call` answers -32601; FormCite not running, or a pairing not approved (pending or denied), is -32003; any other answer that is not a success, a 403 for a removed token included, is -32004 with FormCite's own `detail` as the message. FormCite never answers a JSON-RPC code. For a route it does not have it answers Starlette's own 404 `{"detail":"Not Found"}` to a `GET` and 405 `{"detail":"Method Not Allowed"}` to a `POST`, with or without a token.

The consent sentence the owner approved for form.ext's `fcite.addon` permission is "Let {Name} search, cite and add to your FormCite library?". That sentence is the host's own prompt. FormCite's approval is a second, separate consent in its Connections view, which shows the request as "Asks to search, cite and add to your FormCite library" (or "Asks to search and cite from your FormCite library" for a read-only request) with Approve, Approve reading only and Deny.

## Run against a real engine (2026-11-27)

Run once end to end on FormCite 0.11.0 (branch `feat/themes-polish-pairing-0.12.0`): a built window served by the engine on port 8515 with its own data folder, 2,000 BibTeX items imported, style engine hayagriva 0.10.1. This first run checked the routes with a Python script as the caller; the run with form.ext's own host and its hello example is in the next section. The approval and the revoke were clicks in the window in headless Chrome.

- Before pairing, no token: search, get, cite, bibliography, add and import each answered 403 `This needs a FormCite service token, and none was sent.`
- `POST /pair` `{"host":"standin","name":"Stand-in Host","scope":"write"}` answered 200 with a request id and secret; a poll answered `"status":"pending"`. While pending, a made-up token got 403 `This service token is not known to FormCite.` on all six.
- After the click on Approve, the next poll answered `"status":"approved"` with the token, scope `write`.
- With the token: `GET /search?q=consequences&limit=2` 200, total 2000, two items; `GET /items/{id}` 200; `POST /cite` apa 200, `(Author0 & Writer0, 1980; Author1 & Writer1, 1981)`; `POST /bibliography` ieee 200, two entries; `POST /items` 201, a new book; `POST /import` 201, one added (a second run of the same text skipped it as a duplicate). The four writes are in the write log under the token's holder.
- After the click on Remove access, then Remove: all six answered 403 `This service token was revoked by the person who uses FormCite.`
- Layout shift at CPU 4x and 400 ms, 50,000 bytes per second: 0 for opening Connections with the request waiting and 0 for the approval, with and without input.

## Run with form.ext's hello example (2026-11-27)

Run on FormCite 0.13.9 (branch `feat/close-0.14.0`), a built window served by the engine on port 8911 with its own data folder: 2,000 BibTeX items imported, plus one item titled "Learning to cite through the R1 closing probe", which only this library holds (the hello example always searches `learning`, and the seed has no other match). The two form.ext commits used:

- new host: form.ext 0.12.0, `affacd2a9f92845bb054b3a5aef54c5092d344be` (branch `feat/fcite-call-0.12.0`, not merged);
- older host: form.ext 0.11.0, `a449e91b0412446435d3adbef6d57f0fcffa1f7d` (`main`).

form.ext's window has no switch that sends Preview's `fcite.call` to a real FormCite: Preview always answers from its simulated library. The run therefore used form.ext's own host pieces unchanged, joined by a small page: the contract's host bridge (`contract/host/host-bridge.ts`) mounted the hello example (`contract/examples/hello`) in its sandboxed frame, and the bridge's service handler passed each call to form.ext's Python host client (`FamilyService` in `contract/host/python/formext_host.py`), which paired with FormCite as `formext` ("form.ext") with scope `write` and made the HTTP call. The port came from FormCite's `engine.json`. Everything a person does was a click in Chrome (headless).

- Allowed: the host's consent listed "Let Hello search, cite and add to your FormCite library?"; after Allow, the request showed in Connections as "form.ext, formext, Asks to search, cite and add to your FormCite library"; after Approve the host collected the token and the hello panel showed `1 found: Learning to cite through the R1 closing probe`. The answer was `{"query":"learning","total":1,"limit":3,"offset":0,"items":[{"id":"5mpqpsrtp7","type":"article-journal","title":"Learning to cite through the R1 closing probe","creators":"Quillfeather","year":2026,"container_title":"Journal of Probe Results","doi":null,"snippet":"[Learning] to cite through the R1 closing probe"}]}`. The engine's access log has `GET /api/cite/v1/search?q=learning&limit=3` 200, and `service tokens` shows the `formext` token last used at the same second. `service-log` shows nothing for it, because the service log holds writes only and a search is a read.
- Denied in the host: with `fcite.addon` turned off, `{"code":-32001,"message":"Hello does not have the fcite.addon permission"}`; with the permission but FormCite not among the allowed services, `{"code":-32001,"message":"Hello was not allowed to use FormCite"}`. Neither reached FormCite.
- Denied in FormCite: after Remove access, `{"code":-32004,"message":"This service token was revoked by the person who uses FormCite."}`; with a new pairing request denied, `{"code":-32003,"message":"FormCite has not approved this app yet"}`. form.ext gives -32001 only for its own permission, never for a FormCite refusal.
- Older host: the 0.11.0 host bridge with the same hello files answered `{"code":-32601,"message":"fcite.call is not in API 1"}`, and the panel showed `-32601: this app cannot reach FormCite yet`. The 0.11.0 Python host's acceptance check (`formext_host.check`) refuses the hello package outright, "it asks for a permission that does not exist", so an older host that runs that check never loads the package and the -32601 is never reached.
