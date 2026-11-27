# The FormCite window

The window is the library seen by a person: your references in three panes, with the tools to add, tidy and open them. Everything it does goes through the local engine, the same one the command line and agents use, so a change made in one place shows up in the others.

## Layout

A title bar sits at the top with the **Add** button. Under it is a row of views: **Items**, **Duplicates**, **Trash**, **Connections** and **Preferences**. A status bar runs along the bottom: on the left whether the engine is reachable, on the right how many items the item list holds.

The **Items** view has three panes side by side.

### Library pane (left)

- **All items** shows every item that is not in the trash. **Unfiled** shows the items that belong to no collection. Each entry has its count beside it.
- **Collections** is a tree. Click a collection to list its items. You can create a collection, rename it and delete it in place, without a dialog. Deleting a collection does not delete its items.
- **Tags** lists every tag. Click one to list the items that carry it. A tag can be renamed or deleted from here.
- The entry you are looking at stays marked.

### Item list (middle)

- Columns: title, creator, year, type and date added. Click a column head to sort by it, click again to reverse.
- The search box filters the list by words in titles, creators, container titles, abstracts, notes and tags.
- Click a row or use the arrow keys to select it. The list stays smooth with thousands of items: only the rows on screen exist, and scrolling rewrites them.
- The creator column shows the first author, "A and B" for two authors, or "A et al." for more. Items with no year sort after the rest.

### Detail pane (right)

- Shows the selected item: type, title, creators, date, container, volume, issue, pages, DOI, URL, abstract, tags, attachments and notes.
- Edit a field and leave it (or press Enter) to save that one field. Escape puts the old value back.
- Add a tag by typing it, remove one with its remove button.
- **Move to trash** asks you to confirm in place, then sends the item to the trash.

## Adding references

The **Add** button opens a dialog with three ways in:

- **By identifier.** Paste a DOI, an arXiv id, an ISBN or a PubMed ID. FormCite looks it up and shows what it found before you add it, and says plainly when the item is already in your library. Looking something up is the only time FormCite goes on the network, and only when you ask.
- **Import.** Paste text or pick a file in BibTeX, RIS or CSL-JSON. The format can be picked or left for FormCite to recognise.
- **Export.** Save the items you are looking at in one of those formats.

You can also drop PDF files anywhere on the window. FormCite reads each one, finds its identifier, looks it up and attaches the file to the new item. Other files that FormCite can import are imported.

When the network is switched off, or the one service a lookup needs is off, the dialog says so in the engine's own words and nothing is added.

## Trash

The **Trash** view lists the items you have moved to the trash. Each row has **Restore**, which puts the item back where it was, and **Delete for good**. **Empty trash** removes everything in it after you confirm in the same row. Nothing leaves the trash on its own.

## Duplicates

The **Duplicates** view lists sets of items that look like the same reference: the same DOI, or the same title, year and first author. Each set shows its members side by side with the fields that differ. Choose the one to keep and press **Merge**: the others are folded into it, keeping their tags, collections, notes and attachments.

## Preferences

- **Appearance:** the theme and the accent colour.
- **Network:** the master switch for every outbound service, a switch for each service with what it is for, the contact address sent to services that ask for one, and the recent calls FormCite made.
- **Libraries:** the libraries on this computer, which one is open, switching to another, and creating a new one.

Each switch saves itself as soon as you change it.

## Opening attachments

An attachment listed in the detail pane has an **Open** action. FormCite opens the stored file (or, for a linked file, the file where it lives) in the system's own viewer: `xdg-open` on Linux, `open` on macOS, the default program on Windows.

Opening in FormPDF is not available yet. FormCite looks for a FormPDF install (the `FORMCITE_FORMPDF_APP` setting, or `FormPDF.app` in Applications on macOS) and reports whether it found one, but FormPDF can not yet accept a file from another app without its own window key, so the system viewer is used either way. The answer to the open request says which viewer was used and why.

Only the window can open files: the request is refused without the window's key.

## For developers

The item list reads `GET /api/library/rows` (`scope` all, unfiled, collection, tag or batch, with `id` for the last three; `q`; `sort` title, creator, year, type, added or updated; `desc`; `offset`; `limit` up to 500) and `GET /api/library/rows/{id}` for one row. Each row is `{id, type, title, creator, year, container, added, updated, attachments, tags}`. Opening an attachment is `POST /api/library/attachments/{id}/open`, answering `{id, path, opened_with, formpdf: {found, path, used, reason}}`.
