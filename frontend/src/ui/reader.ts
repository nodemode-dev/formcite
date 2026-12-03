import type { Engine, ViewId } from '../engine';
import { reader, type ReaderDoc, type ReaderPrefs, type ReaderState } from '../engine/reader';
import { readerApi } from '../io/reader';
import { el, escapeHtml, isMac, q, setClass, setDisabled, setHidden, setText, setTitle, setValue } from './dom';
import { icon } from './icons';
import { anyDialogOpen } from './menu';
import { inTauri } from './native-menu';
import { toast } from './toast';
import type { OutlineNode, PdfView } from './reader-view';
import '../styles/reader.css';

const MOD = isMac ? 'Cmd' : 'Ctrl';

export const READER_PANE = `
    <section class="fc-pane fc-view" data-pane="reader" aria-label="Paper">
      <h2 class="fc-pane-head">${icon('paper', 14)}<span>Paper</span></h2>
      <div class="fc-pane-body fc-rd-host" data-mount="reader"></div>
    </section>`;

const SCALES: Array<[string, string]> = [['page-width', 'Fit width'], ['page-fit', 'Fit page'], ['auto', 'Automatic'], ['0.5', '50%'], ['0.75', '75%'], ['1', '100%'], ['1.25', '125%'], ['1.5', '150%'], ['2', '200%'], ['3', '300%'], ['4', '400%']];

const btn = (act: string, name: string, label: string, extra = ''): string =>
  `<button type="button" class="fc-rd-btn is-icon" data-act="${act}" aria-label="${escapeHtml(label)}" title="${escapeHtml(label)}"${extra}>${icon(name, 16)}</button>`;

const BODY = `<div class="fc-rd" data-phase="idle">
  <div class="fc-rd-bar" role="toolbar" aria-label="Paper">
    <button type="button" class="fc-rd-btn fc-rd-back" data-act="back" title="Back (Esc)">${icon('back', 16)}<span>Back</span></button>
    ${btn('side', 'panelLeft', 'Pages and outline', ' aria-pressed="true"')}
    <span class="fc-rd-title"></span>
    <span class="fc-rd-pages"><input class="fc-rd-page" type="text" inputmode="numeric" autocomplete="off" spellcheck="false" aria-label="Page number" value=""><span class="fc-rd-of">of 0</span></span>
    <span class="fc-rd-zoom">
      ${btn('zoom-out', 'zoomOut', `Zoom out (${MOD}+-)`)}
      <select class="fc-rd-scale" aria-label="Zoom">${SCALES.map(([v, t]) => `<option value="${v}">${t}</option>`).join('')}<option value="custom" class="fc-rd-scale-custom" disabled hidden>100%</option></select>
      ${btn('zoom-in', 'zoomIn', `Zoom in (${MOD}++)`)}
    </span>
    <span class="fc-rd-sep" aria-hidden="true"></span>
    ${btn('find', 'search', `Find in the paper (${MOD}+F)`, ' aria-pressed="false"')}
    ${btn('dark', 'moon', 'Dark pages', ' aria-pressed="false"')}
    ${btn('system', 'external', 'Open in the system viewer')}
    ${btn('download', 'download', `Download a copy (${MOD}+S)`)}
    ${btn('print', 'print', `Print (${MOD}+P)`)}
  </div>
  <div class="fc-rd-body">
    <aside class="fc-rd-side" aria-label="Pages and outline">
      <div class="fc-rd-tabs" role="tablist" aria-label="Sidebar">
        <button type="button" class="fc-rd-tab" role="tab" data-tab="thumbs" aria-selected="true">Pages</button>
        <button type="button" class="fc-rd-tab" role="tab" data-tab="outline" aria-selected="false">Outline</button>
      </div>
      <div class="fc-rd-thumbs" role="tabpanel" aria-label="Pages"></div>
      <div class="fc-rd-outline" role="tabpanel" aria-label="Outline" hidden><p class="fc-rd-none">This paper has no outline.</p><div class="fc-rd-tree"></div></div>
    </aside>
    <div class="fc-rd-stage">
      <div class="fc-rd-scroll" tabindex="0" aria-label="Paper pages"><div class="pdfViewer"></div></div>
      <div class="fc-rd-find" role="search" hidden>
        <input class="fc-rd-find-q" type="search" placeholder="Find in the paper" aria-label="Find in the paper" autocomplete="off" spellcheck="false">
        <span class="fc-rd-find-n" role="status" aria-live="polite"></span>
        ${btn('find-prev', 'chevronUp', 'Previous match (Shift+Enter)')}
        ${btn('find-next', 'chevronDown', 'Next match (Enter)')}
        ${btn('find-close', 'close', 'Close (Esc)')}
      </div>
      <div class="fc-rd-veil" aria-live="polite">
        <div class="fc-rd-card">
          <p class="fc-rd-msg"></p>
          <div class="fc-rd-track"><div class="fc-rd-fill"></div></div>
          <div class="fc-rd-acts">
            <button type="button" class="fc-btn" data-act="retry">Try again</button>
            <button type="button" class="fc-btn" data-act="system">Open in the system viewer</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>`;

