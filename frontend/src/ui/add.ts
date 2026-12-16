import type { Engine } from '../engine';
import { Adding } from '../engine/add';
import { onAndroid, saveOnDevice } from './android';
import { delayedIndicator, el, q, setClass, setHidden, setText } from './dom';
import { toast } from './toast';

const S = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"';
const PLUS = `<svg ${S}><path d="M12 5v14M5 12h14"/></svg>`;
const CLOSE = `<svg ${S}><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>`;

type Tab = 'id' | 'import' | 'export';

const DIALOG = `
<div class="fc-add">
  <div class="fc-add-scrim" data-close aria-hidden="true"></div>
  <div class="fc-add-panel" role="dialog" aria-modal="true" aria-labelledby="fc-add-title" tabindex="-1">
    <header class="fc-add-head">
      <h2 class="fc-add-title" id="fc-add-title">Add to the library</h2>
      <button type="button" class="fc-add-x" data-close aria-label="Close">${CLOSE}</button>
    </header>
    <div class="fc-add-tabs" role="tablist" aria-label="Ways to add">
      <button type="button" class="fc-add-tab is-on" data-tab="id" role="tab" aria-selected="true">By identifier</button>
      <button type="button" class="fc-add-tab" data-tab="import" role="tab" aria-selected="false" tabindex="-1">Import</button>
      <button type="button" class="fc-add-tab" data-tab="export" role="tab" aria-selected="false" tabindex="-1">Export</button>
    </div>
    <div class="fc-add-sections"></div>
  </div>
</div>`;

export function mountAdd(engine: Engine, host: HTMLElement): void {
  const adding = new Adding(engine.library);
  const overlay = document.getElementById('overlay-root') ?? document.body;
  const open = el<HTMLButtonElement>(`<button type="button" class="fc-btn fc-add-open" title="Add, import or export">${PLUS}<span>Add</span></button>`);
  host.append(open);
  const dlg = el<HTMLElement>(DIALOG);
  overlay.append(dlg);
  const body = q<HTMLElement>(dlg, '.fc-add-sections');
  const panel = q<HTMLElement>(dlg, '.fc-add-panel');
  const tabs = Array.from(dlg.querySelectorAll<HTMLButtonElement>('.fc-add-tab'));
  const sections = new Map<Tab, HTMLElement>();
  let current: Tab = 'id';
  let returnTo: HTMLElement | null = null;

  const show = (tab: Tab): void => {
    current = tab;
    for (const t of tabs) {
      const on = t.dataset.tab === tab;
      setClass(t, 'is-on', on);
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
    }
    for (const [k, s] of sections) setHidden(s, k !== tab);
  };
  const first = (): HTMLElement => sections.get(current)?.querySelector<HTMLElement>('input:not([type="file"]):not([type="checkbox"]), select, textarea') ?? panel;
  const isOpen = (): boolean => dlg.classList.contains('is-open');
  const openDialog = (): void => {
    if (isOpen()) return;
    returnTo = document.activeElement instanceof HTMLElement ? document.activeElement : open;
    setClass(dlg, 'is-open', true);
    first().focus({ preventScroll: true });
  };
  const close = (): void => {
    if (!isOpen()) return;
    setClass(dlg, 'is-open', false);
    (returnTo && returnTo.isConnected ? returnTo : open).focus({ preventScroll: true });
    returnTo = null;
  };

  open.addEventListener('click', openDialog);
  for (const t of tabs) t.addEventListener('click', () => show(t.dataset.tab as Tab));
  q(dlg, '.fc-add-tabs').addEventListener('keydown', (e) => {
    const k = (e as KeyboardEvent).key;
    const i = tabs.findIndex((t) => t.dataset.tab === current);
    const next = k === 'ArrowRight' ? tabs[(i + 1) % tabs.length] : k === 'ArrowLeft' ? tabs[(i + tabs.length - 1) % tabs.length] : null;
    if (!next) return;
    e.preventDefault();
    show(next.dataset.tab as Tab);
    next.focus();
  });
  for (const c of dlg.querySelectorAll('[data-close]')) c.addEventListener('click', close);
  window.addEventListener('keydown', (e) => {
    if (!isOpen()) return;
    if (e.key === 'Escape') { e.preventDefault(); close(); return; }
    if (e.key !== 'Tab') return;
    const stops = Array.from(panel.querySelectorAll<HTMLElement>('button, input, select, textarea')).filter((n) => !n.closest('[hidden]') && !(n as HTMLButtonElement).disabled && n.tabIndex >= 0 && n.getAttribute('type') !== 'file');
    if (!stops.length) return;
    const at = stops.indexOf(document.activeElement as HTMLElement);
    const to = e.shiftKey ? (at <= 0 ? stops[stops.length - 1] : null) : (at === stops.length - 1 || at < 0 ? stops[0] : null);
    if (to) { e.preventDefault(); to.focus(); }
  });

  sections.set('id', mountIdentifier(adding, body));
  const imp = mountImport(adding, body);
  sections.set('import', imp.node);
  const exp = mountExport(engine, adding, body);
  sections.set('export', exp.node);
  show('id');
  mountDrop(adding, overlay, q<HTMLElement>(imp.node, '.fc-add-line'));
  void adding.loadFormats().then((fs) => {
    const names = fs.map((f) => f.name);
    imp.setFormats(names);
    exp.setFormats(names);
  }).catch(() => undefined);
}

