# NOTICE · formcite

formcite is GPL-3.0-only, Copyright (C) 2026 NodeAgentc, Inc. Every dependency, binary, font, model or data file gets a row here before it is used.

## Ported code

A file brought over from another Form repository gets a row here with its source, that source's license and version, and what came over. Both sources belong to the same owner.

| Source | License | What came over |
| --- | --- | --- |
| formtxt v0.38.0 (`nodemode-dev/formtxt`) | Apache-2.0 | `backend/`: the engine entry, `app/main.py`, `app/core/` (config, runtime, startup, local_guard, window_key), the system router, `boot_backend`, `oc_install` and the requirements files, reduced to a skeleton and renamed; the one-time launch code in `window_key.py` is new. `frontend/`: `vite.config.ts`, `tsconfig.json`, `package.json`, `src/io/api.ts`, `src/io/window-key.ts`, `boot_frontend.bat`. The root launcher, installer and `build_app`, and the `setup/` suite, renamed, with the feature commands removed. `src-tauri/`: the whole shell (configuration, capabilities, entitlements, `build.rs` and the eight Rust sources), renamed, with the launch code added |
| formsubstrate v0.25.4 (`nodemode-dev/formsubstrate`) | GPL-3.0-only | `frontend/`: `index.html` (critical style and theme boot), `public/splash.html` (removed in 0.13.9, replaced by `public/splash/index.html`), `src/ui/dom.ts`, `src/ui/icons.ts`, `src/ui/themes.ts`, `src/ui/toast.ts`, the shell styles (`tokens`, `shell`, `light-mode`, `scrollbars`), `oc_install` and `boot_frontend`, all reduced. formsubstrate's own notice credits formvis (Apache-2.0, same owner) as the origin of these shell files. Also `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `SECURITY.md`, `.github/` and `.claude/settings.json`, rewritten for this repository |
| formDAM v1.32.0 (`nodemode-dev/formDAM`) | Apache-2.0 | Patterns, adapted and not copied: the registry of libraries (`backend/app/libraries.py`) and the copy, move or reference import with SHA-256 (`services/libraryfs.py`) behind `backend/app/store/libraries.py` and `files.py`; the connection set-up and saved searches kept as rules in JSON behind `backend/app/store/db.py` and `searches.py` |
| formvfx v0.60.0 (`nodemode-dev/formvfx`) | Apache-2.0 | The way a Rust crate is built into a Python module (`native/fvx-core` and `setup/build_native`), followed in `native/formcite-style` and `setup/build_style`; rewritten, not copied |
| formtxt v0.38.0 (`nodemode-dev/formtxt`), since 0.6.0 | Apache-2.0 | `setup/agents.py`: the install half of FormTxt's `setup/agents.py` (the four agent clients, each config file's format, the timestamped backup, the skill copy), rewritten from it with the sync, manifest and dock parts left out. `backend/app/mcp/stdio.py`: the shape of FormTxt's `setup/mcp_stdio.py` (one JSON-RPC message a line, logs on stderr, the parse error), with the library opened in-process instead of forwarding to a running engine |
| form.md (`nodemode-dev/form.md`) at its `main` of 2026-11-27, since 0.11.0 | Apache-2.0 | The pre-paint theme script in `frontend/index.html`, adapted to FormCite's stored key |
| form.md (`nodemode-dev/form.md`) at its `main` of 2026-11-27, since 0.12.0 | Apache-2.0 | The theme values in `frontend/src/styles/themes.css` and the theme picker's shape in `frontend/src/ui/themes.ts` and `ui/preferences.ts`, from `web/src/ui/theme/tokens.css`, `web/src/ui/theme.ts` and `web/src/ui/preferences.ts`. The live dot and version in the sidebar head, from `web/index.html`, `web/src/styles/pages.css` and `web/src/ui/status.ts`. The splash card in `frontend/public/splash/index.html`, from `src-tauri/splash/index.html`. The Add dialog's structure, after the patterns in `web/src/styles/overlays.css`, `web/src/styles/panels.css` and `web/src/ui/dialog.ts` |
| FormPortal (`nodemode-dev/formportal`) at its `main` of 2026-11-27, since 0.12.0 | See that repository's `LICENSE`; same owner | Theme values in `frontend/src/styles/themes.css`, from `design/tokens.css` and `frontend/src/extensions/theme/index.ts` |
| FormLedger v0.11.0 (`nodemode-dev/formledger`), since 0.12.0 | Apache-2.0 | The splash card's shape, from `src-tauri/splash/index.html`, and the shape of `src-tauri/src/reveal.rs` |
| FormLedger v0.10.0 (`nodemode-dev/formledger`), since 0.11.0 | Apache-2.0 | The token names and values for the dark and light themes in `frontend/src/styles/tokens.css` |
| formcompiler and formslot (`nodemode-dev/formcompiler`, `nodemode-dev/formslot`) at their `main` of 2026-11-27, since 0.11.0 | GPL-3.0-only | Patterns, adapted and not copied: the registry entry shape of `apps/formrig.json` behind `packaging/formcompiler/apps/formcite.json`, the five build runners in the `style` CI job, and the prebuilt-before-source order of formslot's installer in `setup/build_style` |
| FormVis 2.9.0 (`nodemode-dev/formvis`), with FormDeck (`nodemode-dev/formdeck`) as the second reference, since 0.15.0 | Apache-2.0 | `frontend/src/dock/`: the shared agent dock module 2.2.1, every file byte for byte as its `MANIFEST.json` lists them (the module is the same in every app). Written for FormCite, after FormDeck's and FormVis's adapters: `frontend/src/dock-adapter.ts`, `frontend/src/styles/dock-tokens.css`, `frontend/src/styles/terminal.css`. Rewritten for FormCite from FormVis's `backend/app/services/terminal.py`, `services/agent_programs.py`, `services/claude_code.py` and `routers/terminal.py`: `backend/app/services/terminal.py`, `backend/app/services/agent_programs.py`, `backend/app/routers/dock.py` |

