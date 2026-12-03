# The FormCite window

The window is the library seen by a person: your references in three panes, with the tools to add, tidy and open them. Everything it does goes through the local engine, the same one the command line and agents use, so a change made in one place shows up in the others.

## Layout

A title bar sits at the top with the **Add** button. Under it is a row of views: **Items**, **Duplicates**, **Trash**, **Connections** and **Preferences**. A status bar runs along the bottom: on the left whether the engine is reachable, on the right how many items the item list holds.

The **Items** view has three panes side by side.

### Library pane (left)

- **All items** shows every item that is not in the trash. **Unfiled** shows the items that belong to no collection. Each entry has its count beside it.
- **Collections** is a tree. Click a collection to list its items. You can create a collection, rename it and delete it in place, without a dialog. Each collection row also has a plus button, **New subcollection**, that adds a collection inside it. Deleting a collection does not delete its items. The row (and the collections inside it) is hidden at the click and comes back if the engine refuses; if the focus was on it, the focus moves to the next row at the same or a shallower level, or the one above.
- The tree works from the keyboard: the up and down arrows move between visible rows, Home and End jump to the first and last, the right arrow opens a collection (and a second press moves into it), the left arrow closes it (or moves to its parent), and Enter or Space picks the row.
- **Tags** lists every tag. Click one to list the items that carry it. A tag can be renamed or deleted from here.
- The entry you are looking at stays marked.

### Item list (middle)

