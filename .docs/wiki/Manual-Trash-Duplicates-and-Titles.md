# Manual: Trash, Duplicates and Needs a title

## Trash

**View, Trash** (Mod+3). **Library, Move to Trash** (Mod+Backspace) sends the selected item there; nothing leaves the trash on its own.

- **Restore** puts an item back where it was.
- **Delete for good** asks for a second click in the same row, and goes back to normal after 3 seconds.
- **Empty trash** removes everything after you confirm beside the button with **Delete all for good**; **Keep them** cancels.

A row leaves the list as you click, and comes back with a message if the engine refuses.

## Duplicates

**View, Duplicates** (Mod+2) lists sets of items that look like the same reference: the same DOI, or the same title, year and first author. Each set shows its members side by side with the fields that differ.

1. The oldest copy is kept unless you choose **Keep this one** on another.
2. Choose **Merge into the one kept**. The set leaves the list at once: the others go to the trash and the kept item is updated.

How sets are found is in `docs/DUPLICATES.md`.

## Needs a title

Entries imported without a title wait in **Needs a title**, under Trash; its count is hidden at zero. After an import that brought some in, a notice offers **Give them titles**.

1. Each row shows what is known, a title field and up to five suggestions built from the entry itself.
2. Pick a suggestion to edit it, or type your own, then press Enter (**Save**).
3. **Look it up** appears only for entries with a DOI, ISBN, arXiv id or PMID, and goes on the network only when clicked; **Look again** retries.

See `docs/TITLES.md`.

Related: [[User-Manual]] · [[Manual-Items-and-Library]]
