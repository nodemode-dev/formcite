# Changelog

## 0.4.0

References now come in, go out and get cited. You can import and export in the common formats, catch and merge duplicates, and format citations and bibliographies, all from the command line and over the engine's routes. The window still does not show the library.

### New
- Import references from BibTeX, RIS and CSL-JSON files: `./formcite cli import FILE`. The format is worked out from the file, and a broken file is refused with the line at fault.
- Export to the same formats: `./formcite cli export --format ris --out FILE`, for the whole library, a collection, a tag or chosen references.
- Every import is kept as a batch, so one import can be listed and undone together.
- Duplicates are caught on import, by DOI, or else by title, year and first author, ignoring capitals, accents and punctuation. `./formcite cli duplicates list` shows the ones already in a library and `duplicates merge` folds them into one, keeping tags, notes, files and collections.
- Format a citation and a reference list: `./formcite cli format --style apa --ids ID`. FormTxt's four style names (apa, mla, chicago, ieee) are accepted, and `./formcite cli styles --all` lists the rest.
- Use your own style: `--style-file PATH` takes an independent CSL style file.
- Citations can point at a page, chapter, section, figure and the like, and can be written in any of the 63 languages the engine bundles (`./formcite cli locales`).
- References can be exchanged with a FormTxt document's sources list with `--format formtxt`.
- Imported references are cleaned on the way in: names, dates, DOIs, page ranges and stray spaces.

### Changed
- An unknown language code is now refused instead of quietly falling back to English.
- BibTeX export keeps a reference's own citation key when it has one that is unique.

### Fixed
- Importing a file under the wrong format name reported success with nothing added. It is now refused.

### Known issues
- The window still opens on an empty library.
- The citation style engine is still not built by `./formcite_oc_install`; build it once with `./setup/build_style`.
- Formatting over the engine's routes needs the window's key, like any change, so another program cannot ask for a citation yet.
- Prefixes and suffixes on a citation are not supported by the style engine. Leaving out the author gives a bare year.
- A few styles have flaws that come from the style engine and are recorded in `docs/STYLE_ENGINE.md` and `docs/FORMATTING.md`, among them "(2022,)" for an APA web page with only a year.
- Each format drops some details on a round trip; each format's page under `docs/` lists them.
- The desktop app in `src-tauri/` has not been compiled and its start-up is not connected to the engine yet.

### Under the hood
- The style regression set now covers twelve cases: nine styles, two other languages and a custom style file.
- `docs/README.md` indexes the documents.

## 0.3.0

The library arrives. You can keep references, files and notes in a library and work with it from the command line; the window does not show the library yet.

### New
- A library is one folder with one database and a files folder. You can keep several libraries and switch between them.
- References hold the usual details (title, authors, year, type, DOI, address and more), and can be sorted into nested collections, tagged, given notes and linked to each other.
- Attach a file to a reference by copying it in, moving it in or linking to where it already is. FormCite records the file's SHA-256 and keeps one copy of identical files.
- Search finds words in titles, authors, notes and other details. A search can be saved and run again.
- Deleted references go to a trash and can be restored.
- `./formcite cli` adds, lists, edits, searches, tags, files and attaches from the command line, with no engine running. `./formcite cli --help` lists the commands.
- The engine offers the same commands to the window under `/api/library`.
- A citation style engine formats citations and reference lists in the styles it bundles, among them APA, MLA, Chicago author-date and IEEE. Build it once with `./setup/build_style`.

### Fixed
- The window now tells you when the engine stops answering and when it is back.

### Known issues
- The window still opens on an empty library; it does not list references yet.
- The citation style engine is not built by `./formcite_oc_install`, and no command uses it yet.
- A web page reference with only a year is formatted in APA as "(2022,)". The style engine produces that, and it is recorded in `docs/STYLE_ENGINE.md` with two other known flaws.
- The desktop app in `src-tauri/` has not been compiled and cannot be bundled until the app has its icon set.
- The desktop app's start-up is not connected to the engine yet.

### Under the hood
- The style engine is Hayagriva 0.10.1, pinned to that exact version and reached through one interface, with a regression set of our own references that shows every change when the version moves.
- `docs/SCHEMA.md` describes the library database.

## 0.2.0

The first scaffold. The engine and the window start and talk to each other; there is no library yet.

### New
- `./formcite_oc_install` installs the engine and the window, and `./formcite` starts both.
- `./formcite serve` starts the engine alone, with no window.
- The window opens on an empty library with three panes and a line that says whether the engine answers.
- The engine listens on this computer only, at `127.0.0.1:8330`, and answers a health check at `/api/health`.
- Only the app's own window can change anything: `./formcite` gives it a one-time launch code, which it trades for its key.

### Known issues
- The desktop app in `src-tauri/` has not been compiled and cannot be bundled until the app has its icon set.
- The desktop app's start-up is not connected to the engine yet.

## 0.1.0

- The repository's first commit: the licence, the notice and a short README.
