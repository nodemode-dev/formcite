<p align="center">
  <img src="assets/brand/formcite_icon_dark.png" width="128" height="128" alt="FormCite icon">
</p>

<h1 align="center">FormCite</h1>

<p align="center">
  <b>Library; the Form family's personal research library.</b><br>
  Collect sources, organize them and cite them from the app you are writing in.<br>
  Python and SQLite, on your own computer. No account, and agents can use it over MCP.
</p>

<p align="center">
  <img alt="version 0.21.0" src="https://img.shields.io/badge/version-0.21.0-eef0f4?style=flat-square">
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-Vite-3178c6?style=flat-square&logo=typescript&logoColor=white">
  <img alt="Python 3.12 or later" src="https://img.shields.io/badge/Python-FastAPI-3776ab?style=flat-square&logo=python&logoColor=white">
  <img alt="macOS, Windows, Linux" src="https://img.shields.io/badge/macOS%20%C2%B7%20Windows%20%C2%B7%20Linux-desktop-2f7bf5?style=flat-square">
  <img alt="License: GPL-3.0-only" src="https://img.shields.io/badge/license-GPL--3.0--only-3a3a3a?style=flat-square">
  <img alt="Status: Live - v0.21.0" src="https://img.shields.io/badge/status-Live%20--%20v0.21.0-2ea043?style=flat-square">
</p>

<p align="center">
  <a href="#download"><b>Download FormCite</b></a> ·
  <a href="#run-it-from-source">Run it from source</a>
</p>

<p align="center">
  <a href="#features">Features</a> ·
  <a href="#everything-in-the-box">In the box</a> ·
  <a href="#built-for-agents">Agents</a> ·
  <a href="#under-the-hood">Under the hood</a> ·
  <a href="#download">Download</a> ·
  <a href="#run-it-from-source">Run from source</a> ·
  <a href="#what-formcite-sends-over-the-network">Network</a>
</p>

<p align="center">
  <img src="assets/screens/items.webp" alt="FormCite's Items view in the dark theme, with the menu bar across the top, the Urban ecology collection open with 31 items, one reference selected in the list and its details at the right: type, title, two creators, date, container, volume, issue and pages" width="100%">
  <br>
  <sub>FormCite 0.15.0 on the Items view: the menu bar, the collections and tags at the left, the list, and the details of the selected reference at the right. The references in these captures are invented.</sub>
</p>

<br>

<table>
  <tr>
    <td width="25%" valign="top"><h3>Yours</h3>Your references, files and notes stay on your own computer, in a library you can copy or move as a folder.</td>
    <td width="25%" valign="top"><h3>Quick to fill</h3>Add from a DOI, an arXiv id, an ISBN or a PubMed ID, drop a PDF on the window, or import BibTeX, RIS and CSL-JSON.</td>
    <td width="25%" valign="top"><h3>Cites anywhere</h3>Citations and bibliographies in the styles the engine bundles, or in your own style file, from the window, the command line or another app.</td>
    <td width="25%" valign="top"><h3>Agent-ready</h3>A cite service and an MCP server, both closed until you approve a token, for Claude Code, Codex, Cursor, Antigravity and Grok.</td>
  </tr>
</table>

<br>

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
      Items, Duplicates, Trash, Connections and Preferences views (<a href="docs/WINDOW.md"><code>docs/WINDOW.md</code></a>). It opens in FORM-DARK and can follow the system's light or dark theme. Stored PDFs open in FormPDF when it is installed, and other files in your system viewer.
      <br><br>From 0.15.0: a menu bar in the window (on a Mac, the system menu bar, with Menus in Window to switch back), a right-click menu on the rows of the item list, a Home start screen with the ways to add references, Preferences in sections (General, Appearance, Network, Libraries and Agents) and the Form glass look.
      <br><br>From 0.18.0: 26 themes with FORM-DARK and a true black AMOLED Black, an interface size from 50 to 200%, and on Linux the AppImage adds itself to the applications menu.
      <br><br>From 0.20.0: the family's 26 themes with FormCite's own looks after them, a side panel that resizes and hides, and Preferences as one scrolling window that moves.
    </td>
    <td width="33%" valign="top">
      <h3>Other apps and agents</h3>
      A cite service and an MCP server, both closed until you approve a token. The command line needs no engine.
      <br><br>From 0.15.0: an agent dock in the window, with terminal tabs and a Claude Code tab. From 0.18.0: Grok joins Claude Code, Codex, Cursor and Antigravity, and a program that is missing has an Install button that runs its maker's installer in a dock tab.
    </td>
  </tr>
