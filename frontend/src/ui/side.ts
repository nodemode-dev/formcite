import type { Engine, Scope } from '../engine';
import { ALL } from '../engine';
import { flattenTree, formatCount, scopeKey, type TreeEntry } from '../engine/side';
import { sideApi } from '../io/side';
import { el, patchList, pendingClass, q, setClass, setText, setStyleVar } from './dom';

const S = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"';

const SIDE_ICONS: Record<string, string> = {
  all: `<svg ${S}><rect x="4" y="4.5" width="16" height="4" rx="1.2"/><rect x="4" y="10" width="16" height="4" rx="1.2"/><rect x="4" y="15.5" width="16" height="4" rx="1.2"/></svg>`,
  unfiled: `<svg ${S}><path d="M4 13.5l2.2-7.2a1.5 1.5 0 0 1 1.4-1.1h8.8a1.5 1.5 0 0 1 1.4 1.1l2.2 7.2v4.5a1.5 1.5 0 0 1-1.5 1.5H5.5A1.5 1.5 0 0 1 4 18z"/><path d="M4 13.5h4.5l1.2 2h4.6l1.2-2H20"/></svg>`,
  folder: `<svg ${S}><path d="M3.5 7.5a2 2 0 0 1 2-2h4l2 2h7a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/></svg>`,
};

function sideIcon(name: string): string {
  return `<span class="icon fc-side-icon" aria-hidden="true">${SIDE_ICONS[name]}</span>`;
}

interface Pane {
  engine: Engine;
  fixed: HTMLUListElement;
  tree: HTMLUListElement;
  collMsg: HTMLElement;
}

function rowShell(kind: string, iconName: string): HTMLLIElement {
  return el<HTMLLIElement>(`<li class="fc-side-row" data-kind="${kind}">
    <button type="button" class="fc-side-entry">${sideIcon(iconName)}<span class="fc-side-name"></span><span class="fc-side-count"></span></button>
  </li>`);
}

function markActive(pane: Pane, scope: Scope): void {
  const key = scopeKey(scope);
  for (const list of [pane.fixed, pane.tree]) {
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

function pick(pane: Pane, node: HTMLElement): void {
  const lib = pane.engine.library;
  const kind = node.dataset.kind;
  if (kind === 'all') lib.setScope(ALL);
  else if (kind === 'unfiled') lib.setScope({ kind: 'unfiled', id: '', label: 'Unfiled' });
  else if (kind === 'collection') lib.setScope({ kind: 'collection', id: node.dataset.key ?? '', label: node.dataset.name ?? '' });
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
  collMsg.before(fixed, tree);

  const pane: Pane = { engine, fixed, tree, collMsg };

  host.addEventListener('click', (ev) => {
    const target = ev.target as HTMLElement;
    const entry = target.closest('.fc-side-entry');
    if (!entry) return;
    const row = entry.closest<HTMLElement>('.fc-side-row');
    if (row) pick(pane, row);
  });

  engine.library.events.on('scope', (s) => markActive(pane, s));
  markActive(pane, engine.library.scope);
  void loadCollections(pane);
}
