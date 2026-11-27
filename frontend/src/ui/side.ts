import type { Engine, Scope } from '../engine';
import { ALL } from '../engine';
import { cleanName, flattenTree, formatCount, scopeKey, sortTags, type TreeEntry } from '../engine/side';
import { sideApi, type TagRow } from '../io/side';
import { el, patchList, pendingClass, q, setClass, setText, setStyleVar } from './dom';

const S = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"';

const SIDE_ICONS: Record<string, string> = {
  all: `<svg ${S}><rect x="4" y="4.5" width="16" height="4" rx="1.2"/><rect x="4" y="10" width="16" height="4" rx="1.2"/><rect x="4" y="15.5" width="16" height="4" rx="1.2"/></svg>`,
  unfiled: `<svg ${S}><path d="M4 13.5l2.2-7.2a1.5 1.5 0 0 1 1.4-1.1h8.8a1.5 1.5 0 0 1 1.4 1.1l2.2 7.2v4.5a1.5 1.5 0 0 1-1.5 1.5H5.5A1.5 1.5 0 0 1 4 18z"/><path d="M4 13.5h4.5l1.2 2h4.6l1.2-2H20"/></svg>`,
  folder: `<svg ${S}><path d="M3.5 7.5a2 2 0 0 1 2-2h4l2 2h7a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/></svg>`,
  pencil: `<svg ${S}><path d="M14.5 5.5l4 4L9 19H5v-4z"/><path d="M12.5 7.5l4 4"/></svg>`,
  remove: `<svg ${S}><path d="M7 7l10 10M17 7L7 17"/></svg>`,
  plus: `<svg ${S}><path d="M12 5.5v13M5.5 12h13"/></svg>`,
  tag: `<svg ${S}><path d="M3.5 12.1V5.5a2 2 0 0 1 2-2h6.6l8.4 8.4a2 2 0 0 1 0 2.8l-5.8 5.8a2 2 0 0 1-2.8 0z"/><circle cx="8.5" cy="8.5" r="1.3"/></svg>`,
};

function sideIcon(name: string): string {
  return `<span class="icon fc-side-icon" aria-hidden="true">${SIDE_ICONS[name]}</span>`;
}

interface Pane {
  engine: Engine;
  fixed: HTMLUListElement;
  tree: HTMLUListElement;
  collMsg: HTMLElement;
  tags: HTMLUListElement;
  tagMsg: HTMLElement;
}

const EDIT_PARTS = `<input class="fc-side-edit" type="text" tabindex="-1" maxlength="200" aria-label="Name" spellcheck="false">
    <span class="fc-side-actions">
      <button type="button" class="fc-side-act" data-act="rename" title="Rename" aria-label="Rename">${sideIcon('pencil')}</button>
      <button type="button" class="fc-side-act" data-act="delete" title="Delete" aria-label="Delete">${sideIcon('remove')}</button>
    </span>`;

const SUB_ACT = `<button type="button" class="fc-side-act" data-act="sub" title="New subcollection" aria-label="New subcollection">${sideIcon('plus')}</button>`;

function rowShell(kind: string, iconName: string): HTMLLIElement {
  const editable = kind === 'collection' || kind === 'tag';
  const parts = kind === 'collection' ? EDIT_PARTS.replace('<span class="fc-side-actions">', `<span class="fc-side-actions is-three">${SUB_ACT}`) : EDIT_PARTS;
  return el<HTMLLIElement>(`<li class="fc-side-row" data-kind="${kind}">
    <button type="button" class="fc-side-entry">${sideIcon(iconName)}<span class="fc-side-name"></span><span class="fc-side-count"></span></button>
    ${editable ? parts : ''}
  </li>`);
}

function markActive(pane: Pane, scope: Scope): void {
  const key = scopeKey(scope);
  for (const list of [pane.fixed, pane.tree, pane.tags]) {
    for (const node of Array.from(list.children) as HTMLElement[]) {
      const on = node.dataset.scope === key;
      setClass(node, 'is-active', on);
      const btn = node.querySelector('.fc-side-entry');
      if (btn && btn.getAttribute('aria-current') !== String(on)) btn.setAttribute('aria-current', String(on));
    }
  }
}

