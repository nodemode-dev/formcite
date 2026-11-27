# The FormTxt sources format

`formtxt` is the list of sources a FormTxt document keeps for its citations, written as JSON. It lets FormCite hand references to a FormTxt document and take them back, before any live link between the two apps exists.

- Module: `backend/app/formats/formtxt.py`, a thin skin over the mapping in `backend/app/record/formtxt.py`. The mapping, its field table and everything a round trip loses are in [RECORD.md](RECORD.md).
- Reading takes a JSON list of sources, or a JSON object with a `sources` list. Anything else is refused with a plain message.
- Writing gives a JSON list of sources, two-space indent, UTF-8.
- The format has no file extension of its own, because a `.json` file is read as CSL-JSON. Name it: `--format formtxt`.

```
./formcite cli export --format formtxt --out sources.json
./formcite cli import sources.json --format formtxt
```

## Limits

- FormTxt has eight source types and FormCite's record has many more, so several types fold into one on the way out. RECORD.md lists each case.
- Nothing writes the list into a FormTxt document for you yet. That is the work of the phases that connect the two apps.
- The output has not been loaded into a real FormTxt document; the shape was read from FormTxt's code.
