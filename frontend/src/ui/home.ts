import type { Engine } from '../engine';
import { Adding } from '../engine/add';
import { readCurrentLibrary } from '../io/preferences';
import { sideApi, type CollectionRow } from '../io/side';
import { loadWindowKey } from '../io/window-key';
import { VERSION } from '../version';
import { el, escapeHtml, mountOnce, patchList, q, setHidden, setText } from './dom';
import { icon } from './icons';
import { toast } from './toast';

const S = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"';
export const HOME_ICON = `<span class="icon" style="width:14px;height:14px" aria-hidden="true"><svg ${S}><path d="M4 10.5 12 4l8 6.5V19a1.5 1.5 0 0 1-1.5 1.5H15v-6h-6v6H5.5A1.5 1.5 0 0 1 4 19z"/></svg></span>`;
const INBOX = `<span class="icon" style="width:26px;height:26px" aria-hidden="true"><svg ${S}><path d="M4 13.5h4.5l1.5 2.5h4l1.5-2.5H20"/><path d="M6.2 5.5h11.6L20 13.5V18a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 18v-4.5z"/></svg></span>`;
const PLUS = `<span class="icon" style="width:14px;height:14px" aria-hidden="true"><svg ${S}><path d="M12 5v14M5 12h14"/></svg></span>`;
const UPLOAD = `<span class="icon" style="width:14px;height:14px" aria-hidden="true"><svg ${S}><path d="M12 15V4.5M7.5 9 12 4.5 16.5 9"/><path d="M5 15v3.5A1.5 1.5 0 0 0 6.5 20h11a1.5 1.5 0 0 0 1.5-1.5V15"/></svg></span>`;
const PDF = `<span class="icon" style="width:14px;height:14px" aria-hidden="true"><svg ${S}><path d="M7 3.5h7l4 4v12a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1v-15a1 1 0 0 1 1-1z"/><path d="M14 3.5v4h4"/></svg></span>`;

const RECENT = 6;

type Collection = CollectionRow & { created_at?: string };

interface Counts { items: number; unfiled: number; collections: number; tags: number }

const TILES: Array<[keyof Counts, string, string]> = [
  ['items', 'Items', 'viewList'],
  ['unfiled', 'Unfiled', 'library'],
  ['collections', 'Collections', 'collection'],
  ['tags', 'Tags', 'tag'],
];

function shell(): string {
  const tiles = TILES.map(([k, label, ic]) => {
    const inner = `<span class="fc-home-tile-icon">${icon(ic, 16)}</span><span class="fc-home-tile-num"></span><span class="fc-home-tile-label">${label}</span>`;
    return k === 'items' || k === 'unfiled'
      ? `<button type="button" class="fc-home-tile" data-count="${k}" data-a="${k}">${inner}</button>`
      : `<div class="fc-home-tile" data-count="${k}">${inner}</div>`;
  }).join('');
  return `
<div class="fc-home">
  <div class="fc-home-head">
    <div class="fc-home-brand"><img class="fc-home-mark" src="/favicon.png" alt="" width="28" height="28"><span class="fc-home-brand-name">FormCite</span><span class="fc-home-brand-ver">${escapeHtml(VERSION)}</span></div>
    <h1 class="fc-home-title"></h1>
    <p class="fc-home-sub">Your references stay in your library on this computer.</p>
  </div>
  <div class="fc-home-hero">
    <span class="fc-home-hero-icon">${INBOX}</span>
    <div class="fc-home-hero-text">
      <div class="fc-home-hero-title">Start from a paper or a reference file</div>
      <div class="fc-home-hero-sub">Paste a DOI, an arXiv id such as arXiv:2402.06196, an ISBN or a PubMed ID, or a link to any of them, import BibTeX, RIS or CSL-JSON, or drop a PDF anywhere in this window and FormCite identifies it.</div>
      <div class="fc-home-formats"><span class="fc-home-format">DOI</span><span class="fc-home-format">ARXIV</span><span class="fc-home-format">ISBN</span><span class="fc-home-format">PMID</span><span class="fc-home-format">BIB</span><span class="fc-home-format">RIS</span><span class="fc-home-format">JSON</span><span class="fc-home-format">PDF</span></div>
    </div>
    <div class="fc-home-hero-actions">
      <button type="button" class="fc-btn is-primary" data-a="add">${PLUS}<span>Add by identifier</span></button>
      <button type="button" class="fc-btn" data-a="import">${UPLOAD}<span>Import a file</span></button>
      <label class="fc-btn fc-home-pick">${PDF}<span>Choose a PDF</span><input type="file" accept=".pdf,application/pdf" multiple hidden></label>
    </div>
  </div>
  <section class="fc-home-section" aria-labelledby="fc-home-lib-head">
    <div class="fc-home-section-head"><h2 class="fc-home-section-title" id="fc-home-lib-head">Library</h2><span class="fc-home-lib-name"></span><button type="button" class="fc-btn fc-home-see" data-a="items">Open Items</button></div>
    <div class="fc-home-tiles">${tiles}</div>
  </section>
  <section class="fc-home-section" aria-labelledby="fc-home-coll-head">
    <div class="fc-home-section-head"><h2 class="fc-home-section-title" id="fc-home-coll-head">Recent collections</h2></div>
    <div class="fc-home-cards"><p class="fc-home-none">No collections yet. Make one in the side panel.</p></div>
  </section>
  <p class="fc-home-error" role="alert"></p>
</div>`;
}

