---
name: formcite
description: "Drives FormCite, the person's local research library, to find, add, import, cite and list references. Use whenever someone asks an agent to find a paper in my library, what do I have on a topic, add this DOI, arXiv id, ISBN or PubMed ID, import this .bib, .ris or CSL-JSON file, cite these in APA or another style, make a bibliography or reference list, or export references as BibTeX. Reaches FormCite through its MCP server (./formcite mcp, read-only by default) or the ./formcite cli verbs. Reads first, and asks the person before anything that writes to the library or reaches the network. Never invents a reference. Not for changing FormCite's own code, building it or fixing its bugs: use formcite-harness for that."
license: GPL-3.0-only
metadata:
  nodemode.author: NodeAgentc, Inc.
  nodemode.app: formcite
---

# Using FormCite

FormCite is a library of references that lives on the person's own computer. This skill is for an agent that uses it on the person's behalf. It changes nothing in the FormCite repository; for that, use `formcite-harness`.

The premise: a reference list is only worth anything if every entry in it is real. The library and the lookup services are the only sources of truth. If neither returned a record, the record does not exist for this conversation.

## How to reach FormCite

Two ways, in this order of preference. On an Android device FormCite runs inside its own app; there the person uses its window, and an agent in Termux or the app's Assistant tab reaches only what the window offers. `./formcite agents install` registers the server for Claude Code, Codex, Cursor, Antigravity and OpenCode.