</table>

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="assets/screens/bibliography.webp" alt="The Items view in the dark theme with the agent dock open along the foot of the window, its terminal showing the command line's APA result for four references: a citation line and the four bibliography entries beneath it" width="100%">
      <br><sub>A bibliography in APA, printed by FormCite's command line in the agent dock's terminal.</sub>
      <h3>Cite from the terminal</h3>
      The dock runs the same command line you would use in any shell, on the same library.
    </td>
    <td width="50%" valign="top">
      <img src="assets/screens/home.webp" alt="FormCite's Home start screen in the dark theme: a drop area with the buttons Add by identifier, Import a file and Choose a PDF, four count cards and a row of recent collection cards" width="100%">
      <br><sub>Home: the ways to add references, the library at a glance and recent collections.</sub>
      <h3>Home</h3>
      From 0.15.0. Add by identifier, import a file or choose a PDF, then pick up where you left off.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="assets/screens/preferences.webp" alt="FormCite's Preferences in the dark theme, with a rail listing General, Appearance, Network, Libraries and Agents, the Show Home at launch switch turned on and a grid of dark theme swatches under Appearance" width="100%">
      <br><sub>Preferences in sections, with the dark theme swatches under Appearance.</sub>
      <h3>Preferences</h3>
      From 0.15.0. General, Appearance, Network, Libraries and Agents.
    </td>
    <td width="50%" valign="top">
      <img src="assets/screens/items-light.webp" alt="The Items view in the light theme, with the Urban ecology collection open, one reference selected and its details at the right" width="100%">
      <br><sub>The Items view in the light theme.</sub>
      <h3>Dark and light</h3>
      The window follows the system's light or dark theme, or you pick one in Preferences.
    </td>
  </tr>
</table>

<sub>The captures show a sample library made for these pictures; its references are invented.</sub>

The details of each part are in [`docs/`](docs/README.md).

## Everything in the box

<table>
  <tr>
    <td width="33%" valign="top"><h4>Library</h4>References · Collections and subcollections · Tags · Notes · Attached files · Full-text search · Duplicates and merge · Trash · Several libraries · A data folder you can copy</td>
    <td width="33%" valign="top"><h4>Add and cite</h4>DOI · arXiv id · ISBN · PubMed ID · PDF drop and identify · Paste or pick a file · Citations and bibliographies · Your own style file · Locators</td>
    <td width="33%" valign="top"><h4>Formats</h4>Opens: BibTeX · RIS · CSL-JSON · Saves: BibTeX · RIS · CSL-JSON · Styles: the engine's bundled names, or your own <code>.csl</code> file</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><h4>Window (from 0.15.0)</h4>Menu bar (File · Edit · View · Library · Help) · Home with Add by identifier, Import a file and Choose a PDF · Library counts and recent collections · Preferences in sections · Right-click menu on the item list · Form glass look in dark and light</td>
    <td width="33%" valign="top"><h4>Apps and agents</h4>Cite service · MCP server over stdio and local HTTP · Service tokens you approve and revoke · Write log · <code>./formcite agents install</code></td>
    <td width="33%" valign="top"><h4>Agent dock (from 0.15.0)</h4>Shell tabs started by the engine · A Claude Code tab with FormCite's tools when Claude Code is installed · Codex, Cursor, Antigravity and Grok tabs when those are installed · Install buttons for the ones that are not · Opens from View, or with Ctrl+J (Cmd+J on a Mac)</td>
  </tr>
</table>

## Built for agents

The window, the command line, the cite service and the MCP server all work on the same library, so a change made in one place shows up in the others. Another app on this computer, or an agent you run, can use your library only with a token you approved.

```sh
./formcite cli --help                  # the library from the command line, no engine needed
./formcite run mcp                     # MCP server on stdio, read-only unless --allow-write (--check prints what it offers)
./formcite agents install --dry-run    # shows what it would register for Claude Code, Codex, Cursor and Antigravity
```

- An app asks; the request shows in the window's Connections view (and in `./formcite cli service requests`), where you approve it to read, or to read and add, or deny it. You can remove its access there at any time.
- With a token, an app searches, reads and formats citations through the cite service at `/api/cite/v1` ([`docs/CITE_SERVICE.md`](docs/CITE_SERVICE.md)). Without one it gets no answer.
- Agents use the MCP server: `./formcite mcp` (read-only unless you start it with `--allow-write`), or `POST /mcp` on the running engine with a token ([`docs/MCP.md`](docs/MCP.md)). `./formcite agents install` registers it with the agent clients it knows; `--dry-run` shows what it would write.
- `./formcite cli service log` shows everything a token holder added.
- From 0.15.0 the window has an agent dock (View, Agent Dock): shell tabs the engine starts on this computer, and a tab for Claude Code, Codex, Cursor, Antigravity or Grok when that program is installed. Each agent tab gets its own token, which is revoked when the tab closes. Only the FormCite window can open one. The dock asks no question of its own: an outside agent is approved by pairing under Connections, as above.
- From 0.19.0 OpenCode and Ollama join the dock, Grok is listed as Grok Build, and `./formcite agents install` also registers OpenCode. Preferences, Providers holds the language model providers (OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio and any OpenAI-compatible provider of your own), with keys kept in your system keychain, or, where there is none, sealed in a file only you can read. Turn on the Assistant there and it appears as a dock tab that runs FormCite's own window commands for you.
- From 0.16.0 an agent can do what you can: edit any field, notes, tags, attachments and PDFs, the Trash, duplicates, saved searches, import and export, libraries, and run the window's own commands (views, selection, search, sort, the paper reader, Preferences, appearance) with `window_commands` and `window_command_run`, so you watch it happen in the window. Deleting for good asks first. Approving connections and the network switches stay yours.

