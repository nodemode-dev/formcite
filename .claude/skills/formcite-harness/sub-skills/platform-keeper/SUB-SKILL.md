---
name: formcite-platform-keeper
description: "Keeps FormCite's Android app, language model providers, Assistant, agent dock entries, menus and titlebar working when the formcite repository changes. Use when a task touches android/, setup/build_android, setup/android_wheels.py, setup/notices_android.py, backend/formcite_android.py, backend/requirements_android.txt, the provider setting or keys (backend/app/services/providers.py, routers/providers.py, frontend/src/io/providers.ts, ui/pref-providers.ts), the Assistant dock tab (ui/assistant.ts), the Termux tab (ui/termux.ts, ui/android.ts), the agent programs (OpenCode, Ollama, Grok Build), the command list behind the menus, the own titlebar on Windows and Linux (ui/titlebar.ts, src-tauri/src/titlebar.rs) or the macOS menu bar (ui/native-menu.ts). Not for using FormCite on a library."
license: GPL-3.0-only
metadata:
  author: nodemode-ai
  compiled: "2026-12-15"
  version: "0.19.0"
---

# formcite-platform-keeper

The Android app, the providers and the titlebar follow the Form family's sprint contracts. Read the parent `formcite-harness` skill first; the rules of the build apply here unchanged.

## Android

| Part | Where | Keep true |
| --- | --- | --- |
| Shell | `android/app/src/main/java/ai/nodemode/formcite/` | FormPDF's frame: `MainActivity`, `Engine`, `Files` with `Secrets`, `FormciteApp`. `minSdk 34`, `targetSdk 35`, `arm64-v8a`, application id `ai.nodemode.formcite` |
| Shared files | `Termux.kt`, `EngineProvider.kt` | copied from the family unchanged except the package line. No custom permission in the manifest. `EngineProvider.clear()` on stop, failed start and unexpected exit |
| Engine | `backend/formcite_android.py` | starts uvicorn in a thread on a free loopback port and answers the address and the window key; `FORMCITE_PLATFORM=android` |
| Window | staged as `formcite_res/frontend_dist` | the app injects `window.__FORMCITE_WINDOW_KEY` and `window.__FORM_PLATFORM__` (`desktop`, `tablet`, `phone`) for the engine's origin only |
| File types | manifest VIEW and SEND | BibTeX, RIS, CSL JSON and shared text; each arrives in `files/FormCite/Inbox` and is imported by path |
| Packages | `backend/requirements_android.txt` | pydantic-core and `formcite-style` are built by `setup/android_wheels.py`; the `formcite-style` pin equals `native/formcite-style/pyproject.toml` |

Build with `setup/build_android [version]` to `release-dist/formcite-[version]-android-arm64.apk`. Notes in `android/HASHOUT_LOG.md`.

## Providers and the Assistant

- Stored in `window-look.json` in the data folder under `providers` and `assistant` (`look_store.kept` and `keep`). Nine presets plus your own; OpenCode at `https://opencode.ai/inference/openai/v1` (a stored `/zen/v1` keeps working), OpenCode Go at `https://opencode.ai/zen/go/v1`.
- Keys follow contract C5's key storage rule: the system keychain through `keyring` first; only without one, AES-GCM in `provider-keys.sealed` (0600, data folder) with its key in the user config folder, never beside it; on Android the data key comes from the Android Keystore and a failed unwrap stops the engine start. A file that will not open is an error, never empty, and is never overwritten. Keys go only to the provider's own address, over https or to loopback.
- The Assistant is a dock tab, off by default. It sends the window's described commands (`frontend/src/engine/bridge.ts`, `offered`) as tools and runs each tool call with `runBridged`.

## Agent dock

Programs: Claude Code, Codex, OpenCode, Grok Build, Cursor, Antigravity, Ollama (`backend/app/services/agent_programs.py`). The shared finder `agent_lookup.py` and the dock module in `frontend/src/dock/` are hash-locked: extra programs and names are added at run time with `agent_lookup.register`, never by editing them. On Android the dock shows only the Assistant and Termux Agents tabs.

## Menus and titlebar

- One command list: `frontend/src/ui/menus.ts` (`ENTRIES`, `MENUS`) over the engine's command registry, used by the in-window menu bar, the macOS menu bar, shortcuts and the Assistant.
- macOS: the global menu bar only; the boot script in `frontend/index.html` sets `data-fc-menubar="native"` before the first paint and never draws menus in the window.
- Windows and Linux: `decorations(false)`, and the page draws icon, menus, title, minimize, maximize and close, with resize edges (`data-fc-frame="own"`).
- Linux's "Use the desktop's titlebar" is `titlebar: "desktop"` in `window-look.json`; the shell reads it in `src-tauri/src/titlebar.rs` before it builds the window.
- Android: no titlebar; the whole menu row on every form factor, scrolling sideways when narrow.
