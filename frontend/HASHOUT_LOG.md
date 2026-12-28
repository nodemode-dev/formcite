# HASHOUT_LOG · frontend · formcite

Living log of all comment content, explainers, rationale, TODOs, & removed (hashed-out) code for this side of the repo. Source files stay comment-free per dev-rules `sub-skills/hashout-log/SUB-SKILL.md`; everything they would have said lives here, indexed. This file is also the compressed contextual map of this side: read it first, then edit code surgically.

Current build version: v0.15.0
Last updated: 2026-11-26 (US Eastern) · window skeleton: shell, engine store, window key, health status

---

## Org-navi-map

```
frontend/
├── index.html                  critical style, pre-paint theme boot, stylesheet links, roots
├── package.json                name, scripts dev build preview check, dev deps only
├── package-lock.json           npm lock
├── tsconfig.json               strict TS, src only
├── vite.config.ts              ports 5330 / 5331, host false, /api proxy to the engine
├── oc_install / .bat           npm ci
├── boot_frontend / .bat        npm run dev
├── public/
│   └── splash.html             desktop splash page (not yet wired)
└── src/
    ├── main.ts                 entry: engine, extensions, mount
    ├── engine/
    │   ├── index.ts            Engine: state store, command registry, events
    │   ├── state.ts            AppState shape, status guard
    │   ├── commands.ts         CommandRegistry
    │   └── events.ts           typed Emitter
    ├── extensions/
    │   └── registry.ts         extension seam
    ├── io/
    │   ├── api.ts              fetch wrapper, readHealth
    │   └── window-key.ts       launch code exchange, key header
    ├── ui/
    │   ├── app.ts              shell markup, mount, theme subscriber
    │   ├── browser-menu.ts     no browser menu on right-click, but on typed text
    │   ├── status.ts           engine status line, health poll
    │   ├── dom.ts              DOM stability helpers
    │   ├── icons.ts            inline currentColor SVG
    │   ├── themes.ts           theme profiles, apply, persist
    │   └── toast.ts            notices in #toast-root
    └── styles/
        ├── tokens.css          design tokens and the z-index layer scale
        ├── shell.css           window layout, panes, status, toast
        ├── light-mode.css      light theme overrides
        └── scrollbars.css      hidden scrollbars
```

---

## Table of contents

