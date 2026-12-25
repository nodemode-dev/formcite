# FormCite database schema

Schema version: **2** (migrations `0001_library.sql` and `0002_match_keys.sql` in `backend/app/store/migrations/`).

The library is one SQLite file. It runs in WAL mode, so next to it you may see `-wal` and `-shm` files: copy all three together, or close the app first. Open it read-only in any SQLite tool or spreadsheet program that takes an SQL query.

Conventions used everywhere:

- Ids are 10 lowercase base32 characters, for example `mixfsoake6`.
- Times are UTC in ISO 8601, for example `2026-11-27T03:43:48Z`.
- An item in the trash has a time in `items.trashed_at`. Leave those out with `WHERE trashed_at IS NULL`.
- The full record of each item lives in `items.csl` as CSL-JSON text. Every other item column is copied out of it when the item is saved, so they always agree. If they ever differ, `csl` wins.

## schema_version

One row per migration applied.

| column | meaning |
| --- | --- |
| version | migration number |
| applied_at | when it ran |

## items

One row per bibliographic record: a paper, a book, a web page.

| column | meaning |
| --- | --- |
| id | the item id |
| type | CSL type, such as `article-journal`, `book`, `webpage` |
| title | title, copied from the CSL `title` |
| container_title | journal, book or site the item sits in (CSL `container-title`) |
| issued | publication date as text: `2017`, `2017-12` or `2017-12-04`, or the raw text given |
| year | publication year as a number, empty when unknown |
| doi | DOI |
| isbn | ISBN |
| url | URL |
| abstract | abstract text |
| first_creator | family name (or literal name) of the first author, used for sorting |
| csl | the whole CSL-JSON object, the source of truth |
| batch_id | the import batch it came in with, empty when added by hand |
| created_at | when it was added |
| updated_at | when it, its tags, notes or attachments last changed |
| trashed_at | when it was moved to the trash, empty when not in the trash |

## creators

People and organizations on an item, one row per name, copied from the CSL name lists.

| column | meaning |
| --- | --- |
| item_id | the item |
| role | CSL name role: `author`, `editor`, `translator`, `container-author` and so on |
| position | order within that role, starting at 0 |
| family | family name |
| given | given name |
| literal | a single name used as is, such as an organization |

## collections

Folders. They nest, and each level has its own order.

| column | meaning |
| --- | --- |
| id | the collection id |
| parent_id | the collection it sits inside, empty at the top level |
| name | name |
| position | order among its siblings, starting at 0 |
| created_at | when it was made |

Deleting a collection deletes the collections inside it, never the items.

## collection_items

Which items are in which collections. An item can be in any number.

| column | meaning |
| --- | --- |
| collection_id | the collection |
| item_id | the item |
| position | order inside the collection |
| added_at | when it was put there |

## tags

| column | meaning |
| --- | --- |
| id | the tag id |
| name | tag text, unique without regard to letter case |
| created_at | when it was first used |

## item_tags

| column | meaning |
| --- | --- |
| item_id | the item |
| tag_id | the tag |

## notes

Markdown notes, any number per item.

| column | meaning |
| --- | --- |
| id | the note id |
| item_id | the item |
| body | Markdown text |
| created_at | when it was written |
| updated_at | when it last changed |

## relations

Links from one item to another.

| column | meaning |
| --- | --- |
| from_id | the item the link starts from |
| to_id | the item it points to |
| kind | `cites` (from cites to) or `related` |
| created_at | when it was made |

## attachments

Files attached to an item. The database holds only these facts; the files themselves sit in the library folder (or stay where they were, for links).

| column | meaning |
| --- | --- |
| id | the attachment id |
| item_id | the item |
| sha256 | SHA-256 of the file content |
| name | file name shown to the user |
| mime | media type, such as `application/pdf` |
| size | size in bytes |
| mode | `copy` (copied into the library), `move` (moved into it) or `link` (left in place) |
| rel_path | path inside the library folder, for `copy` and `move` |
| source_path | where the file came from, and for `link` where it still is |
| created_at | when it was attached |

## batches

One row per import run, so a whole import can be found or undone together.

| column | meaning |
| --- | --- |
| id | the batch id |
| source | where it came from, such as `manual`, `bibtex`, `csl-json` |
| label | optional label |
| created_at | when it ran |

## saved_searches

