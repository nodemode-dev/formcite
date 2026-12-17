# Citation Styles

FormCite formats citations and bibliographies through one style-engine interface. The only backend today is Hayagriva (the Rust citation library from the Typst project), pinned at `=0.10.1` and compiled with pyo3 and maturin into a Python extension module named `formcite_style`. Callers reach it only through `app.style.get_engine()`. The full reference is `docs/STYLE_ENGINE.md` and `docs/STYLE_ENGINE_BUILD.md`; the services and routes are in `docs/FORMATTING.md`.

## Layout

| Path | What lives there |
|---|---|
| `native/formcite-style/src/lib.rs` | The Rust module over Hayagriva |
| `native/formcite-style/Cargo.toml`, `native/formcite-style/Cargo.lock`, `native/formcite-style/pyproject.toml` | The pinned build (`--locked`) |
| `backend/app/style/engine.py` | The `StyleEngine` protocol |
| `backend/app/style/hayagriva_engine.py` | The Hayagriva backend |
| `backend/app/style/regression/` | The regression set (`citations.json` and custom styles), run by `python -m app.style.regression.run` |
| `backend/app/services/formatting.py` | The formatting service the window, the CLI, the cite service and MCP call |
| `templates/styles/` | Bundled CSL style files |
| `setup/build_style` | Installs a prebuilt wheel when one is found, else builds from source with Rust (`--from-source`, `--wheel`, `--dev`, `--soft`) |

## How it works

At install, `setup/build_style` looks for a prebuilt `formcite_style` wheel (a build's dist folder, a wheels folder, or `FORMCITE_STYLE_WHEELS`); without one it builds the module with Rust. Without the module the engine still runs, and every formatting request is refused with "The citation style engine is not installed: run ./formcite install (setup/build_style --from-source builds it with Rust)." The window's and the command line's formatting route answers that with status 422 (`backend/app/routers/format.py`); the cite service answers 503 (`backend/app/routers/cite_read.py`). The README speaks of 503 for both.

CI's `style` job builds the locked release wheel on macOS (arm64 and x64), Linux (x64 and arm64) and Windows (x64), installs it, runs the regression set against it, and keeps the wheel as an artifact.

## The contract

1. The Hayagriva version moves only with the regression set run and its results recorded in `docs/STYLE_ENGINE.md`; 0.9.0 and 0.10.0 renamed bundled styles.
2. The release build is not stripped: a stripped build failed to load on macOS (`native/formcite-style/HASHOUT_LOG.md`).
3. Callers use `app.style.get_engine()`, never the module directly, so a second backend can be added behind the same protocol.

## Gotchas

- The window's Copy Citation and Copy Bibliography Entry use the first common style the engine lists; the window has no style picker yet (a known gap). The command line, the cite service and MCP take a `style` argument.

## Related

[[Engine]] · [[Manual-Citations-and-Reading]]
