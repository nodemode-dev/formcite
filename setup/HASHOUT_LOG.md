# HASHOUT_LOG · setup and root launchers · formcite

Living log of all comment content, explainers, rationale, TODOs, and removed code for the root launcher scripts and the `setup/` suite. The scripts stay comment-free; everything they would have said lives here, indexed. Read this first, then edit the scripts surgically.

Current build version: v0.20.1
Last updated: 2026-11-27 · initial port of the launcher and setup suite

---

## Org-navi-map

```
formcite-root/
├── formcite                    launcher, dispatches sub-commands (bash)
├── formcite.bat                launcher (Windows)
├── formcite_oc_install         install both sides (bash)
├── formcite_oc_install.bat     install both sides (Windows)
├── build_app                   desktop app build, start to finish (macOS, Linux)
├── build_app.bat               desktop app build (Windows)
└── setup/
    ├── lib.sh                  shared helpers: fc_say, fc_die, fc_venv, fc_os, fc_python, fc_launch_code, fc_rust_env, fc_rust_fresh
    ├── install_all             run backend and frontend oc_install
    ├── install_all.bat
    ├── boot_all                boot engine and window dev server, launch code
    ├── boot_all.bat
    ├── build_frontend          npm run build in frontend
    ├── build_frontend.bat
    ├── clean                   remove build output
    ├── desktop_dev             Tauri dev shell over boot_all
    ├── desktop_build           window, frozen engine, Tauri bundle
    ├── desktop_build.bat
    ├── install_desktop         PyInstaller and Tauri toolchain check
    ├── install_desktop.bat
    ├── freeze_backend          PyInstaller freeze of the engine into the sidecar
    ├── freeze_backend.bat
    ├── build_style             maturin develop of native/formcite-style into backend/venv
    ├── build_style.bat
    └── HASHOUT_LOG.md          this file
```

---

## Table of contents

