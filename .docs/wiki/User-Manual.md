# FormCite User Manual

FormCite is your research library on your own computer. Collect sources (by DOI, arXiv id, ISBN or PubMed ID, by dropping a PDF, or by importing a BibTeX, RIS or CSL-JSON file), organize them in collections and tags with notes and files, and copy citations and bibliography entries into what you are writing. Other Form apps and your AI agents can use the library too, but only after you approve them.

These pages are checked against the app's code for v0.19.1. The repository's `docs/WINDOW.md` describes the window in more detail, and `docs/README.md` lists the reference pages for each part.

## The window at a glance

| Part | What it is |
|---|---|
| Menus | FormCite (in the window), File, Edit, View, Library, Window, Help. On macOS they are in the system menu bar; on Windows and Linux FormCite draws them in its own titlebar |
| Title bar | The **Add** button (add, import or export) |
| Views | **Home**, **Items**, **Duplicates**, **Trash** (with **Needs a title**), **Connections** and **Preferences** |
| Items view | The library pane (left), the item list (middle), the details of the selected item (right) |
| Agent dock | Terminal tabs and agent programs, Mod+J |
| Status bar | Whether the engine is reachable, and how many items the list holds |

Mod is Cmd on macOS and Ctrl elsewhere.

## Pages of this manual

| Page | Covers |
|---|---|
| [[Manual-Items-and-Library]] | Home, collections, tags, the item list, the details pane, notes, attachments, libraries |
| [[Manual-Adding-and-Import]] | Adding by identifier, dropping PDFs, importing and exporting |
| [[Manual-Citations-and-Reading]] | Copying citations and bibliography entries, the paper reader, opening files |
| [[Manual-Trash-Duplicates-and-Titles]] | The Trash, Duplicates and Needs a title |
| [[Manual-Connections-and-Agents]] | Approving apps and agents, the agent dock, providers and the Assistant |
| [[Manual-Menus-and-Preferences]] | Every menu item, shortcut and preference |
| [[Manual-Android]] | FormCite on Android tablets and phones |

## Your first references, step by step

1. Open FormCite. Home shows **Start from a paper or a reference file**.
2. Choose **Add by identifier** and paste a DOI (for example 10.1038/nature12373). Choose **Look up**: FormCite shows what it found. Choose **Add**.
3. Drop a PDF anywhere on the window: FormCite finds its identifier, looks it up and attaches the file.
4. In the library pane, choose **New collection**, name it, and drag or file items into it.
5. Select an item and press Mod+Shift+C: the citation is on your clipboard.

## Where your library lives

Everything is in one data folder, `~/FormCite` by default (`FORMCITE_DATA_DIR` moves it). Stop FormCite and copy the folder to back it up or move it to another computer. FormCite goes on the network only when you look something up, and only to the services you leave switched on.
