# Changelog

## 0.21.0

FormPDF and form.md can cite from your library and look things up in its PDFs, and records that used to stop a citation no longer do.

### New
- **FormPDF 0.75.0 and form.md 0.72.0 connect to FormCite** and show under their own names in Connections, where you approve them.
- **An app you approve can read and search the text of the PDFs in your library**, for example to look something up while you translate, and can find the item of a PDF it has open. A PDF is read once, the first time an app asks, and its text is kept beside the library on your computer. A scanned PDF with no text layer has nothing to read.
- **An app can send references along with its request**, so a page can be formatted when its sources are not in your library. FormCite does not store them.

### Changed
- Reading, the permission apps already had, now includes the text of your PDFs. It does not include your notes or where your files are. Connections says so before you approve, and you can take an app's access back there.

### Improved
- An app can ask for a citation language alone, such as `de`, or one with a region FormCite does not have, and gets the nearest one.

### Fixed
- A record with a date range, a date in words, a custom field or a list of categories stopped the whole citation or bibliography. A range now shows its first date, a date in words its year, and fields the styles cannot use are left out.

## 0.20.2

A reliability release of 25 December 2026: one odd date no longer stops a bibliography or an export, and saved searches do what their rules say.

### Changed
- **Every pairing request stands on its own.** An app that asks again gets a new request, and one that is waiting for your answer keeps its access and its secret. If two rows in Connections have the same name and you cannot tell which is yours, deny both and ask again from the app.
- **Saved searches answer by the operator written in them.** A tag rule with `contains` can now find more items, a creator rule with `is` can find fewer, and `is_not` on `has_attachment` or `has_note` finds the items without one. Look over the searches you saved with these.
- `./formcite cli export --out FILE` keeps a file that is already there and says so. `--force` replaces it, in one step, so a failed export leaves the old one whole.

### Fixed
- **One item with an odd date no longer stops the whole bibliography.** A date such as "in press", "Spring 2020" or "2019/2020" is printed as it was written, and a range of years prints both years.
- One item whose access date holds text no longer stops the BibTeX export of the whole library.
- A tilde and a caret in a title survive a BibTeX export. The tilde used to turn into a space, and the caret stopped the LaTeX build.
- A RIS date with an impossible month or day keeps the part that is right. The citation used to print the wrong month.
- A search rule with a value it cannot use, such as text for the year or a list for the title, says what to fix instead of failing.
- The item list names a book with several editors and no author as it does one with several authors, and connected apps show the same name.
- Asking an agent for a second copy of a paper, while its first request was still running, now adds the second copy.
- A PDF attached under a name without `.pdf` is seen as a PDF, so FormCite no longer downloads the paper again.

## 0.20.1

A small fix release.

### Fixed
- Right-clicking the window no longer opens the browser's menu (Back, Refresh, Save as, Print). Text fields and the terminal keep Cut, Copy and Paste, and FormCite's own right-click menu on the item list works as before.

## 0.20.0

The side panel resizes and hides, Preferences scrolls in one window you can move, all 26 family themes are here, and an installed FormCite serves agents by itself.

### New
- **The side panel** drags to any width from 180 to 420 pixels, resets with a double-click, and hides or shows with the arrow on its edge. Preferences, Agents and Local only sit at its foot.
- **Preferences is one scrolling window.** The tabs beside it jump to each section and follow as you scroll, sections fold, and the window moves by its title and opens where you left it.
- **All 26 family themes**, with Graphite, Cocoa and a white Paper new, in Preferences and in View, Theme. FormCite's own looks stay, under More looks. Themes that had other names now use the family's: Night is NodeMode Dark, the old Graphite is GitHub Dark and the old Paper is Light. Their colours, and the theme you chose, are the same.
- **Every list to choose from is FormCite's own**, in your theme, with arrow keys, and a search when it is long.
- **Agents can use an installed FormCite with no checkout:** `formcite-engine run mcp`. From a checkout it is `./formcite run mcp`; `mcp` alone still works, and `run mcp --check` prints what the server offers.

### Changed
- The settings button is the family's solid gear.
- The splash is the family's dark card, whatever your theme.
- Opening Preferences no longer reads your provider keys from the system's password store. A key is read only when it is used. When the password store refuses a key, it is sealed in a file only you can read.

### Fixed
- **The agent dock's tour shows once.** It came back at every start. Preferences, Agents has "Show agent dock tour again".
- The dock's size, the side panel's width and other window settings last between starts.
- **Windows: two ways a start could hang are closed.** The engine no longer asks a Windows service (WMI) that may never answer, and nothing it loads or starts can wait on the pipe to its window, which stopped FormWav on one PC. Neither was reported for FormCite.
- **Windows: a faster start.** The engine no longer unpacks itself each time, which some antivirus programs held up.
- Alt with a letter no longer opens a menu behind Preferences.

## 0.19.1

A small fix release.

### Fixed
- The Android app builds again: the build fetches Android's Python runtime from a second source when the first is busy, and checks that both serve the same file.

## 0.19.0

FormCite on Android, language model providers with an Assistant that runs FormCite's own commands, OpenCode and Ollama in the agent dock, and FormCite's own titlebar on Windows and Linux.

### New
- **FormCite for Android** (Android 14 and newer, 64-bit Arm): tablets, Samsung DeX, Chromebooks and phones, with the same window and the same engine running inside the app. Open or share a BibTeX, RIS or CSL JSON file, or shared text, to FormCite and it is imported into your library. Export goes through Android's save sheet. A wide window with a mouse gets the desktop layout, a tablet a touch-sized one and a phone one column, and the whole menu row stays on every size, scrolling sideways when narrow.
- **Agents on Android run in Termux.** The dock's Termux Agents tab lists Claude Code, Codex, OpenCode or Grok Build when Termux has them, starts each in a Termux session, and otherwise explains the two steps that let FormCite start them.
- **Language model providers** in Preferences, Providers: OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, and any OpenAI-compatible provider of your own, each with its address, model (typed or picked from its model list) and key.
- **The Assistant**, off until you turn it on in Preferences, Providers: a tab in the agent dock where you ask in plain words and the provider you chose runs FormCite's own window commands, each one shown as it runs.
- **OpenCode and Ollama join the agent dock** and View, Install Agent Program. `./formcite agents install` also registers FormCite's MCP server with OpenCode.
- **FormCite's own titlebar on Windows and Linux**, with the menus in it, minimize, maximize and close at the right, resize edges on every side, and the empty part to drag or double-click.
- **Linux: Use the Desktop's Titlebar** in View and in Preferences, Titlebar gives the window your desktop's titlebar with the menus in a row under it.

