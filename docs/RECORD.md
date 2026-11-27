# The FormCite reference record

A reference in FormCite is one CSL-JSON object: the same object the store saves in `items.csl` (see `SCHEMA.md`) and that `app.store.items.create(conn, csl)` takes and `items.to_csl` gives back. The code for the record lives in `backend/app/record/`:

- `fields.py` · the field table below and the list of item types.
- `normalize.py` · `normalize(csl)` and `validate(csl)`.
- `formtxt.py` · `to_sources(items)` and `from_sources(sources)`, the two-way mapping to the `sources` a FormTxt document holds.

These are Python functions inside the engine. No route or command-line verb calls them yet.

## Item types

The CSL 1.0.2 types: `article`, `article-journal`, `article-magazine`, `article-newspaper`, `bill`, `book`, `broadcast`, `chapter`, `classic`, `collection`, `dataset`, `document`, `entry`, `entry-dictionary`, `entry-encyclopedia`, `event`, `figure`, `graphic`, `hearing`, `interview`, `legal_case`, `legislation`, `manuscript`, `map`, `motion_picture`, `musical_score`, `pamphlet`, `paper-conference`, `patent`, `performance`, `periodical`, `personal_communication`, `post`, `post-weblog`, `regulation`, `report`, `review`, `review-book`, `software`, `song`, `speech`, `standard`, `thesis`, `treaty`, `webpage`.

## Fields

Kinds: **text** is a string; **name** is a list of names, each `{"family", "given"}` or `{"literal"}` (an organisation), with optional `non-dropping-particle`, `dropping-particle` and `suffix`; **date** is `{"date-parts": [[year, month, day]]}` (a second group makes a range) or `{"raw": "..."}` when the text is not a plain date; **number** is held as text, such as `"12"` or `"101-119"`.

"Used by" says which types a form offers the field on. It never refuses a field on another type: CSL-JSON allows any variable on any item. Groups: **serial** is `article-journal`, `article-magazine`, `article-newspaper`, `periodical`, `review`, `review-book`; **in-book** is `chapter`, `entry`, `entry-dictionary`, `entry-encyclopedia`, `paper-conference`; **published** is `book`, `chapter`, `collection`, `dataset`, `entry-dictionary`, `entry-encyclopedia`, `manuscript`, `map`, `musical_score`, `pamphlet`, `paper-conference`, `report`, `software`, `standard`, `thesis`.

| CSL variable | kind | used by |
| --- | --- | --- |
| `title` | text | all |
| `title-short` | text | all |
| `container-title` | text | all |
| `container-title-short` | text | serial |
| `collection-title` | text | all |
| `author` | name | all |
| `editor` | name | all |
| `translator` | name | all |
| `container-author` | name | in-book |
| `collection-editor` | name | all |
| `director` | name | motion_picture, broadcast |
| `interviewer` | name | interview |
| `recipient` | name | personal_communication |
| `reviewed-author` | name | review, review-book |
| `issued` | date | all |
| `accessed` | date | all |
| `event-date` | date | paper-conference, event, speech, performance |
| `original-date` | date | all |
| `publisher` | text | all |
| `publisher-place` | text | all |
| `event-title` | text | paper-conference, event, speech, performance |
| `event-place` | text | paper-conference, event, speech, performance |
| `genre` | text | all |
| `medium` | text | all |
| `edition` | number | published |
| `volume` | number | all |
| `number-of-volumes` | number | published |
| `issue` | number | serial |
| `page` | number | all |
| `number-of-pages` | number | published |
| `number` | number | all |
| `collection-number` | number | all |
| `chapter-number` | number | in-book |
| `DOI` | text | all |
| `ISBN` | text | published |
| `ISSN` | text | serial |
| `PMID` | text | serial |
| `PMCID` | text | serial |
| `URL` | text | all |
| `language` | text | all |
| `abstract` | text | all |
| `note` | text | all |
| `keyword` | text | all |
| `source` | text | all |
| `archive` | text | all |
| `archive_location` | text | all |
| `call-number` | text | all |
| `license` | text | all |

Any other key in a record is kept as it is.

## Normalising

`normalize(csl)` returns a cleaned copy and never drops a value that holds anything; only empty strings, empty lists and nulls go.

- Names: a name given as text becomes `family` and `given` when it holds a comma (`"Smith, Jane A."`), else `literal`. A single name object is wrapped in a list. Parts are trimmed and empty parts removed.
- Dates: `"2019"`, `"2019-03"`, `"2019-03-14"`, a bare year number, or a `raw` holding one of those, become `date-parts` of whole numbers. Other raw text, such as `"forthcoming"`, stays as `raw`.
- DOI: a leading `https://doi.org/`, `http://dx.doi.org/` or `doi:` is removed and the DOI is lowercased.
- Pages: any dash between numbers becomes a plain hyphen with no spaces (`"101 – 119"` becomes `"101-119"`); several ranges stay, separated by commas.
- Whitespace: runs of spaces and line breaks become one space, and ends are trimmed. `abstract` and `note` keep their line breaks.

