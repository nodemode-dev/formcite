# Manual: Adding, importing and exporting

The **Add** button in the title bar opens **Add to the library** with three tabs. The menus reach each one directly: **File, Add by Identifier...** (Mod+N), **File, Import...** (Mod+I), **File, Export...** (Mod+E).

## By identifier

1. Paste a DOI, an arXiv id, an ISBN or a PubMed ID.
2. Choose **Look up**. FormCite shows what it found, and says plainly when the item is already in your library.
3. Choose **Add**.

Looking something up is the only time FormCite goes on the network, and only when you ask. When the network or the one service the lookup needs is switched off (Preferences, Network), the dialog says so and nothing is added. The services: doi.org, Crossref and DataCite for DOIs, arXiv, Open Library for ISBNs, NCBI E-utilities for PubMed.

## Dropping PDFs

Drop PDF files anywhere on the window, or use Home's **Choose a PDF**. FormCite reads each one, finds its identifier, looks it up and attaches the file to the new item; progress shows in place. A file already attached to the same item is not attached twice. Other files FormCite can import are imported.

## Import

1. Paste text, or **Choose file**, in BibTeX, RIS or CSL-JSON.
2. Leave **Format** on **Detect format**, or pick one.
3. Tick **Turn keywords into tags** to tag each new item with its keywords (off by default, remembered until the window closes).
4. Choose **Import**. The result line says how many items and tags were added.

Duplicates are caught on the way in and listed in Duplicates. Entries without a title wait in **Needs a title**; see [[Manual-Trash-Duplicates-and-Titles]].

## Export

Choose a format (BibTeX, RIS or CSL-JSON) and **Export** the items you are looking at. On Android the file goes through Android's save sheet.

## From the command line

```bash
./formcite cli add doi=10.1038/nature12373
./formcite cli import references.bib
./formcite cli export --format ris --out references.ris
./formcite cli identify paper.pdf
```

An export keeps a file that is already there and says so; add `--force` to replace it.

What each format keeps and loses on a round trip is in `docs/IMPORT_EXPORT.md` and the `docs/FORMAT_*.md` pages.

Related: [[User-Manual]] · [[Manual-Items-and-Library]]
