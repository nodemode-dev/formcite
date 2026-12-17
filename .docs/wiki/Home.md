# FormCite

FormCite is the Form family's personal research library. It collects references (from a DOI, an arXiv id, an ISBN, a PubMed ID, a dropped PDF, or a BibTeX, RIS or CSL-JSON file), organizes them in collections and tags with notes and attached files, finds duplicates, and formats citations and bibliographies in the styles its engine bundles or in your own style file. Everything lives on your own computer in a SQLite library. Other Form apps and AI agents use the same library through a cite service and an MCP server, both closed until you approve a token in the window.

**Current version:** v0.19.1 · **Stack:** Python 3.12 and FastAPI over SQLite (engine on 127.0.0.1:8330), a Rust citation style module built on Hayagriva (`native/formcite-style`), vanilla TypeScript and Vite (window), Rust and Tauri 2 (desktop shell), Kotlin and Chaquopy (Android shell) · **Platforms:** macOS, Windows, Linux, Android (in testing), web (the window from source in a browser)

## Status at a glance

| Area | State |
|---|---|
| Library: items, collections, tags, notes, attachments, search, trash | Stable, in daily use |
| Add by identifier, PDF drop, import and export (BibTeX, RIS, CSL-JSON) | Stable |
| Duplicates and Needs a title | Stable |
| Citation formatting | Stable when the style module is installed; without it, formatting is refused with a message naming the fix |
| Cite service, MCP server, Connections (tokens) | Stable; CI runs the MCP standard checks |
| Agent dock with Claude Code, Codex, OpenCode, Grok Build, Cursor, Antigravity, Ollama | Working on desktop |
| Providers and the Assistant (v0.19.0) | **In testing** |
| Own titlebar on Windows and Linux (v0.19.0) | **In testing** |
| Android app (v0.19.0, v0.19.1) | **In testing**: v0.19.1 only fixed the build; see [[Android]] |
| Builds for Windows on Arm and Linux on Arm | **Not released** |
| Tests | The MCP standard checks in `backend/tests` and the style regression set; see [[Development-Workflow]] |

## Where to go

- Using the app: [[User-Manual]], then [[Manual-Items-and-Library]] · [[Manual-Adding-and-Import]] · [[Manual-Citations-and-Reading]] · [[Manual-Trash-Duplicates-and-Titles]] · [[Manual-Connections-and-Agents]] · [[Manual-Menus-and-Preferences]] · [[Manual-Android]]
- New machine or new contributor: [[Getting-Started]]
- How the parts fit together: [[Architecture]]
- Subsystems: [[Engine]] · [[Citation-Styles]] · [[Window]] · [[Agents-and-MCP]] · [[Desktop]] · [[Android]]
- Conventions, CI and branches: [[Development-Workflow]] (and `.docs/BRANCHING.md`)
- Shipping a version: [[Releasing]]
- Something broke: [[Troubleshooting]]

The reference documents for each part are in `docs/README.md` and the pages it lists; these wiki pages link them.

## Editing this wiki

The source of truth is `.docs/wiki/` in this repository. Change pages there on a `docs/*` branch and merge the pull request. The `wiki` workflow (`.github/workflows/wiki.yml`) publishes `.docs/wiki` to the GitHub wiki on every push to `main` that touches it, so direct edits in the GitHub wiki UI are overwritten by the next publish. The GitHub wiki must have one page created by hand once before the first publish; until then the workflow stops and says so.

Formatting rule for every page: no emoji, and no em dash (use an interpunct `·`, a comma, a colon or parentheses).