### Changed
- **Grok is listed as Grok Build.** Cursor is also found as `cursor` and Antigravity as `antigravity`.
- **On macOS the menus are only in the menu bar** at the top of the screen. The Menus in Window option is gone.
- **Provider keys are kept in your system keychain** (macOS Keychain, Windows Credential Manager, or a Linux Secret Service). Where there is none they are sealed in a file only you can read, with its key kept apart in your user settings folder, and on Android with a key the Android Keystore holds. A key is sent only to its provider's own address.

## 0.18.0

FormCite joins the Form family's suite release: Grok in the agent dock, Install buttons for the agent programs, safer program starts on Windows, 26 themes, an interface size, and a menu entry for the Linux AppImage.

### New
- **Grok is the fifth agent program** in the dock, beside Claude Code, Codex, Cursor and Antigravity. Its tab reaches FormCite's tools through a `.mcp.json` in its own working folder that only you can read, with a token that ends when the tab closes.
- **Install buttons.** A program that is not on this computer has an Install button in the dock's More agents menu, and Claude Code's not-installed note has one too. One click runs the maker's own installer in a dock tab, with the command shown; when it ends, FormCite looks for the program again and opens it. View, Install Agent Program has the same five commands.
- **The dock opens on Claude Code** when no tab is open and Claude Code is installed.
- **26 themes**, among them FORM-DARK, the family's own dark theme, Dusk, Fjord, Aurora and the light Blossom, with FormCite's own themes kept. **New people start in FORM-DARK with FormCite's coral accent (#ff7f66).** If you used FormCite before, your theme and accent stay exactly as they were, and you can switch in Preferences, Appearance at any time.
- **Text on the accent colour stays readable:** buttons and badges filled with the accent use black or white text, whichever reads better on your colour.
- **Interface size** in Preferences, Appearance: 75, 90, 100, 110, 125 or 150%, or any size from 50 to 200%. View has Zoom In, Zoom Out and Actual Size, and Ctrl+ and Ctrl- (Cmd on a Mac) and Ctrl+0 change it too, except in the paper reader, where those keys keep zooming the page. The desktop app applies it before the window first shows.
- **Linux AppImage: FormCite adds itself to your applications menu** with its icon the first time it starts, and keeps the entry pointing at the AppImage if you move it. A notice says so and offers Remove; Preferences, General has "Add to the applications menu (AppImage)" to turn it off at any time. The deb and rpm packages have their own entry and are not affected.
- The side panel header shows FormCite's icon, its name and "by nodemode.ai".

### Changed
- **Every agent program is found and started by the Form family's shared finder.** It looks where installers put each program (your settings, the engine's PATH, the usual install folders and your shell's PATH) and its message says where it looked when a program is missing or does not start.
- On Windows, a shell tab starts your own shell (`COMSPEC`, or PowerShell) in its folder, with no words for the command interpreter to read.

### Fixed
- **Windows: agent programs installed as `.cmd` or `.bat` files were started through `cmd.exe` with no check of their words,** so a word holding `&`, `|`, `%` or a quote could be read as a command. npm and other shims now start their own program directly, and any other batch file is started through `cmd.exe` only when every word passes through unchanged; a path with a space falls back to its short name. Claude Code's connection settings and its note go in private files instead of on the command line, and a first message that cannot be passed safely is typed into the tab when it is ready. `./formcite agents install` starts `claude` the same way.
- **The Windows installer stops a running FormCite engine** before it replaces or removes files, so an update no longer stops with a file-in-use error.
- Linux AppImage no longer crashes at start on Wayland desktops; it uses the system's Wayland libraries when present; FORMCITE_BUNDLED_WAYLAND=1 keeps the AppImage's own copies; deb, rpm and Flatpak are not affected.
- AMOLED Black is now black on every surface.

## 0.17.0

Agents change your library only when you say yes. The window asks about each change, tool by tool, the engine answers only the window it opened, and files an agent hands FormCite stay in the folder you set aside for them.

### Changed
- **Every change an agent asks for is asked about in the FormCite window:** Deny, Allow once, or Always for that one tool until FormCite restarts. Deleting for good, emptying the Trash, switching or making a library and running a window command never offer Always. With no window open, the change is refused. Before, a token that may write changed the library with no question.
- **Only the window FormCite opened can read the library through the engine.** Reading needed no key before. `./formcite serve` in a terminal prints its own address with a one-time code; with no terminal it hands its key to no window. A reload keeps working.
- **Agents get a fresh key each time FormCite starts**, kept in `agent-key` in the data folder and readable only by you. `./formcite mcp --allow-write` now sends each change to the running FormCite, which asks you, instead of writing the library itself.
- **Files for `attach_file`, `add_pdf` and `import_file` belong in the `Agent` folder** of the FormCite data folder. Any other file is asked about every time, with the file named.
- **The command line makes read tokens only.** A token that may write is approved in the window's Connections view.

### Fixed
- Every agent tool now states all four hints, and the tools that overwrite or run window commands are marked as such.

## 0.16.1

A fix release for Linux outside Debian and Ubuntu: lookups reach their services, and the agent dock's terminals run system programs.

### Fixed
- **Adding a paper by DOI failed on NixOS, Fedora, Arch and openSUSE** with "certificate verify failed: unable to get local issuer certificate", and so did every other online lookup. The engine looked for trusted certificates only where Debian and Ubuntu keep them. It now uses the certificates of the system it runs on, wherever that system keeps them, together with a copy of Mozilla's list that it carries itself. If it still finds none, it says so and names `SSL_CERT_FILE`. (#21)
- **Programs started in the agent dock's terminal could stop with "symbol lookup error"**, for example `/bin/sh: undefined symbol: rl_completion_rewrite_hook` on NixOS, which also broke Claude Code's hooks there. They loaded the engine's own older copies of system libraries. Terminals, the browser, the system viewer and FormPDF are now started with your own library path. (#20)

## 0.16.0

Read a paper inside FormCite, see agents' changes in the open window as they happen, and let Claude Code and the other agents do everything you can do in the app, collections included.

