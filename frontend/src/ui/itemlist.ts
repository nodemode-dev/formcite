import type { Engine } from '../engine';
import type { SortKey } from '../engine/library';
import { ItemListModel, PAGE } from '../engine/itemlist';
import type { Row } from '../io/itemlist';
import { delayedIndicator, el, q, setClass, setHidden, setText, type Disposer } from './dom';
import { bindStart, listStart, markList } from './start';
import { agentAdded } from '../engine/live';

const ROW_H = 28;
const OVERSCAN = 6;

const COLUMNS: { key: SortKey; label: string }[] = [
  { key: 'title', label: 'Title' },
  { key: 'creator', label: 'Creator' },
  { key: 'year', label: 'Year' },
  { key: 'type', label: 'Type' },
  { key: 'added', label: 'Added' },
];

const SEARCH_SVG = '<svg class="fc-il-glyph" width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true"><circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5 14 14"/></svg>';
const SORT_SVG = '<svg class="fc-il-arrow" width="10" height="10" viewBox="0 0 10 10" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.5 4 5 6.5 7.5 4"/></svg>';

const SHELL = `
<div class="fc-il">
  <div class="fc-il-bar">
    <label class="fc-il-search">${SEARCH_SVG}<input type="search" class="fc-il-q" placeholder="Search titles, creators, tags" aria-label="Search items" spellcheck="false"></label>
    <span class="fc-il-busy" aria-hidden="true"></span>
  </div>
  <div class="fc-il-head" role="row">
    ${COLUMNS.map((c) => `<button type="button" class="fc-il-col fc-il-c-${c.key}" data-sort="${c.key}" role="columnheader" aria-sort="none"><span>${c.label}</span>${SORT_SVG}</button>`).join('')}
  </div>
  <p class="fc-il-error" role="alert"></p>
  <div class="fc-il-scroll" tabindex="0" role="grid" aria-label="Items">
    <div class="fc-il-spacer"></div>
  </div>
</div>`;

const ROW = `<div class="fc-il-row" role="row" hidden>${COLUMNS.map((c) => `<span class="fc-il-cell fc-il-c-${c.key}" role="gridcell"></span>`).join('')}</div>`;

function added(v: number): string {
  if (!v) return '';
  const d = new Date(v < 1e12 ? v * 1000 : v);
  return d.toLocaleDateString('en-US', { timeZone: 'America/New_York', year: 'numeric', month: 'short', day: 'numeric' });
}

function cellText(r: Row, key: SortKey): string {
  switch (key) {
    case 'title': return r.title || '(untitled)';
    case 'creator': return r.creator;
    case 'year': return r.year === null || r.year === undefined ? '' : String(r.year);
    case 'type': return r.type.replace(/[-_]/g, ' ');
    case 'added': return added(r.added);
    default: return '';
  }
}