function updateCollection(node: HTMLElement, entry: TreeEntry, pane: Pane): void {
  setText(node.querySelector('.fc-side-name'), entry.name);
  setText(node.querySelector('.fc-side-count'), formatCount(entry.count));
  setStyleVar(node, '--fc-side-depth', String(entry.depth));
  node.dataset.scope = scopeKey({ kind: 'collection', id: entry.id });
  node.dataset.name = entry.name;
  setClass(node, 'is-active', node.dataset.scope === scopeKey(pane.engine.library.scope));
}

async function loadCollections(pane: Pane): Promise<void> {
  const done = pendingClass(pane.tree);
  try {
    const entries = flattenTree(await sideApi.collections());
    patchList(pane.tree, entries, {
      key: (e) => e.id,
      create: (e) => { const n = rowShell('collection', 'folder'); updateCollection(n, e, pane); return n; },
      update: (n, e) => updateCollection(n, e, pane),
    });
    setText(pane.collMsg, entries.length ? '' : 'No collections yet.');
    setClass(pane.collMsg, 'is-error', false);
  } catch (err) {
    setText(pane.collMsg, (err as Error).message);
    setClass(pane.collMsg, 'is-error', true);
  } finally {
    done();
  }
}

function updateTag(node: HTMLElement, tag: TagRow, pane: Pane): void {
  setText(node.querySelector('.fc-side-name'), tag.name);
  setText(node.querySelector('.fc-side-count'), formatCount(tag.item_count));
  node.dataset.scope = scopeKey({ kind: 'tag', id: tag.id });
  node.dataset.name = tag.name;
  setClass(node, 'is-active', node.dataset.scope === scopeKey(pane.engine.library.scope));
}

async function loadTags(pane: Pane): Promise<void> {
  const done = pendingClass(pane.tags);
  try {
    const tags = sortTags(await sideApi.tags());
    patchList(pane.tags, tags, {
      key: (t) => t.id,
      create: (t) => { const n = rowShell('tag', 'tag'); updateTag(n, t, pane); return n; },
      update: (n, t) => updateTag(n, t, pane),
    });
    setText(pane.tagMsg, tags.length ? '' : 'No tags yet.');
    setClass(pane.tagMsg, 'is-error', false);
  } catch (err) {
    setText(pane.tagMsg, (err as Error).message);
    setClass(pane.tagMsg, 'is-error', true);
  } finally {
    done();
  }
}

function coalesce(run: () => Promise<void>, wait = 150): () => void {
  let timer: number | undefined;
  let running = false;
  let again = false;
  const fire = async (): Promise<void> => {
    if (running) { again = true; return; }
    running = true;
    try { await run(); } finally {
      running = false;
      if (again) { again = false; void fire(); }
    }
  };
  return () => {
    if (timer !== undefined) clearTimeout(timer);
    timer = window.setTimeout(() => { timer = undefined; void fire(); }, wait);
  };
}

async function loadTotals(pane: Pane): Promise<void> {
  const [allRow, unfiledRow] = Array.from(pane.fixed.children);
  const [all, unfiled] = await Promise.all([
    sideApi.scopeTotal('all').catch(() => null),
    sideApi.scopeTotal('unfiled').catch(() => null),
  ]);
  setText(allRow.querySelector('.fc-side-count'), formatCount(all));
  setText(unfiledRow.querySelector('.fc-side-count'), formatCount(unfiled));
}

function msgFor(pane: Pane, row: HTMLElement): HTMLElement {
  return row.dataset.kind === 'tag' ? pane.tagMsg : pane.collMsg;
}

function showError(pane: Pane, row: HTMLElement, err: unknown): void {
  const msg = msgFor(pane, row);
  setText(msg, (err as Error).message);
  setClass(msg, 'is-error', true);
}

function startEdit(row: HTMLElement, value: string): void {
  const input = row.querySelector<HTMLInputElement>('.fc-side-edit');
  if (!input) return;
  input.value = value;
  setClass(row, 'is-editing', true);
  input.tabIndex = 0;
  input.focus();
  input.select();
}

function endEdit(row: HTMLElement): void {
  const input = row.querySelector<HTMLInputElement>('.fc-side-edit');
  setClass(row, 'is-editing', false);
  if (input) input.tabIndex = -1;
}

