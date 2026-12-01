# FormCite templates

51 starting points. `index.json` lists each one with its id, kind, name, description, file, licence and credit.

## Citation styles (41)

`styles/*.csl` are independent CSL 1.0 styles. FormCite formats with them as your own style file:

```
./formcite cli format --style-file templates/styles/nature.csl --ids ID [ID ...]
```

The cite service takes the file's text too (`POST /api/cite/v1/own-style`, see `docs/CITE_SERVICE.md`). Forty of the styles come unmodified from the Citation Style Language project under CC BY-SA 3.0; see `CREDITS.md`. One, `formcite-plain-author-date.csl`, is FormCite's own.

Every style was checked by formatting three references from a demo library with the command above, through this branch's style engine (Hayagriva 0.10.1).

## Library starters (10)

Each folder in `starters/` holds an empty `library.sqlite` with collections and tags already in place, plus an `about.json`. The starters are: thesis, grant, course, systematic-review, journal-article, book-project, lab-group, conference-talk, teaching-portfolio and policy-brief.

To start a library from one, copy its `library.sqlite` into a new folder in your data folder, then register it:

```
mkdir "$HOME/FormCite/My thesis"
cp templates/starters/thesis/library.sqlite "$HOME/FormCite/My thesis/"
./formcite cli library new "My thesis"
```

Then switch to it in Preferences, under Libraries. `demos/make_demos.py` builds the starters.
