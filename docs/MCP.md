# FormCite over MCP

FormCite offers its library to a person's agents through the Model Context Protocol (MCP): an agent can search the library, read items, format citations and bibliographies, and look up an identifier. Tools that change the library are offered only when the person starts the server with `--allow-write`.

The code is in `backend/app/mcp/`: `tools.py` (the tool table), `protocol.py` (one JSON-RPC message in, one answer out) and `stdio.py` (the stdio transport). Standard library only, no MCP SDK.

## Starting it

```
./formcite run mcp                     read-only tools
./formcite run mcp --allow-write       read-only tools plus the write tools
./formcite run mcp --library Thesis    serve the library named Thesis (the current library is not switched)
./formcite run mcp --check             print the server's name, version and number of tools, then stop
formcite.bat run mcp [--allow-write]   the same on Windows
```

The installed app's own engine program, `formcite-engine`, takes the same words, so an installed copy needs no checkout. `mcp` and `--mcp` alone still work in both.

The server reads one JSON-RPC message per line on stdin and writes one answer per line on stdout. Its log lines go to stderr only. It opens the library in the same process, the way `./formcite cli` does, so the engine does not need to be running and nothing listens on a port. It stops cleanly when its input closes. It needs `backend/venv` from `./formcite install`; formatting also needs the style engine module built.

An agent client normally starts it for you. For a client that reads an `mcpServers` file, the entry is:

```json
{
  "mcpServers": {
    "formcite": {
      "command": "/path/to/formcite/formcite",
      "args": ["run", "mcp"]
    }
  }
}
```

Add `"--allow-write"` to `args` only if you want that agent to add items, import references and tag. On Windows the command is the full path of `formcite.bat`. `./formcite agents install` writes this entry for the clients it knows (see `docs/AGENTS_INSTALL.md`).

## Tools

Every tool carries the specification's annotations. `readOnlyHint` is true for the tools that never change the library. `openWorldHint` is true for the two tools that reach outside services.

| Tool | Read-only | Reaches the network | What it does |
| - | - | - | - |
| `search` | yes | no | full-text search over titles, creators, notes and tags (`text`, `limit`, `offset`, `fields`, `full`) |
| `get_item` | yes | no | one item, compact, with its collections (`id`, `fields`, `full`) |
| `list_items` | yes | no | items, newest change first, optionally in one collection (id or name) or with one tag (`collection`, `tag`, `limit`, `offset`, `fields`, `full`); answers `total`, `limit`, `offset` |
| `list_collections` | yes | no | every collection with id, name, parent and item count |
| `create_collection` | no | no | make a collection, optionally inside another (`name`, `parent`); answers the one already there instead of a second |
| `add_to_collection` | no | no | put items in a collection (`collection`, `ids`) |
| `remove_from_collection` | no | no | take items out of a collection; they stay in the library (`collection`, `ids`) |
| `rename_collection` | no | no | rename a collection (`collection`, `name`) |
| `delete_collection` | destructive | no | delete a collection without sub-collections; its items stay (`collection`, `confirm` = its exact name) |
| `lookup_status` | yes | no | the state of a lookup job, per identifier (`job_id`, `wait_seconds`) |
| `list_tags` | yes | no | every tag with its item count |
| `cite` | yes | no | one in-text citation of items (`ids`, `style`, `locale`, `locators`) |
| `bibliography` | yes | no | bibliography entries of items (`ids`, `style`, `locale`) |
| `format_document` | yes | no | several citations in document order plus their bibliography (`citations`, `style`, `locale`) |
| `list_styles` | yes | no | the styles FormCite can format with, common ones first |
| `lookup_preview` | yes | yes | fetch the record for a DOI, arXiv id, ISBN or PubMed ID without adding it (`identifier`, `wait_seconds`) |
| `add_item` | no | no | add an item from CSL-JSON (`csl`) or simple fields (`fields`) |
| `add_by_identifier` | no | yes | look up one identifier and add the record unless it is already there (`identifier`, `on_duplicate`, `wait_seconds`) |
| `add_by_identifiers` | no | yes | add up to 50 identifiers in one call, optionally into a collection and with tags (`identifiers`, `collection`, `tags`, `on_duplicate`, `wait_seconds`) |
| `import_references` | no | no | import BibTeX, RIS, CSL-JSON or FormTxt text as one import batch (`text`, `format`, `on_duplicate`) |
| `tag_item` | no | no | add tags to an item (`id`, `tags`) |

The two network tools go through FormCite's network layer, so they obey the person's network switches: with the network or the service turned off, or `FORMCITE_OFFLINE=1`, they answer a tool error that says so and fetch nothing (see `docs/NETWORK.md` and `docs/LOOKUP.md`). The write tools carry `destructiveHint: false`, as they only add; `tag_item` also carries `idempotentHint: true`.

