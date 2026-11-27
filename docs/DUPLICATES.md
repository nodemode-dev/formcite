# Duplicates

FormCite finds items in a library that describe the same work and lets you merge them into one. The same rules run when a file is imported, so the import can skip a record the library already holds.

## When two items match

Two items match when either rule holds. Items in the trash never match anything.

1. **Same DOI.** The DOI is compared after removing a resolver prefix (`https://doi.org/`, `http://dx.doi.org/`, `doi.org/`, `doi:`) and lowercasing it. A DOI that does not start with `10.` and contain a slash is ignored.
2. **Same title, year and first author.** Used only when the DOI rule finds nothing. All three must agree after folding:
   - the title: case folded, accents removed, punctuation and markup dropped, spaces collapsed, and one leading article (`the`, `a`, `an`, `le`, `la`, `les`, `l`, `der`, `die`, `das`, `el`, `los`, `las`) dropped when more words follow;
   - the year of publication, as a number;
   - the first author's family name (or full name, for a name given as one piece), folded the same way as the title. With no author, the first creator in any role is used; with no creator at all, two items still match if title and year agree.

   An item with no title or no year never matches by this rule. Two items that carry different DOIs never match by this rule either: different DOIs mean different works.

## Examples

| first item | second item | match? |
| --- | --- | --- |
| DOI `10.48550/arXiv.1706.03762` | DOI `https://doi.org/10.48550/ARXIV.1706.03762` | yes, same DOI |
| Über die Elektrodynamik bewegter Körper · Einstein · 1905 | Uber die elektrodynamik, bewegter Korper! · Einstein, A. · 1905 | yes, same title, year and author |
| The Origin of Species · Darwin · 1859 | Origin of species · Darwin · 1859 | yes, the leading article is dropped |
| Über die Elektrodynamik bewegter Körper · Einstein · 1905 | the same title and author, 1906 | no, the year differs |
| A Study · Smith · 2020 | A Study · Smyth · 2020 | no, the author differs |
| A Study · Smith · 2020 · DOI `10.1/a` | A Study · Smith · 2020 · DOI `10.1/b` | no, the DOIs differ |
| A Study · Smith (no year) | A Study · Smith (no year) | no, a year is needed |

## Groups

A group is every set of items that match each other, directly or through a shared match: if A and B share a DOI and B and C share a title, year and author, A, B and C form one group. Each group is listed once, oldest item first.

## Merging

You pick the item to keep and the items to merge into it. In one step, all or nothing:

- every field the kept item lacks is filled from the others, in the order you named them; fields the kept item already has stay as they are;
- tags, collection memberships, notes, attachments and links to other items move to the kept item (files on disk stay where they are);
- the other items go to the trash, so a mistaken merge can be undone by restoring them.

The answer lists the fields filled (and where each came from), and the tags, collections, notes, attachments and links that moved.

## Where to use it

Command line:

```
./formcite cli duplicates list
./formcite cli duplicates merge KEEP OTHER [OTHER...]
```

Engine routes, under `/api/library`:

- `GET /duplicates` lists the groups.
- `POST /duplicates/check` with `{"csl": {...}}` lists the items a CSL-JSON record would match.
- `POST /duplicates/merge` with `{"keep": "ID", "others": ["ID", ...]}` merges.

The two POST routes need the window key (`x-formcite-window-key`), like every other change.

## How it is stored

Each item's two keys live in the `match_keys` table (see SCHEMA.md). The table is brought up to date at the start of each duplicate check, so an existing library is filled the first time it is checked after the upgrade.