function hasFiles(e: DragEvent): boolean {
  return Array.from(e.dataTransfer?.types ?? []).includes('Files');
}

async function dropOne(adding: Adding, f: File, line: HTMLElement): Promise<void> {
  const path = (f as File & { path?: string }).path;
  if (/\.pdf$/i.test(f.name) || f.type === 'application/pdf') {
    say(line, true, `Identifying ${f.name}...`);
    const r = await adding.identify(path ? path : f);
    say(line, r.ok, `${f.name}: ${r.text}`);
    toast(`${f.name}: ${r.text}`, r.ok ? 'info' : 'error');
    return;
  }
  const fmt = adding.formatForName(f.name);
  if (!fmt) { toast(`${f.name}: not a PDF or a known import format.`, 'error'); return; }
  const r = await adding.importText(await f.text(), fmt);
  say(line, r.ok, `${f.name}: ${r.text}`);
  toast(`${f.name}: ${r.text}`, r.ok ? 'info' : 'error');
}

function mountDrop(adding: Adding, overlay: HTMLElement, line: HTMLElement): void {
  const zone = el<HTMLElement>(`<div class="fc-add-drop" aria-hidden="true"><p class="fc-add-drop-text">Drop PDF files to identify them, or BibTeX, RIS and CSL-JSON files to import them</p></div>`);
  overlay.append(zone);
  let depth = 0;
  const off = (): void => { depth = 0; setClass(zone, 'is-on', false); };
  window.addEventListener('dragenter', (e) => { if (!hasFiles(e)) return; depth += 1; setClass(zone, 'is-on', true); });
  window.addEventListener('dragleave', () => { depth = Math.max(0, depth - 1); if (depth === 0) off(); });
  window.addEventListener('dragover', (e) => { if (hasFiles(e)) e.preventDefault(); });
  window.addEventListener('drop', (e) => {
    if (!hasFiles(e)) return;
    e.preventDefault();
    off();
    const files = Array.from(e.dataTransfer?.files ?? []);
    void (async () => { for (const f of files) await dropOne(adding, f, line); })();
  });
}

