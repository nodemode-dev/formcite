# Identify a dropped PDF

FormCite can read a PDF you give it, find an identifier printed in it, look that identifier up and add the item with the file attached. Nothing happens unless you ask for it with the command or the route below.

## How to ask

- Command line: `./formcite cli identify FILE`. Options: `--no-add` looks up and adds nothing; `--move` moves the file into the library, `--link` leaves it where it is (the default copies it); `--add-duplicate` adds a new item even when the library already holds the work; `--scan` only lists the identifiers and never goes to the network.
- Routes: `POST /api/library/identify` with `{path, attach?, add?, on_duplicate?}` (`attach` is `copy`, `move` or `link`); `POST /api/library/identify/scan` with `{path}` only lists the identifiers. Both need the window key like every other route.
- Upload: `POST /api/library/identify/upload?name=FILE_NAME` with the raw PDF bytes as the body (not a form). It needs the window key too. The bytes must start with `%PDF-` (otherwise 415) and stay within 100 MB (otherwise 413). They are written to a temporary folder under a name cleaned from `name` (only its last part, letters, digits, dot, dash, underscore and space, ending in `.pdf`), identified with `attach` copy, `add` on and `on_duplicate` skip, and the temporary file is removed afterwards. The answer has the same shape as the path route; its `file` is the temporary path, which no longer exists.
- Window: a PDF dropped on the window is sent to the upload route, since a browser never gives a path. Only when the desktop shell hands over a real path is the path route used. Progress and the answer appear in the line under the Import tab, which keeps its height, and in a short notice.

## What is read

- At most 100 MB, and only a file that starts with a PDF header.
- The document information (title, subject, keywords and a few DOI keys some publishers write) and the XMP metadata packet.
- The text layer of the first five pages and of the last page.
- An encrypted file is opened only when it needs no password; otherwise the answer is a plain sentence saying it cannot be read. A damaged file gives a plain sentence too, or is read as far as it can be.

## What is never sent

The file and its text stay on this machine. Only the one identifier that is looked up goes out, to the service that holds records of that kind, and only after you asked. `--scan` and the scan route send nothing at all. With the network turned off (or `FORMCITE_OFFLINE=1`) the answer lists the identifiers found in the file with a plain sentence, and nothing is added.

## What counts as an identifier

- DOI: anywhere in the metadata or the text, on the pattern `10.` followed by four to nine digits, a slash and a suffix. Trailing punctuation is trimmed. A DOI broken across two lines is joined only when the first line ends in a character a DOI cannot end in (a hyphen, a dot, a slash, an underscore or a colon) and the next line starts with DOI characters.
- arXiv id: after `arXiv:` (the stamp arXiv prints down the side of a first page), in an `arxiv.org/abs/` or `arxiv.org/pdf/` address, or an old-style id such as `hep-th/9901001`. A bare number such as `2301.00001` is not taken, as it can be a page or figure number. The version is dropped.
- ISBN: only when written after the letters ISBN, and only when the check digit is right.
- PMID: only when written after the letters PMID.

When the lookup module for a kind is present, each identifier also passes its own check; one it refuses is dropped.

## Ranking

Where it was found comes first: the metadata, then the first page, then later pages. Then the kind: DOI, arXiv id, PMID, ISBN. The best identifier is looked up first; when its kind cannot be looked up yet, or the service has no such record, the next one is tried.

## What is added

The item, its import batch and the attachment are written together: a failed lookup or a failed write leaves neither an item nor a stored file. When the library already holds the work (the duplicate check by DOI, then by title, year and first author), the file is attached to that item and the answer says so. When that item already holds an attachment with the same contents (same sha256), nothing is stored or recorded, `attached` is the existing attachment, and the answer says the file was already attached and nothing was changed; with `--move` the file then stays where it was. A moved file is removed from its old place only after everything is written.

## Limits

- A scanned PDF without a text layer gives nothing: there is no optical character recognition.
- Only the pages listed above are read, so an identifier printed only in the middle of a long document is missed.
- With no identifier found, the answer is `found: false` with a short sample of the text, and nothing is added.
