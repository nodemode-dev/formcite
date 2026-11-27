# HASHOUT_LOG · backend · formcite

Living log of all comment content, explainers, rationale, TODOs, & removed (hashed-out) code for this side of the repo. Source files stay comment-free per dev-rules `sub-skills/hashout-log/SUB-SKILL.md`; everything they would have said lives here, indexed. This file is also the compressed contextual map of this side: read it first, then edit code surgically.

Current build version: v0.1.0
Last updated: 2026-11-26 (US Eastern) · engine skeleton ported from FormTxt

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
    ├── main.py                FastAPI app, middleware, discovery file, registry mount
    ├── core/
    │   ├── __init__.py        package marker
    │   ├── config.py          names, ports, env, data folder, CORS origins
    │   ├── local_guard.py     loopback host + allowed origin gate
    │   ├── runtime.py         log files, engine lock claim and release
    │   ├── startup.py         process checks, lock rules, shell watch
    │   └── window_key.py      window key, launch code exchange, write guard
    └── routers/
        ├── __init__.py        package marker
        ├── registry.py        command-group registry, the one place groups are registered
        └── system.py          system group: health, window key, ping
```

---

## Table of contents

- [formcite_engine.py](#formcite-engine)
- [requirements.txt and requirements_macos.txt](#requirements)
- [oc_install and oc_install.bat](#oc-install)
- [boot_backend and boot_backend.bat](#boot-backend)
- [.env.example](#env-example)
- [app/__init__.py](#app-init)
- [app/main.py](#app-main)
- [app/core/__init__.py](#app-core-init)
- [app/core/config.py](#app-core-config)
- [app/core/local_guard.py](#app-core-local-guard)
- [app/core/runtime.py](#app-core-runtime)
- [app/core/startup.py](#app-core-startup)
- [app/core/window_key.py](#app-core-window-key)
- [app/routers/__init__.py](#app-routers-init)
- [app/routers/registry.py](#app-routers-registry)
- [app/routers/system.py](#app-routers-system)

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

## app/routers/__init__.py {#app-routers-init}

Empty package marker, verbatim from FormTxt.

---

## app/routers/registry.py {#app-routers-registry}

### app/routers/registry.py · register, mount
- refers-to: app/routers/registry.py :: register, mount, module tail
- kind: explainer
- logged: v0.1.0 · 2026-11-26

One module per command group under `app/routers/`, each exposing `GROUP` (its name) and `router`. The `register(...)` lines at the end of this file are the one place groups are listed; a duplicate name raises. `mount` includes each router under `/api`. Adding a group: new module plus one import and one `register` line here; `main.py` does not change. Only `system` is registered now.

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
