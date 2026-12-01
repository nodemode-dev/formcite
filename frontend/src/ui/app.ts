import type { Engine } from '../engine';
import { loadWindowKey, wasLaunched } from '../io/window-key';
import { bindConnections, CONNECTIONS_PANE, navItems, watchConnections } from './connections';
import { mountAdd } from './add';
import { mountDetail } from './detail';
import { el, mountOnce, q, revealApp, setClass } from './dom';
import { mountDuplicates } from './duplicates';
import { icon } from './icons';
import { mountItemList } from './itemlist';
import { mountPreferences } from './preferences';
import { mountSide } from './side';
import { mountTrash } from './trash';
import { mountTitles } from './titles';
import { bindStatus, watchEngine } from './status';
import { desktopMac, onShellPref, setMode, setShellPref, shellPref } from '../engine/preferences';
import { matchesKeys, registerShellCommands, SHELL_COMMANDS } from '../engine/commands';
import type { ViewId } from '../engine/library';
import { HOME_ICON, mountHome } from './home';
import { mountMenus, registerItemCommands } from './menus';
import { mountDock } from '../dock-adapter';
import { toast } from './toast';
import { watchTrafficLights } from './traffic-lights';

const SHELL = `
<div class="fc-app">
  <div class="fc-menubar-host" data-mount="menubar"></div>
  <main class="fc-panes" data-view="library">
    <nav class="fc-pane fc-side" aria-label="Library">
      <div class="fc-sb-head"><img class="fc-sb-icon" src="/favicon.png" alt="" width="20" height="20"><span class="fc-brand-name">FormCite</span><button type="button" class="fc-tt-btn fc-sb-dock" title="Agents" aria-label="Agent dock" aria-pressed="false">${icon('agent', 16)}</button></div>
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
      </div>
    </nav>
    <header class="fc-topbar">
      <h1 class="fc-tb-title"><span data-v="home">Home</span><span data-v="library">Items</span><span data-v="duplicates">Duplicates</span><span data-v="trash">Trash</span><span data-v="titles">Needs a title</span><span data-v="connections">Connections</span><span data-v="preferences">Preferences</span></h1>
      <div class="fc-tools" data-mount="tools"></div>
    </header>
    <section class="fc-pane fc-list" aria-label="Items">
      <h2 class="fc-pane-head">${icon('viewList', 14)}<span>Items</span></h2>
      <div class="fc-pane-body" data-mount="list"><p class="fc-empty fc-empty-center">No items in the library yet.</p></div>
    </section>
    <aside class="fc-pane fc-detail" aria-label="Item details">
      <h2 class="fc-pane-head">${icon('panelRight', 14)}<span>Details</span></h2>
      <div class="fc-pane-body" data-mount="detail"><p class="fc-empty fc-empty-center">No item selected.</p></div>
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
    </section>
    <section class="fc-pane fc-view" data-pane="preferences" aria-label="Preferences">
      <h2 class="fc-pane-head">${icon('sliders', 14)}<span>Preferences</span></h2>
      <div class="fc-pane-body" data-mount="preferences"></div>
    </section>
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
  const dock = mountDock(q<HTMLElement>(host, '.fc-app'));
  const root = document.documentElement;
  const dockOpen = (): boolean => root.getAttribute('data-ft-dock') === 'open';
  if (shellPref('dockShown') !== dockOpen()) { if (shellPref('dockShown')) dock.open(); else dock.close(); }
  const dockBtn = q<HTMLButtonElement>(host, '.fc-sb-dock');
  const pressDock = (): void => { const on = String(dockOpen()); if (dockBtn.getAttribute('aria-pressed') !== on) dockBtn.setAttribute('aria-pressed', on); };
  pressDock();
  dockBtn.addEventListener('click', () => engine.dispatch(SHELL_COMMANDS.dock));
  new MutationObserver(() => { pressDock(); if (shellPref('dockShown') !== dockOpen()) setShellPref('dockShown', dockOpen()); }).observe(root, { attributes: true, attributeFilter: ['data-ft-dock'] });
  onShellPref((pref, on) => { if (pref === 'dockShown' && on !== dockOpen()) { if (on) dock.open(); else dock.close(); } });
  registerShellCommands(engine.commands, {
    home: () => openView('home'),
    preferences: () => openView('preferences'),
    toggleDock: () => dock.toggle(),
    toggleMenusInWindow: () => {
      if (!desktopMac()) return;
      const next = !shellPref('menusInWindow');
      setShellPref('menusInWindow', next);
      toast(next ? 'The menus move into the window at the next start.' : 'The menus move to the menu bar at the next start.');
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
    ['collection.new', 'New collection', () => { openView('library'); host.querySelector<HTMLButtonElement>('.fc-side-add')?.click(); }],
    ['edit.find', 'Find in items', () => { openView('library'); host.querySelector<HTMLInputElement>('.fc-il-q')?.focus(); }],
    ['view.items', 'Items', () => openView('library')],
    ['view.duplicates', 'Duplicates', () => openView('duplicates')],
    ['view.trash', 'Trash', () => openView('trash')],
    ['view.connections', 'Connections', () => openView('connections')],
  ];
  for (const [id, title, run] of app) engine.commands.register({ id, title, run });
  registerItemCommands(engine);
  mountMenus(at('menubar'), (id) => { if (engine.commands.has(id)) engine.dispatch(id); }, (id) => engine.commands.has(id));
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
  mountPreferences(engine, at('preferences'));
  engine.events.on('theme:changed', (theme) => setMode(theme));
  watchTrafficLights();
  revealApp();
  void start(engine);
}

async function start(engine: Engine): Promise<void> {
  const ok = await loadWindowKey();
  if (!ok && wasLaunched()) toast('The engine did not accept this window. Relaunch FormCite.', 'error', { ms: 0 });
  watchEngine(engine);
  watchConnections(engine);
}
