<p align="center">
  <img src="assets/brand/formcite_icon_dark.png" width="128" height="128" alt="FormCite icon">
</p>

<h1 align="center">FormCite</h1>

<p align="center">
  <b>Library; the Form family's personal research library.</b><br>
  Collect sources, organize them and cite them from the app you are writing in.<br>
  Python and SQLite, on your own computer.
</p>

<p align="center">
  <img alt="version 0.12.0" src="https://img.shields.io/badge/version-0.12.0-eef0f4?style=flat-square">
  <img alt="Python 3.12 or later" src="https://img.shields.io/badge/Python-3.12%2B-3776ab?style=flat-square&logo=python&logoColor=white">
  <img alt="License: GPL-3.0-only" src="https://img.shields.io/badge/license-GPL--3.0--only-3a3a3a?style=flat-square">
  <img alt="Status: early" src="https://img.shields.io/badge/status-early-d69e2e?style=flat-square">
</p>

<p align="center">
  <a href="#features">Features</a> ·
  <a href="#other-apps-and-agents">Apps and agents</a> ·
  <a href="#what-formcite-sends-over-the-network">Network</a> ·
  <a href="#download">Download</a> ·
  <a href="#run-it-from-source">Run from source</a>
</p>

## Features

<table>
  <tr>
    <td width="33%" valign="top">
      <h3>A library</h3>
      References, collections, tags, notes, attached files, full-text search and a trash. The list stays smooth with thousands of items.
    </td>
    <td width="33%" valign="top">
      <h3>In and out</h3>
      Import and export BibTeX, RIS and CSL-JSON, with duplicates caught on the way in and a view to merge them.
    </td>
    <td width="33%" valign="top">
      <h3>Citations</h3>
      Citations and bibliographies in the styles the engine bundles, or in your own style file.
    </td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <h3>Adding</h3>
      From a DOI, an arXiv id, an ISBN or a PubMed ID, or from a PDF you drop on the window.
    </td>
    <td width="33%" valign="top">
      <h3>A window</h3>
      Items, Duplicates, Trash, Connections and Preferences views (<a href="docs/WINDOW.md"><code>docs/WINDOW.md</code></a>). It follows the system's light or dark theme. Stored PDFs open in FormPDF when it is installed, and other files in your system viewer.
    </td>
    <td width="33%" valign="top">
      <h3>Other apps and agents</h3>
      A cite service and an MCP server, both closed until you approve a token. The command line needs no engine.
    </td>
  </tr>
</table>

The details of each part are in [`docs/`](docs/README.md).

## Download

There is no downloadable desktop app yet. The shell in `src-tauri/` has never been compiled, so a release is not out; until then you run FormCite from source.

## Run it from source

**Requires:** Python 3.12 or later and Node 22. Rust is needed only if no prebuilt citation style engine is found for your platform.

```sh
./formcite_oc_install      # engine venv and window packages
./formcite                 # engine on 127.0.0.1:8330, window at http://localhost:5330
./formcite serve           # the engine alone, with no window
./formcite cli --help      # the library from the command line, no engine needed
```

The install puts in a prebuilt citation style engine when it finds one (in `wheels/`, in `native/formcite-style/dist/`, or in the folder `FORMCITE_STYLE_WHEELS` names). Otherwise it builds the engine from source, which needs Rust (`./setup/build_style`). With neither, everything works except formatting a citation, which answers 503 until you run `./setup/build_style --from-source` with Rust installed. No wheel is shipped in this repository yet.

A few commands to try, once the install is done:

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

The data folder is `~/FormCite`; `FORMCITE_DATA_DIR` moves it.

> [!IMPORTANT]
> **Status:** early. The library, the command line, the cite service and the MCP server work; the window is new and only partly checked in a browser; the desktop app in `src-tauri/` has not been compiled.

**Contributing:** see [`CONTRIBUTING.md`](CONTRIBUTING.md), the [code of conduct](CODE_OF_CONDUCT.md), [`SECURITY.md`](SECURITY.md) and [`AGENTS.md`](AGENTS.md).

## Repository

| Path | What it is |
| --- | --- |
| `backend/` | the engine: Python and FastAPI, the library store, the command line, the cite service and the MCP server |
| `frontend/` | the window: TypeScript and Vite |
| `native/formcite-style/` | the citation style engine, a Rust module built on Hayagriva |
| `src-tauri/` | the desktop shell, not yet compiled |
| `docs/` | one page per part ([`docs/README.md`](docs/README.md)) |
| `setup/` | install, build and boot scripts |
| `assets/brand/` | the logo and icon art |

## Maintainers

| Maintainer | Role |
| --- | --- |
| [@nodemode-ai](https://github.com/nodemode-ai) | Code owner |
| [@gbarnai](https://github.com/gbarnai) | Code owner |

Code owners are set in [`.github/CODEOWNERS`](.github/CODEOWNERS).

## License

FormCite is licensed under the GNU General Public License v3.0 ([`LICENSE`](LICENSE), SPDX `GPL-3.0-only`). Copyright (C) 2026 NodeAgentc, Inc. Third-party notices: [`NOTICE.md`](NOTICE.md).