See [`AGENTS.md`](AGENTS.md).

## Under the hood

- **Engine:** a FastAPI service over a SQLite library, with the command line, the cite service and the MCP server on top of the same store.
- **Citations:** a Rust module built on Hayagriva (pinned, `=0.10.1`), made into a Python wheel with maturin and checked by a regression set of twelve cases.
- **Window:** vanilla TypeScript and Vite, with a DOM-free command registry and an inline-SVG icon set and no UI framework.
- **Desktop:** a Tauri 2 shell around the same window, with the engine frozen as a sidecar.

<!-- formbench:start -->
## FormBench

<p>
  <a href="https://formai.tools/benchmarks/formcite/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://formai.tools/benchmarks/formcite/score-dark.svg">
      <img src="https://formai.tools/benchmarks/formcite/score.svg" alt="FormCite's current FormBench scores: Parity and Beyond" width="720">
    </picture>
  </a>
</p>

How FormCite compares with what it replaces and with its open rivals, check by check: [formai.tools/benchmarks/formcite](https://formai.tools/benchmarks/formcite/). The picture always shows the newest scores.
<!-- formbench:end -->

## Download

From 0.15.0 FormCite is built for macOS, Windows and Linux by [FormCompiler](https://github.com/nodemode-dev/formcompiler) and released on [FormCite's releases page](https://github.com/nodemode-dev/formcite/releases). Earlier versions have no download; you run them from source. In the file names, `X.Y.Z` is the version, for example `0.15.0`.

| Your computer | File to download | What it is |
| --- | --- | --- |
| Mac with Apple silicon (M1 or newer) | `formcite-X.Y.Z-macos-arm64.dmg` | Disk image. Open it and drag FormCite to Applications. |
| Mac with an Intel processor | `formcite-X.Y.Z-macos-x64.dmg` | The same for Intel Macs. |
| Windows PC (64-bit Intel or AMD) | `formcite-X.Y.Z-windows-x64-setup.exe` | Installer. The one most people on Windows want. |
| Windows PC (64-bit Intel or AMD) | `formcite-X.Y.Z-windows-x64.msi` | The same app as an MSI installer, for IT teams that install on many PCs. |
| Linux PC (64-bit Intel or AMD) | `formcite-X.Y.Z-linux-x64.AppImage` | One file that runs on most Linux systems with no install. |
| Linux PC (64-bit Intel or AMD) | `formcite-X.Y.Z-linux-x64.deb` | Package for Debian, Ubuntu, Linux Mint and Pop!_OS. |
| Linux PC (64-bit Intel or AMD) | `formcite-X.Y.Z-linux-x64.rpm` | Package for Fedora, Red Hat, Rocky Linux and openSUSE. |

Other files on a release: `SHA256SUMS.txt` has the checksum of every file, to confirm that a download arrived whole; `form-app.json` is the app's description card, which FormPortal reads; `formcite-skills-vX.Y.Z.zip` is the optional skill pack that teaches an agent program to use FormCite. Builds for Windows on Arm and Linux on Arm are not released yet.

Needs macOS 10.13 or newer, Windows 10 or newer, or a Linux with glibc 2.35 or newer, such as Ubuntu 22.04.
All FormCite builds are compiled and released from [FormCompiler](https://github.com/nodemode-dev/formcompiler); this repo holds the source.

### Menus and titlebar

From 0.19.0, on Windows and Linux FormCite draws its own titlebar with the menus in it, the window buttons at the right and resize edges on every side; drag the empty part to move the window and double-click it to maximize. On Linux, View, Use the Desktop's Titlebar (also in Preferences, Titlebar) gives the window your desktop's own titlebar instead, with the menus in a row under it. On macOS the menus are only in the menu bar at the top of the screen.

### Android

From 0.19.0 FormCite also runs on Android 14 and newer (64-bit Arm): tablets, Samsung DeX, Chromebooks and phones, with the same window and the same engine running inside the app. The file is `formcite-X.Y.Z-android-arm64.apk`.

- Open or share a BibTeX, RIS or CSL JSON file (or shared text) to FormCite and it is imported into the library. Export goes through Android's save sheet.
- On a wide window with a mouse you get the desktop layout, on a tablet a touch-sized one, and on a phone one column; the whole menu row stays on every size and scrolls sideways when narrow.
- The dock offers the Assistant, with the provider of your choice, and Termux Agents: Claude Code, Codex, OpenCode and Grok Build run inside [Termux](https://termux.dev) once you allow FormCite to run commands there and set `allow-external-apps=true`. Ollama is reached by its address as a provider.
- Terminal tabs, installing agent programs and the stdio MCP server stay on the desktop.

Build it with `setup/build_android`; see [`android/README.md`](android/README.md).

## Run it from source

Prefer it in your browser, or want to contribute? Run the window straight from this repo.

**Requires:** Python 3.12 or later and Node 22. Rust is needed only if no prebuilt citation style engine is found for your platform; the desktop shell also needs Rust and the Tauri 2 system packages.

```sh
git clone git@github.com:nodemode-dev/formcite.git
cd formcite
./formcite install         # engine venv and window packages
./formcite                 # engine on 127.0.0.1:8330, window at http://localhost:5330
./formcite serve           # the engine alone, with no window
./formcite cli --help      # the library from the command line, no engine needed
./formcite desktop dev     # the desktop window instead of the browser
```

On Windows use `formcite.bat install` and `formcite.bat`.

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

`./formcite` prints the window's address with a one-time launch code on the end. Open that address: the window trades the code for its key, and only that window can read or change anything under `/api`. `./formcite serve` in a terminal prints its own address with a code; started with no terminal, it hands its key to no window. Agents get a fresh key at each start, and every change they ask for is asked about in the window first ([`docs/MCP.md`](docs/MCP.md)).

| Port | What listens | Change it with |
| --- | --- | --- |
| 8330 | the engine, on this computer only | `FORMCITE_ENGINE_PORT` |
| 5330 | the window's dev server | `FORMCITE_UI_PORT` |
| 5331 | the window's preview server | |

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

## Demos and templates

- **Demos** ([`demos/`](demos/README.md)): three complete sample libraries, each with collections, tags and notes: a thesis on urban heat (260 references), a history reading list (215) and a cell biology lab's methods library (240). Each is ready to open, and each also comes as a BibTeX file you can import.
- **Templates** ([`templates/`](templates/README.md)): 41 citation styles to format with as your own style file (`format --style-file`), 40 of them unmodified from the Citation Style Language project under CC BY-SA 3.0 ([`templates/CREDITS.md`](templates/CREDITS.md)). Also 10 library starters with collections and tags already in place, for a thesis, a grant, a course, a systematic review and more.

> [!IMPORTANT]
> **Status:** live. FormCite is built and released for macOS, Windows and Linux: the library, the command line, the cite service, the MCP server, the window in a browser and the desktop app. [`CHANGELOG.md`](CHANGELOG.md) lists what each release adds and fixes.

**Contributing:** branch from `main`, keep changes to source here, and leave packaging and releases to FormCompiler. See [`CONTRIBUTING.md`](CONTRIBUTING.md), the [code of conduct](CODE_OF_CONDUCT.md), [`AGENTS.md`](AGENTS.md) and [`docs/`](docs/README.md). Report security issues privately as [`SECURITY.md`](SECURITY.md) describes.

## Repository

| Path | What it is |
| --- | --- |
| `backend/` | the engine: Python and FastAPI, the library store, the command line, the cite service and the MCP server |
| `frontend/` | the window: TypeScript and Vite, with the command registry in `src/engine` and the views in `src/ui` |
| `native/formcite-style/` | the citation style engine, a Rust module built on Hayagriva |
| `src-tauri/` | the Tauri 2 desktop shell and the engine sidecar |
| `docs/` | one page per part ([`docs/README.md`](docs/README.md)) |
| `setup/` | install, build, freeze and boot scripts behind `./formcite` |
| `assets/brand/` | the logo and icon art |

<br>

---

## Maintainers

| Maintainer | Role |
| --- | --- |
| [@nodemode-ai](https://github.com/nodemode-ai) | Owner |
| [@gbarnai](https://github.com/gbarnai) | Co-owner |

Code owners are set in [`.github/CODEOWNERS`](.github/CODEOWNERS).

## License

FormCite is licensed under the GNU General Public License v3.0 ([`LICENSE`](LICENSE), SPDX `GPL-3.0-only`). Copyright (C) 2026 NodeAgentc, Inc. Third-party notices: [`NOTICE.md`](NOTICE.md).