1. **The MCP server.** When the client lists a `formcite` server, use its tools. `./formcite agents install` registers it; it runs `./formcite run mcp` on stdio (`./formcite run mcp --check` prints its name, version and tool count) and is read-only unless the person registered it with `--allow-write`. Its tools:
   - Read-only, no network: `search` (`text`), `get_item` (`id`), `list_items` (`collection` or `tag`, `limit`, `offset`), `list_collections`, `list_tags`, `list_styles`, `cite`, `bibliography`, `format_document` (several citations in document order plus their bibliography), `lookup_status` (`job_id` of a lookup that was not finished).
   - Read-only, reaches the network: `lookup_preview` (an identifier; shows the record and whether the library has it, adds nothing).
   - Write, listed only when the person allowed writing (the server runs with `--allow-write`, or over HTTP the token may write). Each write call is asked about in the FormCite window (Deny, Allow once, or Always for that tool); with FormCite not running or no window open it is refused, so tell the person what you wanted to do. Files for `attach_file`, `add_pdf` and `import_file` belong in the `Agent` folder of the FormCite data folder; any other file is asked about every time: `add_item`, `add_by_identifier` and `add_by_identifiers` (also reach the network), `import_references` (`text` and `format`: bibtex, ris, csljson, formtxt; `keywords_as_tags` only when the person asked for keywords as tags), `tag_item`.
   - Collections, write: `create_collection` (`name`, optional `parent`), `add_to_collection` and `remove_from_collection` (`collection` id or exact name, `ids`), `rename_collection`, and `delete_collection` (`confirm` is the collection's exact name; only after the person said yes to deleting that collection; its items stay). You can make and fill a collection yourself: never tell the person to do it by hand when these tools are listed.
   - Results are compact (id, title, year, authors, identifiers, tags, collections). Ask for `fields` such as `["abstract"]`, or `full: true`, only when the task needs them.
   - **Lookups are rate limited** (arXiv allows about one request every 3 seconds). To add several papers, send them in one `add_by_identifiers` call (up to 50, with `collection` and `tags` if wanted), never many parallel `add_by_identifier` or `lookup_preview` calls. An answer that says "Not finished yet" carries a `job_id`: wait a few seconds and call `lookup_status`; do not send the identifiers again. A repeated add never makes a duplicate; it reports the item as `existing`.
   - Everything else a person does, from 0.16.0: `edit_item` (any field), `trash_items`, `restore_items`, `list_trash`, `delete_items_forever` and `empty_trash` (both need `confirm: true`), notes (`list_notes`, `add_note`, `edit_note`, `delete_note`), tags (`untag_item`, `rename_tag`, `delete_tag`), attachments (`list_attachments` gives the PDF's path on disk to read, `attach_file`, `remove_attachment`, `get_fulltext`, `fetch_pdf`, `add_pdf`), relations, saved searches (`run_search`, `save_search` and the rest), `find_duplicates`, `merge_duplicates`, `export_references`, `import_file`, `list_import_batches`, `undo_import`, `keywords_to_tags`, libraries (`list_libraries`, `create_library`, `use_library`), the Needs a title tools and `network_status` (read-only). The collection tools come with the collection slice.
   - The open window: `window_commands` lists what the window offers (views, select an item, search, sort and scope of the list, the paper reader with `item.view`, Preferences, appearance, the Add dialog, collections), each with typed arguments, and `window_command_run` runs one where the person sees it. Use it when the person wants to see something in FormCite ("show me", "open the paper", "switch to dark"); use the headless tools for the data. These need the engine's `/mcp` (the dock's agent tabs have it) and an open window; when `window_commands` says the window is not open, say so and carry on headless.
2. **The command line.** From the FormCite folder, `./formcite cli [group] ...` works on the current library without the engine. It prints JSON on stdout and one plain sentence on stderr. Run `./formcite cli [group] --help` before a verb you have not used in this conversation, because flags are not guessed.

If the MCP tool list has fewer tools than a task needs, use the command line for the rest. Do not call a tool name that the server did not list.

## Which verb for which request

| The person asks | Read first | Then, only with their say |
| --- | --- | --- |
| Find a paper, what do I have on a topic | MCP `search`, or `cli search` | nothing |
| Show one item | MCP `get_item`, or `cli item show` | nothing |
| Cite these in a style, make a bibliography | MCP `list_styles` then `cite`, `bibliography` or `format_document`; or `cli styles` then `cli format` | nothing, formatting changes nothing |
| Add this DOI, arXiv id, ISBN, PubMed ID | MCP `lookup_preview`, or `cli lookup` (both reach the network: ask first) | MCP `add_by_identifier`, or `cli add` |
| Identify this PDF | nothing reads it without the network | `cli identify` |
| Import this .bib, .ris or CSL-JSON file | `cli formats` | `cli import` (add `--keywords-as-tags` only if the person wants keywords as tags) |
| Turn keywords of items already imported into tags | `cli tags from-keywords --dry-run` | `cli tags from-keywords` |
| Export as BibTeX, RIS or CSL-JSON | `cli export` prints to stdout | `cli export --out FILE` writes a file the person named (add `--force` only if the person wants the file already there replaced) |
| Duplicates | MCP `find_duplicates`, or `cli duplicates` (find) | MCP `merge_duplicates`, or merging |
| Add several papers, into a new collection | MCP `list_collections` | MCP `create_collection`, then one `add_by_identifiers` call with `collection`; check with `list_items` on that collection |
| Tag, collect, note | `cli tag`, `cli collection`, `cli note` listings | any change |
| Edit a field, trash, restore | MCP `get_item` | MCP `edit_item`, `trash_items`, `restore_items` |
| Delete for good, empty the Trash | MCP `list_trash` | MCP `delete_items_forever` or `empty_trash` with `confirm: true`, after the person said yes to exactly that |
| Read the paper | MCP `get_fulltext` or `list_attachments` (the PDF's path) | MCP `fetch_pdf` (network) when there is none |
| Show it to me in FormCite | MCP `window_commands` | MCP `window_command_run`, such as `item.view` or `list.scope` |

## What needs the person's say

Ask before, every time, in one sentence that names what will happen:

- **Anything that writes:** add, import, edit, trash, tag, collect, note, merge, attach, identify, and export to a file. Say how many items and which library.
- **Anything that reaches the network:** `lookup_preview`, `add_by_identifier`, `add_by_identifiers`, and `cli lookup`, `cli add`, `cli identify`. Say which service will be called. `cli network` shows the services and whether each is on; a person may have turned one off on purpose. Do not turn a service on for them.

A read (search, show, list, styles, formats, format a citation) needs no question.

## Telling the person plainly

- **Say what could not be done first.** When any part of the request was not done (a collection not made, papers that failed, lookups still running), the first line of the reply says so, before anything that was done. Never write a reply that reads as finished when part of it is not.

- **The style engine is not built.** If `cli styles` or `cli format` answers that the citation style engine is unavailable, say so in those words, and tell the person it is built with `setup/build_style` from the FormCite folder. Do not hand-format a citation in its place and present it as FormCite's output. If they ask for a hand-written draft, label it as yours.
- **The network is off.** If `lookup` or `add` answers that the network or a service is off, say that FormCite's network is off and nothing was added. Offer `cli network` to show the switch; the person decides.
- **Not found.** If search returns nothing, say the library has nothing matching. If a lookup answers not found, say the service has no such record. Offer to look up an identifier the person gives; never fill the gap with a remembered reference.
- **The MCP server is not connected.** Say so, and fall back to `./formcite cli`. If neither runs, tell the person `./formcite agents check` reports what is registered.

## Never

- Never invent, complete or correct a reference from memory. Every author, title, year and DOI in what you hand back came from a search, a show, a lookup or a format result in this conversation.
- Never write to the library or reach the network without the person's say in this conversation.
- Never ask for, print or store a service token.

## Is it the skill or the server

When a tool call fails, run the same thing directly once (`./formcite cli search "word"`). If that fails too, the problem is FormCite, not this workflow: report its sentence to the person as it is.

## Evaluations and trigger test

`references/evaluations.md` holds the evaluations and the trigger test with near misses. Open it when changing this skill's description or body.
