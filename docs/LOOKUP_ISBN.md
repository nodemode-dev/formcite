# Lookup by ISBN

FormCite can turn an ISBN into a book record. The code is `backend/app/lookup/isbn.py` with its helpers `isbn_digits.py` (check digits) and `isbn_map.py` (the catalogue answer to CSL-JSON). The module follows the lookup contract: `KIND = "isbn"`, `SERVICES = ("openlibrary",)`, `clean(value)` and `fetch(value)`.

Nothing is fetched unless a person or an agent asks for that ISBN. `clean` never touches the network.

## Sources

Every fact below comes from these pages, fetched on 2026-11-27:

- International ISBN Agency, *ISBN Users' Manual*, International Edition, 7th edition (2017), sections 5.1 (prefix element) and 5.5 (check digit), and Appendix 1 (check digit calculation): https://www.isbn-international.org/sites/default/files/ISBN%20International%20Users%20Manual%20-%207th%20edition_absolutely_final.docx
- International ISBN Agency, *ISBN Users' Manual*, 6th edition (2012), section 4.1 and Appendix 1, which say the same: https://www.isbn-international.org/sites/default/files/ISBN%20Manual%202012%20-corr.pdf
- Eric W. Weisstein, "ISBN", Wolfram MathWorld (last updated 25 November 2026), the independent second source for both check digits and for the ISBN-10 to ISBN-13 conversion: https://mathworld.wolfram.com/ISBN.html
- Open Library, "Open Library Books API": https://openlibrary.org/dev/docs/api/books
- Open Library, "Developer Center / APIs", the usage rules and rate limits: https://openlibrary.org/developers/api

## Check digits

`clean` strips an `ISBN`, `ISBN-10` or `ISBN-13` prefix (with or without a colon), spaces and hyphens, and reads a lower-case `x` as `X`. What is left must be 10 characters (nine digits, then a digit or `X`) or 13 digits.

- **ISBN-13.** The first element is the prefix made available by GS1; the manual names 978 and 979 (section 5.1). Each of the first 12 digits is multiplied alternately by 1 and 3; the check digit is 10 minus the remainder of the sum divided by 10, and 0 when that remainder is 0 (Appendix 1). MathWorld gives the same rule. A 13-digit value that starts with neither 978 nor 979 is refused.
- **ISBN-10.** The first nine digits are weighted 10 down to 2; the check digit makes the weighted sum of all ten a multiple of 11, and the value 10 is written `X` (MathWorld). The agency's current manuals describe only the 13-digit ISBN, so for this rule MathWorld is the one fetched source; its worked examples (`0-306-40615-2`, `0-309-09657-X`) give the same digits as `clean`.
- **Conversion.** A valid ISBN-10 becomes an ISBN-13 by putting 978 in front of its first nine digits and computing a new check digit (MathWorld). The canonical form FormCite keeps is these 13 digits, with no hyphens.
- **Hyphens are not added back.** Placing them needs the agency's table of registration group and registrant ranges, and FormCite does not guess them.

A wrong check digit is refused with a sentence that names it, for example: `'978-0-14-032872-2' is not a valid ISBN-13: its check digit is 2, but the first twelve digits need 1`.

## The service: Open Library

FormCite uses one book service, Open Library, registered as `openlibrary` on the host `openlibrary.org`. Its Books API needs no key and no account. No second book service is used.

`fetch(value)` cleans the value, then makes exactly one call:

`GET https://openlibrary.org/api/books?bibkeys=ISBN:<ISBN-13>,ISBN:<ISBN-10>&jscmd=data&format=json`

The ISBN-10 key is added only for a 978 ISBN (a 979 ISBN has no ISBN-10). The Books API takes several `ISBN:` keys in `bibkeys` and answers one object keyed by each key it found, so both forms of the number cost one call; the ISBN-13 is read first.

Why the `jscmd=data` form: it gives each author's name in the answer. The edition form `https://openlibrary.org/isbn/<ISBN>.json` gives author keys only, so each author would cost a second call, and it answers through a redirect to `/books/<id>.json`. The Books API page marks the `/api/books` endpoint as legacy and says it may be phased out; if it goes, the lookup has to move to the edition form and its extra author calls.

An ISBN the catalogue does not hold answers status 200 with no matching key (seen on a real call, not stated on the page); FormCite raises `NotFound`: `Open Library has no book with ISBN <13 digits>`.

## Mapping to CSL-JSON

Fields of the `jscmd=data` answer as the Books API page lists them, and where they go. The type is always `book`. A field the answer lacks is left out; nothing is filled in, and no author or year is ever made up.

| Open Library (`jscmd=data`) | CSL-JSON | notes |
| --- | --- | --- |
| `title`, `subtitle` | `title` | `Title: Subtitle`; with a subtitle, `title-short` is the title alone |
| `authors[].name` | `author` | a name with a comma splits there; else the last word is the family name and the rest the given name; a one-word name is `literal` |
| `publishers[].name` | `publisher` | several are joined with `; ` |
| `publish_places[].name` | `publisher-place` | several are joined with `; ` |
| `publish_date` | `issued` | as given: a year or an ISO date, `Mar 01, 2009`, `1 March 2009` and `March 2009` become date parts; any other text stays as raw text |
| `number_of_pages` | `number-of-pages` | written as text |
| `subjects[].name` | `keyword` | the first 10, joined with `; ` (a subject can hold a comma) |
| (the cleaned ISBN) | `ISBN` | the 13 canonical digits, not the catalogue's own identifiers |
| (fixed) | `source` | `Open Library` |
| `url` | not kept | a printed book's citation should not print a catalogue address |
| `identifiers`, `classifications`, `subject_places`, `subject_people`, `subject_times`, `excerpts`, `links`, `cover`, `ebooks`, `weight` | not kept | |

`edition` is not mapped: the `data` form does not list an edition field, and asking the edition form for it would cost a second call.

The record then goes through `app.record.normalize.normalize` and `validate`.

## What leaves the machine

One HTTPS request to `openlibrary.org`, made by `app.net` (the only code in FormCite that opens a connection) and written to its call log. It carries the ISBN (both forms for a 978 ISBN) in the address, and the net layer's `User-Agent`, which names FormCite, its version and the project address. Nothing about the person or the library is sent.

Open Library's usage rules ask callers to make requests on behalf of people, to cache, to use the API rather than pages, and not to bulk-download. Callers without identification get 1 request a second, and the page asks applications making "multiple calls per minute" to send a `User-Agent` with the application's name and a contact email or phone number, which raises the limit to 3 a second. FormCite calls only when asked and paces this service at one call a second. Its `User-Agent` carries a project address, and an email address only when a person has set a contact address (`./formcite cli network contact`; see `NETWORK.md`).

`FORMCITE_OFFLINE=1`, or turning the network or the `openlibrary` service off, stops the call before it is made: `fetch` raises `NetworkOff` and nothing leaves the machine. A wrong check digit is refused by `clean` before any call.

## Limits

- Catalogue records vary in quality. They are entered by many hands: dates come in several written forms, subjects mix languages, and a placeholder number can carry a real book's record (a real call for the ISBN-10 `9999999999` answered with a book). FormCite keeps what the catalogue says and does not correct it.
- Editions differ. An ISBN names one edition in one format, so the paperback, the hardback and an ebook of the same work give different records, possibly with different dates and page counts. FormCite does not merge them.
- Splitting a name on its last word is wrong for some names, such as an organisation or a family name of two words. Correct the record by hand when it is.
- Hyphens are not restored; the ISBN is stored as 13 digits.