`validate(csl)` raises `Invalid` (the store's 422 error) with one plain sentence: an unknown type, a field that should be text and is not, a name with no family, given or literal part, a date that is not one or two `[year, month, day]` groups, or a DOI that does not start with `10.`. Run it after `normalize`.

## FormTxt's sources

FormTxt keeps a document's sources as an array in the document itself, `doc.sources`, read through `sourcesOf` and written through `saveSources`. The four built-in citation styles are `apa` (APA 7), `mla` (MLA 9), `chicago` (Chicago author-date) and `ieee` (IEEE), chosen by `doc.settings.citationStyle`. Files read, all in FormTxt:

- `frontend/src/editor/ext/refs/cite.ts` · `Source`, `Person`, `SOURCE_TYPES`, `STYLES`, `blankSource`, `cleanSource`, `reference`
- `frontend/src/editor/ext/refs/util.ts` · `sourcesOf`, `saveSources`, `styleOf`
- `frontend/src/editor/ext/refs/ops.ts` · `addSource`

FormTxt's backend holds no source code of its own: sources travel inside the saved document.

A FormTxt source has `id`, `type`, `authors` (a list of `{family, given}`) and these strings: `title`, `year`, `month`, `day`, `container`, `publisher`, `place`, `edition`, `volume`, `issue`, `pages`, `number`, `url`, `doi`, `accessed`. Every one is always present, `""` when blank.

### Types

| FormCite (CSL) | FormTxt | back to FormCite |
| --- | --- | --- |
| `book` | `book` | `book` |
| `chapter` | `chapter` | `chapter` |
| `article-journal` | `article` | `article-journal` |
| `article-newspaper` | `newspaper` | `article-newspaper` |
| `article-magazine` | `newspaper` | `article-newspaper` |
| `paper-conference` | `conference` | `paper-conference` |
| `webpage` | `website` | `webpage` |
| `post-weblog`, `post` | `website` | `webpage` |
| `report` | `report` | `report` |
| `thesis` | `thesis` | `thesis` |
| any other type | `book` | `book` |

FormTxt itself turns an unknown type into `book`, so `from_sources` does the same.

### Fields

| FormCite (CSL) | FormTxt | notes |
| --- | --- | --- |
| `id` | `id` | required both ways; FormTxt drops a source with no id |
| `title` | `title` | |
| `author` | `authors` | each name becomes `{family, given}` |
| `issued` | `year`, `month`, `day` | first date only; raw text goes into `year` |
| `container-title` | `container` | |
| `publisher` | `publisher` | for a thesis, the university |
| `publisher-place` | `place` | |
| `edition` | `edition` | |
| `volume` | `volume` | |
| `issue` | `issue` | |
| `page` | `pages` | |
| `number` | `number` | every type but `thesis` |
| `genre` | `number` | `thesis` only: FormTxt shows it as the degree, such as "PhD dissertation" |
| `URL` | `url` | |
| `DOI` | `doi` | |
| `accessed` | `accessed` | written as `YYYY-MM-DD`, or its raw text |

Both directions run `normalize`, so a record that has made one round trip comes back unchanged from a second.

### What does not survive the round trip

- Every CSL variable not in the field mapping above: `title-short`, `container-title-short`, `collection-title`, `event-date`, `original-date`, `event-title`, `event-place`, `medium`, `number-of-volumes`, `number-of-pages`, `collection-number`, `chapter-number`, `ISBN`, `ISSN`, `PMID`, `PMCID`, `language`, `abstract`, `note`, `keyword`, `source`, `archive`, `archive_location`, `call-number`, `license`, and any key outside the field table.
- Every name role but `author`: `editor`, `translator`, `container-author`, `collection-editor`, `director`, `interviewer`, `recipient`, `reviewed-author`.
- `genre` on any type but `thesis`, and `number` on a thesis.
- A `literal` name comes back as `family` (an organisation keeps its whole name, in the family part).
- `non-dropping-particle` is joined to the front of `family` and `dropping-particle` to the end of `given` (`van` plus `Gogh` comes back as family `van Gogh`). `suffix` is dropped.
- A date range keeps only its first date. A `literal` date and the `circa` and `season` keys are dropped. A season held as month 13 to 21 comes back, but FormTxt's styles print it as a bare number.
- Types collapse as in the type table: `article-magazine` comes back as `article-newspaper`, `post` and `post-weblog` as `webpage`, and every type FormTxt lacks as `book`.
- A mapped text field held as a list of strings comes back as one string, joined with spaces. A number such as a volume always comes back as text.
- On load FormTxt's own `cleanSource` cuts every text field to 500 characters, a name part to 120 characters, and the author list to 50 names. `to_sources` does not cut; FormTxt does when it opens the document.
