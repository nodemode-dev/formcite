# Import and export

FormCite reads and writes references in four formats: CSL-JSON (`csljson`), BibTeX (`bibtex`), RIS (`ris`) and a FormTxt document's sources list (`formtxt`, always chosen by name; see `FORMAT_FORMTXT.md`). Every import is recorded as an import batch, so one import can be listed and undone together.

## Formats

The format registry lives in `backend/app/formats/__init__.py`. Each format is its own module with `NAME`, `EXTENSIONS`, `parse(text)` and `dump(items)`, loaded on first use. A format whose module is not in this build answers "format not available: NAME".

When no format is given, FormCite picks one from the file extension, then from the first characters of the text:

| starts with | format |
| --- | --- |
| `[` or `{` | csljson |
| `@` | bibtex |
| `TY  -` | ris |

## What an import does

- Parses the whole text first; a malformed file is refused with the line at fault and nothing is written.
- A text that is not empty and holds no records in the named format is refused too, with the list of formats, so a RIS file named as BibTeX is an error rather than an import of nothing.
- Opens one transaction, creates an import batch (its source is the format name, its label the file name), then adds each record.
- Normalizes each record (names, dates, DOI, pages, whitespace) through `app/record/normalize.py`.
- With duplicates set to `skip` (the default), a record that matches an item already in the library, by DOI or else by title, year and first author's family name, is skipped. Records added earlier in the same import count. With `add`, every record is added.
- A record the library refuses is reported under `failed`, and the rest of the import still goes in.
- With keywords as tags on (`keywords_as_tags`, off by default), each new item also gets its keywords as tags, in the same per-record transaction. See below.

The answer:

```json
{
  "batch_id": "...",
  "format": "ris",
  "added": ["item id", "..."],
  "skipped": [{"index": 2, "title": "...", "duplicate_of": "item id"}],
  "failed": [{"index": 5, "title": "...", "error": "..."}],
  "duplicates_checked": true,
  "keywords_as_tags": false,
  "tags_created": 0,
  "tags_reused": 0,
  "items_tagged": 0
}
```

`index` counts records in the file from 0.

## Keywords as tags

Imports keep an entry's keywords as one text field (`keyword` in the item's CSL-JSON), and that field is never changed, so an export gives the same keywords back. When asked, FormCite also turns them into tags:

- One splitter for every format: split on commas and semicolons (RIS `KW` lines arrive already joined with commas), trim, collapse inner white space, drop empty pieces, and keep the first spelling of words that differ only in case.
- A tag that already exists in any case is reused with its stored spelling; otherwise a new tag is made. Tag names have no length limit, so nothing is cut.
- Only items the import adds are tagged. A record skipped as a duplicate leaves the existing item untouched; use `tags from-keywords` for those.
- Counts: `tags_created` (new tags), `tags_reused` (existing tags applied), `items_tagged` (items that got at least one tag).

For a library imported without the option, convert afterwards:

```
./formcite cli tags from-keywords [--collection ID] [--dry-run]
```

It walks every item not in the trash (or one collection), adds the same tags and reports the same counts plus `items_checked` and `tags`, each with `name`, `items` and `new`. `--dry-run` lists those tags and changes nothing.

## What an export does

Export writes the chosen items in one format, BibTeX by default. Choose items by id, by collection, by tag, or give nothing for the whole library. Items in the trash are left out unless named by id.

## Command line

```
./formcite cli import FILE [--format NAME] [--duplicates skip|add] [--keywords-as-tags]
./formcite cli tags from-keywords [--collection ID] [--dry-run]
./formcite cli export [--format NAME] [--ids ID...] [--collection ID] [--tag NAME] [--out FILE [--force]]
./formcite cli formats
```

`import` and `formats` print JSON on stdout and a sentence on stderr. `export` prints the exported text on stdout, or writes `--out FILE` and prints `{path, format, bytes}`. A file that is already there is kept and the command stops with a sentence naming it, unless `--force` is given; the new file then takes its place in one step, so a failed export leaves the old one whole. Relative paths are taken from the folder you ran `./formcite` in.

## HTTP routes

All under `/api/library` on the engine. Reads need nothing; writes need the window key header `x-formcite-window-key`, and answer 403 without it.

| method and path | does |
| --- | --- |
| `POST /import` | body `{text, format?, on_duplicate?, keywords_as_tags?}` or `{path, format?, on_duplicate?, keywords_as_tags?}`; answers the import result, 201 |
| `POST /tags/from-keywords` | body `{collection?, dry_run?}`; turns keywords of existing items into tags and answers the counts |
| `GET /export?format=&ids=&collection=&tag=` | the exported text; `ids` is comma-separated |
| `GET /formats` | each format with `available` and its extensions |
| `GET /batches` | import batches, newest first, with item counts |
| `DELETE /batches/{id}` | moves the batch's items to the trash and removes the batch |

Export content types: `application/x-bibtex`, `application/x-research-info-systems`, `application/vnd.citationstyles.csl+json`, each with `charset=utf-8`.

Errors: an unknown id is 404; a bad format name, a format not available, unreadable or malformed input, or both or neither of `text` and `path` is 422.

## Undoing an import

`DELETE /api/library/batches/{id}` moves every item of that batch to the trash and removes the batch row. The items keep everything else and can be restored one by one from the trash.
