# Manual: Citations, the paper reader and opening files

## Copy a citation or a bibliography entry

1. Select an item in the list.
2. **Library, Copy Citation** (Mod+Shift+C) or **Library, Copy Bibliography Entry** (Mod+Alt+C), or right-click the row.
3. FormCite says "Citation copied (style)" and the text is on your clipboard.

The window uses the first common style the engine lists (APA when it is installed); it has no style picker yet, which is a known gap. To choose a style, use the command line or ask an agent:

```bash
./formcite cli format --style apa --ids ITEM_ID
```

`./formcite cli --help` lists the formatting verbs; the styles come from the citation engine and from the bundled style files in `templates/styles/` (`docs/FORMATTING.md`). If the citation engine is not installed, copying says so and names the fix (`./formcite install`).

A date that is not a plain one, such as "in press" or "Spring 2020", is printed as it is written in the item, and a range of years prints both.

## Read a paper

**Library, View Paper** (Mod+O), double-click a row, or **View paper** in the details pane opens a stored PDF in FormCite's own reader:

- **Pages** and **Outline** in the sidebar ("This paper has no outline." when it has none).
- A page number box, zoom, and **Find in the paper**.
- **Open in the system viewer** hands the file to your system's viewer.
- **Back** (Esc) returns to the list.

In the reader, Ctrl and Cmd with + and - zoom the page rather than the interface.

## Open a file elsewhere

**Library, Open in System Viewer** (Mod+Shift+O) opens the item's first attachment; **Open** beside an attachment opens that one. Despite the menu's name, a stored PDF opens in FormPDF when FormPDF is installed, otherwise in your system's viewer; files that are not PDFs and linked files always use the system viewer. An item with no attachment says "This item has no attachment to open."

Related: [[User-Manual]] · [[Citation-Styles]]
