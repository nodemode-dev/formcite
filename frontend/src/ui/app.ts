import type { Engine } from '../engine';
import { loadWindowKey, wasLaunched } from '../io/window-key';
import { bindConnections, CONNECTIONS_PANE, navItems, watchConnections } from './connections';
import { mountAdd } from './add';
import { registerCollectionCommands } from './collections';
import { mountDetail } from './detail';
import { el, mountOnce, q, revealApp, setClass } from './dom';
import { enhanceAllSelects } from './dropdown';
import { mountDuplicates } from './duplicates';
import { icon } from './icons';
import { mountItemList } from './itemlist';
import { mountPreferences, openPreferences } from './preferences';
import { mountReader, READER_PANE } from './reader';
import { DETAIL_START } from './start';
import { mountSide } from './side';
import { mountSidePanel, SIDE_FOOT, SIDE_SEAM } from './side-panel';
import { mountTrash } from './trash';
import { mountTitles } from './titles';
import { bindStatus, watchEngine } from './status';
import { desktopLinux, onShellPref, setMode, setShellPref, shellPref } from '../engine/preferences';
import { captionHtml, mountTitlebar } from './titlebar';
import { matchesKeys, registerShellCommands, SHELL_COMMANDS } from '../engine/commands';
import type { ViewId } from '../engine/library';
import { HOME_ICON, mountHome } from './home';
import { mountMenus, registerItemCommands } from './menus';
import { mountDock } from '../dock-adapter';
import { toast } from './toast';
import { announceEntry } from './desktop-entry';
import { bindScaleKeys } from './interface-size';
import { zoomIn, zoomOut, zoomReset } from './ui-scale';
import { watchTrafficLights } from './traffic-lights';