export function mountItemList(engine: Engine, host: HTMLElement): void {
  const lib = engine.library;
  const root = el<HTMLDivElement>(SHELL);
  const scroll = q<HTMLDivElement>(root, '.fc-il-scroll');
  const spacer = q<HTMLDivElement>(root, '.fc-il-spacer');
  const input = q<HTMLInputElement>(root, '.fc-il-q');
  const busy = q<HTMLElement>(root, '.fc-il-busy');
  const errorLine = q<HTMLElement>(root, '.fc-il-error');
  const heads = Array.from(root.querySelectorAll<HTMLButtonElement>('.fc-il-col'));
  const placeholder = host.querySelector<HTMLElement>('.fc-empty');
  const empty = listStart();
  const panes = host.closest<HTMLElement>('.fc-panes');
  const status = document.querySelector<HTMLElement>('.fc-st-count');

  const poolSize = Math.ceil(Math.max(window.screen.height, 1200) / ROW_H) + OVERSCAN * 2;
  const pool: HTMLDivElement[] = [];
  for (let k = 0; k < poolSize; k++) {
    const r = el<HTMLDivElement>(ROW);
    pool.push(r);
    spacer.append(r);
  }
  host.append(root);
  placeholder?.remove();
  scroll.append(empty);
  bindStart(engine, panes ?? host);

  let stopBusy: Disposer | null = null;
  let frame = 0;
  let wanted = -1;
  let anchorId = '';
  let anchorAt = 0;
  let hold = false;

  const model = new ItemListModel(lib, {
    reset(total) {
      spacer.style.height = `${total * ROW_H}px`;
      const moved = hold && anchorId && scroll.scrollTop > 0 ? model.indexOf(anchorId) : -1;
      hold = false;
      if (moved >= 0 && moved * ROW_H - anchorAt !== scroll.scrollTop) scroll.scrollTop = moved * ROW_H - anchorAt;
      if (scroll.scrollTop > Math.max(0, total * ROW_H - scroll.clientHeight)) scroll.scrollTop = 0;
      markList(empty, lib.query ? 'search' : lib.scope.kind === 'all' ? 'library' : 'scope');
      setHidden(empty, total > 0);
      const shown = total === 0 && !lib.query ? 'empty' : 'some';
      if (panes && panes.dataset.fcList !== shown) panes.dataset.fcList = shown;
      setText(status, `${total.toLocaleString('en-US')} ${total === 1 ? 'item' : 'items'}`);
      setText(errorLine, '');
      paint();
    },
    rows() {
      const r = wanted >= 0 ? model.at(wanted) : undefined;
      if (r) { wanted = -1; lib.select(r.id); }
      paint();
    },
    row(i) { const node = pool.find((p) => Number(p.dataset.index) === i); if (node) fill(node, i); },
    error(message) { setText(errorLine, message); },
    busy(on) {
      if (on) { stopBusy?.(); stopBusy = delayedIndicator(() => setClass(busy, 'is-shown', true), () => setClass(busy, 'is-shown', false)); }
      else { stopBusy?.(); stopBusy = null; }
    },
  });

  function fill(node: HTMLDivElement, i: number): void {
    const r = model.at(i);
    const id = r?.id ?? '';
    if (node.dataset.id !== id) node.dataset.id = id;
    const cells = node.children;
    for (let c = 0; c < COLUMNS.length; c++) setText(cells[c], r ? cellText(r, COLUMNS[c].key) : '');
    setClass(node, 'is-selected', !!id && id === lib.selected);
    setClass(node, 'is-pending', !r);
    setClass(node, 'is-agent', !!id && agentAdded(id));
    if (node.getAttribute('aria-selected') !== String(!!id && id === lib.selected)) node.setAttribute('aria-selected', String(!!id && id === lib.selected));
  }

  function paint(): void {
    const total = model.total;
    const first = Math.max(0, Math.floor(scroll.scrollTop / ROW_H) - OVERSCAN);
    for (let k = 0; k < pool.length; k++) {
      const node = pool[k];
      const i = first + k;
      const live = i < total;
      setHidden(node, !live);
      if (!live) continue;
      if (node.dataset.index !== String(i)) {
        node.dataset.index = String(i);
        node.style.transform = `translateY(${i * ROW_H}px)`;
      }
      fill(node, i);
    }
    const top = Math.floor(scroll.scrollTop / ROW_H);
    anchorId = model.at(top)?.id ?? '';
    anchorAt = top * ROW_H - scroll.scrollTop;
    model.ensure(first - PAGE / 4, first + pool.length + PAGE / 4);
  }

  function markSort(): void {
    const s = lib.sort;
    for (const h of heads) {
      const on = h.dataset.sort === s.key;
      setClass(h, 'is-sorted', on);
      setClass(h, 'is-desc', on && s.desc);
      const aria = on ? (s.desc ? 'descending' : 'ascending') : 'none';
      if (h.getAttribute('aria-sort') !== aria) h.setAttribute('aria-sort', aria);
    }
  }

  function moveTo(i: number): void {
    if (i < 0 || i >= model.total) return;
    const top = i * ROW_H;
    if (top < scroll.scrollTop) scroll.scrollTop = top;
    else if (top + ROW_H > scroll.scrollTop + scroll.clientHeight) scroll.scrollTop = top + ROW_H - scroll.clientHeight;
    const r = model.at(i);
    wanted = r ? -1 : i;
    if (r) lib.select(r.id);
  }

  scroll.addEventListener('scroll', () => {
    if (frame) return;
    frame = requestAnimationFrame(() => { frame = 0; paint(); });
  }, { passive: true });

  scroll.addEventListener('click', (ev) => {
    const row = (ev.target as Element).closest<HTMLDivElement>('.fc-il-row');
    if (row?.dataset.id) lib.select(row.dataset.id);
  });

  scroll.addEventListener('contextmenu', (ev) => {
    const row = (ev.target as Element).closest<HTMLDivElement>('.fc-il-row');
    const keyboard = !row && ev.button !== 2 && !!lib.selected;
    const id = row?.dataset.id || (keyboard ? lib.selected : '');
    if (!id) return;
    ev.preventDefault();
    lib.select(id);
    const at = keyboard ? pool.find((p) => !p.hidden && p.dataset.id === id)?.getBoundingClientRect() : null;
    const x = at ? at.left + 24 : ev.clientX, y = at ? at.bottom : ev.clientY;
    void import('./menus').then((m) => m.openRowMenu(engine, id, x, y, keyboard));
  });

  scroll.addEventListener('dblclick', (ev) => {
    const id = (ev.target as Element).closest<HTMLDivElement>('.fc-il-row')?.dataset.id;
    if (!id) return;
    ev.preventDefault();
    window.getSelection()?.removeAllRanges();
    engine.dispatch('item.view', id);
  });
  scroll.addEventListener('keydown', (ev) => {
    if (ev.key !== 'Enter' || ev.metaKey || ev.ctrlKey || ev.altKey || ev.shiftKey || !lib.selected || ev.target !== scroll) return;
    ev.preventDefault();
    engine.dispatch('item.view', lib.selected);
  });

  scroll.addEventListener('keydown', (ev) => {
    const cur = lib.selected ? model.indexOf(lib.selected) : -1;
    const page = Math.max(1, Math.floor(scroll.clientHeight / ROW_H) - 1);
    const step: Record<string, number> = { ArrowDown: 1, ArrowUp: -1, PageDown: page, PageUp: -page };
    if (ev.key in step) { ev.preventDefault(); moveTo(Math.min(model.total - 1, Math.max(0, cur + step[ev.key]))); }
    else if (ev.key === 'Home') { ev.preventDefault(); moveTo(0); }
    else if (ev.key === 'End') { ev.preventDefault(); moveTo(model.total - 1); }
  });

  for (const h of heads) {
    h.addEventListener('click', () => {
      const key = h.dataset.sort as SortKey;
      const s = lib.sort;
      lib.setSort(s.key === key ? { key, desc: !s.desc } : { key, desc: key === 'added' || key === 'year' });
    });
  }

  let typing = 0;
  input.addEventListener('input', () => {
    clearTimeout(typing);
    typing = window.setTimeout(() => lib.setQuery(input.value.trim()), 220);
  });

  lib.events.on('scope', () => model.reload());
  lib.events.on('library:switched', () => { wanted = -1; scroll.scrollTop = 0; model.reload(); });
  lib.events.on('query', (v) => { if (document.activeElement !== input && input.value !== v) input.value = v; model.reload(); });
  lib.events.on('sort', () => { markSort(); model.reload(); });
  lib.events.on('selected', () => { for (const node of pool) if (!node.hidden) fill(node, Number(node.dataset.index)); });
  lib.events.on('item:changed', (id) => { void model.refreshOne(id); });
  lib.events.on('items:added', (ids) => { void model.insert(ids); });
  lib.events.on('items:removed', (ids) => model.remove(ids));
  lib.events.on('items:restored', (ids) => { void model.insert(ids); });
  for (const name of ['items:added', 'items:removed', 'items:restored', 'library:stale'] as const) lib.events.on(name, () => { hold = true; });
  for (const name of ['scope', 'query', 'sort', 'library:switched'] as const) lib.events.on(name, () => { hold = false; });

  markSort();
  model.reload();
}