async function commitRename(pane: Pane, row: HTMLElement): Promise<void> {
  const input = row.querySelector<HTMLInputElement>('.fc-side-edit');
  if (!input || !row.classList.contains('is-editing')) return;
  const name = cleanName(input.value);
  endEdit(row);
  const id = row.dataset.key ?? '';
  if (!name || name === row.dataset.name) return;
  const lib = pane.engine.library;
  try {
    if (row.dataset.kind === 'collection') await sideApi.renameCollection(id, name);
    else await sideApi.renameTag(id, name);
    row.dataset.name = name;
    setText(row.querySelector('.fc-side-name'), name);
    if (row.classList.contains('is-active')) {
      lib.setScope({ kind: row.dataset.kind === 'tag' ? 'tag' : 'collection', id, label: name });
    }
    if (row.dataset.kind === 'collection') lib.collectionsChanged();
    else lib.tagsChanged();
  } catch (err) {
    showError(pane, row, err);
  }
}

async function commitCreate(pane: Pane, row: HTMLElement): Promise<void> {
  const input = row.querySelector<HTMLInputElement>('.fc-side-edit');
  if (!input || !row.classList.contains('is-editing')) return;
  const name = cleanName(input.value);
  endEdit(row);
  const parent = row.dataset.parent || null;
  delete row.dataset.parent;
  if (!name) return;
  try {
    const made = await sideApi.createCollection(name, parent);
    pane.engine.library.collectionsChanged();
    pane.engine.library.setScope({ kind: 'collection', id: made.id, label: made.name });
  } catch (err) {
    showError(pane, row, err);
  }
}

function commitEdit(pane: Pane, row: HTMLElement): Promise<void> {
  return row.dataset.kind === 'new' ? commitCreate(pane, row) : commitRename(pane, row);
}

const armed = new WeakMap<HTMLElement, number>();

async function removeRow(pane: Pane, row: HTMLElement): Promise<void> {
  const btn = row.querySelector<HTMLElement>('[data-act="delete"]');
  if (!armed.has(row)) {
    setClass(row, 'is-armed', true);
    if (btn) btn.title = 'Click again to delete';
    armed.set(row, window.setTimeout(() => {
      armed.delete(row);
      setClass(row, 'is-armed', false);
      if (btn) btn.title = 'Delete';
    }, 3000));
    return;
  }
  clearTimeout(armed.get(row));
  armed.delete(row);
  setClass(row, 'is-armed', false);
  if (btn) btn.title = 'Delete';
  const id = row.dataset.key ?? '';
  const lib = pane.engine.library;
  try {
    if (row.dataset.kind === 'collection') await sideApi.deleteCollection(id);
    else await sideApi.deleteTag(id);
    if (row.classList.contains('is-active')) lib.setScope(ALL);
    if (row.dataset.kind === 'collection') lib.collectionsChanged();
    else lib.tagsChanged();
  } catch (err) {
    showError(pane, row, err);
  }
}

function pick(pane: Pane, node: HTMLElement): void {
  const lib = pane.engine.library;
  const kind = node.dataset.kind;
  if (kind === 'all') lib.setScope(ALL);
  else if (kind === 'unfiled') lib.setScope({ kind: 'unfiled', id: '', label: 'Unfiled' });
  else if (kind === 'collection') lib.setScope({ kind: 'collection', id: node.dataset.key ?? '', label: node.dataset.name ?? '' });
  else if (kind === 'tag') lib.setScope({ kind: 'tag', id: node.dataset.key ?? '', label: node.dataset.name ?? '' });
  else return;
  lib.setView('library');
}