- [index.html](#index-html)
- [vite.config.ts](#vite-config)
- [package.json](#package-json)
- [tsconfig.json](#tsconfig)
- [oc_install, oc_install.bat, boot_frontend, boot_frontend.bat](#boot-scripts)
- [public/splash.html](#public-splash)
- [src/main.ts](#src-main)
- [src/engine/index.ts](#src-engine-index)
- [src/engine/state.ts](#src-engine-state)
- [src/engine/commands.ts](#src-engine-commands)
- [src/engine/events.ts](#src-engine-events)
- [src/extensions/registry.ts](#src-extensions-registry)
- [src/io/api.ts](#src-io-api)
- [src/io/window-key.ts](#src-io-window-key)
- [src/ui/app.ts](#src-ui-app)
- [src/ui/status.ts](#src-ui-status)
- [src/ui/dom.ts](#src-ui-dom)
- [src/ui/icons.ts](#src-ui-icons)
- [src/ui/themes.ts](#src-ui-themes)
- [src/ui/toast.ts](#src-ui-toast)
- [src/styles/tokens.css](#src-styles-tokens)
- [src/styles/shell.css](#src-styles-shell)
- [src/styles/light-mode.css](#src-styles-light)
- [src/styles/scrollbars.css](#src-styles-scrollbars)

---

## index.html {#index-html}

### index.html · theme boot script
- refers-to: index.html :: inline script in head
- kind: warning-context
- logged: v0.1.0 · 2026-11-26

Ported from formsubstrate `frontend/index.html`, with its storage migration, appearance generations and auto light/dark removed. Reads `localStorage['formcite.theme']` (`{theme, accentColor}`) and sets the profile variables on `html` before first paint, so there is no theme flash. `PROFILES` holds the same themes as `THEMES` in `src/ui/themes.ts`, in the order of `NAMES` plus `--bg-node` at index 10. A theme added in one place must be added in the other.

### index.html · critical style
- refers-to: index.html :: style in head
- kind: explainer
- logged: v0.1.0 · 2026-11-26

`#app` stays hidden until `revealApp()` in `src/ui/dom.ts` adds `app-ready` two frames after mount, so the shell paints once, whole. No web font is loaded: the UI font stack is system fonts only, so there is no font swap or reflow.

### index.html · empty favicon link
- refers-to: index.html :: `link rel="icon" href="data:,"` in head
- kind: explainer
- logged: v0.3.0 · 2026-11-26

The first browser check logged a console error on every load: the browser asked for `/favicon.ico` and got 404, as `public/` holds no icon. The empty data URL stops that request. Replace it with a real icon when the app has one.

Replaced in v0.5.0 (2026-11-26): the link now points at `/favicon.png`, a 64 px copy of the official icon (`assets/brand/formcite_icon_dark.png`) in `public/`. The link is in the head and reserves no space, so it cannot shift the page.

---

## vite.config.ts {#vite-config}

### vite.config.ts · server and preview
- refers-to: vite.config.ts :: defineConfig
- kind: rationale
- logged: v0.1.0 · 2026-11-26

From formtxt. `server.host` and `preview.host` are `false` (loopback only), `strictPort` is on. Dev port 5330 (`FORMCITE_UI_PORT`), preview 5331, engine 8330 (`FORMCITE_ENGINE_PORT`), proxied under `/api` with ws. formtxt's `/mcp` proxy and mermaid `optimizeDeps` were dropped.

---

## package.json {#package-json}

### package.json · dependencies
- refers-to: package.json :: devDependencies
- kind: rationale
- logged: v0.1.0 · 2026-11-26

Zero runtime dependencies. Dev only: typescript 7.0.2 (Apache-2.0), vite 8.3.8 (MIT; 8.3.5 until 2026-12-28, inside the range of GHSA-p4f5-76q4-ffq7, a development server open to the network; this one never was, `server.host` is false), the donors' pins. The donor shell's `@fontsource/inter` and `@fontsource/jetbrains-mono` were not kept: the default profile's font stack leads with system fonts, and dropping them removes a font flash source and a runtime dependency. `check` is `tsc --noEmit`.

---

## tsconfig.json {#tsconfig}

Verbatim from formtxt. Only `src` is type-checked; `vite.config.ts` is read by Vite.

---

## oc_install, oc_install.bat, boot_frontend, boot_frontend.bat {#boot-scripts}

`oc_install` and `boot_frontend` verbatim from formsubstrate, `boot_frontend.bat` verbatim from formtxt, `oc_install.bat` from formsubstrate with the `[formcite]` prefix. Install uses `npm ci` against the committed lock.

---

## public/splash.html {#public-splash}

### public/splash.html · splash page
- refers-to: public/splash.html :: whole file
- kind: todo
- logged: v0.1.0 · 2026-11-26

From formsubstrate, renamed. The `icon.png` image is replaced by the library icon as inline SVG (no app icon exists yet). `window.formciteSplashDone()` finishes the bar. Nothing opens this page yet; the desktop shell wires it.

---

## src/main.ts {#src-main}

Creates the engine with the persisted theme id, activates registered extensions, mounts the UI. A feature is added by importing its extension module here before `activateAll`.

---

## src/engine/index.ts {#src-engine-index}

### src/engine/index.ts · Engine
- refers-to: src/engine/index.ts :: class Engine
- kind: explainer
- logged: v0.1.0 · 2026-11-26

Headless, no DOM access. Holds `AppState`, a `CommandRegistry` and an `Emitter` of granular events (`engine:status`, `theme:changed`); there is no whole-state event. Core commands: `engine.status.set` (validated by `isEngineStatus`) and `theme.set` (any non-empty id; the UI falls back to the default profile for unknown ids). Setters no-op on equal values, so a repeated health result causes no event and no DOM write.

## src/engine/state.ts {#src-engine-state}

`AppState`, `EngineStatus` (`link` checking, up or down; `version`; `window` launch, dev or empty), `initialState`, `sameStatus`, `isEngineStatus`.

## src/engine/commands.ts {#src-engine-commands}

`CommandRegistry`: `register` (throws on duplicates, returns an unregister), `has`, `list`, `run` (throws on unknown ids).

## src/engine/events.ts {#src-engine-events}

Typed `Emitter<E>`; `on` returns an unsubscribe. Handlers are iterated over a copy so a handler may unsubscribe itself.

## src/engine/connections.ts {#src-engine-connections}

### src/engine/connections.ts · Connections slice
- refers-to: src/engine/connections.ts :: Connections, registerConnectionCommands
- kind: explainer
- logged: v0.6.0 · 2026-11-27

The window's side of pairing (Phase 5): pending requests and connected apps, keyed by id, plus loading and error state. New in this repo. It has no DOM access and no I/O of its own: a `ConnectionsTransport` is attached by the ui layer. `refresh` merges both lists and emits one event per row that was added, changed or removed (`request:add|update|remove`, `app:add|update|remove`), never a whole list, so the view patches single rows. `request:arrived` fires only for requests seen after the first load, which is what the toast listens to. `approve` removes the request row and then re-reads the app list (the server issues the token on approval, with its own id); `revoke` flips `revoked` on one app row. `busy` events let the view disable a row's buttons while its call runs; a second action on a busy id is ignored. Commands: `connections.refresh`, `connections.approve {id, scope}`, `connections.deny {id}`, `connections.revoke {id}`.

---

## src/extensions/registry.ts {#src-extensions-registry}

From the dev-rules template. Contract: `{ id, setup(engine), dispose? }`. Nothing registers yet.

---

## src/io/api.ts {#src-io-api}

### src/io/api.ts · readHealth
- refers-to: src/io/api.ts :: readHealth
- kind: explainer
- logged: v0.1.0 · 2026-11-26

From formtxt `src/io/api.ts`; `upload` and the template types were dropped and `get` takes an `AbortSignal`. `readHealth` GETs `/api/health` with a 4 s timeout and returns null unless `status` is `ok` and `app` is `formcite`.

---

## src/io/window-key.ts {#src-io-window-key}

### src/io/window-key.ts · loadWindowKey
- refers-to: src/io/window-key.ts :: loadWindowKey, takeLaunchCode
- kind: rationale
- logged: v0.1.0 · 2026-11-26

From formtxt `src/io/window-key.ts`. If `location.hash` has `launch=CODE`, the hash parameter is removed with `history.replaceState` and `{"code": CODE}` is POSTed once to `/api/window/key`. Otherwise it POSTs with no body, as the donor does (dev mode). The key lives in memory only. Removed from the donor: the injected global key, the sessionStorage copy and its `stillWorks` probe (it hit a formtxt route), and `keyedSocket` (no sockets yet). After a failed launch exchange no dev request is made, since the code is single-use.

---

## src/io/service.ts {#src-io-service}

### src/io/service.ts · toRequest, toApp
- refers-to: src/io/service.ts :: toRequest, toApp, serviceTransport
- kind: rationale
- logged: v0.6.0 · 2026-11-27

The one adapter between the engine's routes under `/api/service/` and the `Connections` slice, so a renamed server field is a one-line change here. Built while the backend was being written: token rows match `public_token` in `backend/app/service/store.py` (`id, host, name, scope, created_at, last_used_at, revoked`, times as Eastern ISO strings); request rows accept `id` or `request_id`, and `requested_at`, `asked_at`, `created_at` or `created` for when it was asked, `expires_at` or `expires` for the expiry. Times may be ISO strings or Unix seconds. A list answer may be a bare array or wrapped in `{requests}` / `{tokens}`. All calls carry the window key through `api`.

---

## src/ui/app.ts {#src-ui-app}

### src/ui/app.ts · SHELL and mountApp
- refers-to: src/ui/app.ts :: SHELL, mountApp, start
- kind: explainer
- logged: v0.1.0 · 2026-11-26

The shell is mounted once with `mountOnce`; after that only `textContent` and classes change. Title bar with the app name; three panes (Library with Collections and Tags, Items, Details), each with a plain empty state; status footer. No action buttons exist because no features exist. `theme:changed` saves and applies the theme. `start` exchanges the window key, shows an error notice if a launch code was refused, then begins the health poll.

### src/ui/app.ts · Connections view in the shell
- refers-to: src/ui/app.ts :: SHELL, mountApp, start
- kind: explainer
- logged: v0.6.0 · 2026-11-27

The Library pane now opens with two view entries (Items, Connections), and the Connections pane is part of the shell from first paint, so switching views never mounts anything: `.fc-panes[data-view]` decides by CSS which panes show. `bindConnections` runs at mount; `watchConnections` starts after the window key exchange, beside the health poll.

---

## src/ui/connections.ts {#src-ui-connections}

### src/ui/connections.ts · the consent prompt
- refers-to: src/ui/connections.ts :: bindConnections, watchConnections, CHECK_MS
- kind: rationale
- logged: v0.6.0 · 2026-11-27

The Phase 5 consent prompt: a person approves or denies an app that asks to use the library, and removes an app's access. Two lists side by side (they wrap to one column under about 660 px), each with reserved room for two rows and an empty sentence held in that room, shown by CSS only once the first answer has arrived. Rows are created once per id from engine events and after that only their text, classes and `disabled` change: a new request appends one row, approving removes one row and appends one app row, denying removes one row, removing access changes one row in place (it stays, marked "Access removed", until the engine stops listing it). Buttons are disabled while their call runs.

Checking: every 5 s (`CHECK_MS`), plus on window focus and when the page becomes visible, and only while the page is visible and holds a window key. This is a call to the local engine (`GET /api/service/requests` and `/tokens`), never the network. A 1 s ticker rewrites the expiry and last-used text of visible rows only while the Connections view is open; `setText` skips equal text, so most ticks write nothing.

A count on the Connections entry (tabular numerals, reserved width, hidden by `visibility`) shows how many requests wait. Requests that arrive after the first load raise one notice, keyed so a second arrival updates the same notice rather than stacking. Removing access asks first, inside the row: the confirm group sits in the same grid cell as the button and is swapped by `visibility`, so nothing moves and no browser dialog is used.

Wording: no word "token" or "scope" reaches the person. Read is "read your library", write is "read and add to your library". A write request offers "Approve reading only" beside Approve.

The engine issues an app's key only when the app collects it (`GET /api/cite/v1/pair/{id}` with its secret), so after Approve the request row leaves at once and the connected row appears at the next check after the app collects. An approved request the app never collects shows in neither list.

Verified 2026-11-27 against the real engine on 8330 and 5330, Chrome with 4x CPU throttling and a 400 ms, 500 kbit/s network: open view, two requests arrive (two row inserts, the count, one notice), approve reading only, the app collects, deny, a third request ("Expires in 15 minutes"), remove access with the in-row confirm. Cumulative layout shift 0.0000 at every step; a MutationObserver saw only the named rows, the count and the notice change.

---

## src/ui/status.ts {#src-ui-status}

### src/ui/status.ts · bindStatus
- refers-to: src/ui/status.ts :: bindStatus, watchEngine
- kind: explainer
- logged: v0.1.0 · 2026-11-26

The status line has a fixed width (`--size-st-engine`) and tabular numerals, so text changes never move anything. On first load it shows nothing; "Checking engine" appears only if the first answer takes over 300 ms, and then stays at least 250 ms (`delayedIndicator`). Polls every 10 s; in dev mode a missing key is requested again on each poll, so an engine started after the window still issues one.

### src/ui/status.ts · engine link toast
- refers-to: src/ui/status.ts :: bindStatus (the `link` tracker in the `engine:status` handler)
- kind: explainer
- logged: v0.3.0 · 2026-11-26

Added after the first browser check: the engine stopping while the window was open changed only the status line, with no notice. A change of link from up to down now raises an error toast that stays until dismissed; down to up raises "The engine is back." Both use the toast key `engine-link`, so the back notice rewrites the stopped notice in place (text and class) instead of stacking a second one. The first answer after load (`checking` to up or down) raises nothing; the status line covers it. Toasts live in `#toast-root` (fixed, height 0, children absolutely placed), so they cause no layout shift.

---

## src/ui/dom.ts {#src-ui-dom}

### src/ui/dom.ts · revealApp
- refers-to: src/ui/dom.ts :: revealApp
- kind: removed-code
- logged: v0.1.0 · 2026-11-26

From formsubstrate, verbatim apart from this removal (no desktop shell or `@tauri-apps/api` here yet):

```ts
    const rgb = (getComputedStyle(document.body).backgroundColor.match(/\d+/g) ?? []).slice(0, 3).map(Number);
    const bg = rgb.length === 3 ? rgb : null;
    if ('__TAURI_INTERNALS__' in window) requestAnimationFrame(() => { void import('@tauri-apps/api/core').then((m) => m.invoke('app_ready', { bg })).catch((err: unknown) => console.warn('window reveal (app_ready) failed', err)); });
```

It told the desktop window to show itself with the page background colour. Restore it when the desktop shell lands.

---

## src/ui/icons.ts {#src-ui-icons}

From formsubstrate: `viewList`, `panelRight`, `close`, `info` verbatim, `ledgerBook` renamed `library`. `collection` and `tag` are new, drawn in the same 24 box, 1.6 stroke style.

## src/ui/themes.ts {#src-ui-themes}

From formsubstrate, reduced to eight profiles (studio default, nodemode-dark, midnight, mono, contrast, amoled, light, soft-light), storage key `formcite.theme`, no intensity or appearance migrations. Must match `PROFILES` in `index.html`.

## src/ui/toast.ts {#src-ui-toast}

From formsubstrate, reduced: no action buttons, history, prefs, i18n or pointer-avoid. Same stacking and leave animation, keyed de-duplication, `ms: 0` keeps a notice until dismissed.

---

## src/styles/tokens.css {#src-styles-tokens}

### src/styles/tokens.css · z-index layer scale
- refers-to: src/styles/tokens.css :: :root --z-*
- kind: explainer
- logged: v0.1.0 · 2026-11-26

The only place a numeric z-index exists.

| token | value | use |
| --- | --- | --- |
| --z-base | 0 | normal flow |
| --z-raised | 100 | cards, hover, focus |
| --z-sticky | 200 | sticky headers |
| --z-chrome | 300 | shell chrome |
| --z-dropdown | 400 | menus, selects |
| --z-scrim | 500 | modal backdrops |
| --z-overlay | 600 | `#overlay-root` |
| --z-popover | 700 | popovers inside an overlay |
| --z-toast | 800 | `#toast-root` |
| --z-tooltip | 900 | tooltips |
| --z-debug | 1000 | development only |

The rest is formsubstrate's token set reduced to what the shell uses, with `--fc-*` layout sizes added.

## src/styles/connections.css {#src-styles-connections}

New in v0.6.0 (2026-11-27). The view entries and their count badge, the view switch on `.fc-panes[data-view]`, the Connections pane, its rows and the shared `.fc-btn`. Row height is reserved by `--fc-conn-row-h` (104 px) in `tokens.css`; each list reserves two rows. No z-index. Also linked from `index.html` after `shell.css`. `src/ui/icons.ts` gained `link`, drawn in the same 24 box, 1.6 stroke style.

## src/styles/shell.css {#src-styles-shell}

From formsubstrate `shell.css`: the root, titlebar, status and toast rules, renamed `cv-` to `fc-`. The three-pane grid, pane heads, sections and empty states are new. Under 900 px the detail pane is hidden.

## src/styles/light-mode.css {#src-styles-light}

From formsubstrate, the toast rule only.

## src/styles/scrollbars.css {#src-styles-scrollbars}

Verbatim from formsubstrate.

## src/ui/itemlist.ts, src/engine/itemlist.ts, src/io/itemlist.ts, src/styles/itemlist.css {#src-itemlist}

New in v0.7.0 (2026-11-27). The windowed item list. `io/itemlist.ts` reads `GET /api/library/rows` and `/rows/{id}`, and falls back to `GET /api/library/items` (no `q` there) when the rows route answers 404 or 405. `engine/itemlist.ts` keeps a sparse cache of 200-row pages keyed by index and by id; a generation number drops answers to an older scope, query or sort; old rows stay on screen until the fresh first page lands, so a sort or filter never shows a blank list. Added, removed and restored items reload the pages in place (the rows are recycled, not rebuilt). `ui/itemlist.ts` builds the bar, the header, a reserved error line and a pool of rows once: the pool is the screen height over the 28 px row plus 12 overscan, never grown. Scrolling moves pool rows with `transform` and rewrites their five cells with `setText`. The placeholder `.fc-empty` the shell put in the host is moved into the scroller and reused as the empty line. The sort arrow and the search glass are drawn here in `currentColor`. Year and added default to descending when first picked. Sizes are custom properties on `.fc-il`; no z-index.

## src/io/add.ts, src/engine/add.ts, src/ui/add.ts, src/styles/add.css {#src-add}

New in v0.7.0 (2026-11-27). The Add button in the title bar's tools host and its dialog in `#overlay-root`, built once at mount: three sections (by identifier, import, export) inside a body of fixed height (`--fc-add-body-h`), each with a result line of fixed height (`--fc-add-line-h`) that holds the engine's own sentence. Tabs only toggle `hidden`. Busy state uses `delayedIndicator`. Export reads `/api/library/export` raw with `keyHeaders()` and saves it as a download; the unfiled and batch scopes are refused because the route takes only a collection or a tag. The drop target is a fixed element in the overlay root that fades in with opacity and visibility, so nothing moves. A dropped PDF is identified by its stored location, which a plain browser does not expose (`File.path` exists only in some desktop shells); without it the window says so in a toast. Dropped `.bib`, `.ris` and `.json` files are imported as text. Icons are drawn in `ui/add.ts` in the `icons.ts` style. Layer tokens: `--z-overlay` for the dialog, `--z-scrim` for the drop target.

## src/ui/side.ts, src/engine/side.ts, src/io/side.ts, src/styles/side.css {#src-ui-side}

New in v0.7.0 (2026-11-27). The side pane. Mount moves nothing: it adds All items, Unfiled, a keyed collection list, a New collection row and a keyed tag list before the two scaffold empty lines, which become fixed-height message lines (empty text, "No collections yet.", or the engine's error). The tree is one flat keyed list in depth-first order (`flattenTree`), depth written as `--fc-side-depth`. Rows are patched by id with `patchList`; refreshes on `collections:changed`, `tags:changed` and the item notices are folded into one read per 150 ms. Counts for All items and Unfiled come from `GET /api/library/rows?limit=1`. Rename edits in an input that always exists over the name; delete needs a second click within 3 s. Row sizes are declared on `.fc-side-pane`; the name field uses `--z-raised`. Icons drawn in `ui/side.ts` in the `icons.ts` style. A dev engine for the window needs `FORMCITE_UI_PORT` set or the local guard refuses every write from the dev origin.

## src/io/preferences.ts, src/engine/preferences.ts, src/ui/preferences.ts, src/styles/preferences.css {#src-preferences}

New in v0.7.0 (2026-11-27). The Preferences view is built once at mount with three sections of fixed layout: Appearance (theme through `theme.set`, accent written with `saveChoice` and `applyTheme`), Network (master switch, one keyed row per declared service, contact address saved on blur or Enter, a log of twelve pre-built lines whose cells are rewritten) and Libraries (keyed rows, current one marked, switch, create). Each switch writes only itself and answers by patching from the engine's returned overview; a refused write puts the switch back and shows the engine's sentence in a reserved error line. Data loads when `engine.library` says the view is shown, after `loadWindowKey()` resolves, so a read never races the key exchange. `POST /api/library/libraries/current` is made by a small local call because `api` has no helper that reads the error body for it. After switching library the view calls `collectionsChanged()` and `tagsChanged()`; the item list has no notice for a library switch, so it keeps showing the old rows until it reloads (to be decided by the orchestrator).

## src/io/detail.ts, src/engine/detail.ts, src/ui/detail.ts, src/styles/detail.css {#src-detail}

New in v0.7.0 (2026-11-27). The detail pane appends one form to its host at mount and never rebuilds it; the scaffold's "No item selected." line stays and is shown or hidden over it, while the form keeps its size under `visibility: hidden`. `DetailModel` follows `selected` and `item:changed`, drops answers that arrive after a newer selection (a sequence number plus abort), and `fieldText` turns the item's CSL into one string per field (creators as `Family, Given; ...`, the date from `date-parts`). A field saves alone on blur or Enter (the abstract on blur or Ctrl or Cmd plus Enter; Escape puts the stored value back) as `PATCH /api/library/items/{id}` with `{fields: {key: value}}`, then `itemChanged(id)`; a refused save marks the row and writes the engine's sentence into a reserved error line. Tags, attachments and notes are keyed lists patched with `patchList` in boxes of fixed height. Open calls `POST /api/library/attachments/{id}/open` and shows the `opened_with` or `via` field if the answer has one. Trash needs a second click within 4 s, then `itemsRemoved([id])`. `api` has no PATCH and no DELETE with a body, so `io/detail.ts` writes both with `keyHeaders()`. Sizes are declared on `.fc-dt`; icons drawn in `ui/detail.ts`.

## src/ui/trash.ts, src/ui/duplicates.ts, src/engine/review.ts, src/io/review.ts, src/styles/review.css {#src-review}

New in v0.7.0 (2026-11-27). The Trash and Duplicates views, each built once into its pane host and loaded when `engine.library` emits `view` for it; rows and groups are keyed and patched with `patchList`, so a restore or a merge removes one node. Confirmations (delete one for good, empty the trash) swap hidden buttons in the same reserved space. Duplicate groups show only the fields the engine's summary carries (title, creator, year, DOI, added), so a group can read "identical" while stored fields not shown differ. The stylesheet is imported from the two view modules because `index.html` is a scaffold file this slice does not edit. The window key is claimed once per engine process, and the engine must be started with `FORMCITE_UI_PORT` set to the dev UI port or its origin guard refuses the page.

## src/ui/connections.ts, src/engine/connections.ts, src/io/service.ts {#src-connections-waiting}

New in v0.7.0 (2026-11-27). A third group in the Connections view lists approved requests the app has not collected yet, read from `GET /api/cite/v1/pair/approved/waiting` with the other two lists in one `Promise.all`. The engine keeps a `waiting` map and emits `waiting:add`, `waiting:update` and `waiting:remove`; approving a request re-reads waiting and apps, so the row leaves the pending list and appears in waiting without a rebuild. The waiting row has no action: the store has no way to take an approval back and `deny` only works on a pending request. Checked in a private built copy under CPU 4x and 400 ms latency: no layout shift on approve or on collect, and one node added and one removed per change. A waiting row is about 3 px shorter than a pending row (it has no buttons), which stays inside its own list.

## src/ui/side.ts, src/styles/side.css {#src-side-tree}

New in v0.8.0 (2026-11-27). The side sections sit under `visibility: hidden` (`.fc-side-pane.is-held`) until the first collections, tags and totals reads settle, and a status line with no text is `display: none`, so `p.fc-empty.fc-side-msg` no longer moves a row down when the lists fill or a collection is created or deleted. Collection rows carry a third action, new subcollection, which opens the existing name field with the row as `parent_id` (`POST /api/library/collections` already takes it). The collection list is an aria tree: `li` has `role="none"`, the entry button is the `treeitem` with `aria-level`, `aria-expanded` when it has children and `aria-selected`, and one roving `tabindex="0"`. Up, Down, Home and End move between visible rows; Right unfolds or steps to the first child; Left folds or steps to the parent; Enter and Space select. Folded state lives in the pane and is not stored. Checked in a private built copy with 2,000 items under CPU 4x and 400 ms latency: no layout shift without input and none on creating a subcollection.

## src/engine/itemlist.ts, src/ui/itemlist.ts {#src-itemlist-single-rows}

New in v0.8.0 (2026-11-27). `items:removed` calls `ItemListModel.remove`: the ids are dropped from the sparse row cache, every later cached index moves up by the number of removed indices before it, the count drops, and `reset` repaints the 55 pool rows through the guarded `setText`/`setClass` writes, so only rows whose content moved are written. `ensure` now fetches runs of missing indices (at most `PAGE` long) instead of whole pages, so the rows that slide into the window at the end are the only ones read. An id the cache has never seen falls back to `reload`, because its place among unread pages is unknown. `items:added` and `items:restored` call `insert`: each row is read with `GET /api/library/rows/{id}`, its place is guessed from the cached rows with a client comparator (lowercase `localeCompare`, numbers for added, updated and year), and one nine-row probe of `GET /api/library/rows` around the guess confirms it; the engine has no route that returns a row's position in a sort and filter, so a probe that misses the id falls back to `reload`, and a probe whose total did not grow means the row is outside the scope or filter and nothing is written. Scroll top, selection and focus are not touched. Checked in a private built copy with 2,000 items under CPU 4x and 400 ms latency, title sort, scrolled to row 300: remove, restore and add each wrote 43 or 44 rows (only the rows at and after the change), zero pool nodes added or removed, no layout shift. Later the same day the guess and probe were replaced: `insert` now calls `fetchPosition`, which uses `GET /api/library/rows/{id}/position`, and re-reads only when the route answers 404 or 405 (an older engine) or when the total it returns does not agree. A remove of an id the cache never loaded still re-reads, because a trashed item has no position to ask for.

## src/ui/trash.ts, src/ui/duplicates.ts {#src-review-click}

New in v0.8.0 (2026-11-27). Checked in a private built copy with 2,000 items (20 added as deliberate duplicates), CPU 4x, 400 ms and about 400 kbit/s, after a hard reload. A row that left only when the reply arrived moved the rows below it more than 500 ms after the click, which counted as 0.1498 of shift without input (the merged group). Restore, Delete for good and Merge now take the row out of the list at the click and put it back with the message if the engine refuses, so every shift sits inside the input window (about 0.01 per trash row, 0.1498 for the group). Delete for good drops its second-click confirmation after 3 seconds. The trash listens for `items:removed` and `items:restored` and reloads while hidden, so reopening it after a merge or a trashing elsewhere inserts nothing in view (a stale list that gained a row at the top had counted 0.0092 without input).

## src/ui/preferences.ts, src/styles/preferences.css {#src-preferences-rows}

New in v0.8.0 (2026-11-27). `patchList` calls `update` only for rows it already had, so service and library rows were born empty and got their text on the next load, which grew `.fc-pr-text` from 2 px to about 40 px and moved `fc-btn` (0.00036 on a switch). Each row is now filled in `create`, and every line in a service or library row is a fixed 15 px block. Checked in a private built copy with 2,000 items under CPU 4x, 400 ms and about 400 kbit/s: 0 shift without input and 0 with input on opening, creating and switching; a create adds one row, a switch moves the badge text only. Preferences lists seven services (arxiv, crosscite, crossref, datacite, doi-org, openlibrary, pubmed), the same set the backend registers in `app/lookup/`; no other module opens an outbound connection.

## src/engine/detail.ts, src/styles/detail.css {#src-detail-click}

New in v0.8.0 (2026-11-27). The engine stores an empty title without complaint, so `DetailModel.save` refuses it before any request and the pane shows "Title: A title is required." in its error line with the row marked; Escape puts the stored title back. The Trash button keeps its 88 px width and now starts its content at the left, with a hidden `::after` holding "Confirm" so the label box is sized for the longer label; the icon stays at the same x when armed. Checked in a private built copy with 2,000 items under CPU 4x, 400 ms and about 400 kbit/s after a hard reload: remove tag, Open and Trash each take the click at their centre, Open sends `POST /api/library/attachments/{id}/open` and gets 200 with `opened_with: "system"`, Trash removes the row and drops the count by one, and layout shift was 0 with and without input.

## src/io/detail.ts, src/engine/detail.ts, src/ui/detail.ts, src/styles/detail.css {#src-detail-notes}

New in v0.8.0 (2026-11-27). Notes are editable in the pane through `POST /api/library/items/{id}/notes`, `PATCH /api/library/notes/{id}` and `DELETE /api/library/notes/{id}`, each with `{body}`. Each note is a one-line textarea inside the fixed-height notes box; it saves on blur or Ctrl or Cmd plus Enter, Escape puts back the stored text (kept in `data-saved`), and an empty edit is refused with a sentence in the reserved `.fc-dt-note-error` line. A line under the box adds a note on Enter. Delete asks for a second click within 3 seconds and its label box is sized for "Confirm", so the icon does not move. Notes are shown and sent as plain text: an HTML body from an import is flattened the first time it is saved. Checked in a fresh copy from HEAD with the 2,000-item library under CPU 4x, 400 ms and about 400 kbit/s: add, edit, Escape, delete and a reload all held, the box height did not change, and layout shift was 0 with and without input.

## src/engine/itemlist.ts, src/io/itemlist.ts {#src-itemlist-one-pass}

New in v0.9.0 (2026-11-27). `remove` and `insert` run through one queue so two notices never shift the cache at once. A removed id the cache never loaded is asked for with `fetchPosition(id, where, true)` (`include_trashed=true`); all answers come back together, the indices are sorted and the cache shifts once, then `ensure` reads only the holes. Adds and restores ask every position at once, check that the returned total grew by the number placed, read the rows with `GET /api/library/rows/{id}` in parallel and shift once. `fetchPosition` answers `unknown` for a 404 whose `detail` is not Starlette's bare `Not Found`, and `null` (older engine) for a 405, a bare `Not Found`, or a trashed ask whose answer lacks `include_trashed: true`. Unknown ids are skipped on add; on remove they mean the item was purged and its place cannot be known, so the list re-reads. Under a search filter a trashed item no longer matches the search index, the position comes back -1, the total check sees the count fell anyway and the list re-reads. Checked in a private built copy (with a `window.__fc` hook added only in the copy) with 2,000 items, CPU 4x, 400 ms and 50 kB/s, added-descending sort: never-loaded remove in all and in a tag, three removes and three restores in all, a 500-item collection, a 300-item tag and a `ledger` filter, and three adds in all, each with no `limit=200` read, zero pool nodes added or removed, pool 55, cached and painted ids equal to the engine's rows at the scroll top, scroll top and selection kept, and layout shift 0 with and without input except 0.0002 without input once in the collection.

## src/ui/side.ts {#src-side-tags-measured}

New in v0.9.0 (2026-11-27). The tag list was measured with 28 to 31 real tags on a 2,000-item library (a few hundred items tagged), CPU 4x, 400 ms and 50 kB/s, fresh engine. First fill: 30 rows inserted at once, 35 to 39 mutations in the pane, layout shift 0. `data-scope`, `data-name`, `data-parent` and `aria-current` were being rewritten on every row at every refresh (95 mutations for one scope pick, 64 for one delete); they now go through `setData` and `setCurrent`, which write only a changed value, and new rows get `aria-current` when built (60 and 8). A rename moves the row to its sorted place at the click through `placeTag` (reverted on an error), so the later refresh finds the order already right. `keepFocus` puts focus back on the focused node when a list patch or the post-rename scope change moves it. Still seen: after a rename under throttle, focus was lost to the body once in three runs about a second after the answer, from something outside `ui/side.ts` that was not found; a brand-new tag added from the item pane inserts a row in sorted place and shifts the rows below by 0.0013 without input; adding an existing tag only raises its count in place (20 to 21, shift 0).

## src/io/detail.ts, src/engine/detail.ts, src/ui/detail.ts, src/styles/detail.css {#src-detail-creators}

New in v0.9.0 (2026-11-27). Creators are edited in a fixed 144 px box under Title, one two-line row per creator: family and given on the first line, role (the 26 CSL name roles `NAME_ROLES` in `backend/app/store/items.py` accepts) with institution toggle, move up, move down and remove on the second. The engine keeps creators per role (`csl.author`, `csl.editor`, ...), each role ordered, with no order across roles; a save sends one `PATCH /api/library/items/{id}` whose `fields` carries every role that had or has names, an emptied role as `""` (which drops it). So the session keeps the order the user set, but after a reload the rows come back grouped by role in `NAME_ROLES` order. An institution is `{literal}`. `DetailModel.reconcile` keeps row keys across the quiet reload after a save, so `patchList` writes no row; a move swaps the two rows' contents and keys in place so no node moves. A row saves on blur out of the row, on Enter, and on a role change; Escape puts the stored row back (a new unsaved row is dropped); a refused save shows in `.fc-dt-cr-error` and puts the stored list back. The row buttons are `tabindex="-1"` so Tab runs family, given, role, next row; Alt plus Up or Down moves a row from the keyboard. Checked in a private built copy with 2,000 items under CPU 4x, 400 ms and 50 kB/s, fresh engine: add, reorder, role to editor, institution, refused save (routed 422) and remove each sent one PATCH (200), a reload read `author: [Castillo]`, `editor: [Second Ann, {literal: Acme Institute}]` through the API, the list creator cell went from "Haddad et al." to "Novak et al." to "Novak and Tanaka", the box stayed 144 px, and layout shift was 0 without input and 0.00085 with input (the rows under a removed row move up).

## src/ui/add.ts, src/engine/add.ts, src/io/add.ts, src/styles/add.css {#src-add-keywords-as-tags}

New in v0.10.0 (2026-11-27). The Import tab's end row holds an unticked "Turn keywords into tags" box (`margin-right: auto` puts it left of Import, so the row height is unchanged). Its state is `Adding.keywordsAsTags`, a field that lives as long as the page, not browser storage. Pasted and dropped imports both send it; a dropped import now also writes its result on the tab's `.fc-add-line`, which is a fixed 40 px, so "N tags added" (created plus reused) needs no new space. When `items_tagged` is above 0 the engine calls `library.tagsChanged()` and the side pane patches its list. Checked in a private built copy, fresh engine, CPU 4x, 400 ms, 50 kB/s: a 200-entry BibTeX dropped with the box ticked, line "kw200.bib: Imported 200 as bibtex, 49 tags added.", the tag list went 0 to 49 rows in the same `ul` node, layout shift 0 without and 0 with input. Seen but not in this slice: the item list behind the dialog still read 0 items in the status bar when the tag list had filled, and a "The engine is back." toast showed under the throttle.

## src/engine/itemlist.ts {#src-itemlist-large-insert}

New in v0.10.0 (2026-11-27). Cause of the empty list after a 200-item drop: `insertNow` sent one position request per id and then one row request per id, about 400 requests behind the browser's six connections per host; under 400 ms and 50 kB/s that takes tens of seconds, so the list and the count stayed at 0 and the health check starved (the "engine is back" toast). Now an insert of more than `INSERT_MAX` (12) new ids, or into an empty list, calls `reload()` once, which reads the first page in place. Checked in a private built copy, CPU 4x, 400 ms, 50 kB/s, fresh engine: into an empty library the status bar read 200 items 3.2 s after the drop, 0 position and 3 rows requests, 55 pool rows all showing titles, layout shift 0 with and without input; into 2,000 items it read 2,200 items in 3.9 s with the same request counts, pool 55 and shift 0.

## src/ui/titles.ts, src/engine/titles.ts, src/io/titles.ts, src/styles/titles.css {#src-titles}

New in v0.10.0 (2026-11-27). `ViewId` has no `titles` and the nav buttons are built in `connections.ts`, neither owned by this slice, so `mountTitles` inserts its own `.fc-nav-item[data-view="titles"]` after Trash once at mount (the shared click handler in `connections.ts` sets `panes.dataset.view` from it) and casts `'titles'` to `ViewId`; `titles.css` holds the matching `.fc-panes[data-view="titles"]` show rule. The count uses `.fc-nav-count` with `is-on` (visibility), so the nav keeps its width at zero. `toast()` has no action argument, so the "Give them titles" button is inserted into the toast found by its key. Rows are a fixed 112 px (known line, field row, 28 px strip); the five suggestion buttons exist from the start and are only unhidden, and Look it up is pinned to the strip end with `margin-left: auto` so arriving suggestions do not move it (that move was the one 0.00092 shift without input before the fix). Checked in a private built copy under CPU 4x, 400 ms, 50 kB/s, fresh engine: import of 4 entries (3 untitled) gave one toast "3 imported entries need a title", count 3; rows 112 px each; pick then Enter, empty Enter refused with "Type a title or pick a suggestion first." and 2 rows kept, type then Enter twice; count 3, 2, then hidden; a MutationObserver on the list saw 0 added and only the 3 saved rows removed, one per save; layout shift 0 without input, 0.0247 and 0.0165 with input (rows below a saved row move up).

## src/ui/dom.ts, src/ui/side.ts, src/styles/side.css {#src-side-tag-faults}

New in v0.10.0 (2026-11-27). `patchList` now keeps the longest run of nodes that are already in order and inserts only the others (each before its final next sibling), where it used to insert every node ahead of a cursor and so detached untouched neighbours when one node moved far. A moved node that held focus gets focus back with its selection range. Signature and callers are unchanged (item pane tags, notes, creators and attachments in `ui/detail.ts`, Preferences, trash, duplicates). The side pane counts notices (`pane.want`) and drops a tags or collections read that was issued before the latest notice or before a tag rename started, since the coalesced re-read follows it. A tag typed in the item pane gets its row at once: a capture keydown on `.fc-dt-tag-input` inserts a provisional row (`data-key` `new:NAME`, class `is-pending`, not clickable) in sorted place at the input, and the next tags read rekeys it to the engine's id in place; one never confirmed within 10 s is dropped. `engine/library.ts` carries no name in `tags:changed`; a `tags:adding` notice with the name, sent by `DetailModel.addTag` before the request, would replace the keydown listener. The tag list is capped at 12 rows and scrolls inside its box. The focus loss after a rename was not reproduced in this environment: 12 renames before the change and 10 of 10 after kept focus on the renamed entry 2 s later under CPU 4x, 400 ms and 50 kB/s, with a page-side focusout listener, patched `insertBefore`, `remove`, `focus` and `blur` logging stacks; the only focus change was the edit input giving way to the entry. Checked in a private built copy with 2,000 items, 31 tags on 600 items (seeded through the tags store `add` in a Python loop) and four collections: five new tags added from the item pane had their row at 250 ms and layout shift 0 without input, a tag delete, a scope pick, tree arrows (one tab stop) and note add and remove (one POST, one DELETE) all held.

## index.html, src/engine/preferences.ts, src/ui/app.ts, src/styles/tokens.css, src/styles/shell.css {#src-family-window}

New in v0.10.0 (2026-11-27). The window follows the family's look, ported from form.md (`web/index.html` pre-paint) and FormLedger (`web/src/ui/theme/tokens.css`). The pre-paint script reads `formcite.theme` (`{theme, accentColor}`, same key), resolves `system` through `prefers-color-scheme` and sets `data-theme` and `data-theme-pref` on `<html>` before any stylesheet; any stored older profile name (`studio`, `amoled` and so on, including the old `light`) reads as dark, and the old default accent `#a077e0` reads as unset so each theme keeps its own accent. `engine/preferences.ts` owns the appearance now (`applyAppearance`, `setMode`, a `matchMedia` listener for `system`); `ui/themes.ts` is no longer called by the window, and `main.ts` still passes `readChoice().theme` to `createEngine`, which is only the engine's starting value. The older token names (`--bg-primary`, `--text-primary`, `--accent-color` and the rest) alias the family names, so pane styles not yet rewritten follow both themes. `--row` stays 28 px, not the family's 30, because `ui/itemlist.ts` holds `ROW_H = 28` beside `--il-row-h`; the two must change together. The top bar's view name is six spans shown by `.fc-panes[data-view]`, with no script. The list error line floats over the list foot instead of reserving an 18 px row (the blank gap above the first row). Checked in a private built copy with 2,000 items under CPU 4x, 400 ms, 50 kB/s, fresh engine per load: `data-theme` at DOMContentLoaded matched `color_scheme` (light and dark), pool 55, layout shift 0 with and without input at 1400 by 900 and 1100 by 800, and `fc_exit.py` total 0 and 0 with pool 55 at start and end.

## src/ui/detail.ts, src/styles/detail.css, src/ui/add.ts, src/styles/add.css {#src-title-wrap-add-frame}

New in v0.12.0 (2026-11-27). The Title field is a one-row `textarea.fc-dt-input.fc-dt-title` (row still `data-field="title"`, the other fields stay `input[type="text"]`). Its row has a 36 px minimum and no fixed height, so a short title is exactly the old size; the textarea is sized by CSS `field-sizing: content`, and `fit()` in `ui/detail.ts` sets `height` from `scrollHeight` only where that is unsupported, on paint, input and Escape. Enter and Shift+Enter both commit (a title has no line breaks); a pasted line break is turned into a space on input. Selecting between a short and a 300-character title moves only what is below the title row, by the title row's own height change (the creators box and fields shift 0.0156 once when the new value arrives). The Add dialog is now head (title and close), tab strip, and one section per tab made of a fixed 264 px body and a foot with the primary button trailing, in `#overlay-root`: scrim `var(--z-scrim)`, panel `var(--z-overlay)`, shown with `.is-open` (visibility and opacity, never `hidden`), so open and close change nothing in layout. It follows form.md's `.dialog` frame (`styles/overlays.css`, `panels.css`: sheet background, `--radius-lg`, `--shadow-pop`, head height `--topbar-h`, foot with a top border); `--scrim` and `--dur` do not exist in FormCite's tokens, so the scrim keeps the old `color-mix` and the fade 120 ms. Focus goes to the first field of the open tab, returns to what had focus (the Add button), Escape works from anywhere (the old handler sat on the dialog and never ran when focus was outside it), and Tab stays inside. Checked in a private built copy, 2,000 items plus two long and short titles, CPU 4x, 400 ms and 50 kB/s: open and close 0 with and without input (dark and light), an import 0 and 0, title edit 0.0021, select 0.0156 once; the Escape close worked after the change and did not before.

## src/ui/duplicates.ts, src/ui/trash.ts, src/ui/connections.ts, src/styles/review.css, src/styles/connections.css {#src-review-light}

New in v0.12.0 (2026-11-27). The three views were read in light and dark at 1400 by 900 in a private built copy (2,002 items, 4 duplicate sets, 6 trashed). Text contrast in light was already fine: muted labels and subs 5.34 on the sheet, danger text 5.53 on the button surface, primary button text 6.20, titles 16.61. Faults fixed: the Duplicates and Trash note reserved an empty 24 px row under the bar (a blank band above the first row); it now floats over the list, centered like the library's `.fc-empty-center`, and `--rv-line` is gone. `--rv-row`, `--rv-bar` and `--rv-btn` come from `--ctl`, `--space-3` and `--ctl-md`. The Connections empty lines lost their dashed boxes and read as centered muted 12 px text, like the library. No node changed, so no view is rebuilt to restyle it. Still raw because no token exists: `--rv-act` 232 px, `--rv-col` 280 px, `minmax(320px, 1fr)` in `.fc-conn-cols`, and the 32 px error row in `.fc-conn-body`. Layout shift, CPU 4x, 400 ms, 50 kB/s, hard reload, light and dark alike: opening Duplicates, Trash and Connections 0 with and without input; merging a set 0.1510 and restoring a trash row 0.0087 when the click is a script call (rows below close the gap), 0 when it is a real click (counted as input). The Connections pairing row action was not run: no pairing existed in this engine.

## index.html, src/main.ts, src/ui/themes.ts, src/ui/preferences.ts, src/styles/themes.css, src/styles/preferences.css {#src-all-themes}

New in v0.12.0 (2026-11-27). Every theme from form.md (`web/src/ui/theme/tokens.css`, `web/src/ui/theme.ts`, `web/src/ui/preferences.ts`) and formportal (`design/tokens.css`, `frontend/src/extensions/theme/index.ts`) is in, as form.md models it: the mode stays System, Light or Dark in `formcite.theme` (owned by `engine/preferences.ts`, unchanged), and a dark theme and a light theme are kept in a second key, `formcite.look` (`{dark, light}`), shown as `data-dark-theme` and `data-light-theme` on `<html>`. Dark: Default, Studio, Night, Graphite, Midnight, Forest, Ember, Violet, Slate, Mono, Ocean, Rose, Terminal, AMOLED (also formportal's, so once; sets `data-oled`), High contrast. Light: Default, Paper, Sand, Sage, Mist, High contrast. form.md's token names are FormCite's, so `styles/themes.css` sets only `--ground`, `--sheet`, `--surface`, `--surface-2`, `--border`, `--border-strong`, `--text`, `--text-muted`, `--text-faint` (and `--hover`, `--active` for contrast and OLED); the older aliases follow. A second key was chosen because `engine/preferences.ts` rewrites `formcite.theme` with only `theme` and `accentColor` on every accent or mode change. `ui/themes.ts` is the one source for the theme lists and `applyLook`/`setLook`; the old profile route (`readChoice`, `applyTheme`, inline style vars) is gone, and `main.ts` hands `createEngine` the saved mode. The pre-paint boot moves older stored names once: `studio`, `midnight`, `mono`, `contrast`, `amoled` to the dark theme of that name, `nodemode-dark` to Night, `soft-light` (which read as dark in v0.10 and v0.11) to Light mode with Mist, anything else to dark Default, and writes both keys back. Picking a swatch flips attributes and `aria-checked` only; `data-switching` drops transitions for two frames. Checked in a private built copy with 2,000 items, CPU 4x, 400 ms, 50 kB/s: load in Ocean shift 0 and 0 with the first paint already `#06131c`; 21 theme switches 0 and 0, 959 nodes before and after each; three picker clicks and a mode change 0 added or removed nodes, shift 0.

## src/ui/status.ts, src/styles/side.css, public/splash/ {#src-live-dot-splash}

New in v0.12.0 (2026-11-27). The sidebar head carries the engine's live dot and the version, as form.md's `sidebar__version` does (`web/index.html`, `web/src/styles/pages.css` `.live-dot`, `web/src/ui/status.ts`). `bindStatus` appends `.fc-sb-live` to `.fc-sb-head` once, right after `mountOnce` and before `revealApp`, so the box is there at first visible paint; the version text is `VERSION` from `version.ts` and never changes. The dot's only moving part is `data-state`: `live` (link up), `reconnecting` (first check, and the first 30 s after a live engine stops answering), `down` (after that, or never reached). `side.css` widens the head grid to a third `auto` column; that rule belongs in `shell.css` beside `.fc-sb-head`. `public/splash/index.html` is the family card from form.md and FormLedger (`src-tauri/splash/index.html`) with FormCite's icon (`assets/brand/formcite_icon_dark.png` and `_light.png` at 256 px) and the window's pre-paint read of `formcite.theme`, so it is `#08080a` or `#f3f1ed` like the window it hands over to; the named theme in `formcite.look` is not read, so an Ocean window gets the plain dark card. Checked in a private built copy with 2,000 items, CPU 4x, 400 ms, 50 kB/s: engine stopped by pid and started again, dot `live`, `reconnecting` at 4.1 s, `live` 10.1 s after the start; in a second run held stopped 38 s, `down` at 34.3 s and `live` 6.0 s after the start; layout shift 0 with and 0 without input in both; splash and first window paint matched in all six cases (system light or dark, saved none, light, dark).

## src/ui/themes.ts, src/ui/preferences.ts, src/styles/preferences.css, public/splash/ {#src-theme-list}

New in v0.13.0 (2026-11-27). Themes can be chosen both ways, as the owner asked. The mode select and the two swatch grids work as in v0.12.0; under them sits "All themes", a `ul[role="listbox"]` of the 21 themes (`ALL_THEMES` in `ui/themes.ts`, built from `DARK_THEMES` and `LIGHT_THEMES`, each named "Label · dark" or "Label · light"), seven 36 px rows tall with its own scroll, built once in the shell. Picking a row calls `setLook` for that kind and `chooseTheme(engine, kind)` in one step, so the window shows it at once. There is no second key: the chosen row is worked out each time by `shownTheme(mode)` from `formcite.look` and the mode (System follows `prefers-color-scheme`, and `onSystemKind` refreshes the list when the system flips), and the mode row shows "Following the system (dark|light)" in a reserved third column. A pick writes `aria-checked`, `aria-selected`, the hint text and the list's `scrollTop` only; Up and Down on the focused list pick the next row. form.md shows its long choices (language, region, time zone in `web/src/ui/preferences.ts`) as native selects; a listbox was used here because each row carries a swatch. The Details pane section holds `div.fc-pref-slot[data-slot="detail"]`, empty, 36 px tall from first paint, for the Title field control the orchestrator mounts. `public/splash/index.html` now reads `formcite.look` too and paints body, border, text and bar from a table of ground, card (`--border-strong`), text (`--text-muted`) and bar (`--surface-2`) per theme id; that table MUST be kept in step with `styles/themes.css` by hand, because the splash paints before any stylesheet. The default themes and an unreadable store (the desktop shell's splash on another origin) keep the old system light or dark card. Checked in a private built copy with 2,000 items, CPU 4x, 400 ms, 50 kB/s, fresh engine per load: opening Preferences 0 and 0; five list picks (Ocean, Sage, AMOLED, Paper, Violet; three real clicks, two script clicks) 0 and 0, 1,151 nodes before and after each, mode following the kind every time; grid picks and three mode switches 0 and 0, 1,151 nodes; first paint in Ocean, Sand and AMOLED `#06131c`, `#efe8da`, `#000000` at DOMContentLoaded and the splash the same color in each; the splash on another origin `#f3f1ed` with no table read.

## src/ui/detail.ts, src/styles/detail.css, src/engine/preferences.ts, src/ui/pref-detail.ts {#src-title-field-mode}

New in v0.13.0 (2026-11-27). Title keys, as the owner chose: Shift+Enter saves, Ctrl or Cmd+Enter also saves, plain Enter is swallowed and does nothing (a title has no line breaks), Escape puts the saved value back and leaves the field, and blur saves exactly as in v0.12.0 (the shared `blur` listener calls `commit`, which sends nothing when the value is unchanged). `span.fc-dt-hint` "Shift+Enter to save" sits in the title row's label line from the shell (`grid-row: 1`, `justify-self: end`), so it costs no space; the textarea points at it with `aria-describedby`. Enter in the other fields is unchanged and differs from the title: text inputs (Date, Container, Volume, Issue, Pages, DOI, URL) save on plain Enter, Abstract inserts a line and saves on Ctrl or Cmd+Enter, creator rows save on Enter (and add a row from the last row's Given), tag and note inputs add on Enter, note bodies save on Ctrl or Cmd+Enter. Setting "Title field": `formcite.detail` holds `{titleField: 'fixed'|'grow'}`, default `fixed`, read by `titleFieldMode()` and written by `setTitleFieldMode()` in `engine/preferences.ts`, which also calls the `onTitleFieldMode` listeners. A separate key was chosen because the pre-paint boot rewrites `formcite.theme`; `saveAppearance` now merges into the stored object anyway, so any other key in `formcite.theme` survives a mode or accent change. The details root `.fc-dt` carries `data-title-field` from mount; a change writes that one attribute (and, only where `field-sizing` is unsupported, clears or sets the title's inline height through `fit()`). Fixed: `field-sizing: fixed`, height `3lh` plus padding and border, scrolls inside itself; the part of a fourth line shows in the bottom padding as a hint that more follows. Grow: v0.12.0 behavior, which moves every field below the title by the title's height change, by design. `ui/pref-detail.ts` exports `mountDetailPrefs(slot, engine)`, one `.fc-pr-row` with label and `select#fc-pr-title-field`, built once. Checked in a private built copy, 2,000 items plus a 300-character and a 5-character title, CPU 4x, 400 ms, 50 kB/s, fresh engine per load: Fixed, six alternating selections 0 and 0 with real clicks and 0 and 0 by script call, title box 69 px and the creators box top at 244 px for every item; Grow, 0.03876 without and 0.03876 with input by real clicks, 0.07752 and 0 by script call (title 123 or 36 px, creators top 298 or 211 px). Plain Enter no request and no line break; 100 characters then Shift+Enter one PATCH 200; Ctrl+Enter one PATCH 200; blur one PATCH 200; Escape no request. Changing the select: two `data-title-field` writes and no other mutation in `.fc-dt` from the setting. `fc_exit.py`: every step 0 and 0, "select a row" 0; its title step edits `.fc-dt-input[type='text']`, which since v0.12.0 is Date, so "title_after_in_list" reads false.

## Connections wording, rows that leave without a jump, floating error (v0.13.0)

`ui/connections.ts` `asks` and `may` now read "Asks to search, cite and add to your FormCite library" and "Can search, cite and add to your FormCite library" for scope write, and "Asks to search and cite from your FormCite library" and "Can search and cite from your FormCite library" for read; `Grant` has only those two values. The waiting row shows `may()` alone (the group head already says it waits for the app), so no row wraps at 1400 by 900 or 1100 by 800: every row text is one line of 17 px and every row 109 px. `docs/CITE_SERVICE.md` quotes the new request text. `.fc-conn-error` is absolutely positioned at the bottom of the pane (`.fc-conn` is now `position: relative`) and `:empty` hides it, so the reserved 32 px grid row is gone and the group heads sit directly under the intro. `ui/duplicates.ts` and `ui/trash.ts`: a merge, restore or purge no longer calls `render()` on the click. The node gets `data-gone` ("Merged", "Restored", "Deleted") and `is-gone`; `review.css` hides its children with `visibility` and paints `data-gone` as a muted line in the kept slot, so the height is unchanged and nothing below moves. `paint()` writes only the summary, the empty button and the note; the "Nothing here" note stays off while a placeholder is on screen. The placeholder leaves at the next load (view switch or Look again); `fillGroup` and `fillRow` clear `is-gone`, so a failed request puts the row back in place. Checked in a private built copy, 2,000 items, four DOI pairs, 12 trashed, CPU 4x, 400 ms, 50 kB/s, cache off, fresh engine per load: merge by real click 0.151 before, 0 after; merge by script call 0.1157 before, 0 after; restore by real click 0.0198 before, 0 after; restore by script call 0.0173 before, 0 after.

## index.html, src/io/look.ts, src/ui/themes.ts, src/engine/preferences.ts, public/splash/ {#src-look-in-engine}

New in v0.13.9 (2026-11-27). Browser storage is per origin, and the desktop engine takes a new port on each launch, so `formcite.theme`, `formcite.look` and `formcite.detail` came back empty after every relaunch. The engine now holds the look (see backend `app-window-look`). When it has a saved look, the served `index.html` carries `data-fc-saved="1"` plus `data-fc-mode`, `data-fc-dark`, `data-fc-light`, `data-fc-accent` and `data-fc-title-field` on `html`. The boot script reads those first, browser storage second, and copies the served values into the three storage keys, so every module that reads storage sees the engine's look without a change of its own. Attributes, not an inline JSON script: no value ever reaches script text, and nothing about the page's inline script changes. `io/look.ts` `saveLook` merges patches and sends `PUT /api/window/look` once `hasWindowKey()` is true (it waits up to 10 s and never claims the key itself, since a second claim would race `loadWindowKey`); a failed send keeps the patch for the next one. `setLook`, `saveAppearance` and `setTitleFieldMode` still write storage first, then call `saveLook`. `moveLocalLookToEngine` runs once at module load: with no `data-fc-saved` and any of the three keys present, it sends the whole look, so updating keeps a chosen theme. Under the Vite dev server nothing writes the attributes, so it sends on each load; harmless. The desktop splash (`public/splash/index.html`) is loaded from the app bundle, not from the engine, before the engine has a port: it cannot read the engine's look, and its own storage origin is never written by the window, so it follows the system light or dark setting only. Showing the saved look there would need the shell to read `window-look.json` from the data folder and pass it in. The old `public/splash.html` is removed: nothing loaded it. Checked in a private built copy: data folder on port 8812, Dark, Ocean, accent #20c997, Grow with the title; engine stopped by pid; same folder on port 8822, fresh Playwright context, CPU 4x, 400 ms, 50 kB/s: at DOMContentLoaded `data-theme` dark, `data-dark-theme` ocean, ground rgb(6, 19, 28), `--accent` #20c997; Preferences showed Dark, Ocean checked, #20c997, grow; layout shift 0 without input and 0 with input (0 entries). Migration: empty engine, storage holding dark, forest, sage, #e8590c, grow; after one load `window-look.json` held exactly those. System mode with Ocean and Sand saved: `color_scheme` dark gave dark, ocean, rgb(6, 19, 28) on first load and on reload; light gave light, sand, rgb(239, 232, 218) on both.

## src/ui/detail.ts, src/styles/detail.css, src/ui/pref-detail.ts, src/ui/duplicates.ts, src/ui/trash.ts, src/styles/review.css {#src-title-keys-and-placeholders}

New in v0.13.9 (2026-11-27). Supersedes the title keys in `src-title-field-mode`. Plain Enter now saves the title like every other one-line field; Shift+Enter and Ctrl or Cmd+Enter still save; no line break is ever inserted (Enter during IME composition is swallowed and does not save); Escape restores; blur saves. The hint reads "Enter to save" and is `visibility: hidden` until the title row has `:focus-within`, so its space stays reserved. Fixed mode: the title row draws `::before` and `::after` as grid items over the textarea's cell (`position: relative` lifts them above it without a z-index), each 1 px inside the border and filled with `--surface`, so scrolled text never shows in the top or bottom padding and the box cuts at exactly three lines. `::after` is always `--space-1h` plus `--space-4` tall; only its gradient changes when the row carries `data-overflow="true"`, so the fade never changes geometry. `markOverflow()` reads `scrollHeight` against `clientHeight` once from `fit()` after a value is written, and again from one `ResizeObserver` on the title box (a pane that was hidden or a mode change), and writes only that attribute; it skips a box with no height. In Preferences the select lists "Fixed height" first by sorting a copy of `TITLE_FIELD_OPTIONS` in `pref-detail.ts`; the array itself in `engine/preferences.ts` still lists Grow first. Placeholders: each group and trash row is built once with a hidden `div.fc-rv-gone` (dashed `--line-2` border, `--surface-1` fill, muted 12 px text, centered); a merge or restore or purge writes its sentence and unhides it, and `fillGroup` and `fillRow` hide it again. Merge reads "Merged into [kept title]. The extra copy is (copies are) in the trash." with no Undo, because a merge also fills empty fields and moves attachments and notes onto the kept item, and no engine call reverses that. Restore reads "Restored to the library." with Undo, which calls the existing `POST /library/items/{id}/trash` and puts the same row back in place (no reload, so other placeholders keep their height). Purge reads "Deleted for good." Checked in a private built copy, 2,000 items plus a 300-character and a short title, DOI pairs and trashed items made with `./formcite cli`, CPU 4x, 400 ms, 50 kB/s, cache off, fresh engine per load: six alternating selections in Fixed 0 and 0 (overflow true, false, true, false, true, false); focus and leave the title 0 and 0, hint visible then hidden, no request; Enter one PATCH 200, no line break, leaving after it no second request; merge by click and by script call 0 and 0; restore by click and by script call 0 and 0; Undo 0 and 0; Grow then Fixed again marks overflow true. `fc_exit2.py`: every step 0 and 0, `title_after_in_list` True. Note that the CLI with a copied `FORMCITE_DATA_DIR` still reached the same library as the original folder, so copies of a data folder are not isolated.

## src/ui/trash.ts, src/styles/review.css {#src-trash-purge-run}

Run in v0.14.0 work (2026-11-27), no code changed. Trash "Deleted for good." in headless Chrome, CPU 4x, 400 ms and 50,000 bytes per second: one item by real clicks (Delete for good, then the confirm) and one by `element.click()` from a script, in dark and in light; the purged row keeps its 44 px box with the dashed placeholder over it, the summary counts down by two, and layout shift is 0 without input and 0 with input in both themes. The copy-isolation note above is fixed in the backend entry `app-data-folder-copy-and-api-404`.

## src/ui/connections.ts, src/ui/toast.ts {#src-asks-toast-follows-request}

New in v0.14.0 (2026-11-27). The "asks to use your library" toast (key `connections-arrived`, raised in `bindConnections`) now follows the requests. `settleToast` runs on `request:remove` and `request:update`: if the toast is on screen and no unexpired request is left it calls the dismiss function `toast()` returned, and if one or more are left it rewrites the same node's text through the existing key. It never raises a toast that is not already showing. `toast()` takes `onOpen`, kept in a WeakMap by node; the root's one click listener runs it for a click anywhere but the close button, and the node gets inline `pointer-events: auto` and `cursor: pointer` only then, since `shell.css` sets `.fc-toast` to `pointer-events: none` and that file is not this slice's. The opener clicks the Connections nav item unless the panes already show it. Checked in a private built copy, 2,000 items, CPU 4x, 400 ms, 50 kB/s, fresh engine and data folder per load: Approve and Deny each took the toast away 0.62 s after the click (the leave transition and the next refresh), layout shift 0 and 0; two requests, one Deny left the toast with the other app's name, the second Deny removed it; a click on the toast text moved the window from Items to Connections. One 0.005 shift with recent input appeared in the two-request runs when Connections opened, which is the view switch and not the toast.

## cite-home: Home, Preferences sections, shell commands, menu bar and dock wiring (v0.15.0) {#src-home-prefs-shell}

Agent `cite-home`, 2026-12-01 EST. Files: `src/ui/home.ts` (new), `src/styles/home.css` (new), `src/ui/app.ts`, `src/ui/preferences.ts`, `src/styles/preferences.css`, `src/engine/commands.ts`, `src/engine/preferences.ts`, `src/io/look.ts`, `src/styles/shell.css`, `index.html`; backend `app/core/look_store.py`, `app/routers/look.py`.

- Home is a sixth `.fc-view` (`data-pane="home"`), shown by `.fc-panes[data-view="home"]` in `home.css`. Its nav item is prepended to `.fc-nav` in `mountApp` before `bindConnections`, so the existing nav click handler switches to it. With "Show Home at launch" on, `mountApp` sets the view to `home` before the first paint (no swap after reveal). Home reuses what already works: the Add dialog (clicks its tab, then `.fc-add-open`), `Adding.identify` for Choose a PDF, the window-wide drop target for a dropped PDF, `sideApi` for counts (`/library/rows?limit=1`, collections, tags) and `readCurrentLibrary`. "Recent collections" is newest `created_at` first, six at most; the collections API has no use time, so recent means recently made. Tiles and cards have fixed heights; numbers arrive by `setText`, cards by `patchList`.
- `mountApp` now follows `library` `view` events into `panes.dataset.view` and the nav `is-active`, so a side-panel pick (which only calls `setView('library')`) also leaves Home, Trash or Preferences. `'home'` is passed as `ViewId` by cast; `engine/library.ts` was left alone.
- Preferences keeps every row and id it had, regrouped into FormVis's shape: a sticky rail of section tabs (accent fill on the current one), section cards with a fold head, and groups with an uppercase accent label. Sections: General (Show Home at launch), Appearance (theme, dark and light grids, all themes, accent; Details pane group with the title field slot), Network (lookups, recent calls), Libraries, Menus (only in the macOS desktop app: Menus in Window), Agents (Show the agent dock). Removed headings, quoted: `<h3 class="fc-section-head" id="fc-pr-h-app">...<span>Appearance</span></h3>`, `...Details pane...`, `...Network...`, `...Libraries...`; their content moved into the groups unchanged. The rail scrolls the pane body; a scroll spy marks the tab, held on the clicked tab until the next wheel, pointer or key in the pane.
- The 0.13.9 rule extends to three new look fields: `home` (`launch`/`off`), `menus` (`bar`/`window`), `dock` (`shown`/`hidden`, default hidden). They ride `PUT /api/window/look`, come back as `data-fc-home`, `data-fc-menus`, `data-fc-dock` on `html`, and the boot script copies them to `formcite.homeAtLaunch`, `formcite.menusInWindow` and `formcite.dockShown` ('1'/'0') before any module reads storage. Names have no underscore because `main.py` only replaces the first `_` in an attribute name.
- Menu bar row: the boot script sets `data-fc-menubar` to `native` exactly when `wantsNativeMenus()` in `ui/native-menu.ts` would be true (Tauri, Mac, `formcite.menusInWindow` not '1'), else `window`. `shell.css` gives `.fc-app` a first row `--fc-menu-row` (0 or `--fc-titlebar-h`, 40 px) holding `.fc-menubar-host`, so the bar's height exists before first paint. Removed line, quoted: `.fc-app { display: grid; grid-template-rows: minmax(0, 1fr) var(--fc-status-h); ...`. The dock's `terminal.css` redefines the rows with this variable.
- Commands: `registerShellCommands` registers `app.home`, `app.preferences` (`keys: 'Mod+,'`), `view.dock` (the dock handle's `toggle()`), `view.menus-in-window` (macOS desktop only; next start). `app.ts` also registers the menu ids that map to existing actions: `library.add`, `library.import`, `library.export`, `collection.new`, `edit.find`, `view.items`, `view.duplicates`, `view.trash`, `view.connections`, and calls `registerItemCommands`. A window keydown runs commands that carry `keys` when nothing earlier took the key (the menus' own key binder runs first in the window; with native menus it is the only binder in the page). Cmd or Ctrl+J is the dock's own capture-phase chord and is not registered again.
- Dock: `mountDock(.fc-app)` in the same task as the first render. The `dockShown` preference is the dock's open state: at mount it opens or closes the dock to match (before reveal), a MutationObserver on `data-ft-dock` writes changes made by the chord or the dock's own hide button back, and the Agents switch opens or closes it.
- Checked (verified under throttling): production build served by the engine from source (private venv, data folder with 300 items and 7 collections), Playwright with system Chrome, CPU 4x. First paint: view `home`, Home pane `grid`, bar row 40 px; with a fake macOS Tauri, `data-fc-menubar="native"` and a 0 px row. Theme pick Ocean: 0 nodes added or removed under `.fc-panes`; mode to Light: 1 (the mode hint text node). Home, Items, Preferences, Home switches: 0 nodes added or removed. Layout shift 0 on every load and action. Ctrl+, opened Preferences; a collection card opened Items on that collection; Import a file opened the Add dialog on Import. Dock by Ctrl+J and by the Agents switch: panes 836 to 556 px and back, status bar top unchanged at 876, layout shift entries none. Persistence: Ocean, dark, Home off and dock shown set in one engine run; after an engine restart and a fresh browser profile, DOMContentLoaded had `data-dark-theme="ocean"`, ground rgb(6, 19, 28), and the first ready frame showed Items with the dock open.
- `src/ui/side.ts` (cite-home, demos task, 2026-12-01 EST): the side pane now runs `refreshAll` on `library:switched`. Before this, switching libraries in Preferences reloaded Items but left the old library's collections and tags in the side pane until a reload. Found while opening the three demo libraries one after another. Checked under throttling: the side pane showed each demo's own collections and tag count after Switch.
- Known: with the fake Tauri the native menu build fails and the menus module falls back to an in-window bar inside the 0 px row, so it overlays the panes. In the real macOS app the native build succeeds; if it ever fails, `ui/menus.ts` should set `data-fc-menubar="window"` on its fallback.

## src/styles/tokens.css, src/styles/light-mode.css {#src-family-tokens}

New in v0.15.0 (2026-12-01, EST). FormCite's token file already carried most of FormVis's names (`--bg-primary`, `--text-primary`, `--accent-color`, `--surface-0`, `--line-*`, `--ctl*`, `--space-*`, `--radius*`) mapped from its own `--ground`, `--sheet`, `--surface`, `--text` and `--accent`, so nothing was renamed and no existing value moved. Added to the `:root` block, each derived from those same tokens so every theme in `themes.css`, the OLED flag and the accent choice (`--accent` set inline by `engine/preferences.ts`) carry them with no per-theme edit: `--space-3h` (14px, the fallback `preferences.css` already wrote), `--space-7`, `--radius-xs`, `--radius-xl`, `--fs-9`, `--fs-10`, `--fs-16`, `--fs-18`, `--ctl-lg`, `--ctl-xl`, `--bg-input`, `--bg-scrim`, `--surface-field`, `--group-head`, `--ease-glass`, `--accent-intensity`, `--accent-tint`, `--accent-tint-strong`, `--accent-soft`, `--accent-line`, `--accent-glow`, `--accent-ink`, the glass set (`--glass-bg` is `--surface-2` at 82%, `--glass-border` and `--glass-highlight` are `--text` at 16% and 12%, `--glass-filter` `blur(40px) saturate(1.8)`, `--glass-shadow`), `--ok-soft`, `--danger-fill-hover`, `--success-fill`, `--success-fill-hover`. Layers, in the one scale already in the file: `--z-under` -1, and the two the menus and dock agents need, `--z-menu` (equal to `--z-dropdown`, 400: above the chrome at 300 and the dock, below the scrim at 500 so a dialog still covers the bar) and `--z-dock` 350, plus the family aliases `--z-modal` (`--z-overlay`, 600) and `--z-context` (`--z-popover`, 700). FormVis's own numbers (menu 200, context 2000) were not used: FormCite's components already sit on 100 to 1000 and moving them would reorder shipped layers. The dock adapter's `layers: ['--z-raised', '--z-overlay']` both exist. `light-mode.css` gains one `:root[data-theme="light"]` block: `--group-head` to `--surface-2`, `--bg-scrim` `rgba(40, 36, 28, 0.45)`, a lighter `--glass-shadow`; the one line it had, `:root[data-theme="light"] .fc-toast { box-shadow: var(--shadow-lg); }`, is kept. FormVis keys light on `body.theme-light`; FormCite keys it on `data-theme` on `html`, so the selector stays FormCite's. `scrollbars.css` already matched FormVis's `scrollbars.css` rule for rule (no bar drawn, both engines, `!important`), so it is unchanged. Raw z-index: the 7 in `src/` were all `var(--z-*)` already, 0 raw numbers in CSS, TS or `index.html`, so no occurrence was edited. Noted, not mine: `titles.css` still reads `var(--rv-line)`, which v0.12.0 removed, so `.fc-tt-row` has an invalid `grid-template-rows` (the row heights fall to auto). Checked: a private build of the work tree (`npm run build` passes `tsc --noEmit`) served by `vite preview --port 5602` with the engine on 8601 and 36 items; all 21 themes read back non-empty for 20 of the new names, with `--glass-bg` following each theme's `--surface-2`; Items and Preferences at 1440 by 900, dark and light, before and after, in `captures/formcite/aesthetic-check/` (CPU 4x on the Chromium session). These tokens add names and change no used value, so the Items and Preferences pixels differ only where other agents' work (the in-window menu bar, Home) landed in the same tree. Layout shift and flash were not measured for this slice: no node, rule or used value changed.

## src/dock/, src/dock-adapter.ts, src/styles/dock-tokens.css, src/styles/terminal.css, package.json {#src-agent-dock}

New in v0.15.0 (2026-12-01 13:40 EST, agent `cite-dock`). The family's agent dock, module 2.2.1. `src/dock/` is the shared module: every file written out from FormVis 2.9.0's folder and checked against its `MANIFEST.json`, 15 of 15 SHA-256 equal, the manifest itself equal to FormVis's and FormDeck's. Nothing in that folder is FormCite's; a change there is a change in FormVis first. The adapter and the two style files are FormCite's own, after FormDeck's adapter (the cleaner of the two references) and FormVis's.

`mountDock(host)` in `dock-adapter.ts` returns `{ toggle, open, close }`. It runs `reserveDock()` first, which writes `data-ft-dock`, `data-ft-dock-side`, `data-ft-dock-h`, `data-ft-dock-w` and `--ft-dock-size`, `--ft-dock-wsize` on `html` from `formcite.dock` in storage, each only when it differs, then mounts the dock as a direct child of `host` before `.fc-status`. `host` is `.fc-app`. `reserveDock` is exported so the entry can call it before the first paint; mounting in the same task as the first render does the same. `terminal.css` reserves the dock's grid row: `.fc-app` becomes `var(--fc-menu-row, 0px) minmax(0, 1fr) var(--ft-dock-h) var(--fc-status-h)`, the panes stay in row 2, the dock takes row 3, the status bar row 4; closed, `--ft-dock-h` is 0 and the dock is `display: none`, so nothing moves while it is closed. On the right side the dock takes row 2, column 2 at `--ft-dock-w`. The toast root is lifted by the dock's height while it is open. Selectors start at `:root .fc-app` so they win over `shell.css` without depending on load order. The three stylesheets are imported by `dock-adapter.ts`, so `index.html` needs no new link; Vite puts them in the built CSS. No z-index is written here: the module uses `--z-raised` and `--z-overlay` from `tokens.css`.

Adapter choices. Tabs: shell, Claude Code, Codex, Cursor, Antigravity; no Chat tab, because FormCite has no Claude Code chat engine, so the ask line opens Claude Code with the text as its first prompt. No `consent` and no `storedChoice`: outside agents pair under Connections (backend `app-agent-dock` says why). Chord Cmd+J on macOS, Ctrl+J elsewhere, also the backquote key. Button, input and note classes: `fc-btn`, `is-primary`, and three small classes in `terminal.css` (`fc-dock-ibtn`, `fc-dock-input`, `fc-dock-note`), since the window had no icon button or text input class. The stream opens with a one-time ticket bought with the window key. 409 maps to `notInstalled`, 403 to `refused`, 404 and 405 to `oldEngine`. Theme: the module already watches `data-theme`, `style` and `class` on `html`; the adapter adds `data-dark-theme`, `data-light-theme`, `data-theme-pref` and `data-oled`. Sentences: the module's, with four overridden so none mentions a Chat tab.

`package.json`: `@xterm/xterm` 6.0.0 and `@xterm/addon-fit` 0.11.0, pinned, the versions FormVis and FormDeck use, MIT, in NOTICE. `src/dock/terminal.ts` loads them with a dynamic import when the first terminal opens.

Run: `npx tsc --noEmit` clean; the dock folder and adapter also compiled with `noUnusedLocals`, `noUnusedParameters`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `verbatimModuleSyntax`, `noImplicitOverride` and `noImplicitReturns` (the contract's port check): no error in those files. The engine side was run over the WebSocket (backend `app-agent-dock`). Not verified in a browser: the dock is not yet mounted by the entry, which is the home agent's wiring.

## src/styles/titles.css {#src-titles-line-token}

`.fc-tt-row`'s `grid-template-rows` and `.fc-tt-known`'s `line-height` read `var(--rv-line)`, which `ef4f1fb` removed from `review.css`, so the row's grid template was invalid and the browser dropped it. `.fc-tt` now sets `--rv-line: 24px`, the value it had before that commit, scoped to the Titles view only. Before: `.fc-tt { --tt-row: 112px; --tt-strip: 28px; --tt-sug-max: 260px; }`.

## src/ui/menu.ts, src/ui/native-menu.ts, src/ui/menus.ts, src/styles/menu.css, src/ui/itemlist.ts {#src-menus}

New in v0.15.0 (2026-12-01 EST), agent `cite-menus`. FormCite had no menus. `menu.ts` is FormVis 2.9.0's `ui/menu.ts` ported by hand with FORM-MENU-OVERLAP-FIX 1.2.0 in it from the start: `PopupMenu` with `openUnder` (bar menus: top fixed at the button's bottom plus 4, never moved up), `openAt` (point menus: below and right of the pointer, flipped above or left when there is no room, top never above `barFloor()`, the `.fc-menubar` bottom plus 4, or 4 when no bar shows), `openBeside` (submenus: the root's floor and the same cap). `menuCap(top)` is `min(75% of innerHeight, innerHeight - top - 4)` and is set inline as `max-height` before the panel is measured, while it is `visibility: hidden`. The card does not scroll; its rows sit in `.fc-menu-list`, which scrolls and carries the mask, so the fade goes into the card's own glass. `showMore(true)` on every open sets `no-fade`, sets `has-more`, forces style, then drops `no-fade`, so a cut menu opens with the pill already at full opacity. Left out of the port: FormVis's i18n, `trimMenu` and item colours (FormCite has none of them), and its `Commands` class: rows read a `MenuSource` (has, label, keys, enabled, checked, run) because FormCite's `CommandRegistry` has only id, title and run. The panels go into `document.body` at `--z-popover`, not into `#overlay-root`, which has `pointer-events: none` and sits at `--z-overlay`, the Add dialog's layer. A standalone menu (the row menu) has its own key handling: arrows, Home, End, Enter, Space, Left and Right for submenus, Escape back to where focus was, Tab closes; it closes on an outside press, blur and resize. Bar menus close on resize too, which is how they follow the window height.

`native-menu.ts`: `wantsNativeMenus()` is Tauri plus Mac plus not `formcite.menusInWindow` = `'1'` (the key cite-home's shell pref writes). `NativeMenus` builds the macOS menu bar through `@tauri-apps/api/menu` from the same `MenuDef` list: an app menu (About with version and GPL-3.0-only, Home, Preferences, Services, Hide, Hide Others, Show All, Quit), then File to Help. Edit's text commands and Window's are Tauri predefined items, which send the standard selectors to the first responder, so Cmd+V pastes into a focused field with no app paste competing; that is why no Rust `text_edit` call was needed (the bridge exists but nothing new uses it) and no Rust file changed. Accelerators come from the same `keys`; one Tauri cannot express is left off rather than failing the menu. Enabled and check states refresh 150 ms after pointer, key and focus events. If building fails, the in-window bar is mounted instead and `html[data-fc-menubar]` is set to `window` so the row cite-home reserves opens to 40 px. Removed before commit, in favour of cite-home's `setShellPref`: `export function setMenusInWindow(on: boolean): void { try { if (on) localStorage.setItem(MENUS_IN_WINDOW_KEY, '1'); else localStorage.removeItem(MENUS_IN_WINDOW_KEY); } catch { void 0; } }`.

`menus.ts`: labels and keys live in `ENTRIES`; `MENUS` is File, Edit, View (with an Appearance submenu: System, Light, Dark through `chooseTheme`, so the engine's theme state stays in step), Library, Window, Help; the in-window bar adds a FormCite menu first. Built in, not in the registry: `edit.*` (the field focused last, refocused, then `execCommand`; Paste reads the clipboard and inserts text), `window.*` (Tauri window calls, shown only inside Tauri; Full Screen only in the system menu), `app.about` and `help.about` (a toast with the version), the Appearance rows. Everything else goes to the `run` the entry passes. In-window, every `Mod+` key in `ENTRIES` except the text edits is bound once on `window`; it skips while a menu or dialog is open, and skips A, C, V, X, Z, Backspace and Delete while a text field has focus. Under the system menu the accelerators do this instead, so a key never runs twice. Row menu: `ui/itemlist.ts` got one hand-made edit, a `contextmenu` listener on the list's scroller that selects the row and loads `openRowMenu` by dynamic import (no new import line at the top); the keyboard context-menu key opens it under the selected row. Rows: Open Attachment (first attachment, `POST /library/attachments/{id}/open`), Copy Citation and Copy Bibliography Entry (`POST /api/format/cite` and `/bibliography` with the first of `GET /api/format/styles` common styles, apa today, to the clipboard), Move to Trash (`POST /library/items/{id}/trash`, then `itemsRemoved`). "Show in collection" is left out: no call returns an item's collections. `registerItemCommands(engine)` registers the same four as `item.*` for the Library menu.

`menu.css`: section 3a's CSS with `fc-` names. `--glass-bg` is the token; `--glass-border` and `--glass-filter` are not in `tokens.css` yet, so `var()` falls back to `--border-strong` and `blur(20px) saturate(1.4)`.

Checked (throwaway page in /tmp built with this repo's Vite from these files, headless Chrome, served on 5677): bar menus at 1871x1080, 1280x720, 1000x480 and 800x320, CPU 4x: every menu top 33 under a bar bottom of 29 in each of the first frames, at most 75% tall, inside the window, End reaches the last row and it is visible. View > Appearance at all four: top 161, 98 tall, under the bar. Row menu at 1280x800, 1871x1080, 1000x480, CPU 4x, right-clicks high, low and low right: each opens with a corner on the pointer (flipped above or left at the bottom and right), top at least 70, never over the bar; at 1000x200 it is capped to 150, top 33, with the hint. Hint at 1000x260, CPU not slowed: Edit and View open with the pill at opacity 1 in the first frame; scrolled to the end 0.41 at 68 ms, 0.29 at 85 ms, 0 by 351 ms; scrolled up 120 px 0.62 at 229 ms, 1 by 730 ms; End hides it, Home brings it back; Help (fits) shows none; arrowing down View, the focused row never sits inside the fade while the hint shows. At 1000x130 the cut submenu shows the hint. Not run: the real window with an engine and items (the row menu was opened on stand-in rows through `openRowMenu`), the macOS system menu (no Mac here).

## src/io/window-key.ts {#src-window-key-once}

Since 0.15.0 four callers ask for the window key as the window starts (`ui/app.ts` start, `ui/home.ts`, `ui/preferences.ts`, `ui/status.ts`). In launch mode the first caller took the launch code and set `launched`; a second caller arriving before the first answer got `false`, so start showed the lasting toast "The engine did not accept this window" although the key was granted. Without a launch code the later calls posted again, got 409, and `key = await exchange()` wrote `''` over the good key, so every write and the dock terminal were refused. Now one claim runs at a time: every caller gets the same pending promise until it settles, and a failed exchange never clears a key already held. Before: `if (key) return true; const code = takeLaunchCode(); if (code) { launched = true; key = await exchange({ code }); return key !== ''; } if (launched) return false; key = await exchange(); return key !== '';`.

## src/engine/itemlist.ts · stale rows after a search {#src-itemlist-stale-search}

Fixed in v0.15.0 (2026-12-01 EST, agent `cite-home`). Report: after searching, the Items list could show rows past the engine's count. The code is the same as 0.14.0 (engine and io identical to the untouched copy; ui only gained the row menu), so any fault predates 0.15.0.

Cause, in `ItemListModel`: `reload()` started the fresh first page but kept `ready` true and the old query's rows in the cache until that page landed. Any `paint()` in that window (a scroll, a row answer) called `ensure()`, which asked for pages of the new query, sized by the old total, at offsets the cache did not hold. If one of those answers came back before the fresh page, `res.total !== this.total` made it set the new total and `reset()`. That painted the old query's cached rows under the new count until the fresh page replaced them. Rows past a shrinking total also stayed in the cache. They were hidden by `paint()` but kept in `index`, so keys and selection could still find them.

Fix: a `settled` flag, cleared by `reload()` and set only when the generation's fresh page lands. `ensure()` asks for nothing until then, so no page of a new query can land on the old cache. While the list is not settled, inserts and removals reload instead of committing over old rows, because `commit` also aborted the fresh page. Each load records the query it asked (`where()` as JSON). An answer is applied only when its generation, the generation's fresh query (`asked`) and the current query all match, so an older search can never write over a newer one. `trim()` drops cache entries and their `index` entries at or past the total after every new total (fresh, changed total, and `commit`), and rows an answer gives past its own total are not stored. Nothing in the DOM is rebuilt: `paint()` still hides pool rows past the total and recycles the rest in place. Removed lines, quoted: `if (!this.ready) return;` (first line of `ensure`, now `if (!this.ready || !this.settled) return;`), `const res = await fetchRows({ scope: this.lib.scope, q: this.lib.query, sort: this.lib.sort, offset, limit }, ctl.signal);`, `if (gen !== this.generation) return;`, `res.rows.forEach((r, k) => { this.cache.set(res.offset + k, r); this.index.set(r.id, res.offset + k); });`.

Checked (verified under throttling): the urban-heat demo (260 items), built window, CPU 4x, through the engine from source. A script typed 14 steps per round as fast as 5 to 10 ms per key: narrow to 5 or 6 results, clear, narrow again, backspace, retype. It scrolled to the bottom after every step, with network latency 0 and 250 ms, for 3 and 4 rounds. At every step no row was shown at an index at or past the status count. After each round settled, the count equalled the engine's total for the search box text and every shown row was in the engine's answer. The old build passed these runs too: the race needs a page of the new query to come back before the fresh page, which these runs did not hit, so the fault was not reproduced as a settled state here. With no search, a deep scroll still loaded rows 200 to 259; with `heat`, 140 rows to index 139, none pending; layout shift none.

## src/ui/menu.ts · bar menus open under the bar's row {#src-menu-under-row}

The independent check measured the bar menus' top at 36 while the menu bar row ends at 40: `MenuBar.open` opened each menu at its 24 px button's bottom plus 4, and the button is centred in the 40 px row, so the menu started inside the row (FORM-MENU-OVERLAP-FIX rule 1 and section 5). Right-click menus already used `barFloor()` (the row's bottom plus 4, 44). The bar now opens at the larger of the two, so both kinds share the same floor. Before: `b.menu.openUnder(r.left, r.bottom + 4);`.

## src/ui/dom.ts · revealApp tells the desktop shell the window has painted {#src-reveal-app-ready}

New in v0.15.1 (2026-12-01, EST). The owner's built macOS app took almost 20 s to open the first time and about 30 s the second. Cause: the shell (`src-tauri/src/reveal.rs`) builds the main window at alpha 0 and shows it when the page invokes `app_ready`, or after its 20 s `FALLBACK`. v0.1.0 removed that invoke from `revealApp` while the app had no desktop shell (see #src-ui-dom), and it was never put back when the shell landed, so every desktop launch waited the full fallback after the engine was up. The engine is not the wait: on Linux, from source it answered `/api/health` 1.34 s after spawn cold and 0.66 s warm; frozen with this repo's PyInstaller flags it answered in 0.83 to 0.91 s as `--onefile` and 0.72 to 0.74 s as `--onedir`, three runs each, a second run never slower. macOS already freezes `--onedir` into `Contents/Resources/engine` (`setup/freeze_backend`, `tauri.macos.conf.json`), as FormVis does, so no temp unpack or per-launch rescan of a onefile archive applies there; the freeze mode is unchanged. The shell's port wait (TCP connect every 100 ms, 90 s limit) and the window-key claim (one POST, shared by every caller since v0.15.0) add no fixed delay either.

`revealApp` now adds `app-ready` after two frames and then, in the desktop shell only, waits two more frames and invokes `app_ready` (no arguments; FormCite's command takes none). Each two-frame wait also settles after 120 ms, as FormDeck's `revealApp` does, because WebKit may hold `requestAnimationFrame` in a window that is on screen at alpha 0; without that the invoke could still wait for the fallback. The second `app-ready` check makes the class write happen once. Node and property touched: `body` class `app-ready` only, as before; nothing is built or moved, and the window first shows on a page that has already painted. Before, quoted: `requestAnimationFrame(() => requestAnimationFrame(() => {` `document.body.classList.add('app-ready');` `}));`.

## index.html, src/styles/tokens.css, src/styles/shell.css, src/ui/traffic-lights.ts · room for the macOS traffic lights {#src-traffic-lights-inset}

New in v0.15.1 (2026-12-01, EST). On macOS the window's title bar is an overlay (`src-tauri/src/main.rs` `TitleBarStyle::Overlay`, `traffic_lights.rs` places the buttons at x 14 in a 38 px row), and nothing in the page made room, so the three buttons sat on "FormCite" in the sidebar head in every view (the sidebar is shared by Home, Items, Duplicates, Trash, Connections and Preferences). FormVis gives its title row `padding-left: var(--cv-traffic-w)` (78 px) under `.has-overlay-titlebar`; FormCite does the same with its own names. The pre-paint script in `index.html` sets `data-fc-lights="inset"` on `html` in the macOS desktop shell, before any stylesheet applies, so the first paint already has the room and nothing moves on load. `tokens.css` adds `--fc-traffic-w: 78px` (buttons end at 68 px, 10 px clear). `shell.css` puts it on whichever element is the window's top-left: `.fc-sb-head` when the menus are in the system menu bar (`data-fc-menubar="native"`, the in-window row is 0 px), or `.fc-menubar-host` when the menus are in the window. Only `padding-inline-start` changes; the head stays 44 px high and 264 px wide, its brand, live dot and version still fit on one line (78 + 20 + 8 + name + 8 + version + 16 is under 264). Windows and Linux never get the attribute. In full screen macOS hides the buttons, so `watchTrafficLights` (called once from `mountApp`) asks `getCurrentWindow().isFullscreen()` on each `resize` and sets the attribute to `full` or back to `inset`, writing only when it changes; that move happens during the full-screen resize itself, never on load. `core:window:default` already allows `is_fullscreen`. The window is never restored into full screen (`window_state.rs` keeps only maximized), so the pre-paint value is right at launch.

## src/ui/preferences.ts, src/styles/preferences.css · Recent calls show the whole answer {#src-recent-calls-full}

New in v0.15.1 (2026-12-01, EST). The result column was a fixed 150 px, so "arxiv answered with status 403 Forbidden. · 281 ms" read as "arxiv answered with statu...". The row's columns are now 128 px for the time (19 characters at 11 px tabular figures fit) and two equal flexible columns for the call and its result, so a status line reads whole at the pane's usual width; each row also carries a `title` with the time, the call and the result on three lines, set by `setTitle` only when it changes, for anything still cut. Row height, the 12 fixed slots and the list's height are unchanged, so nothing moves when the log refreshes. Before: `grid-template-columns: 148px minmax(0, 1fr) 150px;`.

## src/ui/add.ts, src/ui/home.ts · pasting an arXiv id is the obvious way in {#src-add-identifier-kinds}

New in v0.15.1 (2026-12-01, EST). The owner found no easy way to add arXiv:2402.06196. The engine's detection (`backend/app/lookup/guess.py`, see backend #app-guess-forms) takes every common form; the window did not say so. The Add dialog's label now reads "Paste a DOI, arXiv id, ISBN or PubMed ID, or a link to one" and its placeholder leads with `arXiv:2402.06196`. As the field changes, `identifierKind` names what the text looks like in the dialog's existing status line ("An arXiv id. Press Enter to add it."); the line is a fixed 40 px box already, so only its text changes and nothing moves. The patterns mirror the engine's, only to name the kind; the engine still decides. Enter already added. Home's hero line now says "Paste a DOI, an arXiv id such as arXiv:2402.06196, an ISBN or a PubMed ID, or a link to any of them". The Items search has no identifier path (it filters the library), so it is unchanged. Before: label "DOI, arXiv id, ISBN or PubMed ID", placeholder "10.1000/xyz123, arXiv:2301.00001, PMID: 123", hero "Add by DOI, arXiv id, ISBN or PubMed ID, import BibTeX, ...".

## src/ui/preferences.ts, src/styles/preferences.css, src/ui/icons.ts · Preferences in FormVis's form, one section at a time {#src-prefs-form}

New in v0.15.1 (2026-12-01, EST). The owner: Preferences was "NOT anything like the Form apps": a list beside one long column of folding sections, so picking Appearance still showed Network under it. FormVis (`frontend/src/ui/prefs.ts`, `styles/dialogs.css` `.cv-prefs-*`) and FormDeck (`ui/dialogs-file.ts` `PreferencesDialog`, `styles/app-dialogs.css` `.fd-prefs-*`) show Preferences as a window-like card (44 px head with a settings icon and the title, a scrolling page area on `--bg-primary`) with the section rail standing apart on its left (232 px glass rail, a 6 px inset nav on `--bg-primary`, 40 px tabs with an accent icon, the active tab filled with the accent). FormCite now builds the same in its Preferences view: `.fc-pr` is a two-column grid (rail, then the card up to 840 by 780 px, centred), `.fc-pr-dlg` is the card, `.fc-pr-pages` scrolls inside it. FormLedger was compared too; it keeps one scrolling column with a scroll spy, which is what the owner did not want, so its structure was not followed. FormCite keeps Preferences a view rather than a modal dialog, so it opens exactly as before (side panel, Mod+, and the app menu); the card and rail take FormVis's measures and tokens.

One section shows at a time: every `.fc-pr-sec` carries `role="tabpanel"` and `hidden`, and `mountRail` (now `mountRail(root)`) shows the picked one and hides the rest with `setHidden`, sets `aria-selected`, `is-active` and a roving `tabindex` on the tabs, and puts the page area back to its top. Up, Down, Home and End move through the tabs. The section head is a plain `h3` with the icon and the name; there is no fold, chevron or scroll spy any more. Every setting, its markup, ids and handlers are unchanged, so `mountPreferences`, the `busy` indicator (`[data-sec=...]`) and the shell switches work as before. The Agents section's group is now "Dock", as FormLedger names it, and its hint names the new Agents button. Under 1180 px of window the rail folds to 76 px icon tabs, as FormVis's folded rail does; each tab has a `title`. Zero shift: the rail and the card have fixed boxes and only the hidden flags change; measured, card at 558,101 840 by 758 and rail 232 px wide for all six sections, layout shift 0 over six switches under CPU 4x. `icons.ts` gains `settings` (the card head) and `agent` (see #src-agent-button).

Removed, quoted: `const CHEV = ...`; the section head `<button type="button" class="fc-pr-sechead" ... aria-expanded="true" aria-controls="fc-pr-b-${s.id}">...<span class="fc-pr-chev" aria-hidden="true">${CHEV}</span></button>`; `mountRail(scroller, root)` with `pinned`, `fold`, `spy` and `scroller.scrollTo({ top: Math.max(0, y), behavior: 'smooth' })`; CSS `.fc-pr-rail { position: sticky; ... }`, `.fc-pr-sec.is-current`, `.fc-pr-sechead:hover`, `.fc-pr-chev`, `.fc-pr-sec.is-folded .fc-pr-chev`, `.fc-pr-secbody[hidden]`, and the 900 px rule that laid the rail out in rows.

## src/ui/app.ts, src/styles/shell.css · the Agents button at the top left {#src-agent-button}

New in v0.15.1 (2026-12-01, EST). The dock had no button at the top left as the other Form apps have. FormVis puts a 28 px title-bar button with its `agent` glyph and `aria-pressed` in its title-bar tools (`ui/titlebar-tools.ts`, `.cv-tt-btn`, `.is-on`), FormDeck an "Agents" button with the same glyph (`app.ts`, `fd-agent-btn`); FormLedger has none yet. FormCite's top left is the sidebar head, so the button sits there, after the brand and the live dot and version, and after the traffic-light inset on macOS: `<button class="fc-tt-btn fc-sb-dock" title="Agents" aria-label="Agent dock" aria-pressed="false">` with FormVis's `agent` SVG, inline and `currentColor`. It is in the shell template, so it is there at first paint. A click dispatches `view.dock` (`SHELL_COMMANDS.dock`), the same command as the menu and Cmd or Ctrl+J. `aria-pressed` follows `data-ft-dock` on `html`: written once at mount, before reveal, and then by the MutationObserver `mountApp` already had for the `dockShown` preference, only when it changes. The "Show the agent dock" switch in Preferences, Agents, Dock is the same `dockShown` preference, kept in `formcite.dockShown` and the engine's look store and applied before the window shows, as before.

`shell.css`: the head grid gains a fourth `var(--ctl-sm)` column; `.fc-sb-live` (appended by `bindStatus` after the button) is placed in column 3 and the button in column 4, so their order holds without moving nodes. The head's end padding drops from 16 to 8 px so brand, version and button fit beside the 78 px inset: measured on a macOS-like page, the name ends at 168 px, the version at 224 and the button spans 232 to 256 in the 264 px sidebar, and the name is not cut; `.fc-brand-name` now ellipsizes if a longer name ever needs it. `.fc-tt-btn` is FormVis's button in FormCite tokens (24 px, `--line-2`, `--surface-1`, `--radius`; pressed: `--accent-line`, `--accent-soft`, `--accent-color`). Checked under CPU 4x: two clicks set `aria-pressed` true then false with `data-ft-dock` open then closed. Before: `grid-template-columns: 20px minmax(0, 1fr) auto; ... padding: 0 var(--space-4);`.

## src/styles/itemlist.css · a click on a row selects it again {#src-itemlist-hidden-rows}

New in v0.15.2 (2026-12-01, EST). The owner added arXiv 2402.06196, saw its row in Items, and the right pane stayed on "No item selected". Cause: the list keeps a pool of row nodes and hides the unused ones with the `hidden` attribute (`ROW` in `ui/itemlist.ts` is built `hidden`, `setHidden(node, !live)` in `paint`), but `.fc-il-head, .fc-il-row { display: grid; }` outranks the browser's `[hidden] { display: none; }`, so every hidden pool row was still laid out, absolutely placed at `top: 0` with no transform, on top of the first real row. Measured in a built window with one item: 55 rows in the pool, all 55 "visible", and Playwright's click on the real row reported `<div hidden role="row" class="fc-il-row"> intercepts pointer events`, so the click selected an empty pool row and nothing loaded. With many items the first screen of rows was covered the same way, the rows lower down were not. Added `.fc-il-row[hidden] { display: none; }`, as `.fc-empty-center[hidden]` already does in `shell.css`. After: one row in the layout, a click selects it and the details load (title, four creators, date, URL, abstract). Nothing else moves: the hidden rows took no room in the flow (absolute) and still take none.

## src/ui/detail.ts, src/io/detail.ts, src/styles/detail.css · the details pane as an inspector, with the paper one click away {#src-detail-inspector-pdf}

New in v0.15.2 (2026-12-01, EST), lead. Standard line 7 asks that a tall stack of panels become a compact inspector with one section at a time. The pane's fields, tags, attachments and notes were one column; they are now five tab pages under a tab row: Info (type, title, creators, date, container, volume, issue, pages, DOI, URL), Abstract (the abstract row, moved out of Info when the rows are built), Tags, Files and Notes. Every page is in the DOM from mount; `showPage` flips `hidden`, `is-on`, `aria-selected` and a roving `tabindex` only, and Left, Right, Home and End move between tabs. Tag, file and note counts sit in the tabs (`fc-dt-tab-count`, a reserved 2ch, so a count never widens a tab). Measured with an arXiv item: pane content 790 of 790 px at 1440 by 900 (no scroll) and 701 of 690 at 1280 by 800; layout shift 0 over five tab switches under CPU 4x.

The head now holds, before Trash: one PDF button and "Open on arXiv". The PDF button reads "Open PDF" when the item has a PDF attachment (opened through the existing `POST /api/library/attachments/{id}/open`, which hands it to FormPDF when installed and otherwise to the system viewer), "Get PDF" when it has an arXiv id but no PDF (`POST /api/library/items/{id}/fulltext/pdf`, then the item reloads), and is held invisible (`is-off`, `visibility: hidden`, disabled) otherwise. "Open on arXiv" calls the new `POST /api/library/items/{id}/open-arxiv` (`backend/app/services/opener.py` `open_arxiv`), which opens the abs page in the system browser, and is held invisible for an item with no arXiv id. Both read `GET /api/library/items/{id}/fulltext` after each paint, aborting an older read when the selection moves. Their boxes are reserved from mount and the PDF text reserves the width of "Getting PDF" (the `::after` trick `.fc-dt-trash-text` uses), so switching items or states moves nothing. A failed download shows in the pane's error line, the details stay and "Open on arXiv" still works. Checked in a built window: 2402.06196 (PDF attached on add) shows Open PDF, Files 1; nature12373 (a DOI) shows neither button; hep-th/9901001 added with `arxiv-pdf` off shows Get PDF, and one click attached it (Recent calls `arxiv-pdf /pdf/hep-th/9901001 200`), after which it read Open PDF and Files 1; Open PDF and Open on arXiv each returned 200 and toasted. `detail.css` passes to the layout role after this commit. Before, quoted: the head was `<span class="fc-dt-status" role="status"></span><button ... class="fc-dt-btn fc-dt-trash" ...>`, with `.fc-dt-head { ... justify-content: space-between; ... }`; the fields, then `<section class="fc-dt-sec fc-dt-tags-sec"><h3 class="fc-dt-sec-title">Tags</h3>`, Attachments and Notes sections followed one another.

## src/ui/app.ts, src/styles/shell.css, src/ui/traffic-lights.ts · the agent and gear buttons at the far right of the top bar {#src-topbar-icon-btns}

New in v0.15.2 (2026-12-01, EST), topbar. The owner: the agent button sat in the sidebar head next to the version and there was no gear; the Form shell standard (line 1) puts both at the far right of the top bar as FormPortal does. Supersedes #src-agent-button for the button's place and look.

Markup (`SHELL` in `app.ts`): the top bar gains a third child after `.fc-tools` (where `mountAdd` puts Add), `<div class="fc-tb-icons">` holding `button.icon-btn.fc-tb-dock[data-dock-toggle][aria-pressed]` and `button.icon-btn.fc-tb-prefs[data-prefs-open][aria-haspopup="dialog"][aria-expanded="false"]`, in FormPortal's order (agent first, gear last). Both SVGs are FormPortal's, byte for byte: the robot from `fp75/frontend/index.html` line 38 and the gear from line 59, `class="ic"`, 24 viewBox, stroke 1.7, `currentColor`. They are in the shell template, so they are there at first paint and nothing is inserted later. The agent button keeps the 0.15.1 wiring (click dispatches `view.dock`; `aria-pressed` follows `data-ft-dock` through the same observer); the gear dispatches `app.preferences`, whatever the prefs role makes that open. The sidebar head now holds only the icon, the name and the `.fc-sb-live` dot and version. `data-tauri-drag-region` is on the sidebar head, the top bar, its title and both tool groups, as FormPortal's `.top` and `.top-tools` have it, so the window can be dragged by its top strip when the in-window menu bar is hidden (the macOS default); the attribute only acts on the element itself, so the buttons stay clickable.

CSS (`shell.css`): the top bar grid goes from `minmax(0, 1fr) auto` to `minmax(0, 1fr) auto auto`. `.fc-tb-icons` is a flex row with FormPortal's 6 px gap (`--space-1h`); Add to the agent button is the top bar's existing 12 px column gap, as FormPortal's search to tools gap. `.fc-topbar .icon-btn` is FormPortal's rendered `.top .icon-btn` (measured in headless Chrome on FormPortal's own CSS: 30 by 30, 1 px `--fp-edge-2` border, 7 px radius, `--fp-raise`, `--fp-ink-2`, 16 px icon) in FormCite tokens: `--line-2`, `--surface-1`, `--text-secondary`, `--icon`. Hover: FormPortal's `.icon-btn:hover` in `main.css` is outranked by `portal.css`'s later `.top .icon-btn` of equal weight, so its top-bar buttons do not change on hover (measured: same background and colour); FormCite matches that and adds no hover rule. Focus: FormPortal's `:focus-visible` is 2 px solid accent, offset 2 px, so `.fc-topbar .icon-btn:focus-visible` overrides FormCite's 1 px inset ring for these two. Pressed (dock open): 0.15.1's `--accent-line`, `--accent-soft`, `--accent-color`. The head reverts to its 0.15.0 grid and padding. Removed, quoted: `<button type="button" class="fc-tt-btn fc-sb-dock" title="Agents" aria-label="Agent dock" aria-pressed="false">${icon('agent', 16)}</button>`; `grid-template-columns: 20px minmax(0, 1fr) auto var(--ctl-sm); ... padding: 0 var(--space-2) 0 var(--space-4);`; `.fc-sb-head > .fc-sb-live { grid-row: 1; grid-column: 3; }`; `.fc-tt-btn { ... width: var(--ctl-sm); height: var(--ctl-sm); ... }`, `.fc-tt-btn:hover { ... }`, `.fc-tt-btn[aria-pressed="true"] { ... }`, `.fc-sb-head > .fc-sb-dock { grid-row: 1; grid-column: 4; }`.

Traffic lights: the pre-paint in `index.html` and the two inset rules are unchanged (78 px on the head when `data-fc-menubar="native"`, on the in-window bar when `"window"`, none when `data-fc-lights="full"`). `watchTrafficLights` now also asks once at start, so a window restored straight into full screen drops the inset without waiting for a resize; when it is not full screen the answer equals the pre-paint value and nothing is written.

Checked in a production build served by the engine, headless Chrome, CPU 4x, with a stand-in macOS shell (`MacIntel`, a stub `__TAURI_INTERNALS__` whose menu calls succeed): native menus, in-window bar 0 px; head padding 78, icon 78 to 98, name 106 to 192, version 200 to 248 of 264; top bar Add 1278 to 1350, agent 1362 to 1392, gear 1398 to 1428 at 1440 by 900 (1202 and 1238 at 1280 by 800), all 30 by 30 at y 7. Button, Cmd+J and View, Agent Dock each opened and closed the dock with `aria-pressed` following; the gear opened Preferences, which has Agents and "Show the agent dock". Full screen: inset 78 to 16 and back. Layout shift 0 on load, on both dock toggles and on opening Preferences, in dark and light.

## src/ui/menus.ts, src/ui/native-menu.ts · on a Mac the menus stay in the menu bar, never a second bar in the window {#src-menus-mac-only-bar}

New in v0.15.2 (2026-12-01, EST). The owner's 0.15.1 Mac app showed Tauri's own default menu bar (FormCite, File, Edit, View, Window, Help: no Library, so none of FormCite's menus) and, under the traffic lights, the in-window row FormCite File Edit View Library Window Help. On a Mac the page can show that row in only two ways: the person turned on View, Menus in Window (`formcite.menusInWindow` is `'1'`, written by the shell pref or by the pre-paint from the engine's `window-look.json` `menus: "window"`; the default is `bar`, unchanged), or `mountMenus`'s catch after `NativeMenus.build()` rejected. With the default stored, it was the catch: the system menu bar was never replaced, which is what a rejected build leaves, and the catch then set `data-fc-menubar="window"`, which opens the 0 px row to 40 px after first paint (a layout shift as well) and mounted the in-window bar. The 0.15.1 commits did not touch the menu modules or `wantsNativeMenus()`; the `data-fc-lights` pre-paint only made the row start at 78 px, so it reads as sitting under the traffic lights. One failing `plugin:menu|new` call was enough to reject the whole build, because every item was awaited in one `Promise.all` with no catch. Which call the real shell refused cannot be seen from Linux; the stand-in bridge accepts every payload the module sends (see below).

FormVis's rule is followed: on macOS a failed build never brings the in-window bar (`ui/native-menu.ts` there: `native.build().catch(() => undefined)`). Here the catch logs the error and binds the page's own `Mod+` keys (`bindKeys`, invisible), so the shortcuts still work under the system's default menu; `data-fc-menubar` stays `native` and the row stays 0 px. Before, quoted: `void native.build().catch(() => { document.documentElement.dataset.fcMenubar = 'window'; new MenuBar(host, src, IN_WINDOW); bindKeys(src); });`. In `NativeMenus.build`, each item now goes through `make`, which wraps the old body (renamed `create`) in a catch: an item the shell refuses is left out and logged, and the rest of the menu bar is still set, as FormLedger and FormVis already do for an accelerator Tauri cannot read. The app menu's fixed items (About, Services, Hide, Hide Others, Show All, Quit, separators) go through the same kind of catch (`fixed`) and are created together in order with one `Promise.all` instead of one after another. Before, quoted: `const make = async (spec: MenuItem): Promise<unknown> => {` and `const app = await api.Submenu.new({ text: 'FormCite', items: [` `await api.PredefinedMenuItem.new({ item: { About: { name: 'FormCite', version: VERSION, ... } }, text: 'About FormCite' }),` `await api.PredefinedMenuItem.new({ item: 'Separator' }),` `...((await Promise.all(this.appMenu.map(make))).filter(Boolean)),` then one `await api.PredefinedMenuItem.new({ item: ... })` each for Separator, Services, Separator, Hide, HideOthers, ShowAll, Separator, Quit, `] as never[] });`.

Checked (verified under throttling, CPU 4x, headless Chrome at 1440 by 900, a production build of this tree served statically, no engine) with a stand-in macOS shell: `navigator.platform` `MacIntel` and a stub `__TAURI_INTERNALS__` that checks each `plugin:menu|new` payload the way the shell's types do (predefined names, `text` a string, `checked` a boolean for check items, children by resource id) and records `set_as_app_menu`. Default: `data-fc-menubar` `native`, the bar host 0 px in every frame sampled from the first, no `.fc-menubar` buttons, and the menu set holds FormCite, File, Edit, View, Library, Window and Help with every item and its accelerator (Preferences CmdOrCtrl+,; Library's four item commands off with nothing selected; Menus in Window a check item, off). The stub's Preferences item opened the Preferences dialog; its Duplicates item switched the view. Set refused: no bar in the window, host 0 px, the error logged. One item refused (Services): the rest of the menu set. `formcite.menusInWindow` `'1'`: the in-window bar with Window, 40 px from the first frame, no system menu call. Plain browser (Linux, Windows): the in-window bar, 40 px. Not checked: a real Mac, so which shell call failed for the owner is not known; that the native About panel and the predefined Edit and Window items behave on macOS.

Enabled state: the Library menu's item commands (`ITEM_COMMANDS`) are enabled only while an item is selected, in the system menu and the in-window bar alike (before, they were always enabled and did nothing without a selection), and the system menu refreshes on the library's `selected` event as well as on pointer, key and focus. Before, quoted: `enabled: (id) => { const b = BUILT_IN[id]; if (b) return b.enabled ? b.enabled() : true; return isEnabled ? isEnabled(id) : true; },`.

Unchanged: `MENUS` is the one list for both bars; the system menu adds the app menu (About as the native panel with version and licence, Home, Preferences with Cmd+,, Services, Hide, Hide Others, Show All, Quit) and the in-window bar adds its FormCite menu; Edit and Window items are Tauri predefined items, so text fields get the standard selectors without the Rust `text_edit` call FormVis needs for its own Edit commands. Windows and Linux keep the in-window bar. View, Menus in Window is a check item on macOS only and applies at the next start. No Rust file changed.

## src/ui/preferences.ts, src/styles/preferences.css, src/ui/connections.ts · Preferences floats over the window as FormVis's dialog with the wire {#src-prefs-floating-dialog}

New in v0.15.2 (2026-12-01, EST), prefs. The owner: 0.15.1's Preferences opened as a page in the main view (a `.fc-pane.fc-view[data-pane="preferences"]` holding the rail and one card side by side), where every other Form app floats it over the window. Standard line 2. Supersedes the page layout of 5d4bc97; the section content is unchanged.

Ported by hand from FormVis 2.9.0 (`ui/app-dialogs.ts` 829 to 880 and 1026 to 1110, `ui/dialogs.ts` the scrim, Esc and pointerdown-outside, `styles/dialogs.css` 155 to 194) and checked against FormPortal's `extensions/prefs/index.ts`, which keeps the `cv-prefs-*` names in its own app; FormCite keeps them too for the shell (scrim, frame, head, rail, nav, rail tabs, fold, wire, port, pages, foot) so the Form apps share one vocabulary, and the section content keeps its `fc-pr-*` classes. `mountPreferences(engine)` builds the dialog once, hidden, into `#overlay-root`; `openPreferences(section?)` shows it. The frame is FormVis's: `margin-left: 240px`, `width: min(840px, 100vw - 280px)`, `height: min(86vh, 780px)`, the rail absolutely placed `right: calc(100% + 28px)`, 232 px (76 px folded, kept in `formcite.prefsRailCollapsed`), so the rail's left edge is never left of the window. The wire is FormVis's `drawWire`, run in one `requestAnimationFrame` (`queueWire`) on open, on a section change, on fold, on the frame's ResizeObserver and on window resize: from the active tab's right edge along a trunk in the gap to the port at the head's bottom edge; only the two paths' `d` and the port's `transform` are written, and only when they change. One section is shown at a time, as in 0.15.1 (`hidden` on the other cards, roving `tabindex`, arrows, Home and End), so FormVis's scroll spy and card folding are not ported.

Open, close, keys: the gear (`[data-prefs-open]`, whose `aria-expanded` follows), the sidebar's Preferences item, Cmd/Ctrl+, and the app menu's Preferences item all run `app.preferences`, whose hook is now `openPreferences()`. The sidebar branch in the nav click of `connections.ts` dispatches it instead of switching the view, so the main view stays where it was; `'preferences'` leaves `ViewId`. Esc, the close box, Done and a pointerdown on the dimmed window close it; focus goes to the active tab on open and back where it was on close; Tab and Shift+Tab cycle inside the frame (rail included) and a `focusin` outside pulls focus back while open; keys inside do not reach the window's shortcuts. FormVis 2.9.0 and FormPortal have no open or close animation in their source (FormVis toggles `hidden`, FormPortal calls `showModal`), so the one here is opacity on the scrim and opacity plus `translateY(8px)` on the frame, 160 ms in and 120 ms out, transform and opacity only; the close waits for the scrim's `animationend`, or hides at once when no animation runs. z-index: the scrim `--z-modal`, rail tabs and fold `--z-raised`, wire `--z-base`, port `--z-sticky`, all inside the scrim. Removed, quoted: `.fc-pr { ... display: grid; grid-template-columns: var(--fc-pr-rail-w) minmax(0, var(--fc-pr-dlg-w)); ... }`, `.fc-pr-dlg { display: grid; grid-template-rows: 44px minmax(0, 1fr); ... }`, the `@media (max-width: 1180px)` icon-only rail, `<div class="fc-pr-dlg" role="group" aria-labelledby="fc-pr-title">`, and the `engine.library.events.on('view', ...)` that loaded Network and Libraries when the page was shown (now on open). The dock hint reads "the agent button at the top right".

Checked (verified under throttling, CPU 4x, headless Chrome, a production build served by the engine, dark at 1440 by 900 and light at 1280 by 800): Ctrl+,, the gear, the sidebar item and FormCite, Preferences in the in-window menu each open it with the view unchanged; each of the five rail tabs shows its card alone and moves the wire (tab centre y 37, 81, 125, 169, 213; port fixed at 45), frame rect unchanged; Network lists the 9 services and Recent calls, Libraries lists the library; 80 Tab and Shift+Tab presses stayed inside; Esc, outside and Done close it and `aria-expanded` returns to false. Layout shift: 0 on load, open, close and every section switch; the only entry is the fold toggle (rail width, `hadRecentInput` true). Not checked: the Menus section, which shows on a Mac desktop only, and a real Mac window.

## src/ui/app.ts, src/styles/shell.css · the in-page Preferences view leaves the shell {#src-shell-prefs-dialog}

New in v0.15.2 (2026-12-01, EST), topbar, at the prefs role's request. Preferences is now a dialog that `mountPreferences(engine)` mounts into `#overlay-root` (#src-prefs-floating-dialog above), so the shell no longer has a page for it. `app.ts` imports `openPreferences`, which the `preferences:` hook (the gear, Cmd or Ctrl+, and the menus) already calls; `mountPreferences` loses its host argument. Removed, quoted: `<span data-v="preferences">Preferences</span>` from `.fc-tb-title`; the pane `<section class="fc-pane fc-view" data-pane="preferences" aria-label="Preferences"><h2 class="fc-pane-head">${icon('sliders', 14)}<span>Preferences</span></h2><div class="fc-pane-body" data-mount="preferences"></div></section>`; `mountPreferences(engine, at('preferences'));`; and in `shell.css` the selectors `.fc-panes[data-view="preferences"] .fc-tb-title > [data-v="preferences"]` and `.fc-panes[data-view="preferences"] > .fc-view[data-pane="preferences"]`, the rest of both rules kept. Nothing on screen moves: the removed pane was `display: none` outside its own view.

## src/ui/start.ts, src/ui/itemlist.ts, src/ui/duplicates.ts, src/ui/trash.ts, src/ui/titles.ts, src/styles/itemlist.css, src/styles/detail.css, src/styles/review.css, src/styles/home.css · every view fits and none is an empty rectangle {#src-views-line-7}

New in v0.15.2 (2026-12-01, EST), layout. This is standard line 7. On the owner's MacBook Air, Items showed one row beside a large pane that said only "No item selected." Duplicates, Trash and Needs a title put one grey sentence under their bar and left the rest of the sheet blank. Home scrolled by 60 px at 1280 by 800, and so did the details pane, by 11 px.

Empty states (`ui/start.ts`, new): one `.fc-start` block holds an icon, a title, a line of text and the main actions. The actions are Add by identifier, Import a file and Choose a PDF, the same three as Home's hero, with the hint "Paste an arXiv id such as arXiv:2402.06196, a DOI, an ISBN or a PubMed ID". There are three uses:
- `DETAIL_START`, which topbar put in the app.ts SHELL (e1c5ffd). Its root keeps `fc-empty fc-empty-center`, so `mountDetail` hides and shows it as before.
- The list's block, which `mountItemList` builds. It replaces the SHELL's one-line `<p>` before `revealApp`, so nothing changes after first paint.
- `reviewStart` in Duplicates, Trash and Needs a title, with Open Items, plus Import a file in Needs a title.

The list block has three texts (library empty, collection or Unfiled empty, no search match), and the details block has two (nothing selected, list empty). Each text sits in the same grid cell (`grid-area: 1 / 1`), and only `visibility` changes, so a block's size never depends on its state. `mountItemList` sets `.fc-panes[data-fc-list="empty"|"some"]`. While the list itself shows the actions, the details block shows what can be pasted (arXiv, DOI, ISBN, PubMed, files) in place of a second copy of them. These forms are the ones `backend/app/lookup/guess.py` accepts. One `bindStart` listener on `.fc-panes` runs every `[data-start]` button and `.fc-start-pick` input, and opens the add panel the way `ui/home.ts` does.

Removed, quoted:
- `itemlist.ts`: `const empty = host.querySelector<HTMLElement>('.fc-empty');` and `if (empty) { empty.classList.add('fc-il-empty'); setHidden(empty, true); scroll.append(empty); }`, and in `reset`, `if (empty) { setText(empty, lib.query ? 'No items match this search.' : 'No items here yet.'); setHidden(empty, total > 0); }`.
- `duplicates.ts`: `showNote(groups.length || quiet || !loadedOnce ? '' : 'Nothing here. Items that share a DOI, or a title, year and first creator, would be listed.');`.
- `trash.ts`: `showNote(items.length || quiet ? '' : (loadedOnce ? 'Nothing here. Items you move to the trash wait here until you delete them for good.' : ''));`.
- `titles.ts`: `if (!items.length && loadedOnce) showNote('Nothing here. Imported entries without a title wait here until you give them one.');`.

The note line itself stays for loading and errors.

Split and fit:
- The list's columns now follow the list's own width, through a `fc-list` container query, in place of the window width. Removed, quoted from `itemlist.css`: `@media (max-width: 1250px) { .fc-il { --il-col-creator: 120px; --il-col-type: 0px; --il-col-added: 100px; } .fc-il-head > :nth-child(4), .fc-il-row > :nth-child(4) { visibility: hidden; padding: 0; overflow: hidden; } }`. Under 700 px the Type column folds; under 560 px, Added does too. At 1440 the split is 748 by 420, with all five columns. At 1280 it is 624 by 384: Type folds and the title gets about 330 px, where it had about 200.
- The detail tabs share the row (`flex: 1 1 auto`, padding `--space-1h`). Before, `.fc-dt-tabs` had `gap: var(--space-1)` and each tab `padding: 0 var(--space-2)`, so at 384 px "Notes" was cut off.
- Below 860 px of height, the creators box goes from 144 to 120 px, and Home's padding and gaps go to `--space-4`.
- While the details empty state shows, its pane body is `overflow: hidden`, so the hidden inspector under it cannot scroll it.

Checked (verified under throttling, CPU 4x, headless Chrome, production build served by the engine, the urban-heat demo and an empty library, 1440 by 900 and 1280 by 800, dark and light):
- Items, the details pane, Home, Duplicates, Trash and Needs a title have scrollHeight equal to clientHeight.
- The layout shift is 0 on load, on each view switch, on selecting an item, on each detail tab and on selecting another item. A probe shift was caught, so the observer was live.
- Each start button opens the add panel on the right tab, Choose a PDF opens a multi-file chooser, and Open Items goes to Items.

Not in these files: the sidebar's Collections and Tags still scroll (1017 px of content in 692 at 1280 by 800). Fixed next, in #src-side-fold.

## src/ui/side.ts, src/styles/side.css · the navigation stays put, Collections and Tags fold and scroll on their own {#src-side-fold}

New in v0.15.2 (2026-12-01, EST), layout, assigned by the coordinator. This is standard line 7. With the 260-item demo, the whole sidebar was one scroll of 1017 px in 692 (1280 by 800), so scrolling down to the tags took the navigation (Home to Preferences) off screen.

Now:
- `.fc-side > .fc-pane-body` is a flex column with `overflow: hidden`, and `.fc-nav` is `flex: none`, so the navigation never scrolls.
- The Collections and Tags sections share what is left (`flex: 0 1 auto`, so the share goes by content). Each scrolls inside its own `.fc-side-scroll` and keeps at least its head and three rows.
- At mount, before `revealApp`, `mountSide` wraps each section's content in that region. It turns the head into a disclosure button (`.fc-section-toggle`, `aria-expanded`, `aria-controls`), FormVis's panel-head pattern: a chevron turned -90 degrees when shut.
- The open state is saved in `localStorage` under `formcite.side.open` and applied at mount, so first paint already has it. A shut section gives its height to the other one.

Tags are a wrapping row of chips: the name and a fixed 30 px count slot, no icon, and the chip style of the details pane's tags.
- On hover, rename and delete take the place of the count, in an opaque overlay of the same width, so nothing moves.
- Rename covers the chip's whole line from inside the list: the row is `position: static; contain: none`, the input keeps its inline static position for its top, and `left` and `right` place it against the list.

Removed, quoted: `.fc-side-tags { max-height: calc(var(--fc-side-row-h) * 12); overflow-y: auto; overscroll-behavior: contain; }`. The section's own region replaces that inner 12-row scroll. `.fc-section > .fc-side-msg` no longer matches anything. The message's indent moved to `.fc-side-scroll > .fc-side-msg`.

Checked (verified under throttling, CPU 4x, headless Chrome, production build served by the engine, urban-heat demo, 1440 by 900 and 1280 by 800, dark and light):
- The sidebar body is 792 of 792 and 692 of 692. The nav top stays at 84 after scrolling Tags to the end and clicking the last tag.
- Collections shows 272 of 336 px and Tags 182 of 228 at 1440; Collections 213 of 336 and Tags 141 of 228 at 1280. With Collections shut, Tags shows all 228.
- Shut stays shut after a reload. Layout shift is 0 on load and on reload with a section shut. The only entry is opening a section by hand (0.017 to 0.019, `hadRecentInput` true), where the other section moves by design.

## src/styles/itemlist.css, src/styles/side.css · the dock opens and closes with no layout shift {#src-dock-zero-shift}

New in v0.15.2 (2026-12-01, EST), lead, taken over from layout for verify's V1 (standard line 6). Verify measured a layout shift on every toggle of the agent dock on Items, from three sources:
- **The details pane's empty state re-centred** in the shorter pane: `.fc-start` used `place-items: center`, so `.fc-start-box` moved from y 299 to 159. Shifts of 0.027 to 0.039. It now sits at the top with fixed padding: `place-items: start center; align-content: start; padding: var(--space-8) var(--space-4) var(--space-6)`.
- **The list's empty error line moved with the list's bottom edge:** `.fc-il-error` is bottom-anchored and painted even when empty (0.002 to 0.005, already in 0.15.1). It is now `visibility: hidden` while empty (`.fc-il-error:empty`), so it neither paints nor counts.
- **The sidebar's Collections and Tags were re-shared** when the dock shortened the sidebar, because each `.fc-side-pane > .fc-section` was `flex: 0 1 auto`, and the Tags section moved (0.002 to 0.010). Each section now has a fixed size, `flex: none`, with its height capped at the head plus six rows (204 px). Content past that scrolls inside the section, as before, and the dock covers the sidebar's foot instead of reflowing it.

Measured with verify's script `/tmp/fc152v/dockcls.py` on a build of this tree, CPU 4x, stand-in macOS shell, urban-heat demo, at 1440 by 900 and 1280 by 800, with nothing selected, an item selected and Home: 0 on every open and every close. The sidebar fits at both sizes: the pane body is 832 of 832 and 732 of 732. The sections start at y 309 and 513, 204 px each, and Collections (336 in 168) and Tags (228 in 167) scroll inside.

Before, quoted:
- `.fc-start { ... display: grid; place-items: center; padding: var(--space-6) var(--space-4); ... }`
- `.fc-side-pane > .fc-section { flex: 0 1 auto; ... }`

## src/styles/preferences.css · Preferences shows and hides at once, as in FormVis {#src-prefs-no-animation}

New in v0.15.2 (2026-12-01, EST), by the lead on the coordinator's decision, in the prefs role's file. FormVis 2.9.0, FormPortal and FormLedger 0.15.1 have no open or close animation on their dialogs. The prefs role had added a 160 ms fade-and-rise in and a 120 ms fade-out, and these are removed, so the dialog appears and disappears in the same frame.

`ui/preferences.ts` is unchanged. Its `close()` already calls `finish()` at once when `scrim.getAnimations()` is empty, and the `is-closing` class is now only a flag that no rule styles.

Checked on a build of this tree with CPU 4x and the stand-in macOS shell. The gear showed the dialog at opacity 1 with no running animations 30 ms after the click. Esc hid it within 30 ms, and so did a click outside. Layout shift was 0.

Removed, quoted:
- `animation: cv-prefs-scrim-in 160ms var(--ease-glass) both;` on `.cv-prefs-scrim`;
- `.cv-prefs-scrim.is-closing { pointer-events: none; animation: cv-prefs-scrim-out 120ms ease-in both; }`;
- `.cv-prefs-scrim > .cv-prefs-dlg { animation: cv-prefs-dlg-in 160ms var(--ease-glass) both; }`;
- `.cv-prefs-scrim.is-closing > .cv-prefs-dlg { animation: cv-prefs-dlg-out 120ms ease-in both; }`;
- the four `@keyframes`, `cv-prefs-scrim-in`, `cv-prefs-scrim-out`, `cv-prefs-dlg-in` and `cv-prefs-dlg-out`.

## src/io/changes.ts, src/engine/live.ts, src/engine/library.ts, src/engine/itemlist.ts, src/ui/itemlist.ts, src/main.ts, src/styles/itemlist.css · the window shows changes made outside it, in place {#src-live-feed}

The owner saw nothing of 30 items, their tags and a new collection that Claude Code made from the dock until a full quit and reopen. The panes already knew how to patch themselves (`items:added` places single rows by position, `collections:changed` and `tags:changed` patch the sidebar by key, `item:changed` refreshes one row and a quiet detail reload); nothing ever told them about changes made elsewhere. The engine now streams its `changes` table (see backend `#app-changes-feed`) and `engine/live.ts` turns each batch into those same notices, so no pane grew a second update path.

**Why fetch and not EventSource.** EventSource cannot send headers, and the window key travels in `x-formcite-window-key` on every call. `io/changes.ts` reads the same text/event-stream body through `fetch` and a `TextDecoderStream`, so the feed is authenticated exactly like the other calls and no ticket or key in a URL is needed.

**Coalescing.** A batch settles for 120 ms after its last message and never waits more than 600 ms, then becomes one notice of each kind: ids are folded into sets, and an id that was added and then removed in one batch cancels out. Measured with 30 bearer-token adds and 30 tag writes in 576 ms at 4x CPU throttling: 7 page reads of the list, zero pool nodes added or removed (MutationObserver on the spacer), no layout-shift entries.

**Scope.** Filing into the collection on screen, or tagging with the tag on screen, adds the rows; the opposite removes them; filing anything takes it out of Unfiled and unfiling may bring it back (the position check skips an id that does not match). Deleting the collection or tag on screen returns to All items, as a click would. More than 40 changed items in one batch, a stale answer, or a reconnect after falling behind calls `Library.stale()`: one re-read of the list around the rows in view, the sidebar and the open item, keeping scope, search, sort and selection.

**Scroll anchor.** `ItemListModel.refresh()` loads the page around the first row in view (the `near` index `ensure` records) instead of page 0, so a burst over `INSERT_MAX` no longer leaves a scrolled list showing pending rows while page 0 loads. The list remembers the first row in view and its offset on every paint; after an add, remove, restore or stale re-read it puts that row back at the same offset by moving `scrollTop` by whole rows. At the top of the list (`scrollTop` 0) new rows simply appear, which is the point. Scope, search, sort and library changes clear the hold so they never jump to an old row. Measured: scrolled to 1500 px with a row selected, 30 agent adds moved `scrollTop` 1500 to 2340 (30 rows of 28 px) and the anchor row and the selected row stayed at 197 px and 309 px on screen.

**The agent highlight.** Rows from an `item.add` the window did not make (an agent token, MCP, the command line, an import) get `is-agent` for six seconds: an inset 2 px accent edge and the accent wash as an inset box-shadow that fade over the last 60%. A box-shadow never changes the row's box, so the highlight cannot shift anything; under reduced motion it steps off instead of fading. It stays quiet with no badge or toast, since the dock already shows what the agent did.

**Echo.** The engine drops the window's own rows from every batch, so a tag added in the details pane or an item added by identifier is applied once by the code that made it, never again by the feed. Even an echo would be harmless: `insert` skips ids already in the list and `refreshOne` repaints identical text without touching the DOM.

**Where it starts.** `main.ts` starts the feed beside `mountParity`, and `LiveFeed.run` awaits `loadWindowKey()` itself. That call shares the claim `ui/app.ts` already began, so the launch code is spent only once, and with no key the feed never opens. It first sat in `start()` in `ui/app.ts`, but that file's other hunks belonged to the reader and stayed uncommitted, so the committed tree never opened the feed (fc-verify V1).

**Gap at start.** The list loads before the feed opens (the feed waits for the window key), and the first hello starts from the engine's latest sequence. To cover a write landing in between, the first hello calls `Library.stale()` once; with nothing changed, the re-read writes the same text into the same rows and touches no DOM.

## src/ui/collections.ts, src/io/collections.ts · collection commands an agent can run {#ui-collection-commands}

New in v0.16.0 (2026-12-02 EST, agent `fc-agent`). In the owner's dock session `window_commands` with "collection" answered nothing. Three commands now live in `ui/collections.ts`, registered by one call after `registerItemCommands` in `app.ts`, and fc-parity's `ui/parity.ts` describes them for the bridge: `collection.new` (no arguments: the sidebar's own name field, as the File menu and Mod+Shift+N always did; with `{ name, parent }`: made through the engine and shown at once), `collection.add-selection` (`{ collection, item? }`, the selected item when `item` is left out; the window selects one item at a time, so "selection" is that one) and `collection.show` (`{ collection }`, sets the list's scope and switches to Items). A collection is named by id or exact name, case ignored; two with one name refuse and ask for the id. After a change the commands call `collectionsChanged` and `itemChanged`, so the sidebar counts and the details pane patch in place like any other edit; nothing is rebuilt. `io/collections.ts` holds the one new call, `POST /library/collections/{id}/items`, which the window had no caller for. The change feed drops the window's own writes as echoes, and `collectionsChanged` and `itemChanged` refresh only the sidebar and the details pane, so adding into the collection on screen left the list empty (found by fc-parity). When the shown scope is that collection the command now also calls `itemsAdded([item])`, and the list's `insert` places the row (or re-reads an empty list). Checked in headless Chromium at 4x CPU throttling: the empty collection on screen gained its row, the status bar read 1 item, layout shift 0.

## src/engine/bridge.ts, src/io/bridge.ts, src/ui/parity.ts · every window action is a command an agent can run {#ui-agent-parity}

New in v0.16.0 (2026-12-02 EST, agent `fc-parity`). The owner's rule is that an agent can do in FormCite what a person can. Data changes have headless MCP tools (`backend/HASHOUT_LOG.md`, `#app-agent-parity`); this is the window half: what a person does with menus, buttons, right-click menus and Preferences.

**Commands, not clicks.** The window already had a command registry, so the bridge runs registry commands and nothing else. `describeCommand(id, spec)` gives an offered command its typed arguments (`string`, `number`, `integer`, `boolean`, with `enum` and `required`), whether it writes, its group, and an `adapt` for commands whose `run` takes another shape (the item commands take a bare id). A command that is not described is not offered, so a new command is private until someone decides an agent may run it. `edit.*`, `connections.*`, `engine.*`, `network.*`, `service.*` and `window.close` are dropped even if described (reasons in the backend entry).

**What a run answers.** `run` returns nothing, and many actions finish asynchronously, so `runBridged` waits a short `settle` (250 ms by default, more for the reader and library switches) and answers the window's state: view, scope, search, sort, selection and counts, plus a `said` line where a command has more to report (the reader's page and match count are read from its own page box and match counter). The agent learns what the person now sees without a second call.

**Where parity.ts drives the DOM.** A few actions exist only as a pane's own controls with no function to call from outside: the Add dialog, Preferences' close button, and the reader's page box, find bar and Back button. There `parity.ts` presses the same control a person would, through its class name, so the person sees the identical steps, and each such command is registered only when no command of that id exists (the reader may register its own later; `mountReader` runs first). Everything else calls the engine models directly (`Library.setQuery`, `setSort`, `setScope`, `select`, `chooseTheme`, `setShellPref`).

**Revealing an item.** `item.select` selects through `Library.select` and then asks `GET /library/rows/{id}/position` for the row's index under the current scope, search and sort, and scrolls the list there only when the row is off screen, so a visible row never moves.

**Mounted from main.ts.** `mountParity(engine)` runs after `mountApp` so every command `app.ts`, `menus.ts`, the reader and the collection commands register exists before it describes them; it sits in `main.ts` because `ui/app.ts` carried other roles' uncommitted hunks.

**The poll.** `io/bridge.ts` waits for the window key, publishes the offered commands (again whenever their ids change or a call failed) and long-polls `GET /api/window/commands/next?wait=20`; a failure backs off 1, 2, 5, then 10 s. One run at a time, in order, which is how a person acts too.

**Checked** in headless Chromium against a `vite build` served by the engine (details and the list of commands driven in the backend entry): every view, `item.select`, `list.search` (and clearing it with no text, fixed in a6d869f), `list.sort`, `list.scope` tag and all, `item.view`, `reader.page`, `reader.find`, `reader.close`, `prefs.open`, `appearance.mode`, `prefs.close`, `add.identifier`, `add.close`, `library.use`, the three collection commands. `npm run check` and `npm run build` pass.

## src/engine/reader.ts, src/io/reader.ts, src/ui/reader.ts, src/ui/reader-view.ts, src/styles/reader.css, vite.config.ts · the paper reader inside the window {#ui-paper-reader}

The owner: "you can open a pdf of the research papers yes BUT there needs to be a view paper IN APP that lets the user actually see the paper like they would outside of the app". Until 0.15.2 Open PDF went to `POST /attachments/{id}/open`, which handed the file to FormPDF or the system viewer.

**A view, not a tab or a dialog.** FormCite's main area already swaps whole views by `data-view` on `.fc-panes` (Duplicates, Trash, Needs a title), so the reader is one more such view, `reader`, that covers columns 2 to the end and keeps the sidebar. Back (and Esc) returns to the view it came from. It needs no nav item: it is reached from an item. The top bar title reads Paper; the paper's own title sits in the reader's bar.

**Why PDF.js's viewer component and not a hand-made page loop.** `pdfjs-dist/web/pdf_viewer.mjs` exports `PDFViewer`, `PDFLinkService` and `PDFFindController`. `PDFViewer` already renders only the pages near the viewport, keeps a small cache of rendered pages (10 here, counted by `canvas.width > 0`), draws at `devicePixelRatio`, adds a detail canvas past the canvas size cap, and handles touch pinch. The find controller highlights in the text layer. Writing these again would be worse. What the component lacks is the app around it: the bar, thumbnails, the outline, Ctrl-wheel zoom, print and download, which `reader.ts` and `reader-view.ts` add.

**Load order.** `pdf_viewer.mjs` reads the core library from `globalThis.pdfjsLib`, which `pdf.mjs` sets when it runs, so `reader-view.ts` imports `pdfjs-dist` before the viewer. The whole module, with `pdf_viewer.css`, is a dynamic import from `reader.ts`, so the 620 kB chunk and 230 kB of CSS load when the first paper opens, not at launch.

**No network.** The worker is `pdf.worker.min.mjs?url`, a hashed local asset. CMaps, standard fonts, the wasm image decoders and the ICC profile are fetched by URL, so `vite.config.ts` gains a plugin that serves them from `node_modules/pdfjs-dist` under `/pdfjs/` in development and copies them into `dist/pdfjs/` at build. QuickJS is skipped: the reader runs no PDF scripts (no scripting manager, `enableXfa: false`). Checked: the Playwright runs below requested nothing outside the engine's origin.

**The bytes** come from `GET /api/library/attachments/{id}/file` with the window key in `httpHeaders`; PDF.js fetches with them and uses HTTP ranges, which Starlette's `FileResponse` answers.

**Thumbnails.** Each page gets a fixed box with the first page's aspect ratio and the canvas inside with `object-fit: contain`, so a page of another size never moves the list. They are drawn one at a time as they come within 300 px of view, into an offscreen canvas then copied, and only the latest 60 keep their pixels (older ones go back to `width = 0`), so a long paper's sidebar stays small.

**Remembered.** `formcite.reader.spots` keeps `{page, scale}` for the 300 most recent attachment ids; `formcite.reader.prefs` the sidebar, its tab and dark pages. The spot is saved 250 ms after the page or zoom settles, and only once the paper is ready, so the page 1 PDF.js reports while it lays out never overwrites the saved page.

**No shift, no flash.** Every bar control has a fixed width (page box 5ch, count 7ch, zoom list 104 px, match count 11ch). The find bar floats over the pages. The loading veil is always in the layout and fades in only after 220 ms, so a fast open shows nothing in between. Pages stay `#fff` in both themes; dark pages is a CSS filter on `.canvasWrapper`, so turning it on re-renders nothing.

**Keys.** The reader listens on `window` in the capture phase while its view is shown, so Cmd or Ctrl+F, P, S, +, - and 0 reach it before the menus' `edit.find` binding and the browser's own zoom, find and print. Plain keys skip text fields.

**Links.** Outside links keep `target=_blank` in the browser build. In the desktop shell a new window cannot open, so a click goes to `POST /api/library/open-url`.

**Print** renders each page at 150 dpi into a PNG, places the images in a `.fc-rd-print` element on `body`, and `@media print` hides everything else; the images and object URLs go at `afterprint`. **Download** saves `getData()` as a blob under the attachment's name.

**Checked** in headless Chromium (Playwright, `PLAYWRIGHT_BROWSERS_PATH=/tmp/rp-pw`, device scale 2, 4x CPU throttling) against a `vite build` served by the engine on a throwaway data folder, with three arXiv PDFs (1706.03762, 15 pages; 2005.14165, 75; 2303.08774, 100) and one item with only an arXiv id, in dark and light at 1440 by 900 and 1280 by 800. In all four: zero layout-shift entries on opening the 15-page and the 100-page papers and while scrolling each; canvas backing 2x its CSS width; Ctrl+= to 140%, Ctrl+- twice to 100%, Fit page, Ctrl-wheel to 193%; Home, ArrowRight and End gave pages 1, 2 and 15; the page box went to 3; find "attention" counted 19 of 59 rising to 72 as pages were searched, with Enter and Shift+Enter stepping and 67 highlights drawn; Esc closed find and kept the reader; a mouse drag selected the authors' names; 22 outline entries, one of which went to page 3; thumbnail 7 went to page 7; Esc went back to Items; after an engine restart and reload, Cmd or Ctrl+O reopened at page 7. The 100-page paper opened in 2.7 to 4.6 s throttled (0.8 to 1.3 s for the 15-page one unthrottled) and, after a fast fling to page 79, held 10 rendered page canvases and an 11 MB JS heap. Page 2's citation link went to page 11. View paper on the arXiv-only item got its PDF, then opened 27 pages. Not checked: printing to paper, downloading in the desktop shell, and anything in the Tauri webview.

## src/ui/side.ts, src/styles/side.css · a collection made elsewhere moves nothing in the sidebar {#src-side-fixed-collections}

fc-verify V2: once collections arrived live, an agent making one shifted the layout. The "New collection" row moved down (0.00022), and from the second one the Tags section moved too (0.00070), because the Collections section grew with its content up to six rows. A person's own create had always done this, but that shift follows input and the metric does not count it.

- **The open Collections section has a fixed height.** It uses its former maximum, the heading plus six rows, so nothing below it can move. The cost is up to two empty rows in a library with fewer than four collections.
- **"New collection" is the section's own last grid row.** It is appended to the section after `foldable()` has moved everything else into `.fc-side-scroll`, so it sits below the scroller and new rows inside the scroller never reach it. A sticky row inside the scroller was the other choice. It would need an opaque background over the transparent sidebar and would cover the last collection.
- **"No collections yet." sits right after the tree,** so the first collection replaces it in the same frame.
- **Collections made elsewhere join the end of the tree.** They get the next `position`, and `flattenTree` sorts by it, so no existing row is pushed down.

Measured with seven collections created through a write token at 4x CPU throttling: no layout-shift entries. Before, quoted: `collMsg.before(fixed, tree, newRow);`.

### src/io/consent.ts, src/io/bridge.ts, src/io/window-key.ts · the window answers the engine's questions
- refers-to: src/io/consent.ts :: askPerson, outsideAgents; src/io/bridge.ts :: startBridge loop; src/dock-adapter.ts :: consent, consentAlwaysAll; src/io/window-key.ts :: claim
- kind: security
- logged: v0.17.0 · 2026-12-09

A `consent.ask` run from the command bridge is not a window command: the loop hands it to `askPerson` and goes on polling, so a waiting question never holds up other runs. The dock's question shows it (Always reads "for any outside agent, until FormCite restarts", since it covers one tool for everyone); the choice is posted back as the run's result, an offer the engine did not make is sent as deny, and the question is withdrawn when it expires. The window no longer asks for its key with no launch code: that path is gone from the engine too. Since reads under `/api` need the key, the window keeps it in its own `sessionStorage` (this tab only, gone when the tab closes) and checks it with `GET /api/window/look` after a reload, so a reload keeps working while the same engine runs.

### src/dock/ · the shared dock module 2.3.0
- refers-to: src/dock/ (whole folder, MANIFEST.json and CONTRACT.md included); backend app/services/agent_programs.py :: CONTRACT
- kind: explainer
- logged: v0.18.0 · 2026-12-10

`src/dock/` is the family's dock module 2.3.0, every file copied as it is and checked against its `MANIFEST.json` (15 of 15 SHA-256 equal, no file extra or missing). 2.3.0 adds Grok to the module's list of kinds, an Install button in the More agents menu and in Claude Code's not-installed note for an adapter that gives `install`, and Claude Code as the tab the dock opens on when no tab is open. An adapter written for 2.2.x compiles and behaves as before apart from the first tab, so this commit changes nothing in `dock-adapter.ts`; Grok and the install buttons come with their own commits. The engine reports contract 2.3.0 from `agent_programs.CONTRACT`. FormCite keeps no dock hash table of its own: the manifest is the check.

### src/dock-adapter.ts :: install, src/engine/commands.ts :: INSTALL_COMMANDS · Install buttons and Install commands
- refers-to: src/dock-adapter.ts :: formciteDock install, DockHandle.install; src/engine/commands.ts :: INSTALL_COMMANDS, registerShellCommands; src/ui/menus.ts :: ENTRIES, MENUS View; src/ui/app.ts :: registerShellCommands hooks
- kind: explainer
- logged: v0.18.0 · 2026-12-10

The adapter gives the dock module's `install(kind, {cols, rows})`, which posts to `/api/agents/install` and returns the tab record, so the module shows an Install button in the More agents menu for a program that is missing and in Claude Code's not-installed note. One click runs the install line in a new dock tab. The same five installs are commands (`agents.install.<kind>`, "Install Claude Code" and so on) in View, Install Agent Program, in the window's menus and the native menu bar alike; each calls the module's own `install`, which opens the dock first.

### src/ui/desktop-entry.ts, src/ui/preferences.ts :: mountShellSwitches · the applications menu notice and switch
- refers-to: src/ui/desktop-entry.ts :: entryStatus, setEntry, announceEntry; src/ui/app.ts :: start; src/ui/preferences.ts :: shell General, mountShellSwitches menu-entry row
- kind: explainer
- logged: v0.18.0 · 2026-12-10

At start, once the window key is in, the window asks the shell `desktop_entry_status` (nothing outside the desktop app). When the AppImage has just added its entry (`added`), one notice says so in the app's own toast, held until dismissed, with a Remove button placed the way the titles notice places its button, which calls `desktop_entry_set(false)` and says whether that worked. Preferences, General has "Add to the applications menu (AppImage)", hidden unless the shell says it runs as an AppImage; the answer arrives while the dialog is still closed, so the row never appears under the person's eyes.

### src/ui/ui-scale.ts, src/ui/boot-scale.ts, src/main.ts · interface size engine
- refers-to: src/ui/ui-scale.ts (whole file); src/ui/boot-scale.ts; src/main.ts first import
- kind: explainer
- logged: v0.18.0 · 2026-12-10

`ui-scale.ts` is the family's file, copied as it is. `boot-scale.ts` is the entry's first import, so `bootScale()` runs before anything else of the window; in a browser tab it applies the saved size as CSS zoom, and in the desktop app it leaves the size to the shell, which has already set the page zoom while the page loaded. FormCite had no interface scale of its own, so there is nothing to carry over.

### src/ui/interface-size.ts, src/ui/preferences.ts, src/ui/app.ts, src/ui/menus.ts · Interface size in Preferences, the View menu and the keys
- refers-to: src/ui/interface-size.ts :: SCALE_ROWS, mountInterfaceSize, bindScaleKeys; src/ui/preferences.ts :: shell Appearance, mountPreferences; src/ui/app.ts :: view.zoom-in, view.zoom-out, view.actual-size, bindScaleKeys; src/ui/menus.ts :: ENTRIES, MENUS View
- kind: explainer
- logged: v0.18.0 · 2026-12-10

Preferences, Appearance has an Interface size group: a list with 75, 90, 100, 110, 125 and 150% and Custom, and a custom value from 50 to 200% that is always shown (it holds the current size), so choosing Custom makes nothing appear. Both follow `formai:ui-scale`, so a change from the menu or the keys shows at once. View has Zoom In, Zoom Out and Actual Size, as commands in the window's menus and the native menu bar. Ctrl or Cmd with + - 0 go through `scaleChord` from a window listener added after the paper reader's: the reader already uses those keys to zoom the open PDF and marks them handled, so inside the reader they keep zooming the page and everywhere else they change the interface size. For that reason the menu items carry no accelerator: a native one would take the keys before the reader could. The window is English only, so there is no language table to extend.

### src/styles/themes.css, src/ui/themes.ts, index.html, public/splash/index.html · 26 themes, FORM-DARK, a true black AMOLED and readable text on the accent
- refers-to: src/styles/themes.css :: amoled, form-dark, dusk, fjord, aurora, blossom; src/ui/themes.ts :: DARK_THEMES, LIGHT_THEMES, NEW_LOOK, accentInk, OLED, readLook; src/engine/preferences.ts :: readAppearance, applyAppearance; src/styles/tokens.css :: --accent-contrast; connections.css, preferences.css, shell.css, reader.css, review.css :: accent-filled rules; index.html boot script; public/splash/index.html
- kind: explainer
- logged: v0.18.0 · 2026-12-10

FormCite offers 26 themes, 19 dark and 7 light, counted as the pickers show them. Its own extras stay: its two Default themes (now labelled FormCite, ids unchanged), Night, its Graphite (GitHub's colours under FormCite's name) and the light High contrast. The family set fills the rest: FORM-DARK (FormPortal's AMOLED under that name, which is what FormCite's AMOLED was), AMOLED Black, Studio, Midnight, Forest, Ember, Violet, Slate, Mono, Ocean, Rose, Terminal, High contrast, Dusk, Fjord and Aurora; Paper, Sand, Sage, Mist and Blossom. Themes FormCite already had under a family name keep FormCite's values, mapped onto its four surfaces (`--ground` the family's first background, `--surface` and `--surface-2` the second and third, `--sheet` between); the new ones are mapped the same way. Cocoa is the family theme left out to stay at 26. AMOLED Black is now black on every surface (ground, sheet, surface, surface-2), with its borders carrying the shapes; FORM-DARK keeps the raised greys. Both set `data-oled`, which brightens hover and active.

New people get FORM-DARK in dark mode and the accent #ff7f66, FormCite's hue in the family's list. The engine decides that once (`look_store.settle`, see the backend log) and the page's boot script, `readAppearance` and `readLook` only fall back to the new defaults when nothing at all is saved; where `formcite.theme` exists the old fallbacks (System, Default, the old accent) still apply, so a saved choice never changes. Text on accent-filled controls (primary buttons, the Add button, the active Preferences tab, the Connections count, the PDF button, the review button) uses `--accent-contrast`, black or white from `accentInk()` by contrast, set by the boot script and `applyAppearance` whenever an accent is chosen; with no accent chosen it is the old `--on-accent`. `--accent-ink` was already FormCite's accent-tinted text colour, so the readable colour has the other name. The danger-filled controls keep `--text-on-accent`. The splash knows the new themes and opens in FORM-DARK when it has nothing saved.

### src/ui/app.ts SHELL .fc-sb-head, src/styles/shell.css · the side panel header names the maker
- refers-to: src/ui/app.ts :: SHELL .fc-sb-head, .fc-brand-text, .fc-brand-by; src/styles/shell.css :: .fc-brand-text, .fc-brand-by
- kind: explainer
- logged: v0.18.0 · 2026-12-10

The side panel's header, the one Home opens beside, carries the family's header after FormDeck's `fd-home-brand`: the FormCite icon, the name and "by nodemode.ai" (marked `translate="no"`). The two words stack in the header's existing middle column, so the version and engine dot keep their column and the header keeps its height; on a Mac with the traffic lights inset there is still room for both lines. About already shows `FormCite <version>` from `version.ts`.

### src/ui/interface-size.ts :: SCALE_ROWS · the Interface size note wraps
- refers-to: src/ui/interface-size.ts :: SCALE_ROWS
- kind: fix
- logged: v0.18.0 · 2026-12-10

The note under Interface size used `fc-pr-hint`, which is one line with an ellipsis, so at 150% and at 75% its second half was cut off (seen in Chrome at 1440 by 900). It is now an `fc-pr-note`, the paragraph style Preferences uses for longer notes, which keeps two lines of room, and it names Cmd on a Mac and Ctrl elsewhere.

### src/ui/titlebar.ts, index.html · the own titlebar, decided before the first paint (contract C4)
- refers-to: index.html (boot script); src/ui/titlebar.ts; src/ui/app.ts :: SHELL; src/styles/shell.css :: .fc-menubar-host, .fc-caption, .fc-edge; src/ui/native-menu.ts
- kind: feat
- logged: v0.19.0 · 2026-12-15

The boot script sets `data-fc-menubar="native"` on macOS and `data-fc-frame` (`own` or `system`) on Windows and Linux before any style applies, so macOS never gets the titlebar's icon, title or caption buttons, not even for a frame. The Linux choice is read from the `data-fc-titlebar` attribute the engine writes into the page from `window-look.json`, the same file the shell reads before it builds the window, so the page and the frame always agree. Menus in Window for macOS is gone: a menu bar inside a Mac window is not allowed. Its row in Preferences and its View item became Linux's Use the Desktop's Titlebar, which also turns the frame on or off at once through `setDecorations`. The title is centred over the row with no pointer events, so dragging and double-clicking it reach the drag region.

### src/io/providers.ts, src/ui/pref-providers.ts, src/ui/assistant.ts · Providers and the Assistant tab (contract C2)
- refers-to: src/io/providers.ts; src/ui/pref-providers.ts; src/ui/assistant.ts; src/dock-adapter.ts :: tabs
- kind: feat
- logged: v0.19.0 · 2026-12-15

The provider rows are patched in place with `patchList`, and a field being typed in is never overwritten. The Assistant is an app tab of the shared dock (2.3.1 takes own tabs), so the dock module stays byte for byte. Its tools are the commands the window already publishes for agents (`offered`), with dots turned into `__` because tool names allow no dots; calls run through `runBridged`, the same checked path an MCP agent's window commands take. The log only appends lines.

### src/ui/android.ts, src/ui/termux.ts, src/styles/android.css · the window on Android (contract C5)
- refers-to: src/ui/android.ts; src/ui/termux.ts; src/styles/android.css; src/io/window-key.ts :: claim; src/ui/add.ts :: export
- kind: feat
- logged: v0.19.0 · 2026-12-15

The app injects the window key, so `claim` takes it before any launch code. Bridge calls carry a token and come back through `__formciteAndroidDone`. The form factor is set as `data-fc-os` and `data-fc-form` by the boot script and kept current on `form-platform`. Every form factor keeps the full menu row; it scrolls sideways when it does not fit.

### src/ui/icons.ts, src/ui/side-panel.ts, src/styles/side-panel.css · FormDeck's gear, and a side panel that resizes and hides
- refers-to: src/ui/icons.ts :: settings; src/ui/side-panel.ts; src/styles/side-panel.css; src/ui/app.ts :: SHELL, mountApp; src/ui/connections.ts :: navItems; src/styles/tokens.css :: --sidebar-w
- kind: feat
- logged: v0.20.0 · 2026-12-21

FormCite's side panel stands beside every view, so it takes the family's seam and arrow tab itself instead of a second panel inside Home. Width 232 by default (it was 264), 180 to 420, hidden below 120; double-click and Enter reset, the arrow keys step by 8 or 32. Both are kept in `formcite.homeNav` and `formcite.homeNavHidden` and read before the app is revealed. The seam and tabs are absolute, so the grid keeps its three columns; hidden, the first column is 0. Preferences moved from the views to a foot with Agents and Local only, as in FormDeck, and every opener draws the one solid gear. Under 720 px in a browser the views become a scrolling row.

### src/ui/preferences.ts, src/ui/dialog-move.ts · the sections are one scrolling pane, and the window moves
- refers-to: src/ui/preferences.ts :: section, mountDialog (mark, spy, show, foldCard); src/ui/dialog-move.ts; src/styles/preferences.css
- kind: feat
- logged: v0.20.0 · 2026-12-21

Each tab showed one section and hid the rest; the family scrolls one pane of cards, so the wire follows the scroll. Clicking a tab mutes the scroll reader for 700 ms, or the wire would cross every tab on the way. A card folds from its head. The head drags the window with its rail and wire, the place is kept in `formcite.dialogSpots` and clamped so 48 px stay in reach. Ctrl or Cmd with comma closes the window again. `[hidden]` rows now hide: `display: grid` had kept the AppImage row in view everywhere.

### src/ui/dropdown.ts, src/styles/dropdown.css, src/ui/menu.ts :: anyDialogOpen · every select is the app's own list
- refers-to: src/ui/dropdown.ts :: enhanceAllSelects; src/ui/app.ts :: mountApp; src/ui/menu.ts :: anyDialogOpen
- kind: feat
- logged: v0.20.0 · 2026-12-21

After FormVis's `dropdown.ts`: the `<select>` stays the truth and fires `input` and `change`, a button shows its label, and the list is a glass card in `#overlay-root` on the context layer, so it shows above Preferences. A list of 16 or more gets a search. Out with `data-native`. The Preferences focus guard lets the list hold focus. `anyDialogOpen` did not see Preferences, so Alt with a letter opened a menu behind it.

### src/dock-tour.ts, src/dock-adapter.ts :: firstRun, showDockTourAgain · the dock's tour shows once
- refers-to: src/dock-tour.ts; src/dock-adapter.ts; src/ui/preferences.ts :: tour row; backend `look_store.CHOICES["tour"]`
- kind: fix
- logged: v0.20.0 · 2026-12-21

The shared dock keeps "seen" in localStorage, which belongs to the port, and the engine takes a new port at each start, so the tour came back every time; closing the dock half way did not count either. The flag is now `tour` in the engine's `window-look.json`, written into the page as `data-fc-tour`, and set when the tour starts. `firstRun`, which the dock asks last, refuses when it is set or a dialog is open. Preferences, Agents, "Show agent dock tour again" clears it, or starts the tour at once when the dock is open. No file in `src/dock/` changed.

### src/ui/themes.ts, src/styles/themes.css, index.html, src/ui/menus.ts · the family's 26, then FormCite's own
- refers-to: src/ui/themes.ts :: FAMILY_THEMES, OWN_THEMES, isOwnLook; src/styles/themes.css :: graphite-grey, cocoa, paper-white; src/ui/menus.ts :: themeCommand
- kind: feat
- logged: v0.20.0 · 2026-12-21

No saved id changed its colours. `night` always held NodeMode Dark, `graphite` GitHub Dark and `paper` the family's Light, so they now carry those names, and the family's own Graphite and Paper came in as `graphite-grey` and `paper-white`, with `cocoa`. The picker, View, Theme and the agents' `appearance.theme` read one list; FormCite and the light High contrast follow under "More looks".

### public/splash/index.html · the family's splash
- refers-to: public/splash/index.html; src-tauri/src/reveal.rs
- kind: rationale
- logged: v0.20.0 · 2026-12-21

The card is FormVis's: always dark, one mark, the same sizes. It took the saved theme's colours before, from a table that had to follow every new theme, so that script, the light mark and the shell's `remember_look` are gone. Time on screen stays 2.6 s in both places.

### src/ui/browser-menu.ts, src/main.ts, public/splash/index.html · right-click never opens the browser's menu
- refers-to: src/ui/browser-menu.ts (whole file); src/main.ts :: hideBrowserMenu; public/splash/index.html :: the script's last line
- kind: explainer
- logged: v0.20.1 · 2026-12-23

FormCite's window is a web page, so a right-click on anything without a menu of its own opened the web view's (Back, Refresh, Save as, Print). `browser-menu.ts` is the family's file, copied as it is. It listens on `document` in the bubble phase, so the item list opens its row menu first. The browser's menu stays only where text is typed: `closest('input')` alone would also keep it on sliders, checkboxes and colour swatches, so the input types that take no text are left out by name. The terminal keeps it because xterm moves its text box under the pointer, so the menu there is Cut, Copy, Paste. Android is skipped: there a long press selects text and no browser menu exists. The splash loads no module, so it carries one line of its own.
