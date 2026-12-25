# FormCite

A local-first personal research library: a Python 3.12 and FastAPI engine, a vanilla TypeScript and Vite window, and a Tauri 2 shell. GPL-3.0-only, Copyright (C) 2026 NodeAgentc, Inc. Repository `nodemode-dev/formcite`. Status: live, built and released for macOS, Windows and Linux; the version is `__version__` in `backend/app/__init__.py`.

## Repo layout notes

- `frontend/src/engine/` is the DOM-free command registry and store; `frontend/src/ui/` only renders.
- `frontend/src/styles/` holds the one tokens file with the z-index scale.
- `setup/` holds the install, boot and build scripts behind the root `formcite`, `formcite_oc_install` and `build_app`.
- Each of `backend/`, `frontend/`, `setup/` and `src-tauri/` keeps a `HASHOUT_LOG.md` for the context code comments would carry.
- `DEV_PLAN.md` and `BUILD_NOTES.md` live in a planning sidecar outside this repository.

## Agents using FormCite

An agent reaches FormCite two ways: the MCP server on stdio, `./formcite mcp` (read-only unless started with `--allow-write`; each change goes to the running engine, which asks the person in its window), and the command line, `./formcite cli ...` (`./formcite cli --help`). `./formcite agents install [--dry-run]` registers the server for the person's own agent clients and `./formcite agents check` reports what is registered; `docs/AGENTS_INSTALL.md` lists every file it writes. The repository carries no `.mcp.json`.

## Rules in brief

Existing files change only by hand-made single-region edits (no sed, scripts, patches or codemods). No DOM flash or wholesale re-render. No tests unless the owner asks in words. No emoji, no em dash. Near-zero comments. Inline `currentColor` SVG icons only. Every dependency licence-checked and listed in `NOTICE.md`, never AGPL. Outside reference products are never opened or copied. Commits: one per coherent change, with no attribution lines, on a working branch, never `main`. nodemode-ai's own work is committed as `nodemode-ai` with email `mackin@nodemode.ai`, unsigned. A contributor, and any chat or agent working for one, commits under the contributor's own name and GitHub email; nobody re-authors, re-signs, squashes or rebases another person's commits.

## Skills

- `.claude/skills/formcite-harness/` · the map for changing this repository: layout, commands, ports and data folder, the window key, the version sites, the rules of the build, and how work is handed back.
- `.claude/skills/formcite/` · for an agent using FormCite on a person's library (search, add, import, cite, bibliography), not changing its code. `./formcite agents install` copies it to the person's clients.

Route every change to this repository through `formcite-harness` first.
