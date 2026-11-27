# CSL-JSON in FormCite

Module: `backend/app/formats/csljson.py` (`NAME = "csljson"`, `EXTENSIONS = (".json", ".csljson")`, `parse(text)`, `dump(items)`). CSL-JSON is the record the library already stores (`items.csl`), so reading and writing it changes nothing in the data.

## Source

The Citation Style Language project's own input schema, `schemas/input/csl-data.json` in the `citation-style-language/schema` repository, fetched from its `master` branch. Taken from it:

- the 45 item types listed in its `type` enum (`article` to `webpage`);
- the name model: an object with `family`, `given`, `dropping-particle`, `non-dropping-particle`, `suffix`, `comma-suffix`, `static-ordering`, `literal`, `parse-names`;
- the date model: an object with `date-parts` (one or two lists of one to three year, month and day values), `season`, `circa`, `literal`, `raw`;
- the date variables `accessed`, `available-date`, `event-date`, `issued`, `original-date`, `submitted`;
- that the schema requires `type` and `id` on each item.

## Reading

- The text is one JSON array of records, or one record object. A leading byte-order mark is accepted.
- Each record is checked:
  - it is an object;
  - `type` is present and a non-empty string (any string; a type outside the schema's list is kept);
  - every name field present (`author`, `editor`, `translator` and the other roles the store knows) is a list of objects;
  - every date field present is an object with `date-parts` (a list of non-empty lists), or `raw`, or `literal`.
- `id` is not required, although the schema requires it: the library gives each item its own id when it is saved.
- Every other field, known or not, is kept unchanged.
- An error raises `Invalid` with the line the record starts on, its position, its `id` if it has one, and the reason, for example `line 3: record 2 (id b): editor must be a list of name objects`. Invalid JSON names the line the JSON parser stopped on.

## Writing

`dump(items)` writes one JSON array: `id` and `type` first in each record, every other key sorted, nested objects sorted too, two-space indent, UTF-8 characters written as they are (no `\u` escapes), and a final newline. The same records always give the same text.

## What is lossy

Nothing in the record is dropped. Key order and whitespace of the input are not kept, and a single object on input is written back as a one-element array.