### New
- **View paper.** A paper's PDF opens inside the window: continuous pages drawn sharp at any zoom, page thumbnails or the paper's outline, page number and count, fit width, fit page and percent zoom (Cmd or Ctrl with + and -, pinch), keyboard paging, find with highlighted matches, selectable text, working citation and web links, a dark-page mode, download and print. It remembers the last page of each paper. View paper is the main action in the details pane, on double-click or Enter on a row, in the row and Library menus and on Cmd+O (Ctrl+O elsewhere); Open in System Viewer stays on Cmd+Shift+O. A paper whose PDF is not attached yet fetches it first. The reader runs inside the app with no network.
- **The window follows every change to the library,** whoever makes it: an agent, the command line, an import or another tool. New papers, edits, tags, notes, files, Trash and collections appear within a second, in place, keeping your selection, scroll position and open details. Papers an agent adds glow briefly.
- **Agents can do everything you can.** Claude Code and the other agents in the dock reach every window command (views, selection, search, sort, the reader, Preferences, libraries, collections) and 65 tools for the library: collections (create, add, remove, rename, delete), editing any field, notes, tags, files, Trash, duplicates and merging, import and export, saved searches, relations and undo. Deleting forever, emptying Trash and deleting a collection ask you first. Approving connections and the network switches stay yours alone, and read-only access stays read-only.
- **Add many papers at once:** agents add up to 50 identifiers in one call, straight into a collection with tags if asked.

### Fixed
- **Agents could not make a collection.** There was no tool for it, and the engine refused the dock's access with "Only the FormCite window can do this". Creating, renaming and filling collections now work for the dock's write access; deleting a collection over the engine's own routes stays with the window.
- **Adding many arXiv papers timed out.** Lookups queued behind each other and the wait counted against a 30 second limit. arXiv is now asked once for a whole batch, politely paced, retried when it asks to slow down, and cached; a retried add reports the paper it already added instead of making a second one.
- **Agents' answers were huge.** One paper came back as about 70,000 characters with every author and the abstract twice. Answers are now short by default, with the full record on request.
- **The window showed nothing an agent added until it was restarted.**
- **Quitting with the window open took about 30 seconds;** it now takes under a second.

### Known issues
- Not yet tried inside the desktop app: printing and downloading from the reader, links opening in the browser, and copying through the Mac Edit menu.
- A library with fewer than four collections shows a little empty space in the Collections section, which keeps the Tags section from moving when a collection is added.

## 0.15.2

On a Mac the menus are in the menu bar only, the agent and Preferences buttons sit at the top right as in FormPortal, Preferences floats over the window as in FormVis, a row in Items opens its details again, and an arXiv paper comes with its PDF.

### Fixed
- **Clicking an item showed "No item selected".** The list keeps spare row boxes for scrolling. A style rule kept them laid out although they were hidden, so on the first screen they lay on top of the real rows and took the click. Hidden rows now take no room and no clicks, and a click or the arrow keys select the item and show its details.
- **On a Mac the window showed a menu bar of its own under the window buttons, and the system menu bar was missing the Library menu.** The system menu bar is now the only one on a Mac. It is built from the same list as the window's bar: FormCite, File, Edit, View, Library, Window and Help. One item the system refuses no longer stops the whole menu being set. If the system menu cannot be built at all, FormCite no longer opens a bar in the window in its place, so 0.15.0's note that it would no longer holds; the keys keep working. View, Menus in Window still puts the bar in the window, from the next start. Windows and Linux keep the bar in the window. If you turned on Menus in Window in 0.15.0, turn it off in View to get the menu bar back.
- **A broken or cut-off answer from a lookup service** is now reported as a network error and listed in Recent calls, where it could stop the engine's answer with an internal error.

### New
- **The paper itself.** Adding an arXiv paper also downloads its open-access PDF from arxiv.org and attaches it, when lookups are allowed and the arXiv service is on. The download is listed in Recent calls as arxiv-pdf, has its own switch in Preferences, Network, and stops at 100 MB or two minutes. If it fails, the item is still added. The details pane has **Open PDF**, which opens it in FormPDF when installed and otherwise in the system viewer, and **Open on arXiv**, which opens the paper's page in your browser. An arXiv item that has no PDF yet shows **Get PDF** in the same place.
- **The details pane is a compact inspector:** Info, Abstract, Tags, Files and Notes, one at a time, with their counts on the tabs. It fits at 1440 by 900 and at 1280 by 800 without scrolling.
- **Agent and Preferences buttons at the top right,** beside Add, with FormPortal's icons, size and spacing. The agent button opens and closes the agent dock and stays lit while it is open. The sidebar head holds only the app icon, name and version.
- **Preferences floats over the window,** as in FormVis: a dimmed window, the section rail at the dialog's left with a line drawn from the chosen section to the dialog, one section at a time, Esc or a click outside to close. It shows and hides at once, with no fade, as in the other Form apps. The gear, the sidebar's Preferences item, Cmd+, (Ctrl+, elsewhere) and the app menu all open it. Every setting is where it was.
- **Empty states with their main actions** in the details pane, an empty list, Duplicates, Trash and Needs a title, so no main area is an empty rectangle.

### Improved
- The list's columns follow its width, so titles have more room on smaller windows.
- **The sidebar no longer scrolls as one long column:** the views stay in place, and Collections and Tags each fold (remembered) and scroll within their own share, with tags shown as chips.
- On a Mac the top-left inset also drops in a window that opens in full screen.

### Known issues
- The open-access PDF attachment through Crossref, for papers known only by a DOI, is not in this release: Crossref points at publishers' own hosts, which FormCite does not call. arXiv papers, including DOIs of the form 10.48550/arXiv.*, get their PDF.
- Not yet seen on a real Mac: the system menu bar, the window buttons and full screen were checked in a stand-in of the Mac shell.

### Under the hood
- `net.fetch_to_file` streams a download to disk with a content type, size, host and time limit. Redirects for the PDF may reach only arxiv.org, and Recent calls lists the last hop. Gzip answers are inflated with a cap. New routes: `GET /api/library/items/{id}/fulltext`, `POST /api/library/items/{id}/fulltext/pdf` and `POST /api/library/items/{id}/open-arxiv`.
- Checked for this version, on Linux x64, on 1 December 2026 (EST):
  - the window's type check and production build;
  - the backend compile and the style regression set, 12 of 12;
  - live arXiv adds with the PDF attached, Get PDF, the switches, and a concurrent Get PDF giving one download;
  - fault probes for size, type, gzip, slow and cut-off answers;
  - the built window in headless Chrome at four times slower CPU with a stand-in for the Mac desktop shell: the menus, the top bar, Preferences, the details pane and the empty states at 1440 by 900 and 1280 by 800, with no layout shift;
  - the Linux desktop shell built and run under a virtual display, where Tauri accepted the full FormCite menu list when the Mac menu path was forced on.
  Not run: a build or launch on macOS or Windows.

## 0.15.1

