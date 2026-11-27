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
- Normalises each record (names, dates, DOI, pages, whitespace) through `app/record/normalize.py`.
- With duplicates set to `skip` (the default), a record that matches an item already in the library, by DOI or else by title, year and first author's family name, is skipped. Records added earlier in the same import count. With `add`, every record is added.
- A record the library refuses is reported under `failed`, and the rest of the import still goes in.

The answer:

```json
{
  "batch_id": "...",
  "format": "ris",
  "added": ["item id", "..."],
  "skipped": [{"index": 2, "title": "...", "duplicate_of": "item id"}],
  "failed": [{"index": 5, "title": "...", "error": "..."}],
  "duplicates_checked": true
}
```

`index` counts records in the file from 0.

## What an export does

Export writes the chosen items in one format, BibTeX by default. Choose items by id, by collection, by tag, or give nothing for the whole library. Items in the trash are left out unless named by id.

## Command line

```
./formcite cli import FILE [--format NAME] [--duplicates skip|add]
./formcite cli export [--format NAME] [--ids ID...] [--collection ID] [--tag NAME] [--out FILE]
./formcite cli formats
```

`import` and `formats` print JSON on stdout and a sentence on stderr. `export` prints the exported text on stdout, or writes `--out FILE` and prints `{path, format, bytes}`. Relative paths are taken from the folder you ran `./formcite` in.

## HTTP routes

All under `/api/library` on the engine. Reads need nothing; writes need the window key header `x-formcite-window-key`, and answer 403 without it.

| method and path | does |
| --- | --- |
| `POST /import` | body `{text, format?, on_duplicate?}` or `{path, format?, on_duplicate?}`; answers the import result, 201 |
| `GET /export?format=&ids=&collection=&tag=` | the exported text; `ids` is comma-separated |
| `GET /formats` | each format with `available` and its extensions |
| `GET /batches` | import batches, newest first, with item counts |
| `DELETE /batches/{id}` | moves the batch's items to the trash and removes the batch |

Export content types: `application/x-bibtex`, `application/x-research-info-systems`, `application/vnd.citationstyles.csl+json`, each with `charset=utf-8`.

Errors: an unknown id is 404; a bad format name, a format not available, unreadable or malformed input, or both or neither of `text` and `path` is 422.

## Undoing an import

`DELETE /api/library/batches/{id}` moves every item of that batch to the trash and removes the batch row. The items keep everything else and can be restored one by one from the trash.
