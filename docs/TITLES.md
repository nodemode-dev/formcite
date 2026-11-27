# Entries without a title

An import never refuses an entry because it has no title. After the import, FormCite asks for a title, entry by entry: type one, or pick one of up to five suggestions built from what the entry already holds.

## Where it shows

- The window has a view **Needs a title** under Trash. Its count sits beside the name and is hidden at zero.
- After an import that brought in untitled entries, one notice says "N imported entries need a title" with a button that opens the view.
- Each row shows what is known (creators, year, container, attached file name), a title field and up to five suggestion buttons. A long suggestion is cut with an ellipsis; its full text and its reason are in the button's tooltip.
- Picking a suggestion fills the field and puts the cursor there, so you can edit before saving. Enter saves. The row leaves at once; if the engine refuses, it comes back with the reason.
- An empty title is not saved.
- Keyboard: Tab from the field to the suggestions, Left and Right between suggestions, Enter to pick.

## Suggestions

Built only from the entry itself, with no network call, best first, near-duplicates (case and punctuation) dropped, never empty, at most five, fewer rather than filler:

1. a short title field (`title-short`)
2. the first sentence of the abstract, cut at a word boundary
3. an attached file's name, cleaned (extension, underscores, hashes, `final`, `v2`, `draft` and similar removed, capitalised)
4. an `event-title`, `collection-title` (series) or book title field that differs from the container
5. the container with the year ("Journal of Marine Ecology, 2021")
6. the first sentence of a note
7. the first creator's family name with year and type ("Okafor 2019, article")
8. the publisher or institution with the type, when there is no creator
9. the import's citation key, spaced out, unless it only repeats name and year or is a placeholder

## Look it up

When the entry has a DOI, ISBN, arXiv id or PMID, a **Look it up** button asks the matching lookup service for the title, only when clicked. It obeys the network switches. The answer appears as one more choice, labelled with the service's name.

## Command line

    ./formcite cli titles list [--limit N] [--offset N]
    ./formcite cli titles suggest ID
    ./formcite cli titles set ID "A title"

`suggest` prints the suggestions with their reasons on stderr and the JSON on stdout. `set` refuses an empty title.

## Engine

- `GET /api/library/untitled?limit=&offset=` · `{total, limit, offset, items: [{id, type, creators, year, container, identifiers, files, added, batch_id}]}`
- `GET /api/library/items/{id}/title-suggestions` · `{id, suggestions: [{title, reason}], identifiers}`
- `POST /api/library/items/{id}/title-lookup` · `{id, title, service, reason}`, 422 when there is no identifier or the network is off
- The title is set with `PATCH /api/library/items/{id}` and `{fields: {title}}`.