The desktop app opens in a few seconds instead of twenty or more, the Mac window's buttons no longer sit on the FormCite name, arXiv lookups work again, Preferences looks and works like the other Form apps, and the agent dock has its button at the top left.

### Fixed
- **The desktop app took 20 to 30 seconds to open.** The window waited for a signal from the page that it had drawn, and the page never sent it, so every launch sat out a 20 second fallback after the engine was already up. The page sends it again, and the window opens once it has drawn and the splash has had its 2.6 seconds. The engine itself starts in under a second.
- **On a Mac the red, yellow and green window buttons covered "FormCite"** at the top left, in every view including Preferences. The top left now leaves room for them from the first frame (beside the brand when the menus are in the menu bar, before the menus when they are in the window), and gives the room back in full screen, where the buttons are hidden.
- **arXiv lookups failed** with "arxiv answered with status ..." in Recent calls. arXiv's search API is under heavy load and refuses some callers outright. FormCite now asks arXiv's OAI-PMH service for the same record when the search API refuses or does not answer. It is listed as its own service, arxiv-oai, with its own switch; switching arXiv off still keeps arXiv off.
- **Recent calls cut the answer short.** The status or error now reads in full, and hovering a row shows the whole call.
- **Pasting an arXiv id** in any common form now works and says what it found: `arXiv:2402.06196`, `arxiv:2402.06196v2`, `2402.06196`, `https://arxiv.org/abs/2402.06196`, `https://arxiv.org/pdf/2402.06196v1` and old ids such as `hep-th/9901001`, as well as `doi:` and doi.org links, ISBNs with hyphens and `PMID: 123`. Press Enter to add it. Home and the Add dialog now say you can paste one.

### Improved
- **Preferences in the Form apps' form:** the sections stand in their own rail to the left of a Preferences card, and the card shows only the section you pick. Every setting is where it was.
- **An Agents button at the top left** opens and closes the agent dock and stays lit while it is open, as in the other Form apps. Preferences, Agents keeps the switch to show the dock.

### Under the hood
- Checked for this version, on Linux x64, on 1 December 2026 (EST): the window's type check and production build; the engine from source and frozen as onefile and onedir (each answered in under a second, three runs each); arXiv lookups of 2402.06196, hep-th/9901001 and 0704.0001v2 against the live services; identifier detection for every form above; and the built window in headless Chrome at four times slower CPU with a stand-in for the Mac desktop shell: the reveal signal sent once, the room for the window buttons on the first frame, the Agents button following the dock, and no layout shift switching Preferences sections. Not run: a build or launch on macOS or Windows, so the opening time and the window buttons were not seen on a real Mac.

## 0.15.0

FormCite now builds into a desktop app for macOS, Windows and Linux, and the window gains a menu bar, a Home screen, Preferences in sections, a right-click menu on items, an agent dock, and three demo libraries with templates to start from.

### New
- **A menu bar** in the window: FormCite, File, Edit, View, Library and Help (and Window in the desktop app on Linux and Windows), with the keys shown beside each item. On a Mac the same list is the system menu bar, and Preferences has a Menus in Window switch for people who want it inside the window instead. A menu taller than the window scrolls, with a hint at the foot while there is more below.
- **A right-click menu on an item row:** Open Attachment, Copy Citation, Copy Bibliography Entry and Move to Trash. The citation and the entry are made in the first common style (APA) and copied.
- **Home**, the start screen: Add by identifier, Import a file and Choose a PDF in one place, with a drop area for a PDF, the counts of your items, unfiled items, collections and tags, and your newest collections to open. General in Preferences has Show Home at launch; turn it off and FormCite opens on Items. Home is also in the side panel and in the File menu.
- **Preferences in sections:** a rail with General, Appearance, Network, Libraries and Agents, each section folding in place, and Menus on a Mac. Every setting that was there is still there, in the same words.
- **An agent dock** (View, Agent Dock, or Ctrl+J, Cmd+J on a Mac): shell tabs that the engine starts on your computer, and a tab for Claude Code, Codex, Cursor or Antigravity when that program is installed. Each agent tab gets its own token, which is revoked when the tab closes. Only the FormCite window can open or use one. The dock asks no question of its own: an outside agent is still approved by pairing under Connections. Preferences, Agents has a switch to show the dock, and whether it is open is remembered with your library.
- **Three demo libraries** in `demos/`: a thesis on urban heat (260 references), a history reading list (215) and a cell biology lab's methods library (240), each with collections, tags and notes, ready to open, and each also as a BibTeX file. The references are invented. `demos/README.md` says how to open one.
- **Templates** in `templates/`: 41 citation styles to format with as your own style file, 40 of them unmodified from the Citation Style Language project (CC BY-SA 3.0, credited in `templates/CREDITS.md`), and 10 library starters with collections and tags already in place, for a thesis, a grant, a course, a systematic review and more.

### Improved
- **The Form look:** glass surfaces and the family's token names and layer order across the window, in dark and light and in every theme. Your theme, accent and the new Home, menu and dock choices are kept with the library and are on the first frame the window paints.

### Fixed
- **The desktop app could not be built, and no packaged FormCite had ever started.** The build stopped at its last step because the desktop tool it calls was never listed among the window's packages. Behind that, the engine inside the app had been packed with almost none of its own code, so it failed its own check on start. Its database schema files were left out as well, which would have given every library with no tables. On Windows the engine needed time zone data it did not carry. The build also used whichever Python was newest on the machine. All of that is fixed, and the desktop shell now finds the engine by a port it hands over, not by a line on the engine's console. A build now ends in a `.deb`, an `.rpm` and an AppImage on Linux; see "Checked for this version".
- **A false error at start:** the window could show "The engine did not accept this window. Relaunch FormCite." although it had been accepted, and a window opened in a browser could lose its key and then be refused every change. The window now claims its key once, and every part waits for that one answer.
- **Switching library left the old one's collections and tags** in the side panel. It now loads the new library's.
- **The item list after a search** could show rows from the earlier search under the new count, for example "8 items" over ten rows, when the answer to a new search arrived before the old one had been cleared. The list now waits for the first page of its own search, ignores older answers, and holds no row past the count. The fault could not be made to happen on demand, so this follows the cause found in the code and the checks that followed it.
- **The Needs a title view** had lost the line height of its rows. They have it again.
- **On a Mac, if the system menu could not be built,** the window's own menu bar now opens in its place.
- **Stopping the engine now closes the dock's tabs and their tokens** instead of leaving them to the next start.
- **On a Mac with macOS 26 or newer, building FormCite stopped** right after the citation style engine was built: the engine could not load it ("mis-aligned LINKEDIT string pool"). The style engine is now built the way the family's other Rust parts are, so it loads.