## Third-party software

Each component gets a row here with its license and its use before it is added.

| Component | License | Use |
| --- | --- | --- |
| fastapi 0.141.1, with starlette and pydantic | MIT | engine |
| uvicorn 0.53.0 | BSD-3-Clause | engine |
| pypdf 7.2.0, pinned exactly; it pulls in no other package | BSD-3-Clause, read from the installed package's metadata and license file (Copyright (c) 2006-2008, Mathieu Fenniak, and later contributors) | reading a PDF's metadata and the text of its first pages to find an identifier |
| ptyprocess 0.7.0, pinned exactly, on macOS and Linux; it pulls in no other package | ISC, read from the wheel's license file (Copyright (c) 2013-2014, Pexpect development team; Copyright (c) 2012, Noah Spurrier) | the terminals of the agent dock, since 0.15.0 |
| pywinpty 3.0.5, pinned exactly, on Windows only; its wheel carries `winpty.dll` (winpty, MIT) and `conpty.dll` (Microsoft, MIT) | MIT, read from the wheel's metadata and license file | the terminals of the agent dock on Windows, since 0.15.0 |
| @xterm/xterm 6.0.0 and @xterm/addon-fit 0.11.0, pinned exactly, the same versions as FormVis and FormDeck; they pull in no other package | MIT, read from each installed package's license file (Copyright (c) 2017-2019, The xterm.js authors; 2014-2016, SourceLair Private Company; 2012-2013, Christopher Jeffrey) | the terminal emulator in the agent dock, loaded when the first terminal tab opens, since 0.15.0 |
| hayagriva 0.10.1, pinned exactly, with its style parser citationberg | MIT OR Apache-2.0 | the citation style engine, built into the Python module `formcite_style` |
| The other crates in `native/formcite-style/Cargo.lock` (pyo3 0.29, serde, serde_json and the rest) | MIT OR Apache-2.0 for most; Unicode-3.0, MIT, Apache-2.0, BSD-2-Clause, Unlicense OR MIT and 0BSD OR CC0-1.0 for the others; `target-lexicon` is Apache-2.0 WITH LLVM-exception and is used at build time only. The full list is in `docs/STYLE_ENGINE.md` | the citation style engine |
| Citation Style Language styles and locales, as bundled inside hayagriva | CC BY-SA 3.0 Unported, by the CSL project and its contributors (citationstyles.org); shipped unmodified, with each style's author and contributor metadata kept | the citation styles the engine renders |
| maturin | a build tool; its license has not been read for this repository yet | building the style engine; not shipped |
| typescript 7.0.2 | Apache-2.0 | building the window; not shipped |
| vite 8.3.5 and what it pulls in (rolldown, postcss and others: MIT; lightningcss: MPL-2.0; picocolors: ISC; source-map-js: BSD-3-Clause; tslib: 0BSD) | MIT | building the window; not shipped |
| @tauri-apps/api 2.12.5, pinned exactly; it pulls in no other package | Apache-2.0 OR MIT, read from the installed package's metadata | the macOS system menu in the desktop window (`frontend/src/ui/native-menu.ts`); loaded only inside the desktop shell, since 0.15.0 |
| Tauri 2 with tauri-plugin-shell and tauri-plugin-dialog, fontdb, regex, serde, serde_json, windows-sys, objc2 and its companions | the same crates formtxt's shell uses; their licenses have not been read for this repository yet | desktop shell, which has not been compiled yet |

The window's runtime dependencies are @tauri-apps/api, for the macOS system menu, and @xterm/xterm with @xterm/addon-fit, for the agent dock's terminals; it uses the system font stack.