- [formcite](#formcite)
- [formcite.bat](#formcite-bat)
- [formcite_oc_install](#formcite-oc-install)
- [formcite_oc_install.bat](#formcite-oc-install-bat)
- [build_app](#build-app)
- [build_app.bat](#build-app-bat)
- [setup/lib.sh](#setup-lib)
- [setup/install_all](#setup-install-all)
- [setup/install_all.bat](#setup-install-all-bat)
- [setup/boot_all](#setup-boot-all)
- [setup/boot_all.bat](#setup-boot-all-bat)
- [setup/build_frontend](#setup-build-frontend)
- [setup/build_frontend.bat](#setup-build-frontend-bat)
- [setup/clean](#setup-clean)
- [setup/desktop_dev](#setup-desktop-dev)
- [setup/desktop_build](#setup-desktop-build)
- [setup/desktop_build.bat](#setup-desktop-build-bat)
- [setup/install_desktop](#setup-install-desktop)
- [setup/install_desktop.bat](#setup-install-desktop-bat)
- [setup/freeze_backend](#setup-freeze-backend)
- [setup/freeze_backend.bat](#setup-freeze-backend-bat)
- [setup/build_style and setup/build_style.bat](#setup-build-style)

---

## formcite {#formcite}

### formcite · sub-command set
- refers-to: formcite :: case "$cmd" (dispatch)
- kind: rationale
- logged: v0.1.0 · 2026-11-27

Ported from the donor launcher. Sub-commands: none or boot, serve (alias backend), install, frontend, build, install-desktop, freeze, desktop dev and build, clean, help. FormCite is headless first, so `serve` boots the engine alone. The donor's cli, mcp, agents, report, mcpb and icons commands are not ported because their scripts do not exist here yet; add the case arm and usage line together when each script lands.

### formcite · usage version
- refers-to: formcite :: usage
- kind: explainer
- logged: v0.1.0 · 2026-11-27

Reads VERSION from frontend/src/version.ts and falls back to 0.1.0 when that file is absent.

### formcite · cli
- refers-to: formcite :: case arm `cli` and its usage line
- kind: explainer
- logged: v0.3.0 · 2026-11-27

`./formcite cli ARGS...` changes to `backend/` and execs `venv/bin/python -m app.cli` with the remaining arguments (see `backend/HASHOUT_LOG.md` · app/cli.py). It needs the venv from `install` but no running engine. `FORMCITE_CALLER_DIR`, exported at the top, lets relative file paths resolve against the caller's folder.

### formcite · mcp
- refers-to: formcite :: case arm `mcp` and its usage line
- kind: explainer
- logged: v0.6.0 · 2026-11-27

`./formcite mcp [--allow-write] [--library NAME]` changes to `backend/` and execs `venv/bin/python -m app.mcp.stdio` (see `backend/HASHOUT_LOG.md` · app/mcp/). Unlike the donor's `setup/mcp_stdio.py`, which forwarded each line to a running engine over HTTP and started one if needed, FormCite opens the library in-process like `cli`, so no engine is needed and nothing listens. `exec` keeps the launcher from adding anything to stdout.

---

## formcite.bat {#formcite-bat}

### formcite.bat · desktop dev
- refers-to: formcite.bat :: :desktop
- kind: warning-context
- logged: v0.1.0 · 2026-11-27

`desktop dev` needs a background job plus a trap, so on Windows it prints a pointer to Git Bash instead of running. `desktop build` runs natively. The same gap exists in the donor.

### formcite.bat · cli
- refers-to: formcite.bat :: `if /i "%CMD%"=="cli"` line, :usage
- kind: warning-context
- logged: v0.3.0 · 2026-11-27

Runs `backend\venv\Scripts\python.exe -m app.cli %REST%` inside `pushd backend`/`popd`. Not run on Windows here. `%REST%` comes from the `for /f` split, so quoting of arguments with spaces follows cmd rules; `FORMCITE_CALLER_DIR` is set at the top as in the POSIX launcher.

### formcite.bat · mcp
- refers-to: formcite.bat :: `if /i "%CMD%"=="mcp"` line, :usage
- kind: warning-context
- logged: v0.6.0 · 2026-11-27

Runs `backend\venv\Scripts\python.exe -m app.mcp.stdio %REST%` inside `pushd backend`/`popd`, the same shape as `cli`. Not run on Windows here. The script needs `@echo off` in force (it is, at the top) so cmd echoes nothing onto the MCP stdout stream.

---

## formcite_oc_install {#formcite-oc-install}

### formcite_oc_install · delegation
- refers-to: formcite_oc_install :: exec
- kind: explainer
- logged: v0.1.0 · 2026-11-27

Hands off to setup/install_all, which runs backend/oc_install then frontend/oc_install.

---

## formcite_oc_install.bat {#formcite-oc-install-bat}

### formcite_oc_install.bat · delegation
- refers-to: formcite_oc_install.bat :: call
- kind: explainer
- logged: v0.1.0 · 2026-11-27

Hands off to setup\install_all.bat.

---

## build_app {#build-app}

### build_app · scope
- refers-to: build_app :: whole script
- kind: rationale
- logged: v0.1.0 · 2026-11-27

Ported from the donor. It needs src-tauri/tauri.conf.json (version read), assets/formcite_icon.png (icon source, used only when src-tauri/icons/icon.icns is missing) and a frozen engine that answers `--selfcheck`. None of those are created by this slice; the build fails at the step that needs the missing piece. The app name FormCite, the bundle name FormCite.app and the executable name formcite must match src-tauri.

### build_app · cache folder
- refers-to: build_app :: CARGO_TARGET_DIR
- kind: rationale
- logged: v0.1.0 · 2026-11-27

The Rust target folder lives under the user cache (formcite/tauri-target), overridable with FORMCITE_CARGO_TARGET, so the repo folder stays small and syncing tools do not touch it. Kept from the donor.

---

## build_app.bat {#build-app-bat}

### build_app.bat · scope
- refers-to: build_app.bat :: whole script
- kind: explainer
- logged: v0.1.0 · 2026-11-27

Windows chain: install_all.bat, install_desktop.bat, desktop_build.bat. Same missing-piece caveats as build_app.

---

## setup/lib.sh {#setup-lib}

### setup/lib.sh · fc_launch_code
- refers-to: setup/lib.sh :: fc_launch_code
- kind: explainer
- logged: v0.1.0 · 2026-11-27

New in FormCite. Prints 24 random lowercase letters and digits from /dev/urandom. boot_all exports the result as FORMCITE_LAUNCH_CODE for the engine.

### setup/lib.sh · removed donor helpers
- refers-to: setup/lib.sh :: helper set
- kind: removed-code
- logged: v0.1.0 · 2026-11-27

The donor prefix ft_ and FORMTXT_ became fc_ and FORMCITE_. No helper was dropped. The rustc stamp file is `.formcite-rustc`.

---

## setup/install_all {#setup-install-all}

### setup/install_all · order
- refers-to: setup/install_all :: body
- kind: explainer
- logged: v0.1.0 · 2026-11-27

Backend first, then frontend. Arguments pass through to both installers.

---

## setup/install_all.bat {#setup-install-all-bat}

### setup/install_all.bat · order
- refers-to: setup/install_all.bat :: body
- kind: explainer
- logged: v0.1.0 · 2026-11-27

Same order as the bash twin; stops at the first failing installer.

---

## setup/boot_all {#setup-boot-all}

### setup/boot_all · launch code
- refers-to: setup/boot_all :: FORMCITE_LAUNCH_CODE block
- kind: rationale
- logged: v0.1.0 · 2026-11-27

New in FormCite. When the engine and window dev server boot together, a random code is generated, exported so the engine inherits it, and appended to the printed window address as `#launch=CODE`. The person opens that printed address. `./formcite serve` goes through backend/boot_backend directly and sets no code.

### setup/boot_all · FORMCITE_DESKTOP
- refers-to: setup/boot_all :: FORMCITE_DESKTOP checks
- kind: rationale
- logged: v0.1.0 · 2026-11-27

desktop_dev sets FORMCITE_DESKTOP=1 so no launch code is made: the Tauri window opens its own devUrl and cannot carry a hash. If the engine requires a code in the desktop shell, the desktop agent and the engine agent must agree on another handshake and this check changes with it.

### setup/boot_all · ports
- refers-to: setup/boot_all :: ui_port, engine_port
- kind: explainer
- logged: v0.1.0 · 2026-11-27

Defaults 5330 and 8330 from FORMCITE_UI_PORT and FORMCITE_ENGINE_PORT; the printed lines only report them, the child scripts own the actual binding.

---

## setup/boot_all.bat {#setup-boot-all-bat}

### setup/boot_all.bat · launch code
- refers-to: setup/boot_all.bat :: powershell line
- kind: explainer
- logged: v0.1.0 · 2026-11-27

Code made with PowerShell Get-Random over digits and lowercase letters, 24 characters; the variable is set before `start`, so both child windows inherit it. The pipes are escaped with a caret because they sit inside a for /f command.

---

## setup/build_frontend {#setup-build-frontend}

### setup/build_frontend · body
- refers-to: setup/build_frontend :: npm run build
- kind: explainer
- logged: v0.1.0 · 2026-11-27

Runs the frontend build script into frontend/dist.

---

## setup/build_frontend.bat {#setup-build-frontend-bat}

### setup/build_frontend.bat · guard
- refers-to: setup/build_frontend.bat :: node_modules check
- kind: explainer
- logged: v0.1.0 · 2026-11-27

Stops with a pointer to `formcite.bat install` when packages are missing.

---

## setup/clean {#setup-clean}

### setup/clean · backend guard
- refers-to: setup/clean :: find backend
- kind: rationale
- logged: v0.1.0 · 2026-11-27

The donor ran find on backend unconditionally; here it is guarded with a directory test so the script works before the backend exists.

---

## setup/desktop_dev {#setup-desktop-dev}

### setup/desktop_dev · placeholder sidecar
- refers-to: setup/desktop_dev :: bin creation
- kind: rationale
- logged: v0.1.0 · 2026-11-27

Tauri's build step needs the declared sidecar file to exist, so an empty placeholder is created in dev when none is frozen. The donor assumed src-tauri/binaries existed; a mkdir -p was added.

---

## setup/desktop_build {#setup-desktop-build}

### setup/desktop_build · order
- refers-to: setup/desktop_build :: body
- kind: explainer
- logged: v0.1.0 · 2026-11-27

Window build, engine freeze, icon generation when icon.icns is absent, then tauri build with passed arguments.

---

## setup/desktop_build.bat {#setup-desktop-build-bat}

### setup/desktop_build.bat · order
- refers-to: setup/desktop_build.bat :: body
- kind: explainer
- logged: v0.1.0 · 2026-11-27

Same order; the icon check looks for icon.ico.

---

## setup/install_desktop {#setup-install-desktop}

### setup/install_desktop · PyInstaller install
- refers-to: setup/install_desktop :: pip install
- kind: removed-code
- logged: v0.1.0 · 2026-11-27

```
if [ "$(ft_os)" = macos ]; then pip install -r requirements_desktop_macos.txt; else pip install -r requirements_desktop.txt; fi
```

The donor installed from desktop requirements files. FormCite has none, so the script installs `pyinstaller` directly.

---

## setup/install_desktop.bat {#setup-install-desktop-bat}

### setup/install_desktop.bat · PyInstaller install
- refers-to: setup/install_desktop.bat :: pip install
- kind: removed-code
- logged: v0.1.0 · 2026-11-27

```
pip install -r requirements_desktop.txt || exit /b 1
```

Replaced by `pip install pyinstaller` for the same reason as the bash twin.

---

## setup/freeze_backend {#setup-freeze-backend}

### setup/freeze_backend · trimmed collect flags
- refers-to: setup/freeze_backend :: pyinstaller call
- kind: removed-code
- logged: v0.1.0 · 2026-11-27

```
--add-data "$FORMTXT_ROOT/frontend/node_modules/@fontsource${sep}fonts" \
--add-data "$FORMTXT_ROOT/frontend/node_modules/wordnet-db/dict${sep}wordnet" \
--add-data "$FORMTXT_ROOT/backend/app/services/proofing/data${sep}app/services/proofing/data" \
--collect-all docx --collect-submodules reportlab --collect-all pdfplumber --collect-all pypdfium2 \
--collect-all rapidocr_onnxruntime --collect-all onnxruntime --collect-data openpyxl \
--collect-submodules keyring --hidden-import olefile \
```

These bundle fonts, a dictionary, proofing data and document and OCR libraries that belong to the donor's editor. Also removed: the dictionary-presence guard on node_modules. FormCite ships the built window and the app and uvicorn modules only. Extend this list in the same edit that adds a runtime dependency to backend/requirements.txt.

### setup/freeze_backend · assumptions
- refers-to: setup/freeze_backend :: entry file and selfcheck
- kind: warning-context
- logged: v0.1.0 · 2026-11-27

The entry file is backend/formcite_engine.py, the hidden-import root is a package named app, and the frozen engine is run with `--selfcheck`. If the engine agent names the package differently or has no selfcheck, edit this script and the .bat twin. The macOS GPL-library failure message dropped its donor-specific reinstall hint.

---

## setup/freeze_backend.bat {#setup-freeze-backend-bat}

### setup/freeze_backend.bat · trimmed collect flags
- refers-to: setup/freeze_backend.bat :: pyinstaller call
- kind: removed-code
- logged: v0.1.0 · 2026-11-27

Same removals as the bash twin: fonts, dictionary and proofing data, document and OCR collect flags, keyring and olefile imports, and the dictionary-presence guard. The same assumptions about the entry file, the app package and `--selfcheck` apply.

## setup/build_style and setup/build_style.bat {#setup-build-style}

### setup/build_style · whole script
- refers-to: setup/build_style :: maturin develop; setup/build_style.bat :: same
- kind: explainer
- logged: v0.3.0 · 2026-11-26

Follows the formvfx `setup/build_native` pattern: activate `backend/venv`, install `maturin>=1.15,<2` into it if missing, `maturin develop --locked` (release unless `--dev`) in `native/formcite-style`, then print the engine version and style count. `--locked` keeps the committed `Cargo.lock`. The bash twin calls `fc_rust_env` from `lib.sh` first. Not part of `install_all`; CI does not run it. Cargo writes to `native/formcite-style/target/`.

### setup/build_style · closing check
- refers-to: setup/build_style and setup/build_style.bat :: the last python -c line
- kind: explainer
- logged: v0.4.0 · 2026-11-27

The closing line also prints the count from `formcite_style.bundled_locales()` (63 in Hayagriva 0.10.1), so a build that dropped the locale archive shows at once.

## setup/agents.py {#setup-agents-py}

### setup/agents.py · what was kept from the donor
- refers-to: setup/agents.py :: install_claude, install_codex, install_cursor, install_antigravity, backup, copy_skills, ours
- kind: rationale
- logged: v0.6.0 · 2026-11-27

Ported from FormTxt `setup/agents.py`, install half only. Kept: the four clients and the file and format each is written in (Claude Code through `claude mcp add --scope user`; Codex as a `[mcp_servers.formcite]` block in `$CODEX_HOME/config.toml` or `~/.codex/config.toml`; Cursor `~/.cursor/mcp.json`; Antigravity `~/.gemini/config/mcp_config.json` written through a `.part` file and `os.replace`), the timestamped `.bak-YYYYMMDD-HHMMSS` copy before a file is changed, the skill copy into `~/.claude/skills` and `~/.agents/skills`, and "left alone" for a `formcite` entry FormCite did not write. Other servers in a file are never read beyond being kept.

### setup/agents.py · what was changed or left out
- refers-to: setup/agents.py :: main, check, server_args, claude_bin
- kind: rationale
- logged: v0.6.0 · 2026-11-27

Left out: `sync` and the `.agents/skills` mirror inside the repo, `agents/manifest.json`, the dock and extension fields, the shared agent finder module and its hash check, and the repo-side config check (`.mcp.json`, `.cursor/mcp.json`, `.codex/config.toml`, `.claude-plugin`). FormCite ships none of those files, and the mirror would be a second copy of one skill with nothing reading it. The finder is replaced by `FORMCITE_CLAUDE_BIN` or `shutil.which("claude")`. Added: `--allow-write`, the only way the server is registered as `./formcite mcp --allow-write`; Cursor now shares Antigravity's careful JSON writer; Codex and Claude Code also refuse to replace a `formcite` entry that does not name this launcher; `check` now reports what is registered in the person's home instead of checking repo files. On Windows the command is `formcite.bat mcp`, which assumes the batch launcher carries an `mcp` arm.

## setup/build_style prebuilt and gated {#setup-build-style-prebuilt}

### setup/build_style · prebuilt first, source by flag, wheel gated
- refers-to: setup/build_style and setup/build_style.bat :: mode auto, --from-source, --wheel, --soft; setup/install_all(.bat) :: style_args; setup/freeze_backend(.bat) :: build_style --wheel, --hidden-import formcite_style
- kind: rationale
- logged: v0.11.0 · 2026-11-27

Replaces the note above that said the style engine is not part of `install_all` and CI does not run it. The owner asked for the module "pre-built like nodemode-dev/formslot through nodemode-dev/formcompiler". formcompiler builds a Python-engine app with a Rust module in contract mode (its `apps/formrig.json`: `./formrig install` builds the maturin module, `desktop build` freezes the engine, no platform crosses), so FormCite follows that and formcompiler needs no maturin step: `freeze_backend` runs `build_style --wheel` (`maturin build --release --locked`, install the wheel, `python -m app.style.regression.run`, stop on any FAIL) and freezes with `--hidden-import formcite_style`, since the engine imports it through `importlib` where PyInstaller cannot see it. `FORMCITE_STYLE_KEEP=1` freezes the module already in the venv. Auto mode tries `$FORMCITE_STYLE_WHEELS`, `wheels/`, `native/formcite-style/dist/` with `pip install --no-index --find-links`, so pip, not FormCite, decides whether a wheel's tags fit; a wheel that does not fit falls through to a Rust build. `--soft` (what `install_all` passes) turns "no wheel and no Rust" into one line and exit 0, so an install without Rust still gives a working library with formatting off. `install_all` takes `--from-source` off the arguments before `oc_install`. The CI `style` job pins `dtolnay/rust-toolchain@stable` (as formslot's `ci.yml`) and `actions/upload-artifact` at formcompiler's `release.yml` pin.

## The first contract build, run as formcompiler runs it {#contract-build-0-15-0}

Run on Linux x64 (Ubuntu 24.04, glibc 2.39, rustc 1.97.0, Node 22, Python 3.12) in a fresh clone, with the commands formcompiler's `scripts/run_build.py` writes for a contract-mode app: `./formcite install`, `./formcite install-desktop`, `./formcite desktop build --config '<file>'`, under `bash -eo pipefail`. Each entry below is one failure or one fault found by reading, its cause, and the fix.

### setup/freeze_backend(.bat) · the migrations were not in the frozen engine
- refers-to: setup/freeze_backend and setup/freeze_backend.bat :: pyinstaller call, `--collect-data app`
- kind: fix
- logged: v0.15.0 · 2026-12-01 14:02 EST

`--collect-submodules app` takes Python modules only. `app/store/db.py` reads its schema from `app/store/migrations/*.sql` beside itself (`MIGRATIONS_DIR = Path(__file__).resolve().parent / "migrations"`), and those files were never in the frozen engine, so a packaged engine found no migrations and opened every library with no tables. `--selfcheck` only imports `app.main` and did not see it. `--collect-data app` puts every non-Python file under `app/` into the freeze (the two migrations and the style regression set).

### setup/install_desktop(.bat) · there was no Tauri CLI to build with
- refers-to: frontend/package.json :: devDependencies `@tauri-apps/cli`; setup/install_desktop and setup/install_desktop.bat :: the second tauri check
- kind: fix
- logged: v0.15.0 · 2026-12-01 14:10 EST

`desktop_build` runs `frontend/node_modules/.bin/tauri build`, but `frontend/package.json` never listed `@tauri-apps/cli` (FormVis's does; the port to FormCite dropped it). `install_desktop` ran `npm install` when the CLI was missing, which installs nothing new, and still printed "desktop toolchain ready", so every contract build stopped at the last step. The CLI is now a devDependency pinned at 2.12.5, the same release as `@tauri-apps/api` and the 2.12 line of the `tauri` crate in `Cargo.lock`, and `install_desktop` stops with a plain message when the CLI is still missing after `npm install`. The same commit carries the dock agent's `@xterm/xterm` 6.0.0 and `@xterm/addon-fit` 0.11.0 lines in the same two files, at the lead's request.

### backend/requirements(_macos).txt, setup/freeze_backend(.bat) · the Windows engine could not start
- refers-to: backend/requirements.txt :: `tzdata==2026.6`; backend/requirements_macos.txt :: `tzdata`; setup/freeze_backend(.bat) :: `--collect-data tzdata`
- kind: fix (found by reading; Windows cannot run here)
- logged: v0.15.0 · 2026-12-01 14:15 EST

`app/service/writelog.py`, `app/net/calllog.py` and `app/service/store.py` build `ZoneInfo("America/New_York")` at import, and all three load with `app.main` (checked: they are in `sys.modules` after `import app.main`). Windows has no IANA time zone database, and Python's `zoneinfo` then needs the `tzdata` package, which was not installed. On Windows `import app.main` raised `ZoneInfoNotFoundError`, so `freeze_backend.bat`'s `--selfcheck` failed and the Windows build stopped; a source run on Windows failed the same way. `tzdata` is now a requirement on every platform (zoneinfo still prefers the system's data where there is some) and the freeze collects its data, which zoneinfo reads through `importlib.resources` where PyInstaller cannot see it.

### setup/freeze_backend(.bat) · what the dock's terminals need in the freeze
- refers-to: setup/freeze_backend :: `--hidden-import ptyprocess`, `--collect-submodules websockets`, the three `uvicorn.protocols.websockets` imports; setup/freeze_backend.bat :: the same with `--hidden-import winpty --collect-all winpty`
- kind: fix
- logged: v0.15.0 · 2026-12-01 14:20 EST

The dock's terminal backend (`app/services/terminal.py`) imports `ptyprocess` on macOS and Linux and `winpty` (pywinpty) on Windows, and its `/api/terminal` route is a WebSocket. uvicorn picks its WebSocket implementation at run time by module name, and `websockets` loads its parts lazily, so PyInstaller sees none of it: a frozen engine would answer the terminal's upgrade with "Unsupported upgrade request". Asked for by the lead. On Windows `--collect-all winpty` is used in place of `--collect-binaries winpty`: it takes the binaries and also the helper programs pywinpty starts (`OpenConsole.exe`, `winpty-agent.exe`), which are neither modules nor libraries. `wsproto_impl` warns during analysis because `wsproto` is not installed; uvicorn's `auto` choice then uses `websockets`.

### setup/freeze_backend(.bat) · the freeze took none of the app package
- refers-to: setup/freeze_backend :: `PYTHONPATH=... pyinstaller`; setup/freeze_backend.bat :: `set "PYTHONPATH=%ROOT%\backend"`
- kind: fix
- logged: v0.15.0 · 2026-12-01 14:40 EST

The run stopped at the frozen engine's own `--selfcheck`: `"app": "failed: ModuleNotFoundError(\"No module named 'app.routers.pair'\")"`, exit 1. PyInstaller prints `WARNING: collect_data_files - skipping data collection for module 'app' as it is not a package.` `--collect-submodules app` and `--collect-data app` are worked out while the spec runs, in a Python whose path is the venv's, not `backend/`: the `pyinstaller` command's own folder is first on its path, not the working directory, so `app` could not be imported there and both flags collected nothing (checked: `collect_submodules('app')` gives 0 modules without `backend/` on the path, 126 with it, and `collect_data_files('app')` 0 and 17). Only what `formcite_engine.py` imports by name was frozen; every router and service the registry loads through `importlib` was missing. So no frozen FormCite engine has ever started, on any platform; the 0.14.0 desktop run used the engine from source. `backend/` is now on `PYTHONPATH` for the freeze.

### setup/lib.sh, backend/oc_install(.bat) · the build used whichever Python was newest
- refers-to: setup/lib.sh :: fc_python; backend/oc_install :: the candidate loop; backend/oc_install.bat :: the two PY lines
- kind: fix (found in the run log and by reading)
- logged: v0.15.0 · 2026-12-01 14:45 EST

The engine venv was made with the first of `python3.14 python3.13 python3.12 python3` that was 3.12 or newer (on Windows `py -3`, the newest registered Python, before `python`). formcompiler installs the Python its registry names (3.12) with `actions/setup-python` and puts it first on `PATH` as `python3` and `python`, but a runner that also has a newer Python (here 3.13; Homebrew's on the macOS images) built the engine with that one instead, so the frozen engine carried an interpreter nobody chose, and on macOS one built for the runner's own macOS rather than for the app's minimum. The run here froze Python 3.13.18. The Python on `PATH` is now tried first; the versioned names remain the fallback when it is older than 3.12. Removed orders, quoted: `for c in python3.14 python3.13 python3.12 python3 python; do` (oc_install), `for c in python3.14 python3.13 python3.12 python3; do` (lib.sh), and `py -3` before `python` (oc_install.bat).

### The run after the fixes, and the registry entry
- refers-to: packaging/formcompiler/apps/formcite.json :: toolchain.linux_packages, artifacts, catalog.minimum_os, notes_for_owner
- kind: explainer
- logged: v0.15.0 · 2026-12-01 14:50 EST

With the fixes above, `desktop build` passed: the style regression set 12 of 12 against `formcite_style-*-cp310-abi3-manylinux_2_34_x86_64.whl`; the frozen engine's `--selfcheck` `"app": "ok"`; the frozen engine answered `/api/health`, formatted an APA citation through `/api/format/preview`, created a library at schema version 2, and echoed a command through a dock terminal over `/api/terminal/<id>/stream`; `tauri build` gave the `.deb`, `.rpm` and `.AppImage` with `usr/bin/formcite-engine` beside the shell. The AppImage, run with `--appimage-extract-and-run` under `xvfb-run`, started the engine, the window loaded and claimed its key, and the engine stopped when the app closed. The registry entry now lists the Tauri bundles as artifacts, the apt packages (Tauri's list, `file`, and the GStreamer base and good plugins that `bundleMediaFramework` needs on a clean runner) and the minimum systems: `glibc 2.35` (formcompiler's ubuntu-22.04 runner; this host's build asks for `GLIBC_2.39` because the host has it), `macOS 10.13` from `tauri.conf.json`, `Windows 10`.

### backend/requirements(_macos).txt, setup/freeze_backend(.bat) · the engine carries its own trusted roots
- refers-to: backend/requirements.txt :: `certifi==2026.11.20`; backend/requirements_macos.txt :: `certifi`; setup/freeze_backend(.bat) :: `--hidden-import certifi --collect-data certifi`
- kind: fix (issue #21)
- logged: v0.16.1 · 2026-12-08 02:55 EST

The frozen engine's OpenSSL looks for trusted roots in `/usr/lib/ssl`, the folder of the Ubuntu runner that built it, which other Linux systems do not have. `app/net/tls.py` now adds the system bundles that exist and certifi's `cacert.pem` (see the backend log, `#app-tls-roots`). `tls.py` imports `certifi` inside a function and reads the `.pem` as a file, so the freeze names both the module and its data rather than trusting PyInstaller's own certifi hook. The frozen engine's `--selfcheck` now reports `ca_bundle` and fails when the `.pem` is missing, so a freeze that dropped it stops here.

### setup/boot_all · the launch code reaches the engine only
- refers-to: setup/boot_all :: launch_code
- kind: security
- logged: v0.17.0 · 2026-12-09

The code was exported, so the window's dev server and everything it started held it in their environment. It is now a plain shell variable given only to the engine's subshell, and a `FORMCITE_LAUNCH_CODE` inherited from the person's shell is dropped. `setup/boot_all.bat` still sets it for both windows and makes it with `Get-Random`, which is not a secure generator (left for the owner). A code is made only when stdout and stderr are a terminal, so a run logging to a file prints no address that could be claimed. `boot_backend` runs uvicorn with `--reload`: the reloader keeps the code in its environment and each reload starts a worker that may be claimed again (left for the owner).

### agents.py :: run_claude · claude mcp calls go through the family finder on Windows
- refers-to: setup/agents.py :: run_claude, install_claude, check
- kind: security
- logged: v0.18.0 · 2026-12-10

On Windows `claude` is often an npm `.cmd` shim, and a batch file handed to `subprocess.run` is read by cmd.exe with the launcher path and server words unchecked. `run_claude` gives the words to the backend's `agent_lookup.start_argv` (finder 1.2.0) first: a shim starts its node script directly, and any other batch file passes cmd.exe only with words it keeps unchanged, a spaced path by its short name. On macOS and Linux the words run as before.

### build_android, android_wheels.py, notices_android.py · the Android build (contract C5)
- refers-to: setup/build_android; setup/android_wheels.py :: LOCAL, build; setup/notices_android.py; setup/licence_texts_android/
- kind: feat
- logged: v0.19.0 · 2026-12-15

FormPDF's five steps with FormCite's names. `android_wheels.py` also builds FormCite's own `formcite-style` from `native/formcite-style`, as abi3 and with `--locked`, and stops when its version differs from the pin in `backend/requirements_android.txt`. FormCite has no notices generator for the desktop, so `notices_android.py` stands alone: it reads each installed package's licence files from its dist-info, the kept texts in `licence_texts_android/` for the runtime and the shell, and the window's npm packages.

### agents.py :: install_opencode · OpenCode is the fifth client
- refers-to: setup/agents.py :: CLIENTS, opencode_config, install_opencode, check
- kind: feat
- logged: v0.19.0 · 2026-12-15

OpenCode keeps MCP servers in `~/.config/opencode/opencode.json` (or under `XDG_CONFIG_HOME`) as `mcp.servers.[name]` with `type: local` and the command as a list. An entry FormCite did not write is left alone, the file is backed up before a change, and the skill goes to `~/.agents/skills` as for Codex and Cursor.

### formcite, formcite.bat, agents.py · run mcp is the family's command
- refers-to: formcite :: the `run mcp` line, case arm `mcp|--mcp`; formcite.bat :: `:run`; setup/agents.py :: server_args, runs_mcp, ours, ours_opencode
- kind: feat
- logged: v0.20.0 · 2026-12-21

Every Form app now answers `[program] run mcp`; `mcp` and `--mcp` stay. The launchers start `formcite_engine.py mcp` instead of `app.mcp.stdio`, so a checkout and an installed engine go through the same door and both know `--check`. `agents install` writes the new words, and an entry FormCite wrote with the old ones is still known as its own and is updated.

### agents.py :: sync, manifest_text, launch_line · agents/manifest.json
- refers-to: setup/agents.py :: MANIFEST, DOCK, launch_line, skill_entries, manifest_text, sync; agents/manifest.json; .github/workflows/ci.yml :: engine
- kind: feat
- logged: v0.20.0 · 2026-12-21

FormPortal and FormMCP read how to start an app's tools from this file, and FormCite had none (the v0.6.0 note above left it out). The tool names come from `tools.listing(False)`, because the launch line starts the read-only server and that is what it lists; the write tools appear only with `--allow-write`, so naming them here would promise more than the line gives. The launch line is written only when `tauri.conf.json` bundles the engine and its entry file answers the MCP words. `sync --check` fails when the file is out of step, and CI runs it.

### freeze_backend.bat · the Windows engine is one folder
- refers-to: setup/freeze_backend.bat :: `--onedir --contents-directory`, the xcopy; src-tauri/tauri.windows.conf.json
- kind: fix
- logged: v0.20.0 · 2026-12-21

A one-file engine unpacks itself into `%TEMP%` at every start, and an antivirus that reads each file as it lands can hold it past the window's 90 seconds. The engine is now `formcite-engine.exe` beside a folder `formcite-engine-files`, as FormWav does; the program is still the Tauri sidecar and the folder is a bundle resource, which Windows installs beside it. The self check runs on `dist-engine`, where the folder is beside the program. The bash script's Windows branch still makes one file: the release build goes through the `.bat`. Linux and macOS are unchanged. Read, not run: there is no Windows here.