Without `--allow-write`, `tools/list` does not show the write tools, and a `tools/call` to one of them answers a tool error that says the connection is read-only.

### The person says yes to each change (0.17.0)

Every tool that changes the library is asked about in the FormCite window before it runs, whoever calls it: an agent with the engine's agent key, an app with a token that may write, or `./formcite mcp --allow-write`, which sends each change to the running engine with the agent key instead of writing the library itself. The window offers Deny, Allow once, or Always for that one tool until FormCite restarts. `delete_items_forever`, `empty_trash`, `window_command_run`, `use_library` and `create_library`, and any call with a secret-named argument, never offer Always. With no window open the change is refused with a sentence that says so; the question waits 90 seconds and at most 4 wait at once. The question names the caller as "Outside agent: NAME", shows every argument with hidden characters escaped, and hides secret-named values behind a short fingerprint. Agent tabs the dock opened are not asked, except about files.

`attach_file`, `add_pdf` and `import_file` take a path given exactly: absolute, with no spaces at its ends, no line break and no `.` or `..` parts. A file with more than one hard link is refused. A file in the `Agent` folder of the FormCite data folder (made private to you) is read without a question about the file. Any other file, or a link out of that folder, is asked about every time, Deny or Allow once, with the file named. The file is opened once and must be the one that was checked, and goes through a private copy, so what is stored is what was checked. For an agent, `mode: link` is stored as a copy: the library never keeps a path an agent gave. A dock tab's token reaches `/mcp` only.

### Everything else a person does (0.16.0)

An agent can do in FormCite what a person can. The tools in `backend/app/mcp/tools_parity.py` cover the rest of the library, and three of them run the open window's own commands. A permanent delete carries `destructiveHint: true`, so a client asks the person first, and `delete_items_forever` and `empty_trash` also need `confirm: true`.

| Tool | Read-only | What it does |
| - | - | - |
| `edit_item` | no | change any field (`fields`) or replace the record (`csl`) |
| `trash_items`, `restore_items`, `list_trash` | no, no, yes | the Trash, as Move to Trash and Restore do |
| `delete_items_forever`, `empty_trash` | no, destructive | delete for good (`confirm: true`) |
| `list_notes`, `add_note`, `edit_note`, `delete_note` | yes, no, no, destructive | an item's notes |
| `untag_item`, `rename_tag`, `delete_tag` | no, no, destructive | tags (a tag by id or name) |
| `list_attachments`, `attach_file`, `remove_attachment` | yes, no, destructive | attachments with their paths on disk; copy or link a file |
| `get_fulltext`, `fetch_pdf`, `add_pdf` | yes, no, no | where the PDF is; fetch it from arXiv; add a PDF by the identifier in it (the last two reach the network) |
| `list_relations`, `relate_items`, `unrelate_items` | yes, no, no | related and cites links |
| `list_saved_searches`, `run_search`, `save_search`, `edit_saved_search`, `delete_saved_search` | yes, yes, no, no, destructive | saved and rule searches |
| `find_duplicates`, `merge_duplicates` | yes, destructive | the Duplicates view |
| `export_references` | yes | BibTeX, RIS, CSL-JSON or FormTxt of ids, a collection, a tag or the library |
| `import_file`, `list_import_batches`, `undo_import`, `keywords_to_tags` | no, yes, destructive, no | imports and their batches |
| `list_libraries`, `create_library`, `use_library` | yes, no, no | libraries; the window follows a switch |
| `list_untitled`, `title_suggestions`, `title_lookup` | yes | the Needs a title view (`title_lookup` reaches the network) |
| `network_status` | yes | the network switches and recent calls; only the person turns the switches |
| `window_commands` | yes | the commands the open window offers, each with typed arguments |
| `window_command_run` | no | run one in the window, where the person sees it; answers when it finished or a run id |
| `window_command_result` | yes | the state and result of a run |

Collections (create, rename, delete, file and unfile items, batch add) are their own tools, in the table above.

### Lookups are queued, batched and polite (0.16.0)

`lookup_preview`, `add_by_identifier` and `add_by_identifiers` put a job on one queue (`backend/app/services/lookup_jobs.py`) and wait for it at most `wait_seconds` (default 20; over HTTP never past 22 s after the request arrived, so the answer always beats the 30 s limit). What is not finished goes on in the background: the answer says "Not finished yet", names a `job_id`, and `lookup_status` reports each identifier as `queued`, `working`, `added`, `existing`, `found` or `failed`, and each arXiv PDF as `queued`, `attaching`, `attached` or why not. The arXiv ids of one job are fetched in one `id_list` query, records are cached for an hour, and every arXiv host (`export.arxiv.org`, `oaipmh.arxiv.org`, `arxiv.org`) shares one pace of one request every 3 seconds; a 429 or 503 is retried twice after the server's `Retry-After` or 4 and 8 seconds. With `on_duplicate` left out or `skip`, adding is idempotent: a repeated or retried call reports the item already there as `existing` and makes no second one. With `add`, each call that starts its own job adds one more copy. Identifiers sent again with the same options while their job is unfinished join that job; a call with another `on_duplicate` gets its own.

