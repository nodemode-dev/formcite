# HASHOUT_LOG · src-tauri · formcite

Living log of all comment content, explainers, rationale, TODOs, & removed (hashed-out) code for the desktop shell side of the repo. Source files stay comment-free per dev-rules `sub-skills/hashout-log/SUB-SKILL.md`; everything they would have said lives here, indexed. This file is also the compressed contextual map of this side: read it first, then edit code surgically.

Current build version: v0.20.0
Last updated: 2026-11-26 (US Eastern) · Tauri 2 shell ported from FormTxt, renamed, launch code added

---

## Org-navi-map

```
src-tauri/
├── Cargo.toml                  crate manifest, deps, release profile
├── build.rs                    Tauri build step, app command manifest
├── tauri.conf.json             app config: splash window, bundle, sidecar
├── tauri.macos.conf.json       macOS override: engine folder as resource
├── entitlements.plist          macOS hardened-runtime entitlements
├── capabilities/
│   └── default.json            window permissions and remote origins
└── src/
    ├── main.rs                 entry: engine start, key read, main window
    ├── engine_start.rs         start failures, log path, launch code
    ├── packaged.rs             finds a packaged engine folder
    ├── reveal.rs               splash timing, show main window
    ├── text_edit.rs            macOS edit actions via NSApplication
    ├── traffic_lights.rs       macOS traffic-light inset, set title
    ├── win_job.rs              Windows job object kills the engine
    └── window_state.rs         saves and restores window place
```

Not in the tree: `binaries/` (engine build output), `gen/`, `target/`. `icons/` is in the tree since v0.5.0 (see bundle.icon below).

---

## Table of contents

