# Formatting

FormCite formats in-text citations and bibliographies in the engine only, behind the one style-engine interface described in `STYLE_ENGINE.md`. The command layer is `backend/app/services/formatting.py`; it calls `app.style.get_engine()` and nothing else, so no other code imports the native `formcite_style` module. The HTTP routes (`backend/app/routers/format.py`) and the command line (`backend/app/cli_format.py`) are thin skins over it.

## What it does

| Call | Answer |
|---|---|
| `status()` | `{available, engine, version, reason, style_count}`; never fails, `reason` is the sentence when the engine is not built |
| `styles()` | `{common, styles, formtxt}`: the short common list, then every engine name (common first, the rest sorted), and the FormTxt name map |
| `cite(conn, ids, style, locale="en-US", *, locators=None)` | one in-text citation for the whole group of ids: `{engine, style, locale, ids, text, html}` |
| `bibliography(conn, ids, style, locale)` | entries in the style's order: `{engine, style, locale, entries: [{id, text, html}], text, html}` |
| `preview(csl_list, style, locale)` | the same for CSL-JSON records that are not in the library: `{citation: {text, html}, entries, text, html}` |
| `locales()` | `{default, locales}`: the locale codes the engine bundles, sorted |
| `format_with_style(ids, style_xml, locale)` | a citation and a bibliography rendered with a person's own independent CSL style, given as the file's text: `{citation, bibliography}` in the shapes above; the `style` field is the file's own title. A file that does not parse, or a dependent style, is `Invalid` |

`locators` maps an item id to a locator string (`"12"`, read as a page) or to `{"locator": "4", "label": "chapter"}` with a CSL locator label. Ids are cited in the order given (the style may reorder them, as APA does) and a repeated id counts once. Bibliography `text` joins the entries with new lines; `html` wraps them as `<div class="csl-bib-body"><div class="csl-entry">...</div></div>` around the simple inline markup the engine writes (`<span style="font-style: italic;">`, `<a href>`). In `preview` a record without an `id` gets `preview-1`, `preview-2` and so on.

The common list: `apa`, `modern-language-association`, `chicago-author-date`, `chicago-notes`, `ieee`, `harvard-cite-them-right`, `nlm-citation-sequence` (the name Hayagriva 0.10.0 gave the style it used to call `vancouver`), `american-medical-association`, `nature`. Hayagriva 0.10.1 knows 93 names, deprecated aliases included, so the old name still resolves.

## Errors

Every failure a person can cause is a plain store error, never a traceback:

| Cause | Error | HTTP | Command line |
|---|---|---|---|
| unknown style | `Invalid`: `unknown style 'x'; ./formcite cli styles --all lists the 93 names` | 422 | one sentence on stderr, exit 1 |
| no ids, a locator for an id not cited, an empty preview, a repeated preview id | `Invalid` | 422 | exit 1 |
| an id not in the library | `NotFound`: `item <id>` | 404 | `Not found: item <id>.`, exit 1 |
| engine not built | `Invalid` with the engine's sentence: `The citation style engine is not installed: run ./formcite install (setup/build_style --from-source builds it with Rust)` | 422 | exit 1 |

An unknown locale is refused with `Unknown locale: [code].` (422, exit 1). The code is one of the locales the engine bundles, for example `en-US` or `de-DE`. A language alone, or with a region the engine does not have, takes the nearest one (`de` and `de-LU` give `de-DE`), and `locale` in the answer says which.

`cite`, `bibliography` and `document` take `sent`, CSL-JSON records that need not be in the library; an id is looked up there first. Only the cite service offers it (`items` in `CITE_SERVICE.md`).

## HTTP

Under `/api/format`:

| Route | Body | Answer |
|---|---|---|
| `GET /status` | | `status()` |
| `GET /styles` | | `styles()` |
| `POST /cite` | `{ids, style, locale?, locators?}` | `cite(...)` |
| `POST /bibliography` | `{ids, style, locale?}` | `bibliography(...)` |
| `POST /preview` | `{items, style, locale?}` | `preview(...)` |
| `GET /locales` | | `locales()` |
| `POST /own-style` | `{ids, style_xml, locale?}` | `format_with_style(...)` |

The window key: the engine's guard (`WindowKeyGuard` in `backend/app/core/window_key.py`) lets through GET, HEAD and OPTIONS, and `/api/window/key`, without the key. It does not look at what a route does, so a POST that changes nothing is treated like any write: `POST /cite`, `/bibliography` and `/preview` need the `x-formcite-window-key` header and answer 403 `{"detail": "Only the FormCite window can do this"}` without it. These routes follow the guard as it is; only the GET routes are open without the key. Another app or an agent does not use these routes at all: since v0.6.0 it formats through the cite service (`POST /api/cite/v1/cite`, `/bibliography`, `/document`; see `CITE_SERVICE.md`) with a token a person approved, or through the MCP tools (`MCP.md`).

## Command line

```
./formcite cli format --style NAME --ids ID [ID ...] [--locale L] [--html]
./formcite cli format --style-file PATH --ids ID [ID ...] [--locale L] [--html]
./formcite cli styles [--all]
./formcite cli locales
```

`--style-file` takes your own independent `.csl` file in place of `--style`; give exactly one of the two. A relative path is read from where you ran the command.

`format` cites the ids together and lists their bibliography entries. Like every verb it prints JSON on stdout (`{engine, style, locale, citation, bibliography: [{id, entry}]}`, plain text or with `--html` the simple HTML) and a readable form on stderr: the style line, `Citation: ...`, then one indented line per entry. `styles` prints the common list, `--all` every name.

## FormTxt's four styles

FormTxt (`frontend/src/editor/ext/refs/cite.ts`, `STYLES`) offers four citation styles, stored as the document setting `citationStyle`. Each maps to one engine style. `resolve` accepts the FormTxt short names directly, so `--style chicago` works.

| FormTxt name | FormTxt label | Engine style |
|---|---|---|
| `apa` | APA 7 | `apa` |
| `mla` | MLA 9 | `modern-language-association` (the engine also takes `mla`) |
| `chicago` | Chicago author-date | `chicago-author-date` |
| `ieee` | IEEE | `ieee` |

FormTxt titles the list "Works cited" for MLA and "References" for the others; FormCite returns the entries only and leaves the heading to the caller.

## Known output quirks

These come from the pinned engine and the bundled styles, not from FormCite, and match what `STYLE_ENGINE.md` records:

- APA, a web page with a year-only date: `Brennan, T. (2022,). Salt Roads Atlas.`
- Chicago author-date, a web page: `“Salt Roads Atlas.”.` (a stray period after the closing quote).
