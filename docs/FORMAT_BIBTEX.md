# BibTeX format

Module: `backend/app/formats/bibtex.py` (with `bibtex_lex.py`, `bibtex_names.py`, `bibtex_text.py`, `bibtex_map.py` beside it). Name `bibtex`, extensions `.bib` and `.bibtex`. `parse(text)` returns CSL-JSON dicts the store takes; `dump(items)` writes BibTeX text. A malformed file raises `Invalid` with a message that starts `BibTeX line N:`.

## Sources

The behavior was written from two fetched sources, not from another program's parser.

1. **BibTeXing** by Oren Patashnik (`btxdoc.tex`, BibTeX 0.99b documentation), fetched from CTAN at `https://mirrors.ctan.org/biblio/bibtex/base/btxdoc.tex`. Taken from it: the standard entry types and their required and optional fields; the standard field list; `@STRING` macros and `#` concatenation; `@PREAMBLE`; `@COMMENT` and the rule that text outside an entry is a comment; entries delimited by braces or parentheses; the three-letter month macros and putting a day in the month field (`month = jul # "~4,"`); braces to protect case; and the name rules: names separated by `and`, the four parts First, von, Last and Jr, the three forms "First von Last", "von Last, First", "von Last, Jr, First", a von token being one whose first letter at brace level 0 is lower case, and a single token always being Last.
2. **The BibTeX Format** at `https://www.bibtex.org/Format/`, an independent reference page. Taken from it and checked against the first source: the same entry type table (required and optional fields), that entry types and field names are case-insensitive, that a trailing comma after the last field is allowed, that a literal `"` inside a quoted value must sit in braces, that a corporate author needs a second pair of braces (`{{World Health Organization}}`), that `and others` means "et al.", and that fields a style does not know (such as `abstract` and `keywords`) are kept in the file and ignored by classic styles. It also names `@online` as a newer, non-classic entry type.

Neither source defines `doi`, `url`, `isbn`, `issn`, `urldate`, `language` or `@online` field contents for classic BibTeX; FormCite reads and writes them because they are common in `.bib` files, and the mapping below is its own choice.

## Reading

- Text outside an `@` block is ignored. `@comment` skips one balanced block. `@preamble` is read and dropped. `@string` defines a macro usable in later values; `jan` to `dec` are predefined.
- A value is a braced group, a quoted string, a bare number or a macro name, joined with `#`.
- Names: see the rules above. von becomes `non-dropping-particle`, Jr becomes `suffix`, a single fully braced name becomes `literal`.
- LaTeX to Unicode: accent commands `\' \` \^ \" \~ \= \. \u \v \H \c \k \r \d \b` (braced or bare, also on `\i` and `\j`), the letters `\ss \o \O \ae \AE \oe \OE \aa \AA \l \L \i \j \dh \DH \th \TH \ng \NG`, the escapes `\& \% \$ \# \_ \{ \}`, `\textasciitilde` and `\~{}` to a tilde, `\textasciicircum` and `\^{}` to a caret, `--` and `---` to the en and em dash, TeX quotes to curly quotes, `~` to a space, `\emph`, `\textit`, `\textbf` and similar style commands dropped around their text. Protective braces are then removed.
- `pages` is written to CSL `page` with a single hyphen between numbers.

## Mapping

| BibTeX type | CSL type | written back as |
| --- | --- | --- |
| article | article-journal | article |
| book | book | book |
| booklet | pamphlet | booklet |
| inbook | chapter | inbook (no container) |
| incollection | chapter | incollection (with container) |
| inproceedings, conference | paper-conference | inproceedings |
| proceedings | book | book |
| manual | report | techreport |
| phdthesis | thesis, genre "PhD thesis" | phdthesis |
| mastersthesis | thesis, genre "Master's thesis" | mastersthesis (genre contains "master") |
| techreport | report | techreport |
| misc | document | misc |
| unpublished | manuscript | unpublished |
| online, electronic, www | webpage | online |
| any other type | document | misc |

| BibTeX field | CSL variable | note |
| --- | --- | --- |
| author, editor | author, editor | name lists |
| title | title | |
| journal | container-title | written back as `journal` on an article |
| booktitle | container-title | written back as `booktitle` elsewhere |
| publisher, school, institution, organization | publisher | first present wins; written back as `school` for theses, `institution` for reports, else `publisher` |
| address | publisher-place | |
| volume | volume | |
| number | issue on an article, number elsewhere | |
| pages | page | `--` on write |
| edition | edition | |
| series | collection-title | |
| chapter | chapter-number | |
| type | genre | |
| year, month | issued `date-parts` | non-numeric year becomes `raw`; a day in the month field is kept |
| urldate | accessed | `YYYY-MM-DD` |
| doi, url, isbn, issn | DOI, URL, ISBN, ISSN | braces and escapes removed, no LaTeX conversion |
| keywords | keyword | split on `,` or `;`, joined with ", " |
| abstract, note, annote, language | abstract, note, annote, language | |
| howpublished | medium | |
| the entry key | citation-key | |

## Writing

`dump` writes fields in this order: author, editor, title, journal, booktitle, chapter, edition, series, volume, number, pages, publisher, school, institution, address, type, howpublished, year, month, doi, isbn, issn, url, urldate, language, keywords, abstract, note, annote. Every value is braced; month is the bare macro (`jan # "~4"` with a day). Names use the comma form, and a family name with a space is braced. Unicode stays Unicode; only `\ & % $ # _ { } ~ ^` are escaped, the last two as `\textasciitilde{}` and `\textasciicircum{}`; `doi`, `url`, `isbn` and `issn` are written as they are. The key is the ASCII-folded first author (or editor) family name, the year and the first title word, lowercase (`knuth1984literate`); when several items share that stem, each gets a letter suffix in list order (`knuth1984literatea`, `knuth1984literateb`). A record that carries its own `citation-key` keeps it instead, when the key is made only of letters, digits and `_ : . + / -` and no other record in the same export has the same one.

## What is lossy

- The original citation key survives only when it is well formed and unique in the export (see Writing); otherwise `dump` makes a new key and `citation-key` changes on a round trip.
- `@string` and `@preamble` content, and comments: expanded or dropped on read, never written.
- `and others`: dropped, so "et al." is lost.
- `crossref` is not resolved and, like every field not in the table (`key`, `eprint` and the rest), is dropped on read.
- Case protection: braces are removed on read and not written back, so a style may change the case of an acronym.
- LaTeX commands outside the list above stay as typed; math stays as typed.
- A bare `~` becomes a plain space (not a no-break space).
- Types that share a CSL type come back as one: `inbook` and `incollection` are told apart only by a container title; `proceedings` comes back as `book`, `manual` as `techreport`, `conference` as `inproceedings`, `electronic` and `www` as `online`; any CSL type not in the first table is written as `misc`.
- `organization` beside `publisher` is dropped; `organization` alone becomes `publisher`.
- CSL variables with no row in the table (for example `translator` or `container-title-short`) are not written, and a `container-title` on a type that is written as `misc`, `online`, `book` or `techreport` comes back in `booktitle`.
- A month the reader cannot understand is dropped; the year is kept.