- [Cargo.toml](#cargo-toml)
- [build.rs](#build-rs)
- [tauri.conf.json](#tauri-conf-json)
- [tauri.macos.conf.json](#tauri-macos-conf-json)
- [entitlements.plist](#entitlements-plist)
- [capabilities/default.json](#capabilities-default-json)
- [src/main.rs](#src-main-rs)
- [src/engine_start.rs](#src-engine-start-rs)
- [src/packaged.rs](#src-packaged-rs)
- [src/reveal.rs](#src-reveal-rs)
- [src/text_edit.rs](#src-text-edit-rs)
- [src/traffic_lights.rs](#src-traffic-lights-rs)
- [src/win_job.rs](#src-win-job-rs)
- [src/window_state.rs](#src-window-state-rs)

---

## Cargo.toml {#cargo-toml}

### Cargo.toml · [package]
- refers-to: Cargo.toml :: [package]
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Ported from formtxt `src-tauri/Cargo.toml`. Changed name, version 0.1.0, description, authors NodeAgentc, Inc., license GPL-3.0-only. Dependencies and profiles kept as the donor has them. `fontdb` stays because `system_fonts` in main.rs was ported whole.

---

## build.rs {#build-rs}

### build.rs · APP_COMMANDS
- refers-to: build.rs :: APP_COMMANDS
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Verbatim from formtxt. The four names must match the commands in `generate_handler!` in main.rs and the `allow-*` entries in capabilities/default.json.

---

## tauri.conf.json {#tauri-conf-json}

### tauri.conf.json · identity, build, bundle
- refers-to: tauri.conf.json :: productName, identifier, build, bundle
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Ported from formtxt. Changed productName FormCite, version 0.1.0, identifier ai.nodemode.formcite, devUrl http://localhost:5330, splash title, externalBin binaries/formcite-engine, shortDescription, copyright. The splash window loads `splash.html` from the frontend, which must exist in frontend/dist and may define `window.formciteSplashDone` (called from reveal.rs).

### tauri.conf.json · bundle.icon
- refers-to: tauri.conf.json :: bundle.icon
- kind: todo
- logged: v0.1.0 · 2026-11-26

The icon paths are the donor's. The `icons/` folder is not in the repo, so `tauri build` cannot run until the owner supplies the icon set at those paths.

### icons/ · the icon set
- refers-to: icons/32x32.png, icons/128x128.png, icons/128x128@2x.png, icons/icon.png, icons/icon.icns, icons/icon.ico
- kind: explainer
- logged: v0.5.0 · 2026-11-26

The owner supplied the official artwork on 2026-11-26; the six originals (1024 px, with alpha) are in `assets/brand/`. This set is made from `assets/brand/formcite_icon_dark.png` by resizing with a Lanczos filter: 32, 128, 256 (`128x128@2x.png`) and 512 (`icon.png`) px PNGs, `icon.ico` holding 16, 24, 32, 48, 64, 128 and 256 px, and `icon.icns` holding 16 to 1024 px. Nothing was redrawn. `tauri build` has still not been run here, so the set is unproven in a bundle. When the artwork changes, remake every file from the new original rather than editing one.

### tauri.conf.json · bundle.macOS.minimumSystemVersion
- refers-to: tauri.conf.json :: bundle.macOS.minimumSystemVersion
- kind: rationale
- logged: v0.15.0 · 2026-12-01 14:30 EST

`10.13` is the value Tauri 2 used anyway when the field was absent, now written down so that one number is the app's stated minimum. formcompiler's `run_build.py` reads this field and exports it as `MACOSX_DEPLOYMENT_TARGET` for the whole build, so the shell, the maturin wheel of the style engine and the frozen engine are all built against it (the Python 3.12 that `actions/setup-python` installs on macOS is built for 10.13 as well; on Apple silicon every target is raised to 11.0 by the toolchain). The registry's `catalog.minimum_os.macos` says the same.

---

## tauri.macos.conf.json {#tauri-macos-conf-json}

### tauri.macos.conf.json · bundle
- refers-to: tauri.macos.conf.json :: bundle
- kind: rationale
- logged: v0.1.0 · 2026-11-26

Verbatim from formtxt. On macOS the engine ships as a folder resource `engine` instead of a single sidecar binary; packaged.rs finds it at `../Resources/engine/formcite-engine`.

---

## entitlements.plist {#entitlements-plist}

### entitlements.plist · keys
- refers-to: entitlements.plist :: dict
- kind: rationale
- logged: v0.1.0 · 2026-11-26

Verbatim from formtxt. Library-validation off and unsigned executable memory allowed so the bundled engine runtime can load under the hardened runtime.

---

## capabilities/default.json {#capabilities-default-json}

### capabilities/default.json · remote
- refers-to: capabilities/default.json :: remote, permissions
- kind: rationale
- logged: v0.1.0 · 2026-11-26

Verbatim from formtxt. The main window shows a page served by the engine on 127.0.0.1 (or the dev server on localhost), which Tauri treats as remote, so those origins are listed and every app command has an allow permission.

---

## src/main.rs {#src-main-rs}

### src/main.rs · setup, engine start
- refers-to: src/main.rs :: main, setup closure
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Ported from formtxt with names changed. In a release build the shell starts the engine (packaged folder first, else the `formcite-engine` sidecar) with env FORMCITE_ENGINE_PORT=0, FORMCITE_PARENT_PID, FORMCITE_SHELL_PID, FORMCITE_WINDOW_KEY_STDOUT=1 and FORMCITE_LAUNCH_CODE. It reads the engine's stdout and stderr until it sees `http://127.0.0.1:PORT` and `formcite-window-key: KEY` (32 or more of `A-Za-z0-9_-`), then opens the main window at `http://127.0.0.1:PORT/#launch=CODE`. In a debug build it opens devUrl and starts no engine.

### src/main.rs · window key handoff
- refers-to: src/main.rs :: open_main, initialization_script
- kind: warning-context
- logged: v0.1.0 · 2026-11-26

Two paths reach the window. Donor path: the key read from stdout is injected as `window.__FORMCITE_WINDOW_KEY` by an initialization script that only runs on the engine origin. Added path: the launch code rides on the URL fragment and the window may exchange it once at POST /api/window/key. The shell still waits for the stdout key line; an engine that never prints it fails the start after the key wait (10 s).

### src/main.rs · removed FORMTXT_PORT
- refers-to: src/main.rs :: setup closure, engine env
- kind: removed-code
- logged: v0.1.0 · 2026-11-26

```rust
.env("FORMTXT_PORT", "0")
```

Donor set both FORMTXT_PORT and FORMTXT_ENGINE_PORT to 0. FormCite names only FORMCITE_ENGINE_PORT, so the second variable was dropped.

---

## src/engine_start.rs {#src-engine-start-rs}

### src/engine_start.rs · constants
- refers-to: src/engine_start.rs :: APP, SHELL_ENV, PARENT_ENV, DATA_NAME, DATA_ENV, LOG_NAME
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Renamed to FormCite, FORMCITE_*, data folder ~/FormCite, log `Logs/formcite-engine.log` inside it. BUSY_CODE 2 is the exit code the engine uses when another copy holds the data folder. KEY_MARK keeps key lines out of the error dialog tail.

### src/engine_start.rs · launch_code
- refers-to: src/engine_start.rs :: launch_code
- kind: rationale
- logged: v0.1.0 · 2026-11-26

Added. 64 hex chars from four std RandomState SipHash outputs (OS-seeded keys) mixed with time and pid. No new crate. If a crate such as `getrandom` is approved later it can replace this.

### src/engine_start.rs · removed tests module
- refers-to: src/engine_start.rs :: mod tests (end of file)
- kind: removed-code
- logged: v0.1.0 · 2026-11-26

The donor's `#[cfg(test)] mod tests` (four tests on Tail, message sentences, wait text and log_path) was not ported, per the no-tests rule. It lives in formtxt `src-tauri/src/engine_start.rs`.

---

## src/packaged.rs {#src-packaged-rs}

### src/packaged.rs · engine_folder
- refers-to: src/packaged.rs :: ENGINE, engine_folder
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Engine name renamed to formcite-engine. Looks beside the executable in `../Resources/engine` (macOS bundle) then `engine`.

---

## src/reveal.rs {#src-reveal-rs}

### src/reveal.rs · show_main
- refers-to: src/reveal.rs :: show_main, conceal, app_ready
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Splash stays at least 2.6 s; the frontend calls `app_ready` when painted, or a 20 s fallback reveals the window. On macOS the window is built visible with alpha 0 so the page loads before it is shown. Splash hook renamed to `window.formciteSplashDone`.

---

## src/text_edit.rs {#src-text-edit-rs}

### src/text_edit.rs · text_edit
- refers-to: src/text_edit.rs :: text_edit
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Verbatim. Sends undo, redo, cut, copy, paste, selectAll to NSApplication on macOS; a no-op elsewhere.

---

## src/traffic_lights.rs {#src-traffic-lights-rs}

### src/traffic_lights.rs · place
- refers-to: src/traffic_lights.rs :: place, inset
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Verbatim. Moves the macOS window buttons into a 38 px title row 14 px from the left, again 120 ms later because AppKit resets them.

---

## src/win_job.rs {#src-win-job-rs}

### src/win_job.rs · job object
- refers-to: src/win_job.rs :: hold_pid, end
- kind: rationale
- logged: v0.1.0 · 2026-11-26

Verbatim. The engine is put in a kill-on-close job so it dies with the shell on Windows even after a crash.

---

## src/window_state.rs {#src-window-state-rs}

### src/window_state.rs · Place
- refers-to: src/window_state.rs :: load, remember, flush
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Verbatim. Saves position, size and maximized state to `window.json` in the app config folder at most every 2 s and on close; drops a saved place that is off every monitor.

---

## src/reveal.rs, src/main.rs · the splash and the window share one ground {#splash-ground}

### src/reveal.rs · background
- refers-to: src/reveal.rs :: background, DARK, LIGHT; src/main.rs :: open_main
- kind: fix
- logged: v0.12.0 · 2026-11-27

The old `BACKGROUND` (10,10,10) was the family's card color, not this window's: FormCite's pre-paint ground is `#08080a` dark and `#f3f1ed` light. `background` asks the splash window for the system theme and builds the main window on the matching ground, so off macOS (where the window is visible from build) a light system no longer shows a dark frame under a light page. A saved Dark choice on a light system still gets the light ground for that frame; the shell cannot read the page's storage (the page is on 127.0.0.1 at a new port each launch, the splash on the app origin). The splash page moves to `frontend/public/splash/index.html` (see frontend/HASHOUT_LOG.md #src-live-dot-splash); `tauri.conf.json` must point the splash window there. Not compiled: this sandbox has no GTK. Read against FormLedger's `src-tauri/src/reveal.rs` and form.md's, which still use the constant: `WebviewWindow::theme` returns `tauri::Result<tauri::Theme>`, `get_webview_window` needs the `Manager` import already in the file, and `open_main` passes its `&AppHandle`.

---

## src/main.rs, src/engine_start.rs, src/reveal.rs · the first real desktop run {#first-desktop-run}

### src/main.rs · the engine start no longer waits for a printed key
- refers-to: src/main.rs :: setup; src/engine_start.rs :: Wait
- kind: fix
- logged: v0.14.0 · 2026-11-27

The shell, ported from formtxt, waited ten seconds for the engine to print `formcite-window-key: ...` and failed with "it waited 10 seconds for its engine to hand over the key" when it did not. FormCite's engine never prints its key: the window claims it with the launch code the shell already passes in the address (`#launch=`), through `POST /api/window/key`. So the packaged app could not start. The shell now opens the window as soon as the engine says which address it serves on. `Wait::Key`, `KEY_WAIT`, the key pattern and the `FORMCITE_WINDOW_KEY_STDOUT` environment value are gone. Found and proven by the first release build that was ever run (Linux, WebKitGTK 2.52.6, a virtual display, the engine started from source in place of the frozen one): the library window opened with 2,000 items. A debug build is development mode by design (`dev_url`) and opens the dev server address without starting an engine.

### src/reveal.rs · remember_look
- refers-to: src/reveal.rs :: remember_look, show_main
- kind: feature
- logged: v0.14.0 · 2026-11-27

The splash is on the app's own origin and cannot read the engine's saved look, so it only followed the system's light or dark setting. When the window is ready, `remember_look` reads `window-look.json` from the data folder and writes `formcite.theme` and `formcite.look` into the splash's own storage, which the splash page already reads before paint. The next launch's splash opens in the saved theme: seen in Ocean on the second launch after the file was written. The splash is one launch behind a change of theme, by design; nothing is written when the file is missing or unreadable.

## src/main.rs, src/engine_start.rs · the engine's address no longer depends on a console stream {#engine-port-handshake}

### src/engine_start.rs · free_port, announce_when_listening; src/main.rs · setup
- refers-to: src/engine_start.rs :: free_port, announce_when_listening; src/main.rs :: setup, `engine_port`, `FORMCITE_ENGINE_PORT`
- kind: fix
- logged: v0.15.0 · 2026-12-01 15:20 EST

The shell learned the engine's port only from uvicorn's "running on http://127.0.0.1:<port>" line on the engine's stdout or stderr. On Windows the engine is frozen `--noconsole`, and a windowed PyInstaller program can start with `sys.stderr` set to None; `formcite_engine.py` then points it at `os.devnull`, so the line would never reach the shell, and the window would wait out `ADDRESS_WAIT` and report that the engine never said its address. The shell now asks the system for a free loopback port (`free_port`, bind `127.0.0.1:0` and let go), passes it as `FORMCITE_ENGINE_PORT` where it passed `"0"`, and a small thread (`announce_when_listening`) tries a TCP connect to it every 100 ms until `Wait::Address.limit()`; when the engine accepts, it puts the same address line into the event channel the engine's output already feeds, so the rest of the start (the launch code, the window, the failure dialog with the engine's last lines) is unchanged. Whichever comes first, the printed line or the connect, gives the same port. If no free port can be found the shell passes `0` as before and relies on the printed line. A port taken by another program between the shell's check and the engine's bind makes the engine stop with its bind error, which the existing "stopped before the window could open" dialog shows. Asked for by the lead; FormVis still reads the printed line only.

## windows/hooks.nsh, tauri.conf.json · the Windows installer stops the engine first {#installer-engine-stop}

### windows/hooks.nsh · NSIS_HOOK_PREINSTALL, NSIS_HOOK_PREUNINSTALL
- refers-to: windows/hooks.nsh; tauri.conf.json :: bundle.windows.nsis.installerHooks, bundle.externalBin
- kind: fix
- logged: v0.18.0 · 2026-12-10

FormCite ships its engine as a separate program (`formcite-engine.exe`, the `externalBin` sidecar, or `engine/formcite-engine.exe` in a folder build, the same name either way), which keeps running while the window is open and can outlive it for a moment. An installer that replaces or removes its files while it runs stops with a "file in use" error. `windows/hooks.nsh` gives NSIS a pre-install and a pre-uninstall step that run `"$SYSDIR\taskkill.exe" /F /T /IM formcite-engine.exe` (the system's own copy, by full path), drop its exit code (none running is fine) and wait 800 ms for the files to be let go, as formpdf does; `bundle.windows.nsis.installerHooks` names the file. Not run: no Windows installer is built here.

## src/system_wayland.rs, src/main.rs · the AppImage uses the system's Wayland libraries {#system-wayland}

### src/system_wayland.rs · use_system_wayland
- refers-to: src/system_wayland.rs (whole file); src/main.rs :: main, `mod system_wayland`
- kind: fix
- logged: v0.18.0 · 2026-12-10

Copied from the family reference (FormVis 2.10.1), with `FORMCITE_BUNDLED_WAYLAND` and the `formcite:` message. The AppImage carries the build machine's libwayland copies; on a newer desktop the system's Mesa EGL driver needs the newer one, and WebKitGTK stopped at start with `EGL_BAD_PARAMETER`. Inside an AppImage the shell starts itself once more with the system's copies in `LD_PRELOAD` when they are there, so the web view's processes inherit them; `FORMCITE_BUNDLED_WAYLAND=1` keeps the AppImage's own. It is the first call in `main()` on Linux, before anything else starts. deb, rpm and Flatpak builds are not inside an AppImage and are not affected. Not run here: a real Wayland desktop.

## src/desktop_entry.rs, src/main.rs · the AppImage adds itself to the applications menu {#desktop-entry}

### src/desktop_entry.rs · sync, status, set_enabled; src/main.rs · DESKTOP, desktop_entry_status, desktop_entry_set
- refers-to: src/desktop_entry.rs (whole file); src/main.rs :: DESKTOP, desktop_entry_status, desktop_entry_set, setup, invoke_handler; build.rs :: APP_COMMANDS; capabilities/default.json :: allow-desktop-entry-status, allow-desktop-entry-set
- kind: explainer
- logged: v0.18.0 · 2026-12-10

Copied from the family reference. Run as an AppImage, the shell writes `~/.local/share/applications/ai.nodemode.formcite.desktop` (or under `XDG_DATA_HOME`) with the AppImage's path, copies its icons into the person's hicolor theme and keeps the entry pointing at the AppImage when the file moves; `desktop-entry-off` in the config folder turns it off. `sync` runs first in `setup`, after `system_wayland` has restarted the process if it had to, so it writes once. deb and rpm install their own entry and are not inside an AppImage, so nothing happens there. The two commands are registered on every system and allowed in the capability; off Linux they answer `{ "outcome": "none", "appimage": false, "enabled": false, "path": "" }`, so the window needs no platform test. Categories `Office;Education;Science;`, the comment is the catalogue summary. Not run here: a real desktop session.

## src/ui_scale.rs, src/main.rs · interface size as the window's page zoom {#ui-scale}

### src/ui_scale.rs · apply, ui_scale_get, ui_scale_set
- refers-to: src/ui_scale.rs (whole file); src/main.rs :: open_main on_page_load, invoke_handler; build.rs :: APP_COMMANDS; capabilities/default.json :: allow-ui-scale-get, allow-ui-scale-set, core:webview:allow-set-webview-zoom
- kind: explainer
- logged: v0.18.0 · 2026-12-10

Copied from the family reference. The interface size is the web view's own page zoom, so text stays sharp and each monitor's system scaling still applies on top. It is kept in `ui-scale.json` in the config folder, not in the page's storage: the window's origin is `127.0.0.1` on a port that changes every launch, so its `localStorage` does not last. `apply` runs from the main window's `on_page_load` (before the traffic-light placement already there), so a launch or a reload never paints at the wrong size first. The two commands are allowed in the capability, with the core permission for `set_webview_zoom`.

### src/titlebar.rs · decorated, desktop
- refers-to: src/titlebar.rs; src/main.rs :: open_main decorations; capabilities/default.json :: core:window:allow-start-resize-dragging
- kind: feat
- logged: v0.19.0 · 2026-12-15

Contract C4: the main window has no system frame on Windows and Linux, because the page draws FormCite's own titlebar. Linux's "Use the desktop's titlebar" is read here from `titlebar` in the data folder's `window-look.json`, the file the engine keeps the look in and writes into the page, before the window is built, so the frame never changes after it shows and the page always draws to match. macOS keeps its frame and traffic lights. The page's resize edges need `start-resize-dragging`; the other window permissions were already granted.

### src/window_store.rs, src/main.rs :: open_main, src/reveal.rs · the window's own storage lasts
- refers-to: src/window_store.rs (from FormPath); src/main.rs :: open_main; build.rs :: APP_COMMANDS; capabilities/default.json :: allow-window-store-set; src/reveal.rs
- kind: fix
- logged: v0.20.0 · 2026-12-21

The page's localStorage belongs to its port and the engine takes a new one at each start, so the side panel's width, the dock's size, the folded settings rail and the place of the Preferences window were lost. The script puts the saved entries back before any page script and copies every later change to `window-store.json` in the config folder. The look still comes from the engine's `window-look.json`, which the page applies after. No secret is in localStorage: the window key is kept in memory and session storage only. `remember_look` in `reveal.rs` left with the themed splash.
