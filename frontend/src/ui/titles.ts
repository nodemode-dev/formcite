import type { Engine, ViewId } from '../engine';
import { plural } from '../engine/review';
import { checkTitle, knownLine, MAX_SUGGESTIONS, TitleQueue } from '../engine/titles';
import { titlesApi, type Suggestion, type UntitledItem } from '../io/titles';
import { icon } from './icons';
import { el, patchList, q, setClass, setHidden, setText, setTitle } from './dom';
import { IMPORT_FILE, OPEN_ITEMS, reviewStart } from './start';
import { toast } from './toast';

const VIEW = 'titles' as ViewId;
const SLOTS = Array.from({ length: MAX_SUGGESTIONS }, (_, n) => `<button type="button" class="fc-tt-sug" data-act="pick" data-slot="${n}" hidden></button>`).join('');

const SHELL = `
<div class="fc-rv fc-tt">
  <div class="fc-rv-bar"><span class="fc-rv-summary"></span></div>
  <p class="fc-rv-note" role="status" aria-live="polite"></p>
  <div class="fc-rv-list" data-list="titles"></div>
  ${reviewStart('info', 'Every entry has a title', 'Imported entries that arrive without a title wait here, with suggestions, until you give them one.', IMPORT_FILE + OPEN_ITEMS)}
</div>`;

function rowNode(item: UntitledItem): HTMLElement {
  const n = el(`<article class="fc-tt-row">
    <span class="fc-tt-known"></span>
    <form class="fc-tt-form"><input class="fc-tt-input" type="text" placeholder="Type a title" aria-label="Title" autocomplete="off" spellcheck="true"><button type="submit" class="fc-rv-btn is-primary">Save</button></form>
    <div class="fc-tt-strip" role="group" aria-label="Suggested titles">${SLOTS}<button type="button" class="fc-tt-sug is-lookup" data-act="lookup" hidden>Look it up</button><span class="fc-tt-none" hidden>No suggestions from what this entry holds.</span></div>
  </article>`);
  fillRow(n, item);
  return n;
}

function fillRow(n: HTMLElement, item: UntitledItem): void {
  const line = knownLine(item.creators, item.year, item.container, item.files);
  setText(q(n, '.fc-tt-known'), line);
  setTitle(q(n, '.fc-tt-known'), line);
  const id = item.identifiers[0];
  const look = q(n, '[data-act="lookup"]');
  setHidden(look, !id);
  if (id) setTitle(look, `Ask the ${id.field} service for the title of ${id.value}`);
}

function fillSuggestions(n: HTMLElement, list: Suggestion[]): void {
  for (let i = 0; i < MAX_SUGGESTIONS; i++) {
    const b = q<HTMLButtonElement>(n, `[data-slot="${i}"]`);
    const s = list[i];
    setHidden(b, !s);
    setText(b, s ? s.title : '');
    setTitle(b, s ? `${s.title} · ${s.reason}` : '');
    b.dataset.title = s ? s.title : '';
  }
  setHidden(q(n, '.fc-tt-none'), list.length > 0);
}

