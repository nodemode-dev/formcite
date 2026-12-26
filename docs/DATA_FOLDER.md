# The data folder and its libraries

FormCite keeps everything it writes in one data folder: `~/FormCite` by default, or the folder named by `FORMCITE_DATA_DIR`.

## What is inside

- `libraries.json` · the list of libraries and which one is current
- `Library/` · the default library: `library.sqlite` and a `files/` folder for stored attachments, and `filetext.sqlite`, the text of its PDFs once another app has asked for it (made from the PDFs, so it can be deleted while FormCite is closed and is made again when needed)
- `engine.json` · where the running engine listens (rewritten at each start)
- `window-look.json`, `network.json` · window look and network switches
- `Logs/` and the engine error log

A library you create with `library new NAME` lives in the data folder as `NAME/`, unless you give it a folder of your own.

## Copying, moving and restoring

A data folder can be copied or moved as a whole: for a backup, to a new computer, or to restore one. Stop FormCite first, then copy or move the folder, and point `FORMCITE_DATA_DIR` at the new place (or put it back at `~/FormCite`).

The first time FormCite reads a data folder in a run, it checks every entry in `libraries.json`:

- an entry inside this data folder is kept as it is;
- an entry that points at a library folder of another data folder (a folder holding its own `libraries.json`), or at a place that no longer exists, is pointed at the folder of the same name inside this data folder, when that folder holds a `library.sqlite`;
- any other entry is a library you placed elsewhere on purpose and keeps its path.

So a copy opens its own libraries and never the original's: an edit made through the copy does not show in the original, and the reverse. A moved folder opens with all its items. A data folder written by an older version, which stored every library by its full path, opens the same way and is rewritten once.

A library you placed outside the data folder is not copied with it. Copy that folder too, and if its path is different on the new computer, run `library new NAME --root PATH` there.
