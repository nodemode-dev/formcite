# FormCite

A local-first personal research library from the FormAI family of apps: collect sources, organise them, and cite them from the app you are writing in.

**Status:** early. The library works from the command line and over the engine's routes: references, collections, tags, notes, attached files, search and a trash; import and export in BibTeX, RIS and CSL-JSON with duplicates caught; and citations and bibliographies in the styles the engine bundles or in your own style file ([`docs/`](docs/README.md)). The window does not show the library yet, and the desktop app in `src-tauri/` has not been compiled.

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
```

`./formcite` prints the window's address with a one-time launch code on the end. Open that address: the window trades the code for its key, and only that window can change anything.

| Port | What listens | Change it with |
| --- | --- | --- |
| 8330 | the engine, on this computer only | `FORMCITE_ENGINE_PORT` |
| 5330 | the window's dev server | `FORMCITE_UI_PORT` |
| 5331 | the window's preview server | |

The data folder is `~/FormCite` (`FORMCITE_DATA_DIR`). Working on the code: see [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`AGENTS.md`](AGENTS.md).

**License:** GPL-3.0-only. Copyright (C) 2026 NodeAgentc, Inc. See [`LICENSE`](LICENSE) and [`NOTICE.md`](NOTICE.md).
