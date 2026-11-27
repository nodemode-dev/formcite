# NOTICE · formcite

formcite is GPL-3.0-only, Copyright (C) 2026 NodeAgentc, Inc. Every dependency, binary, font, model or data file gets a row here before it is used.

## Ported code

A file brought over from another Form repository gets a row here with its source, that source's licence and version, and what came over. Both sources belong to the same owner.

| Source | Licence | What came over |
| --- | --- | --- |
| formtxt v0.38.0 (`nodemode-dev/formtxt`) | Apache-2.0 | `backend/`: the engine entry, `app/main.py`, `app/core/` (config, runtime, startup, local_guard, window_key), the system router, `boot_backend`, `oc_install` and the requirements files, reduced to a skeleton and renamed; the one-time launch code in `window_key.py` is new. `frontend/`: `vite.config.ts`, `tsconfig.json`, `package.json`, `src/io/api.ts`, `src/io/window-key.ts`, `boot_frontend.bat`. The root launcher, installer and `build_app`, and the `setup/` suite, renamed, with the feature commands removed. `src-tauri/`: the whole shell (configuration, capabilities, entitlements, `build.rs` and the eight Rust sources), renamed, with the launch code added |
| formsubstrate v0.25.4 (`nodemode-dev/formsubstrate`) | GPL-3.0-only | `frontend/`: `index.html` (critical style and theme boot), `public/splash.html`, `src/ui/dom.ts`, `src/ui/icons.ts`, `src/ui/themes.ts`, `src/ui/toast.ts`, the shell styles (`tokens`, `shell`, `light-mode`, `scrollbars`), `oc_install` and `boot_frontend`, all reduced. formsubstrate's own notice credits formvis (Apache-2.0, same owner) as the origin of these shell files. Also `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `SECURITY.md`, `.github/` and `.claude/settings.json`, rewritten for this repository |

## Third-party software

Each component gets a row here with its licence and its use before it is added.

| Component | Licence | Use |
| --- | --- | --- |
| fastapi 0.141.1, with starlette and pydantic | MIT | engine |
| uvicorn 0.53.0 | BSD-3-Clause | engine |
| typescript 7.0.2 | Apache-2.0 | building the window; not shipped |
| vite 8.3.5 and what it pulls in (rolldown, postcss and others: MIT; lightningcss: MPL-2.0; picocolors: ISC; source-map-js: BSD-3-Clause; tslib: 0BSD) | MIT | building the window; not shipped |
| Tauri 2 with tauri-plugin-shell and tauri-plugin-dialog, fontdb, regex, serde, serde_json, windows-sys, objc2 and its companions | the same crates formtxt's shell uses; their licences have not been read for this repository yet | desktop shell, which has not been compiled yet |

The window has no runtime dependency and uses the system font stack.
