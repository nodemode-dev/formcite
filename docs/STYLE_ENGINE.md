# Style engine

FormCite formats citations and bibliographies through one style-engine interface. The only backend today is Hayagriva, the Rust citation library from the Typst project, compiled into a Python extension module named `formcite_style`. Callers reach it only through `app.style.get_engine()`, and the engine boots whether or not the module is built.

## Status of the dependency (checked 2026-11-26, US Eastern)

| Fact | Finding | Source |
|---|---|---|
| Newest released version | `0.10.1`, published 2026-06-14; also the newest stable version, not yanked | crates.io API, `https://crates.io/api/v1/crates/hayagriva` (`max_stable_version` and `newest_version` both `0.10.1`) |
| Previous release | `0.10.0`, published 2026-06-05 | same |
| License field | `MIT OR Apache-2.0` for 0.10.1 and 0.10.0 (and every release back to 0.8.0) | same |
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
| `locales()` | locale codes the backend bundles (63 in 0.10.1, such as `en-US`, `en-GB`, `de-DE`, `fr-FR`, `pt-BR`, `zh-CN`); empty when not built |
| `render_with_style(style_xml, items, citations, locale="en-US")` | like `render`, with an independent CSL style given as the text of a `.csl` file; the answer's `style` is the file's `<title>` |

Errors from the built module are `ValueError` with a plain sentence: `unknown style: X`, `unknown locale: X` (the code must be exactly one of `locales()`; Hayagriva itself falls back silently to other terms, so FormCite refuses instead), `citation names unknown id: X`, `unknown locator label: X`, `the style file does not parse as CSL: ...`, `the style file is a dependent style, which only points at another style; give its parent style instead`, and `a prefix or suffix on a citation item is not supported by the style engine: X`.

`get_engine()` in `backend/app/style/__init__.py` returns the one shared engine. `HayagrivaEngine` imports `formcite_style` on first use, never at import time. When the module is missing, `available()` is false, `styles()` is empty, and `render` raises `StyleEngineUnavailable` with the sentence: "The citation style engine is not installed: run ./formcite install (setup/build_style --from-source builds it with Rust)." How a release ships the engine prebuilt is in [`STYLE_ENGINE_BUILD.md`](STYLE_ENGINE_BUILD.md).

Input: `items` is a list of CSL-JSON items (each with an `id`). `citations` is a list of `{"items": [{"id": ..., "locator": "207", "label": "page"}]}`; `locator` and `label` are optional, `label` defaults to `page` and takes the CSL locator names: `act`, `appendix`, `article-locator`, `book`, `canon`, `chapter`, `column`, `elocation`, `equation`, `figure`, `folio`, `issue`, `line`, `note`, `opus`, `page`, `paragraph`, `part`, `rule`, `scene`, `section`, `sub-verbo` (or `sub verbo`), `supplement`, `table`, `timestamp`, `title`, `title-locator`, `verse`, `volume` (each checked against the built module; `version` is refused). The regression set exercises page, chapter, section, figure, paragraph, line, volume and note. An item may also carry `"suppress-author": true`.

## What the engine cannot do

- Per-item `prefix` and `suffix` (such as "see" before a cite): Hayagriva 0.10.1's `CitationItem` has no such field, so FormCite refuses the key rather than drop the words.
- A full suppress-author: the only nearby option in 0.10.1 is `CitePurpose::Year`, which renders the year alone. It drops the style's parentheses, the year suffix (`2020`, not `2020a`) and the locator, and in numeric styles it prints the year instead of the number. The regression set records this.
- Dependent styles given as a file: only independent styles render; a dependent file is refused with the sentence above.
- A locale not bundled in the crate: there is no way to pass a locale file in; an unknown code is refused.
- Note numbers: citations are rendered without note numbers, so `near-note` tests in note styles are always false. Later cites of the same work do take the style's short form (see `expected/chicago-notes.json`); `ibid.` does not appear in the recorded output.
- A date that is not one plain date: Hayagriva takes a year, month and day, or a season, and nothing else. `backend/app/style/dates.py` fits each date first, so one item cannot stop the others. Text such as `in press`, `Spring 2020` or `2019/2020` is printed as written, in the year's place; a list by date puts it after the plain dates of the year it names, or last. A range prints both years (`2019–2020`), or, inside one year, the part both ends share. A part that is no number or out of range is left out with what follows it, and a date with nothing usable counts as no date. The library keeps the date as it was given. Where a person's own style prints a date's year with two digits, the text cannot be shown and counts as no date.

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

