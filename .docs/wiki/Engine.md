# Engine

The engine is FormCite's Python 3.12 FastAPI service on 127.0.0.1:8330. It owns the libraries in the data folder (`~/FormCite` by default, or `FORMCITE_DATA_DIR`), and every door into FormCite (window, command line, cite service, MCP, Android) uses its store. The command line works without a running engine by opening the store directly.

## Layout

| Path | What lives there |
|---|---|
| `backend/formcite_engine.py` | Engine entry: selfcheck, lock, logging, uvicorn |
| `backend/app/main.py` | The FastAPI app, middleware, the discovery file |
| `backend/app/core/` | Config, the data folder, the local guard, the window key, the agent key, runtime and startup |
| `backend/app/store/` | The SQLite library: items, collections, tags, notes, attachments, files, search, saved searches, batches, libraries, the changes table, migrations in `backend/app/store/migrations/` |
| `backend/app/record/` | The reference record (CSL-JSON): fields and normalization (`docs/RECORD.md`) |
| `backend/app/formats/` | BibTeX, RIS, CSL-JSON and FormTxt readers and writers |
| `backend/app/lookup/` | DOI (doi.org, Crossref, DataCite), arXiv, ISBN (Open Library), PubMed, and finding an identifier in a PDF |
| `backend/app/net/` | Every outbound call: switches, pacing, TLS, the call log (`docs/NETWORK.md`) |
| `backend/app/services/` | Library, transfer, lookup, identify, duplicates, titles, formatting, full text, the opener, providers, terminals, the window bridge |
| `backend/app/service/` | The cite service's tokens, pairing and write log (`docs/SERVICE_TOKENS.md`) |
| `backend/app/mcp/` | The MCP server over stdio and HTTP |
| `backend/app/style/` | The bridge to the Rust style module and its regression set; see [[Citation-Styles]] |
| `backend/app/routers/` | HTTP routes, one module per area |
| `backend/app/cli.py` and `cli_*.py` | `./formcite cli` verbs |

## How it works

The engine refuses any host but loopback and any origin but the window's (`backend/app/core/local_guard.py`). The window trades a one-time launch code for a window key, and every `/api` call carries it. Other apps and agents get tokens only after the person approves them under Connections.

Writes go through `backend/app/store`, and SQL triggers record each change in the `changes` table; `GET /api/changes/stream` streams them to the window (and the MCP server) so every view follows changes made elsewhere. Lookups and every other outbound call go through `backend/app/net`, which refuses when the master switch or the service's own switch is off, and logs each call.

## The contract

1. Library rules live in the store; routes, CLI verbs and MCP tools call the same functions.
2. A schema change is a new numbered migration in `backend/app/store/migrations/` and a line in `docs/SCHEMA.md`.
3. A new outbound service is declared in `backend/app/net/services.py` with its switch, and documented in `docs/NETWORK.md`.
4. Context goes in `backend/HASHOUT_LOG.md`, not in code comments.

## Gotchas

- One engine per data folder: the engine takes a lock and a second one on the same folder does not start.
- Formatting is refused when the style module is not installed: 422 from the window's route, 503 from the cite service; see [[Citation-Styles]].
- System programs the engine starts get the user's library path, not the frozen bundle's (`backend/app/core/child_env.py`).

## Related

[[Architecture]] · [[Citation-Styles]] · [[Agents-and-MCP]]
