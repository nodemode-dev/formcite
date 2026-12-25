# AGENTS.md · FormCite

Instructions for coding agents working on this repository. `CLAUDE.md` is the authority and `.claude/skills/formcite-harness/SKILL.md` carries the full map: the repo layout, commands, ports, the rules of the build and the hand-back. Read both before a first change.

FormCite is a local-first personal research library (Python and FastAPI engine in `backend/`, vanilla TypeScript and Vite window in `frontend/`, Tauri 2 shell in `src-tauri/`), GPL-3.0-only. It is built and released for macOS, Windows and Linux.

## Two skills

- `.claude/skills/formcite-harness/` is for changing this repository's code.
- `.claude/skills/formcite/` is for using FormCite on a person's library: finding, adding, importing, citing. An agent reaches the app through the MCP server on stdio (`./formcite mcp`, read-only unless `--allow-write`) or the command line (`./formcite cli --help`). `./formcite agents install [--dry-run]` registers the server and copies that skill for the person's agent clients; see `docs/AGENTS_INSTALL.md`.

## Working on the code

Run it with `./formcite_oc_install`, then `./formcite` (or `./formcite serve` for the engine alone on `127.0.0.1:8330`). Check the window with `npm run check` and `npm run build` in `frontend/`.

Edits are made by hand, one region per change (no sed, scripts or patches). No tests until the owner asks, no emoji, no em dash in Markdown, near-zero comments with context in `HASHOUT_LOG.md`, and a `NOTICE.md` row before any new dependency.

Commits of nodemode-ai's own work have one author and committer, `nodemode-ai` with email `mackin@nodemode.ai`, unsigned. A contributor, and any chat or agent working for one, commits under the contributor's own name and GitHub email; nobody re-authors, re-signs, squashes or rebases another person's commits. Commits carry no `Co-Authored-By:`, `Claude-Session:` or other attribution trailer, and pull requests carry no generated-with line. Work on a branch, never `main`.
