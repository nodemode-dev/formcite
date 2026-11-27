# Style engine

FormCite formats citations and bibliographies through one style-engine interface. The only backend today is Hayagriva, the Rust citation library from the Typst project, compiled into a Python extension module named `formcite_style`. Nothing in the engine registers the style engine yet: no router calls it, and the engine boots whether or not the module is built.

## Status of the dependency (checked 2026-11-26, US Eastern)

| Fact | Finding | Source |
|---|---|---|
| Newest released version | `0.10.1`, published 2026-06-14; also the newest stable version, not yanked | crates.io API, `https://crates.io/api/v1/crates/hayagriva` (`max_stable_version` and `newest_version` both `0.10.1`) |
| Previous release | `0.10.0`, published 2026-06-05 | same |
| Licence field | `MIT OR Apache-2.0` for 0.10.1 and 0.10.0 (and every release back to 0.8.0) | same |
| 0.10.1 changes | one fix: citation number offsetting for sorted bibliographies (#487) | `CHANGELOG.md` on the `main` branch of `github.com/typst/hayagriva` |
| Did 0.10.0 rename a bundled style | Yes. Its notes mark a **breaking change**: `council-of-science-editors-author-date` became `cse-name-year`, `council-of-science-editors-brackets` became `cse-citation-sequence-brackets-8th-edition`, `modern-humanities-research-association-notes` became `mhra-notes`, `vancouver` became `nlm-citation-sequence`, `vancouver-superscript` became `nlm-citation-sequence-superscript`; `modern-language-association-8th-edition` was removed; the notes say the old names are deprecated but still available | same |
| Earlier renames | 0.9.0 also renamed `chicago-fullnotes` to `chicago-notes` and `modern-humanities-research-association` to `modern-humanities-research-association-notes`, old names kept as deprecated aliases | same |

So the owner's report holds: Hayagriva is still `0.x`, 0.10.0 renamed (several) bundled styles, and 0.9.0 did so too. Both sources are the project's own (its registry entry and its repository); no independent second source exists for release metadata of this kind.

## The pinned version

`native/formcite-style/Cargo.toml` pins `hayagriva = "=0.10.1"` with `default-features = false` and the features `archive` (bundled styles and locales) and `csl-json` (CSL-JSON input). `Cargo.lock` is committed and `setup/build_style` builds with `--locked`, so the transitive set is fixed too.

Why 0.10.1: it is the newest release, it already carries the 0.10.0 style renames (so FormCite starts on the new names instead of migrating later), and its only change over 0.10.0 is a bug fix in citation numbering, which matters for numeric styles such as IEEE.

## The interface

`backend/app/style/engine.py` defines the `StyleEngine` protocol:

| Member | Meaning |
|---|---|
| `name` | backend name, `hayagriva` |
| `available()` | true when the backend can render on this machine |
| `unavailable_reason()` | one plain sentence when it cannot, else `None` |
| `version()` | backend version string, e.g. `hayagriva 0.10.1`, or `None` |
| `styles()` | style names the backend accepts (93 names in 0.10.1, aliases included) |
| `render(style, items, citations, locale="en-US")` | returns a dict, see below |

`get_engine()` in `backend/app/style/__init__.py` returns the one shared engine. `HayagrivaEngine` imports `formcite_style` on first use, never at import time. When the module is missing, `available()` is false, `styles()` is empty, and `render` raises `StyleEngineUnavailable` with the sentence: "The citation style engine is not built on this machine; run ./setup/build_style to build it."

Input: `items` is a list of CSL-JSON items (each with an `id`). `citations` is a list of `{"items": [{"id": ..., "locator": "207", "label": "page"}]}`; `locator` and `label` are optional, `label` defaults to `page` and takes CSL locator names (`chapter`, `section`, and so on).

Output:

```json
{
  "engine": "hayagriva 0.10.1",
  "style": "apa",
  "locale": "en-US",
  "citations": [{"text": "(Quillfeather, 2019)", "html": "(Quillfeather, 2019)"}],
  "bibliography": [{"id": "book-quillfeather", "text": "...", "html": "..."}]
}
```

The bibliography lists every item passed in, cited or not, in the style's order. HTML is the simple inline markup Hayagriva writes (`<span style="font-style: italic;">` and the like).

## Building

`./setup/build_style` (or `setup\build_style.bat`) activates `backend/venv`, installs `maturin` into it if absent, and runs `maturin develop --locked --release` in `native/formcite-style`, then prints the version and style count. `--dev` builds unoptimised. Rust is required. The module is not built by `install_all`, and CI does not build it.

Measured on the build machine: a cold release build took 144 s, and the installed module (`formcite_style.abi3.so`, abi3 for Python 3.10 and later) is 6.7 MB.

## Regression set

`backend/app/style/regression/` holds `references.json` (18 invented references), `citations.json` (11 citations: single cites, page and chapter locators, multi-source cites) and `expected/<style>.json` for `apa`, `modern-language-association`, `chicago-author-date` and `ieee`, written once from the pinned engine. From `backend/`:

```
venv/bin/python -m app.style.regression.run            one PASS or FAIL line per style, non-zero exit on any FAIL
venv/bin/python -m app.style.regression.run --diff     also print a unified diff for each FAIL
venv/bin/python -m app.style.regression.run --update   rewrite the expected files from the current engine
```

The expected files record what 0.10.1 renders, not what each style manual requires. Known differences from the manuals in the recorded output: an APA web page with a year-only date renders `(2022,)`; a report number `OLP-2023-07` renders as `(Nos. OLP-2023–7)`; the APA year suffixes `2020a` and `2020b` follow citation order rather than title order. A later version that fixes these will show up as a FAIL and should be reviewed and accepted.

## Bumping the version

1. Read every `CHANGELOG.md` section between the pinned version and the target in `github.com/typst/hayagriva`. Look for "Breaking change", style renames or removals, and locale updates.
2. Change the `=` pin in `native/formcite-style/Cargo.toml` and `HAYAGRIVA_VERSION` in `src/lib.rs`, then run `cargo update -p hayagriva` in `native/formcite-style` and commit the new `Cargo.lock`.
3. Run `./setup/build_style`, then the regression set. Every style that changed reports FAIL.
4. Review every diff with `--diff`. Accept each change on purpose; if a style name in `run.py` or in stored user settings was renamed, map it.
5. Run with `--update`, re-run to see four PASS lines, re-check the licence list below, and update this file.

## Licences

Hayagriva 0.10.1: `MIT OR Apache-2.0`. Every crate in `native/formcite-style/Cargo.lock`, from `cargo metadata --locked`:

| Licence | Crates |
|---|---|
| MIT OR Apache-2.0 (also written Apache-2.0 OR MIT) | 46, including hayagriva, citationberg, pyo3 (and its build-config, ffi, macros), serde, serde_json, serde_yaml, url, idna, unic-langid |
| Unicode-3.0 | 24: the `icu_*` family, litemap, potential_utf, tinystr, writeable, yoke, zerofrom, zerotrie, zerovec and their derives |
| MIT | 5: crunchy, quick-xml, synstructure, unsafe-libyaml, zmij |
| Apache-2.0 | 4: ciborium, ciborium-io, ciborium-ll, and formcite-style itself |
| (MIT OR Apache-2.0) AND Unicode-3.0 | unicode-ident |
| BSD-2-Clause OR Apache-2.0 OR MIT | zerocopy, zerocopy-derive |
| Apache-2.0 OR BSL-1.0 | ryu (used under Apache-2.0) |
| Unlicense OR MIT | memchr (used under MIT) |
| Apache-2.0 WITH LLVM-exception | target-lexicon (build time only, via pyo3-build-config) |
| 0BSD OR CC0-1.0 | roman-numerals-rs (used under 0BSD) |

Flagged for review because they sit outside the plain list (MIT, Apache-2.0, BSD, ISC, Zlib, Unicode, MPL-2.0): `target-lexicon` (Apache-2.0 with the LLVM exception, permissive, not linked into the module's runtime behaviour) and `roman-numerals-rs` (0BSD or CC0-1.0, both permissive; 0BSD is a BSD-family licence). Nothing is GPL, LGPL or AGPL.

The CSL styles and locales bundled by Hayagriva's `archive` feature are licensed CC BY-SA 3.0: the Hayagriva 0.10.1 README says so for the styles, and the bundled locale files carry the `creativecommons.org/licenses/by-sa/3.0` licence URL in their metadata. FormCite ships them unmodified, as compiled into the pinned crate, and must credit them in `NOTICE.md`. The README notes that per-style attribution can be read from the archive's style info.
