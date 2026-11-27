# The cite service

The cite service is FormCite's local HTTP API for other programs on the same computer: the Form family apps (FormTxt first, then FormCel, form.md, FormSubstrate, FormPDF) and a person's own agents. It lets them search the library, read items, collections, tags and attachments, and list citation styles, without the FormCite window.

Nothing is answered without a service token a person approved. The engine listens on this computer only (`127.0.0.1`), and that does not change.

## Base address and token

- Base address: `http://127.0.0.1:8330/api/cite/v1` (8330 is the engine's default port; `FORMCITE_ENGINE_PORT` changes it).
- Every request, `GET` included, carries the token in the `Authorization` header: `Authorization: Bearer fc_...`.
- A token is per host and has a scope, `read` or `write`. Every route on this page needs `read`; a `write` token can read too.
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

## Errors

Every answer, errors included, is JSON. An error has a `detail`.

| Status | When | `detail` |
|---|---|---|
| 403 | no token, an unknown or revoked token, or a token without the scope | a plain sentence, such as `This needs a FormCite service token, and none was sent.` |
| 404 | an unknown item id | a plain sentence naming the id, such as `item nope` |
| 422 | a bad parameter: an empty `q`, a `limit` below 1, a negative `offset`, an unknown `sort`, an `as` other than `formtxt` | a sentence, or the list of the parameters that failed with where and why |
| 503 | `/styles` or `/locales` while the style engine is not available | the engine's own reason |

`limit` is capped at 100: a larger value is not refused, it answers 100 rows and says `"limit": 100`. Without a `limit` a page is 25 rows.

## Routes

### GET /status

The service, the current library and the caller. Only the current library's name and counts: no path of the library or any other library.

```
{"api": 1, "app": "FormCite", "version": "0.5.0",
 "library": {"name": "Library", "counts": {"active": 5, "trashed": 0}},
 "style_engine": {"available": true, "name": "hayagriva", "version": "hayagriva 0.10.1"},
 "caller": {"host": "formtxt", "scope": "read"}}
```

### GET /search?q=&limit=&offset=

The library's full-text search over titles, creators, container titles, abstracts, notes and tags. `q` is required. Each hit is the short item shape plus the matching `snippet` (matches in square brackets). `creators` is a display string: one or two family names, or the first with `et al.` from three on.

```
{"query": "graph", "total": 3, "limit": 2, "offset": 0,
 "items": [{"id": "p5ixcpm45c", "type": "chapter", "title": "Graphs of thought",
            "creators": "Mbeki and Ruiz", "year": 2020,
            "container_title": "Handbook of Reasoning", "doi": null,
            "snippet": "[Graphs] of thought"}]}
```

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
