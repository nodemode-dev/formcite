# Changelog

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
