# RIS in FormCite

Module: `backend/app/formats/ris.py` (`NAME = "ris"`, `EXTENSIONS = (".ris",)`, `parse(text)`, `dump(items)`), with `ris_reader.py`, `ris_types.py`, `ris_tags.py` and `ris_values.py` beside it. RIS is read into CSL-JSON dicts, the record the library stores, and written back from them.

## Sources

The tag set and reference types were taken from two fetched documents, not from memory, and no other program's parser was read.

- RefDB handbook, version 0.9.6, section 7.1 "Writing RIS datasets" (refdb.sourceforge.net/manual-0.9.6/sect1-ris-format.html). Taken from it: the line syntax (two capital letters, two spaces, a hyphen, a space), `TY` first and `ER` last with the other tags in any order, author order being significant, the 35 reference types, and the meaning of `TI`, `T2`, `T3`, `AU`/`A1`, `A2`/`ED`, `A3`, `PY`/`Y1`, `Y2`, `N1`, `N2`/`AB`, `KW`, `SP`, `EP`, `JO`, `JF`, `J1`, `J2`, `VL`, `IS`, `CY`, `PB`, `SN`, `UR`, `ID`, the `Lastname,First,Suffix` name form and the `YYYY/MM/DD/otherinfo` date form.
- Citavi 6 manual, "Importing a RIS File" (www1.citavi.com/sub/manual6/en/importing_a_ris_file.html). Used to confirm the same type list and the tags above, and taken from it: `DO` (DOI), `ET` (edition), `CP` beside `CY` (place), `JA` beside `JO` and `JF` (journal), `BT` (title or parent title).
- `DA` appears in neither page. It is read as a fallback publication date because it appears in a sample record in the gris RIS specification page found in the same search; that is a single source, so `DA` is only read, never written.

## Syntax accepted

- A record runs from `TY  - type` to `ER  - `. Blank lines between and inside records are ignored.
- A line that is not a tag line inside a record continues the field above it, joined with one space.
- Repeated tags are kept in order for names (`AU`, `A1`, `A2`, `ED`, `A3`), keywords (`KW`) and notes (`N1`). For every other tag the first value wins.
- A UTF-8 byte-order mark and Windows (CRLF) or old Mac (CR) line ends are accepted.
- Errors raise `Invalid` naming the line: text before the first `TY`, a tag outside a record, a second `TY` before `ER`, `ER` without `TY`, `TY` with no type, a record with no `ER`.

## Reference types

| RIS | CSL on read | | CSL | RIS on write |
| --- | --- | --- | --- | --- |
| ABST | article-journal | | article-journal | JOUR |
| ADVS | motion_picture | | article-magazine | MGZN |
| ART | graphic | | article-newspaper | NEWS |
| BILL | bill | | bill | BILL |
| BOOK | book | | book | BOOK |
| CASE | legal_case | | chapter | CHAP |
| CHAP | chapter | | dataset | DATA |
| COMP | software | | document, article | GEN |
| CONF | paper-conference | | graphic | ART |
| CTLG | document | | hearing | HEAR |
| DATA | dataset | | legal_case | CASE |
| ELEC | webpage | | legislation | STAT |
| GEN | document | | manuscript | UNPB |
| HEAR | hearing | | map | MAP |
| ICOMM | personal_communication | | motion_picture | MPCT |
| INPR | article-journal | | musical_score | MUSIC |
| JFULL | periodical | | pamphlet | PAMP |
| JOUR | article-journal | | paper-conference | CONF |
| MAP | map | | patent | PAT |
| MGZN | article-magazine | | periodical | JFULL |
| MPCT | motion_picture | | personal_communication | PCOMM |
| MUSIC | musical_score | | report | RPRT |
| NEWS | article-newspaper | | software | COMP |
| PAMP | pamphlet | | song | SOUND |
| PAT | patent | | thesis | THES |
| PCOMM | personal_communication | | webpage, post, post-weblog | ELEC |
| RPRT | report | | any other CSL type | GEN |
| SER | book | | | |
| SLIDE | graphic | | | |
| SOUND | song | | | |
| STAT | legislation | | | |
| THES | thesis | | | |
| UNBILL | bill | | | |
| UNPB | manuscript | | | |
| VIDEO | motion_picture | | | |
| anything else | document | | | |

## Tags

Written in this order, one record per item, records separated by a blank line.

| RIS tag on write | also read from | CSL field |
| --- | --- | --- |
| TY | | `type` (table above) |
| ID | | `citation-key` |
| TI | T1; BT for BOOK, SER, UNPB | `title` |
| AU | A1 | `author` |
| A2 | ED | `editor` |
| A3 | | `collection-editor` |
| PY | Y1; DA when neither is present | `issued` |
| ET | | `edition` |
| JF for JOUR, MGZN, NEWS, JFULL, INPR, ABST; T2 for other types | T2, JF; BT for other types | `container-title` |
| JO | JA, J1, J2 | `container-title-short` (also `container-title` when no full name came) |
| T3 | | `collection-title` |
| VL | | `volume` |
| IS | | `issue` |
| SP and EP | | `page` as `start-end` |
| CY | CP | `publisher-place` |
| PB | | `publisher` |
| SN | | `ISBN` (10 or 13 digits) or `ISSN` (8); other lengths by type: ISBN for BOOK, SER, UNPB, CHAP, else ISSN |
| DO | | `DOI` |
| UR | | `URL` |
| N2 | AB | `abstract` |
| KW, one per keyword | | `keyword`, joined with ", " |
| N1, one per line | | `note`, joined with a newline |
| ER | | end of record |

Names: `Family, Given` and `Family, Given, Suffix` become `family`, `given`, `suffix`; a name with no comma becomes `literal` (an organization). On write, particles are joined to the family or given name.

Dates: `YYYY/MM/DD/other` becomes `date-parts` with as many parts as are numbers in range (month 1 to 12, day 1 to 31), so `2020/13/05` and `2020/00/00` keep the year alone; a value with no usable year keeps its text as `raw`. On write a date is always `YYYY///`, `YYYY/MM//` or `YYYY/MM/DD/`, and a raw or literal date is written as `///text`.

## What is lossy

- Any CSL field not in the table is dropped on write: translators and other name roles, `accessed`, `language`, `number`, `genre`, and every custom field.
- An item with both `ISBN` and `ISSN` writes two `SN` lines; on read each goes by its length, and a value of another length goes by type.
- On read, tags not in the table are dropped: `Y2`, `U1` to `U5`, `M1` to `M3`, `L1` to `L4`, `AD`, `AV`, `RP` and others. Repeats of single-valued tags after the first are dropped, so only the first `UR` survives.
- Several RIS types share one CSL type (ADVS, MPCT and VIDEO all read as `motion_picture`; SER reads as `book`), so the original type is not restored on write.
- Date `otherinfo` after a numeric date is dropped, and so is a month or day out of range; `season` and `circa` are not written.
- A keyword containing ", " splits into two keywords on the next write. Line breaks inside a value become spaces.
- A name with a particle (`van`, `de`) or a `comma-suffix` is flattened into the family or given text.
- Character encoding is not declared by RIS. FormCite reads and writes UTF-8.