Searches kept by name. They hold rules, not results, so they always show the current matches.

| column | meaning |
| --- | --- |
| id | the search id |
| name | name |
| rules | JSON: `{"match": "all" or "any", "rules": [{"field": ..., "op": ..., "value": ...}]}` |
| created_at | when it was made |
| updated_at | when it last changed |

Fields: `text`, `title`, `container_title`, `abstract`, `doi`, `url`, `creator`, `tag`, `collection`, `type`, `year`, `added`, `has_attachment`, `has_note`. Ops: `contains`, `is`, `is_not`, `gte`, `lte`.

A `creator` rule with `is` or `is_not` compares the family name, the whole name or an organization's name; with `contains` it looks for the letters anywhere in the name. A `tag` rule compares the tag's name. `collection` takes a collection id, and `has_attachment` and `has_note` take true or false; these three refuse `gte` and `lte`. `year` needs a whole number. A value is one text, number, true or false; only `text` reads the words of a list. These checks apply when rules are given or changed: a search saved before 0.20.2 with `gte` or `lte` on one of the three keeps running, reads them as `is`, and can be renamed or deleted as it is.

## match_keys

Added in schema version 2. One row per item, holding the keys duplicate detection compares (the rules are in DUPLICATES.md). The app fills and refreshes it at the start of every duplicate check, so a row can be missing or behind until then; do not treat it as complete.

| column | meaning |
| --- | --- |
| item_id | the item id |
| doi_key | the DOI without a resolver prefix, lowercased; empty when the item has no usable DOI |
| title_key | folded title, year and folded first author joined with `\|`; empty without a title or a year |
| source | the title, year, DOI and first creator the keys were made from, used to spot a stale row |

Items sharing a DOI key, leaving out the trash:

```sql
SELECT m.doi_key, group_concat(i.id, ', ') AS items
FROM match_keys m
JOIN items i ON i.id = m.item_id
WHERE i.trashed_at IS NULL AND m.doi_key IS NOT NULL
GROUP BY m.doi_key
HAVING COUNT(*) > 1;
```

## items_fts

The full-text index (SQLite FTS5) behind search. One row per item not in the trash, with columns `item_id`, `title`, `creators`, `container_title`, `abstract`, `notes` and `tags`. The app rewrites an item's row in the same transaction as every change, so you never need to touch it. It is not meant for spreadsheets.

## changes

Added in schema version 3. Triggers on items, item_tags, tags, collections, collection_items, notes, attachments, relations and saved_searches add one row for every write, whoever makes it: the engine, `./formcite cli`, the stdio MCP server, an import or a direct SQLite write. The open window reads it through `GET /api/changes/stream` to show those changes live. The last 5000 rows are kept. Never write to it, or to `change_origin`, yourself.

| column | meaning |
| --- | --- |
| seq | the change sequence, rising by one per row |
| kind | `item.add`, `item.edit`, `item.trash`, `item.restore`, `item.delete`, `tag.add`, `tag.remove`, `tag.edit`, `tag.delete`, `collection.add`, `collection.edit`, `collection.delete`, `collection.file`, `collection.unfile`, `note`, `attachment`, `relation` or `search` |
| item_id | the item the change touched, when there is one |
| ref_id | the tag, collection, note, attachment, related item or saved search |
| origin | `window` for the window's own requests, `agent` for any other engine request, empty for another process |

`change_origin` is a one-row table the engine sets inside a write transaction and clears before it commits, so the triggers can stamp the origin.

## Example queries

Every item not in the trash, with its first author and year:

```sql
SELECT id, title, first_creator, year, container_title, doi
FROM items
WHERE trashed_at IS NULL
ORDER BY first_creator, year;
```

Every item with its tags in one cell:

```sql
SELECT i.title, i.year, group_concat(t.name, '; ') AS tags
FROM items i
LEFT JOIN item_tags it ON it.item_id = i.id
LEFT JOIN tags t ON t.id = it.tag_id
WHERE i.trashed_at IS NULL
GROUP BY i.id
ORDER BY i.title;
```

Every attached file, with the item it belongs to:

```sql
SELECT i.title, a.name, a.mime, a.size, a.mode, a.rel_path, a.source_path
FROM attachments a
JOIN items i ON i.id = a.item_id
ORDER BY i.title, a.name;
```