### Compact results (0.16.0)

An item in a tool result is compact: `id`, `title`, `year`, `authors` (the first three family names and "and N more"), `author_count`, `identifiers` (`doi`, `arxiv`, `isbn`, `pmid`, `url` when present), `tags`, `collections` and `attachment_count`. `fields` adds named parts (`abstract`, `container_title`, `issued`, `type`, `url`, `csl`, `creators`, `notes`, `attachments`, `relations`, `snippet`, `created_at`, `updated_at`, `batch_id`); `full: true` answers the stored item whole. A 200-author paper was 60,421 characters whole and is 774 compact.

The window commands are what a person does with menus, buttons and right-click menus: every view, selecting and revealing an item, search, sort and scope of the list, the reader (`item.view`), copying a citation, Preferences at a section, appearance, theme and accent, switching library, the Add dialog, and the collection commands. `window_commands` lists them with their arguments, such as `list.sort(key: title|creator|year|type|added|updated, desc?: boolean)`; `window_command_run` with `{"command": "list.sort", "args": {"key": "year", "desc": true}}` runs one and answers what the window shows afterwards (view, scope, search, sort, selection and counts). They need the engine's `/mcp` with a token that may write, which is what the dock's agent tabs get, and an open window; over stdio, or with the window closed, `window_commands` says so and the headless tools still work. The approvals under Connections, the network switches, the token store, the clipboard edit commands and Close Window are never offered, whatever the token. How the bridge works is in [WINDOW.md](WINDOW.md).

## Results and errors

A tool result holds a short plain text block a model can read (an item line is `id · first author (year) title`; a citation or bibliography is its formatted text), a second text block with the same data as JSON, and `structuredContent` with the service's own answer.

- Bad arguments (a missing or unknown argument, a wrong type) and every refusal by a service (an item that is not found, a style that does not exist, the network turned off) answer a result with `isError: true` and the service's own sentence.
- An unknown tool, a `tools/call` without a name, or arguments that are not an object answer JSON-RPC error -32602.
- An unknown method answers -32601, a message that is not a JSON-RPC 2.0 object -32600, a line that is not JSON -32700. An unexpected failure answers -32603 with a plain sentence; the detail goes to stderr, never a traceback to the client.
- A notification, such as `notifications/initialized`, gets no answer.

## Protocol revision

The server speaks the revision 2025-11-25 with the `initialize` handshake, and also accepts 2025-06-18. When the client asks for one of those, the server answers the same; otherwise it answers 2025-11-25, and the client decides whether to go on. The `initialize` answer carries `capabilities: {"tools": {"listChanged": false}}`, `serverInfo` with FormCite's version, and short `instructions`. `ping` answers an empty result.

The current revision on modelcontextprotocol.io is 2026-07-28, which replaces the handshake with per-request metadata and a `server/discover` method. This server does not implement that revision yet: a client that speaks only 2026-07-28 cannot use it.

## Over local HTTP

The same tools are served by the running engine at `POST /mcp`, for a client that speaks the Streamable HTTP transport. There a service token decides what is offered: a token that may only read gets the read-only tools, and a token that may write gets the write tools too. The address, the headers, a curl walk through `initialize`, `tools/list` and `tools/call`, and what is not offered (no stream, no sessions) are in [MCP_HTTP.md](MCP_HTTP.md). How a token is asked for and approved is in [SERVICE_TOKENS.md](SERVICE_TOKENS.md).

## Specification pages used

Fetched from modelcontextprotocol.io on 2026-11-27:

- Lifecycle, revision 2025-11-25: `https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle` (the `initialize` request and answer, `notifications/initialized`, version negotiation)
- Tools, revision 2025-11-25: `https://modelcontextprotocol.io/specification/2025-11-25/server/tools` (`tools/list` and `tools/call`, structured content, protocol errors and tool execution errors)
- Transports, revision 2025-11-25: `https://modelcontextprotocol.io/specification/2025-11-25/basic/transports` (stdio: newline-delimited messages, no embedded newlines, logs on stderr, nothing but MCP messages on stdout)
- Schema, revision 2025-11-25: `https://modelcontextprotocol.io/specification/2025-11-25/schema` (`ToolAnnotations`: `title`, `readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint` and their defaults; `CallToolResult.isError`)
- Versioning, current revision: `https://modelcontextprotocol.io/specification/latest/basic/lifecycle` (2026-07-28 and its handshake-free model)
