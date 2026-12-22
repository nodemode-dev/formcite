# Manual: Menus, shortcuts and Preferences

Mod is Cmd on macOS and Ctrl elsewhere. On macOS the menus are in the system menu bar; on Windows and Linux FormCite draws them in its own titlebar, where a FormCite menu comes first.

## Menus

| Menu | Items |
|---|---|
| **FormCite** | **About FormCite**, **Home** (Mod+Shift+H), **Preferences...** (Mod+,) |
| **File** | **Add by Identifier...** (Mod+N), **Import...** (Mod+I), **Export...** (Mod+E); **New Collection** (Mod+Shift+N); **Home** |
| **Edit** | **Undo** (Mod+Z), **Redo** (Mod+Shift+Z), **Cut**, **Copy**, **Paste**, **Select All**; **Find in Items** (Mod+F) |
| **View** | **Items** (Mod+1), **Duplicates** (Mod+2), **Trash** (Mod+3), **Connections** (Mod+4); **Appearance**: **System**, **Light**, **Dark**; **Zoom In**, **Zoom Out**, **Actual Size**; **Agent Dock** (Mod+J); **Install Agent Program** (Claude Code, Codex, OpenCode, Grok Build, Cursor, Antigravity, Ollama); **Use the Desktop's Titlebar** (Linux) |
| **Library** | **View Paper** (Mod+O), **Open in System Viewer** (Mod+Shift+O); **Copy Citation** (Mod+Shift+C), **Copy Bibliography Entry** (Mod+Alt+C); **Move to Trash** (Mod+Backspace); **Check for Connection Requests** |
| **Window** | **Minimize** (Mod+M), **Zoom**, **Enter Full Screen**, **Close Window** (Mod+W). On Android: **Enter Full Screen** and **Agent Dock** |
| **Help** | **About FormCite** |

## Other keys

| Keys | Where | What it does |
|---|---|---|
| Ctrl or Cmd with +, - and 0 | Anywhere but the reader | Interface size (in the paper reader they zoom the page) |
| Up, Down, Home, End, Left, Right, Enter, Space | Collections tree | Move, open, close, pick |
| Enter, Escape | A field in the details pane | Save, or put the old value back |
| Mod+Enter | A note | Save the note |
| Alt+Up, Alt+Down | A creator | Move it up or down |
| Esc | Paper reader | Back to the list |
| Right-click or the Menu key | Item list | The row menu |

## Preferences

**Preferences...** (Mod+,). Each switch saves itself as soon as you change it. The sections scroll in one window, the tabs beside it jump to each, and the window moves by its title. The side panel's edge drags to resize it, double-click resets it, and the arrow on the edge hides or shows it. Sections:

| Section | Settings |
|---|---|
| **General** | **Startup**: **Show Home at launch**; **Add to the applications menu (AppImage)** (Linux AppImage) |
| **Appearance** | **Theme** (the Form family's 26 themes, then FormCite's own looks; FORM-DARK the default for new people, or follow the system; also **View**, **Theme**) and **Accent color**; **Interface size** (75 to 150 percent, or 50 to 200); **Details pane**: the title field, **Grow with the title** or **Fixed height** |
| **Network** | **Lookups**: **Allow network lookups** (the master switch), a switch for each service with what it is for, the **Contact address** sent to services that ask for one; **Recent calls** with **Refresh** |
| **Libraries** | The libraries in the data folder, which is open, switching, and **Create** |
| **Titlebar** | **Use the desktop's titlebar** (Linux desktop app only) |
| **Agents** | **Show the agent dock**, and **Show agent dock tour again** (the tour shows by itself once, the first time the dock opens) |
| **Providers** | Language model providers and the Assistant; see [[Manual-Connections-and-Agents]] |

`docs/WINDOW.md` lists only Appearance, Network and Libraries; the app has the seven sections above.

Related: [[User-Manual]]