const SHELL = `
<div class="fc-app">
  <div class="fc-menubar-host" data-mount="titlebar" data-tauri-drag-region><img class="fc-tbar-icon" src="/favicon.png" alt="" width="16" height="16"><div class="fc-tbar-menus" data-mount="menubar"></div><span class="fc-tbar-title">FormCite</span>${captionHtml()}</div>
  <main class="fc-panes" data-view="library">
    <nav class="fc-pane fc-side" aria-label="Library">
      <div class="fc-sb-head" data-tauri-drag-region><img class="fc-sb-icon" src="/favicon.png" alt="" width="20" height="20"><span class="fc-brand-text" data-tauri-drag-region><span class="fc-brand-name">FormCite</span><span class="fc-brand-by" translate="no">by nodemode.ai</span></span></div>
      <div class="fc-pane-body">
        ${navItems()}
        <div class="fc-side-body" data-mount="side">
          <section class="fc-section" data-section="collections" aria-labelledby="fc-collections-head">
            <h3 class="fc-section-head" id="fc-collections-head">${icon('collection', 14)}<span>Collections</span></h3>
            <p class="fc-empty">No collections yet.</p>
          </section>
          <section class="fc-section" data-section="tags" aria-labelledby="fc-tags-head">
            <h3 class="fc-section-head" id="fc-tags-head">${icon('tag', 14)}<span>Tags</span></h3>
            <p class="fc-empty">No tags yet.</p>
          </section>
        </div>
        ${SIDE_FOOT}
      </div>
    </nav>
    ${SIDE_SEAM}
    <header class="fc-topbar" data-tauri-drag-region>
      <h1 class="fc-tb-title" data-tauri-drag-region><span data-v="home">Home</span><span data-v="library">Items</span><span data-v="duplicates">Duplicates</span><span data-v="trash">Trash</span><span data-v="titles">Needs a title</span><span data-v="connections">Connections</span><span data-v="reader">Paper</span></h1>
      <div class="fc-tools" data-mount="tools" data-tauri-drag-region></div>
      <div class="fc-tb-icons" data-tauri-drag-region>
        <button type="button" class="icon-btn fc-tb-dock" data-dock-toggle aria-label="Agent dock" title="Agent dock" aria-pressed="false"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="8" width="14" height="10" rx="3"/><path d="M12 5v3M9.5 13h.01M14.5 13h.01"/></svg></button>
        <button type="button" class="icon-btn fc-tb-prefs" data-prefs-open aria-label="Preferences" title="Preferences" aria-haspopup="dialog" aria-expanded="false"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path fill="currentColor" stroke="none" d="M19.14 12.94c.04-.31.06-.63.06-.94 0-.31-.02-.63-.06-.94l2.03-1.58c.18-.14.23-.41.12-.61l-1.92-3.32c-.12-.22-.37-.29-.59-.22l-2.39.96c-.5-.38-1.03-.7-1.62-.94l-.36-2.54c-.04-.24-.24-.41-.48-.41h-3.84c-.24 0-.43.17-.47.41l-.36 2.54c-.59.24-1.13.57-1.62.94l-2.39-.96c-.22-.08-.47 0-.59.22L2.74 8.87c-.12.21-.08.47.12.61l2.03 1.58c-.04.31-.06.63-.06.94s.02.63.06.94l-2.03 1.58c-.18.14-.23.41-.12.61l1.92 3.32c.12.22.37.29.59.22l2.39-.96c.5.38 1.03.7 1.62.94l.36 2.54c.05.24.24.41.48.41h3.84c.24 0 .44-.17.47-.41l.36-2.54c.59-.24 1.13-.56 1.62-.94l2.39.96c.22.08.47 0 .59-.22l1.92-3.32c.12-.22.07-.47-.12-.61l-2.01-1.58zM12 15.6c-1.98 0-3.6-1.62-3.6-3.6s1.62-3.6 3.6-3.6 3.6 1.62 3.6 3.6-1.62 3.6-3.6 3.6z"/></svg></button>
      </div>
    </header>
    <section class="fc-pane fc-list" aria-label="Items">
      <h2 class="fc-pane-head">${icon('viewList', 14)}<span>Items</span></h2>
      <div class="fc-pane-body" data-mount="list"><p class="fc-empty fc-empty-center">No items in the library yet.</p></div>
    </section>
    <aside class="fc-pane fc-detail" aria-label="Item details">
      <h2 class="fc-pane-head">${icon('panelRight', 14)}<span>Details</span></h2>
      <div class="fc-pane-body" data-mount="detail">${DETAIL_START}</div>
    </aside>${CONNECTIONS_PANE}
    <section class="fc-pane fc-view" data-pane="duplicates" aria-label="Duplicates">
      <h2 class="fc-pane-head">${icon('duplicates', 14)}<span>Duplicates</span></h2>
      <div class="fc-pane-body" data-mount="duplicates"></div>
    </section>
    <section class="fc-pane fc-view" data-pane="trash" aria-label="Trash">
      <h2 class="fc-pane-head">${icon('trash', 14)}<span>Trash</span></h2>
      <div class="fc-pane-body" data-mount="trash"></div>
    </section>
    <section class="fc-pane fc-view" data-pane="titles" aria-label="Needs a title">
      <h2 class="fc-pane-head">${icon('info', 14)}<span>Needs a title</span></h2>
      <div class="fc-pane-body" data-mount="titles"></div>
    </section>
    <section class="fc-pane fc-view" data-pane="home" aria-label="Home">
      <h2 class="fc-pane-head">${HOME_ICON}<span>Home</span></h2>
      <div class="fc-pane-body" data-mount="home"></div>
    </section>${READER_PANE}
  </main>
  <footer class="fc-status">
    <span class="fc-st-engine" role="status" aria-live="polite"><span class="fc-st-dot" aria-hidden="true"></span><span class="fc-st-text"></span></span>
    <span class="fc-st-count" role="status" aria-live="polite"></span>
  </footer>
</div>`;