### Known issues
- Each agent tab leaves a revoked token named after it, such as "Claude Code tab", in Connections after the tab closes. There is no way to delete one yet.
- The right-click menu has no "Show in collection": the engine does not say which collections an item is in.
- The Windows engine is frozen with no console window and the shell reads its port from the number it handed over; this is read and fixed in the code, not run.

### Under the hood
- The dock is the family's shared module, written out in `frontend/src/dock/`, with FormCite's own words, routes and token map in `dock-adapter.ts`; the engine side is `/api/terminal`, `/api/agent/status` and a consent bridge that answers no questions. New permissive packages are in `NOTICE.md`: `@xterm/xterm`, `@xterm/addon-fit`, `@tauri-apps/api`, `@tauri-apps/cli`, `ptyprocess`, `pywinpty` and `tzdata`.
- `NOTICE.md` points to `templates/CREDITS.md` for the CC BY-SA styles.
- The registry entry for formcompiler in `packaging/formcompiler/apps/formcite.json` is brought to this version, with the macOS minimum made explicit in the desktop configuration.
- Checked for this version, on Linux x64, on 1 December 2026 (EST): the contract build (`./formcite install`, `install-desktop`, `desktop build --config`) from a fresh clone with Python 3.12; the style regression set, 12 of 12; the frozen engine's own check, its health answer, an APA citation formatted and a new library made with all its tables; a dock terminal echoing over its socket from the frozen engine; the `.deb`, `.rpm` and AppImage built, and the AppImage opened its window under a virtual display, claimed its key and stopped its engine on exit. The window was checked in headless Chrome at four times slower CPU: Home on the first frame, the bar row reserved before first paint with no layout shift, theme and look kept across an engine restart, the dock opening and closing without moving the panes, and the menus kept inside the window. Not run: any build or run on macOS or Windows (formcompiler's runners build those), the macOS system menu, and the Codex, Cursor and Antigravity tabs, since none of those programs is installed here.

## 0.14.0

The desktop app starts, a copied library stands on its own, and an extension has searched a real FormCite.

### Fixed
- **The desktop app did not start.** It waited ten seconds for its engine to hand over a key that the engine never sends, then gave up. It now opens the window as soon as the engine is ready. Seen working in a release build on Linux: the library opened with 2,000 items.
- **A copied data folder wrote into the original.** The library's place was stored as a full path, so a copy or a moved folder still pointed at the old one. A library inside the data folder is now stored by its relative path, and folders written by older versions are read and corrected on first open. See `docs/DATA_FOLDER.md`.
- **The pairing notice stayed on screen** after the request was answered. It now goes when the request is approved, denied or expires, and clicking it opens Connections.
- An unknown address under `/api` answers "not found" for every kind of request, not "method not allowed" for some.

### Improved
- **The splash on the desktop** opens in the theme you chose, from the second launch after you choose it.

### Under the hood
- `docs/CITE_SERVICE.md` records the first run with form.ext's own `hello` example against a real engine: one found title after consent and approval, and the codes a host gives for each refusal.
- Checked for this version: the release build on Linux with the engine started from source; "Deleted for good." in Trash; the arrow keys on the theme list; Meta+Enter and Control+Enter on the title. Not run: a packaged build with the frozen engine, and anything on macOS or Windows.

## 0.13.9

Your theme and settings now stay with your library, the title saves on Enter, and a removed row says what happened.

### New
- **Your look stays put:** the theme, accent and Title field setting are kept with the library's data, not in the browser, and the first frame of the window already shows them. In the desktop app they no longer reset each time it opens. A look chosen in an older version is carried over the first time this one opens.
- **Undo for a restore:** after restoring an item from Trash, "Undo" puts it back in the trash, in place.

### Improved
- **Merged, restored and deleted rows** leave a clear placeholder in their place, for example "Merged into [the kept title]. The extra copy is in the trash.", until the list is next loaded.
- **Fixed-height title:** the box cuts cleanly at three lines, with a soft fade at the bottom only when the title is longer.
- **System appearance:** checked with the system on dark and on light; the window opens in the right theme both ways.

### Changed
- **Enter saves the title,** like the other one-line fields. Shift+Enter and Ctrl or Cmd+Enter still save. The "Enter to save" hint shows only while the title has focus.
- **Preferences** lists "Fixed height" first for the Title field.

### Removed
- The old splash file `splash.html`. The desktop app has used `splash/index.html` since 0.12.0.

### Known issues
- In the desktop app the splash follows the system's light or dark setting, not a named theme: it is shown before the engine has started.
- A merge cannot be undone from the placeholder.

### Under the hood
- The desktop shell was compiled on Linux for the first time for this version and built without errors or warnings. Not run: the packaged desktop app on macOS or Windows.

## 0.13.0

Themes can be picked from one list, the title field has a setting, and removing a row no longer moves the rows below it.

### New
- **All themes:** Preferences keeps the System, Light and Dark choice and the two theme grids, and adds one list of all 21 themes. Picking a row sets the theme and switches the appearance to its kind in one step. The grids and the list always agree.
- **Title field setting,** under Details pane in Preferences: "Fixed height" keeps the title box three lines tall and scrolls inside it, so nothing below it moves when you choose another item. "Grow with the title" shows the whole title and moves the fields below it. Fixed height is the default.
- **The splash page** shows the theme you chose, where it can read it.

### Changed
- **Saving a title:** Shift+Enter saves, and so does Ctrl or Cmd+Enter. Enter alone does nothing in the title. Leaving the field saves as before, and Escape puts the saved title back. The other one-line fields still save on Enter.
- **Connections** words a request the way an app's own question does: "Asks to search, cite and add to your FormCite library", or "Asks to search and cite from your FormCite library" for reading only.
- **Duplicates and Trash:** a merged, restored or deleted row stays in place as a quiet line ("Merged", "Restored", "Deleted") until the list is next loaded, so the rows below it do not jump.

### Fixed
- Choosing an item no longer moves the fields under the title (with the default Fixed height).
- Connections no longer leaves a gap under its opening sentence.
- Saving the appearance no longer drops other values stored beside it.

### Known issues
- In the desktop app the splash follows the system's light or dark setting, not a named theme, because it cannot read the window's saved choice there.
- A merged set of duplicates leaves a tall blank space until the list is next loaded.
- With "Grow with the title" chosen, the fields below the title move when the title's height changes.

### Under the hood
- Not run for this version: the desktop shell was not compiled, and nothing ran on macOS or Windows.

