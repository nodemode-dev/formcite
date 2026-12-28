# HASHOUT_LOG · backend · formcite

Living log of all comment content, explainers, rationale, TODOs, & removed (hashed-out) code for this side of the repo. Source files stay comment-free per dev-rules `sub-skills/hashout-log/SUB-SKILL.md`; everything they would have said lives here, indexed. This file is also the compressed contextual map of this side: read it first, then edit code surgically.

Current build version: v0.21.0
Last updated: 2026-12-08 (US Eastern) · trusted certificates on every Linux, and system programs started without the bundle's library path
Last updated: 2026-12-25 (US Eastern) · dates the style engine cannot take, saved search operators, one pairing request per ask

---

## Org-navi-map

Keep this tree matching the real repo state at the current version; one few-word role note per file.

```
backend/
├── HASHOUT_LOG.md             this log
├── .env.example               FORMCITE_* settings a local .env may set
├── formcite_engine.py         engine entry: selfcheck, lock, logging, uvicorn on 127.0.0.1:8330
├── requirements.txt           pinned deps (Linux, Windows)
├── requirements_macos.txt     same deps, unpinned
├── oc_install                 venv + pip install (POSIX)
├── oc_install.bat             venv + pip install (Windows)
├── boot_backend               dev server, uvicorn --reload (POSIX)
├── boot_backend.bat           dev server, uvicorn --reload (Windows)
└── app/
    ├── __init__.py            __version__
    ├── cli.py                 ./formcite cli: argparse verbs over services/library.py, JSON out
    ├── cli_duplicates.py      ./formcite cli duplicates list and merge
    ├── cli_format.py          cli verbs format, styles over services/formatting.py
    ├── cli_lookup.py          cli verbs add, lookup, lookup-kinds over services/lookup.py
    ├── cli_network.py         cli verbs network list, on, off, enable, disable, log
    ├── cli_service.py         cli verbs service requests, approve, deny, tokens, revoke, issue
    ├── cli_transfer.py        cli verbs import, export, formats over services/transfer.py
    ├── main.py                FastAPI app, middleware, discovery file, registry mount
    ├── core/
    │   ├── __init__.py        package marker
    │   ├── child_env.py       environment for system programs the engine starts: the user's LD_LIBRARY_PATH, not the bundle's
    │   ├── config.py          names, ports, env, data folder, CORS origins
    │   ├── local_guard.py     loopback host + allowed origin gate
    │   ├── runtime.py         log files, engine lock claim and release
    │   ├── startup.py         process checks, lock rules, shell watch
    │   └── window_key.py      window key, launch code exchange, write guard
    ├── formats/
    │   ├── __init__.py        format registry: FORMATS, names, get, detect, lazy loading
    │   ├── bibtex.py          BibTeX format: NAME, EXTENSIONS, parse, dump, unique keys
    │   ├── bibtex_lex.py      .bib reader: entries, @string, months, # joins, line errors
    │   ├── bibtex_map.py      BibTeX entry types and fields to CSL-JSON and back, citation keys
    │   ├── bibtex_names.py    BibTeX name lists to CSL names (First, von, Last, Jr) and back
    │   ├── bibtex_text.py     LaTeX accents and specials to Unicode, and the reverse escapes
    │   ├── csljson.py         CSL-JSON format: shape checks with line numbers, stable writer
    │   ├── ris.py             RIS format: NAME, EXTENSIONS, parse, dump
    │   ├── ris_reader.py      RIS records TY to ER, continuation lines, line errors, render
    │   ├── ris_tags.py        RIS tags to CSL fields and back, fixed write order
    │   ├── ris_types.py       RIS reference types to CSL types and back
    │   └── ris_values.py      RIS names, dates, pages, ISBN or ISSN
    ├── mcp/
    │   ├── __init__.py        package marker
    │   ├── tools.py           MCP tool table: TOOLS, listing(allow_write), call(name, arguments, allow_write)
    │   ├── protocol.py        one JSON-RPC message in, one answer or None out: initialize, ping, tools/*
    │   └── stdio.py           ./formcite mcp: newline-delimited JSON-RPC on stdin/stdout, logs on stderr
    ├── lookup/
    │   ├── __init__.py        lookup registry: KINDS, get, guess, resolve, lazy kind loading
    │   ├── arxiv.py           arXiv lookup: KIND, SERVICES, clean, fetch, export.arxiv.org registered
    │   ├── arxiv_atom.py      arXiv API Atom answer to plain dicts, guarded XML reading
    │   ├── arxiv_id.py        arXiv identifier forms: clean() to the canonical id, no network
    │   ├── arxiv_map.py       one parsed arXiv entry to a CSL-JSON preprint record
    │   ├── guess.py           guess(): the kind and value of a free string, no network
    │   ├── isbn.py            ISBN lookup: KIND, SERVICES, clean to 13 digits, fetch
    │   ├── isbn_digits.py     ISBN-13 and ISBN-10 check digits, ISBN-10 to ISBN-13
    │   ├── isbn_map.py        Open Library jscmd=data answer to a CSL-JSON book
    │   ├── pubmed.py          PubMed ID lookup: KIND, SERVICES, clean, fetch through E-utilities
    ├── net/
    │   ├── __init__.py        the seam: register, fetch_json, fetch_text, the three errors
    │   ├── calllog.py         network-log.jsonl: one line per call, rotated once at 1 MB
    │   ├── errors.py          NetworkOff, NetworkError, RemoteNotFound
    │   ├── fetch.py           https only, registered hosts, redirects, size cap, gzip, User-Agent
    │   ├── overview.py        list services with switches, flip switches, read the log
    │   ├── pace.py            polite minimum gap between calls to one service
    │   ├── services.py        registry of services: name, host, purpose, docs, interval
    │   ├── switches.py        network.json: network and per-service switches, FORMCITE_OFFLINE
    │   └── tls.py             the one SSL context: platform defaults, system CA bundles, certifi
    ├── record/
    │   ├── __init__.py        package marker
    │   ├── fields.py          CSL field table, kinds, item types
    │   ├── normalize.py       normalize(), validate() for one CSL record
    │   └── formtxt.py         to_sources(), from_sources(): FormTxt sources shape
    ├── routers/
    │   ├── __init__.py        package marker
    │   ├── duplicates.py      duplicates group: /api/library/duplicates... over services/duplicates.py
    │   ├── format.py          format group: /api/format/... over services/formatting.py
    │   ├── library.py         library group: /api/library/... over services/library.py
    │   ├── lookup.py          lookup group: /api/library/lookup, items/from-identifier, lookup/kinds
    │   ├── mcp_http.py        POST /mcp at the root: MCP over local HTTP; GET and DELETE answer 405
    │   ├── network.py         network group: /api/network services, switches, log
    │   ├── pair.py            pair group: /api/cite/v1/pair ask and collect a token
    │   ├── registry.py        command-group registry, the one place groups are registered
    │   ├── service.py         service group: /api/service requests and tokens, window key on every method
    │   ├── system.py          system group: health, window key, ping
    │   └── transfer.py        transfer group: /api/library import, export, formats, batches
    ├── service/
    │   ├── __init__.py        package marker
    │   ├── auth.py            Caller, check, require, Forbidden: service token checks
    │   ├── pairing.py         pairing requests: ask, approve, deny, collect once
    │   └── store.py           service.json: hashed tokens and pairing requests
    ├── services/
    │   ├── duplicates.py      duplicate match, groups and merge over stored match keys
    │   ├── __init__.py        package marker
    │   ├── formatting.py      citations, bibliographies, style list through get_engine()
    │   ├── library.py         command layer: one connection per library, composes the store
    │   ├── lookup.py          preview and add by identifier: resolve, duplicate check, lookup batch
    │   └── transfer.py        import batches, duplicate skip, export through the format registry
    ├── style/
    │   ├── __init__.py        get_engine(), the one shared style engine
    │   ├── dates.py           fits odd dates to the style engine and puts their words back
    │   ├── engine.py          StyleEngine protocol, StyleEngineUnavailable
    │   ├── hayagriva_engine.py  backend over the formcite_style Rust module, lazy import
    │   └── regression/
    │       ├── __init__.py    package marker
    │       ├── references.json  20 invented CSL-JSON references
    │       ├── citations.json   19 citations: single, locators, multi-source, suppress-author
    │       ├── custom/        independent .csl files rendered through render_with_style
    │       ├── expected/      one rendered JSON per case, from the pinned engine
    │       └── run.py         PASS or FAIL per case, --update, --diff, --expected DIR
    └── store/
        ├── __init__.py        package marker
        ├── attachments.py     attachment rows: record, get, list, remove
        ├── batches.py         import batches
        ├── collections.py     nested ordered collections, membership
        ├── db.py              open, migrate, tx, ids, UTC times
        ├── errors.py          NotFound, Invalid
        ├── files.py           attachment storage: copy, move, link, by-hash layout
        ├── items.py           items from CSL-JSON, creators, list, trash, purge
        ├── libraries.py       library registry at <data>/libraries.json, one current
        ├── migrations/
        │   ├── 0001_library.sql  schema version 1, every table and the FTS5 index
        │   └── 0002_match_keys.sql  match_keys side table for duplicate detection
        ├── matchkeys.py       DOI and title keys, folding, lazy refresh of match_keys
        ├── notes.py           Markdown notes per item
        ├── relations.py       item to item links: cites, related
        ├── search.py          FTS5 index upkeep and full-text search
        ├── searches.py        saved searches as JSON rules, rule compiler
        └── tags.py            tags and item tags
```

---

## Table of contents