- Columns: title, creator, year, type and date added. Click a column head to sort by it, click again to reverse.
- The search box filters the list by words in titles, creators, container titles, abstracts, notes and tags.
- Click a row or use the arrow keys to select it. The list stays smooth with thousands of items: only the rows on screen exist, and scrolling rewrites them.
- When an item is added or restored, the window asks the engine where that one row falls in the current list (`GET /api/library/rows/{id}/position`) and inserts only that row. When an item is removed, the rows below move up and only rows that were not yet loaded are fetched. A removed item the window never loaded is asked for with `include_trashed=true`, which answers where the trashed item sat in the same sort and filter. Several ids in one change are placed in one pass. An unknown id (404 with the engine's `detail`) is skipped on add. The list is read again only when the engine is older (405, or a bare `Not Found`), when an item was deleted for good before the window placed it, or when the count the engine returns does not agree, which today includes a never-loaded remove under a search filter.
- The creator column shows the first author, "A and B" for two authors, or "A et al." for more. Items with no year sort after the rest.
- Changes made outside the window show up live, with no reload: items an agent, the command line, the MCP server or an import added, edited, tagged, trashed or restored; notes and attachments; collections created, renamed or deleted, and items filed into or out of them. Only the rows, sidebar entries and counts that changed are touched; the selection, the open details and the scroll position stay. When rows arrive above the ones on screen, the list keeps the same rows in view. Rows an agent just added carry a short accent edge that fades. Changes made in the window itself are not sent back to it.

### Detail pane (right)

- Shows the selected item: type, title, creators, date, container, volume, issue, pages, DOI, URL, abstract, tags, attachments and notes.
- Edit a field and leave it (or press Enter) to save that one field. Escape puts the old value back. A title cannot be saved empty: the window refuses with "A title is required."
- Notes are editable in place: change a note's text and leave it (or press Ctrl or Cmd with Enter) to save it, and Escape puts the old text back. A note cannot be saved empty. Type in the box under the notes and press Enter to add one. **Delete** on a note asks for a second click, labeled Confirm, within 3 seconds.
- Add a tag by typing it, remove one with its remove button.
- **Move to trash** asks you to confirm in place, then sends the item to the trash.

## Adding references

The **Add** button opens a dialog with three ways in:

- **By identifier.** Paste a DOI, an arXiv id, an ISBN or a PubMed ID. FormCite looks it up and shows what it found before you add it, and says plainly when the item is already in your library. Looking something up is the only time FormCite goes on the network, and only when you ask.
- **Import.** Paste text or pick a file in BibTeX, RIS or CSL-JSON. The format can be picked or left for FormCite to recognize. Tick **Turn keywords into tags** (off by default, remembered until the window is closed) to also tag each new item with its keywords; it applies to pasted and dropped files alike, the result line says how many tags were added, and the tag list in the library pane fills in place.
- **Export.** Save the items you are looking at in one of those formats.

You can also drop PDF files anywhere on the window. The window sends each dropped file's bytes to the engine, which reads it, finds its identifier, looks it up and attaches the file to the new item; no file path is needed, and progress shows in place. If the item is already in the library and already holds a file with the same content, the file is not attached a second time. Other files that FormCite can import are imported.

When the network is switched off, or the one service a lookup needs is off, the dialog says so in the engine's own words and nothing is added.

## Trash

The **Trash** view lists the items you have moved to the trash. Each row has **Restore**, which puts the item back where it was, and **Delete for good**, which asks for a second click in the same row and goes back to normal after 3 seconds. **Empty trash** removes everything in it after you confirm beside the button. A row leaves the list as you click, and comes back with a message if the engine refuses. Nothing leaves the trash on its own.

## Duplicates

The **Duplicates** view lists sets of items that look like the same reference: the same DOI, or the same title, year and first author. Each set shows its members side by side with the fields that differ. The oldest copy is kept unless you choose another. Press **Merge** and the set leaves the list at once: the others go to the trash, and the kept item is updated.

## Connections

The **Connections** view lists the apps and agents that use FormCite's service. Apps whose request you approved but that have not yet collected their token are listed in a third group, **Approved, waiting for the app to collect**, with how long the app has left to collect it. That row has **Withdraw approval**, which takes the approval back before the app collects it.

## Preferences

- **Appearance:** the theme and the accent color.
- **Network:** the master switch for every outbound service, a switch for each service with what it is for, the contact address sent to services that ask for one, and the recent calls FormCite made.
- **Libraries:** the libraries on this computer, which one is open, switching to another, and creating a new one.

Each switch saves itself as soon as you change it.

## Opening attachments

An attachment listed in the detail pane has an **Open** action. FormCite opens the stored file (or, for a linked file, the file where it lives) in the system's own viewer: `xdg-open` on Linux, `open` on macOS, the default program on Windows.

A stored PDF opens in FormPDF when FormPDF is installed. FormCite looks for it (the `FORMCITE_FORMPDF_APP` setting, or `FormPDF.app` in Applications on macOS) and starts it with the file's path as its argument (`open -a FormPDF.app FILE` on macOS, `FormPDF FILE` elsewhere), which is how FormPDF takes a file from outside: its desktop app reads PDF paths from its command line and passes a second launch to the window already open. FormCite waits two seconds, and if the launch fails or exits with an error it opens the system viewer instead. These files always use the system viewer: a file that is not a PDF, a linked file (it lives outside the library, so FormCite does not hand it to another app), and any file when FormPDF is not found. The answer to the open request says which viewer was used and, when it was the system viewer, why. This was run here with stand-in programs only; FormPDF itself, macOS `open -a` and Windows were not run.

FormPDF's HTTP route `POST /api/pdf/open-path` is not used. FormPDF's `WindowKeyGuard` (`backend/app/core/window_key.py`) refuses every write that lacks FormPDF's own window key, except `/mcp` and `/api/window/key`, so a call from another app gets a 403. That is also why FormTxt's "Sign in FormPDF" hand-off (`sign_handoff` in `backend/app/services/versions_docs.py`, which posts to `127.0.0.1:8198` with no key) is refused today. If the owner wants a route a sibling app can call, the smallest change in FormPDF is a new open route for sibling apps, for example `POST /api/pdf/open-from-app`, taking `{path}` (an absolute path to a `.pdf`), added to `OPEN` in `window_key.py` and guarded by a FormPDF service token that the person approves, as FormCite's cite service does; it would reuse the existing `open_path` handler and tell the window to show the document. The argument route above needs none of this and is what FormCite uses.

Only the window can open files: the request is refused without the window's key.

## For developers

The item list reads `GET /api/library/rows` (`scope` all, unfiled, collection, tag or batch, with `id` for the last three; `q`; `sort` title, creator, year, type, added or updated; `desc`; `offset`; `limit` up to 500) and `GET /api/library/rows/{id}` for one row. Each row is `{id, type, title, creator, year, container, added, updated, attachments, tags}`. Opening an attachment is `POST /api/library/attachments/{id}/open`, answering `{id, path, opened_with, formpdf: {found, path, used, reason}}`.

Live changes come from `GET /api/changes/stream?since=SEQ&lib=NAME`, a server-sent event stream that needs the window key header like every other window call. It opens with `{t: "hello", lib, seq, stale, switched}`, then sends `{t: "changes", lib, seq, ch}`, where each entry of `ch` is `[seq, kind, item_id, ref_id, origin]` from the `changes` table (see [SCHEMA.md](SCHEMA.md)). The window's own changes are left out and only move `seq` on. `{t: "stale"}` (or `stale: true` in hello, after falling more than 5000 changes behind) asks the window to read every pane again once; `switched: true` or `{t: "switch"}` means the current library changed. A stream lasts 30 seconds and the window reconnects from its last `seq`, so nothing is lost across a reconnect.

## Needs a title

Entries imported without a title wait in **Needs a title**, under Trash; its count is hidden at zero. After an import that brought some in, one notice offers to open the view. Each row shows what is known, a title field and up to five suggestions built from the entry itself; pick one to edit it, or type your own, then press Enter. **Look it up** appears only for entries with a DOI, ISBN, arXiv id or PMID and calls the network only when clicked. See [TITLES.md](TITLES.md).

## Agents drive the window

An agent can do in the window what a person does with menus, buttons and right-click menus, and the person sees each step as it happens. The MCP tools `window_commands`, `window_command_run` and `window_command_result` reach the window through a bridge in the engine (see [MCP.md](MCP.md)).

- The window registers each action as a command in its command registry. `frontend/src/ui/parity.ts` adds the ones that had none (`item.select`, `list.search`, `list.sort`, `list.scope`, `view.show`, `view.titles`, `prefs.open`, `prefs.close`, `appearance.mode`, `appearance.theme`, `appearance.accent`, `prefs.home-at-launch`, `prefs.title-field`, `library.use`, `add.identifier`, `add.close`, `window.minimize`, `window.zoom`) and gives each offered command its typed arguments with `describeCommand(id, { args, write, group })` from `frontend/src/engine/bridge.ts`. A command that is not described is not offered.
- `frontend/src/io/bridge.ts` publishes the offered commands to `PUT /api/window/commands` and long-polls `GET /api/window/commands/next?wait=20`; it runs each command it receives and posts `{ok, result, error}` to `POST /api/window/commands/runs/{id}`. The result is what the window shows afterwards: view, scope, search, sort, selection and counts. All three routes need the window key; `GET /api/window/commands` lists the catalogue for the window itself.
- The engine (`backend/app/services/window_bridge.py`) checks every run against the published argument types, keeps runs for a minute and answers "the window is not open" when the window has not polled for 45 seconds. Connections, the network switches, the token store, the clipboard edit commands and Close Window are refused by the engine and the window alike, whatever the window publishes.
- Changes an agent makes through the headless tools reach the window through the changes stream above.