export function mountApp(engine: Engine): void {
  const host = document.getElementById('app');
  if (!host) throw new Error('missing #app');
  mountOnce(host, SHELL);
  const panes = q<HTMLElement>(host, '.fc-panes');
  mountSidePanel(engine, panes);
  const nav = q<HTMLElement>(host, '.fc-nav');
  nav.prepend(el(`<button type="button" class="fc-nav-item" data-view="home" aria-current="false">${HOME_ICON}<span>Home</span><span></span></button>`));
  const showView = (view: string): void => {
    if (panes.dataset.view !== view) panes.dataset.view = view;
    for (const b of nav.querySelectorAll<HTMLElement>('.fc-nav-item')) {
      const on = b.dataset.view === view;
      setClass(b, 'is-active', on);
      if (b.getAttribute('aria-current') !== (on ? 'page' : 'false')) b.setAttribute('aria-current', on ? 'page' : 'false');
    }
  };
  if (shellPref('homeAtLaunch')) {
    engine.library.setView('home' as ViewId);
    showView('home');
  }
  engine.library.events.on('view', (v) => showView(v));
  bindStatus(engine, host);
  bindConnections(engine, host);
  const at = (name: string): HTMLElement => q<HTMLElement>(host, `[data-mount="${name}"]`);
  const openView = (view: string): void => { nav.querySelector<HTMLButtonElement>(`.fc-nav-item[data-view="${view}"]`)?.click(); };
  const dock = mountDock(q<HTMLElement>(host, '.fc-app'), engine);
  const root = document.documentElement;
  const dockOpen = (): boolean => root.getAttribute('data-ft-dock') === 'open';
  if (shellPref('dockShown') !== dockOpen()) { if (shellPref('dockShown')) dock.open(); else dock.close(); }
  const dockBtn = q<HTMLButtonElement>(host, '.fc-tb-dock');
  const pressDock = (): void => { const on = String(dockOpen()); if (dockBtn.getAttribute('aria-pressed') !== on) dockBtn.setAttribute('aria-pressed', on); };
  pressDock();
  dockBtn.addEventListener('click', () => engine.dispatch(SHELL_COMMANDS.dock));
  q<HTMLButtonElement>(host, '.fc-tb-prefs').addEventListener('click', () => engine.dispatch(SHELL_COMMANDS.preferences));
  new MutationObserver(() => { pressDock(); if (shellPref('dockShown') !== dockOpen()) setShellPref('dockShown', dockOpen()); }).observe(root, { attributes: true, attributeFilter: ['data-ft-dock'] });
  onShellPref((pref, on) => { if (pref === 'dockShown' && on !== dockOpen()) { if (on) dock.open(); else dock.close(); } });
  registerShellCommands(engine.commands, {
    home: () => openView('home'),
    preferences: () => openPreferences(),
    toggleDock: () => dock.toggle(),
    install: (kind) => dock.install(kind),
    toggleDesktopTitlebar: () => {
      if (desktopLinux()) setShellPref('desktopTitlebar', !shellPref('desktopTitlebar'));
    },
  });
  const openAdd = (tab: string): void => {
    document.querySelector<HTMLButtonElement>(`.fc-add-tab[data-tab="${tab}"]`)?.click();
    document.querySelector<HTMLButtonElement>('.fc-add-open')?.click();
  };
  const app: Array<[string, string, () => void]> = [
    ['library.add', 'Add by identifier', () => openAdd('id')],
    ['library.import', 'Import', () => openAdd('import')],
    ['library.export', 'Export', () => openAdd('export')],
    ['edit.find', 'Find in items', () => { openView('library'); host.querySelector<HTMLInputElement>('.fc-il-q')?.focus(); }],
    ['view.items', 'Items', () => openView('library')],
    ['view.duplicates', 'Duplicates', () => openView('duplicates')],
    ['view.trash', 'Trash', () => openView('trash')],
    ['view.connections', 'Connections', () => openView('connections')],
    ['view.zoom-in', 'Zoom In', () => { void zoomIn(); }],
    ['view.zoom-out', 'Zoom Out', () => { void zoomOut(); }],
    ['view.actual-size', 'Actual Size', () => { void zoomReset(); }],
  ];
  for (const [id, title, run] of app) engine.commands.register({ id, title, run });
  registerItemCommands(engine);
  registerCollectionCommands(engine, openView, () => host.querySelector<HTMLButtonElement>('.fc-side-add')?.click());
  mountMenus(at('menubar'), (id) => { if (engine.commands.has(id)) engine.dispatch(id); }, (id) => engine.commands.has(id));
  mountTitlebar(at('titlebar'));
  window.addEventListener('keydown', (e) => {
    if (e.defaultPrevented || e.repeat) return;
    const cmd = engine.commands.list().find((c) => c.keys && matchesKeys(e, c.keys));
    if (!cmd) return;
    e.preventDefault();
    engine.dispatch(cmd.id);
  });
  mountHome(engine, at('home'));
  mountSide(engine, at('side'));
  mountItemList(engine, at('list'));
  mountDetail(engine, at('detail'));
  mountAdd(engine, at('tools'));
  mountDuplicates(engine, at('duplicates'));
  mountTrash(engine, at('trash'));
  mountTitles(engine, at('titles'));
  mountReader(engine, at('reader'));
  bindScaleKeys();
  mountPreferences(engine);
  engine.events.on('theme:changed', (theme) => setMode(theme));
  enhanceAllSelects();
  watchTrafficLights();
  revealApp();
  void start(engine);
}

async function start(engine: Engine): Promise<void> {
  const ok = await loadWindowKey();
  if (!ok && wasLaunched()) toast('The engine did not accept this window. Relaunch FormCite.', 'error', { ms: 0 });
  watchEngine(engine);
  watchConnections(engine);
  announceEntry();
}