function greeting(): string {
  const h = new Date().getHours();
  return h < 12 ? 'Good morning' : h < 18 ? 'Good afternoon' : 'Good evening';
}

function newestFirst(list: Collection[]): Collection[] {
  return [...list].sort((a, b) => (b.created_at ?? '').localeCompare(a.created_at ?? '') || a.name.localeCompare(b.name)).slice(0, RECENT);
}

export function mountHome(engine: Engine, host: HTMLElement): void {
  mountOnce(host, shell());
  const root = q<HTMLElement>(host, '.fc-home');
  const cards = q<HTMLElement>(root, '.fc-home-cards');
  const none = q<HTMLElement>(root, '.fc-home-none');
  const error = q<HTMLElement>(root, '.fc-home-error');
  const libName = q<HTMLElement>(root, '.fc-home-lib-name');
  const pick = q<HTMLInputElement>(root, '.fc-home-pick input');
  const adding = new Adding(engine.library);
  let loading = false;
  let stale = true;

  setText(q(root, '.fc-home-title'), greeting());

  const showCounts = (c: Counts): void => {
    for (const [k] of TILES) setText(q(root, `[data-count="${k}"] .fc-home-tile-num`), c[k].toLocaleString());
  };

  const card = (c: Collection): HTMLElement => {
    const n = el(`<button type="button" class="fc-home-card"><span class="fc-home-card-icon">${icon('collection', 18)}</span><span class="fc-home-card-text"><span class="fc-home-card-name"></span><span class="fc-home-card-meta"></span></span></button>`);
    fill(n, c);
    return n;
  };
  const fill = (n: HTMLElement, c: Collection): void => {
    n.dataset.name = c.name;
    setText(q(n, '.fc-home-card-name'), c.name);
    setText(q(n, '.fc-home-card-meta'), c.item_count === 1 ? '1 item' : `${c.item_count.toLocaleString()} items`);
  };

  const load = async (): Promise<void> => {
    if (loading) return;
    loading = true;
    stale = false;
    try {
      await loadWindowKey();
      const [colls, tags, items, unfiled, current] = await Promise.all([
        sideApi.collections() as Promise<Collection[]>, sideApi.tags(), sideApi.scopeTotal('all'), sideApi.scopeTotal('unfiled'),
        readCurrentLibrary().catch(() => null),
      ]);
      showCounts({ items, unfiled, collections: colls.length, tags: tags.length });
      setText(libName, current ? current.name : '');
      const recent = newestFirst(colls);
      patchList(cards, recent, { key: (c) => c.id, create: card, update: fill });
      setHidden(none, recent.length > 0);
      setText(error, '');
    } catch (e) {
      setText(error, `The library could not be read: ${e instanceof Error ? e.message : String(e)}`);
    } finally {
      loading = false;
    }
  };

  const openAdd = (tab: 'id' | 'import'): void => {
    document.querySelector<HTMLButtonElement>(`.fc-add-tab[data-tab="${tab}"]`)?.click();
    document.querySelector<HTMLButtonElement>('.fc-add-open')?.click();
  };
  const openItems = (): void => { document.querySelector<HTMLButtonElement>('.fc-nav-item[data-view="library"]')?.click(); };

  root.addEventListener('click', (e) => {
    const t = e.target instanceof Element ? e.target : null;
    const c = t?.closest<HTMLElement>('.fc-home-card');
    if (c?.dataset.key) {
      engine.library.setScope({ kind: 'collection', id: c.dataset.key, label: c.dataset.name ?? '' });
      openItems();
      return;
    }
    const a = t?.closest<HTMLElement>('[data-a]')?.dataset.a;
    if (a === 'add') openAdd('id');
    else if (a === 'import') openAdd('import');
    else if (a === 'unfiled') { engine.library.setScope({ kind: 'unfiled', id: '', label: 'Unfiled' }); openItems(); }
    else if (a === 'items') { engine.library.setScope({ kind: 'all', id: '', label: 'All items' }); openItems(); }
  });

  pick.addEventListener('change', () => {
    const files = Array.from(pick.files ?? []);
    pick.value = '';
    void (async () => {
      for (const f of files) {
        const r = await adding.identify(f);
        toast(`${f.name}: ${r.text}`, r.ok ? 'info' : 'error');
      }
    })();
  });

  const onHome = (): boolean => (engine.library.view as string) === 'home';
  const touch = (): void => { stale = true; if (onHome()) void load(); };
  engine.library.events.on('view', (v) => {
    if ((v as string) !== 'home') return;
    setText(q(root, '.fc-home-title'), greeting());
    if (stale) void load();
  });
  engine.library.events.on('items:added', touch);
  engine.library.events.on('items:removed', touch);
  engine.library.events.on('items:restored', touch);
  engine.library.events.on('collections:changed', touch);
  engine.library.events.on('tags:changed', touch);
  engine.library.events.on('library:switched', touch);
  void load();
}
