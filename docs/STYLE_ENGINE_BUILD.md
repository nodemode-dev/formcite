# Building the style engine

FormCite formats citations with `formcite_style`, a Rust module in `native/formcite-style` that wraps Hayagriva (pinned `=0.10.1`) and is loaded by the Python engine through pyo3. A person who installs a release never needs Rust: the module is built once per platform by the release build and shipped inside the frozen engine.

## What is prebuilt, for which platforms

The module targets pyo3's stable ABI (`abi3-py310` in `native/formcite-style/Cargo.toml`), so one wheel per platform serves every supported Python (the engine needs 3.12 or newer). The wheel's version is the crate's, which moves with the app's version at each release: a Linux x64 build at 0.14.0 gave `formcite_style-0.14.0-cp310-abi3-manylinux_2_34_x86_64.whl` (an earlier one at 0.10.0 was 2,141,532 bytes); the glibc tag follows the machine that built it.

| Platform | Runner (as formcompiler names it) | In a release | In CI |
| --- | --- | --- | --- |
| macOS arm64 | `macos-latest` | inside the app's `Resources/engine` | wheel built and gated |
| macOS x64 | `macos-15-intel` | inside the app's `Resources/engine` | wheel built and gated |
| Windows x64 | `windows-latest` | inside `formcite-engine-x86_64-pc-windows-msvc.exe` | wheel built and gated |
| Linux x64 | `ubuntu-22.04` | inside `formcite-engine-x86_64-unknown-linux-gnu` | wheel built and gated |
| Linux arm64 | `ubuntu-22.04-arm` | not yet released | wheel built and gated |

## How a release is built

formcompiler builds FormCite in contract mode (the proposed entry is `packaging/formcompiler/apps/formcite.json`): `./formcite install`, `./formcite install-desktop`, then `./formcite desktop build --config <file>`, or the same through `formcite.bat` on Windows. Every platform builds on its own runner, because the engine carries native code.

`desktop build` calls `setup/freeze_backend`, which first runs `setup/build_style --wheel`:

1. `maturin build --release --locked --out dist` in `native/formcite-style`, so the committed `Cargo.lock` is used as it is.
2. The wheel is installed into `backend/venv` in place of any other copy of the module.
3. The regression gate runs (below). A failure stops the build.

PyInstaller then freezes the engine with `--hidden-import formcite_style`, because the engine imports the module by name at first use and PyInstaller would not see it otherwise. `FORMCITE_STYLE_KEEP=1` skips the rebuild and freezes the module already in the venv.

## How a person's install finds it

`./formcite install` (`setup/install_all`) installs the backend, then runs `setup/build_style --soft`, which looks for a wheel in this order and installs the first one pip accepts for the platform and Python:

1. the folder named by `FORMCITE_STYLE_WHEELS`
2. `wheels/` beside the app
3. `native/formcite-style/dist/`

With no fitting wheel it builds from source when Rust is installed. With neither, it says so in one line and the install goes on; formatting stays off and the engine answers with: "The citation style engine is not installed: run ./formcite install (setup/build_style --from-source builds it with Rust)." The window's format routes return that sentence with 422, the cite service with 503.

## Building from source

For developers, with Rust from https://rustup.rs:

```
./formcite install --from-source     # the whole install, style engine built with maturin develop
setup/build_style --from-source      # only the style engine (--dev for a debug build)
setup/build_style --wheel            # a release wheel, installed and gated
```

`setup\build_style.bat` takes the same flags on Windows.

## The regression gate

`python -m app.style.regression.run`, from `backend/`, renders the cases in `backend/app/style/regression` (nine styles in en-US, APA in de-DE, Chicago author-date in fr-FR, and one custom CSL style: twelve in all) and compares each with its file in `expected/`. Each prints `PASS` or `FAIL` with the number of changed lines, and any failure exits 1. It runs:

* in `setup/build_style --wheel`, against the wheel just built, before every freeze, so a release cannot carry a style engine that formats differently;
* in the `style` job of `.github/workflows/ci.yml`, on all five platforms, against a wheel installed into a Python that has no other copy of the module.

A deliberate change in formatting (a Hayagriva update, a new case) means new expected files: `python -m app.style.regression.run --update` writes them (`--diff` shows what changed), and the diff is reviewed in the same change.
