# Manual: Connections, agents and the Assistant

Other Form apps (FormAT, FormTxt and the rest) and your AI agents can use your library, but only after you approve them. Nothing reaches the library without a token you approved.

## Connections

**View, Connections** (Mod+4). **Library, Check for Connection Requests** looks again.

| Group | What you can do |
|---|---|
| Requests (**Waiting for your answer**) | **Approve** (read and add), **Approve reading only**, or **Deny** |
| **Approved, waiting for the app to collect** | How long the app has left to collect its token; **Withdraw approval** takes it back |
| **Connected apps** | Every app with a token; **Remove access** at any time |

To connect FormAT, for example: in FormAT open Settings, FormCite and pair; then approve its request here. FormPDF and form.md connect the same way and are listed as **FormPDF** (`formpdf`) and **form.md** (`formmd`).

An app you approve can search and cite, and it can read the text of the PDFs in your library, for example to look something up while you translate. It does not see your notes. With reading only it does not learn where your files are.

An app that asks again gets a row of its own, and the earlier row stays until it is answered or fifteen minutes pass. If two rows have the same name and you cannot tell which is yours, deny both and ask again from the app.

## The agent dock

**View, Agent Dock** (Mod+J) opens the dock along the foot of the window: shell tabs on this computer, and a tab for Claude Code, Codex, OpenCode, Grok Build, Cursor, Antigravity or Ollama when that program is installed. Each agent tab gets its own token, which is revoked when the tab closes. **View, Install Agent Program** has **Install Claude Code**, **Install Codex**, **Install OpenCode**, **Install Grok Build**, **Install Cursor**, **Install Antigravity** and **Install Ollama**: each runs the maker's own installer in a dock tab, with the command shown. Preferences, Agents, **Show the agent dock** keeps it shown.

The dock is handy for the command line: `./formcite cli format --style apa --ids ITEM_ID` prints a bibliography in a tab.

## Agents outside FormCite

1. Run `./formcite agents install --dry-run` to see what it would write, then `./formcite agents install` (it sets up Claude Code, Codex, Cursor, Antigravity and OpenCode). Add `--allow-write` only if agents may add items, import and tag.
2. Start the agent; it reaches FormCite through `./formcite mcp`.
3. Every change an agent asks for is asked about in the FormCite window before it runs. Deleting for good asks first. Approving connections and the network switches stay yours.

Agents can also drive the window itself: you watch each step happen.

## Providers and the Assistant

1. **Preferences, Providers**: pick the **Provider in use** (OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio), or **Add your own provider (OpenAI-compatible)**. Set its **Address**, **List Models** and pick a **Model**, paste the key and **Save Key** (**Remove Key** forgets it). Keys are kept in your system keychain, or sealed in a file only you can read, and go only to that provider.
2. Choose **Turn on the Assistant**.
3. The Assistant appears as a tab in the agent dock. Ask in plain words; it runs FormCite's own window commands, each shown as it runs.

Related: [[User-Manual]] · [[Agents-and-MCP]]