export function mountSide(engine: Engine, host: HTMLElement): void {
  host.classList.add('fc-side-pane');
  const collSec = q(host, '[data-section="collections"]');
  const collMsg = q(collSec, '.fc-empty');
  collMsg.classList.add('fc-side-msg');
  setText(collMsg, '');
  const fixed = el<HTMLUListElement>('<ul class="fc-side-list" role="list"></ul>');
  const tree = el<HTMLUListElement>('<ul class="fc-side-list fc-side-tree" role="list" aria-label="Collections"></ul>');
  const all = rowShell('all', 'all');
  setText(all.querySelector('.fc-side-name'), 'All items');
  all.dataset.scope = scopeKey(ALL);
  const unfiled = rowShell('unfiled', 'unfiled');
  setText(unfiled.querySelector('.fc-side-name'), 'Unfiled');
  unfiled.dataset.scope = scopeKey({ kind: 'unfiled', id: '' });
  fixed.append(all, unfiled);
  const newRow = el<HTMLDivElement>(`<div class="fc-side-row fc-side-new" data-kind="new">
    <button type="button" class="fc-side-entry fc-side-add">${sideIcon('plus')}<span class="fc-side-name">New collection</span><span class="fc-side-count"></span></button>
    <input class="fc-side-edit" type="text" tabindex="-1" maxlength="200" aria-label="New collection name" placeholder="Collection name" spellcheck="false">
  </div>`);
  collMsg.before(fixed, tree, newRow);

  const tagSec = q(host, '[data-section="tags"]');
  const tagMsg = q(tagSec, '.fc-empty');
  tagMsg.classList.add('fc-side-msg');
  setText(tagMsg, '');
  const tags = el<HTMLUListElement>('<ul class="fc-side-list fc-side-tags" role="list" aria-label="Tags"></ul>');
  tagMsg.before(tags);

  const pane: Pane = { engine, fixed, tree, collMsg, tags, tagMsg };

  host.addEventListener('click', (ev) => {
    const target = ev.target as HTMLElement;
    const act = target.closest<HTMLElement>('.fc-side-act');
    const actRow = act?.closest<HTMLElement>('.fc-side-row');
    if (act && actRow) {
      if (act.dataset.act === 'sub') { newRow.dataset.parent = actRow.dataset.key ?? ''; startEdit(newRow, ''); }
      else if (act.dataset.act === 'rename') startEdit(actRow, actRow.dataset.name ?? '');
      else if (act.dataset.act === 'delete') void removeRow(pane, actRow);
      return;
    }
    const entry = target.closest('.fc-side-entry');
    if (!entry) return;
    if (entry.classList.contains('fc-side-add')) { delete newRow.dataset.parent; startEdit(newRow, ''); return; }
    const row = entry.closest<HTMLElement>('.fc-side-row');
    if (row) pick(pane, row);
  });

  host.addEventListener('dblclick', (ev) => {
    const row = (ev.target as HTMLElement).closest<HTMLElement>('.fc-side-row');
    if (row && (row.dataset.kind === 'collection' || row.dataset.kind === 'tag')) startEdit(row, row.dataset.name ?? '');
  });
  host.addEventListener('keydown', (ev) => {
    const input = (ev.target as HTMLElement).closest<HTMLInputElement>('.fc-side-edit');
    const row = input?.closest<HTMLElement>('.fc-side-row');
    if (!input || !row) return;
    if (ev.key === 'Enter') { ev.preventDefault(); void commitEdit(pane, row); }
    else if (ev.key === 'Escape') { ev.preventDefault(); endEdit(row); row.querySelector<HTMLElement>('.fc-side-entry')?.focus(); }
  });
  host.addEventListener('focusout', (ev) => {
    const input = (ev.target as HTMLElement).closest<HTMLInputElement>('.fc-side-edit');
    const row = input?.closest<HTMLElement>('.fc-side-row');
    if (row) void commitEdit(pane, row);
  });

  engine.library.events.on('scope', (s) => markActive(pane, s));
  markActive(pane, engine.library.scope);
  const ev = engine.library.events;
  const refreshCollections = coalesce(() => loadCollections(pane));
  const refreshTags = coalesce(() => loadTags(pane));
  const refreshTotals = coalesce(() => loadTotals(pane));
  const refreshAll = (): void => { refreshCollections(); refreshTags(); refreshTotals(); };
  ev.on('collections:changed', refreshTotals);
  ev.on('collections:changed', refreshCollections);
  ev.on('tags:changed', refreshTags);
  ev.on('items:added', refreshAll);
  ev.on('items:removed', refreshAll);
  ev.on('items:restored', refreshAll);
  ev.on('item:changed', refreshAll);

  host.classList.add('is-held');
  void Promise.allSettled([loadCollections(pane), loadTags(pane), loadTotals(pane)])
    .then(() => host.classList.remove('is-held'));
}