## 0.12.0

FormCite gets the Form family's themes, a reshaped Add dialog, a live dot in the sidebar head and a new splash page.

### New
- **Themes:** every theme from form.md and FormPortal. Preferences keeps System, Light and Dark and adds a grid of 15 dark themes (Default, Studio, Night, Graphite, Midnight, Forest, Ember, Violet, Slate, Mono, Ocean, Rose, Terminal, AMOLED, High contrast) and 6 light themes (Default, Paper, Sand, Sage, Mist, High contrast). The theme is set before the first paint.
- **The sidebar head** shows a dot for the engine (live, reconnecting, down) and the version.
- **A splash page** with FormCite's own icon, in dark and light, for the desktop app.

### Improved
- **The Add dialog** has the family's shape: a head, tabs, a body of fixed height and a foot with the main button at the end. Escape closes it from anywhere and focus returns to the Add button.
- **A long title wraps** in the details pane and no longer runs off its row.
- **Duplicates, Trash and Connections** show their empty and error notes the way the library does, with no blank band above the first row.

### Changed
- A theme saved by an older version is moved to the matching new one on first load. The old light value that showed as dark now opens as Light with Mist.
- Enter and Shift+Enter both save a title.

### Fixed
- On Linux and Windows the desktop window's own background follows the light or dark setting, so a light page no longer sits on a dark frame. Written and read against FormLedger's shell, not compiled for this version.

### Known issues
- In the desktop app the splash follows the system's light or dark setting, not a named theme.
- Merging a duplicate set or restoring from Trash moves the rows below up to close the gap.
- Choosing an item with a much longer or shorter title moves the fields below the title by the difference in the title's height.

### Under the hood
- `docs/CITE_SERVICE.md` records a run of the cite service against a real engine: a stand-in client paired, a person's approval was clicked in Connections, and search, get, cite, bibliography, add and import answered; all six were refused before approval and after access was removed. The caller was not form.ext's hello example.
- Not run for this version: the desktop shell was not compiled, and nothing ran on macOS or Windows.

## 0.11.0

### New
- The window follows your system's light or dark theme. Preferences offers System, Light and Dark.
- The window has the Form family's frame: a sidebar head with the icon and name, a top bar with the view's name and Add, and the list and details on one sheet.
- `./formcite install` puts in a prebuilt citation style engine when one fits your machine, and builds from source only when none does. `setup/build_style --wheel` builds a wheel and refuses it unless the twelve style regression cases pass. `docs/STYLE_ENGINE_BUILD.md` has the details.
- Stored PDFs open in FormPDF when it is installed, handed over by command line. Other files open in your system viewer as before.
- CI builds the style wheel on five runners and runs the regression set against each.
- `packaging/formcompiler/apps/formcite.json` is a proposed registry entry for the family's compiler. Nothing reads it yet.

### Fixed
- The Year column header is whole, and the blank gap above the first row is gone.
- A creator's names, role and buttons fit on one line in the details pane on a window 1300 px wide or more.
- The sentence shown when the style engine is missing now says how to install it.

### Changed
- A light or soft-light theme saved by an older version reads as dark until you pick again in Preferences.
- Below 1250 px the Type column hides so titles stay readable.
- The README follows the family's layout. Spelling is American English in the docs and on screen.

### Known issues
- Not run: the macOS and Windows builds, the `.bat` scripts, the frozen engine, the desktop shell (never compiled; it has no splash screen yet) and the CI workflows.
- FormPDF was not installed here, so the hand-off was not seen opening a file.
- The Add dialog still has its old shape, and a long title does not wrap in the details pane.
- Duplicates, Trash and Connections were not looked at in the light theme.

## 0.10.0