export function mountTitles(engine: Engine, host: HTMLElement): void {
  host.append(el(SHELL));
  const root = q(host, '.fc-tt');
  const list = q(root, '[data-list="titles"]');
  const summary = q(root, '.fc-rv-summary');
  const note = q(root, '.fc-rv-note');
  const none = q(root, '.fc-rv-empty');
  const queue = new TitleQueue();
  const panes = host.closest<HTMLElement>('.fc-panes');
  const trashNav = document.querySelector<HTMLElement>('.fc-nav-item[data-view="trash"]');
  const nav = el<HTMLButtonElement>(`<button type="button" class="fc-nav-item" data-view="titles" aria-current="false">${icon('info', 14)}<span>Needs a title</span><span class="fc-nav-count"></span></button>`);
  trashNav?.after(nav);
  const badge = q(nav, '.fc-nav-count');
  let items: UntitledItem[] = [];
  let loadedOnce = false;
  let token = 0;
  const asked = new Set<string>();

  const showNote = (text: string, error = false): void => { setText(note, text); setClass(note, 'is-error', error); };

  queue.events.on('count', (n) => {
    setText(badge, n > 0 ? String(n) : '');
    setClass(badge, 'is-on', n > 0);
  });

  const askSuggestions = (row: HTMLElement, id: string): void => {
    if (asked.has(id)) return;
    asked.add(id);
    titlesApi.suggest(id).then((r) => { if (row.isConnected) fillSuggestions(row, r.suggestions); }).catch(() => asked.delete(id));
  };

  const render = (): void => {
    patchList(list, items, {
      key: (i) => i.id,
      create: (i) => { const n = rowNode(i); askSuggestions(n, i.id); return n; },
      update: fillRow,
    });
    setText(summary, queue.count ? `${plural(queue.count, 'entry needs a title', 'entries need a title')}. Type one or pick a suggestion, then press Enter.` : 'Every entry has a title');
    setHidden(none, items.length > 0 || !loadedOnce);
  };

  const load = async (): Promise<void> => {
    const mine = ++token;
    try {
      const page = await titlesApi.untitled(200, 0);
      if (mine !== token) return;
      items = page.items;
      loadedOnce = true;
      queue.setCount(page.total);
      render();
    } catch (e) {
      if (mine === token) showNote((e as Error).message, true);
    }
  };

  const recount = async (fromImport: boolean): Promise<void> => {
    try {
      const page = await titlesApi.untitled(1, 0);
      const rose = queue.setCount(page.total);
      if (fromImport && rose > 0) offer(rose);
    } catch { void 0; }
  };

  const open = (): void => { nav.click(); };

  const offer = (n: number): void => {
    const key = 'titles-needed';
    toast(n === 1 ? '1 imported entry needs a title' : `${n} imported entries need a title`, 'info', { key, ms: 9000 });
    const node = document.querySelector<HTMLElement>(`#toast-root .fc-toast[data-key="${key}"]`);
    if (node && !node.querySelector('.fc-toast-act')) {
      const act = el<HTMLButtonElement>('<button type="button" class="fc-toast-act">Give them titles</button>');
      act.addEventListener('click', () => { node.querySelector<HTMLButtonElement>('.fc-toast-close')?.click(); open(); });
      node.firstElementChild?.after(act);
    }
  };

  const save = (row: HTMLElement, id: string): void => {
    const input = q<HTMLInputElement>(row, '.fc-tt-input');
    const text = input.value.trim();
    const refused = checkTitle(text);
    if (refused) { showNote(refused, true); input.focus(); return; }
    const before = items;
    const at = items.findIndex((i) => i.id === id);
    items = items.filter((i) => i.id !== id);
    queue.setCount(queue.count - 1);
    showNote('');
    render();
    titlesApi.setTitle(id, text).then(() => {
      engine.library.events.emit('item:changed', id);
    }).catch((e: Error) => {
      items = before;
      queue.setCount(queue.count + 1);
      render();
      const back = list.querySelector<HTMLElement>(`[data-key="${CSS.escape(id)}"]`);
      if (back) { q<HTMLInputElement>(back, '.fc-tt-input').value = text; q<HTMLInputElement>(back, '.fc-tt-input').focus(); }
      showNote(`Not saved: ${e.message}`, true);
      void at;
    });
    const next = list.children[Math.min(at, list.children.length - 1)] as HTMLElement | undefined;
    next?.querySelector<HTMLInputElement>('.fc-tt-input')?.focus();
  };

  root.addEventListener('submit', (ev) => {
    ev.preventDefault();
    const row = (ev.target as HTMLElement).closest<HTMLElement>('.fc-tt-row');
    if (row?.dataset.key) save(row, row.dataset.key);
  });

  root.addEventListener('click', (ev) => {
    const btn = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-act]');
    const row = btn?.closest<HTMLElement>('.fc-tt-row');
    const id = row?.dataset.key;
    if (!btn || !row || !id) return;
    const input = q<HTMLInputElement>(row, '.fc-tt-input');
    if (btn.dataset.act === 'pick' && btn.dataset.title) {
      input.value = btn.dataset.title;
      input.focus();
      input.setSelectionRange(input.value.length, input.value.length);
    } else if (btn.dataset.act === 'lookup') {
      btn.disabled = true;
      setText(btn, 'Looking it up');
      titlesApi.lookUp(id).then((r) => {
        btn.dataset.act = 'pick';
        btn.dataset.title = r.title;
        setText(btn, `${r.service}: ${r.title}`);
        setTitle(btn, `${r.title} · ${r.reason}`);
      }).catch((e: Error) => {
        setText(btn, 'Look it up');
        showNote(e.message, true);
      }).finally(() => { btn.disabled = false; });
    }
  });

  root.addEventListener('keydown', (ev) => {
    if (ev.key !== 'ArrowRight' && ev.key !== 'ArrowLeft') return;
    const btn = (ev.target as HTMLElement).closest<HTMLButtonElement>('.fc-tt-sug');
    const strip = btn?.parentElement;
    if (!btn || !strip) return;
    const live = Array.from(strip.querySelectorAll<HTMLButtonElement>('.fc-tt-sug')).filter((b) => !b.hidden);
    const at = live.indexOf(btn) + (ev.key === 'ArrowRight' ? 1 : -1);
    live[(at + live.length) % live.length]?.focus();
    ev.preventDefault();
  });

  engine.library.events.on('view', (view) => {
    const on = view === VIEW;
    setClass(nav, 'is-active', on);
    nav.setAttribute('aria-current', on ? 'page' : 'false');
    if (on) void load();
  });
  nav.addEventListener('click', () => { if (panes && panes.dataset.view !== 'titles') panes.dataset.view = 'titles'; });
  engine.library.events.on('items:added', () => { void (engine.library.view === VIEW ? load() : recount(true)); });
  engine.library.events.on('items:removed', () => { void recount(false); });
  engine.library.events.on('items:restored', () => { void recount(false); });
  engine.library.events.on('library:switched', () => { void (engine.library.view === VIEW ? load() : recount(false)); });
  void recount(false);
}
