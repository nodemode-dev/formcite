# Architecture

FormCite is one engine with several doors. The engine owns the library (a SQLite database and a files folder per library in the data folder); the window, the command line, the cite service, the MCP server and the Android shell all reach the same store, so a change made through one shows up in the others.

```
 window (frontend/, Vite, vanilla TS)     other Form apps            agents (MCP)          ./formcite cli
        |  /api/* with the window key        |  /api/cite/v1 + token    |  /mcp + token          |  (no engine needed)
        +------------------------------------+--------------------------+------------------------+
                                             |
                    engine (backend/app, FastAPI on 127.0.0.1:8330)
             store (SQLite, migrations, changes table) · formats · lookup · net · style (Rust module)
                                             |
                                 data folder: libraries, files, tokens
```

## The parts

| Part | Where | What it does |
|---|---|---|
| Engine | `backend/app` | Routes, the library store, import and export, lookups, the network rules, the cite service, MCP, the agent dock's terminals; see [[Engine]] |
| Style module | `native/formcite-style`, `backend/app/style` | Citations and bibliographies through Hayagriva, as a Python wheel; see [[Citation-Styles]] |
| Window | `frontend/src` | A DOM-free command registry and store in `frontend/src/engine/`, rendering in `frontend/src/ui/`, engine calls in `frontend/src/io/`; see [[Window]] |
| Desktop shell | `src-tauri` | Tauri 2 around the window with the engine frozen as a sidecar; see [[Desktop]] |
| Android shell | `android` | The same engine under Chaquopy and the window in a WebView; see [[Android]] |
| MCP and cite service | `backend/app/mcp`, `backend/app/service`, `backend/app/routers/cite_read.py`, `backend/app/routers/cite_write.py` | Agents and other apps, behind tokens the person approves; see [[Agents-and-MCP]] |

## Top-level folders

| Folder | What it holds |
|---|---|
| `backend/` | The engine (`backend/app/`), its tests, requirements for desktop, macOS and Android, and the frozen and Android entries |
| `frontend/` | The window |
| `native/formcite-style/` | The Rust style module (maturin) |
| `src-tauri/` | The desktop shell |
| `android/` | The Android shell |
| `setup/` | Scripts behind `./formcite`, `formcite_oc_install` and `build_app` |
| `docs/` | Reference documents for each part (`docs/README.md` lists them) |
| `templates/` | Bundled citation styles and starters |
| `demos/` | Sample libraries for the screenshots (`demos/make_demos.py`) |
| `packaging/` | Proposals for formcompiler (FormCite's registry entry), carried over by hand; nothing reads them here |
| `assets/` | Icons and screenshots |

## How a request flows

Adding a reference by DOI from the window, as an example:

1. The person types a DOI in **Add**, **By identifier** and presses **Look up**. The window's `add` command (`frontend/src/engine/add.ts`) calls the engine through `frontend/src/io/add.ts` with the window key.
2. The engine's lookup route (`backend/app/routers/lookup.py`) asks `backend/app/lookup/doi.py`, which goes out only through `backend/app/net/fetch.py`: the network master switch and the per-service switch must be on, and the call is logged.
3. The record is cleaned (`backend/app/record/normalize.py`) and shown before it is added; **Add** writes it through `backend/app/store/items.py`, and the database's triggers (`backend/app/store/migrations/0003_changes.sql`) write a row to the changes table.
4. Every open window, and agents watching, see the change through `GET /api/changes/stream`; the window inserts only that row.

## Contract for new capabilities

1. Library behavior belongs in `backend/app/store`; routes, CLI verbs and MCP tools call it, never a second copy.
2. Every outbound call goes through `backend/app/net`, with a switch and a log line (`docs/NETWORK.md`).
3. Every write must leave a row in the changes table (the triggers do this for the tables they cover; a new table needs its own) so the window and agents follow it.
4. The window's actions are commands in its registry, so menus, keys, the right-click menu and agents (`window_commands`) share them.

Related: [[Engine]] · [[Window]] · [[Agents-and-MCP]]
