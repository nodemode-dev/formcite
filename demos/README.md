# FormCite demos

Three complete sample libraries. Each one has references, collections, tags and notes.

| Folder | Library | References | Collections | Tags | Notes |
| --- | --- | ---: | ---: | ---: | ---: |
| `urban-heat/` | Cooling the city: a thesis on urban heat | 260 | 9 | 14 | 30 |
| `history-reading/` | Writing the past: a history reading list | 215 | 10 | 11 | 30 |
| `lab-methods/` | Bench to paper: a cell biology lab's methods library | 240 | 9 | 12 | 30 |

Each folder holds:

- `library/library.sqlite`: the whole library, ready to open.
- `references.bib`: the same references as BibTeX, with their keywords. You can import this file into any library; it brings the references and their tags but not the collections or notes.
- `about.json`: id, name, description, licence and credit.

The references are invented. They have no DOI, so none of them points at a real work it does not describe. The history list also cites fifteen classic histories that are in the public domain (Herodotus, Bede, Gibbon, Burckhardt and others). They are cited by their first editions.

## Open a demo

1. Stop FormCite.
2. Copy the demo's `library` folder into your data folder (`~/FormCite` unless `FORMCITE_DATA_DIR` says otherwise) and give the copy a name, for example `~/FormCite/Demo - Urban heat thesis`.
3. Register that folder as a library under the same name:

   ```
   ./formcite cli library new "Demo - Urban heat thesis"
   ```

   A library named this way lives in the data folder under its own name, so FormCite finds the copied `library.sqlite` and opens it as it is.
4. Start FormCite, open Preferences, then Libraries, and press Switch beside the demo. Items shows its references, and the side panel shows its collections and tags.

Always work on a copy. The folder in this repository stays unchanged.

## Import only the references

In the window, choose Add, then Import, then the demo's `references.bib`, and turn on "Turn keywords into tags". From the command line:

```
./formcite cli import demos/urban-heat/references.bib --keywords-as-tags
```

## Rebuilding

`make_demos.py` writes every demo, and the library starters in `templates/starters/`, from fixed random seeds. It uses the engine's own import, collection, tag and note code. Run it from the repository root with the backend environment:

```
backend/venv/bin/python demos/make_demos.py
```

## Licence

The demos are part of FormCite and use its licence (GPL-3.0-only). Credit: written for FormCite by nodemode.ai.
