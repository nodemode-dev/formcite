# Agents and MCP

Other apps and AI agents reach a FormCite library through two doors, both closed until the person approves: the cite service at `/api/cite/v1` for apps (`docs/CITE_SERVICE.md`), and the MCP server for agents, over stdio (`./formcite mcp`) or over local HTTP at `/mcp` on the running engine (`docs/MCP.md`, `docs/MCP_HTTP.md`). The window's agent dock opens agent programs in tabs with a token of their own.

## Layout

| Path | What lives there |
|---|---|
| `backend/app/mcp/tools.py`, `backend/app/mcp/tools_parity.py` | The tool tables: library reads, citations, lookups, writes, and everything else a person does (edit, trash, notes, attachments, PDFs, duplicates, saved searches, import and export, libraries) |
| `backend/app/mcp/protocol.py`, `backend/app/mcp/stdio.py`, `backend/app/mcp/http.py` | JSON-RPC handling and the two transports; standard library only, no MCP SDK |
| `backend/app/mcp/consent.py` | Every change is asked about in the window before it runs |
| `backend/app/service/` | Tokens, pairing and the write log of the cite service (`docs/SERVICE_TOKENS.md`) |
| `backend/app/routers/cite_read.py`, `backend/app/routers/cite_write.py` | The cite service |
| `backend/app/services/window_bridge.py`, `frontend/src/io/bridge.ts` | `window_commands`, `window_command_run` and `window_command_result`: agents run the open window's own commands |
| `setup/agents.py` | `./formcite agents install`, `check` |
| `.claude/skills/formcite/`, `.claude/skills/formcite-harness/` | The skill for using FormCite, and the map for changing it |

## The apps that call the cite service

| App | Host id | What it uses |
|---|---|---|
| FormPDF | `formpdf` | Search, the item of the open PDF, the text of reference PDFs, citations and bibliographies in the document's or the translation's language |
| form.md | `formmd` | The same, and it can send the references along when the library is on another computer |
| FormAT, FormTxt and the others | `format`, `formtxt`, ... | Search, items, citations, bibliographies, adding by identifier |

| Route (`docs/CITE_SERVICE.md` has each in full) | Answer |
|---|---|
| `GET /items/{id}/text?from=&count=` | The text of the item's PDF in paragraphs, each with its page |
| `GET /search?q=&in=files` | Passages from the PDFs, with the item, the page and the paragraph |
| `GET /items/by-file?sha256=` | The item that holds a file |
| `POST /cite`, `/bibliography`, `/document` with `items` | The same formatting for references the caller sends as CSL-JSON |

`backend/app/lookup/pdf_text.py` finds the paragraphs, `backend/app/services/filetext.py` reads each PDF once, and `backend/app/store/filetext.py` keeps the text in `filetext.sqlite` beside the library. `/status` lists what an engine has in `features`.

## How each agent connects

| Agent | `./formcite agents install` | In the dock |
|---|---|---|
| Claude Code | `claude mcp add --scope user formcite`, skill in `~/.claude/skills/formcite/` | Claude Code tab |
| Codex | `[mcp_servers.formcite]` in `~/.codex/config.toml`, skill in `~/.agents/skills/formcite/` | Codex tab |
| Cursor | `mcpServers.formcite` in `~/.cursor/mcp.json` | Cursor tab |
| Antigravity | `mcpServers.formcite` in `~/.gemini/config/mcp_config.json` | Antigravity tab |
| OpenCode (since v0.19.0) | `mcp.servers.formcite` in OpenCode's opencode.json | OpenCode tab |
| Grok Build | Not set up by `agents install` (the repository has no .mcp.json for it to read) | Grok Build tab, reaching FormCite through a private .mcp.json in its own working folder |
| Ollama | Not an MCP client | Ollama tab |

`./formcite agents install --dry-run` shows every file first; `--allow-write` registers the write-enabled server; naming clients (`claude`, `codex`, `cursor`, `antigravity`, `opencode`) limits it. Each dock tab gets its own token, revoked when the tab closes, and only the FormCite window can open one. On Android the dock has the Assistant and Termux Agents tabs instead; see [[Android]].

## Consent

- `./formcite run mcp` lists only read-only tools; `--allow-write` adds the write tools. `./formcite run mcp --check` prints the server's name, version and tool count. The installed app's `formcite-engine` takes the same words.
- Every tool that changes the library is asked about in the FormCite window before it runs, whoever calls it (since v0.17.0).
- Another app asks for a token; the request shows under Connections (and in `./formcite cli service requests`), where the person approves read, or read and add, or denies. Access can be removed there at any time. `./formcite cli service log` shows everything a token holder added.
- Approving connections and the network switches are never offered to agents.

## The Assistant

The Assistant (since v0.19.0) is a dock tab that sends a request in words to the provider chosen in Preferences, Providers and runs FormCite's own window commands, each shown as it runs. It is off until turned on there.

## The contract

1. A new capability gets an MCP tool in the tool tables with honest `readOnlyHint`, `destructiveHint` and `openWorldHint`; a tool that reaches the network goes through `backend/app/net`.
2. A write tool is listed only with `--allow-write` and asks in the window before it runs.
3. A window command offered to agents is described in `frontend/src/ui/parity.ts`; connections, network switches, tokens, clipboard edits and Close Window stay with the person.

Related: [[Manual-Connections-and-Agents]] · [[Engine]] · [[Architecture]]
