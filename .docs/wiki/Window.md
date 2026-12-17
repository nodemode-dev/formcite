# Window

The window is FormCite's interface: vanilla TypeScript built by Vite (ports 5330 for dev and 5331 for preview, host false). The same build runs in a browser, in the Tauri desktop shell and in the Android WebView. A DOM-free engine holds the state and the command registry; the UI only renders. The person-facing description of every view is `docs/WINDOW.md`.

## Layout

| Path | What lives there |
|---|---|
| `frontend/src/main.ts` | Entry: engine, extensions, mount |
| `frontend/src/engine/` | No DOM: the store and command registry (`index.ts`, `commands.ts`, `state.ts`, `events.ts`), and one module per area (`library.ts`, `itemlist.ts`, `detail.ts`, `add.ts`, `review.ts`, `titles.ts`, `connections.ts`, `preferences.ts`, `reader.ts`, `live.ts`), plus the agent bridge's command descriptions (`bridge.ts`) |
| `frontend/src/io/` | Engine calls: `api.ts`, `window-key.ts`, the changes stream (`changes.ts`), the agent bridge (`bridge.ts`) and one module per area |
| `frontend/src/ui/` | Rendering: `app.ts`, `home.ts`, `side.ts`, `itemlist.ts`, `detail.ts`, `add.ts`, `trash.ts`, `duplicates.ts`, `titles.ts`, `connections.ts`, `preferences.ts`, `reader.ts`, `assistant.ts`, `termux.ts`, `android.ts` |
| `frontend/src/ui/menus.ts`, `menu.ts`, `native-menu.ts`, `titlebar.ts` | Menu labels and keys, the drawn menu bar and row menu, the macOS native menus, the drawn titlebar |
| `frontend/src/ui/parity.ts` | Commands added so an agent can do what a person does (`window_commands`) |
| `frontend/src/dock/` | The family's shared agent dock (`CONTRACT.md`, `MANIFEST.json`), wired through `frontend/src/dock-adapter.ts` |
| `frontend/src/styles/` | The tokens file with the z-index scale, and one sheet per area |

## How it works

Every action is a command in the engine's registry. The menus (`MENUS` in `frontend/src/ui/menus.ts`), keyboard shortcuts, the item list's right-click menu and the agent bridge all run commands by id. The item list renders only the rows on screen and asks the engine where a changed row falls, so it stays smooth with thousands of items. Live changes from other doors arrive on `GET /api/changes/stream` and touch only the rows and counts that changed.

## The contract

1. A new action is a command in the registry, with a menu entry and keys in `frontend/src/ui/menus.ts` where it has them, and a description in `frontend/src/ui/parity.ts` if agents may run it.
2. No DOM flash and no wholesale re-render; every container exists before first paint.
3. Colours and z-index come from the tokens file; icons are inline `currentColor` SVG.
4. Commands that touch connections, network switches, the token store, the clipboard edits or Close Window are never offered to agents.

## Gotchas

- `frontend/HASHOUT_LOG.md` still says "Current build version: v0.15.0"; the v0.19.x releases did not bump it.
- Ctrl and Cmd with + and - zoom the interface, except in the paper reader, where they zoom the page.

## Related

[[Architecture]] · [[Engine]] · [[User-Manual]]