const isTyping = (t: EventTarget | null): boolean => t instanceof HTMLInputElement || t instanceof HTMLTextAreaElement || t instanceof HTMLSelectElement || (t instanceof HTMLElement && t.isContentEditable);

export function mountReader(engine: Engine, host: HTMLElement): void {
  host.append(el(BODY));
  const root = q<HTMLElement>(host, '.fc-rd');
  const title = q(root, '.fc-rd-title');
  const pageIn = q<HTMLInputElement>(root, '.fc-rd-page');
  const pageOf = q(root, '.fc-rd-of');
  const scaleSel = q<HTMLSelectElement>(root, '.fc-rd-scale');
  const custom = q<HTMLOptionElement>(root, '.fc-rd-scale-custom');
  const sideBtn = q<HTMLButtonElement>(root, '[data-act="side"]');
  const findBtn = q<HTMLButtonElement>(root, '.fc-rd-bar [data-act="find"]');
  const darkBtn = q<HTMLButtonElement>(root, '[data-act="dark"]');
  const tabs = Array.from(root.querySelectorAll<HTMLButtonElement>('.fc-rd-tab'));
  const thumbs = q<HTMLElement>(root, '.fc-rd-thumbs');
  const outline = q<HTMLElement>(root, '.fc-rd-outline');
  const tree = q<HTMLElement>(root, '.fc-rd-tree');
  const none = q<HTMLElement>(root, '.fc-rd-none');
  const scroll = q<HTMLDivElement>(root, '.fc-rd-scroll');
  const findBar = q<HTMLElement>(root, '.fc-rd-find');
  const findQ = q<HTMLInputElement>(root, '.fc-rd-find-q');
  const findN = q(root, '.fc-rd-find-n');
  const msg = q(root, '.fc-rd-msg');
  const fill = q<HTMLElement>(root, '.fc-rd-fill');
  const retryBtn = q<HTMLButtonElement>(root, '.fc-rd-acts [data-act="retry"]');
  const tools = Array.from(root.querySelectorAll<HTMLButtonElement>('.fc-rd-bar [data-act="zoom-in"], .fc-rd-bar [data-act="zoom-out"], .fc-rd-bar [data-act="find"], .fc-rd-bar [data-act="download"], .fc-rd-bar [data-act="print"]'));

  let view: PdfView | null = null;
  let viewLoad: Promise<PdfView> | null = null;
  let shownFor = '';
  let back: ViewId = 'library';
  let saveTimer = 0;

  const active = (): boolean => (engine.library.view as string) === 'reader';
  const setPressed = (b: HTMLElement, on: boolean): void => { if (b.getAttribute('aria-pressed') !== String(on)) b.setAttribute('aria-pressed', String(on)); };

  const loadView = (): Promise<PdfView> => {
    viewLoad ??= import('./reader-view').then(({ PdfView: Ctor }) => {
      view = new Ctor(scroll, {
        page: (page, count) => {
          if (document.activeElement !== pageIn) setValue(pageIn, String(page));
          setText(pageOf, `of ${count}`);
          queueSave();
        },
        scale: (value, scale) => {
          const known = SCALES.some(([v]) => v === value);
          const pct = `${Math.round(scale * 100)}%`;
          if (!known) setText(custom, pct);
          if (scaleSel.value !== (known ? value : 'custom')) scaleSel.value = known ? value : 'custom';
          queueSave();
        },
        find: (current, total, state) => {
          const text = !findQ.value ? '' : state === 1 && !total ? 'No matches' : total ? `${current} of ${total}` : state === 3 ? '' : findN.textContent ?? '';
          setText(findN, text);
          setClass(findBar, 'is-miss', state === 1 && !total);
        },
        progress: (f) => { const d = reader.state.doc; if (d) reader.progress(d.attachmentId, f); },
        outline: (nodes) => paintOutline(nodes),
        link: (url) => {
          if (!inTauri()) return false;
          readerApi.openUrl(url).catch((e: Error) => toast(`Could not open the link: ${e.message}`, 'error'));
          return true;
        },
      });
      return view;
    });
    return viewLoad;
  };

  const queueSave = (): void => {
    window.clearTimeout(saveTimer);
    saveTimer = window.setTimeout(() => {
      const d = reader.state.doc;
      if (!view || !d || reader.state.phase !== 'ready' || shownFor !== d.attachmentId) return;
      reader.remember(d.attachmentId, { page: view.page, scale: view.scaleValue });
    }, 250);
  };

  const paintOutline = (nodes: OutlineNode[]): void => {
    const list = (items: OutlineNode[]): HTMLElement => {
      const ul = document.createElement('ul');
      for (const n of items) {
        const li = document.createElement('li');
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'fc-rd-ol';
        b.textContent = n.title || 'Untitled';
        b.title = n.title;
        b.addEventListener('click', () => { if (n.url) { if (!inTauri()) window.open(n.url, '_blank', 'noopener'); else void readerApi.openUrl(n.url); } else view?.goDest(n.dest); });
        li.append(b);
        if (n.items.length) li.append(list(n.items));
        ul.append(li);
      }
      return ul;
    };
    tree.replaceChildren(...(nodes.length ? [list(nodes)] : []));
    setHidden(none, nodes.length > 0);
  };

  const applyPrefs = (p: Readonly<ReaderPrefs>): void => {
    setClass(root, 'is-side', p.side);
    setPressed(sideBtn, p.side);
    setClass(root, 'is-dark-page', p.darkPage);
    setPressed(darkBtn, p.darkPage);
    for (const t of tabs) {
      const on = t.dataset.tab === p.tab;
      if (t.getAttribute('aria-selected') !== String(on)) t.setAttribute('aria-selected', String(on));
      setClass(t, 'is-on', on);
    }
    setHidden(thumbs, p.tab !== 'thumbs');
    setHidden(outline, p.tab !== 'outline');
  };
  applyPrefs(reader.prefs);
  reader.events.on('prefs', applyPrefs);

  const paintState = (s: Readonly<ReaderState>): void => {
    if (root.dataset.phase !== s.phase) root.dataset.phase = s.phase;
    setText(title, s.doc?.title ?? (s.phase === 'idle' ? '' : 'Opening the paper'));
    setTitle(title, s.doc?.title ?? '');
    setText(msg, s.message || (s.phase === 'loading' ? 'Opening the paper' : ''));
    const known = s.progress !== null && s.phase === 'loading';
    setClass(root, 'is-known', known);
    const w = known ? `${Math.round((s.progress ?? 0) * 100)}%` : '';
    if (fill.style.width !== w) fill.style.width = w;
    const ready = s.phase === 'ready';
    for (const b of tools) setDisabled(b, !ready);
    setDisabled(pageIn as unknown as HTMLButtonElement, !ready);
    setDisabled(scaleSel as unknown as HTMLButtonElement, !ready);
    setHidden(retryBtn, s.phase !== 'error');
  };
  paintState(reader.state);

  const enter = (): void => {
    if (!active()) {
      back = (engine.library.view as string) === 'reader' ? 'library' : engine.library.view;
      engine.library.setView('reader' as ViewId);
    }
  };

  const show = async (d: ReaderDoc): Promise<void> => {
    enter();
    const v = await loadView();
    if (shownFor === d.attachmentId && v.loaded) {
      reader.loaded(d.attachmentId);
      scroll.focus({ preventScroll: true });
      return;
    }
    shownFor = d.attachmentId;
    closeFind();
    tree.replaceChildren();
    setHidden(none, true);
    try {
      await v.open(readerApi.fileUrl(d.attachmentId), readerApi.fileHeaders(), reader.spot(d.attachmentId));
      if (reader.state.doc?.attachmentId !== d.attachmentId) return;
      reader.loaded(d.attachmentId);
      v.thumbs(thumbs, (n) => v.goto(n));
      if (active()) scroll.focus({ preventScroll: true });
    } catch (e) {
      if (e instanceof Error && e.message === 'superseded') return;
      shownFor = '';
      reader.failed(d.attachmentId, e);
    }
  };

  reader.events.on('state', (s) => {
    paintState(s);
    if (s.phase === 'resolving') enter();
  });
  reader.events.on('show', (d) => { void show(d); });
  reader.events.on('close', () => {
    closeFind();
    if (active()) engine.library.setView(back);
  });
  engine.library.events.on('view', (v) => { if ((v as string) !== 'reader') closeFind(); });

  const openFind = (): void => {
    if (reader.state.phase !== 'ready') return;
    setHidden(findBar, false);
    setPressed(findBtn, true);
    const sel = window.getSelection()?.toString().trim();
    if (sel && sel.length < 120 && !sel.includes('\n')) findQ.value = sel;
    findQ.focus();
    findQ.select();
    if (findQ.value) view?.find(findQ.value);
  };
  function closeFind(): void {
    if (findBar.hidden) return;
    setHidden(findBar, true);
    setPressed(findBtn, false);
    setText(findN, '');
    view?.findClose();
    if (active()) scroll.focus({ preventScroll: true });
  }

  const download = async (): Promise<void> => {
    const d = reader.state.doc;
    const data = await view?.data();
    if (!d || !data) return;
    const url = URL.createObjectURL(new Blob([data as BlobPart], { type: 'application/pdf' }));
    const a = document.createElement('a');
    a.href = url;
    a.download = /\.pdf$/i.test(d.name) ? d.name : `${d.name}.pdf`;
    document.body.append(a);
    a.click();
    a.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 30_000);
  };

  let printing = false;
  const print = async (): Promise<void> => {
    if (!view || printing) return;
    printing = true;
    let last = 0;
    try {
      const sheet = await view.print((done, total) => { if (done === 1 || done - last >= 10 || done === total) { last = done; toast(`Preparing to print: page ${done} of ${total}`); } });
      if (!sheet) return;
      document.body.append(sheet);
      const urls = (sheet.dataset.urls ?? '').split(' ').filter(Boolean);
      const done = (): void => { sheet.remove(); for (const u of urls) URL.revokeObjectURL(u); };
      window.addEventListener('afterprint', done, { once: true });
      await Promise.all(Array.from(sheet.querySelectorAll('img')).map((img) => img.decode().catch(() => undefined)));
      window.print();
    } catch (e) {
      toast(`Could not print: ${e instanceof Error ? e.message : String(e)}`, 'error');
    } finally {
      printing = false;
    }
  };

  const openSystem = (): void => {
    const d = reader.state.doc;
    if (!d) { toast('There is no PDF to open yet.'); return; }
    readerApi.openSystem(d.attachmentId).then(
      (r) => toast(String(r.opened_with ?? '') === 'formpdf' ? 'Opened in FormPDF.' : 'Opened in the system PDF viewer.'),
      (e: Error) => toast(`Could not open: ${e.message}`, 'error'),
    );
  };

  const goBack = (): void => reader.close();

  root.addEventListener('click', (e) => {
    const b = (e.target as Element).closest<HTMLButtonElement>('[data-act]');
    if (!b || b.disabled) return;
    const act = b.dataset.act;
    if (act === 'back') goBack();
    else if (act === 'side') reader.setPrefs({ side: !reader.prefs.side });
    else if (act === 'dark') reader.setPrefs({ darkPage: !reader.prefs.darkPage });
    else if (act === 'zoom-in') view?.zoom(1);
    else if (act === 'zoom-out') view?.zoom(-1);
    else if (act === 'find') { if (findBar.hidden) openFind(); else closeFind(); }
    else if (act === 'find-next') view?.find(findQ.value, false);
    else if (act === 'find-prev') view?.find(findQ.value, true);
    else if (act === 'find-close') closeFind();
    else if (act === 'system') openSystem();
    else if (act === 'download') void download();
    else if (act === 'print') void print();
    else if (act === 'retry') { const id = reader.state.itemId ?? reader.state.doc?.itemId; if (id) { shownFor = ''; void reader.open(id); } }
  });
  for (const t of tabs) t.addEventListener('click', () => reader.setPrefs({ tab: t.dataset.tab === 'outline' ? 'outline' : 'thumbs' }));
  scaleSel.addEventListener('change', () => { if (scaleSel.value !== 'custom') { view?.setScale(scaleSel.value); scroll.focus({ preventScroll: true }); } });
  const commitPage = (): void => {
    const n = Number.parseInt(pageIn.value, 10);
    if (view && Number.isFinite(n)) view.goto(n);
    if (view) setValue(pageIn, String(view.page));
  };
  pageIn.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') { e.preventDefault(); commitPage(); scroll.focus({ preventScroll: true }); }
    else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); if (view) pageIn.value = String(view.page); scroll.focus({ preventScroll: true }); }
  });
  pageIn.addEventListener('blur', () => { if (view) pageIn.value = String(view.page); });
  pageIn.addEventListener('focus', () => pageIn.select());
  findQ.addEventListener('input', () => view?.find(findQ.value));
  findQ.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') { e.preventDefault(); view?.find(findQ.value, e.shiftKey); }
    else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); closeFind(); }
  });

  window.addEventListener('keydown', (e) => {
    if (!active() || e.defaultPrevented || anyDialogOpen() || document.querySelector('.fc-menu:not([hidden])')) return;
    if (!host.contains(document.activeElement) && document.activeElement !== document.body && document.activeElement !== null) return;
    const mod = isMac ? e.metaKey : e.ctrlKey;
    const k = e.key;
    let done = true;
    if (mod && !e.altKey && (k === 'f' || k === 'F') && !e.shiftKey) openFind();
    else if (mod && (k === 'g' || k === 'G')) { if (!findBar.hidden) view?.find(findQ.value, e.shiftKey); else done = false; }
    else if (k === 'F3') view?.find(findQ.value, e.shiftKey);
    else if (mod && !e.altKey && (k === '=' || k === '+')) view?.zoom(1);
    else if (mod && !e.altKey && (k === '-' || k === '_')) view?.zoom(-1);
    else if (mod && !e.altKey && k === '0') view?.setScale('page-width');
    else if (mod && !e.altKey && !e.shiftKey && (k === 'p' || k === 'P')) void print();
    else if (mod && !e.altKey && !e.shiftKey && (k === 's' || k === 'S')) void download();
    else if (mod) done = false;
    else if (k === 'Escape') { if (!findBar.hidden) closeFind(); else goBack(); }
    else if (isTyping(e.target)) done = false;
    else if (k === 'ArrowRight' || k === 'n' || k === 'j') view?.step(1);
    else if (k === 'ArrowLeft' || k === 'p' || k === 'k') view?.step(-1);
    else if (k === 'Home' && view) view.goto(1);
    else if (k === 'End' && view) view.goto(view.pages);
    else if ((k === 'PageDown' || k === 'PageUp' || k === ' ') && document.activeElement !== scroll) {
      const dir = k === 'PageUp' || (k === ' ' && e.shiftKey) ? -1 : 1;
      scroll.scrollBy({ top: dir * scroll.clientHeight * 0.9 });
    } else done = false;
    if (done) { e.preventDefault(); e.stopPropagation(); }
  }, true);
}

export function openPaper(itemId: string): void {
  void reader.open(itemId);
}
