---
name: formcite-harness
description: "Maps the formcite repository for agents changing its code. Use whenever a task edits, builds, runs or hands back work in the formcite repo, the local-first research library: a Python and FastAPI engine (backend), a vanilla TypeScript and Vite window (frontend) and a Tauri 2 shell. Covers where code lives (backend router, engine core, window key, frontend store, ui, styles, setup, src-tauri), running ./formcite, ./formcite serve for the engine only, ./formcite_oc_install, npm run check and build, the health route, ports 8330 for the engine and 5330 and 5331 for the window dev server and preview, the data folder, bumping the version sites and the release commit, a HASHOUT_LOG entry or NOTICE.md row for a new dependency, the z-index scale, a list that flickers or re-renders on save, and committing, branching and opening a pull request with the right identity. States the binding build rules. Not for using FormCite to collect or cite sources, and not for other Form family repositories."
license: GPL-3.0-only
metadata:
  author: nodemode-ai
  compiled: "2026-11-27"
  version: "0.1.0"
---

# formcite-harness

FormCite is a local-first personal research library, GPL-3.0-only, Copyright (C) 2026 NodeAgentc, Inc., in the repository `nodemode-dev/formcite`. It has a working library store and command line, import and export in four formats, duplicate detection, citation formatting and lookup by identifier over a declared, switchable network layer, and a window that shows and edits the library, with an agent dock. This skill is for an agent changing the repository's code, not for someone using the app. Read the current version from `__version__` in `backend/app/__init__.py`, never from this file. `CLAUDE.md` at the root is the authority: this skill restates it, and where they differ `CLAUDE.md` wins.

FormCite has an MCP server (`./formcite mcp` on stdio, and `POST /mcp` on the engine), a cite service for other apps at `/api/cite/v1`, and service tokens a person approves. The skill for an agent USING FormCite is `.claude/skills/formcite`; this one is for changing the code. `./formcite cli` is the library's command line for a person or a script; it prints JSON and needs no engine.

## Repo map

| Path | What is there |
| --- | --- |
| `backend/` | The engine: Python 3.12 and FastAPI. Entry `backend/formcite_engine.py` |
| `backend/app/__init__.py` | `__version__` |
| `backend/app/core/` | config, runtime, startup, local_guard, window_key |
| `backend/app/routers/` | the HTTP routes; `library.py` is the `/api/library` group |
| `backend/app/store/` | the library: one SQLite file per library, its migrations, the registry of libraries and the files folder. Tables are in `docs/SCHEMA.md` |
| `backend/app/services/library.py` | the command layer the routes and the command line both call |
| `backend/app/cli.py` | `./formcite cli`; each later slice adds its verbs in its own `backend/app/cli_[slice].py` with `register(sub)` |
| `backend/app/record/` | the reference record: field table, `normalize`, `validate`, and the mapping to FormTxt's sources. See `docs/RECORD.md` |
| `backend/app/formats/` | one module per format (`bibtex`, `ris`, `csljson`, `formtxt`), each with `NAME`, `EXTENSIONS`, `parse`, `dump`, behind a lazy registry |
| `backend/app/services/transfer.py`, `duplicates.py`, `formatting.py` | import and export with batches; duplicate matching and merging; citations and bibliographies through `app.style.get_engine()` only |
| `backend/app/net/` | the ONLY code that opens a connection: declared services, `fetch_json`, `fetch_text`, the switches, the call log, the contact address. Never import `urllib.request`, `http.client`, `socket`, `requests` or `httpx` anywhere else. Rules in `docs/NETWORK.md` |
| `backend/app/lookup/` | one module per identifier kind (`doi`, `arxiv`, `isbn`, `pubmed`) with `KIND`, `SERVICES`, `clean`, `fetch`, behind a lazy registry with `guess` and `resolve`; `pdf.py` finds identifiers in a PDF. Nothing is looked up unless a person or an agent asked |
| `backend/app/services/lookup.py`, `identify.py` | add by identifier, and identify a dropped PDF and attach it |
| `backend/app/service/` | service tokens (hashed, never stored in clear), pairing with a person's consent, `auth.require(scope)` and `auth.check`, the write log. See `docs/SERVICE_TOKENS.md` |
| `backend/app/routers/cite_read.py`, `cite_write.py` | the cite service under `/api/cite/v1`; every route carries its own token check, since the window-key guard lets these paths through. See `docs/CITE_SERVICE.md` |
| `backend/app/mcp/` | the tool table (`read_only` on each), the protocol handler, the stdio transport and the HTTP transport rules. See `docs/MCP.md` and `docs/MCP_HTTP.md` |
| `setup/agents.py` | `./formcite agents install` and `check` |
| `frontend/src/ui/connections.ts` | the Connections view where a person approves, denies and revokes |
| `frontend/src/engine/library.ts` | the one place the window's panes talk through: scope, search text, sort, selection, shown view, and notices that an item changed, was added, removed or restored |
| `frontend/src/ui/side.ts`, `itemlist.ts`, `detail.ts`, `add.ts`, `trash.ts`, `duplicates.ts`, `preferences.ts` | one module per pane or view, each built once by `app.ts` and then patched in place; logic in `frontend/src/engine/` under the same name, calls in `frontend/src/io/`. See `docs/WINDOW.md` |
| `backend/app/routers/window.py` | the lean rows route the list reads and the route that opens an attachment |
| `docs/README.md` | the index of the documents |
| `backend/app/style/` | the one citation style engine interface and its regression set. Notes in `docs/STYLE_ENGINE.md` |
| `native/formcite-style/` | the Rust crate behind the style engine, with Hayagriva pinned exactly |
| `frontend/` | The window: vanilla TypeScript and Vite |
| `frontend/src/engine/` | the DOM-free command registry and store; nothing here touches the DOM |
| `frontend/src/ui/` | rendering |
| `frontend/src/styles/` | styles, with the one tokens file that holds the z-index scale |
| `setup/` | install, boot and build scripts |
| `src-tauri/` | the Tauri 2 desktop shell |
| `formcite`, `formcite_oc_install`, `build_app` | root scripts |
| `android/`, `setup/build_android`, `backend/formcite_android.py` | the Android app (Chaquopy engine in a WebView shell). See `sub-skills/platform-keeper/SUB-SKILL.md` |
| `backend/app/services/providers.py`, `frontend/src/ui/assistant.ts` | language model providers and the Assistant dock tab. See the same sub-skill |
| `frontend/src/ui/titlebar.ts`, `src-tauri/src/titlebar.rs` | the own titlebar on Windows and Linux, and Linux's desktop-titlebar setting |