- [formcite_engine.py](#formcite-engine)
- [requirements.txt and requirements_macos.txt](#requirements)
- [oc_install and oc_install.bat](#oc-install)
- [boot_backend and boot_backend.bat](#boot-backend)
- [.env.example](#env-example)
- [app/__init__.py](#app-init)
- [app/cli.py](#app-cli)
- [app/cli_duplicates.py](#app-cli-duplicates)
- [app/cli_format.py](#app-cli-format)
- [app/cli_lookup.py](#app-cli-lookup)
- [app/cli_network.py](#app-cli-network)
- [app/cli_transfer.py](#app-cli-transfer)
- [app/main.py](#app-main)
- [app/core/__init__.py](#app-core-init)
- [app/core/config.py](#app-core-config)
- [app/core/local_guard.py](#app-core-local-guard)
- [app/core/runtime.py](#app-core-runtime)
- [app/core/startup.py](#app-core-startup)
- [app/core/window_key.py](#app-core-window-key)
- [app/formats/__init__.py](#app-formats-init)
- [app/formats/bibtex.py](#app-formats-bibtex)
- [app/formats/bibtex_lex.py](#app-formats-bibtex-lex)
- [app/formats/bibtex_map.py](#app-formats-bibtex-map)
- [app/formats/bibtex_names.py](#app-formats-bibtex-names)
- [app/formats/bibtex_text.py](#app-formats-bibtex-text)
- [app/formats/csljson.py](#app-formats-csljson)
- [app/formats/ris.py and ris_*.py](#app-formats-ris)
- [app/lookup/__init__.py](#app-lookup-init)
- [app/lookup/arxiv.py and arxiv_*.py](#app-lookup-arxiv)
- [app/lookup/guess.py](#app-lookup-guess)
- [app/lookup/isbn.py and isbn_*.py](#app-lookup-isbn)
- [app/lookup/pubmed.py and pubmed_*.py](#app-lookup-pubmed)
- [app/mcp/](#app-mcp): tools.py, protocol.py, stdio.py
- [app/net/](#app-net)
- [app/record/fields.py](#app-record-fields)
- [app/record/normalize.py](#app-record-normalize)
- [app/record/formtxt.py](#app-record-formtxt)
- [app/routers/__init__.py](#app-routers-init)
- [app/routers/duplicates.py](#app-routers-duplicates)
- [app/routers/format.py](#app-routers-format)
- [app/routers/library.py](#app-routers-library)
- [app/routers/lookup.py](#app-routers-lookup)
- [app/routers/network.py](#app-routers-network)
- [Phase 5 · service credentials (slice C1)](#phase-5-service-credentials): app/service/, app/routers/pair.py, app/routers/service.py, app/cli_service.py
- [app/routers/registry.py](#app-routers-registry)
- [app/routers/system.py](#app-routers-system)
- [app/routers/transfer.py](#app-routers-transfer)
- [app/services/duplicates.py](#app-services-duplicates)
- [app/services/formatting.py](#app-services-formatting)
- [app/services/library.py](#app-services-library)
- [app/services/lookup.py](#app-services-lookup)
- [app/services/transfer.py](#app-services-transfer)
- [app/store/attachments.py](#app-store-attachments)
- [app/store/batches.py](#app-store-batches)
- [app/store/collections.py](#app-store-collections)
- [app/store/db.py](#app-store-db)
- [app/store/errors.py](#app-store-errors)
- [app/store/files.py](#app-store-files)
- [app/store/items.py](#app-store-items)
- [app/store/libraries.py](#app-store-libraries)
- [app/store/matchkeys.py](#app-store-matchkeys)
- [app/store/migrations/0001_library.sql](#app-store-migrations)
- [app/store/migrations/0002_match_keys.sql](#app-store-migrations-0002)
- [app/store/notes.py](#app-store-notes)
- [app/store/relations.py](#app-store-relations)
- [app/store/search.py](#app-store-search)
- [app/store/searches.py](#app-store-searches)
- [app/store/tags.py](#app-store-tags)
- [app/style/hayagriva_engine.py](#app-style-hayagriva-engine)
- [app/style/regression/run.py](#app-style-regression-run)

---

## formcite_engine.py {#formcite-engine}

### formcite_engine.py · module
- refers-to: formcite_engine.py :: whole file
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Ported from FormTxt `backend/formtxt_engine.py`. `--selfcheck` prints a JSON line of Python, fastapi, uvicorn and pydantic versions and whether `app.main` imports. `serve()` makes the data folder, starts the rotating log under `<data>/Logs`, claims `<data>/engine.lock`, watches the shell process named by `FORMCITE_SHELL_PID` or `FORMCITE_PARENT_PID`, then runs uvicorn on 127.0.0.1 at `config.port()` (8330 unless `FORMCITE_ENGINE_PORT` or argv[1]; 0 picks a free port). Exit codes: 2 busy lock, 3 server never started, 4 frozen build run alone, 5 data folder unusable. A bundled `frontend_dist` beside a frozen build sets `FORMCITE_DIST` and `FORMCITE_DESKTOP=1`; no packaging exists yet, so that branch is untried.

### formcite_engine.py · serve · removed window-key stdout mode
- refers-to: formcite_engine.py :: serve (before the SIGTERM handler)
- kind: removed-code
- logged: v0.1.0 · 2026-11-26

```python
    from app.core import window_key

    if window_key.stdout_mode():
        print(window_key.LINE + window_key.KEY, flush=True)
```
FormTxt could print the key on stdout for its shell. FormCite hands the key over through the one-time launch code exchange instead, so this mode and `FORMTXT_PORT` as a port fallback were not ported.

### formcite_engine.py · serve · the SIGTERM handler closes the dock's tabs
- refers-to: formcite_engine.py :: serve, `leave`
- kind: fix
- logged: v0.15.0 · 2026-12-01 14:22 EST

The handler ends the process with `os._exit(0)`, which runs no `atexit` hook, so the agent dock's open tabs kept their tokens and terminals past the engine's end. It now calls `app.services.agent_programs._leave()` first (forget every live token, close every terminal), then releases the data folder as before. Imported inside the handler so a plain engine start loads nothing extra. Asked for by the lead.

---

## requirements.txt and requirements_macos.txt {#requirements}

### requirements · membership
- refers-to: requirements.txt, requirements_macos.txt :: package list
- kind: rationale
- logged: v0.1.0 · 2026-11-26

Only fastapi and uvicorn[standard] (pydantic and starlette come with fastapi), at the donor's pins. Every document, PDF, OCR, keyring and terminal dependency of the donor was left out with its feature. The macOS file is unpinned per dev-rules backend.md, unlike the donor's.

---

## oc_install and oc_install.bat {#oc-install}

### oc_install · whole file
- refers-to: oc_install, oc_install.bat
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Ported verbatim except the `[formcite]` message prefix. Finds Python 3.12 or newer, creates `backend/venv`, upgrades pip, installs `requirements_macos.txt` on macOS and `requirements.txt` elsewhere. The `.bat` twin always uses `requirements.txt`.

---

## boot_backend and boot_backend.bat {#boot-backend}

### boot_backend · uvicorn line
- refers-to: boot_backend, boot_backend.bat :: last line
- kind: warning-context
- logged: v0.1.0 · 2026-11-26

Dev server: `uvicorn app.main:app --reload` on `FORMCITE_HOST` (127.0.0.1) and `FORMCITE_ENGINE_PORT` (8330). It skips the engine lock and logging that `formcite_engine.py` does. Under `--reload` each reloaded worker re-reads the environment, so a `FORMCITE_LAUNCH_CODE` set for this script would be exchangeable once per reload; the launch code is meant for `formcite_engine.py`, not this script.

---

## .env.example {#env-example}

### .env.example · keys
- refers-to: .env.example
- kind: explainer
- logged: v0.1.0 · 2026-11-26

`config._load_env_file` reads `backend/.env` and only sets keys not already in the environment. `FORMCITE_LAUNCH_CODE` is deliberately absent: it comes from the launching shell only.

---

## app/__init__.py {#app-init}

### app/__init__.py · __version__
- refers-to: app/__init__.py :: __version__
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Single version site for the engine; `config.VERSION` and `/api/health` read it.

---

## app/cli.py {#app-cli}

### app/cli.py · verbs and output
- refers-to: app/cli.py :: parser, main, _from_caller
- kind: explainer
- logged: v0.3.0 · 2026-11-27

Run as `./formcite cli ...` (the launcher runs `venv/bin/python -m app.cli` from `backend/`), in-process against the current library; no engine needed. Groups: `library list|new|use`, `item add|show|list|edit|trash|restore|purge|attach`, `collection new|list|add|remove`, `tag add|remove|list`, `note add|list`, `search`. Each verb stores `run` (a service call) and `say` (the stderr sentence) with `set_defaults`. Success: JSON on stdout, one sentence on stderr, exit 0. Store, file and library errors: one sentence on stderr, exit 1; argparse usage errors exit 2. Because the launcher changes directory, `item attach` resolves a relative PATH against `FORMCITE_CALLER_DIR`, which the root `formcite` exports. `close_all` runs in `finally` so the WAL is checkpointed on exit.

---

## app/cli_duplicates.py {#app-cli-duplicates}

### app/cli_duplicates.py · list and merge
- refers-to: app/cli_duplicates.py :: register, _listed, _merged
- refers-to: app/cli.py :: parser (one entry, `cli_duplicates.register`, in the builder tuple)
- kind: explainer
- logged: v0.4.0 · 2026-11-27

`duplicates list` prints `{groups, count}` as JSON and, on stderr, one line per group with each item's id, title and year. `duplicates merge KEEP OTHER...` prints the merge answer (with the kept item in full) and a sentence counting what moved. Errors follow `cli.main`: unknown id or refusal, one sentence and exit 1.

---

## app/cli_format.py {#app-cli-format}

### app/cli_format.py · format and styles
- refers-to: app/cli_format.py :: register, _format_run, _format_say, _styles_run
- kind: explainer
- logged: v0.4.0 · 2026-11-27

Hooked into `cli.py` by one `__import__("app.cli_format", ...).register(sub)` line in `parser`. `format --style NAME --ids ID... [--locale L] [--html]` renders the ids as one citation group and their bibliography in one library session (`formatting.format_both`). Stdout keeps the command line's JSON contract (`citation` and `bibliography[{id, entry}]`, text or HTML by `--html`); the stderr sentence is the readable form: style line, `Citation:` line, then one indented line per entry. `styles` lists `COMMON`, `--all` every engine name. Unknown style, missing id and engine not built reach `cli.main` as `Invalid` or `NotFound`: one sentence, exit 1.

## app/cli_lookup.py {#app-cli-lookup}

### app/cli_lookup.py · add, lookup, lookup-kinds
- refers-to: app/cli_lookup.py :: register, _added, _previewed
- kind: explainer
- logged: v0.5.0 · 2026-11-27

Top-level `add IDENTIFIER [--duplicates skip|add]` is the plan's `./formcite cli add doi=VALUE`; it does not clash with `item add key=value`, which is a verb inside the `item` group. `lookup IDENTIFIER` is the preview and adds nothing. `lookup-kinds` lists kinds and whether each module has landed. The identifier is one argument read by `lookup.guess`, so quote a value with spaces. Network failures reach `cli.main` as `Invalid` or `NotFound` and print their own sentence with exit 1. Hooked by one `__import__("app.cli_lookup", ...)` line in `cli.parser`.

---

## app/cli_network.py {#app-cli-network}

### app/cli_network.py · register
- refers-to: app/cli_network.py :: register, _list_say, _log_say
- kind: explainer
- logged: v0.5.0 · 2026-11-27

`./formcite cli network list | on | off | enable NAME | disable NAME | log [--limit N]` (default 20) over `app/net/overview.py`. JSON on stdout, the readable table on stderr like every verb. Hooked into `cli.py` by one `__import__` line.

---

## app/cli_transfer.py {#app-cli-transfer}

### app/cli_transfer.py · import, export, formats
- refers-to: app/cli_transfer.py :: register, _export, _from_caller
- kind: explainer
- logged: v0.4.0 · 2026-11-27

Hooked into `cli.py` by one `__import__("app.cli_transfer", ...).register(sub)` line in `parser`. File paths resolve against `FORMCITE_CALLER_DIR` (set by the `./formcite` launcher) like `item attach`. `import` prints the service answer as JSON. `export` without `--out` cannot go through `cli.main`, which JSON-dumps every result: it writes the raw text to stdout, the sentence to stderr, closes the library connections and leaves with `SystemExit(0)`. With `--out` it writes the file and returns `{path, format, bytes}` like any other verb. Since 0.20.2 a file already there is kept unless `--force` is given, and the text goes to a file beside it that takes its place in one step. A link is followed to its real file first, so the link stays; a device or a pipe cannot be replaced and is written straight.

---

## app/main.py {#app-main}

### app/main.py · middleware order
- refers-to: app/main.py :: add_middleware calls
- kind: warning-context
- logged: v0.1.0 · 2026-11-26

Starlette runs the last added middleware first: LocalGuard (loopback host and allowed origin) runs before WindowKeyGuard, which runs before CORS. Routes come only from `registry.mount(app)`. The lifespan writes `<data>/engine.json` (port, pid, version, desktop, started) and removes it on shutdown if it is still ours.

### app/main.py · removed FormTxt routers and services
- refers-to: app/main.py :: imports, lifespan, include_router block
- kind: removed-code
- logged: v0.1.0 · 2026-11-26

FormTxt's documents, templates, data, formula, blocks, stock, refs, review, versions, exchange, printing, proofing, ai, objects, collab, reports, commands, live, mcp, terminal and claude_code routers, and the terminal and Claude service hooks in the lifespan, were not ported. New FormCite features join as command groups through `app/routers/registry.py`.

---

## app/core/__init__.py {#app-core-init}

Empty package marker, verbatim from FormTxt.

---

## app/core/config.py {#app-core-config}

### app/core/config.py · cors_origins
- refers-to: app/core/config.py :: cors_origins
- kind: explainer
- logged: v0.1.0 · 2026-11-26

`FORMCITE_CORS_ORIGINS` (comma list) replaces the defaults entirely. Defaults: localhost and 127.0.0.1 on the UI port (5330 or `FORMCITE_UI_PORT`) and on preview 5331, plus the two Tauri origins kept from the donor. The same list feeds CORS and LocalGuard.

### app/core/config.py · removed FormTxt settings
- refers-to: app/core/config.py :: module
- kind: removed-code
- logged: v0.1.0 · 2026-11-26

Upload and document size limits, `documents_dir`, `trash_dir`, `templates_dir`, `settings_path` and the sealed settings read and write (`stored_settings`, `read_settings`, `write_settings`, which used `app.core.seal`) were not ported. `write_json` is new and only writes the discovery file.

---

## app/core/local_guard.py {#app-core-local-guard}

### app/core/local_guard.py · LocalGuard
- refers-to: app/core/local_guard.py :: LocalGuard._permitted
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Ported verbatim except the refusal text. Refuses any request whose Host is not loopback, and any request with an Origin outside the allowed list unless it is the engine's own http origin. Requests without Origin pass unless `sec-fetch-site: cross-site`. HTTP refusals are 403 JSON; websockets close with 4403.

---

## app/core/runtime.py {#app-core-runtime}

### app/core/runtime.py · logging and lock
- refers-to: app/core/runtime.py :: start_logging, claim, release
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Ported with the logger and file names renamed to formcite. Log: `<data>/Logs/formcite-engine.log`, 1 MiB, 3 kept. `release` removes `engine.lock` only if it names this process.

---

## app/core/startup.py {#app-core-startup}

### app/core/startup.py · module
- refers-to: app/core/startup.py :: constants block
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Ported verbatim except the name constants (`formcite`, `FormCite`, `FORMCITE_SHELL_PID`, `FORMCITE_NO_SHELL`, `formcite-engine-errors.log`). Decides whether an existing lock belongs to a live engine (busy), a leftover engine whose shell is gone (stopped and replaced), or nothing (free), using process start times to see past pid reuse. The Windows and macOS paths and `app_beside`/`open_app` (frozen build started alone) were not exercised in this slice.

---

## app/core/window_key.py {#app-core-window-key}

### app/core/window_key.py · launch code
- refers-to: app/core/window_key.py :: LAUNCH_CODE, claim, mode
- kind: rationale
- logged: v0.1.0 · 2026-11-26

New on top of the donor's first-claim design. At import the module pops `FORMCITE_LAUNCH_CODE` from the environment so child processes never inherit it. With a code set, `POST /api/window/key` needs `{"code": CODE}` (constant-time compare): a wrong or missing code gets 403, any exchange after the first success gets 409. Without a code (run from source) the first POST wins and later ones get 409, and health reports `"window":"dev"`. Wrong codes do not burn the code; whether to cap attempts is open.

### app/core/window_key.py · WindowKeyGuard
- refers-to: app/core/window_key.py :: WindowKeyGuard.__call__
- kind: warning-context
- logged: v0.1.0 · 2026-11-26

Every HTTP request except GET, HEAD and OPTIONS, and except `/api/window/key`, needs header `x-formcite-window-key` equal to the key. Reads are not key-guarded, so a read route must never change state.

### app/core/window_key.py · removed donor parts
- refers-to: app/core/window_key.py :: module
- kind: removed-code
- logged: v0.1.0 · 2026-11-26

`STDOUT_ENV`, `LINE`, `stdout_mode`, `require` (FastAPI dependency), `socket_window` (websocket first-message key check), the `secondClaim` flag and the `/mcp` and `/api/reports/run` open paths were not ported: no stdout key handoff, websocket, MCP or reports route exists in FormCite yet.

---

## app/formats/__init__.py {#app-formats-init}

### app/formats/__init__.py · registry and detection
- refers-to: app/formats/__init__.py :: FORMATS, _load, get, describe, detect, sniff
- kind: rationale
- logged: v0.4.0 · 2026-11-27

`FORMATS` maps each known name (`csljson`, `bibtex`, `ris`) to its module, or `None` until first use. `_load` imports `app.formats.<name>` lazily and returns `None` only when that exact module is missing or does not yet have callable `parse` and `dump` (a module still being written is not cached), so a format that is not written yet answers `Invalid("format not available: NAME")` from `get` while a broken format module still raises its real error. `detect` tries the file extension against each available module's `EXTENSIONS`, then `sniff` on the first 4096 characters: `[` or `{` is CSL-JSON, `@` is BibTeX, `TY  -` is RIS. Each format module provides `NAME`, `EXTENSIONS`, `parse(text) -> list[dict]` and `dump(items) -> str`.

---

## app/formats/bibtex.py {#app-formats-bibtex}

### app/formats/bibtex.py · parse, dump, _keys
- refers-to: app/formats/bibtex.py :: parse, dump, _keys, _suffix
- kind: explainer
- logged: v0.4.0 · 2026-11-27

The module the registry loads. `parse` drops a byte-order mark and returns one CSL-JSON dict per entry. `dump` ignores the CSL `citation-key` and writes a fresh key per item from `bibtex_map.base_key`; when two or more items share a stem, every one of them gets a letter suffix (a, b, ... z, aa) in list order, so a key depends only on the list, never on what was imported. Values are always braced, field names padded to one width, a blank line between entries.

## app/formats/bibtex_lex.py {#app-formats-bibtex-lex}

### app/formats/bibtex_lex.py · read, _Reader
- refers-to: app/formats/bibtex_lex.py :: _Reader.entries, value, string_def
- kind: explainer
- logged: v0.4.0 · 2026-11-27

Written from btxdoc (BibTeXing, CTAN). Text outside an `@` block is skipped, as btxdoc allows comments outside entries. `@comment` skips one balanced block, `@preamble` is read and dropped, `@string` defines a macro usable after it. Values are braces, quotes (a `"` inside must sit in braces), bare digits or a macro, joined with `#`. Month macros `jan` to `dec` expand to their own three letters so the mapper can turn them into numbers. Values keep inner braces and LaTeX; bibtex_text.py cleans them. Entry types and field names are lowercased. Any syntax fault raises `Invalid` with the line counted from the start of the text.

## app/formats/bibtex_map.py {#app-formats-bibtex-map}

### app/formats/bibtex_map.py · entry_to_csl, csl_to_fields, base_key
- refers-to: app/formats/bibtex_map.py :: TYPES_IN, TYPES_OUT, entry_to_csl, csl_to_fields, base_key
- kind: rationale
- logged: v0.4.0 · 2026-11-27

The type and field table is in `docs/FORMAT_BIBTEX.md`. Reading: `journal` or `booktitle` become `container-title`; `publisher`, then `school`, `institution`, `organization` become `publisher`; `number` is `issue` on an article and `number` elsewhere; DOI, URL, ISBN, ISSN only lose braces and escapes, never LaTeX conversion, so `~` and `--` in a URL survive; keywords split on commas or semicolons and join with ", " like the RIS reader; thesis types get a default `genre` so the writer can tell PhD from master's. The bib key is kept as CSL `citation-key`. Writing: chapter with a container is `incollection`, without is `inbook`; the publisher goes to `school` for theses and `institution` for reports; month is written as the bare macro; `urldate` keeps the leading parts of the access date that are numbers, else its raw text, else is left out, bc an import checks no date part and one item must not stop an export (0.20.2); fields follow `ORDER`. `base_key` is the ASCII-folded family name (or first word of a literal) plus year plus first title word, lowercase; ß, æ, ø and ł are spelled out first because NFKD does not decompose them.

### app/formats/bibtex_map.py · _month
- refers-to: app/formats/bibtex_map.py :: _month, _date_fields
- kind: rationale
- logged: v0.4.0 · 2026-11-27

btxdoc puts the day in the month field (`month = jul # "~4,"`, `"1~" # jan`). The reader takes the first word whose first three letters name a month, or a lone number 1 to 12, plus a day number when a month word is present. A month it cannot read is dropped rather than refused, since btxdoc treats the field as free text. The writer emits the bare macro, and `macro # "~D"` when there is a day.

## app/formats/bibtex_names.py {#app-formats-bibtex-names}

### app/formats/bibtex_names.py · parse_name, dump_name
- refers-to: app/formats/bibtex_names.py :: parse_name, _is_von, _von_last, dump_name
- kind: explainer
- logged: v0.4.0 · 2026-11-27

Follows btxdoc's name rules: names split on `and` at brace level 0; forms "First von Last", "von Last, First", "von Last, Jr, First"; a token is von when its first letter at brace level 0 is lower case (for a leading `{\cmd x}` special character, the letter after the command decides); the last token is always Last. One fully braced token becomes CSL `literal` (a corporate name). `others` is dropped. von goes to `non-dropping-particle`, Jr to `suffix`. The writer always uses the comma form and braces a family name with a space so it is never split into First tokens.

## app/formats/bibtex_text.py {#app-formats-bibtex-text}

### app/formats/bibtex_text.py · to_unicode, to_latex
- refers-to: app/formats/bibtex_text.py :: to_unicode, to_latex
- kind: explainer
- logged: v0.4.0 · 2026-11-27

`to_unicode` order matters: escaped `\{ \}` become private-use placeholders first so the final brace strip (protective braces, as btxdoc describes for case protection) keeps them; style commands such as `\emph` lose their name and keep their argument; `\ss`, `\o`, `\i` and friends become letters; accent commands (symbol and letter forms, braced or bare) become a base letter plus a combining mark, NFC-composed, with `\i` and `\j` turned back into i and j first. `--` and `---` become the en and em dash, TeX quotes become curly quotes, `~` a space. Other commands and math stay as typed. `to_latex` escapes only `\ & % $ # _ { } ~ ^` and keeps every other Unicode character as is. A tilde and a caret are written as `\textasciitilde{}` and `\textasciicircum{}` (0.20.2), bc bare they are a space and an error in LaTeX; `read_marks` runs before the accents and parks the tilde on a private-use character, so the bare `~` of other programs still becomes a space and `\~n` still reads as a letter.

---

## app/formats/csljson.py {#app-formats-csljson}

### app/formats/csljson.py · parse, dump
- refers-to: app/formats/csljson.py :: _split, _check, parse, dump
- kind: rationale
- logged: v0.4.0 · 2026-11-27

Shape rules come from the CSL project's `csl-data.json` schema (see `docs/FORMAT_CSLJSON.md`). A top-level list is walked with `JSONDecoder.raw_decode` one element at a time so every record error can name the line the record starts on. `id` is not required on read, although the schema requires it, because the store assigns ids. Unknown fields are kept as they are. The writer puts `id` and `type` first and sorts every other key, two-space indent, UTF-8 without escapes.

## app/formats/ris.py and ris_*.py {#app-formats-ris}

### app/formats/ris_reader.py · records, render
- refers-to: app/formats/ris_reader.py :: records, render
- kind: explainer
- logged: v0.4.0 · 2026-11-27

A tag line is two characters (a capital letter, then a capital or digit), two spaces, a hyphen, then a space and the value. A line that is not a tag line inside a record continues the last field, joined with one space. Blank lines are skipped. A byte-order mark and CR or CRLF line ends are accepted. Errors name the line: text before `TY`, a second `TY` before `ER`, `ER` without `TY`, a record with no `ER`.

### app/formats/ris_tags.py · to_csl, from_csl
- refers-to: app/formats/ris_tags.py :: to_csl, from_csl (the order of the put calls is the write order)
- kind: rationale
- logged: v0.4.0 · 2026-11-27

The first value of a single-valued tag wins; later repeats are dropped. `DA` fills `issued` only when `PY` or `Y1` gave nothing. `JO`, `JA`, `J1`, `J2` become `container-title-short`, and also `container-title` when no full name came. `SN` goes to ISSN for 8 characters, ISBN for 10 or 13, else by type. Keywords join with ", " into CSL `keyword`; notes join with a newline. The writer uses `JF` for the container of journal types and `T2` for the rest. The full mapping and the lossy list live in `docs/FORMAT_RIS.md`.

### app/formats/ris_values.py · parse_date, format_date
- refers-to: app/formats/ris_values.py :: parse_date, format_date
- kind: explainer
- logged: v0.4.0 · 2026-11-27

RIS dates are `YYYY/MM/DD/other`. Numeric leading parts become `date-parts`, up to the first month or day out of range (0.20.2; one range for both let month 13 to 31 through); a date with no usable year keeps its text as `raw`. The writer always emits the slashes, `2001///` or `2001/02/03/`, and a raw date as `///text`, so it reads back the same.

## app/lookup/__init__.py {#app-lookup-init}

### app/lookup/__init__.py · lazy registry
- refers-to: app/lookup/__init__.py :: _load, get, resolve
- kind: explainer
- logged: v0.5.0 · 2026-11-27

Kind modules (`doi`, `arxiv`, `isbn`, `pubmed`) are imported on first use, as in `formats/__init__.py`. A module that has not landed, or lacks `clean` and `fetch`, leaves its slot `None` and `get` answers "lookup by KIND is not available". `pmid` is an alias of `pubmed`. `resolve(text, kind=None)` cleans with the kind module when the kind is given, else calls `guess`, then `fetch`; it answers `{record, source: {kind, value, services}}` so callers can say where a record came from. Nothing here opens a connection; only `fetch` in a kind module does, through `app.net`.

### app/lookup/__init__.py · removed lazy guess wrapper
- refers-to: app/lookup/__init__.py :: guess (top-level import)
- kind: removed-code
- logged: v0.5.0 · 2026-11-27

```python
def guess(text: str) -> tuple[str, str]:
    from app.lookup.guess import guess as _guess
    return _guess(text)
```

Importing the submodule `app.lookup.guess` binds the package attribute `guess` to the module, so the second call in one process (the engine) failed with "'module' object is not callable". The package now does `from app.lookup.guess import guess` at the top, which rebinds the name to the function once the submodule has loaded. Keep that import, and never add a package-level function whose name equals a submodule.

---

## app/lookup/guess.py {#app-lookup-guess}

### app/lookup/guess.py · guess and its refusals
- refers-to: app/lookup/guess.py :: guess, _clean, _isbn_ok
- kind: rationale
- logged: v0.5.0 · 2026-11-27

Order: a `kind=` or `kind:` prefix wins; then `PMID 123` forms; then a doi.org address or a string starting `10.`; then an arxiv.org address or the bare new-style id (`2301.00001`, old-style ids only with a prefix or address); then a pubmed address. A bare run of 1 to 8 digits is refused with a sentence asking for `pmid=`, because it could be many things. A 10 or 13 digit string (hyphens and spaces allowed, `ISBN-13:` allowed) is an ISBN only when its check digit holds; otherwise it is refused. Ambiguity is refused, never guessed. `_clean` hands the value to the kind module's `clean` when that module is present, and falls back to its own shape check so `guess` works before the kind lands.

---

## app/lookup/isbn.py and isbn_*.py {#app-lookup-isbn}

### app/lookup/isbn_digits.py · check13
- refers-to: app/lookup/isbn_digits.py :: check13
- kind: explainer
- logged: v0.5.0 · 2026-11-27

ISBN Users' Manual, 7th edition, Appendix 1: the first 12 digits weighted alternately 1 and 3, check digit is `(10 - sum mod 10) mod 10`, so a remainder of 0 gives 0. Takes the 12 digits as text, answers one digit as text.

### app/lookup/isbn_digits.py · check10, to13
- refers-to: app/lookup/isbn_digits.py :: check10, to13
- kind: explainer
- logged: v0.5.0 · 2026-11-27

ISBN-10: the first 9 digits weighted 10 down to 2; the check is `(11 - sum mod 11) mod 11`, and 10 is written `X`. The agency's current manuals (6th and 7th editions) give only the ISBN-13 rule, so this one rests on Wolfram MathWorld's ISBN entry, cross-checked against its worked examples (`0-306-40615-2`, `0-309-09657-X`). `to13` prefixes 978 to the first 9 digits and recomputes the check digit; it trusts its caller to have checked the ISBN-10 first.

### app/lookup/isbn_digits.py · to10
- refers-to: app/lookup/isbn_digits.py :: to10
- kind: explainer
- logged: v0.5.0 · 2026-11-27

The reverse of `to13`, for a 978 ISBN only; a 979 ISBN has no ISBN-10 and answers `None`. Used by the fetch to ask for both keys in one call, as an older catalogue record may hold only the ISBN-10.

### app/lookup/isbn.py · clean
- refers-to: app/lookup/isbn.py :: PREFIX, SEPARATORS, clean
- kind: rationale
- logged: v0.5.0 · 2026-11-27

Strips an `ISBN`, `ISBN-10` or `ISBN-13` prefix with or without a colon, then spaces and hyphens (the Unicode hyphens and the en dash too, as copied text carries them). A lower-case `x` is read as `X`. The canonical form is the 13 digits with no hyphens: hyphenating needs the agency's range table, and registration groups are not guessed. A 13-digit value outside 978 and 979 is refused, as those are the only prefixes the manual names. A wrong check digit is `Invalid` naming the digit given and the digit the rest needs. No network. `SERVICES` stays empty until the fetch lands.

### app/lookup/isbn_map.py · to_csl
- refers-to: app/lookup/isbn_map.py :: to_csl, _person, _date, KEYWORD_CAP
- kind: rationale
- logged: v0.5.0 · 2026-11-27

Reads the `jscmd=data` shape of the Open Library Books API. `title` and `subtitle` join as `Title: Subtitle` with `title-short` the title alone, as CSL has no subtitle variable. An author name with a comma splits there; else the last word is the family name and the rest the given name, so the duplicate check (which matches on the first author's family name) has one; a one-word name stays `literal`. Several publishers or places join with `; `. `publish_date` is kept as given: `Mar 01, 2009`, `1 March 2009` and `March 2009` become date-parts, a year or ISO date is left for `normalize`, anything else stays raw text. `number_of_pages` becomes `number-of-pages`. Subjects become one `keyword` joined with `; `, at most 10: a subject can hold a comma itself (`Children's stories, English` came back on a real call), so a comma could not separate them. The data form carries no edition, so `edition` is left out rather than costing a second call. No `URL`: a printed book's citation should not print a catalogue address; `source` says `Open Library` instead. Only fields present in the answer are written; nothing is filled in.

### app/lookup/isbn.py · fetch, net.register
- refers-to: app/lookup/isbn.py :: SERVICE, BOOKS_URL, net.register call, fetch
- kind: rationale
- logged: v0.5.0 · 2026-11-27

One call per lookup: `GET https://openlibrary.org/api/books?bibkeys=ISBN:<13>[,ISBN:<10>]&jscmd=data&format=json`. The `data` form carries author names, so no second call per author key, which the plain `/isbn/<ISBN>.json` edition form would need (it gives author keys only, and it answers through a redirect to `/books/<id>.json`). Both keys of a 978 ISBN go in the same call; the first key the answer holds wins, the ISBN-13 first. An unknown ISBN answers 200 with an empty object, seen on a real call, so an answer with neither key is `NotFound`. The record is stamped with the cleaned ISBN-13, never the catalogue's own identifiers. `interval=1.0` follows Open Library's one request a second for unidentified callers. Errors of the net layer (`NetworkOff`, `NetworkError`, `RemoteNotFound`) pass through untouched.

---

## app/lookup/arxiv.py and arxiv_*.py {#app-lookup-arxiv}

### app/lookup/arxiv_id.py · clean, _new, _old
- refers-to: app/lookup/arxiv_id.py :: clean (whole module)
- kind: rationale
- logged: v0.5.0 · 2026-11-27

Rules from arXiv's identifier pages (see `docs/LOOKUP_ARXIV.md`): the new form `YYMM.NNNN` runs from 0704 to 1412 and `YYMM.NNNNN` from 1501; the old form is `archive(.SC)/YYMMNNN` from 1991 to March 2007; `vN` starts at v1. A leading `arXiv:` and an `arxiv.org/abs/` or `/pdf/` address (with `.pdf`, a query or a fragment) are stripped. An old id loses its subject class (`math.CA/0611800v2` becomes `math/0611800v2`) because arXiv's services page gives that as the preferred external form. The version is kept when given. `base()` drops it. The year and month checks refuse ids that cannot exist; they do not prove the id exists.

### app/lookup/arxiv_atom.py · parse, _root, _entry
- refers-to: app/lookup/arxiv_atom.py :: _root (the guard) and _entry (the fields)
- kind: warning-context
- logged: v0.5.0 · 2026-11-27

The standard library's expat parser is used. It does not fetch external entities, but it would expand internal ones, so `_root` refuses any answer holding `<!DOCTYPE` or `<!ENTITY` before parsing, and any answer over 2 MB (one record is a few kB). Elements and the `http://arxiv.org/schemas/atom` namespace come from the arXiv API user manual: `title`, `summary`, `author/name` with `arxiv:affiliation`, `published` (v1), `updated` (this version), `arxiv:primary_category`, `category`, `arxiv:journal_ref`, `arxiv:comment`, `arxiv:doi`, `link`. Title and summary are folded to one line. An entry whose `id` holds `arxiv.org/api/errors` is arXiv's error entry and is marked `error`; its `summary` is the message.

### app/lookup/arxiv_map.py · to_csl, _person
- refers-to: app/lookup/arxiv_map.py :: to_csl
- kind: rationale
- logged: v0.5.0 · 2026-11-27

Type `article` (CSL's type for a preprint), `publisher` `arXiv`, `genre` `Preprint`. The identifier goes in `number` as `arXiv:ID`: `docs/RECORD.md` lists `number` for all types and maps it to FormTxt's `number`, so it survives the round trip, while `archive_location` would not. The version is kept only when the person asked for one; otherwise the id without its version, so the record names the article. `issued` is `published` (version 1). `keyword` is the primary category first, then the rest, joined with `, `. Journal reference and comment go in `note`, one per line. `arxiv:doi` goes in `DOI`. `_person` splits an Atom name at its last space (given, family); a one-word name is `literal`. A particle such as `van der` lands in `given`: arXiv gives a single name string.

### app/lookup/arxiv.py · net.register, fetch, _pick
- refers-to: app/lookup/arxiv.py :: module-level register call and fetch
- kind: rationale
- logged: v0.5.0 · 2026-11-27

One service, `arxiv`, host `export.arxiv.org`, with `interval=3.0`: arXiv's API terms of use ask for no more than one request every three seconds on a single connection, and `net` paces calls by that interval. The manual writes the address with `http://`; `net` is https only and the https address answered in the verification. One GET with `id_list` and `max_results=1`. An error entry becomes `Invalid` carrying arXiv's own summary. No entry, or an entry whose id (without version) differs or that has no title, is `NotFound`: a well-formed id that does not exist (`2301.99999`) answers a feed with no entry. The record is run through `normalize` and then `validate`.

## app/lookup/pubmed.py and pubmed_*.py {#app-lookup-pubmed}

### app/lookup/pubmed.py · clean
- refers-to: app/lookup/pubmed.py :: clean, ADDRESS, LABELLED, PMC
- kind: explainer
- logged: v0.5.0 · 2026-11-27

Accepts a bare number, `PMID: N`, `pmidN`, and `pubmed.ncbi.nlm.nih.gov/N` or the older `ncbi.nlm.nih.gov/pubmed/N` address (with or without scheme, `www.`, trailing slash or query). The canonical form is the digits without leading zeros; all zeros is refused. `MAX_DIGITS` (19) is FormCite's own guard against absurd input, not a documented PubMed limit. A PMCID is refused with a sentence: the E-utilities EFetch page offers no one-call PMCID to PMID conversion, so none is added. No network is touched.

### app/lookup/pubmed.py · register, params, fetch
- refers-to: app/lookup/pubmed.py :: net.register call, params, fetch
- kind: rationale
- logged: v0.5.0 · 2026-11-27

One host, `eutils.ncbi.nlm.nih.gov`, registered as service `pubmed` at import. One GET to `efetch.fcgi` with `db=pubmed`, `id`, `retmode=xml` and `tool=formcite` (the E-utilities usage policy asks for `tool` and `email`). No API key is used. Without a key NCBI allows no more than three requests a second, so the interval passed to `net.register` is 0.4 s. The answer is read by `pubmed_xml.load`; the `PubmedArticle` whose `PMID` matches is mapped and run through `normalize`. An answer with no matching article is `NotFound`.

### app/lookup/pubmed.py · fetch, book records
- refers-to: app/lookup/pubmed.py :: fetch (the PubmedBookArticle branch)
- kind: rationale
- logged: v0.5.0 · 2026-11-27

A `PubmedBookArticle` (`BookDocument` with a `Book` holding publisher, book title, date, authors, ISBN) is refused with `Invalid` and a plain sentence rather than mapped as a chapter: the DTD element page documents the `Book` part only by example, not the chapter title, location label or pagination, so a chapter mapping would rest on guesses.

### app/lookup/pubmed.py · params, contact email
- refers-to: app/lookup/pubmed.py :: params, CONTACT_ENV
- kind: rationale
- logged: v0.5.0 · 2026-11-27

`email` is sent only when a person has set `FORMCITE_CONTACT_EMAIL` (the net layer has no contact setting); a value without `@` or with spaces is not sent. The E-utilities page asks that `email` be the software developer's address, not a third-party end user's, and that `tool` and `email` be registered with NCBI; FormCite has not registered `formcite`, which is said in `docs/LOOKUP_PUBMED.md`.

### app/lookup/pubmed_xml.py · load
- refers-to: app/lookup/pubmed_xml.py :: load, MAX_CHARS, DECLARATION
- kind: warning-context
- logged: v0.5.0 · 2026-11-27

The standard library's ElementTree is used, guarded: any `<!ENTITY` declaration is refused before parsing (no internal or external entities, no entity expansion), and text over 5 MB (the net layer's own cap) is refused. The `<!DOCTYPE ... pubmed_*.dtd>` line E-utilities sends is harmless: expat through ElementTree never fetches an external DTD. A body that is not XML is a `NetworkError`, since the service, not the person, caused it.

### app/lookup/pubmed_xml.py · flat, authors, journal
- refers-to: app/lookup/pubmed_xml.py :: flat, _author, authors, journal
- kind: explainer
- logged: v0.5.0 · 2026-11-27

`flat` joins all text of an element, so the inline markup PubMed allows in `ArticleTitle`, `AbstractText` and `CollectiveName` (`b`, `i`, `sup`, `sub`, `u`, `mml:math`) is dropped and its text kept. An `Author` is either `LastName, ForeName?, Initials?, Suffix?` or a `CollectiveName` (PubMed DTD 2019 element pages); `ForeName` is preferred and `Initials` stand in only when it is missing. An author or `ELocationID` with `ValidYN="N"` is skipped, since PubMed marks it as not valid. `journal` reads `Journal/Title`, `Journal/ISOAbbreviation`, `JournalIssue/Volume` and `Issue`, `Pagination/MedlinePgn` and the first `ELocationID` of each `EIdType` (`doi`, `pii`).

### app/lookup/pubmed_xml.py · pub_date, abstract, article_ids, article
- refers-to: app/lookup/pubmed_xml.py :: _month, pub_date, abstract, article_ids, article
- kind: explainer
- logged: v0.5.0 · 2026-11-27

`PubDate` is `(Year, ((Month, Day?) | Season)?) | MedlineDate`; `Month` is a number or the first three letters of the month's name. `MedlineDate` (such as `1998 Dec-1999 Jan`) is kept whole as a raw date; `normalize` turns it into date-parts only if it is a plain ISO date. A `Season` is kept in the CSL-JSON date's `season` key beside the year. Structured abstracts carry one `AbstractText` per section with an optional `Label`: each becomes `LABEL: text`, sections joined by a blank line; `CopyrightInformation` is left out. `article_ids` reads `PubmedData/ArticleIdList` (IdType `pubmed`, `doi`, `pmc`, `pii`, among others; the default IdType is `pubmed`), the first value of each kind. `article` gathers one `PubmedArticle` into a plain dict that `pubmed_csl.to_csl` maps.

### app/lookup/pubmed_csl.py · item_type, to_csl
- refers-to: app/lookup/pubmed_csl.py :: TYPES, item_type, to_csl
- kind: rationale
- logged: v0.5.0 · 2026-11-27

The type is `article-journal` unless the publication types name exactly one of `Preprint` (`article`), `Newspaper Article` (`article-newspaper`) or `Dataset` (`dataset`); PubMed's `Review` is a review article, not CSL's `review` of another work, so it stays `article-journal`. `PMID` and `PMCID` go in the CSL variables of those names; the DOI comes from `ArticleIdList`, else from a `doi` `ELocationID`. With no `MedlinePgn`, a `pii` `ELocationID` (such as `e0123456`) is the page. Only the first `Language` (PubMed's three-letter code, such as `eng`) is kept, as given. `URL` is left out on purpose: the `PMID` names the record, and a style that prints `URL` would add a PubMed address the person did not choose. `source` is `PubMed`.

## app/net/ {#app-net}

### app/net/__init__.py · the public seam
- refers-to: app/net/__init__.py :: register, fetch_json, fetch_text, NetworkOff, NetworkError, RemoteNotFound
- kind: explainer
- logged: v0.5.0 · 2026-11-27

The only code in FormCite that opens an outbound connection. Lookup modules call `register(name, host, purpose, docs, *, interval=1.0)` at import and then `fetch_json` or `fetch_text`; they never import `urllib.request`, `http.client`, `socket`, `requests` or `httpx`. Nothing here runs on its own: no thread, timer or start-up call fetches anything. `docs/NETWORK.md` is the person-facing page.

### app/net/errors.py · the three errors
- refers-to: app/net/errors.py :: NetworkOff, NetworkError, RemoteNotFound
- kind: explainer
- logged: v0.5.0 · 2026-11-27

`NetworkOff` and `NetworkError` subclass `Invalid` (422, a plain sentence on the command line); `RemoteNotFound` subclasses `NotFound` (404). Callers that only know the store errors already handle all three.

### app/net/services.py · register, get, hosts
- refers-to: app/net/services.py :: Service, register, get, hosts
- kind: rationale
- logged: v0.5.0 · 2026-11-27

In-process table, filled at import of each lookup module. Re-registering a name replaces it, so a module reload is harmless. A host is a bare lower-case name, no scheme, port or path. `hosts()` is the set every redirect target is checked against. `interval` is the polite gap in seconds, default 1.0; a module whose service asks for slower traffic passes its own.

### app/net/fetch.py · _request, _call, _once
- refers-to: app/net/fetch.py :: _request (order of checks), _call (redirect loop), _once, _read
- kind: explainer
- logged: v0.5.0 · 2026-11-27

Order: look up the service, add `params`, refuse a non-https URL or a host other than the registered one (`Invalid`, no log line, no socket), `switches.check` (`NetworkOff`, no socket), `pace.wait_turn`, then the call, then one log line whatever the outcome. The opener's redirect handler returns None so urllib never follows a redirect itself; `_call` follows at most `MAX_REDIRECTS` (3), only to https on a host in `services.hosts()`. The body is read up to 5 MB plus one byte; more is refused, also after gzip decoding. `Accept-Encoding: gzip` is sent and decoded by hand. One `User-Agent`: `FormCite/VERSION (+https://github.com/nodemode-dev/formcite)`. A DNS failure (`socket.gaierror` inside `URLError`) and a time-out get their own sentences. `_with_status` hangs the HTTP status on the error so the log line keeps it. Behind an https proxy (`HTTPS_PROXY`, which urllib honours) a missing host arrives as `Tunnel connection failed: 502` instead of `gaierror`, so that text gets its own sentence too. Headers given by the caller (such as `Accept` for content negotiation at doi.org) are sent again on each redirect.

### app/net/switches.py · state, check, set_network, set_service
- refers-to: app/net/switches.py :: whole file
- kind: explainer
- logged: v0.5.0 · 2026-11-27

`<data>/network.json`: `{enabled: bool, services_off: [names]}`, absent means on. Written through a temp file, fsync and `os.replace`, the same way as `libraries.json`. `FORMCITE_OFFLINE=1` wins over the file and is read on every call, never stored. A service is switched by name; the name must be registered at the time, which is why `overview.set_service` loads the lookup modules first.

### app/net/pace.py · wait_turn
- refers-to: app/net/pace.py :: wait_turn
- kind: rationale
- logged: v0.5.0 · 2026-11-27

One lock per service, held across the sleep, so two threads of the engine never send to one service inside its interval. In-process only: the engine and a command-line run are separate processes and do not share the gap. The gap counts from the start of the previous call.

### app/net/calllog.py · record, recent
- refers-to: app/net/calllog.py :: record, recent, _rotate
- kind: explainer
- logged: v0.5.0 · 2026-11-27

`<data>/network-log.jsonl`, one JSON object per line: `time` (US Eastern, ISO), `service`, `host`, `path` with its query, `status`, `error`, `ms`. Query values are kept on purpose: they are the identifier the person asked about. At 1 MB the file is renamed to `network-log.jsonl.1` (replacing an older one) before the next append. `recent` reads both files, newest first.

### app/net/overview.py · listing, set_network, set_service, log
- refers-to: app/net/overview.py :: load_declared
- kind: rationale
- logged: v0.5.0 · 2026-11-27

Shared by the routes and the verbs. `load_declared` calls `app.lookup.available()` so every lookup module that exists has registered its services before a list or a switch; a broken lookup module is logged as a warning, never raised, so the switches stay usable.

---

## app/record/fields.py {#app-record-fields}

### app/record/fields.py · FIELDS, ITEM_TYPES
- refers-to: app/record/fields.py :: FIELDS, fields_for
- kind: explainer
- logged: v0.4.0 · 2026-11-27

One row per CSL-JSON variable FormCite understands: (variable, kind, item types or ALL). Kinds drive normalize.py: name lists, dates as date-parts, numbers (page, volume, issue, edition) and plain text. The type column says where an editor form should offer the field; it never rejects a field on another type, since CSL-JSON allows any variable on any type. ITEM_TYPES is the CSL 1.0.2 type list.

---

## app/record/normalize.py {#app-record-normalize}

### app/record/normalize.py · normalize
- refers-to: app/record/normalize.py :: normalize and its helpers
- kind: rationale
- logged: v0.4.0 · 2026-11-27

Cleans without dropping information: unknown keys pass through untouched, only empty strings, empty lists and nulls go. A name given as text becomes `family`/`given` when it holds a comma, else `literal` (an organisation is never split). Dates: an ISO `YYYY`, `YYYY-MM` or `YYYY-MM-DD` string or `raw` becomes `date-parts`; any other raw text is kept as `raw`. DOI loses `https://doi.org/`, `dx.doi.org` or `doi:` and is lowercased (DOIs match case-insensitively). Page ranges use a plain hyphen with no spaces; comma-separated ranges are kept. `abstract` and `note` keep their line breaks; other text collapses runs of whitespace.

### app/record/normalize.py · validate
- refers-to: app/record/normalize.py :: validate, _check_names, _check_date
- kind: rationale
- logged: v0.4.0 · 2026-11-27

Meant to run after normalize(). Raises `Invalid` (422) with one plain sentence naming the field. Checks shape only: known type, text fields as text, names with at least one part, dates as one or two `[year, month, day]` groups (months 13 to 21 are CSL seasons), DOI starting `10.`. A record with no title passes: the store accepts it and import formats can produce one.

### app/record/normalize.py · number fields as text
- refers-to: app/record/normalize.py :: normalize, the NUMBER_FIELDS branch and _date
- kind: rationale
- logged: v0.4.0 · 2026-11-27

`volume`, `issue`, `edition` and the other number fields are stored as text (`12` becomes `"12"`), since CSL allows both and FormTxt holds text, so a record compares equal after a round trip. An empty date string is dropped instead of kept as an empty `raw`.

---

## app/record/formtxt.py {#app-record-formtxt}

### app/record/formtxt.py · to_sources, from_sources
- refers-to: app/record/formtxt.py :: to_sources, from_sources, TO_SOURCE_TYPE, FROM_SOURCE_TYPE, TEXT_MAP
- kind: explainer
- logged: v0.4.0 · 2026-11-27

Maps to the `Source` object FormTxt keeps in a document's `sources` array (FormTxt `frontend/src/editor/ext/refs/cite.ts`: `Source`, `blankSource`, `cleanSource`). Every key of that shape is always written, blank as `""`, matching `blankSource`. Both directions run normalize(), so the second round trip is stable. The source id is the item id; a record without one is refused, since FormTxt drops a source with an empty id. For a thesis, FormTxt's `number` holds the degree text, so it maps to CSL `genre`; for every other type it maps to `number`. The full lossy list is in docs/RECORD.md.

---

## app/routers/__init__.py {#app-routers-init}

Empty package marker, verbatim from FormTxt.

---

## app/routers/duplicates.py {#app-routers-duplicates}

### app/routers/duplicates.py · routes and the window key
- refers-to: app/routers/duplicates.py :: router
- kind: rationale
- logged: v0.4.0 · 2026-11-27

Its own group (`duplicates`) with prefix `/api/library/duplicates`, so `routers/library.py` stays untouched. `GET /api/library/duplicates` lists the groups; `POST /check` `{csl}` answers `{matches}`; `POST /merge` `{keep, others}` answers what moved. Both POSTs pass `WindowKeyGuard` only with `x-formcite-window-key` (check changes nothing but is a POST, so it needs the key too). Errors go through `routers/library.py` `_run`: unknown ids 404, refusals 422.

---

## app/routers/format.py {#app-routers-format}

### app/routers/format.py · routes and the window key
- refers-to: app/routers/format.py :: router, _run
- kind: rationale
- logged: v0.4.0 · 2026-11-27

Prefix `/api/format`. `GET /status`, `GET /styles`; `POST /cite`, `/bibliography`, `/preview` take a JSON body and change nothing. `WindowKeyGuard` in `core/window_key.py` passes only GET, HEAD and OPTIONS (and `/api/window/key`) without the key; it does not know which POSTs are reads, so these three POSTs need `x-formcite-window-key` like any write and answer 403 without it. Followed as is; a read-only POST list would be a change to `core/`, outside this slice. `_run` maps `NotFound` to 404 and `Invalid` (unknown style, no ids, engine not built) to 422. `/status` never fails: it reports `available: false` with the reason.

## app/routers/library.py {#app-routers-library}

### app/routers/library.py · routes and errors
- refers-to: app/routers/library.py :: router, _run
- kind: explainer
- logged: v0.3.0 · 2026-11-27

Thin HTTP skin over `app/services/library.py`, prefix `/api/library`. Reads are GET; every change is POST, PATCH or DELETE, so `WindowKeyGuard` in `main.py` demands the `x-formcite-window-key` header (403 without it) before the route runs. `_run` maps store `NotFound` and `UnknownLibrary` to 404, `DuplicateLibrary` to 409, and `Invalid`, every `files.FileStoreError` and other `LibraryError` to 422. Creates answer 201. `DELETE /collections/{id}/items`, `/items/{id}/tags` and `/items/{id}/relations` take a JSON body. `GET /searches/preview?rules=<json>` runs unsaved rules as a read. `/searches/preview` is declared before `/searches/{search_id}` so the path matcher does not take `preview` for an id. Batches are not exposed yet (the import slice owns them).

---

## app/routers/lookup.py {#app-routers-lookup}

### app/routers/lookup.py · routes
- refers-to: app/routers/lookup.py :: lookup_kinds, lookup_preview, add_from_identifier
- kind: explainer
- logged: v0.5.0 · 2026-11-27

Prefix `/library` under the registry's `/api`. `GET /lookup/kinds` lists kinds with `available` and `services`. `POST /lookup` `{text, kind?}` is a preview that writes nothing, yet it is a POST, so `WindowKeyGuard` requires the window key like every other POST. `POST /items/from-identifier` `{text, kind?, on_duplicate?}` answers 201 with the service's answer, also when the item was skipped as a duplicate (`added: false`). `NotFound` maps to 404, `Invalid` (and so `NetworkOff`, `NetworkError`) to 422 with the plain sentence. No POST in the library router matches `/items/from-identifier`, so registration order does not matter. Registered by one import and one `register` line in `registry.py`.

---

## app/routers/network.py {#app-routers-network}

### app/routers/network.py · routes
- refers-to: app/routers/network.py :: services, set_service, set_enabled, log
- kind: explainer
- logged: v0.5.0 · 2026-11-27

Prefix `/network` under `/api`. `GET /services` answers `{enabled, forced_offline, services_off, services:[{name, host, purpose, docs, interval, enabled}]}`. `PUT /services/{name}` and `PUT /enabled` take `{enabled}` and answer the same listing; being PUTs they pass `WindowKeyGuard` only with the window key. `GET /log?limit=` (1 to 5000, default 100) answers `{file, entries}` newest first. An unknown service name is `Invalid`, so 422. Registered by one import and one `register` line in `registry.py`.

---

## app/routers/registry.py {#app-routers-registry}

### app/routers/registry.py · register, mount
- refers-to: app/routers/registry.py :: register, mount, module tail
- kind: explainer
- logged: v0.1.0 · 2026-11-26

One module per command group under `app/routers/`, each exposing `GROUP` (its name) and `router`. The `register(...)` lines at the end of this file are the one place groups are listed; a duplicate name raises. `mount` includes each router under `/api`. Adding a group: new module plus one import and one `register` line here; `main.py` does not change. Registered: `system`, and `library` since v0.3.0.

---

## app/routers/system.py {#app-routers-system}

### app/routers/system.py · routes
- refers-to: app/routers/system.py :: health, claim_window_key, ping
- kind: explainer
- logged: v0.1.0 · 2026-11-26

`GET /api/health` returns `{"status","app","version","window"}` (the donor returned `{"ok": true, ...}`). `POST /api/window/key` takes an optional `{"code"}` body and maps `window_key.claim` refusals to 403 or 409. `POST /api/system/ping` exists so the window-key guard can be observed; it returns `{"status":"ok","group":"system","pong":true}`.

### app/routers/system.py · removed donor routes
- refers-to: app/routers/system.py :: module
- kind: removed-code
- logged: v0.1.0 · 2026-11-26

`GET /api/version`, `GET /api/capabilities`, `GET` and `POST /api/settings` (with the Pexels key and secret store) were not ported; they depend on settings, stock and secrets code FormCite does not have.

---

## app/routers/transfer.py {#app-routers-transfer}

### app/routers/transfer.py · routes and content types
- refers-to: app/routers/transfer.py :: import_records, export_records, MEDIA_TYPES, _run
- kind: explainer
- logged: v0.4.0 · 2026-11-27

Group `transfer`, prefix `/api/library`, over `services/transfer.py`. `POST /import` takes exactly one of `text` or `path`; text without `format` is sniffed by its first bytes, a path by extension then content. Writes (`POST /import`, `DELETE /batches/{id}`) pass `WindowKeyGuard` in `main.py`, so they answer 403 without the `x-formcite-window-key` header. `GET /export` answers the rendered text with `MEDIA_TYPES` per format (`text/plain` for a name not in the table) and a `content-disposition` file name; `ids` is a comma-separated list. Errors map as in `routers/library.py`: `NotFound` 404, `Invalid` (including "format not available") 422.

---

## app/services/duplicates.py {#app-services-duplicates}

### app/services/duplicates.py · find_for
- refers-to: app/services/duplicates.py :: find_for, _live
- kind: rationale
- logged: v0.4.0 · 2026-11-27

The incoming CSL-JSON goes through `items.from_csl` so its title, year, DOI and first creator are read exactly as the store reads them, then `matchkeys.keys` makes its two keys. `matchkeys.refresh` brings the side table up to date before the lookup. A DOI match wins and is returned alone. Without one, the title key (title, year, first author) is tried, and a candidate whose own DOI differs from a DOI the incoming record carries is left out: two different DOIs are two different works. Trashed items never match. Ids come back oldest first. The import slice calls this function.

### app/services/duplicates.py · groups
- refers-to: app/services/duplicates.py :: groups, _buckets
- kind: rationale
- logged: v0.4.0 · 2026-11-27

`_buckets` asks SQLite only for keys shared by two or more live items (`GROUP BY ... HAVING COUNT(*) > 1` on the indexed key), so a library with no duplicates costs two index scans. A union-find joins every DOI bucket, then every title bucket; a title bucket holding two or more different DOIs joins only its members without a DOI, so two works with different DOIs are never grouped through a shared title. Each group is listed once, oldest item first (`created_at`, then `rowid` for items made in the same second), and groups are ordered by their oldest item.

### app/services/duplicates.py · merge
- refers-to: app/services/duplicates.py :: merge, _check, _fill, _move_tags, _move_collections, _move_rows, _move_relations
- kind: rationale
- logged: v0.4.0 · 2026-11-27

One outer `tx`, so the store functions it calls (`items.update`, `items.trash`) nest as savepoints and any refusal rolls the whole merge back. `_check` refuses an empty list, the kept id among the others, a kept item in the trash, and unknown ids (404). `_fill` copies every CSL field the kept item lacks (absent, empty string, empty list or object) from the others in the order given, first one wins, and reports which item each came from. Tags and collection memberships are copied with `INSERT OR IGNORE` and removed from the others, so the answer lists only the ones that are new on the kept item. Notes and attachments change owner in place, so the files on disk do not move. A relation touching a merged item is re-pointed at the kept item; one that would end up inside the group (the kept item to itself, or between merged items) is dropped, and the answer lists only relations that were added. The others go to the trash, not purged, so a wrong merge can be undone by restoring them and moving things back by hand.

### app/services/duplicates.py · session wrappers
- refers-to: app/services/duplicates.py :: duplicates_list, duplicates_check, duplicates_merge, _summaries
- kind: rationale
- logged: v0.4.0 · 2026-11-27

The route and command-line entry points. They borrow `library._session` (the current library's shared connection under the module lock) and `library._detail` rather than open a second connection, because `services/library.py` belongs to another slice and adding public names there was out of scope; if those helpers are ever renamed, these three functions follow. Groups and matches come back as short summaries (`SUMMARY`), and a merge answer carries the kept item in full.

---

## app/services/formatting.py {#app-services-formatting}

### app/services/formatting.py · one engine, plain errors
- refers-to: app/services/formatting.py :: _ready, resolve, _render
- kind: rationale
- logged: v0.4.0 · 2026-11-27

Only `app.style.get_engine()` is called; `formcite_style` is never imported here. `_ready` turns an unavailable engine into `Invalid` carrying the engine's own sentence. `resolve` accepts any engine style name, then FormTxt's four short names through `FORMTXT` (only `chicago` differs: it maps to `chicago-author-date`). The native module raises `ValueError` for an unknown style and for a citation naming an unknown id; `_render` turns that and `StyleEngineUnavailable` into `Invalid`. An unknown locale is refused too: since the style slice of v0.4.0 the native module raises `ValueError` for a locale it does not bundle, and `_render` turns it into `Invalid`.

### app/services/formatting.py · cite, bibliography, preview
- refers-to: app/services/formatting.py :: cite, bibliography, preview, _group, _bib, format_*
- kind: explainer
- logged: v0.4.0 · 2026-11-27

`cite` renders the ids as one citation group (one in-text citation); `locators` maps an id to `"12"` or `{"locator","label"}`, and a key that is not among the ids is `Invalid`. Ids are de-duplicated in order; a missing id is `NotFound` naming it. `bibliography` passes no citations so the engine lists every item in the style's order; the answer has `entries` (id, text, html), the joined `text`, and `html` wrapped in `csl-bib-body` and `csl-entry` divs. `preview` takes raw CSL-JSON, fills a missing id as `preview-N`, refuses repeated ids, and returns both the citation and the bibliography without touching the library. `cite`, `bibliography` take a connection (the Phase 3 contract); `format_cite`, `format_bibliography`, `format_both` open it through `library._session` so the router and the command line share the library lock. `COMMON` is the short list put first by `styles()`; names the engine lacks are dropped.

## app/services/library.py {#app-services-library}

### app/services/library.py · connections and locking
- refers-to: app/services/library.py :: _lock, _conns, _session, close_all
- kind: rationale
- logged: v0.3.0 · 2026-11-27

The one command layer both `routers/library.py` and `cli.py` call; it imports neither FastAPI nor argparse. Each call reads the current library from `libraries.current()` (so a `library use` from the command line is seen by a running engine on its next request) and reuses one `db.open` connection per `db_path` for the process. FastAPI runs sync routes on a thread pool and the connection is shared (`check_same_thread=False`), so every public function holds the module `RLock`. WAL lets the command line write beside a running engine; `busy_timeout` covers the overlap.

### app/services/library.py · key=value fields
- refers-to: app/services/library.py :: pairs_to_fields, fields_to_csl, parse_name, FIELD_ALIASES
- kind: explainer
- logged: v0.3.0 · 2026-11-27

`container`/`journal`, `doi`, `url`, `isbn`, `issn`, `pmid`, `pmcid` map to their CSL names; any other key is used as given. `year`, `date` or `issued` become `issued.date-parts` (`2021-05` gives `[[2021, 5]]`; non-numeric text becomes `raw`). Name roles (`items.NAME_ROLES`) accept "Family, Given", several separated by `;` or by repeating the key; a name without a comma is kept whole as `literal` (organisations). On edit the fields merge into the stored CSL; a name role given replaces that role's whole list; an empty value removes the field.

### app/services/library.py · attachments and shared files
- refers-to: app/services/library.py :: attachment_add, _release_files, item_purge, trash_empty, attachment_remove
- kind: warning-context
- logged: v0.3.0 · 2026-11-27

`attachment_add` runs `files.store` and `attachments.record` inside one `db.tx`; if recording fails the stored file is released again. `files.store` dedups by hash, so two rows can point at one stored file: `_release_files` deletes a stored file only when `attachments.by_sha256` shows no other copy or move row for that hash (link rows never own a stored file and are skipped). A `move` whose record then fails has already removed the source; the copy stays in the files folder only if another row shares it.

---

## app/services/lookup.py {#app-services-lookup}

### app/services/lookup.py · preview and add
- refers-to: app/services/lookup.py :: preview, add, kinds
- kind: explainer
- logged: v0.5.0 · 2026-11-27

`lookup.resolve` runs before the library session is taken, so a slow service never holds the library lock, and any network error (`NetworkOff`, `NetworkError` as `Invalid`, `RemoteNotFound` as `NotFound`) leaves before anything is written. `preview` answers the record, its source and the duplicates `duplicates.find_for` would match, and writes nothing. `add` with `skip` answers the first existing match as `item` with `added: false` and no batch; otherwise it creates one import batch whose `source` is the lookup kind and whose `label` is the cleaned identifier, then the item in that batch, in one transaction. So a lookup shows up in `batches` and can be undone by deleting its batch like any import.

---

## app/services/transfer.py {#app-services-transfer}

### app/services/transfer.py · import_text, import_file
- refers-to: app/services/transfer.py :: import_text, import_file, _optional
- kind: rationale
- logged: v0.4.0 · 2026-11-27

One outer `db.tx` holds the batch row and every record; each record runs in its own nested `db.tx` (a savepoint), so a record the store refuses with `Invalid` rolls back alone and lands in `failed`, while a crash rolls back the whole import. `app.record.normalize.normalize` and `app.services.duplicates.find_for` are looked up at call time through `_optional`: a missing module means no normalising and no duplicate check (`duplicates_checked: false` in the answer); a module that exists but fails to import still raises. Records added earlier in the same import are visible to `find_for` on the same connection, so a file with the same work twice adds it once under `skip`. `import_file` reads UTF-8 (a BOM is dropped), detects the format when none is given and labels the batch with the file name.

### app/services/transfer.py · export, batch_trash
- refers-to: app/services/transfer.py :: export, _all_ids, batch_trash
- kind: explainer
- logged: v0.4.0 · 2026-11-27

`export` with ids keeps the given order and refuses an unknown id (404); without ids it pages through `items.list_items` (oldest first, trash left out) by collection or tag, or the whole library. `batch_trash` moves every live item of the batch to the trash, then deletes the batch row; the schema's `ON DELETE SET NULL` clears `batch_id` on those items, so restore still works item by item. The `run_*`, `format_list`, `batch_list` and `batch_delete` wrappers take the library lock through `services/library._session`, the same connection the library commands use.

---

## app/store/attachments.py {#app-store-attachments}

### app/store/attachments.py · record, remove
- refers-to: app/store/attachments.py :: record, remove, by_sha256
- kind: explainer
- logged: v0.3.0 · 2026-11-26

Rows only, no filesystem work. `record` takes exactly the fields `files.py` returns; `link` needs `source_path`, `copy` and `move` need `rel_path`. `remove` returns the deleted row so the caller can then call `files.remove`; because `files.py` stores identical content once, call `by_sha256` first and only remove the file when no other row shares the hash. Recording or removing bumps the item's `updated_at`.

---

## app/store/batches.py {#app-store-batches}

### app/store/batches.py · batches
- refers-to: app/store/batches.py :: create, get, list_batches, delete
- kind: explainer
- logged: v0.3.0 · 2026-11-26

An import run creates one batch and passes its id to `items.create(batch_id=...)`. `item_count` counts trashed items too. Deleting a batch keeps its items and clears their `batch_id` (foreign key `ON DELETE SET NULL`).

---

## app/store/collections.py {#app-store-collections}

### app/store/collections.py · nesting and order
- refers-to: app/store/collections.py :: create, move, delete, tree
- kind: explainer
- logged: v0.3.0 · 2026-11-26

`position` orders siblings under one parent; `create` appends, `move` reinserts at `position` and renumbers the siblings from 0. `move` refuses a parent that is the collection itself or one of its descendants (recursive CTE in `_ancestors`). Delete cascades to child collections and memberships, never to items. `item_count` leaves out trashed items. `items.list_items(collection_id=..., recursive=True)` includes items of descendant collections.

---

## app/store/db.py {#app-store-db}

### app/store/db.py · open, migrate, tx
- refers-to: app/store/db.py :: open, migrate, tx, new_id
- kind: rationale
- logged: v0.3.0 · 2026-11-26

Connection setup follows formDAM `db.py` `connect` (WAL, foreign keys, busy timeout, Row factory) without its thread-local cache: the caller owns the connection. Opened with `isolation_level=None` so `tx` controls transactions itself: `BEGIN IMMEDIATE` at the outermost level, a `SAVEPOINT` when already inside one, so every store function is atomic alone and several can be grouped in one outer `tx`. Migrations are `migrations/NNNN_name.sql`, applied in number order, each in its own transaction with its `schema_version` row; formDAM kept them as an inline dict, FormCite keeps them as files. `open` shadows the builtin inside this module only; nothing in it uses the builtin. Ids: 7 random bytes, base32, first 10 characters, lowercased (50 bits).

---

## app/store/errors.py {#app-store-errors}

### app/store/errors.py · errors
- refers-to: app/store/errors.py :: NotFound, Invalid
- kind: explainer
- logged: v0.3.0 · 2026-11-26

`NotFound` subclasses `LookupError` and `Invalid` subclasses `ValueError`; routes map them to 404 and 422 (or 400).

---

## app/store/files.py {#app-store-files}

### app/store/files.py · layout and store
- refers-to: app/store/files.py :: store, _slot, _place
- kind: explainer
- logged: v0.3.0 · 2026-11-26

Logic taken from formDAM `services/libraryfs.py` (`sha256_of`, `import_one` copy/move/reference, `consolidate`, `abs_path`); classification, media info, metadata, sidecars, batches and filing by date were left out. Copy and move stream the source into `files/.staging/` while hashing it, then place it at `files/<sha[:2]>/<sha>/<safe name>`; `rel_path` is relative to the library root and starts with `files/`. One file per hash folder: storing content that is already there reuses the existing file (its name stays the first one stored) and only `name` in the returned dict carries the new file name. Placement uses `os.link` (fails rather than overwrite), falling back to a rename only when the target does not exist. Move deletes the source only after placement succeeds. Link mode hashes the file and records its resolved absolute path; nothing is copied. Sources that are folders, missing, non-regular, or already inside the library's `files/` are refused. `store` takes an optional `name` so `consolidate` keeps the attachment's recorded name. The type comes from the name; when the name says nothing (an arXiv file saved as `2401.00001`), the first bytes decide between a PDF and an unknown file, bc `fulltext` and the opener both ask for the type (0.20.2).

### app/store/files.py · abs_path, remove, consolidate
- refers-to: app/store/files.py :: abs_path, remove, consolidate
- kind: warning-context
- logged: v0.3.0 · 2026-11-26

`row` is any mapping (dict or `sqlite3.Row`) with the store dict keys. `abs_path` refuses an absolute `rel_path` and any path that resolves outside `files/` (PathEscape). `remove` never touches a linked original (returns False) and removes the stored file plus its empty hash folders; because identical content is stored once, the caller must check that no other attachment row shares the `sha256` before calling it. `consolidate` refuses with HashMismatch when the linked file changed since it was attached, and returns the row unchanged as a plain dict for a row that is not linked.

---

## app/store/items.py {#app-store-items}

### app/store/items.py · CSL-JSON as the source of truth
- refers-to: app/store/items.py :: from_csl, to_csl, create, update
- kind: rationale
- logged: v0.3.0 · 2026-11-26

`items.csl` holds the full CSL-JSON object (its `id` stripped; `to_csl` puts the item id back). `from_csl` derives every indexed column and the `creators` rows from it, so `update` takes a whole CSL object and rewrites all of them. `issued` becomes `YYYY`, `YYYY-MM` or `YYYY-MM-DD` from `date-parts`, else the `raw` or `literal` text. `first_creator` is the first author (else the first name of any role), for sorting. `NAME_ROLES` is the CSL name variable list; names under other keys stay in `csl` but get no `creators` rows. A missing `type` becomes `document`.

### app/store/items.py · list, trash, purge
- refers-to: app/store/items.py :: list_items, trash, restore, purge, empty_trash
- kind: explainer
- logged: v0.3.0 · 2026-11-26

`list_items` returns `{items, total, limit, offset}`; `limit` is capped at 500; sort keys are `updated`, `created`, `title`, `year`, `creator`, `type`. `where` is a compiled `(sql, params)` pair from `searches.compile_rules`. Trash sets `trashed_at` and drops the FTS row; restore clears it and reindexes. `purge` deletes the item and, by cascade, its creators, tags links, notes, relations, memberships and attachment rows, and returns the attachment rows so the caller can delete stored files (see attachments.py on shared hashes).

### app/store/items.py · _creators rejects a non-list name role
- refers-to: app/store/items.py :: _creators (top of the role loop)
- kind: rationale
- logged: v0.3.0 · 2026-11-27

Found while wiring the routes: `{"author": "bad"}` was skipped silently and stored in `csl`, which a CSL processor later rejects. A name role that is present and not a list now raises `Invalid` (422 over HTTP). Missing roles are still skipped.

---

## app/store/libraries.py {#app-store-libraries}

### app/store/libraries.py · registry
- refers-to: app/store/libraries.py :: _loaded, _write, create, use, forget
- kind: explainer
- logged: v0.3.0 · 2026-11-26

Pattern from formDAM `libraries.py` (registry JSON, a current library, forget never deletes), keyed by name instead of path. Registry at `<data>/libraries.json` (`config.data_dir()`, so `FORMCITE_DATA_DIR` or `~/FormCite`): `{"current": name, "libraries": [{"name", "root"}]}`, written to a temp file, fsynced, then `os.replace`d. An empty or unreadable registry makes the default `Library` at `<data>/Library`; a current name that no longer exists falls back to the first entry. Names: 1 to 64 of letters, digits, space, `.`, `-`, `_`, starting with a letter or digit, not ending with a dot, unique without regard to case; two libraries may not share a root. `create` does not switch; `use` does. Forgetting the last library leaves an empty list, so the next call recreates the default entry. A module lock serializes registry changes within one process only.

---

## app/store/matchkeys.py {#app-store-matchkeys}

### app/store/matchkeys.py · stored keys, filled lazily
- refers-to: app/store/matchkeys.py :: refresh, SOURCE_SQL, source
- kind: rationale
- logged: v0.4.0 · 2026-11-27

Keys are stored, not computed on read: with 2,000 items a computed lookup would fold every title in Python on every import line, while a stored key is one indexed equality. They live in a side table rather than new `items` columns because `items.py` (another slice) writes `items`, and the folding rules are Python (Unicode decomposition, casefold) that a migration's SQL cannot run, since `db.migrate` only executes SQL files. So the migration creates the empty table and `refresh` fills it: each row records `source`, the item's title, year, DOI and first creator joined with U+001F, and `refresh` recomputes only rows whose stored `source` differs from the same expression built in SQL (`SOURCE_SQL`) from the item columns, or that are missing. That comparison runs in SQLite over plain columns and never parses `items.csl`. Existing libraries are filled on the first duplicate call after the migration; later edits through any path are picked up by the same comparison, so no hook in `items.py` is needed. Purged items drop their row by `ON DELETE CASCADE`.

### app/store/matchkeys.py · folding rules
- refers-to: app/store/matchkeys.py :: fold, doi_key, title_words, title_key, ARTICLES
- kind: explainer
- logged: v0.4.0 · 2026-11-27

`fold`: drop markup tags, NFKD, drop combining marks, casefold, every run of non-letters and non-digits becomes one space. `doi_key`: strip `https://doi.org/`, `http://dx.doi.org/`, `doi.org/` and `doi:` (repeatedly), lowercase, and keep it only if it starts `10.` and has a slash. `title_key`: folded title less one leading article from `ARTICLES` (only when more words follow), then `|year|folded first creator`; no key without a title or a year. The first creator is `items.first_creator`: the first author's family name, or the literal name, or the first creator of any role when there is no author.

---

## app/store/migrations/0001_library.sql {#app-store-migrations}

### app/store/migrations/0001_library.sql · schema version 1
- refers-to: app/store/migrations/0001_library.sql :: whole file
- kind: explainer
- logged: v0.3.0 · 2026-11-26

Every table, index and the `items_fts` FTS5 table, described column by column in `docs/SCHEMA.md`. Child tables cascade on item delete. A later change is a new numbered file; never edit an applied one. The file must not contain `BEGIN` or `COMMIT`: `db.migrate` wraps it.

---

## app/store/migrations/0002_match_keys.sql {#app-store-migrations-0002}

### app/store/migrations/0002_match_keys.sql · schema version 2
- refers-to: app/store/migrations/0002_match_keys.sql :: match_keys
- kind: explainer
- logged: v0.4.0 · 2026-11-27

One row per item: `doi_key`, `title_key`, `source`. Partial indexes on each key skip the empty ones. The table starts empty; `matchkeys.refresh` fills it (see that section for why the SQL cannot).

---

## app/store/notes.py {#app-store-notes}

### app/store/notes.py · notes
- refers-to: app/store/notes.py :: create, update, delete, for_item
- kind: explainer
- logged: v0.3.0 · 2026-11-26

Body is stored as Markdown text, not rendered. Every write reindexes the item, so note words are searchable, and bumps the item's `updated_at`.

---

## app/store/relations.py {#app-store-relations}

### app/store/relations.py · relations
- refers-to: app/store/relations.py :: add, remove, for_item
- kind: explainer
- logged: v0.3.0 · 2026-11-26

Directed: `cites` reads from cites to. `related` is stored one way too; `for_item` returns both `outgoing` and `incoming`, so a UI can show it as mutual. Self links are refused, duplicates ignored.

---

## app/store/search.py {#app-store-search}

### app/store/search.py · index upkeep
- refers-to: app/store/search.py :: reindex_item, rebuild, search, fts_query
- kind: rationale
- logged: v0.3.0 · 2026-11-26

`items_fts` is a plain FTS5 table (not external content) with one row per item not in the trash. Every store write that changes indexed text calls `reindex_item` inside its own `tx`, so the index commits or rolls back with the data. `reindex_item` deletes the row and writes it again only when the item is not trashed, which is how trashed items never match. `fts_query` keeps only word characters and turns each word into a quoted prefix term, so user text cannot inject FTS syntax; all words must match. `search` returns `{items, total, query}` ranked by bm25, each item with a `snippet` marking hits in `[` `]`. `rebuild` rewrites the whole index.

---

## app/store/searches.py {#app-store-searches}

### app/store/searches.py · rules
- refers-to: app/store/searches.py :: parse_rules, compile_rules, run_rules, run
- kind: rationale
- logged: v0.3.0 · 2026-11-26

Pattern from formDAM smart albums (`rules_json` parsed by `services/query.parse_spec`): rules are stored as JSON and compiled to SQL at run time. Shape `{"match": "all"|"any", "rules": [{"field", "op", "value"}]}`. `text` uses FTS; `creator` matches family, given or literal; `tag` and `collection` take a name and an id; `year` and `added` compare with `is`, `gte`, `lte`; `has_attachment` and `has_note` take a true or false value; `is_not` negates. Values go in as parameters, never into the SQL text. Trashed items are left out by `list_items`.

Since 0.20.2 every field reads its operator. `creator` with `is` compares the family name, the whole name in either order, or an organization's name; `tag` follows all five. `is_not` compares with `is` inside the subquery and `_negate` puts the NOT around it, so an item with two tags is not matched by the other one. `parse_rules` and `compile_rules` take `stored`: rules given or changed are refused when they cannot mean anything (`gte` and `lte` on `collection`, `has_attachment` and `has_note`; a list or an object as a value, except for `text`, which reads its words), while a search already in the library runs without those refusals, bc the versions before saved them and answered something. What SQLite cannot bind is refused for both, which never ran before either. A rename does not check rules nobody changed.

---

## app/store/tags.py {#app-store-tags}

### app/store/tags.py · tags
- refers-to: app/store/tags.py :: add, remove, rename, delete, list_tags
- kind: explainer
- logged: v0.3.0 · 2026-11-26

Tag names are unique without regard to case (`COLLATE NOCASE`); the first spelling stored is kept. Renaming onto an existing name merges the two tags. Every change reindexes the affected items. `list_tags` counts only items not in the trash.

## app/style/hayagriva_engine.py {#app-style-hayagriva-engine}

### app/style/hayagriva_engine.py · HayagrivaEngine._load
- refers-to: app/style/hayagriva_engine.py :: _load, UNAVAILABLE
- kind: rationale
- logged: v0.3.0 · 2026-11-26

`formcite_style` is imported on first use, once, and an ImportError becomes "unavailable" so the engine boots on machines without the Rust build (CI). Nothing registers the style engine yet. The Rust side (`native/formcite-style/src/lib.rs`) renders every reference as a hidden citation after the real ones, so the bibliography lists all items passed in; only the first `len(citations)` rendered citations are returned. Pin, interface and bump steps: `docs/STYLE_ENGINE.md`.

### native/formcite-style/src/lib.rs · render_independent, render_with_style, bundled_locales
- refers-to: native/formcite-style/src/lib.rs :: render_independent (shared by render and render_with_style), CiteRef
- kind: rationale
- logged: v0.4.0 · 2026-11-27

`render` and `render_with_style` share one body. A style given as text goes through `citationberg::Style::from_xml`; a parse error or a `Style::Dependent` is refused with a plain `ValueError`, and the result's `style` field carries the style's own `<title>`. Hayagriva looks a locale up with fallbacks and never says when it fell back, so the module refuses a locale whose code is not exactly the `xml:lang` of a bundled locale file (`unknown locale: X`); `bundled_locales` lists those codes. `suppress-author` maps to `CitePurpose::Year`, which renders the year alone without the style's citation affixes. `CitationItem` in 0.10.1 has no per-item prefix or suffix field, so a `prefix` or `suffix` key is refused instead of dropped.

### app/style/hayagriva_engine.py · locales, render_with_style
- refers-to: app/style/hayagriva_engine.py :: locales, render_with_style; app/style/engine.py :: StyleEngine
- kind: explainer
- logged: v0.4.0 · 2026-11-27

Added to the protocol, nothing renamed. `locales()` is empty when the module is not built, like `styles()`. `render_with_style` raises `StyleEngineUnavailable` when unbuilt and the module's `ValueError` for a bad style file, unknown locale or refused item key.

### app/style/dates.py, app/style/hayagriva_engine.py :: _call · dates the engine cannot take
- refers-to: app/style/dates.py :: fit, put_back, _fit_one, _plain, _order; app/style/hayagriva_engine.py :: _call
- kind: warning-context
- logged: v0.20.2 · 2026-12-25

The module reads the whole list of items as one JSON text, so one date it cannot read refused every item, and a range of dates makes Hayagriva 0.10.1 panic ("ranges are not supported"). `fit` works on copies: a date the engine printed before passes with the same meaning, anything else is cut to what it can take. Hayagriva has no text date (`literal` is read and never printed), so the text rides through as a year of five digits that occurs nowhere in the items, the style or the citations, and `put_back` puts the words in its place, escaped in the HTML. The engine sorts years as text, so a number that starts with the year named in the words sorts right after that year, and 30000 and up sorts last. The same words share one number, so the style still adds its a and b; after a letter they get a hyphen ("in press-a"). A style file that prints a date's year with two digits would show two digits of the stand-in, so that date is left out for that style. `PanicException` is a `BaseException`, so nothing caught it and the request ended with no answer; `_call` turns it into the `ValueError` the callers already handle. When the pinned engine learns ranges or text dates, this file is what to drop.

## app/style/regression/run.py {#app-style-regression-run}

### app/style/regression/run.py · main
- refers-to: app/style/regression/run.py :: STYLES, main
- kind: explainer
- logged: v0.3.0 · 2026-11-26

The owner asked for this regression set in words. Styles: `apa`, `modern-language-association`, `chicago-author-date`, `ieee` (the four FormTxt has), en-US. Expected files are byte compared after `json.dumps(indent=2)`; they record what Hayagriva 0.10.1 renders, quirks included (see `docs/STYLE_ENGINE.md`).

### app/style/regression/run.py · _cases
- refers-to: app/style/regression/run.py :: STYLES, LOCALE_CASES, _cases, --expected
- kind: explainer
- logged: v0.4.0 · 2026-11-27

Cases: every name in `STYLES` in en-US (five added: `harvard-cite-them-right`, `nature`, `american-medical-association`, `nlm-citation-sequence`, `chicago-notes`), each `LOCALE_CASES` pair saved as `<style>.<locale>.json`, and every `custom/*.csl` through `render_with_style` saved as `custom-<stem>.json`. `--expected DIR` compares against another folder, so a changed copy under /tmp shows the non-zero exit without touching the recorded files. The two references and eight citations added only appended lines to the four older expected files. A failure line names the expected file it compared against, whichever folder `--expected` points at.

## Phase 3 follow-ups by the orchestrator {#phase-3-follow-ups}

### app/services/library.py · session, detail
- refers-to: app/services/library.py :: session, detail
- kind: explainer
- logged: v0.4.0 · 2026-11-26

Public names for `_session` and `_detail`, bc the transfer, duplicates and formatting services share the command layer's one lock and one connection. The private names stay for the layer's own calls.

### app/services/formatting.py · locales, format_with_style, COMMON
- refers-to: app/services/formatting.py :: locales, format_with_style, COMMON
- kind: explainer
- logged: v0.4.0 · 2026-11-26

`locales` answers the engine's bundled codes. `format_with_style` reads the records inside the library session and renders outside it through `render_with_style`; the engine's `ValueError` for a file that does not parse or a dependent style becomes `Invalid`. `COMMON` lists `nlm-citation-sequence`, the name Hayagriva 0.10.0 gave `vancouver`. Route `POST /api/format/own-style`, verb `format --style-file`, which resolves a relative path against `FORMCITE_CALLER_DIR` as `item attach` does.

### app/formats/formtxt.py · parse, dump
- refers-to: app/formats/formtxt.py :: NAME, EXTENSIONS, parse, dump
- kind: explainer
- logged: v0.4.0 · 2026-11-26

A skin over `app.record.formtxt`. `EXTENSIONS` is empty on purpose: a `.json` file is CSL-JSON, so this format is only ever chosen by name.

### app/formats/bibtex.py · _own_key
- refers-to: app/formats/bibtex.py :: KEY_OK, _own_key, _keys
- kind: explainer
- logged: v0.4.0 · 2026-11-26

A record's own `citation-key` is used as its base when it matches `KEY_OK` and no other record in the export has the same one; the old suffix logic then runs unchanged, so a kept key that collides with a made one still gets a suffix.

### app/services/transfer.py · import_text
- refers-to: app/services/transfer.py :: import_text
- kind: explainer
- logged: v0.4.0 · 2026-11-26

A non-empty text that parses to zero records is `Invalid`. This also refuses an empty JSON list, which is accepted as the cost of catching a wrong format name.

## Phase 4 follow-ups by the orchestrator {#phase-4-follow-ups}

### app/net/switches.py · contact, set_contact
- refers-to: app/net/switches.py :: CONTACT_ENV, _valid_contact, contact, set_contact, state
- kind: explainer
- logged: v0.5.0 · 2026-11-27

One optional contact address for the services that ask callers to name one, kept in `network.json` with the switches; `FORMCITE_CONTACT_EMAIL` is the fallback when the file holds none. Empty unless a person sets it. The DOI and PubMed modules used to read the environment variable themselves; they now ask `net.contact()`, and `fetch.user_agent()` adds `mailto:ADDRESS` to the `User-Agent` when one is set, which is what Open Library asks for. Route `PUT /api/network/contact`, verb `network contact [ADDRESS] [--clear]`.

### app/net/fetch.py · _next_url and the switch of the landing service
- refers-to: app/net/fetch.py :: _next_url; app/net/services.py :: by_host
- kind: explainer
- logged: v0.5.0 · 2026-11-27

The switch was checked only for the service a call starts with, so `doi-org` still reached `api.crossref.org` by redirect with `crossref` switched off. A redirect is now refused with `NetworkOff` when every service that declares the landing host is off. Seen working on a real call: with `crossref` off, `add doi=10.1038/nature12373` stopped at the redirect and added nothing.

### app/cli.py · _fail
- refers-to: app/cli.py :: _fail
- kind: explainer
- logged: v0.5.0 · 2026-11-27

`main` adds a period to a refusal; the net and lookup refusals are whole sentences that already end in one, so `_fail` drops a doubled period.

## Phase 5 follow-ups by the orchestrator {#phase-5-follow-ups}

### app/mcp/tools.py, app/mcp/protocol.py · the read-only wording
- refers-to: app/mcp/tools.py :: call; app/mcp/protocol.py :: INSTRUCTIONS
- kind: explainer
- logged: v0.6.0 · 2026-11-27

The refusal of a write tool and the server's instructions named only the stdio flag. Over HTTP the service token's scope decides `allow_write`, so both now name the two ways a person allows writing.

### app/cli_service.py · service log
- refers-to: app/cli_service.py :: register; app/cli_servicelog.py :: _say
- kind: explainer
- logged: v0.6.0 · 2026-11-27

`service log` reads the write log under the `service` verbs, as the plan names it, reusing the `service-log` verb's reader and sentence. Both verbs stay.

### Known gap · an approved request that is not collected yet
- refers-to: app/service/pairing.py :: listing; frontend/src/ui/connections.ts
- kind: todo
- logged: v0.6.0 · 2026-11-27

A token is made when the host collects it, not when a person approves. Between the two, the request is in neither of the window's lists. Showing it needs `listing` to answer approved requests still waiting to be collected and the Connections view to draw them; it was left for the window phase bc a change to that view needs its throttled check.

## Phase 4 · identify a dropped PDF (slice C6) {#phase-4-identify-pdf}

### app/lookup/pdf_find.py · finders, rank
- refers-to: app/lookup/pdf_find.py :: find_doi, find_arxiv, find_isbn, find_pmid, rank
- kind: explainer
- logged: v0.5.0 · 2026-11-27

`DOI_RE` is the Crossref pattern `10.\d{4,9}/[-._;()/:A-Z0-9]+` with `<>[]` added for older DOIs; trailing `.,;:` and an unbalanced closing bracket are trimmed. `_rejoin` joins a line to the next only when the DOI runs to the end of the line, ends in a character a DOI cannot end in (`- . / _ :`) and the next line starts with DOI characters and no space, so a join is never a guess. arXiv: the `arXiv:` stamp (new and old ids), `arxiv.org/abs|pdf/` addresses, and an old-style `archive/NNNNNNN` only for a known archive name; a bare `NNNN.NNNNN` is never taken, it looks like a page or figure number. The version suffix is dropped. ISBN needs the letters ISBN before it and a correct check digit (ISBN-10 mod 11, ISBN-13 weights 1 and 3). PMID needs the letters PMID. `rank` orders metadata, page 1, later pages, then DOI, arXiv, PMID, ISBN, then first seen, and drops repeats of the same kind and value.

## Phase 4 · lookup by DOI (slice C2) {#phase-4-lookup-doi}

### app/lookup/doi_clean.py · clean
- refers-to: app/lookup/doi_clean.py :: clean, _trim_end, SHAPE
- kind: explainer
- logged: v0.5.0 · 2026-11-27

Order: trim surrounding quotes and brackets, drop `doi:` or `urn:doi:`, drop a `doi.org`, `dx.doi.org` or `www.doi.org` address with or without scheme, percent-decode, trim again, lowercase (DOI names are case-insensitive per the DOI Handbook). A closing bracket at the end is trimmed only when unbalanced, so SICI suffixes like `...(199706)...` keep theirs. `SHAPE` asks only for `10.`, a registrant code without a slash, a slash and a non-empty suffix with no whitespace; the Handbook allows any printable Unicode in the suffix, so nothing stricter is checked. Never touches the network.

### app/lookup/doi_shape.py · tidy, with_orcids, strip_markup
- refers-to: app/lookup/doi_shape.py :: tidy, date_or_none, with_orcids, strip_markup
- kind: explainer
- logged: v0.5.0 · 2026-11-27

Shared by every DOI route. `tidy` keeps only the record's own field table (`fields.FIELDS`) plus `type`, so agency extras (`reference`, `link`, `indexed`, a `license` list of objects) never reach the store and `validate` passes. Names keep only the CSL name parts; their ORCID goes to `note` as `ORCID Given Family: https://orcid.org/...` through `with_orcids`. ISSN, ISBN and keyword lists join with ", " without repeats; any other list of strings keeps its first (title, container title). A date keeps its first group only, and a group with no year (Crossref sometimes sends `[[null]]`) is dropped rather than guessed. `strip_markup` removes `jats:title` blocks (usually the word Abstract), turns paragraph tags into line breaks, drops every other tag and unescapes entities.

### app/lookup/doi_shape.py · tidy, license and non-text values
- refers-to: app/lookup/doi_shape.py :: tidy (license branch, TEXT_FIELDS branch)
- kind: explainer
- logged: v0.5.0 · 2026-11-27

The first real lookups of a Crossref journal article and chapter failed `validate` with "license must be text": doi.org's CSL-JSON from Crossref carries `license` as a list of objects. A `license` list now becomes its distinct `URL` strings joined with ", ", and any other text field holding an object or a list of objects is left out.

### app/lookup/doi_crossref.py · TYPES, to_csl
- refers-to: app/lookup/doi_crossref.py :: TYPES, DATE_ORDER, to_csl
- kind: explainer
- logged: v0.5.0 · 2026-11-27

Maps the `message` of `api.crossref.org/works/{doi}` to CSL. `TYPES` covers all 30 ids that `api.crossref.org/types` listed on 2026-11-27; a type not in it leaves `type` out rather than guessing. `issued` is the first of `published`, `issued`, `published-print`, `published-online` that carries a year. A contributor with only `name` (an organisation) becomes `literal`. `article-number` goes to CSL `number`. Crossref's `URL` (a doi.org address) is kept as given.

### app/lookup/doi_datacite.py · TYPES, to_csl
- refers-to: app/lookup/doi_datacite.py :: TYPES, _type, _names, _issued, to_csl
- kind: explainer
- logged: v0.5.0 · 2026-11-27

Maps `api.datacite.org/dois/{doi}` (`data.attributes`) to CSL. `TYPES` covers the 32 `resourceTypeGeneral` values of the DataCite Metadata Schema 4.6 appendix. The general type wins; DataCite's own `types.citeproc` is used only when the general type is missing or maps to `document`, bc it is a coarse `article` for many software and dataset records. The plain title (no `titleType`) wins over a subtitle. An `Organizational` creator, or one without family or given name, becomes `literal`; an ORCID comes from `nameIdentifiers` with scheme ORCID. `issued` is the `Issued` entry of `dates`, else `publicationYear`. `abstract` is the `Abstract` description. `container` gives container title, volume, issue and pages when DataCite fills it. `url` is the landing page DataCite registered.

### app/lookup/doi.py · services and routes
- refers-to: app/lookup/doi.py :: net.register calls, contact, _negotiated, _crossref, _datacite
- kind: explainer
- logged: v0.5.0 · 2026-11-27

Four services, one per host. One real call on 2026-11-27 showed doi.org answering a CSL-JSON request with a 302 to `api.crossref.org/v1/works/{doi}/transform` for a Crossref DOI and to `data.crosscite.org/{doi}` for a DataCite DOI, so both hosts are registered or the net layer would refuse the redirect. The net layer checks the switch of the service the call started with: a redirect from `doi-org` reaches `api.crossref.org` even when the `crossref` switch is off. `contact` reads `FORMCITE_CONTACT_EMAIL` (the net layer has no contact setting) and sends it only as Crossref's `mailto` query parameter, only on the Crossref REST route; it is ignored unless it holds an `@` and no spaces. The DOI goes into a path with its slash kept and everything else percent-encoded.

### app/lookup/doi.py · fetch, missing, merge
- refers-to: app/lookup/doi.py :: fetch, _agency, missing, merge
- kind: explainer
- logged: v0.5.0 · 2026-11-27

Route 1 is doi.org content negotiation. A 404 there is final (`NotFound`): the doi.org documentation says it means the DOI does not exist, so no agency is asked. Routes 2 and 3 (Crossref, then DataCite on a Crossref 404) run only when route 1 failed or `missing` names a gap: type, title, issued, an author or editor, and a container title for serial and in-book types. `merge` keeps every field of the better record and only adds keys it lacks, so route 1 wins on conflict. With nothing found, a failure from the agency routes is raised (a `NetworkOff` first, so an offline machine reads one plain sentence); with only 404s from both agencies, `NotFound`. `DOI` is always the cleaned DOI; `URL` appears only when a source sent one. The result runs through `normalize` and `validate`, so the store takes it as is.

### app/lookup/pdf.py · identify
- refers-to: app/lookup/pdf.py :: identify, _open, _checked
- kind: explainer
- logged: v0.5.0 · 2026-11-27

Limits: 100 MB, a `%PDF-` header in the first 1024 bytes, the first five pages plus the last. pypdf is imported inside `_open` so the rest of the app imports without it; its logger is quietened bc a damaged file otherwise prints warnings on stderr. An encrypted file is tried with the empty password (owner-password-only files open that way), else `Invalid`. Any other failure to open is `Invalid` with a plain sentence; pypdf in non-strict mode recovers many truncated files, and those are read as far as they go. Metadata is the document information keys in `INFO_KEYS` plus the raw XMP packet, scanned as text. `_checked` runs each hit through the kind's `clean` when that module has landed (`checked: true`, a hit `clean` refuses is dropped); a kind whose module is missing keeps its hit with `checked: false`.

### app/services/identify.py · identify_file, scan
- refers-to: app/services/identify.py :: identify_file, _resolve, _create, _attach, _store
- kind: explainer
- logged: v0.5.0 · 2026-11-27

The network call happens before the library session, so a failed lookup has touched neither the database nor the files folder. `_resolve` walks the ranked identifiers: a kind whose module has not landed, or a service that answers not found, moves on to the next identifier; `NetworkOff` answers the identifiers with `OFFLINE` and adds nothing; any other network error is raised as the plain `Invalid` it is. The item, its import batch and the attachment are written in one `db.tx`; a stored file is released again when the transaction fails, unless another attachment shares it. `move` is done as a copy inside the transaction and the source is removed only after the commit, so a failure never loses the person's file. With a duplicate and `on_duplicate="skip"` the file goes to the first match. `add=False` looks up and reports duplicates without writing. The flow mirrors `services/lookup.add` (batch, then `items.create`) rather than calling it, bc `add` commits the item before a file could be attached in the same transaction. `app.lookup` and `app.net.errors` load lazily.

### app/routers/identify.py · identify_file, identify_scan
- refers-to: app/routers/identify.py :: identify_file, identify_scan
- kind: explainer
- logged: v0.5.0 · 2026-11-27

`POST /api/library/identify` `{path, attach?, add?, on_duplicate?}` and `POST /api/library/identify/scan` `{path}`, which only reads the file and never goes to the network. Both sit under `/api`, so the window-key guard in `app/main.py` covers them like every other route. Registered as group `identify` in `registry.py`.

### app/cli_identify.py · register
- refers-to: app/cli_identify.py :: register, _said, _scanned
- kind: explainer
- logged: v0.5.0 · 2026-11-27

`./formcite cli identify FILE [--no-add] [--move|--link] [--add-duplicate] [--scan]`. A relative FILE resolves against `FORMCITE_CALLER_DIR` as `item attach` does. `--scan` is the command-line twin of the scan route and never goes to the network. Hooked into `app/cli.py` with one `__import__` line.

### app/service/writelog.py · record, recent
- refers-to: app/service/writelog.py :: record, recent, _rotate
- kind: explainer
- logged: v0.6.0 · 2026-11-27

The log of what token holders wrote, mirroring `app/net/calllog.py`: `service-log.jsonl` in the data folder (not in one library, bc tokens are not tied to one library), one JSON line per write by a token, time in US Eastern, the caller's host, name and token id, the route, the ids created and changed, the outcome (`ok` or `refused`) and the refusal sentence. The token itself is never passed in, so it can never be written. One rotation at 1 MiB to `service-log.jsonl.1`; `recent` reads both, newest first. Appends hold a process lock; nothing ever rewrites or trims a line.

## Phase 5 · cite service reads (slice C2) {#phase-5-cite-read}

### app/services/cite_view.py · status
- refers-to: app/services/cite_view.py :: API, MAX_LIMIT, status
- kind: explainer
- logged: v0.6.0 · 2026-11-27

Shapes the answers of `/api/cite/v1` reads from the existing services; nothing here touches the store directly. `API` is the version field a caller checks: inside `v1` fields may be added, never removed or renamed. `status` gives the current library's name and counts only, never its root, database or files path, and never another library: a token holder does not learn where the person keeps things.

### app/routers/cite_read.py · status
- refers-to: app/routers/cite_read.py :: router, reader, _run, status
- kind: explainer
- logged: v0.6.0 · 2026-11-27

Mounted at `/api/cite/v1` (prefix `/cite/v1` under the registry's `/api`). Every route takes `Depends(reader)`, the `require("read")` dependency of `app/service/auth.py`; a missing, unknown or revoked token is a 403 before the route runs. `_run` maps errors as `routers/library.py` does: `NotFound` to 404 with a plain `detail`, `Invalid` to 422. Registered as group `cite_read` in `registry.py`.

### app/services/cite_view.py · search, summary, creators_short, cap
- refers-to: app/services/cite_view.py :: cap, _name, creators_short, summary, search
- kind: explainer
- logged: v0.6.0 · 2026-11-27

`cap` clamps a `limit` to `MAX_LIMIT` (100) instead of refusing it, so a caller asking for 1000 gets 100 and reads the `limit` the answer carries; a limit below 1 is still a 422 from the route. `creators_short` is the display string a picker shows: the authors (or, with none, the first role in the order of `items.NAME_ROLES`, as in the window's item list; the creators arrive sorted by role name, so their own order says nothing), family name or literal, `A`, `A and B`, or `A et al.` from three on. `summary` is the one short item shape shared by search hits and item lists. `search` runs the library's full-text search unchanged and adds the store's snippet to each hit.

### app/services/cite_view.py · items, item, csl, attachments
- refers-to: app/services/cite_view.py :: _formtxt, item_list, attachment, attachment_list, item_show, item_csl
- kind: explainer
- logged: v0.6.0 · 2026-11-27

`item_list` is `services.library.item_list` with the limit capped, each row the short `summary` plus tags and the notes and attachments counts. `item_show` is `services.library.item_show` without the note bodies (the count `note_count` stays; notes are the person's own writing and no caller asked for them) and with attachments in the cite shape. `attachment` answers name, mime type as `type`, size, `sha256`, mode, whether the file is present, and the absolute `path` only for a `write` token: a path tells a reader where the person's files live and lets it open them outside FormCite, which reading through the service should not grant. `?as=formtxt` answers FormTxt's `sources` shape through `app.record.formtxt.to_sources`, from `items.to_csl`, so the source id is the FormCite item id; on the list it replaces `items` with `sources`.

### app/routers/cite_read.py · items routes
- refers-to: app/routers/cite_read.py :: AS_PATTERN, item_list, item_show, item_csl
- kind: explainer
- logged: v0.6.0 · 2026-11-27

`as` is a reserved word in Python, so the parameter is `as_` with the query alias `as`; `AS_PATTERN` admits only `formtxt`, anything else is a 422. An unknown `sort` is the store's `Invalid`, so a 422 naming the sorts. An unknown item id is the store's `NotFound`, a 404.

### app/routers/cite_read.py · attachments, collections, tags
- refers-to: app/routers/cite_read.py :: attachment_list, collection_list, tag_list
- kind: explainer
- logged: v0.6.0 · 2026-11-27

`collections` and `tags` call `services.library` directly with no shaping: their store rows carry no paths. `tree=true` answers the nested tree, else the flat list. Attachments go through `cite_view.attachment_list` for the scope rule on `path`.

### app/routers/cite_read.py · styles, locales
- refers-to: app/routers/cite_read.py :: _engine, styles, locales
- kind: explainer
- logged: v0.6.0 · 2026-11-27

Both answer `services.formatting.styles` and `locales` unchanged. With the style engine unavailable the answer is 503 with the engine's own reason as `detail`, not the 422 of the window's `/api/format` routes: nothing the caller sent was wrong, and a caller can retry later or read `style_engine.available` on `/status` first.

### app/services/formatting.py · document, format_document
- refers-to: app/services/formatting.py :: document, format_document
- kind: explainer
- logged: v0.6.0 · 2026-11-27

A whole document in one engine `render`: each `{ids, locators?}` becomes one citation group, in order, and the records are every id cited, in order of first citation. One render is what makes numeric styles number by first citation (a repeated source reuses its number) and lets author-date styles disambiguate across the document; rendering citation by citation would restart both. The answer pairs each group's ids with its text and html, plus one bibliography of everything cited. A bad citation is `Invalid` naming its position.

### app/routers/cite_write.py · formatting routes
- refers-to: app/routers/cite_write.py :: router, reader, _run, cite, bibliography, preview, own_style, document
- kind: explainer
- logged: v0.6.0 · 2026-11-27

The cite service's formatting routes under `/api/cite/v1`, each `Depends(reader)` (`require("read")`, held at module level so a check script can override it) bc they change nothing. Same bodies and answers as `/api/format`, through `services/formatting.py` only. `_run` maps `NotFound` to 404 and `Invalid` to 422, as `routers/format.py` does. Registered as group `cite_write` in `registry.py` with one `__import__` line.

### app/routers/cite_write.py · writes
- refers-to: app/routers/cite_write.py :: writer, _write, item_add, item_from_identifier, import_records, tag_add
- kind: explainer
- logged: v0.6.0 · 2026-11-27

`writer` is the write guard: the same sentences and 403 as `require("write")`, built on `auth.check` and `auth.bearer`, bc a FastAPI dependency that raises cannot be wrapped from outside and the write log must also hold a write refused for scope. When the token is good for reading but not writing, that refusal is logged under the holder's host and name; a missing or unknown token has no holder and is not logged. `_write` runs the service call and logs the outcome either way: `ok` with the ids created and changed, or `refused` with the 404 or 422 sentence. Writes are thin skins over `services/library.py`, `services/lookup.py` and `services/transfer.py`. No delete, trash or file attach is offered to a token in this phase.

### app/cli_servicelog.py · register
- refers-to: app/cli_servicelog.py :: register, _say
- kind: explainer
- logged: v0.6.0 · 2026-11-27

`./formcite cli service-log [--limit N]` prints `writelog.recent` as JSON on stdout and one line a write on stderr. A top-level verb of its own, so the `service` verbs of `app/cli_service.py` stay with their owner. Hooked into `app/cli.py` with one `__import__` line.

## Phase 5 · MCP over local HTTP (slice C5) {#phase-5-mcp-http}

### app/mcp/http.py · parse, check_version, origin_ok, accepts_json
- refers-to: app/mcp/http.py :: whole module
- kind: explainer
- logged: v0.6.0 · 2026-11-27

The Streamable HTTP rules as pure functions, no FastAPI. Written to the fetched transport page of revision 2025-11-25, the newest revision `protocol.SUPPORTED_VERSIONS` speaks (it also speaks 2025-06-18; that revision's transport page was not fetched, so these rules are the 2025-11-25 ones for both). Revision 2026-07-28 drops `initialize` and changes the headers; it is not offered. One message per POST: an array is refused with -32600 bc batches left the protocol after 2025-03-26. A body that is not JSON is -32700 with `id: null` and HTTP 400. A client response (an `id` and no `method`) and a notification answer 202 with no body. The version header: `initialize` may come without it; any other message without it is read as 2025-03-26, as the specification asks, and refused with 400 bc the handler does not speak it. `origin_ok` admits no Origin or an http(s) Origin on a loopback host (`LOOPBACK` from `core/local_guard.py`); `LocalGuard` already refuses foreign origins for the whole engine, so this is the endpoint's own second check that holds even if the window's allowed origin list grows. `accepts_json` refuses only an Accept header that names neither `application/json`, `application/*` nor `*/*`. `MAX_BODY` is 1 MiB and `CALL_SECONDS` 30; a call that runs over is answered with -32603 while its thread finishes in the background (a Python thread cannot be stopped).

### app/routers/mcp_http.py · mcp_post, mcp_no_stream
- refers-to: app/routers/mcp_http.py :: _caller, _body, mcp_post, mcp_no_stream
- kind: explainer
- logged: v0.6.0 · 2026-11-27

Order of refusals on every method: a foreign Origin (403), then the token through `service.auth.check(token, "read")` (403), and only then anything else, so no token gets no answer, a GET included. 403 and not 401: the app's rule for its service token is 403 for missing, unknown, revoked or out-of-scope, and the MCP authorisation page describes 401 with a `WWW-Authenticate` challenge that starts OAuth discovery, which FormCite does not offer; a 401 would send clients looking for an authorisation server that does not exist. Refusals before the protocol carry `{"detail": sentence}` like the rest of the engine; refusals of the message itself carry a JSON-RPC error. `allow_write` is true only for a write-scope `Caller`. `protocol.handle` is sync and runs in a worker thread under `asyncio.wait_for`. GET and DELETE answer 405 with `Allow: POST`: no stream, no sessions, and an `Mcp-Session-Id` header is ignored. Mounted at the root, not under `/api`, by one line in `registry.mount` after the prefixed groups (so before the static mount in `main.py`).

## Phase 5 · service credentials (slice C1) {#phase-5-service-credentials}

### app/service/store.py · token store
- refers-to: app/service/store.py :: path, _locked, _read, _write, issue, tokens, revoke, find
- kind: rationale
- logged: v0.6.0 · 2026-11-27

One JSON file, `service.json` in the data folder, not SQLite: a handful of tokens and at most ten live requests, read whole on every check so the engine sees a change the terminal made without a restart, and the same atomic temp-and-rename pattern as `net/switches.py`. Not in a library database, so a token survives switching library. `mkstemp` makes the file 0600. `_locked` is a thread lock plus `fcntl.flock` on `service.lock`, because the engine and `./formcite cli service` are two processes; on a system without `fcntl` only the thread lock applies (written in the doc). `find` hashes the presented token and compares against every stored hash with `hmac.compare_digest`, without stopping early. `last_used` is rewritten only when the stored value is at least `TOUCH_SECONDS` (60) old, so a busy caller does not rewrite the file on every call. Times are stored as epoch seconds and shown in US Eastern by `stamp`. `label` limits host and name to 64 plain characters.

### app/service/auth.py · check, require, bearer
- refers-to: app/service/auth.py :: Forbidden, Caller, check, bearer, require
- kind: explainer
- logged: v0.6.0 · 2026-11-27

The seam other slices import. The first commit refused everything so imports worked before the store existed. `check` refuses in this order with one sentence each: no token, unknown (including any string without the `fc_` prefix, which is never hashed), revoked, read token asked to write. `require(scope)` returns a dependency that reads `Authorization: Bearer` and turns `Forbidden` into 403 `{"detail": sentence}`; an unknown scope name is a programming error and raises `ValueError` at import.

### app/service/pairing.py · ask, collect, approve, deny
- refers-to: app/service/pairing.py :: _expire, ask, listing, _decide, collect, SAY
- kind: rationale
- logged: v0.6.0 · 2026-11-27

Requests live in the same file as tokens, under the same lock. The per-request secret is kept only as a SHA-256 hash. Until 0.20.1 a repeat ask from the same host and name reused the waiting request with a fresh secret and the newest scope. Since 0.20.2 every ask makes its own request, and nothing changes one that waits: the host and name are only what a caller says about itself, so they cannot stand for owning a request. An app that lost its answer asks again and the older row waits out its fifteen minutes; `MAX_PENDING` is still the limit. The token is not made at approval but at the first poll after it, inside the lock, so no token ever sits in clear in the file; a later poll answers `delivered`. Approval restarts the fifteen-minute clock for collection. `_expire` marks pending or approved requests past `expires` as `expired` and drops any request older than a day. No environment switch shortens the expiry; the verification edited the stored time in a throwaway script instead.

### app/core/window_key.py · token_checked
- refers-to: app/core/window_key.py :: SERVICE_PREFIX, MCP_PATH, token_checked, WindowKeyGuard.__call__
- kind: warning-context
- logged: v0.6.0 · 2026-11-27

Paths under `/api/cite/v1/` and exactly `/mcp` skip the window-key check for every method and must carry their own `require` or `auth.check`; a route added under that prefix without one is open to any local caller. A path holding `/.`, `//` or a backslash is never exempt, so a dot-segment path cannot borrow the exemption. Every other path keeps the old rule unchanged.

### app/routers/pair.py · ask, collect
- refers-to: app/routers/pair.py :: router, _run, ask, collect
- kind: explainer
- logged: v0.6.0 · 2026-11-27

`/api/cite/v1/pair` needs no token (it is how a token is got). Errors: unknown request 404, wrong or missing `X-FormCite-Pair-Secret` 403, an eleventh pending request 429 (`store.TooMany`), bad host, name or scope 422. Registered as group `pair` in `registry.py`.

### app/routers/service.py · window_only
- refers-to: app/routers/service.py :: window_only, router
- kind: rationale
- logged: v0.6.0 · 2026-11-27

The guard lets GETs through without the window key, and these routes list credentials, so the router carries `dependencies=[Depends(window_only)]`, which reads `x-formcite-window-key` and checks it with `window_key.valid` on every method, GET included; refusal is the guard's own 403 sentence. Registered as group `service` in `registry.py`.

### app/cli_service.py · register
- refers-to: app/cli_service.py :: register, _scope
- kind: explainer
- logged: v0.6.0 · 2026-11-27

`./formcite cli service requests|approve ID [--write|--read]|deny ID|tokens|revoke ID|issue HOST [--name N] [--write]`, working on the store directly so they need no engine. `issue` prints the token once in the JSON on stdout. Hooked into `app/cli.py` with one `__import__` line.

## app/mcp/ {#app-mcp}

### app/mcp/protocol.py · revision and handshake
- refers-to: app/mcp/protocol.py :: PROTOCOL_VERSION, SUPPORTED_VERSIONS, _initialize
- kind: rationale
- logged: v0.6.0 · 2026-11-27

Built to the `initialize`-based revision 2025-11-25 (fetched lifecycle, tools, transports and schema pages), also answering 2025-06-18, the first revision with `structuredContent`. Any other asked revision gets 2025-11-25 back, as that lifecycle page's negotiation rule says. The current revision on modelcontextprotocol.io is 2026-07-28, which drops the handshake for per-request `_meta` and requires `server/discover`; this server is legacy-era only and a modern-only client cannot use it. Making it dual-era is a later decision.

### app/mcp/protocol.py · handle
- refers-to: app/mcp/protocol.py :: handle, _call, _dispatch
- kind: explainer
- logged: v0.6.0 · 2026-11-27

A message without `id` (a notification such as `notifications/initialized`) and a stray response answer `None`. Not an object or no `"jsonrpc": "2.0"`: -32600 with id null. Unknown method -32601. `params` not an object, `tools/call` without a name or with non-object arguments, or an unknown tool: -32602, matching the tools page's own unknown-tool example. Anything unexpected is logged to stderr and answered -32603 with a plain sentence, never a traceback. `error()` is public so a transport can answer a parse error (-32700).

### app/mcp/tools.py · TOOLS and listing
- refers-to: app/mcp/tools.py :: TOOLS, FORMAT_TOOLS, NET_TOOLS, WRITE_TOOLS, _describe, listing
- kind: explainer
- logged: v0.6.0 · 2026-11-27

Each entry: `name`, `title`, `description`, `input_schema`, `read_only`, optional `open_world` and `idempotent`, and `run(args) -> (text, data)`. `_describe` turns it into the spec's Tool shape with `annotations`: `readOnlyHint` and `openWorldHint` always (the schema's defaults are false and true, so both are stated), `destructiveHint: false` and `idempotentHint` on write tools only, where the schema says they mean something. `lookup_preview` and `add_by_identifier` are open world because they reach the lookup services under the person's network switches. `listing(False)` leaves write tools out.

### app/mcp/tools.py · call
- refers-to: app/mcp/tools.py :: call, _check, _result, UnknownTool
- kind: explainer
- logged: v0.6.0 · 2026-11-27

Unknown name raises `UnknownTool` for the protocol to answer -32602. A write tool without `allow_write` answers `isError: true` with a sentence. `_check` covers the schema subset the tools use (required, unknown keys, type, integer range); its failures are tool errors, as the tools page files input validation under execution errors. `NotFound`, `Invalid`, file store and library errors answer the service's own sentence; anything else is logged to stderr and answered as a short tool error. A success carries a short plain text block, then the same data as serialized JSON in a second text block (the tools page's backward-compatibility SHOULD), and `structuredContent` with the service's dict. `format_document` is listed because `formatting.format_document` exists.

### app/mcp/stdio.py · serve, _pin
- refers-to: app/mcp/stdio.py :: serve, _pin, main
- kind: warning-context
- logged: v0.6.0 · 2026-11-27

`serve` keeps the real stdout for replies and points `sys.stdout` at stderr, so a stray print from a service cannot corrupt the stream (the transports page forbids non-MCP output on stdout). Replies are compact JSON, one per line, so no embedded newline. `--library NAME` replaces `libraries.current` in this process only, so the person's current library in the data folder is not switched; it reaches into `libraries._prepare`, so a change to that function's contract must be checked here. Blank lines are skipped; end of input closes the library connections and exits 0.

### app/services/window_rows.py · rows, row
- refers-to: app/services/window_rows.py :: SORTS, COLUMNS, _creator, _where, rows, row, list_rows, one_row
- kind: explainer
- logged: v0.7.0 · 2026-11-27

The item list's lean rows: one SQL statement per page, never `items.get` per row. `creator` is built from `items.first_creator` plus a count of the creators in the same role and the family (or literal) of the one at position 1: one name, "A and B", or "A et al.". The role is `author`, else the first one written (`LEAD_ROLE`, by rowid, which follows `items.NAME_ROLES`), bc `first_creator` comes from there too. `tags` comes from `json_group_array` over an ordered subquery, so a tag name holding a comma survives. Every sort ends with `i.id` in the same direction, so pages never overlap or skip when keys tie. Year sorts `i.year IS NULL` first so items without a year come last in both directions. `q` runs through `search.fts_query` and the `items_fts` table; a query that cleans to nothing matches nothing. `row` does not filter out trashed items, so the detail pane can still show an item it has just trashed. Timing with 2,000 imported BibTeX items (best of five, in process): any sort 2.4 to 2.8 ms for 200 rows, offset 1800 descending 6.4 ms, 500 rows 5.4 ms, `q=bayesian` 4.4 ms (570 hits), unfiled 3.4 ms; over HTTP about 10 ms for 200 rows after the first call. The plan uses `idx_items_trashed` and a temporary sort B-tree; at this size that is cheaper than an index per sort column, so no migration was added.

### app/services/opener.py · open_attachment
- refers-to: app/services/opener.py :: formpdf_install, stored_path, system_argv, open_system, open_attachment
- kind: warning-context
- logged: v0.7.0 · 2026-11-27

FormTxt hands a PDF to FormPDF by POSTing `{"path"}` to `http://127.0.0.1:8198/api/pdf/open-path` (`formtxt/backend/app/services/versions_docs.py :: sign_handoff`). FormPDF's `WindowKeyGuard` refuses every POST without its own window key, and `/api/pdf/open-path` is not in its `OPEN` list, so that handoff is refused today; FormCite also may not open connections outside `app/net`, which is https only. So FormCite only reports whether a FormPDF install is present (`FORMCITE_FORMPDF_APP`, or `FormPDF.app` under `/Applications` or `~/Applications`) and always opens with the system viewer. The viewer is started from an argument list (`xdg-open`, `open`) or `os.startfile`, never a shell string, detached with `start_new_session` and no standard streams. The route sits behind `window_only` as well as the global guard, so a reader token can never open files.

## app/routers/pair.py {#app-routers-pair-waiting}

New in v0.7.0 (2026-11-27). `GET /api/cite/v1/pair/approved/waiting` lists approved pairing requests that have not been collected, from `pairing.listing(True)` filtered to `approved`. It lives under the service prefix, which the global guard lets through without a window key, so the route checks `window_key.valid` itself and answers 403 without it. It is declared before `/{request_id}` so it is not read as a request id. The token is still made when the app collects it. There is no withdraw route: `pairing._decide` only answers pending requests and `store` has no function to remove a request, both outside this slice.

## app/routers/upload.py {#app-routers-upload-identify}

New in v0.7.0 (2026-11-27). `POST /api/library/identify/upload?name=` reads the raw body with `Request.stream()`, so python-multipart is not needed. Neither guard looks at the content type: `WindowKeyGuard` only wants the key header on a non-read method and `LocalGuard` only checks host and origin, so the route is guarded exactly like `/identify`. `content-length` over `MAX_BYTES` (100 MB) is refused before reading, and the streamed count is checked again since the header can be absent or false. The first five bytes must be `%PDF-` or the answer is 415. The name is cut to its last path part and cleaned by `SAFE`, inside a fresh `mkdtemp` folder, so `..%2F..%2Fetc%2Fpasswd` becomes `passwd.pdf` there. `identify_file` runs in the thread pool through the path route's `_run`, so error mapping is shared; the file and folder are removed in `finally`. Dropping the same PDF twice no longer adds a second row: `identify._already` checks the matched item's attachments by sha256 before `_attach`, returns the existing row (with `path`) as `attached`, and the message says nothing was changed. It runs before any store, so `move` leaves the source file in place. Path route, upload route and CLI all go through `identify_file`, so they agree; the CLI was checked twice against the same data.

## app/routers/window.py, app/services/window_rows.py {#app-window-row-position}

New in v0.8.0 (2026-11-27). `GET /api/library/rows/{id}/position` takes the same `scope`, `id`, `q`, `sort` and `desc` as `GET /api/library/rows` and returns `{index, total}`. The index is `ROW_NUMBER() OVER (ORDER BY ...) - 1` built from the same `SORTS` expression, direction and `i.id` tie-break, under the same `_where`, so it can never disagree with the rows route. It is `-1` when the item exists but is outside the scope or filter (a trashed item is always `-1`), and the route answers 404 when no item has that id. Checked against `list_rows` on 2,002 items: year descending at offsets 700 to 702 and title with `q=river` at offsets 100 and 101 all matched.

## app/routers/window.py, app/services/window_rows.py {#app-window-position-trashed}

New in v0.9.0 (2026-11-27). `include_trashed=true` on the position route replaces the first `_where` clause (`i.trashed_at IS NULL`) with `(i.trashed_at IS NULL OR i.id = ?)` for the ranking only, so a just-trashed item is ranked among the live rows under the same `SORTS` order and `i.id` tie-break, and `total` still counts live rows. The answer then carries `include_trashed: true` so a window can tell an engine that ignored the flag. A purged item has no row and answers 404 `no item {id}`; Starlette's missing-route 404 says `Not Found`, which is how the window tells them apart.

## app/store/items.py {#app-items-title-required}

New in v0.9.0 (2026-11-27). `create` refuses a title that is empty or only white space with `Invalid("A title is required.")` (HTTP 422 through the routers, a line on stderr in the CLI) when no `batch_id` is given, which is every interactive path (`POST /api/library/items`, `item add`, the MCP add tool); `update` refuses it only when the item holds a non-blank title, so an old title-less item can still be edited in other fields. The model has no type that exempts a title (`title` is TEXT for ALL types in `record/fields.py`), so the rule covers every type, as the window already did. Import, lookup and identify pass a `batch_id` and keep their old behaviour: a BibTeX, RIS and CSL JSON entry with no title still imports with an empty title (checked: 2 of 2, 2 of 2 and 1 of 1 added, 0 failed). The twelve style regression cases pass.

## app/services/transfer.py, app/routers/transfer.py, app/cli_transfer.py, app/mcp/tools.py {#app-import-keywords-as-tags}

New in v0.10.0 (2026-11-27). `keywords_as_tags` (off by default) tags each item the import adds, inside that record's savepoint, through `tags.add`. `split_keywords` is the one splitter: commas, semicolons and newlines, white space collapsed, empties dropped, first spelling kept per `casefold`. The mappers already join (bibtex `", "`, RIS `KW` lines `", "`, ISBN `"; "`), so a keyword that itself holds a comma (an RIS `KW` of "Smith, J.") is split in two; that is the price of one splitter. `tags.name` is `UNIQUE COLLATE NOCASE` with no length limit, so `SELECT name FROM tags WHERE name = ?` already finds a case variant and nothing is ever cut (a 319-character keyword became a tag). Skipped duplicates are not tagged: skip means the existing item is not touched; `tags from-keywords` covers them. `tags_reused` counts distinct pre-existing tags applied. `tags from-keywords` is a new `tags` group in `cli_transfer.py` because the `tag` group lives in `cli.py`; its route is `POST /api/library/tags/from-keywords`. The window-key route in `routers/cite_write.py` (service import) does not take the option. Checked on a fresh data folder with 200 generated BibTeX entries (mixed case, repeats, both separators, one empty, one long): off 0 tags; on 49 created, 199 items tagged, 651 links, equal to a direct count; from-keywords dry run listed the same 49 tags and per-tag counts and changed nothing, the real run gave the same tag table as the on-import; RIS and CSL JSON exports of it imported with the option gave 49, 199 and 651 again; a second import with `--duplicates add` gave 0 created, 49 reused.

## app/services/titles.py, app/routers/titles.py, app/cli.py {#app-titles}

New in v0.10.0 (2026-11-27). "Untitled" is a live item whose `title`, trimmed of space, tab, CR and LF in SQL, is empty. Suggestions read only the item, its attachments and notes, never the network; order is short title, abstract first sentence, cleaned file name, event, series or book title differing from the container, container plus year, note first sentence, family plus year plus type, publisher plus type (no creator only), citation key. Near-duplicates compare `casefold` with every non-word character removed. A citation key equal to family plus year, or a placeholder such as `empty1`, `doi2017`, `filed2022`, `zz`, is dropped. Suggestions are cut at 90 characters on a word boundary. `title-lookup` resolves the first identifier in DOI, ISBN, arXiv, PMID order outside the library lock, so a slow service does not block the library; `NetworkOff` and `NetworkError` are `Invalid`, so they come back as 422 with the reason. `items.update` still accepts an empty title when the held title is empty, so `titles set` refuses an empty title itself and the window checks before it sends. The BibTeX importer does not map `eprint`/`archiveprefix` to an arXiv id, so an arXiv entry imported from BibTeX gets no Look it up. Checked with 12 untitled BibTeX entries on a fresh data folder: 0 to 4 suggestions each, 10 of 12 with at least one, the two with none hold only a year or nothing. The twelve style regression cases pass.

## app/services/opener.py {#app-open-in-formpdf}

Opening a stored PDF attachment now hands it to FormPDF by launching the install with the file path as its argument, an argv list and never a shell string. FormPDF 0.61 supports exactly this: its desktop shell reads `.pdf` paths from its command line (`src-tauri/src/main.rs` `from_args`), forwards the arguments of a second launch to the running window through the single-instance plugin, and on macOS receives them from `open -a` as `RunEvent::Opened`. Its HTTP `open-path` route is not used: `WindowKeyGuard` refuses every write without the window key, which is why FormTxt's hand-off to port 8198 gets a 403. The launch waits two seconds; an exit with a non-zero code, or a launch that fails, falls back to the system viewer and says why in `formpdf.reason`. Only copied or moved PDFs go: a linked file lives outside the library and a non-PDF is not something FormPDF opens, so both use the system viewer with a reason. `opened_with` is now `formpdf` or `system`. Run with stand-in scripts for FormPDF (one logging its argument, one exiting 3): the PDF reached the logging script as the stored path, the other cases fell back with the right reason. Not run: a real FormPDF, macOS `open -a`, Windows.

## app/routers/pair.py, app/routers/service.py, app/routers/cite_read.py, app/routers/cite_write.py, app/service/ {#app-cite-service-real-run}

Run in v0.12.0 work (2026-11-27), no code changed. A stand-in Python client asked to pair with scope `write`, a click on Approve in the Connections view in headless Chrome approved it, the client collected the token and ran search, get, cite (apa), bibliography (ieee), add and import against a 2,000-item library: 200, 200, 200, 200, 201, 201. Before approval every call was 403 (`none was sent` without a token, `not known` with a made-up one); after Remove access, 403 `was revoked`. Writes by a revoked token are refused in `auth.check` before `_write`, so they are not in `service-log.jsonl`; that matches the rule that a refusal without a valid holder is not logged. An unknown route under `/api/cite/v1` answers Starlette's 404 `Not Found` to GET and 405 to POST; the 405 is a route outside this slice matching the path for GET only. FormCite answers no JSON-RPC codes; -32001 and -32601 belong to the host that wraps these calls. One data folder was shared across the two runs, so the first click on Remove access in the first run hit the older token row; the revoke result above is from a second run aimed at the live token's row by `data-key`.

## app/core/look_store.py, app/routers/look.py, app/main.py {#app-window-look}

New in v0.13.9 (2026-11-27). The window look (mode, dark theme, light theme, accent, title field) lives in `window-look.json` in the data folder, written the same way as `network.json` in `app/net/switches.py`: a temp file in the same folder, `fsync`, `os.replace`, under a lock. Every value is checked against a fixed list (themes match `frontend/index.html` and `ui/themes.ts`; accent is `#rrggbb` lowercased or empty for the default), and anything else is dropped, so the file can never feed a bad value into the page. `state()` adds `saved`, true once the file exists. `GET` and `PUT /api/window/look` both depend on `window_only`. The router is included from `main.py` because `routers/registry.py` belongs to the orchestrator; moving it into the registry is a one-line change there. `main.py` now answers `GET /` and `GET /index.html` itself, before the static mount, with `Cache-Control: no-store`: when the look is saved it adds `data-fc-...` attributes to the first `<html>` tag, each value passed through `html.escape(quote=True)`. No page script is added and the engine sends no Content-Security-Policy header, so nothing about that changes. Checked across ports 8812 and 8822 on one data folder; the numbers are in the frontend entry `src-look-in-engine`.

## app/routers/pair.py, app/routers/service.py, app/routers/cite_read.py, app/service/writelog.py {#app-cite-service-formext-run}

Run in v0.14.0 work (2026-11-27), no code changed. form.ext 0.12.0 (`affacd2`) host bridge and Python `FamilyService` with its hello example, against the engine on 8911 with 2,001 items: pair as `formext` scope `write`, Approve in Connections, `GET /search?q=learning&limit=3` 200, one hit. The service log is writes only (`writelog`), so a read through a token leaves no line in `service-log`; proof of a read is the engine's access log and the token's `last_used_at`. form.ext maps a revoked token's 403 to -32004 and a denied pairing to -32003; -32001 is only the host's own permission. `FamilyService` takes the port as an argument and does not read `engine.json` itself; the host passes it in. A window toast "form.ext asks to use your library. Open Connections to answer." was still on screen after the request was approved (`/tmp/R1/shots/fc-connections-approved.png`).

## app/core/config.py, app/core/data_folder.py, app/routers/registry.py {#app-data-folder-copy-and-api-404}

New in v0.14.0 (2026-11-27). Cause of the shared copies: `store/libraries.py` writes each library's `root` as a full path, so `cp -a A B` left B's `libraries.json` naming `A/Library`. `data_dir()` now runs `data_folder.settle` once per process per resolved folder, before anything reads `libraries.json`, in the engine and in the CLI alike. `settle` keeps an entry inside the folder, keeps a relative entry untouched, and rewrites an absolute entry outside it to `folder / basename` when that holds `library.sqlite` and the old place is missing or sits in a folder that holds its own `libraries.json`; anything else is a library placed elsewhere and keeps its path. The write is temp file, `fsync`, `os.replace`, as `store/libraries.py` does. The stored value is still absolute because `Library.__post_init__` resolves a relative root against the working folder; storing `Library` relative needs that file changed, which belongs to another slice. Checked on 2,000 items: copy then edit through the copy left the original's title as it was, and the reverse; `mv` to a new name listed 2000 of 2000; an old-format copy written before the fix opened its own library and was rewritten once; a library at `/tmp/R2/ext/Thesis` kept its path through a copy. `registry.mount` now ends with `/api/{rest:path}` for every method raising 404 `Not Found`, after every group, the MCP route and the look routes, so StaticFiles at `/` no longer answers 405 to a POST on an unknown api path. The look router is included here as well as in `main.py`; the first match wins, and the openapi path table hashes the same before and after (90 paths, 112 operations).

## app/services/terminal.py, app/services/agent_programs.py, app/routers/dock.py, app/routers/registry.py {#app-agent-dock}

New in v0.15.0 (2026-12-01 13:40 EST, agent `cite-dock`). The engine side of the family's agent dock, module 2.2.1 (`frontend/src/dock/CONTRACT.md`), rewritten from FormVis 2.9.0's `services/terminal.py`, `services/agent_programs.py`, `services/claude_code.py` and `routers/terminal.py`. One registration line in `routers/registry.py`: `register("dock", __import__("app.routers.dock", fromlist=["mounted"]).mounted)`, so every route sits under `/api` before the `/api/{rest:path}` 404.

Who may call (clauses 1, 2). Every HTTP route depends on `window_only` from `routers/service.py`, reads included: `WindowKeyGuard` lets GET through without the key, and the terminal list must answer only the window. A service token is never accepted here. `LocalGuard` already covers `websocket` scopes (loopback `Host`, own or listed `Origin`, close 4403), and uvicorn binds 127.0.0.1. The stream cannot carry the window key header, so `POST /api/terminal/ticket` (window key) returns a ticket that `?ticket=` spends once within 60 s; a wrong or spent ticket is closed before accept (HTTP 403 to the client).

Routes: `GET|POST /api/terminal`, `POST /api/terminal/claude`, `POST /api/terminal/agent` (`codex`, `cursor`, `antigravity`), `POST /api/terminal/{id}/restart`, `DELETE /api/terminal/{id}` (repeatable), `WS /api/terminal/{id}/stream`, `GET /api/agent/status`, `GET /api/mcp/bridge/questions`, `POST /api/mcp/bridge/result`. A missing program answers 409 with the install line, which the adapter maps to `notInstalled`. Frames as FormVis: output as text, `{"type":"exit"}` as a binary frame, input and resize as JSON text; scrollback (256 KiB) replayed on every attach, an exit frame at once for an ended program; a reader that falls 4,000 chunks behind loses output, the PTY never blocks. The event loop is bound from the ticket route and the stream, since `main.py`'s lifespan is not this slice's.

Agent programs (clauses 10, 11). Found with `shutil.which` on PATH plus the usual home and system bin folders, so a desktop launch with a short PATH still finds them; `--version` is cached by the binary's mtime and the whole answer for 30 s; Claude Code's `signedIn` comes from `claude auth status` (`loggedIn`), null when unreadable, and is null for the others. Each agent tab gets a fresh write-scope service token, issued through `service/store.py` with host `FormCite dock`, in `FORMCITE_MCP_TOKEN` beside `FORMCITE_MCP_URL`; Claude Code gets `--mcp-config` naming `Authorization: Bearer ${FORMCITE_MCP_TOKEN}`, so the token is never on a command line; Antigravity's `formcite_tab` entry goes into `<data>/agent-tabs/antigravity/.agents/mcp_config.json`, mode 0600, other entries kept, removed on close. The token is revoked when its tab closes. `formcite_engine.py` ends on SIGTERM with `os._exit`, so `atexit` does not run there; tokens of tabs alive at that moment are revoked by a sweep on the next status or tab open (checked: one left unrevoked by SIGTERM, revoked by the next `GET /api/agent/status`). The shell's environment drops `FORMCITE_LAUNCH_CODE` and any inherited `FORMCITE_MCP_TOKEN`. Revoked tab tokens stay listed under Connections, as every revoked token does; `store.py` has no delete.

The consent bridge answers no questions (clause 15). FormCite's approval of outside agents is a pairing: the agent asks once, the person approves it under Connections with a read or write scope, and the agent collects a standing service token. That is the clause's first kind, a credential given on the app's own page, so the adapter gives neither `consent` nor `storedChoice`. Mapping pairing requests onto the dock's dialog does not fit cleanly: there is no per-call wait for `once` to answer, `always` would have to mint a token without the scope choice Connections offers, and the Connections view with its asks toast already answers each request, so a second surface would race it. `GET /api/mcp/bridge/questions` returns `{"questions": [], "asks": false, "detail": ...}` and `POST /api/mcp/bridge/result` answers 409 with the same sentence.

Run (13:30 to 13:40 EST): venv in `/tmp/cite-dock-venv` from `requirements.txt` (Python 3.12.3, ptyprocess 0.7.0), engine `formcite_engine.py 8391` on a data folder in `/tmp`, script `/tmp/cite-dock-check/ws_check.py`. Without the key: list 403, open 403. With it: shell opened; bad ticket refused; over the stream `echo dock-$((40+2)); stty size` after a resize to 90 by 20 printed `dock-42` and `20 90`; `exit` gave the exit frame; a reattach replayed 252 characters then the exit frame; a spent ticket refused; restart kept the id; close twice 200; a foreign `Origin` on the stream refused. Agent status found Claude Code 2.1.333 (`signedIn` false) and gave install lines for the other three; a Claude Code tab opened and its token was revoked on close. Not run: Windows (pywinpty), macOS, the frozen engine, Codex, Cursor or Antigravity tabs (none installed here).

## app/core/look_store.py, app/routers/look.py {#app-window-look-shell}

New in v0.15.0 (2026-12-01 EST, agent `cite-home`). The window look gains three choices so they survive the per-launch port like the theme does: `home` (`launch` or `off`, default `launch`), `menus` (`bar` or `window`, default `bar`) and `dock` (`shown` or `hidden`, default `hidden`), each checked against `CHOICES` and accepted by `LookPatch`. `main.py` already writes every `DEFAULTS` key onto the served `html` as `data-fc-*`; single-word names keep that working, since it replaces only the first underscore. Removed line, quoted: `DEFAULTS: dict[str, str] = {"mode": "system", "dark": "default", "light": "default", "accent": "", "title_field": "fixed"}`. Checked: a run that set them wrote `window-look.json` with all eight keys, and after an engine restart the served page carried `data-fc-home="off" data-fc-dock="shown" data-fc-menus="bar"`.

## demos/, templates/ {#demos-and-templates}

New in v0.15.0 (2026-12-01 EST, agent `cite-home`). No engine feature was added. A demo or starter is a library folder (`library.sqlite`), which FormCite already opens: copy it into the data folder under a name and run `library new NAME`. `libraries.create` only makes the `files/` folder, so it adopts the copied database as it is. Import alone cannot carry collections or notes (an import makes items and, with `--keywords-as-tags`, tags), so each demo also ships its `references.bib` for importing only the references.

`demos/make_demos.py` writes everything from fixed seeds through the engine's own code. It points `FORMCITE_DATA_DIR` at a temporary folder and calls `transfer.import_file(..., keywords_as_tags=True)`, then `collections.create` and `add_items`, `notes.create` and `tags.ensure` (for the starters' tags, which have no items). It then checkpoints the WAL, sets `journal_mode=DELETE`, runs VACUUM and copies only `library.sqlite`. References are invented, with no DOI. The history demo adds 15 public-domain classics cited by first edition (Herodotus, Thucydides, Tacitus, Bede, Froissart, Machiavelli, Gibbon, Carlyle, Prescott, Macaulay, Tocqueville, Motley, Burckhardt in its 1878 English edition, Seeley, Parkman). Counts: urban-heat 260 items, 9 collections, 14 tags, 30 notes; history-reading 215, 10, 11, 30; lab-methods 240, 9, 12, 30.

Templates: 40 independent styles from citation-style-language/styles `master` at 38e17c7 (2026-12-01), unmodified (CC BY-SA 3.0, `templates/CREDITS.md`), and FormCite's own `formcite-plain-author-date.csl`, copied from `app/style/regression/custom/`. 41 candidates were fetched, and `bibtex.csl` was dropped because it writes BibTeX rather than a citation style. Ten starters: thesis, grant, course, systematic-review, journal-article, book-project, lab-group, conference-talk, teaching-portfolio and policy-brief. `templates/index.json` lists all 51.

Checked: each demo copied into a fresh data folder, registered with `library new` and listed with the CLI (260, 215 and 240 items). In the built window under 4x CPU throttling, switching to each in Preferences showed its item count, its own collections and tags in Items. Every style rendered the 20 regression references (bibliography complete, citations non-empty) through `render_with_style` and formatted three demo items through `./formcite cli format --style-file` (41 of 41). Every starter opened with its collection and tag counts as listed in its about.json. The style engine came from the 0.14.0 abi3 wheel C1 built (`formcite_style`, Hayagriva 0.10.1).

## app/lookup/arxiv.py, app/lookup/arxiv_oai.py · arXiv lookups fall back to arXiv's OAI-PMH service {#app-arxiv-oai}

New in v0.15.1 (2026-12-01, EST). The owner's Recent calls showed every arXiv call failing with "arxiv answered with status ..." for `export.arxiv.org/api/query?id_list=2402.06196&max_results=1`. The request itself is right: https, `id_list`, the documented query API, FormCite's descriptive User-Agent, redirects followed only to https hosts FormCite declares. Tested from this machine on 2026-12-01: `https://export.arxiv.org/api/query?...` answered 403 Forbidden (Fastly, HTML body) to every variation tried: FormCite's User-Agent with and without a mailto, a browser User-Agent, curl's default, Python-urllib, HTTP/1.1, no gzip, `Accept: application/atom+xml`. `http://` answers 301 to the same https address, and `https://arxiv.org/api/query` 302s to the http export address, so neither is a way round. The rest of arXiv answered 200 from the same address (`arxiv.org/abs/2402.06196`, `export.arxiv.org/`, `oaipmh.arxiv.org/oai`), so it is the query API that refuses, not the network. arXiv's API group (May 2026) says the query API is under very high load, rate limits are being held where they are, 429 blocks expire on their own, and a replacement platform with keys is planned. So any one address may get 403, 429 or 503 there for a while, which is what the owner saw.

`fetch` still asks the query API first (it carries affiliations and the first-version date). When that call ends in a `NetworkError` (any non-404 status, a timeout, an unreachable host), it asks arXiv's OAI-PMH service for the same record: `GetRecord`, `identifier=oai:arXiv.org:<id without version>`, `metadataPrefix=arXiv`. That is a second registered service, `arxiv-oai` on `oaipmh.arxiv.org`, so it has its own switch, its own 3 s pace and its own rows in Recent calls. A `NetworkOff` from `arxiv` (the service switched off) does not fall back: turning arXiv off keeps arXiv off. If the OAI service is switched off the first error stands; if it also fails, both messages are given. `arxiv_oai.parse` reads the OAI answer with the same guards as the Atom parser (2 MB, no DOCTYPE or entities), maps `idDoesNotExist` to not found, checks that the record's id matches the one asked for, and fills the same entry shape `arxiv_map.to_csl` already takes: title, abstract, authors as forenames plus keyname, categories (first is taken as primary), journal-ref, comments, doi. OAI's `created` can be a later version's date (2402.06196 says 2025-03-23 for a February 2024 paper), so the issued date is `created` only when it falls in the year and month the identifier carries, and otherwise the first of that month. Checked live: 2402.06196, hep-th/9901001 and 0704.0001v2 all came back with title, authors, date and categories through the OAI service after the query API's 403, and Recent calls listed the 403 and the 200.

Before, quoted from `fetch`: `answer = parse(net.fetch_text(SERVICE, QUERY_URL, params={"id_list": identifier, "max_results": "1"}))`, `errors = [e for e in answer["entries"] if e["error"]]`, `if errors:`, `message = errors[0]["summary"] or "no message"`, `raise Invalid(f"arXiv refused the identifier {identifier}: {message}.")`, `record = normalize(to_csl(_pick(answer["entries"], identifier), identifier))`; and `SERVICES = (SERVICE,)`.

## app/lookup/guess.py · old-style arXiv ids and a kind word followed by a space {#app-guess-forms}

New in v0.15.1 (2026-12-01, EST). Checked every form the owner listed against `guess`: `arXiv:2402.06196`, `arxiv:2402.06196v2`, `2402.06196`, `https://arxiv.org/abs/2402.06196`, `https://arxiv.org/pdf/2402.06196v1` (and `.pdf`), `doi:10.x/...`, `https://doi.org/10.x/...`, hyphenated ISBNs and `PMID: 123` were already detected. Two were not: a bare old-style id (`hep-th/9901001` answered "cannot tell what kind of identifier") and a kind word followed by a space instead of a colon (`arXiv 2402.06196`, `DOI 10.1038/...`). `guess` now also tries `ARXIV_OLD` (the pattern `_clean` already used) after the URL and new-style checks, and `PREFIX` takes a space as well as `:` or `=` after the kind word. `ISBN-13: ...` still goes through `ISBN_SHAPE`, since `PREFIX` needs the bare word. Before: `PREFIX = re.compile(r"^\s*(doi|arxiv|isbn|pmid|pubmed)\s*[=:]\s*(.+?)\s*$", re.IGNORECASE)` and `if ARXIV_URL.match(raw) or ARXIV_NEW.match(raw):`.

## app/services/fulltext.py, app/net/fetch.py, app/lookup/arxiv.py, app/services/lookup.py, app/routers/library.py · the paper itself, attached {#app-fulltext-pdf}

New in v0.15.2 (2026-12-01, EST). The owner added arXiv 2402.06196 and had no way to read the paper. Adding an arXiv item now also attaches its open-access PDF from `https://arxiv.org/pdf/<id>`. It is fetched through `net` like every other call, so it needs lookups allowed and the `arxiv` service on (`net.check(arxiv.SERVICE)`), and it is its own registered service, `arxiv-pdf` on `arxiv.org`, with its own switch, 3 s pace and a row in Recent calls. `fetch.py` gains `fetch_bytes(service, url, limit=...)`; `_read`, `_once`, `_call` and `_request` take a `limit` (default the old 5 MB) and `_read` now refuses early on a `Content-Length` over it. The PDF limit is 100 MB, the same as `routers/upload.py` `MAX_BYTES` for a dropped PDF. The body must start with `%PDF-`. It is written to a temporary file and stored with `library.attachment_add(..., "copy", "arXiv-<id>.pdf")`, the existing content-addressed store, and the temporary file is removed. An item that already has a PDF attachment is left as it is.

`lookup.add` calls `fulltext.try_fetch_pdf` after the item's transaction and session are closed (the library session lock is not re-entrant), only for `source.kind == "arxiv"`, and returns its result as `pdf`: `{"attached": true, "attachment": ...}` or `{"attached": false, "error": "..."}`. A failure never undoes the add. New routes: `GET /api/library/items/{id}/fulltext` (`arxiv_id`, `arxiv_url`, `pdf_attachment_id`, `can_fetch_pdf`) and `POST /api/library/items/{id}/fulltext/pdf` (the window key guard covers the POST). The arXiv id comes from the record's `number` (`arXiv:...`), an arxiv.org abs or pdf URL, or a `10.48550/arXiv.*` DOI, read with `arxiv_id.clean`.

Not done: an open-access PDF from Crossref for other DOIs. Crossref's `link` entries point at publisher hosts (for example `dx.plos.org` with `intended-application: similarity-checking` for 10.1371/journal.pone.0000308), and FormCite only calls hosts a registered service declares, so following them would mean declaring arbitrary publisher hosts; that is not simple, so it was left out. Checked live: adding 2402.06196 attached `arXiv-2402.06196.pdf` (4,882,035 bytes) in about 1 s, Recent calls listed `arxiv-pdf arxiv.org /pdf/2402.06196 200`; with `arxiv-pdf` switched off, adding hep-th/9901001 still added the item and returned the switch-off message as `pdf.error`, and `fulltext/pdf` attached it once switched back on.

`services/opener.py` `open_arxiv(item_id)` and `routers/window.py` `POST /api/library/items/{id}/open-arxiv` (behind `window_only`, like opening an attachment): the URL is only ever `https://arxiv.org/abs/<id>` built from the item's own arXiv id through `fulltext.links`, never a URL from the request, and it is opened with `open` on macOS, `xdg-open` on Linux and `os.startfile` on Windows.

### The engine-tests review of the PDF fetch, and what changed (v0.15.2, 2026-12-01, EST)
The engine-tests role found seven faults in 2700267 (E1 to E7 in `handoff/fc152-requests.md`). All seven are fixed:
- **E1, two attachments from a double click.** `fetch_pdf` now runs under a per-item `threading.Lock` (`_item_lock`) and checks for a PDF again inside the lock. Two threads at once gave one download and `already: [False, True]`.
- **E2, a redirect to any declared host.** `_next_url` takes `hosts`, and `fetch_to_file` passes `PDF_HOSTS` (`arxiv.org`, `export.arxiv.org`), so the PDF call can never land on Crossref, PubMed and the like.
- **E3, Recent calls named only the first URL.** `_call` collects every hop in `hops`, and `_request` records the last one.
- **E4, no content-type check.** The streaming reader requires `Content-Type: application/pdf` before reading a byte, then `%PDF-` on the file.
- **E5, gzip inflated in full before the cap.** `_read` inflates through `zlib.decompressobj(...).decompress(body, limit + 1)` and refuses on an unconsumed tail. The streaming path asks for `Accept-Encoding: identity` and refuses any other encoding.
- **E6, the whole PDF in memory.** `net.fetch_to_file` streams 1 MiB chunks into the `mkstemp` file, counts the bytes against the 100 MB cap, and `fulltext` checks the magic on the file before `attachment_add`.
- **E7, no overall time limit.** The urllib timeout is now 30 s per read, and the chunk loop also stops at a 120 s total.

`fetch_bytes` is gone. `_once` and `_call` now take a `read` callable instead of `limit`. The text and JSON paths use `_read` as before.

Checked: 2402.06196 attached through the stream (Recent calls `arxiv-pdf /pdf/2402.06196 200`), nature12373 added through the JSON path, and no `formcite-pdf-*` file was left.

**E7, re-check.** The engine-tests re-check found the deadline still checked only once per full MiB: `HTTPResponse.read(n)` waits for all n bytes, up to 30 s on each socket read. A server sending 1 byte every 0.5 s held a 3 s deadline for 12 s. The chunk loop now calls `response.read1(CHUNK)`, which returns after one socket read, so the deadline is checked each time data arrives (3.0 s in the same test). Before: `chunk = response.read(CHUNK)`.

**E10.** `read1` returns `b""` when a length-delimited body ends early, so a cut-off PDF passed. The loop now raises "the download stopped early, after N of M bytes" when a declared `Content-Length` was not reached.

**E11.** `http.client.HTTPException`, for example `IncompleteRead` from a broken chunked body, escaped `_once`. That meant a 500, no Recent calls row, and an Add that answered 500 after committing its item. `_once` now turns it into a `NetworkError`, for the text and JSON lookups as well.

**E9 (cosmetic) is left as it is:** `get_content_type()` reports `text/plain` for an answer with no type, so it is refused with that wording.

**E8, not in 0.15.2:** Crossref open-access PDFs.

Before, quoted:
- `body = gzip.decompress(body)`;
- `body = net.fetch_bytes(arxiv.PDF_SERVICE, f"{arxiv.PDF_URL}{identifier}", limit=MAX_BYTES, accept=PDF_MIME)`;
- `with os.fdopen(fd, "wb") as handle: handle.write(body)`.

## app/store/migrations/0003_changes.sql, app/store/db.py, app/store/changes.py, app/core/origin.py, app/routers/changes.py · library changes reach the open window live {#app-changes-feed}

The owner's report (2 Dec): Claude Code in the dock added 30 items, tagged them and later made a collection, and the open window showed "NOTHING IN THE APP" until a full quit and reopen. The window only ever learned about changes it made itself; nothing told it about anyone else's.

**Why triggers, not a publish call in the service layer.** Writes reach the library from four places that do not share a process: the engine (window, agent tokens, MCP over HTTP), `./formcite cli`, `./formcite mcp` on stdio, and, as the evidence shows, a direct sqlite3 write. An in-memory bus in the engine would miss three of them. SQLite triggers on every library table record each write in `changes` whatever made it, in the same transaction, so a change is recorded exactly when it commits and a rolled-back write leaves no row. New write paths (fc-agent's collection tools and routes) need nothing extra.

**Origin.** Triggers cannot see Python state, and a registered SQL function would break every connection that lacks it, including the sqlite3 shell. So the engine's `OriginStamp` middleware sets a ContextVar (`window` when the request carries a valid window key, `agent` otherwise), and `db.tx()` writes it into the one-row `change_origin` table right after `BEGIN IMMEDIATE` and clears it before `COMMIT`. The value is only ever visible inside that transaction, and SQLite allows one writer at a time, so no other writer can pick it up. Writes from another process, or from a thread that did not copy the context (`services/lookup_jobs.py`), carry no origin. FastAPI runs sync routes with `anyio.to_thread.run_sync`, which copies the context; checked: a window POST is stamped `window`, a bearer-token POST `agent`, a CLI write NULL.

**The stream.** Server-sent events over a plain GET, so the window sends its key in the header as on every other call; a GET passes `WindowKeyGuard`, so the route checks the key itself (`window_only`). Each stream holds its own connection and polls `PRAGMA data_version` every 250 ms, which changes only when another connection commits, so an idle library costs one pragma per tick. New rows go out as one message per tick, with the window's own rows dropped and only the sequence moved on, so the window never applies its own change twice. More than 1000 waiting rows, a cursor past the end (a restored backup), or one older than the 5000 rows kept, answers `stale`, and the window reads every pane again once.

**Why a stream lasts 30 seconds, and the exit check.** uvicorn waits for open responses on shutdown, and an endless stream kept `./formcite serve` alive after Ctrl+C until the stream ended: 29.8 s measured. The stream ends after 30 s and the window reconnects from its last sequence, which also exercises catch-up all the time. It also ends as soon as uvicorn's `should_exit` is set, read from the SIGINT handler uvicorn installs (`signal.getsignal(SIGINT).__self__`), so shutdown with the window open took 0.28 s. If uvicorn ever changes that handler, the 30 s cap still bounds the wait. The frozen sidecar exits on SIGTERM with `os._exit`, so the desktop app was never affected.

**Retention.** `changes_prune` runs on every 500th row and keeps 5000, enough for a large import between two reconnects; a window further behind does one full re-read instead of replaying.

## app/mcp/tools.py, app/mcp/compact.py, app/services/lookup_jobs.py, app/net/pace.py, app/net/fetch.py, app/core/window_key.py, app/routers/mcp_http.py · agents can make collections, lookups are polite, answers are small {#app-agent-collections-lookups}

New in v0.16.0 (2026-12-02 EST, agent `fc-agent`). Evidence: the owner's Claude Code session in the 0.15.2 dock (`handoff/fc016-evidence/`), asked to collect arXiv papers into a new collection `llm-research`.

**What failed, from the log.** (1) No MCP tool made a collection or filed an item. (2) `POST /api/library/collections` with the dock's write token answered `{"detail":"Only the FormCite window can do this"}`: `WindowKeyGuard` lets a token through only on `/api/cite/v1/` and `/mcp`. (3) About 20 parallel `lookup_preview` calls: the first 10 answered 3 s apart, every other one answered "The call took longer than 30 seconds and was given up" at the same moment, 02:22:51. That sentence is FormCite's own (`mcp/http.py` `too_slow`), not the client's. The arXiv pace (3 s, a lock held while sleeping) serialised them, and `asyncio.to_thread` ran them on the default pool, so the 30 s counted queue time too. `asyncio.wait_for` does not stop a thread, so a timed-out `add_by_identifier` (2407.01489) went on and committed its item at 02:23:33; the retry at 02:24:07 answered `duplicate_of 34ulcfghzi`. So it was not half-done, but the agent could not know. (4) `add_by_identifier` answered up to 70,901 characters and `list_items` with `limit: 5` 92,219. The limit was honoured (the store clamps and pages, and the saved result's schema shows `limit`); the size is the item shape: `csl` with every author and the abstract, `creators` with every author again, the abstract a second time, and the whole JSON repeated as a text block beside `structuredContent`. DeepSeek-V3 and DeepSeek-R1 have about 200 authors each. Measured here: DeepSeek-V3 whole is 60,421 characters as one `get_item` answer, compact 774. (5) `window_commands` answered `[]`: no bridge existed; fc-parity built it, see their section.

**Which collection routes a token may use, and why.** The design rule in `cite_write.py` is that a write token may make ordinary library writes (add, import, tag) and that "no delete, trash or file attach is offered to a token". Making, renaming, moving and filling or emptying a collection are the same kind of write as tagging and lose nothing, so `AGENT_WRITES` in `core/window_key.py` admits exactly `POST /collections`, `PATCH /collections/{id}`, `POST` and `DELETE /collections/{id}/items` under `/api/library` with a write-scope bearer token, checked by `auth.check(token, "write")`, and records each in the service log with `ok` or `refused` from the response status (the guard wraps `send` to read it). `DELETE /collections/{id}` stays window-only over HTTP. The id pattern is `[A-Za-z0-9_-]+`, so no dot-segment path can match. A read token or none on those routes gets the old sentence plus the token's reason. Every other path keeps the old rule.

**delete_collection.** FormCite's consent for agents is the pairing scope (`dock.py` clause 15: the dock gives no per-call consent), and the cite service gives tokens no delete. The MCP tool is the one way an agent deletes a collection: `destructiveHint: true` (`_describe` now reads `destructive` from the tool, which fc-parity's tools use too), so Claude Code and other clients ask the person; `confirm` must equal the collection's exact name; a collection with sub-collections is refused because the store's `ON DELETE CASCADE` would take them too; items are never touched. `create_collection` answers the existing collection when one with the same name sits under the same parent, so a retried call makes nothing new. Collections are named by id or exact name (case-folded); two with the same name answer an error listing their ids.

**The lookup queue.** `services/lookup_jobs.py`: one worker thread for records, one for arXiv PDFs, a job of 1 to 50 identifiers. The record worker first guesses each identifier and asks arXiv for all of the job's arXiv ids in one `id_list` query (`arxiv.fetch_many`, chunks of 50; one id arXiv rejects spoils the whole query, so a failed batch just falls back to one call per id); results go into the one-hour cache in `lookup.resolve` (500 records, keyed by kind and cleaned value), then each identifier runs `lookup.add(..., fetch_pdf=False)`. PDFs wait on the second worker so ten queued records are not held behind ten downloads. `lookup.add` now does the duplicate check and the create under `_ADDING`, so the window's Add, the cite service and the queue can race and still make one item. Unfinished jobs with the same identifiers, `on_duplicate` (0.20.2), collection and tags are joined, not repeated. Jobs live in memory and are forgotten at restart, oldest finished first past 200; a lost job only loses its status, never an item.

**Answering inside 30 s.** `/mcp` now runs calls on its own 64-thread pool, and the limit counts from arrival. The arrival time goes into the call through a `ContextVar` (`run_in_executor` does not copy context, so the router runs `context.run`), and `http.budget` lets a tool wait at most until 22 s after arrival. Measured with 14 parallel `add_by_identifier` calls against live arXiv: answers between 1.1 s and 22.5 s, none timed out; the unfinished ones answered "Not finished yet" with a `job_id` and completed in the background. Over stdio there is no budget and `wait_seconds` (default 20) applies.

**Pacing and retries.** A service may name a `group`; `pace.wait_turn` keys on it. arXiv's three services share `arxiv.org`, so the OAI fallback and PDF downloads no longer run on clocks of their own beside the API. A 429 or 503 is retried twice; `_from_status` keeps `Retry-After` (whole seconds only; an HTTP date falls back to 4 s then 8 s), capped at 20 s, set with `pace.hold` so the whole group waits. Crossref, DataCite, doi.org, Open Library and PubMed keep their own 1 s (PubMed its own) intervals and get the same retry.

**Compact items.** `mcp/compact.py`: id, title, year, the first three family names and "and N more", the count, identifiers (DOI, arXiv from `number` or the URL, ISBN, PMID, URL), tags, collections (list results get them with one `collections.for_item` per item under the same session) and attachment count. `fields` names extra keys, `full: true` the stored item. The text block stays one line per item. The JSON is still sent twice (text block and `structuredContent`) as the 2025-11-25 tools page asks for backwards compatibility; compact items keep both small.

**Checked** (scratch data folders `/tmp/fc016-agent-data` and `/tmp/fc016-agent-e2e`, engine on 8397, HTTP MCP with a `FormCite dock` write token, live arXiv through the proxy): `create_collection agentic-code`; one `add_by_identifiers` of 2502.12115, 2501.12948, 2502.18449, 2409.02977, 2409.09030 answered in 0.7 s after one `id_list` request, 5,484 characters; `add_to_collection` of the five ids; `list_items` on the collection, 5 items in 4,685 characters (DeepSeek-R1 among them); PDFs attached in the background, 3 s apart. A repeat `add_by_identifier` answered `existing` with the same id. Over HTTP with the write token: create, rename, add and remove on `/api/library/collections` 200/201 and four `ok` rows in the service log; delete collection and trash item 403; the read token and no token 403 with their reasons; `create_collection` over MCP with the read token refused as read-only. `delete_collection` with a wrong `confirm` refused, with the name done. Not run: the style regression set (the style engine module is not built in this environment).

## app/mcp/tools_parity.py, app/services/window_bridge.py, app/routers/window_bridge.py · an agent can do what a person can {#app-agent-parity}

New in v0.16.0 (2026-12-02 EST, agent `fc-parity`). The owner's rule: Claude Code and the other agents must be able to do everything a person does in FormCite. In 0.15.2 an agent had 14 MCP tools and the cite service's four write routes; every other library change and every window action was the window key's alone. The before and after table is in the hand-off `fc16-fc-parity.md`.

**Headless tools in their own module.** `tools_parity.py` holds 44 tools so `tools.py` gains two lines and keeps fc-agent's collection and lookup work apart. Each tool calls the same service function the window's route calls, so the two cannot drift, and answers one line per row with ids plus a small dict, never a whole stored item; `export_references` refuses past 200,000 characters and asks for narrower ids, a collection or a tag.

**Consent.** FormCite's consent for agents is the token scope (or `--allow-write` on stdio); the dock asks no per-call question (`dock.py`, contract clause 15). So nothing here weakens a scope: every tool that changes anything needs write, and a permanent delete carries `destructive`, which `_describe` turns into `destructiveHint: true`, so a client such as Claude Code asks the person before the call. `delete_items_forever` and `empty_trash` also need `confirm: true`, because nothing brings their files back. Trashing is not destructive: `restore_items` undoes it. `network_status` is read-only on purpose: the network switches are the person's own limit on what leaves the computer, and an agent turning them back on would undo it.

**Why a bridge and not more routes.** Window actions (select, scroll to, open the reader at a page, Preferences, appearance) live in the window, not the engine, so the engine cannot do them; it can only ask the window. The window long-polls (`GET /api/window/commands/next?wait=20`), which needs no new socket kind, works through the vite proxy and the desktop shell alike, and survives an engine restart with a back-off. The catalogue and the queue are in memory: a run is meaningless after the window that would run it is gone. A run that is not picked up in 60 s is marked expired, and `window_open()` is false when the window has not polled for 45 s (twice the poll plus slack). Each page polls with a random session id (fc-verify V3, 9c4fcf9). The engine never learns that a reloaded page's long-poll lost its client, so that thread would take the next run and deliver it to nobody. Instead, a new session's first poll supersedes the old session: the old poll returns no run, and runs the old session took but never answered go back to the front of the queue. A `sent` run still unanswered after 30 s expires with a sentence telling the agent to run it again. Requeueing can, in a rare race, run a command twice if the old page answered at the very moment it reloaded. Commands are idempotent window steps (views, selection, scope), so that risk was accepted over losing the command.

**What is never offered.** `connections.*`, `engine.*`, `edit.*`, `network.*`, `service.*` and `window.close` are refused by the engine even if a window publishes them, and the window's `describeCommand` drops them too: an agent approving its own or another app's pairing would be a scope escalation, the edit commands act on the person's focused field and clipboard, and Close Window ends the dock session the agent runs in.

**Over stdio.** `./formcite mcp` runs apart from the engine, so its `window_commands` always answers that no window is connected, naming that case; the headless tools work there and the engine's change feed shows their writes. `use_library` also queues the window's own `library.use`, because the feed notices a switch only at its next library check.

**Checked** (data folder `/tmp/fcp/data2`, engine on 8391 serving a `vite build` of the working tree, HTTP MCP with a write token, headless Chromium): 65 tools listed, nine with `destructiveHint`. With the window open: `add_item` twice appeared live; `view.show`, `list.sort`, `item.select` (selected and scrolled to), `edit_item`, `add_note` and `tag_item` updated the open details pane; `list.search`, `list.scope` tag and all; `trash_items` then `view.trash` showed it in the Trash; `restore_items`; `save_search`; `export_references` BibTeX; `attach_file` of a 26-page PDF, `item.view`, `reader.page 3` answered "page 3 of 26", `reader.find font` answered "17 of 50" with the matches highlighted; `prefs.open appearance`, `appearance.mode light` then dark, `prefs.close`; `add.identifier` and `add.close`; `create_library`, `use_library` (the window showed the empty library, then 6 items after switching back); `collection.new`, `collection.add-selection`, `collection.show`. Refused as designed: `connections.approve` (kept for the person), `list.sort` with a bad key (names the allowed ones), `empty_trash` without `confirm`, `window_command_run` and `delete_note` with a read token (read-only connection). Repo engine: `GET` and `PUT /api/window/commands` without the window key answer 403. Not run: the style regression set (the style engine module is not built in this environment).

## app/routers/window.py, app/services/opener.py · the window reads a paper and opens its links {#app-reader-routes}

The in-app reader needs the bytes of a PDF attachment. `GET /api/library/attachments/{id}/file` answers them through `FileResponse`, which handles HTTP ranges, so PDF.js can read a large paper in pieces. It carries `window_only` on purpose: the other `GET` routes of the library answer any caller on this computer, but a paper's file is the person's own document, and only the window shows it. `opener.stored_pdf` reuses `stored_path` (a stored or linked file that is on disk) and refuses anything whose MIME type is not `application/pdf` and whose name does not end in `.pdf`, so the route cannot be used to read other attachments. `no-store` keeps the webview from caching a file the person may later replace, and `nosniff` keeps it a PDF.

`POST /api/library/open-url` exists because the desktop webview does not open a new window for a link with `target=_blank`, so a link clicked inside a paper would do nothing there. It opens only `http`, `https` or `mailto` addresses with a host or address after the scheme, refuses whitespace and control characters, and starts the browser the way `open_arxiv` does. It is window-only too.

**Checked** with the reader's Playwright runs (see the frontend entry `#ui-paper-reader`): the route served the 15-, 27-, 75- and 100-page papers. Without the window key it answers 403, which is what made a second browser session fail until the engine was restarted (the key is claimed once per engine).

## app/net/tls.py, app/net/fetch.py, formcite_engine.py, setup/freeze_backend · https trusts a shipped CA bundle and the system's own {#app-tls-roots}

Issue #21. The frozen engine carries the OpenSSL of the build runner (3.0.2 on Ubuntu 22.04), and its compiled-in certificate folder is `/usr/lib/ssl`. Only Debian and Ubuntu have that folder, so on NixOS, Fedora, Arch and openSUSE the engine started every https call with no trusted roots and failed with `CERTIFICATE_VERIFY_FAILED`, a DOI lookup included. The engine did not ship `certifi`, so there was no fallback.

`tls.context()` is built once (`functools.cache`) and handed to `fetch.py`'s opener through `HTTPSHandler`, so every call goes through it. It starts from `ssl.create_default_context()`, which still loads the platform's own store and honours `SSL_CERT_FILE` and `SSL_CERT_DIR`, then adds each system bundle in `SYSTEM_BUNDLES` that exists (Debian and NixOS, Fedora and RHEL in two places, openSUSE, the BSDs and macOS), then certifi's `cacert.pem`. Adding rather than replacing keeps a root a company installs in the system store trusted, and the Mozilla list is there when the system has none. A bundle that cannot be read is skipped.

A certificate that fails to verify is reported in `_once` with the host and OpenSSL's own reason. When the context holds no root at all, the message says so and names `SSL_CERT_FILE`; the engine logs the same line at start-up. There is no start-up call to doi.org: the network switches decide whether FormCite calls anything, and a check that reaches out on start would ignore them. `--selfcheck` reports `ca_bundle` and `tls_roots` instead, and fails when `cacert.pem` did not make it into the frozen engine, which stops the freeze. Both freeze scripts pass `--hidden-import certifi --collect-data certifi`.

**Checked** with `SSL_CERT_FILE` and `SSL_CERT_DIR` pointed at an empty folder: a stock context had 0 roots and failed on `https://doi.org/10.1016/j.cam.2013.04.047` with the error of the issue; through `tls.context()` (116 roots) `fetch_json("doi-org", ...)` returned the record. Not run: a frozen engine on NixOS.

## app/core/child_env.py, app/services/terminal.py, app/services/opener.py, app/core/startup.py · system programs get the user's library path {#app-child-env}

Issue #20. PyInstaller's one-file bootloader sets `LD_LIBRARY_PATH` to its unpack folder (`/tmp/_MEI...`) and keeps the user's value in `LD_LIBRARY_PATH_ORIG` (only when there was one). A child process that is not part of the bundle inherited the bundle's path and loaded the engine's own copies of shared libraries. On NixOS the dock's `/bin/sh` (bash 5.3, readline 8.3) found the bundle's older `libreadline.so.8` and stopped with `undefined symbol: rl_completion_rewrite_hook`, which also broke Claude Code's hooks inside the dock.

`child_env.for_system(base=None)` copies the environment, puts `LD_LIBRARY_PATH_ORIG` back as `LD_LIBRARY_PATH`, and in a frozen engine with no original removes the variable. Out of a frozen engine and with no `_ORIG`, nothing changes, so `./formcite` from source behaves as before. macOS one-folder engines set no `DYLD_*` variable, and Windows uses `SetDllDirectoryW`, which `open_app` already resets, so only `LD_LIBRARY_PATH` is listed.

`terminal.base_env` starts from it, which covers every dock terminal, the agent programs and `agent_programs._run`'s install checks. `opener` passes it to `xdg-open` and `open` (xdg-open is a shell script and fails the same way), and to the FormPDF hand-off. `startup.open_app` had the same rule written inline since 0.15.0; it now calls `for_system`, so the rule lives in one place.

The bundle's `libreadline` is left in: removing it from the freeze is a second guard, not the fix, and other bundled libraries (`libtinfo`, `libz`, `libssl`) would hit a system program the same way.

**Checked** with a stub `libtinfo.so.6` first on `LD_LIBRARY_PATH`, which reproduces the symbol lookup error for this computer's `/bin/bash`: 0.16.0's environment gave exit 127; with `sys.frozen` set, `base_env` gave exit 0 with the variable unset, kept `/opt/userlib` when `LD_LIBRARY_PATH_ORIG` held it, and `terminal.open_session` ran a shell to its end. Not run: a frozen engine on NixOS, and the opener launches on a desktop.

### app/core/window_key.py, app/core/agent_key.py · the window claims its key, agents get their own
- refers-to: app/core/window_key.py :: _CLAIM, announce, claim, normal, WindowKeyGuard; app/core/agent_key.py; app/routers/mcp_http.py :: _caller, _who; app/main.py :: lifespan
- kind: security
- logged: v0.17.0 · 2026-12-09

The launch code is popped from the environment at import and kept only as a digest. With no code the engine used to hand its key to the first page that asked; now `announce` makes a code and prints the address with it only when stderr is a terminal, and with no code the claim route answers 404, so an engine started with no terminal is never claimed. The guard is deny by default for every method under `/api` and for `/mcp`: GET and HEAD no longer pass, a path that normalises differently from what was sent (`//`, `.`, `..`, a backslash) is refused, and only `/api/health`, `/api/window/key`, OPTIONS and the token-checked paths pass without the window key. WebSockets pass to the terminal route, which spends its own ticket. The agent key is a fresh random token per run in `agent-key` (0600), digest only in memory, withdrawn at shutdown; it is good for `/mcp` only.

### app/mcp/consent.py, app/mcp/agent_paths.py, app/mcp/tools.py :: call · consent per call and per tool, files by path
- refers-to: app/mcp/consent.py :: refusal, _ask, label, asked, NO_ALWAYS, ALWAYS_TOOLS; app/mcp/agent_paths.py :: plan, snapshot, drop; app/mcp/tools.py :: call, _describe, PATH_TOOLS; app/services/window_bridge.py :: ask, withdraw; app/mcp/stdio.py :: _changes, _through_engine; app/net/engine_link.py; app/cli_service.py
- kind: security
- logged: v0.17.0 · 2026-12-09

A token that may write used to unlock every write tool with no question, and the command line could mint one. Now every write tool is asked about in the window through the command bridge: the engine queues a `consent.ask` run (agents cannot submit `consent.` commands), the window shows it in the dock's question and posts the choice back as the run's result, and the engine waits up to 90 seconds with at most 4 waiting. Always covers one tool until restart and is never offered for permanent deletes, window commands, library switches or a call with a secret-named argument. In-app dock tabs are recognised by the token id the engine itself made for them, never by a name. The command line now grants read tokens only. `./formcite mcp --allow-write` no longer writes the library itself: write calls go to the running engine's `/mcp` with the agent key, through `app/net/engine_link.py` (loopback only, no proxy), so they meet the same question. Path tools take an exact absolute path; a file in `<data>/Agent` (0700) that is not a link and has one hard link is read without a file question, anything else is asked every time with Deny and Allow once. Copies and imports read through a private copy opened with O_NOFOLLOW; link mode records the resolved path. Every tool now lists all four hints, and `window_command_run` is marked destructive.

### app/mcp/agent_paths.py, app/service/auth.py, app/services/window_bridge.py · review fixes to the gate
- refers-to: app/mcp/agent_paths.py :: Planned, plan, verified, snapshot, fd_path; app/service/auth.py :: check for_mcp, TAB_HOST; app/mcp/consent.py :: secret_name, refusal; app/services/window_bridge.py :: _prune, finish, ask; app/mcp/tools.py :: call; app/mcp/tools_parity.py
- kind: security
- logged: v0.17.0 · 2026-12-09

The plan keeps the file's device and inode. A copy, and a link-mode attach, open the resolved path once with no link followed anywhere in it where the system allows (O_NOFOLLOW_ANY on macOS; O_NOFOLLOW and an O_NOFOLLOW together are refused there, so only one is set), and the descriptor must be the planned file with one hard link; a file inside the Agent folder must still be there by the descriptor's own path, so a folder swapped above it after the check is refused (tested on macOS and in Linux under Docker). Hard links and `.` or `..` parts are refused outright. A dock tab's token reaches `/mcp` only, never the cite service or the collection routes, and tabs are asked every time for the tools that never offer Always. A secret name is also found inside a word (`accesstoken`, `clientSecret`, `sessionid`), though `auth` alone is not, so `author` stays shown. A question run lasts its own 95 seconds instead of the 30 a window command gets, and an answer to a run that already ended is refused. Edits that overwrite (`edit_item`, `edit_note`, `untag_item`, `remove_from_collection`) are marked destructive. A tool failure logs its error type only, not its text.

An agent's `mode: link` is stored as a copy taken through the checked descriptor. A link would keep the agent's path, and the store opens it again by name later (open, consolidate, full text), so the checked file and the one read could differ. A person linking from the window is unchanged.

### app/services/agent_lookup.py, app/services/agent_programs.py · the family finder 1.2.0 finds and starts every agent program
- refers-to: app/services/agent_lookup.py (whole file); app/services/agent_programs.py :: child_env, located, usable, said, _one, _launch, open_claude, open_program
- kind: security
- logged: v0.18.0 · 2026-12-10

`agent_lookup.py` is the Form family's shared finder, version 1.2.0, copied byte for byte (SHA-256 `83cce4f6826747d70ade7f0340e69602187ca27b8e386e0f913ac06b5bfd911b`); a change to it is a change in the family first. FormCite carried no copy before and records no finder hashes, so there is no table to extend. The engine's own finder is gone: it searched a short list of folders, checked a program by running it with a six-second limit, and `_start` sent any `.cmd` or `.bat` through `cmd.exe /c` with no check of the words at all, so a word holding `&`, `|`, `%` or a quote was read by the command interpreter. Every start now goes through `agent_lookup.start_argv`: an npm, pnpm or bun shim starts the script or program it names directly, any other batch file passes through cmd.exe only when `cmd_safe` accepts every word, and a refusal is `CommandLineRefused`, an `OSError` the dock routes answer as a start failure. The finder looks in the family's order (the `FORMCITE_<KIND>_BIN` override, the engine's PATH, the known install folders, the person's shell PATH), runs `--version` as a tab would start it, and answers runs, broken or missing with the places it looked, which is the message the dock shows. Install lines come from the finder's table, so Cursor has its Windows line now.

### app/services/agent_programs.py, app/services/terminal.py, app/routers/dock.py · Grok is the fifth agent program
- refers-to: app/services/agent_programs.py :: KINDS, TABS, TAB_FILES, tab_entry, write_tab_entry, remove_tab_entry, open_program; app/services/terminal.py :: KINDS; app/routers/dock.py :: AgentBody
- kind: explainer
- logged: v0.18.0 · 2026-12-10

Grok Build (`grok`) is found, reported and started like Codex, Cursor and Antigravity: the finder's table has its names, install lines and folders, `POST /api/terminal/agent` takes kind `grok`, and `agent/status` answers for it. Grok reads MCP servers from a project `.mcp.json` in Claude Code's format, so its tab works in `<data>/agent-tabs/grok`, where `.mcp.json` (0600) gets a `formcite_tab` entry of type `http` with the engine's `/mcp` address and the tab's own token as a bearer header, the way Antigravity's tab gets `.agents/mcp_config.json`. Other entries in the file are kept; the entry is taken out when the tab closes, and only when it still holds that tab's token. `./formcite agents install` stays with the four programs whose user-wide MCP files are documented.

### app/services/agent_programs.py :: claude_argv, claude_words, type_when_ready · Claude Code starts on Windows without words cmd.exe would change
- refers-to: app/services/agent_programs.py :: claude_config, private_file, beside, drop_files, claude_argv, claude_words, as_typed, type_when_ready, _launch, open_claude, open_program
- kind: security
- logged: v0.18.0 · 2026-12-10

Claude Code's connection settings were inline JSON on its command line (`--mcp-config {...}`), which finder 1.2.0 refuses through cmd.exe because of its quote marks. They now go in a private file (0600, under `<data>/agent-tabs/files`) whose path is passed; the token stays in the tab's environment as `${FORMCITE_MCP_TOKEN}`, never in the file. The order of routes follows formpdf: the note as `--append-system-prompt`; when the words would be refused on Windows, the note in a second private file with `--append-system-prompt-file`; when even those paths are refused (a data folder with a space on a volume without short names), both files copied into `.formcite-tab` beside the tab's working folder and named by relative paths. A first message that would be refused is held back and typed into the tab once its output has been still for 0.8 seconds (within 30), as a bracketed paste so a message with several lines arrives whole; a message for a Claude Code tab that is already running is typed the same way. A restart runs the words without the first message. Every file is removed when the tab closes or fails to start. The other programs start with no words of the app's, through `start_argv` too, so a spaced path falls back to its short name. `setup/agents.py` runs `claude mcp get` and `claude mcp add` through `start_argv` on Windows as well.

### app/services/terminal.py :: login_shell · the Windows shell tab
- refers-to: app/services/terminal.py :: login_shell, _spawn, open_session
- kind: explainer
- logged: v0.18.0 · 2026-12-10

A shell tab on Windows starts the person's own shell, `COMSPEC` when it names a file that is there (quotes around it are taken off), PowerShell when it does not, and `cmd.exe` last, with no words of the app's on its command line. The working folder is given to the process as its folder (`cwd`), never as a `cd` word, so a folder with a space, `&` or `%` in its path reaches the shell unchanged. The program tabs go through `agent_lookup.start_argv` instead.

### app/services/agent_programs.py :: install_tab, app/routers/dock.py :: install_agent · the dock's Install buttons
- refers-to: app/services/agent_programs.py :: install_tab, _forget_when_done; app/routers/dock.py :: InstallBody, install_agent
- kind: explainer
- logged: v0.18.0 · 2026-12-10

`POST /api/agents/install {kind, cols, rows}` (window key only) opens a shell tab titled "Install <Program>" that runs the maker's own install line for this system from the finder's table, as `agent_lookup.install_argv` gives it: PowerShell with the PowerShell line on Windows, the login shell with `-l -c` elsewhere, so the line is never read by cmd.exe. A kind outside the five is refused, and a kind with no line for this system is answered 400 with a sentence (not 404, which the adapter reads as an old engine). A second click while that install tab runs returns the same tab. When the tab ends, the finder's and the status route's caches are dropped, so the dock's next status call finds the new program and the module opens it.

### app/core/look_store.py :: settle, NEW_USER · new people get FORM-DARK and FormCite's accent, everyone else keeps theirs
- refers-to: app/core/look_store.py :: DARK, LIGHT, NEW_USER, settle; app/main.py :: lifespan
- kind: rationale
- logged: v0.18.0 · 2026-12-10

The window's look lives in `window-look.json` because the desktop window's origin changes port every launch and its storage does not last. Before this release a missing file meant "System, Default, the default accent", and the page fell back to the same. `settle` runs first at engine start and writes the file once when it is missing: with the old defaults when the data folder already has a library registry (`libraries.json`, made the first time any library is opened, by the window, the command line or an agent), so a person who used FormCite before and never changed the look keeps exactly what they had; with FORM-DARK, dark mode and `#ff7f66` when it has none, which is a new person. From then on the file is the saved choice and nothing overwrites it. The theme lists here match the window's 26.

### app/services/providers.py, app/routers/providers.py · providers and the Assistant (contract C2)
- refers-to: app/services/providers.py (whole file); app/routers/providers.py; app/core/look_store.py :: KEPT, kept, keep
- kind: feat
- logged: v0.19.0 · 2026-12-15

FormCite had no language model path, so it gains the family's provider setting and an Assistant. The setting lives in the one settings store the engine already keeps, `window-look.json`, under `providers` and `assistant`; `update` carries those two keys through so a look change never drops them, and `state()` still returns only the look keys, so they are never injected into the page. Keys follow contract C5's key storage rule: the system keychain through `keyring` first (macOS, Windows, and Linux when a Secret Service answers); only when none answers, AES-GCM (`cryptography`) in `provider-keys.sealed` (mode 0600, data folder) with its key in `provider-keys.key` under the user config folder (`%APPDATA%\FormCite`, `~/Library/Application Support/FormCite` or `$XDG_CONFIG_HOME/FormCite`), never beside the ciphertext. On Android the app passes a data key unwrapped from the Keystore through `use_secrets_key`; without it the engine refuses to read or write keys. A sealed file that cannot be opened is reported as an error (409 or 422 with the reason), never read as empty, and nothing is written over it, so no stored key is lost. FormCite had no keys before 0.19.0, so there is no plain-text copy to migrate. Requests go through a no-redirect opener with the engine's TLS roots, so a key reaches only the address beside it. The provider calls are not `app.net` lookups: they are made only when the person asks the Assistant, to the address the person typed, so the lookup switches do not govern them. The OpenCode preset uses `https://opencode.ai/inference/openai/v1`, reads models from `/inference/v1/models` and sends Anthropic-native models to `/inference/anthropic/v1/messages`; a stored `/zen/v1` address is kept and still answers. The engine holds each Assistant conversation for at most twelve rounds and eight conversations; the window runs the tool calls, since the tools are its own commands.

### app/services/agent_programs.py · OpenCode, Ollama, Grok Build (contract C3)
- refers-to: app/services/agent_programs.py :: _again, KINDS, TABS, TAB_FILES, _ollama_words, _table; app/routers/dock.py :: AgentBody, InstallBody
- kind: feat
- logged: v0.19.0 · 2026-12-15

`agent_lookup.py` is the family's hash-locked finder, so OpenCode and Ollama are added with its `register` hook and Grok's title, Cursor's `cursor` name and Antigravity's `antigravity` name are replaced the same way, from this file. A Cursor found as the editor's `cursor` command starts with `agent`. OpenCode reads `opencode.json` (`mcp.servers`) in its own tab folder. Ollama runs the model chosen for it under Providers, else the first one `ollama list` shows; when the program is missing but a server answers at the Ollama address, the status says so.

### formcite_android.py, app/core/config.py :: on_android · the engine on Android (contract C5)
- refers-to: formcite_android.py; app/core/config.py :: on_android; app/services/terminal.py :: open_session; app/routers/system.py :: health
- kind: feat
- logged: v0.19.0 · 2026-12-15

FormPDF's entry with FormCite's names: uvicorn with h11 and wsproto in a thread, a free loopback port, the address and window key returned as two lines. `stop` waits for the thread and forgets the address, so the app can start the engine again. On Android the engine opens no terminal (Android lets no app run a shell of its own), and the health answer says `platform: android`.

### engine_start.py, formcite_engine.py :: main, mcp, serve · no WMI question on Windows, and one MCP command
- refers-to: engine_start.py (whole file, the same in every Form app); formcite_engine.py :: main (`engine_start.prepare()`), mcp, serve (`starting`)
- kind: fix
- logged: v0.20.0 · 2026-12-21

**The pipe from the window (2026-12-21).** `own_stdin()`, called by `prepare()`, moves stdin to a private descriptor and gives 0 the null device before anything loads. On Windows the C runtime locks descriptor 0 while a read waits; NumPy's OpenBLAS (its Fortran runtime looks at stdin as it loads), or a program that inherits the pipe, then waits for ever. This, not WMI, is what stopped FormWav 2.48.5: no report has shown the WMI hang described below, so that part is a precaution. GFORTRAN_STDIN_UNIT=-1 is set with `os.putenv`, so programs given a copy of `os.environ` do not get it. Checked on Linux with a shim that adds Windows' lock; not run on Windows.

On Windows, Python 3.12's `platform` module asks WMI which machine this is, with no time limit; where WMI never answers, the engine hung at its first import that asks and the window never opened (FormWav 2.48.5 found it). `prepare()` runs first in `main()` and turns that question off, so `platform` falls back to what Windows tells every program. It also reads the MCP words: `run mcp`, `mcp` and `--mcp` all reach `mcp()`, which hands the rest of the line to `app.mcp.stdio`, and `--check` after them starts the server once, counts its tools and prints one JSON line. The packaged engine had no MCP entry before, so an installed FormCite could only be reached from a checkout. `watch_start` writes the main thread's place in the log when the engine is still starting after 30 seconds.

### app/services/key_index.py, app/services/providers.py · opening Preferences reads no key
- refers-to: app/services/key_index.py; app/services/providers.py :: key_set, key_clear, _key, _adopt, key_views, ready
- kind: security
- logged: v0.20.0 · 2026-12-21

`key_views` and `ready` read every provider's key from the system password store to say whether there was one, which on a Mac can ask for a password each time Preferences opens. `keys.json` in the data folder (0600) now lists the providers with a key, its last four characters and which store holds it, never the key, and a key read once is held in memory. A key goes to the store only when it is saved, removed or used. A save is read back, and when the store fails the key is sealed in the file instead of refused; an older sealed copy goes only after that. Keys saved by earlier versions are found once, the first time the list is read, because the store gives no list of names.

### app/lookup/pdf_text.py, app/store/filetext.py, app/services/filetext.py · the text of stored PDFs for other apps
- refers-to: app/lookup/pdf_text.py :: _lines, _breaks, _join, read; app/store/filetext.py :: SCHEMA, LINKED, forget; app/services/filetext.py :: text, search, _sweep, _trouble; app/services/library.py :: _release_files; app/routers/cite_read.py :: item_text, items_by_file, search
- kind: feat
- logged: v0.21.0 · 2026-12-25

FormPDF and form.md look up reference documents while a person translates. pypdf gives lines and says itself that paragraphs are left open, so `_lines` takes each line's place from its text visitor (text matrix times page matrix) and `_breaks` ends a paragraph at a wider gap, an indent, a change of size or a short last line after a full stop. Old LaTeX bitmap fonts name no characters, and their ligatures come out as the control codes 0x1B to 0x1F; `RAW_LIGATURES` turns them back.

The text is in `filetext.sqlite` beside the library, not in `library.sqlite`: it can be made again, an older FormCite opens the library unchanged, and the change triggers stay quiet. `READER` is its version; raise it when the paragraphs would come out differently and every file is read again. A damaged store is deleted and made anew. Text is kept by the file's SHA-256, joined to the library's attachments at search time, so the trash hides it at once, and `_release_files` forgets it when the last attachment of that file goes.

A PDF is read in a daemon thread, so a very slow one never holds a request past its wait or the engine's exit. The library sweep runs one at a time and sleeps 5 ms between pages, as pypdf is Python and would otherwise slow the window. A linked file is hashed first: one that changed is refused, because its new text is not the text of the recorded hash. That refusal is in memory only, by path, time and size, so a file put back is read. Reasons kept or answered never hold a folder.

### app/services/formatting.py :: _sent, _records, resolve_locale · references sent with the call, and a language as locale
- refers-to: app/services/formatting.py :: _sent, _records, resolve_locale; app/routers/cite_write.py :: CiteBody, BibliographyBody, DocumentBody
- kind: feat
- logged: v0.21.0 · 2026-12-25

A form.md page can cite from a library on another computer, so it sends its CSL-JSON along. The records pass the same `normalize` and `validate` as a library item. A sent record wins over a library item with its id, since the caller's page shows that one. `/preview` keeps its own reading, because its answers are promised under v1.

A translation's target is often a language alone (`de`), which the style module refuses. `resolve_locale` takes the usual region from `USUAL`, then the region named like the language, then the first of that language in the list. A language it does not have still gets the style module's own refusal.

`_plain` prepares every record for the style module, which refuses a whole call over one `custom` object, one list of words or one date in words, and panics on a date range ("ranges are not supported", an exception Python does not catch as `Exception`). Such fields are left out, a date in words keeps its year, and a range keeps its first date.
