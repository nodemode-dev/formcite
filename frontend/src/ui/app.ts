import type { Engine } from '../engine';
import { loadWindowKey, wasLaunched } from '../io/window-key';
import { bindConnections, CONNECTIONS_PANE, navItems, watchConnections } from './connections';
import { mountOnce, revealApp } from './dom';
import { icon } from './icons';
import { bindStatus, watchEngine } from './status';
import { applyTheme, readChoice, saveChoice } from './themes';
import { toast } from './toast';

const SHELL = `
<div class="fc-app">
  <header class="fc-titlebar">
    <div class="fc-brand">${icon('library', 16)}<span class="fc-brand-name">FormCite</span></div>
  </header>
  <main class="fc-panes" data-view="library">
    <nav class="fc-pane fc-side" aria-label="Library">
      <h2 class="fc-pane-head">${icon('library', 14)}<span>Library</span></h2>
      <div class="fc-pane-body">
        ${navItems()}
        <section class="fc-section" aria-labelledby="fc-collections-head">
          <h3 class="fc-section-head" id="fc-collections-head">${icon('collection', 14)}<span>Collections</span></h3>
          <p class="fc-empty">No collections yet.</p>
        </section>
        <section class="fc-section" aria-labelledby="fc-tags-head">
          <h3 class="fc-section-head" id="fc-tags-head">${icon('tag', 14)}<span>Tags</span></h3>
          <p class="fc-empty">No tags yet.</p>
        </section>
      </div>
    </nav>
    <section class="fc-pane fc-list" aria-label="Items">
      <h2 class="fc-pane-head">${icon('viewList', 14)}<span>Items</span></h2>
      <div class="fc-pane-body"><p class="fc-empty fc-empty-center">No items in the library yet.</p></div>
    </section>
    <aside class="fc-pane fc-detail" aria-label="Item details">
      <h2 class="fc-pane-head">${icon('panelRight', 14)}<span>Details</span></h2>
      <div class="fc-pane-body"><p class="fc-empty fc-empty-center">No item selected.</p></div>
    </aside>${CONNECTIONS_PANE}
  </main>
  <footer class="fc-status">
    <span class="fc-st-engine" role="status" aria-live="polite"><span class="fc-st-dot" aria-hidden="true"></span><span class="fc-st-text"></span></span>
  </footer>
</div>`;

export function mountApp(engine: Engine): void {
  const host = document.getElementById('app');
  if (!host) throw new Error('missing #app');
  mountOnce(host, SHELL);
  bindStatus(engine, host);
  bindConnections(engine, host);
  engine.events.on('theme:changed', (theme) => {
    const choice = { ...readChoice(), theme };
    saveChoice(choice);
    applyTheme(choice);
  });
  revealApp();
  void start(engine);
}

async function start(engine: Engine): Promise<void> {
  const ok = await loadWindowKey();
  if (!ok && wasLaunched()) toast('The engine did not accept this window. Relaunch FormCite.', 'error', { ms: 0 });
  watchEngine(engine);
  watchConnections(engine);
}