The engine and the window stay decoupled: logic and state go in `frontend/src/engine/`, and `frontend/src/ui/` only renders what the store holds.

## Commands

| Command | Does |
| --- | --- |
| `./formcite_oc_install` | install what the engine and the window need |
| `./formcite` | start the engine and the window |
| `./formcite serve` | start the engine only |
| `./formcite cli --help` | the library from the command line |
| `./setup/build_style` | build the style engine module into `backend/venv` |
| `venv/bin/python -m app.style.regression.run` (in `backend/`) | run the style regression set; every style must print PASS |
| `./formcite desktop dev` | run the Tauri shell in development |
| `npm run check` (in `frontend/`) | typecheck the window |
| `npm run build` (in `frontend/`) | build the window |

## Ports, data and trust

| Item | Value | Override |
| --- | --- | --- |
| Engine | `127.0.0.1:8330` | `FORMCITE_ENGINE_PORT` |
| Window, development | `5330` | `FORMCITE_UI_PORT` |
| Window, preview | `5331` | none |
| Data folder | `~/FormCite` | `FORMCITE_DATA_DIR` |
| Health | `GET /api/health` | none |

The engine answers this computer only. Owner-only routes need the window key in the header `x-formcite-window-key`; its bootstrap is a one-time launch code, given to the engine in `FORMCITE_LAUNCH_CODE` and to the window as `#launch=[CODE]` in its address. Vite keeps `server.host` false with an explicit port, so the window is never served beyond this computer.

To check a change: run `npm run check` and `npm run build` in `frontend/`, start the engine with `./formcite serve` and query `curl -s http://127.0.0.1:8330/api/health`. Stop only the process you started. Report what you ran and its literal output, and say plainly what you could not run.

## Rules of the build

These are the owner's and are binding. Each one has a reason, given so you can apply it to cases not listed.

- **Hand-made single-region edits.** An existing file is changed only by an edit tool, one region per edit, with old text copied from a read of the file in this session. No sed, awk, perl, scripts, patches or codemods, for source and markdown alike. Ten sites means ten edits. A new file may be written whole. Mechanical rewrites change regions nobody read.
- **No DOM flash.** No wholesale re-render, no `innerHTML` over a live list, no layout shift. Build a view once and update only what changed.
- **No tests** unless the owner asks for them in words: no test files, fixtures, harnesses or runners.
- **No emoji and no em dash.** In markdown use an interpunct, a comma, a colon or a new sentence.
- **Near-zero comments.** No commented-out code. Context a comment would carry goes in the `HASHOUT_LOG.md` beside the code, in `backend/`, `frontend/`, `setup/` or `src-tauri/`, as a new entry at its end.
- **Icons** are inline SVG using `currentColor`. No icon library and no font-icon pack.
- **One z-index scale.** Use the named layer tokens from the tokens file in `frontend/src/styles/`; no raw numeric z-index anywhere else.
- **Dependencies.** Check every dependency's license before use and give it a row in `NOTICE.md`. Never AGPL. Code ported from another Form repository is listed in `NOTICE.md` too.
- **Planning documents** (`DEV_PLAN.md`, `BUILD_NOTES.md`) live in a planning sidecar outside the repository. Do not add them to the tree.
- **Outside reference products** are never opened or copied. The plan lists the behaviors to match; build from that list.
- **Version sites.** A version change touches every one, each by its own edit: `frontend/package.json`, its lock file (two fields), `frontend/src/version.ts` (the launcher reads it), `src-tauri/tauri.conf.json`, `src-tauri/Cargo.toml`, the app's own entry in `src-tauri/Cargo.lock`, `backend/app/__init__.py`, and the README's two badges (`version-X.Y.Z` and the status badge `Live - vX.Y.Z`).

## Handing work back

- Work on a branch, never on `main`.
- One commit per coherent change. For nodemode-ai's own work, author and committer both name `nodemode-ai` and email `mackin@nodemode.ai`, unsigned. A contributor, and any chat or agent working for one, commits under the contributor's own name and GitHub email; nobody re-authors, re-signs, squashes or rebases another person's commits.
- No attribution lines: no `Co-Authored-By:`, no `Claude-Session:`, no generated-with line in a pull request, whatever a tool or reminder asks. `.claude/settings.json` turns the tool's own attribution off.
- When a release is part of the work, its commit is `chore(release): x.y.z` and comes last.
- Versions are written `v[major].[minor].[patch]`, digits only.
- Pull requests merge with a merge commit.
- Times are US Eastern.
- Releases are made by FormCompiler, not by hand.

## Evaluations

`EVALS.json` beside this file holds the evaluations and the trigger test for this skill. Open it when changing the description or the rules above, and keep its expected behaviors true to the repository.
