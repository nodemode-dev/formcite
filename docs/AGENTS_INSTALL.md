# Agents install

`./formcite agents install` registers FormCite's MCP server with the agent clients on this computer, for the person running it, and copies the `formcite` skill (`.claude/skills/formcite/`) where those clients read skills. It writes only under the home folder of the person who runs it, and only the files below. `formcite.bat agents install` does the same on Windows.

## Commands

| Command | What it does |
| --- | --- |
| `./formcite agents install --dry-run` | Prints every file it would write or copy and changes nothing |
| `./formcite agents install` | Registers the server read-only with all five clients |
| `./formcite agents install codex cursor` | Only the clients named (`claude`, `codex`, `cursor`, `antigravity`, `opencode`) |
| `./formcite agents install --allow-write` | Registers `./formcite mcp --allow-write`, so the write tools are listed. Only with this flag |
| `./formcite agents check` | Reports, per client, whether `formcite` is registered and whether it is read-only or write-enabled, and whether the skill copies are present |

Running install twice changes nothing the second time: each line reads "already". Running it with `--allow-write` after a read-only install switches the existing `formcite` entry to the write-enabled one, and running it again without the flag switches it back.

## What it writes, per client

The server command is the absolute path of this checkout's `formcite` launcher (`formcite.bat` on Windows) with the arguments `run mcp`. An entry an older FormCite wrote with `mcp` alone keeps working and is updated by the next install.

| Client | File | Entry |
| --- | --- | --- |
| Claude Code | its own user config, through `claude mcp add --scope user formcite -- [path]/formcite run mcp` | When the `claude` command is not on the path (or `FORMCITE_CLAUDE_BIN`), nothing is run and the command is printed for the person |
| Claude Code skill | `~/.claude/skills/formcite/` | A copy of the skill folder |
| Codex | `$CODEX_HOME/config.toml`, else `~/.codex/config.toml` | A `[mcp_servers.formcite]` table with `command`, `args`, `startup_timeout_sec = 90`, `tool_timeout_sec = 600` |
| Codex and Cursor skill | `~/.agents/skills/formcite/` | A copy of the skill folder |
| Cursor | `~/.cursor/mcp.json` | `mcpServers.formcite` = `{"command": ..., "args": ["run", "mcp"]}` |
| Antigravity | `~/.gemini/config/mcp_config.json` | `mcpServers.formcite`, the same shape. An older `~/.gemini/antigravity-cli/mcp_config.json` is reported and left alone |
| OpenCode | `$XDG_CONFIG_HOME/opencode/opencode.json`, else `~/.config/opencode/opencode.json` | `mcp.servers.formcite` = `{"type": "local", "command": [..., "run", "mcp"]}`, since 0.19.0; the skill goes to `~/.agents/skills/formcite/` |

## What it never touches

- Any other server in the same file. Only the `formcite` key or table is added or replaced.
- A `formcite` entry FormCite did not write (one whose command is not this launcher): install says "left alone" and moves on.
- A file that is not valid JSON or not an MCP servers file: reported, left alone.
- Anything in this repository, and anything outside the files above.

Before a config file that already exists is changed, a copy is kept beside it as `[file].bak-YYYYMMDD-HHMMSS`.

## How to undo it

- Claude Code: `claude mcp remove formcite --scope user`, and delete `~/.claude/skills/formcite/`.
- Codex: delete the `[mcp_servers.formcite]` table from the config file, or restore the `.bak-` copy; delete `~/.agents/skills/formcite/`.
- Cursor and Antigravity: delete the `formcite` key under `mcpServers`, or restore the `.bak-` copy.
- OpenCode: delete the `formcite` key under `mcp.servers`, or restore the `.bak-` copy.

There is no uninstall verb; the undo is these edits by hand. `./formcite agents check` confirms the result.

## Trying it safely

Point `HOME` at an empty folder to see the whole effect without touching a real home:

```bash
HOME=/tmp/fc-home ./formcite agents install --dry-run
HOME=/tmp/fc-home ./formcite agents install
HOME=/tmp/fc-home ./formcite agents check
```

The server it registers is the one `./formcite mcp` starts. It answers on stdio and is read-only unless the person passed `--allow-write` at install.