`backend/app/style/regression/` holds `references.json` (20 invented references, one in French, one a volume of a multi-volume book), `citations.json` (19 citations: single cites, page, chapter, section, figure, paragraph, line, volume and note locators, multi-source cites, suppress-author with and without a locator), `custom/` (own independent CSL files, today `formcite-plain-author-date.csl`, written for FormCite) and `expected/`, written from the pinned engine:

| Case | Expected file |
|---|---|
| `apa`, `modern-language-association`, `chicago-author-date`, `ieee`, `harvard-cite-them-right`, `nature`, `american-medical-association`, `nlm-citation-sequence`, `chicago-notes`, all in en-US | `<style>.json` |
| `apa` in `de-DE`, `chicago-author-date` in `fr-FR` | `<style>.<locale>.json` |
| each `custom/<name>.csl` through `render_with_style`, en-US | `custom-<name>.json` |

From `backend/`:

```
venv/bin/python -m app.style.regression.run            one PASS or FAIL line per style, non-zero exit on any FAIL
venv/bin/python -m app.style.regression.run --diff     also print a unified diff for each FAIL
venv/bin/python -m app.style.regression.run --update   rewrite the expected files from the current engine
venv/bin/python -m app.style.regression.run --expected DIR   compare against another folder of expected files
```

Checked on 2026-11-27: with all twelve cases passing the runner exits 0; with one line of a copy of `expected/apa.json` under /tmp changed, `--expected` on that copy prints `FAIL apa: 2 changed lines` and exits 1.

The expected files record what 0.10.1 renders, not what each style manual requires. Known differences from the manuals in the recorded output: an APA web page with a year-only date renders `(2022,)`; a report number `OLP-2023-07` renders as `(Nos. OLP-2023–7)`; the APA year suffixes `2020a` and `2020b` follow citation order rather than title order. Recorded in the cases added later: `nlm-citation-sequence` leaves the authors out of every bibliography entry except chapters, renders the edited book as `, editorNakamura-Reyes H.` and writes `2022 Sep ;14(3)` with a stray space; `chicago-author-date` in fr-FR writes `Arnevale Reading Society,.` for a web page; suppress-author renders a bare year, as described above. A later version that fixes these will show up as a FAIL and should be reviewed and accepted.

## Bumping the version

1. Read every `CHANGELOG.md` section between the pinned version and the target in `github.com/typst/hayagriva`. Look for "Breaking change", style renames or removals, and locale updates.
2. Change the `=` pin in `native/formcite-style/Cargo.toml` and `HAYAGRIVA_VERSION` in `src/lib.rs`, then run `cargo update -p hayagriva` in `native/formcite-style` and commit the new `Cargo.lock`.
3. Run `./setup/build_style`, then the regression set. Every style that changed reports FAIL.
4. Review every diff with `--diff`. Accept each change on purpose; if a style name in `run.py` or in stored user settings was renamed, map it.
5. Run with `--update`, re-run to see a PASS line for every case, re-check the license list below, and update this file.

## Licenses

Hayagriva 0.10.1: `MIT OR Apache-2.0`. Every crate in `native/formcite-style/Cargo.lock`, from `cargo metadata --locked`:

| License | Crates |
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

Flagged for review because they sit outside the plain list (MIT, Apache-2.0, BSD, ISC, Zlib, Unicode, MPL-2.0): `target-lexicon` (Apache-2.0 with the LLVM exception, permissive, not linked into the module's runtime behavior) and `roman-numerals-rs` (0BSD or CC0-1.0, both permissive; 0BSD is a BSD-family license). Nothing is GPL, LGPL or AGPL.

The CSL styles and locales bundled by Hayagriva's `archive` feature are licensed CC BY-SA 3.0: the Hayagriva 0.10.1 README says so for the styles, and the bundled locale files carry the `creativecommons.org/licenses/by-sa/3.0` license URL in their metadata. FormCite ships them unmodified, as compiled into the pinned crate, and must credit them in `NOTICE.md`. The README notes that per-style attribution can be read from the archive's style info.