function mountExport(engine: Engine, adding: Adding, body: HTMLElement): { node: HTMLElement; setFormats: (names: string[]) => void } {
  const s = el<HTMLElement>(`
<section class="fc-add-sec" data-sec="export" hidden>
  <div class="fc-add-body">
    <div class="fc-add-field">
      <label class="fc-add-label" for="fc-add-export-format">Format</label>
      <select class="fc-add-select" id="fc-add-export-format"></select>
    </div>
    <p class="fc-add-note">Exports <span class="fc-add-scope"></span></p>
    <p class="fc-add-line" aria-live="polite"></p>
  </div>
  <footer class="fc-add-foot">
    <button type="button" class="fc-btn is-primary" data-act="export">Export</button>
  </footer>
</section>`);
  body.append(s);
  const sel = q<HTMLSelectElement>(s, 'select');
  const scope = q<HTMLElement>(s, '.fc-add-scope');
  const line = q<HTMLElement>(s, '.fc-add-line');
  setText(scope, engine.library.scope.label);
  engine.library.events.on('scope', (sc) => setText(scope, sc.label));
  q(s, '[data-act="export"]').addEventListener('click', () => {
    if (!sel.value) { say(line, false, 'No export format is available.'); return; }
    const stop = busy(s);
    void adding.exportScope(sel.value).then((r) => {
      stop();
      say(line, r.ok, r.text);
      if (!r.ok) return;
      if (onAndroid()) {
        void saveOnDevice(r.name, 'text/plain', r.body).then((saved) => { if (saved) say(line, true, `Saved as ${saved}.`); });
        return;
      }
      const url = URL.createObjectURL(new Blob([r.body], { type: 'text/plain;charset=utf-8' }));
      const a = document.createElement('a');
      a.href = url;
      a.download = r.name;
      a.click();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
  });
  return { node: s, setFormats: (names) => fillSelect(sel, names) };
}

function fillSelect(sel: HTMLSelectElement, names: string[]): void {
  for (const n of names) {
    if (sel.querySelector(`option[value="${n}"]`)) continue;
    const o = document.createElement('option');
    o.value = n;
    o.textContent = n;
    sel.append(o);
  }
}

function mountImport(adding: Adding, body: HTMLElement): { node: HTMLElement; setFormats: (names: string[]) => void } {
  const s = el<HTMLElement>(`
<section class="fc-add-sec" data-sec="import" hidden>
  <div class="fc-add-body">
    <div class="fc-add-field">
      <label class="fc-add-label" for="fc-add-import-format">Format</label>
      <div class="fc-add-row">
        <select class="fc-add-select" id="fc-add-import-format"><option value="">Detect format</option></select>
        <label class="fc-btn fc-add-pick">Choose file<input type="file" accept=".bib,.bibtex,.ris,.json,.txt" hidden></label>
        <span class="fc-add-file"></span>
      </div>
    </div>
    <textarea class="fc-add-area" spellcheck="false" placeholder="Paste BibTeX, RIS or CSL-JSON here" aria-label="Records to import"></textarea>
    <p class="fc-add-line" aria-live="polite"></p>
  </div>
  <footer class="fc-add-foot">
    <label class="fc-add-check"><input type="checkbox" data-opt="keywords">Turn keywords into tags</label>
    <button type="button" class="fc-btn is-primary" data-act="import">Import</button>
  </footer>
</section>`);
  body.append(s);
  const keywords = q<HTMLInputElement>(s, '[data-opt="keywords"]');
  keywords.checked = adding.keywordsAsTags;
  keywords.addEventListener('change', () => { adding.keywordsAsTags = keywords.checked; });
  const sel = q<HTMLSelectElement>(s, 'select');
  const area = q<HTMLTextAreaElement>(s, 'textarea');
  const file = q<HTMLInputElement>(s, 'input[type="file"]');
  const fileName = q<HTMLElement>(s, '.fc-add-file');
  const line = q<HTMLElement>(s, '.fc-add-line');
  file.addEventListener('change', () => {
    const f = file.files?.[0];
    if (!f) return;
    setText(fileName, f.name);
    const fmt = adding.formatForName(f.name);
    if (fmt) sel.value = fmt;
    void f.text().then((t) => { area.value = t; });
  });
  q(s, '[data-act="import"]').addEventListener('click', () => {
    const text = area.value;
    if (!text.trim()) { say(line, false, 'Paste records or choose a file first.'); return; }
    const stop = busy(s);
    void adding.importText(text, sel.value || null).then((r) => { stop(); say(line, r.ok, r.text); });
  });
  return { node: s, setFormats: (names) => fillSelect(sel, names) };
}

function busy(node: HTMLElement): () => void {
  return delayedIndicator(() => setClass(node, 'is-busy', true), () => setClass(node, 'is-busy', false));
}

function say(line: HTMLElement, ok: boolean, text: string): void {
  setClass(line, 'is-error', !ok);
  setText(line, text);
}

function mountIdentifier(adding: Adding, body: HTMLElement): HTMLElement {
  const s = el<HTMLElement>(`
<section class="fc-add-sec" data-sec="id">
  <div class="fc-add-body">
    <div class="fc-add-field">
      <label class="fc-add-label" for="fc-add-id">Paste a DOI, arXiv id, ISBN or PubMed ID, or a link to one</label>
      <input id="fc-add-id" class="fc-add-input" type="text" spellcheck="false" autocomplete="off" placeholder="arXiv:2402.06196, 10.1038/nature12373, ISBN 978-0-13-468599-1, PMID: 123">
    </div>
    <p class="fc-add-line" aria-live="polite"></p>
  </div>
  <footer class="fc-add-foot">
    <button type="button" class="fc-btn" data-act="preview">Look up</button>
    <button type="button" class="fc-btn is-primary" data-act="add">Add</button>
  </footer>
</section>`);
  body.append(s);
  const input = q<HTMLInputElement>(s, 'input');
  const line = q<HTMLElement>(s, '.fc-add-line');
  const run = async (act: 'preview' | 'add'): Promise<void> => {
    const text = input.value.trim();
    if (!text) { say(line, false, 'Type an identifier first.'); return; }
    const stop = busy(s);
    const r = act === 'add' ? await adding.add(text) : await adding.preview(text);
    stop();
    say(line, r.ok, r.text);
  };
  q(s, '[data-act="preview"]').addEventListener('click', () => void run('preview'));
  q(s, '[data-act="add"]').addEventListener('click', () => void run('add'));
  input.addEventListener('keydown', (e) => { if (e.key === 'Enter') void run('add'); });
  input.addEventListener('input', () => {
    const kind = identifierKind(input.value);
    say(line, true, kind ? `${kind}. Press Enter to add it.` : '');
  });
  return s;
}

const ID_KINDS: Array<[RegExp, string]> = [
  [/^(?:arxiv\s*[:=]?\s*|(?:https?:\/\/)?(?:www\.|export\.)?arxiv\.org\/(?:abs|pdf)\/)?(?:\d{4}\.\d{4,5}|[a-z][a-z.-]*\/\d{7})(?:v\d+)?(?:\.pdf)?\/?$/i, 'An arXiv id'],
  [/^(?:doi\s*[:=]?\s*|(?:https?:\/\/)?(?:dx\.)?doi\.org\/)?10\.\d{4,9}\/\S+$/i, 'A DOI'],
  [/^(?:pmid\s*[:=]?\s*|pubmed\s*[:=]?\s*|(?:https?:\/\/)?pubmed\.ncbi\.nlm\.nih\.gov\/)\d{1,8}\/?$/i, 'A PubMed ID'],
  [/^(?:isbn(?:-1[03])?\s*[:=]?\s*)?(?:97[89][\s-]?)?\d[\d\s-]{7,14}[\dx]$/i, 'An ISBN'],
];

function identifierKind(text: string): string {
  const t = text.trim();
  if (!t) return '';
  return ID_KINDS.find(([re]) => re.test(t))?.[1] ?? '';
}
