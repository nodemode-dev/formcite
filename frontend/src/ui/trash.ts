import type { Engine } from '../engine';
import { plural } from '../engine/review';
import { emptyTrash, loadTrash, purgeItem, restoreItem, type TrashedItem } from '../io/review';
import { detailApi } from '../io/detail';
import { delayedIndicator, el, patchList, q, setClass, setDisabled, setHidden, setText } from './dom';
import { OPEN_ITEMS, reviewStart } from './start';
import { toast } from './toast';

const SHELL = `
<div class="fc-rv fc-rv-trash">
  <div class="fc-rv-bar">
    <span class="fc-rv-summary"></span>
    <div class="fc-rv-bar-act">
      <button type="button" class="fc-rv-btn is-danger" data-act="empty" disabled>Empty trash</button>
      <button type="button" class="fc-rv-btn is-danger-fill" data-act="empty-yes" hidden>Delete all for good</button>
      <button type="button" class="fc-rv-btn" data-act="empty-no" hidden>Keep them</button>
    </div>
  </div>
  <p class="fc-rv-note" role="status" aria-live="polite"></p>
  <div class="fc-rv-list" data-list="trash"></div>
  ${reviewStart('trash', 'The trash is empty', 'Items you move to the trash wait here until you restore them or delete them for good.', OPEN_ITEMS)}
</div>`;

function rowNode(item: TrashedItem): HTMLElement {
  const n = el(`<article class="fc-rv-row">
    <div class="fc-rv-main"><span class="fc-rv-title"></span><span class="fc-rv-sub"></span></div>
    <div class="fc-rv-act">
      <button type="button" class="fc-rv-btn" data-act="restore">Restore</button>
      <button type="button" class="fc-rv-btn is-danger" data-act="purge">Delete for good</button>
      <button type="button" class="fc-rv-btn is-danger-fill" data-act="purge-yes" hidden>Delete for good</button>
      <button type="button" class="fc-rv-btn" data-act="purge-no" hidden>Keep</button>
    </div>
    <div class="fc-rv-gone" role="status" hidden><span class="fc-rv-gone-text"></span><button type="button" class="fc-rv-btn" data-act="undo" hidden>Undo</button></div>
  </article>`);
  fillRow(n, item);
  return n;
}

function fillRow(n: HTMLElement, item: TrashedItem): void {
  setClass(n, 'is-gone', false);
  setHidden(q(n, '.fc-rv-gone'), true);
  setText(q(n, '.fc-rv-title'), item.title || 'Untitled');
  const who = item.first_creator || 'No creator';
  setText(q(n, '.fc-rv-sub'), item.year ? `${who} · ${item.year}` : who);
}

function setConfirm(row: HTMLElement, on: boolean): void {
  setHidden(q(row, '[data-act="restore"]'), on);
  setHidden(q(row, '[data-act="purge"]'), on);
  setHidden(q(row, '[data-act="purge-yes"]'), !on);
  setHidden(q(row, '[data-act="purge-no"]'), !on);
}

export function mountTrash(engine: Engine, host: HTMLElement): void {
  host.append(el(SHELL));
  const root = q(host, '.fc-rv-trash');
  const list = q(root, '[data-list="trash"]');
  const summary = q(root, '.fc-rv-summary');
  const note = q(root, '.fc-rv-note');
  const none = q(root, '.fc-rv-empty');
  const emptyBtn = q<HTMLButtonElement>(root, '[data-act="empty"]');
  const yes = q(root, '[data-act="empty-yes"]');
  const no = q(root, '[data-act="empty-no"]');
  let items: TrashedItem[] = [];
  let loadedOnce = false;
  let token = 0;

  const showNote = (text: string, error = false): void => {
    setText(note, text);
    setClass(note, 'is-error', error);
  };

  const askEmpty = (on: boolean): void => {
    setHidden(emptyBtn, on);
    setHidden(yes, !on);
    setHidden(no, !on);
  };

  const paint = (): void => {
    setText(summary, items.length ? plural(items.length, 'item in the trash', 'items in the trash') : 'The trash is empty');
    emptyBtn.disabled = items.length === 0;
    if (!items.length) askEmpty(false);
    const quiet = !!list.querySelector('.is-gone');
    showNote('');
    setHidden(none, items.length > 0 || quiet || !loadedOnce);
  };

  const render = (): void => {
    patchList(list, items, { key: (i) => i.id, create: rowNode, update: fillRow });
    paint();
  };

  const load = async (): Promise<void> => {
    const mine = ++token;
    const done = delayedIndicator(() => { if (!loadedOnce) showNote('Loading the trash'); }, () => undefined);
    try {
      const page = await loadTrash();
      if (mine !== token) return;
      items = page.items;
      loadedOnce = true;
      render();
    } catch (e) {
      if (mine === token) showNote((e as Error).message, true);
    } finally {
      done();
    }
  };

  const dropped = new Map<string, TrashedItem>();
  const drop = (row: HTMLElement, id: string, message: string, undo: boolean): void => {
    const item = items.find((i) => i.id === id);
    if (item) dropped.set(id, item);
    items = items.filter((i) => i.id !== id);
    setText(q(row, '.fc-rv-gone-text'), message);
    setHidden(q(row, '[data-act="undo"]'), !undo);
    setHidden(q(row, '.fc-rv-gone'), false);
    setClass(row, 'is-gone', true);
    paint();
  };

  root.addEventListener('click', (ev) => {
    const btn = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-act]');
    if (!btn) return;
    const act = btn.dataset.act;
    const row = btn.closest<HTMLElement>('.fc-rv-row');
    const id = row?.dataset.key;
    if (act === 'empty') askEmpty(true);
    else if (act === 'empty-no') askEmpty(false);
    else if (act === 'empty-yes') {
      askEmpty(false);
      const gone = items.map((i) => i.id);
      emptyTrash().then(() => {
        items = [];
        render();
        engine.library.itemsRemoved(gone);
        toast('The trash is empty.', 'info');
      }).catch((e: Error) => showNote(e.message, true));
    } else if (row && id) {
      if (act === 'purge') {
        setConfirm(row, true);
        window.setTimeout(() => { if (row.isConnected) setConfirm(row, false); }, 3000);
      }
      else if (act === 'purge-no') setConfirm(row, false);
      else if (act === 'restore') {
        const before = items;
        drop(row, id, 'Restored to the library.', true);
        restoreItem(id).then(() => {
          engine.library.itemsRestored([id]);
        }).catch((e: Error) => { items = before; render(); showNote(e.message, true); });
      } else if (act === 'undo') {
        setDisabled(btn, true);
        detailApi.trash(id).then(() => {
          const item = dropped.get(id);
          dropped.delete(id);
          if (item && row.isConnected) { items = [...items, item]; fillRow(row, item); paint(); } else void load();
          engine.library.itemsRemoved([id]);
        }).catch((e: Error) => showNote(e.message, true)).finally(() => setDisabled(btn, false));
      } else if (act === 'purge-yes') {
        const before = items;
        drop(row, id, 'Deleted for good.', false);
        purgeItem(id).then(() => {
          engine.library.itemsRemoved([id]);
        }).catch((e: Error) => { items = before; render(); showNote(e.message, true); });
      }
    }
  });

  engine.library.events.on('view', (view) => { if (view === 'trash') void load(); });
  const refreshHidden = (): void => { if (engine.library.view !== 'trash') void load(); };
  engine.library.events.on('items:removed', refreshHidden);
  engine.library.events.on('items:restored', refreshHidden);
  if (engine.library.view === 'trash') void load();
}
