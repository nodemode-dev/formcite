# Development Workflow

How changes are made in FormCite. The branch model and tag format are in `.docs/BRANCHING.md`; the release steps are on [[Releasing]]. Route every change through the `formcite-harness` skill (`.claude/skills/formcite-harness/`) first.

## Conventions

- **HASHOUT logs, not comments.** Source files stay comment-free. Each of `backend/`, `frontend/`, `setup/`, `src-tauri/`, `android/` and `native/formcite-style/` keeps a HASHOUT_LOG.md; read it before editing that part. DEV_PLAN and BUILD_NOTES live in a planning sidecar outside this repository.
- **Surgical edits.** Existing files change only by hand-made single-region edits (no sed, scripts, patches or codemods).
- **No DOM flash** and no wholesale re-render; inline `currentColor` SVG icons only; z-index from the tokens file.
- **Tests** only when the owner asks in words.
- **Versions** are `vX.Y.Z` with dots.
- **Commits** of nodemode-ai's own work have one author and committer, `nodemode-ai <mackin@nodemode.ai>`. A contributor, and any chat or agent working for one, commits under the contributor's own name and GitHub email; nobody re-authors, re-signs, squashes or rebases another person's commits. No attribution trailers; subjects follow `type(area): summary`.
- **Text rules.** No emoji, no em dash.
- **Licences.** Every dependency is licence-checked and listed.
- **The network.** Every outbound call goes through `backend/app/net` with a switch and a log line (`docs/NETWORK.md`).

## What CI runs

`.github/workflows/ci.yml`:

| Job | What it runs |
|---|---|
| window | `npm ci`, `npm run check` (type check), `npm run build` in `frontend/` |
| engine | The MCP standard checks (`python -m pytest -q tests` in `backend/`), then starts the engine and waits for its health answer |
| style | On macOS arm64 and x64, Linux x64 and arm64, and Windows x64: builds the locked release wheel of `native/formcite-style`, installs it, runs the style regression set, and keeps the wheel |

`.github/workflows/wiki.yml` publishes `.docs/wiki` to the GitHub wiki on pushes to main that touch it.

## Pull requests

Branch from main (`feat/...`, `fix/...`, `docs/...`), keep one subject per branch, open a pull request into main, and merge it with a merge commit. The owner pushes and merges. Packaging and releases are left to formcompiler.

## Related

[[Getting-Started]] · [[Releasing]] · [[Troubleshooting]]
