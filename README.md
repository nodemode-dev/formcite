# FormCite

<img src="assets/brand/formcite_icon_dark.png" alt="The FormCite icon" width="128">

A local-first personal research library from the FormAI family of apps: collect sources, organise them, and cite them from the app you are writing in.

**Status:** early. The library works from the command line and over the engine's routes: references, collections, tags, notes, attached files, search and a trash; import and export in BibTeX, RIS and CSL-JSON with duplicates caught; and citations and bibliographies in the styles the engine bundles or in your own style file; and adding a reference from a DOI, an arXiv id, an ISBN, a PubMed ID or a dropped PDF; and a cite service and an MCP server that other apps and agents use with a token you approve ([`docs/`](docs/README.md)). The window now shows the library: collections and tags, a sortable list that stays smooth with thousands of items, a pane to read and edit one item, adding by identifier or import, export, duplicates, trash and preferences ([`docs/WINDOW.md`](docs/WINDOW.md)). It is new and only partly checked in a browser; the desktop app in `src-tauri/` has not been compiled.

## Run it from source

**Requires:** Python 3.12 and Node 22, the versions the checks use.

```sh
./formcite_oc_install      # engine venv and window packages
./formcite                 # engine on 127.0.0.1:8330, window at http://localhost:5330
./formcite serve           # the engine alone, with no window
./formcite cli --help      # the library from the command line, no engine needed
./setup/build_style        # build the citation style engine (needs Rust), once
```

```sh
./formcite cli item add title="A" author="Doe, J" year=2024
./formcite cli search A
./formcite cli item attach ITEM_ID paper.pdf
./formcite cli import references.bib
./formcite cli export --format ris --out references.ris
./formcite cli format --style apa --ids ITEM_ID
./formcite cli duplicates list
./formcite cli add doi=10.1038/nature12373
./formcite cli identify paper.pdf
```

`./formcite` prints the window's address with a one-time launch code on the end. Open that address: the window trades the code for its key, and only that window can change anything.

| Port | What listens | Change it with |
| --- | --- | --- |
| 8330 | the engine, on this computer only | `FORMCITE_ENGINE_PORT` |
| 5330 | the window's dev server | `FORMCITE_UI_PORT` |
| 5331 | the window's preview server | |

## Other apps and agents

Another app on this computer, or an agent you run, can use your library only with a token you approved.

- An app asks; the request shows in the window's Connections view (and in `./formcite cli service requests`), where you approve it to read, or to read and add, or deny it. You can remove its access there at any time.
- With a token, an app searches, reads and formats citations through the cite service at `/api/cite/v1` ([`docs/CITE_SERVICE.md`](docs/CITE_SERVICE.md)). Without one it gets no answer.
- Agents use the MCP server: `./formcite mcp` (read-only unless you start it with `--allow-write`), or `POST /mcp` on the running engine with a token ([`docs/MCP.md`](docs/MCP.md)). `./formcite agents install` registers it with the agent clients it knows; `--dry-run` shows what it would write.
- `./formcite cli service log` shows everything a token holder added.

## What FormCite sends over the network

Nothing, unless you ask for a lookup. `./formcite cli add doi=...` (or `arxiv=`, `isbn=`, `pmid=`) and `./formcite cli identify FILE.pdf` send the identifier, and only the identifier, to the service that knows it. The window does the same when you add by identifier or drop a PDF on it, and so do the lookup tools an agent calls. A PDF and its text never leave your computer. There is no timer, no update check and no call at start-up.

| Service | Host | Asked for |
| --- | --- | --- |
| doi.org | `doi.org` | a DOI's record; it redirects to the agency that registered the DOI |
| Crossref | `api.crossref.org` | the record of a Crossref DOI |
| DataCite | `data.crosscite.org`, `api.datacite.org` | the record of a DataCite DOI |
| arXiv | `export.arxiv.org` | a preprint by arXiv id |
| Open Library | `openlibrary.org` | a book by ISBN |
| PubMed | `eutils.ncbi.nlm.nih.gov` | an article by PubMed ID |

In the window, Preferences lists every service with a switch for each. `./formcite cli network list` shows these with their switches, `network off` stops every call, `network disable NAME` stops one service, and `network log` shows every call that was made. Setting `FORMCITE_OFFLINE=1` forces the network off. No email address is sent unless you set one with `network contact`. The rules are in [`docs/NETWORK.md`](docs/NETWORK.md).

The data folder is `~/FormCite` (`FORMCITE_DATA_DIR`). Working on the code: see [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`AGENTS.md`](AGENTS.md).

**License:** GPL-3.0-only. Copyright (C) 2026 NodeAgentc, Inc. See [`LICENSE`](LICENSE) and [`NOTICE.md`](NOTICE.md).
