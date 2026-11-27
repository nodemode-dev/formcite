import type { Engine } from '../engine';
import { loadWindowKey, wasLaunched } from '../io/window-key';
import { bindConnections, CONNECTIONS_PANE, navItems, watchConnections } from './connections';
import { mountAdd } from './add';
import { mountDetail } from './detail';
import { mountOnce, q, revealApp } from './dom';
import { mountDuplicates } from './duplicates';
import { icon } from './icons';
import { mountItemList } from './itemlist';
import { mountPreferences } from './preferences';
import { mountSide } from './side';
import { mountTrash } from './trash';
import { mountTitles } from './titles';
import { bindStatus, watchEngine } from './status';
import { setMode } from '../engine/preferences';
import { toast } from './toast';

const SHELL = `
<div class="fc-app">
  <main class="fc-panes" data-view="library">
    <nav class="fc-pane fc-side" aria-label="Library">
      <div class="fc-sb-head"><img class="fc-sb-icon" src="/favicon.png" alt="" width="20" height="20"><span class="fc-brand-name">FormCite</span></div>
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
      <h1 class="fc-tb-title"><span data-v="library">Items</span><span data-v="duplicates">Duplicates</span><span data-v="trash">Trash</span><span data-v="titles">Needs a title</span><span data-v="connections">Connections</span><span data-v="preferences">Preferences</span></h1>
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
  bindStatus(engine, host);
  bindConnections(engine, host);
  const at = (name: string): HTMLElement => q<HTMLElement>(host, `[data-mount="${name}"]`);
  mountSide(engine, at('side'));
  mountItemList(engine, at('list'));
  mountDetail(engine, at('detail'));
  mountAdd(engine, at('tools'));
  mountDuplicates(engine, at('duplicates'));
  mountTrash(engine, at('trash'));
  mountTitles(engine, at('titles'));
  mountPreferences(engine, at('preferences'));
  engine.events.on('theme:changed', (theme) => setMode(theme));
  revealApp();
  void start(engine);
}

async function start(engine: Engine): Promise<void> {
  const ok = await loadWindowKey();
  if (!ok && wasLaunched()) toast('The engine did not accept this window. Relaunch FormCite.', 'error', { ms: 0 });
  watchEngine(engine);
  watchConnections(engine);
}