### New
- Keywords can become tags. Tick "Turn keywords into tags" in the Add dialog's Import tab, or pass `--keywords-as-tags` to `./formcite cli import`. It is off unless you ask. The keywords also stay on the item as text, so an export is unchanged.
- For a library you already imported: `./formcite cli tags from-keywords`, with `--dry-run` to see the tags it would make first.
- "Needs a title": an imported entry with no title is no longer left blank and unnoticed. After an import a notice says how many need a title, and a new view lists them. For each you can type a title or pick one of up to five suggestions made from what the entry already holds (its journal and year, the first author, an attached file's name, the start of its abstract). "Look it up" asks the lookup service only when you press it, for entries with a DOI or ISBN.
- The same from the command line: `./formcite cli titles list`, `titles suggest ID` and `titles set ID "..."`.

### Fixed
- After a large import the list could stay empty and read "0 items" for many seconds on a slow connection. It asked the engine about every new entry one by one; more than twelve new entries, or an import into an empty library, now read the list once.
- A new tag typed in the item pane appears in the tag list at once, where it used to arrive late and push the rows under it down.

### Changed
- The tag list shows twelve rows and scrolls inside its own box.
- Lists move only the rows that are out of place when they update.

### Known issues
- The loss of keyboard focus after a tag rename, reported in 0.9.0, could not be reproduced in seventeen tries and its cause is still unknown. Two guards were added; it is not claimed fixed.
- A suggested title is a starting point, not a real title, when an entry holds only an author and a year. An entry with nothing at all gets no suggestions.
- "Look it up" was not run against a live service in this release, and a BibTeX `eprint` is not yet read as an arXiv id.
- An entry skipped as a duplicate on import is not tagged; run `tags from-keywords` for those.
- "Open in FormPDF" still opens the system viewer.
- The desktop app has not been built yet; the window runs in a browser against the engine.

## 0.9.0

A small release that closes what the library window had left open.

### New
- Creators are edited one per row in the item pane: family name, given name, role, a single-name switch for institutions, move up, move down and remove. The item list's creator column follows a save.

### Changed
- A title can no longer be saved empty through the command line or the API either. Imports are not affected: an entry with no title still imports as it did.
- Removing an item the list had not loaded, or several items at once, now moves only the rows that change. The list reads itself again only for an item deleted for good, and for a never-loaded item removed while a search filter is on.
- Renaming a tag moves its row to its sorted place at once.

### Known issues
- After a tag rename, keyboard focus is sometimes lost about a second later on a slow machine. The cause has not been found.
- A brand-new tag added from the item pane pushes the tag rows under it down by one row.
- Creators come back grouped by role after a reload, because the library keeps one ordered list per role.
- Imported keywords are kept as text on the item and do not become tags.
- "Open in FormPDF" still opens the system viewer.
- The desktop app has not been built yet; the window runs in a browser against the engine.

### Under the hood
- The row position route can rank an item that is in the trash, and tells an unknown item apart from an older engine.

## 0.8.0

The library window is finished: everything in it now stays still while it loads and while you work.

### New
- Collections inside collections. Each collection has a "New subcollection" action, and the tree can be folded.
- Move through the collection tree with the keyboard: up and down between rows, left and right to fold, unfold or step in and out, Enter to choose.
- Drop a PDF on the window in a browser and it is identified and added with the file attached. Dropping the same file again does not attach it twice.
- Notes can be added, edited in place and deleted in the item pane.
- Connections shows an app you approved that has not collected its access yet, and you can withdraw that approval.

### Changed
- Adding, restoring or removing an item now changes only the rows that move in the list, where it used to read the page again.
- A title can no longer be saved empty from the item pane.
- Deleting a collection, restoring or deleting from the trash, and merging duplicates take effect at the click, and are put back if the engine refuses.
- The readme says that the window and agent tools look things up too, and that Preferences holds the switches.

### Fixed
- The side pane no longer jumps one row when collections and tags first appear, or when a collection is created or deleted.
- Preferences no longer shifts when the services and libraries fill in, or when a library is created or switched; a new library row used to appear empty.
- The Trash button in the item pane no longer moves when it asks you to confirm.
- After renaming or deleting a collection, keyboard focus stays in the tree.

### Known issues
- "Open in FormPDF" still opens the system viewer: FormPDF cannot yet take a file from another Form app.
- Removing an item the list has not loaded yet still reads the list again.
- Creators are still edited as one line of text.
- The tag list was not measured with real tags in this release.
- The desktop app has not been built yet; the window runs in a browser against the engine.

### Under the hood
- A new engine route says where a row falls in the current sort and filter, and a raw upload route takes a dropped PDF.

## 0.7.0

The window shows your library for the first time. This is a first pass: it works end to end, and parts of it have not yet been checked as closely as the rest.

### New
- Three panes: collections and tags on the left, your items in the middle, the selected item on the right.
- The item list stays smooth with thousands of items. Sort by title, creator, year, type or date added, search as you type, and move with the arrow keys.
- Edit an item in place. Each field saves on its own when you leave it or press Enter, and the list updates that one row.
- Add and remove tags, see notes and attached files, and open a file in your system's viewer.
- Collections: create, rename and delete in the side pane. Tags: rename and delete.
- An Add button: look up a DOI, arXiv id, ISBN or PubMed ID and add it, import pasted text or a file, and export what you are looking at.
- A Trash view with Restore, Delete for good and Empty trash.
- A Duplicates view that shows likely duplicates side by side and merges them, keeping the one you choose.
- Preferences: theme and accent color, the network switches and the contact address, and your libraries.

### Known issues
- Dropping a PDF on the window does not identify it in a browser, because a browser does not give the file's location. It needs the desktop app, which has still not been compiled.
- "Open" always uses the system viewer. Opening in FormPDF is not possible until FormPDF accepts a file from another Form app.
- Switching library in Preferences now tells the list and the item pane to start over, but that has not been run in a browser.
- New collections are always top level; there is no drag to move one.
- The duplicates view compares five fields, so two items can read as identical while another field differs.
- Creators are edited as one line of text. Notes are read-only.
- In throttled checks of the built window, the list with 2,000 items, the Add dialog, and trash and duplicates showed nothing moving. The side pane and Preferences still move slightly when their lists first fill (a message line in the side pane shifts by one row; about 0.01 on the usual scale), and that is not fixed.
- In the item pane, the buttons to remove a tag, open a file and move to trash were being covered by a hidden line and did not take clicks. That is fixed in this version but has not been run again in a browser.

### Under the hood
- `docs/WINDOW.md` describes the window. The list reads a new lean route, measured at about 3 ms for 200 of 2,000 rows.

## 0.6.0

Other apps and your own agents can now use your library, with your say-so. Nothing gets in without a token you approved.

### New
- A cite service for other apps on this computer. With a token, an app can search your library, read references, and get citations and a bibliography formatted. Without a token it gets no answer.
- An app asks once and you decide. The request appears in the window's new Connections view, where you approve it to read, or to read and add, or deny it. You can remove an app's access there at any time.
- The same from the terminal: `./formcite cli service requests`, `approve`, `deny`, `tokens`, `revoke`, and `issue` to make a token for something you run yourself.
- A whole document in one call: an app sends its citations in order and gets each one formatted plus one bibliography, so numbered styles count correctly across the document.
- An app allowed to add can add a reference, add by DOI or other identifier, import a file's worth, and tag. It cannot delete, trash or attach files.
- Everything a token holder adds is written to a log you can read: `./formcite cli service log`.
- An MCP server for agents: `./formcite mcp`. It offers ten read-only tools (search, read, cite, bibliography and more), and four that add to the library only when you start it with `--allow-write`.
- The same tools over local HTTP on the running engine, where the token decides whether adding is allowed.
- `./formcite agents install` registers the server with the agent clients it knows. `--dry-run` shows what it would write, and it never touches another server's entry.
- A skill that teaches an agent to use FormCite: find a paper, add a DOI, cite in a style, import a file, and never invent a reference.

### Changed
- An app or agent formats citations through the cite service or the MCP tools. The window's own formatting routes still answer only the window.

### Known issues
- The window shows the Connections view but still does not show the library.
- After you approve a request, the app shows under connected apps only once it has collected its token; until then it is in neither list.
- The MCP server speaks the 2025-11-25 revision of the protocol. A client that speaks only the newer 2026-07-28 revision cannot use it yet.
- `./formcite agents install` has not been run against a real Claude Code install on the build machine, and there is no uninstall command; the page in `docs/` says how to undo it by hand.
- On Windows the token file is guarded by a lock inside one process only.
- The desktop app has still not been compiled.

### Under the hood
- Tokens are shown once and kept only as a hash. The file that holds them never contains a token.
- `docs/SERVICE_TOKENS.md`, `docs/CITE_SERVICE.md`, `docs/MCP.md`, `docs/MCP_HTTP.md` and `docs/AGENTS_INSTALL.md` describe each part; the MCP pages name the specification pages they were written from.

## 0.5.0

Add a reference by typing its identifier, or by dropping its PDF. FormCite now has its official icon.

### New
- Add a reference from a DOI, an arXiv id, an ISBN or a PubMed ID: `./formcite cli add doi=10.1038/nature12373`. A bare identifier works too when it can only be one kind.
- `./formcite cli lookup` shows what would be added without adding it.
- Identify a PDF: `./formcite cli identify paper.pdf` finds a DOI, arXiv id, ISBN or PubMed ID in the file, looks it up, adds the reference and attaches the file. The PDF and its text never leave your computer; only the identifier is sent.
- A reference added this way is checked against your library first, and each one is kept as a batch you can undo.
- You control the network. Nothing is sent unless you ask for a lookup. `./formcite cli network list` shows every service FormCite can call, `network off` stops all of them, `network disable NAME` stops one, and `network log` shows every call that was made.
- `FORMCITE_OFFLINE=1` forces the network off.
- An optional contact address for the services that ask for one: `./formcite cli network contact you@example.org`. None is sent unless you set it.
- The official FormCite icon, in the window's tab and in the desktop icon set.

### Fixed
- A refusal on the command line no longer ends in two periods.

### Known issues
- The window still opens on an empty library and has no Preferences screen, so the network switches are on the command line and the engine's routes only.
- PubMed book records and PubMed Central ids are refused; use the ISBN or the DOI.
- An ISBN is looked up in Open Library only, and catalog records vary in quality.
- A DOI from an agency other than Crossref or DataCite cannot be looked up yet.
- A scanned PDF without a text layer gives no identifier.
- The polite gap between two calls to one service holds inside one running FormCite, not between the engine and a command-line run.
- The desktop app has its icons now but has still not been compiled, and its start-up is not connected to the engine yet.

### Under the hood
- One package, `backend/app/net`, is the only code that opens a connection; every host is declared and redirects go only to declared hosts.
- New dependency: pypdf 7.2.0 (BSD-3-Clause), for reading PDFs.
- `docs/NETWORK.md`, `docs/LOOKUP.md` and a page per service name the documentation each lookup was written from.

## 0.4.0

References now come in, go out and get cited. You can import and export in the common formats, catch and merge duplicates, and format citations and bibliographies, all from the command line and over the engine's routes. The window still does not show the library.

### New
- Import references from BibTeX, RIS and CSL-JSON files: `./formcite cli import FILE`. The format is worked out from the file, and a broken file is refused with the line at fault.
- Export to the same formats: `./formcite cli export --format ris --out FILE`, for the whole library, a collection, a tag or chosen references.
- Every import is kept as a batch, so one import can be listed and undone together.
- Duplicates are caught on import, by DOI, or else by title, year and first author, ignoring capitals, accents and punctuation. `./formcite cli duplicates list` shows the ones already in a library and `duplicates merge` folds them into one, keeping tags, notes, files and collections.
- Format a citation and a reference list: `./formcite cli format --style apa --ids ID`. FormTxt's four style names (apa, mla, chicago, ieee) are accepted, and `./formcite cli styles --all` lists the rest.
- Use your own style: `--style-file PATH` takes an independent CSL style file.
- Citations can point at a page, chapter, section, figure and the like, and can be written in any of the 63 languages the engine bundles (`./formcite cli locales`).
- References can be exchanged with a FormTxt document's sources list with `--format formtxt`.
- Imported references are cleaned on the way in: names, dates, DOIs, page ranges and stray spaces.

### Changed
- An unknown language code is now refused instead of quietly falling back to English.
- BibTeX export keeps a reference's own citation key when it has one that is unique.

### Fixed
- Importing a file under the wrong format name reported success with nothing added. It is now refused.

### Known issues
- The window still opens on an empty library.
- The citation style engine is still not built by `./formcite_oc_install`; build it once with `./setup/build_style`.
- Formatting over the engine's routes needs the window's key, like any change, so another program cannot ask for a citation yet.
- Prefixes and suffixes on a citation are not supported by the style engine. Leaving out the author gives a bare year.
- A few styles have flaws that come from the style engine and are recorded in `docs/STYLE_ENGINE.md` and `docs/FORMATTING.md`, among them "(2022,)" for an APA web page with only a year.
- Each format drops some details on a round trip; each format's page under `docs/` lists them.
- The desktop app in `src-tauri/` has not been compiled and its start-up is not connected to the engine yet.

### Under the hood
- The style regression set now covers twelve cases: nine styles, two other languages and a custom style file.
- `docs/README.md` indexes the documents.

## 0.3.0

The library arrives. You can keep references, files and notes in a library and work with it from the command line; the window does not show the library yet.

### New
- A library is one folder with one database and a files folder. You can keep several libraries and switch between them.
- References hold the usual details (title, authors, year, type, DOI, address and more), and can be sorted into nested collections, tagged, given notes and linked to each other.
- Attach a file to a reference by copying it in, moving it in or linking to where it already is. FormCite records the file's SHA-256 and keeps one copy of identical files.
- Search finds words in titles, authors, notes and other details. A search can be saved and run again.
- Deleted references go to a trash and can be restored.
- `./formcite cli` adds, lists, edits, searches, tags, files and attaches from the command line, with no engine running. `./formcite cli --help` lists the commands.
- The engine offers the same commands to the window under `/api/library`.
- A citation style engine formats citations and reference lists in the styles it bundles, among them APA, MLA, Chicago author-date and IEEE. Build it once with `./setup/build_style`.

### Fixed
- The window now tells you when the engine stops answering and when it is back.

### Known issues
- The window still opens on an empty library; it does not list references yet.
- The citation style engine is not built by `./formcite_oc_install`, and no command uses it yet.
- A web page reference with only a year is formatted in APA as "(2022,)". The style engine produces that, and it is recorded in `docs/STYLE_ENGINE.md` with two other known flaws.
- The desktop app in `src-tauri/` has not been compiled and cannot be bundled until the app has its icon set.
- The desktop app's start-up is not connected to the engine yet.

### Under the hood
- The style engine is Hayagriva 0.10.1, pinned to that exact version and reached through one interface, with a regression set of our own references that shows every change when the version moves.
- `docs/SCHEMA.md` describes the library database.

## 0.2.0

The first scaffold. The engine and the window start and talk to each other; there is no library yet.

### New
- `./formcite_oc_install` installs the engine and the window, and `./formcite` starts both.
- `./formcite serve` starts the engine alone, with no window.
- The window opens on an empty library with three panes and a line that says whether the engine answers.
- The engine listens on this computer only, at `127.0.0.1:8330`, and answers a health check at `/api/health`.
- Only the app's own window can change anything: `./formcite` gives it a one-time launch code, which it trades for its key.

### Known issues
- The desktop app in `src-tauri/` has not been compiled and cannot be bundled until the app has its icon set.
- The desktop app's start-up is not connected to the engine yet.

## 0.1.0

- The repository's first commit: the license, the notice and a short README.
