import type { Engine } from '../engine';
import { DetailModel, FIELDS, ROLES, TYPES, creatorBlank, fieldText, newCreator, sizeText, type Creator, type DetailState, type FieldSpec } from '../engine/detail';
import { detailApi, type Attachment, type Fulltext, type ItemDetail, type Note } from '../io/detail';
import { delayedIndicator, el, escapeHtml, isMac, patchList, q, setClass, setDisabled, setHidden, setText, setTitle, setValue, type Disposer } from './dom';
import { icon } from './icons';
import { reader } from '../engine/reader';
import { toast } from './toast';
import { onTitleFieldMode, titleFieldMode } from '../engine/preferences';

const ICON = {
  pdf: '<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 1.5h5.5L13 5v9.5H4z"/><path d="M9.5 1.5V5H13M6 9h5M6 11.5h3.5"/></svg>',
  trash: '<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><path d="M3 4.5h10M6.5 4.5V3h3v1.5M4.5 4.5l.6 8.5h5.8l.6-8.5"/></svg>',
  open: '<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><path d="M9 3h4v4M13 3L7.5 8.5M11 9.5V13H3V5h3.5"/></svg>',
  remove: '<svg viewBox="0 0 16 16" width="10" height="10" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M4 4l8 8M12 4l-8 8"/></svg>',
  up: '<svg viewBox="0 0 16 16" width="10" height="10" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 10l4-4 4 4"/></svg>',
  down: '<svg viewBox="0 0 16 16" width="10" height="10" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 6l4 4 4-4"/></svg>',
  org: '<svg viewBox="0 0 16 16" width="12" height="12" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"><path d="M3 13.5V4l5-2 5 2v9.5M2 13.5h12M6 6.5h1M9 6.5h1M6 9h1M9 9h1"/></svg>',
  add: '<svg viewBox="0 0 16 16" width="10" height="10" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M8 3v10M3 8h10"/></svg>',
};

const ROLE_OPTIONS = ROLES.map((r) => `<option value="${r}">${r}</option>`).join('');

const CREATORS = `<div class="fc-dt-cr-sec">
  <div class="fc-dt-cr-head"><span class="fc-dt-label">Creators</span><span class="fc-dt-mark" aria-hidden="true"></span></div>
  <div class="fc-dt-cr-box" role="list" aria-label="Creators"></div>
  <div class="fc-dt-cr-foot"><button type="button" class="fc-dt-btn fc-dt-cr-add">${ICON.add}<span>Add creator</span></button></div>
  <p class="fc-dt-error fc-dt-cr-error" role="alert"></p>
</div>`;

function creatorRow(c: Creator): HTMLElement {
  const node = el(`<div class="fc-dt-cr" role="listitem">
    <input class="fc-dt-input fc-dt-cr-family" type="text" spellcheck="false" autocomplete="off" placeholder="Family" aria-label="Family name">
    <input class="fc-dt-input fc-dt-cr-given" type="text" spellcheck="false" autocomplete="off" placeholder="Given" aria-label="Given name">
    <select class="fc-dt-input fc-dt-cr-role" aria-label="Role">${ROLE_OPTIONS}</select>
    <button type="button" class="fc-dt-cr-btn fc-dt-cr-single" tabindex="-1" aria-pressed="false" title="One name field, for an institution">${ICON.org}</button>
    <button type="button" class="fc-dt-cr-btn fc-dt-cr-up" tabindex="-1" title="Move up (Alt+Up)">${ICON.up}</button>
    <button type="button" class="fc-dt-cr-btn fc-dt-cr-down" tabindex="-1" title="Move down (Alt+Down)">${ICON.down}</button>
    <button type="button" class="fc-dt-cr-btn fc-dt-cr-x" tabindex="-1" title="Remove creator">${ICON.remove}</button>
  </div>`);
  fillCreator(node, c);
  return node;
}

function fillCreator(node: HTMLElement, c: Creator): void {
  const family = q<HTMLInputElement>(node, '.fc-dt-cr-family');
  const given = q<HTMLInputElement>(node, '.fc-dt-cr-given');
  const role = q<HTMLSelectElement>(node, '.fc-dt-cr-role');
  setClass(node, 'is-single', c.single);
  const single = q(node, '.fc-dt-cr-single');
  if (single.getAttribute('aria-pressed') !== String(c.single)) single.setAttribute('aria-pressed', String(c.single));
  const famText = c.single ? c.literal : c.family;
  if (family.value !== famText) family.value = famText;
  if (given.value !== c.given) given.value = c.given;
  const ph = c.single ? 'Institution name' : 'Family';
  if (family.placeholder !== ph) family.placeholder = ph;
  if (role.value !== c.role) role.value = c.role;
  setClass(node, 'is-error', false);
}

function readRow(node: HTMLElement, base: Creator): Creator {
  const family = q<HTMLInputElement>(node, '.fc-dt-cr-family').value;
  const given = q<HTMLInputElement>(node, '.fc-dt-cr-given').value;
  const role = q<HTMLSelectElement>(node, '.fc-dt-cr-role').value;
  return base.single ? { ...base, role, literal: family, given: '', family: '' } : { ...base, role, family, given, literal: '' };
}

type Control = HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement;

interface Row { spec: FieldSpec; node: HTMLElement; control: Control; busy: Disposer | null }

const AUTO_SIZE = typeof CSS !== 'undefined' && CSS.supports('field-sizing', 'content');

function markOverflow(control: Control): void {
  const row = control.closest<HTMLElement>('.fc-dt-row');
  if (!row || !control.clientHeight) return;
  const fixed = control.closest('.fc-dt')?.getAttribute('data-title-field') !== 'grow';
  const over = fixed && control.scrollHeight > control.clientHeight + 1 ? 'true' : 'false';
  if (row.getAttribute('data-overflow') !== over) row.setAttribute('data-overflow', over);
}

function fit(control: Control): void {
  if (!control.classList.contains('fc-dt-title')) return;
  markOverflow(control);
  if (AUTO_SIZE) return;
  if (control.closest('.fc-dt')?.getAttribute('data-title-field') !== 'grow') { control.style.removeProperty('height'); return; }
  control.style.height = '0';
  control.style.height = `${control.scrollHeight + 2}px`;
}

function fieldRow(spec: FieldSpec): HTMLElement {
  const id = `fc-dt-${spec.key.toLowerCase()}`;
  let control: string;
  if (spec.kind === 'type') {
    control = `<select class="fc-dt-input" id="${id}">${TYPES.map((t) => `<option value="${t}">${t}</option>`).join('')}</select>`;
  } else if (spec.kind === 'block') {
    control = `<textarea class="fc-dt-input fc-dt-block" id="${id}" spellcheck="true"></textarea>`;
  } else if (spec.key === 'title') {
    control = `<textarea class="fc-dt-input fc-dt-title" id="${id}" rows="1" spellcheck="true" autocomplete="off" aria-multiline="false"></textarea>`;
  } else {
    control = `<input class="fc-dt-input" id="${id}" type="text" spellcheck="false" autocomplete="off">`;
  }
  const hint = spec.key === 'title' ? `<span class="fc-dt-hint" id="${id}-hint">Enter to save</span>` : '';
  if (hint) control = control.replace('<textarea ', `<textarea aria-describedby="${id}-hint" `);
  return el(`<div class="fc-dt-row${spec.kind === 'block' ? ' is-block' : ''}" data-field="${escapeHtml(spec.key)}">
    <label class="fc-dt-label" for="${id}">${escapeHtml(spec.label)}</label>${hint}${control}<span class="fc-dt-mark" aria-hidden="true"></span></div>`);
}

const DT_TABS: Array<[string, string]> = [['info', 'Info'], ['abstract', 'Abstract'], ['tags', 'Tags'], ['files', 'Files'], ['notes', 'Notes']];

const SHELL = `<div class="fc-dt is-empty">
  <div class="fc-dt-head">
    <span class="fc-dt-status" role="status"></span>
    <button type="button" class="fc-dt-btn fc-dt-pdf is-off" title="View the paper in FormCite" disabled>${ICON.pdf}<span class="fc-dt-pdf-text">View paper</span></button>
    <button type="button" class="fc-dt-btn fc-dt-sys is-off" title="Open the PDF in the system viewer" aria-label="Open the PDF in the system viewer" disabled>${icon('external', 14)}</button>
    <button type="button" class="fc-dt-btn fc-dt-arxiv is-off" title="Open this paper's page on arxiv.org in the web browser" disabled>${ICON.open}<span>Open on arXiv</span></button>
    <button type="button" class="fc-dt-btn fc-dt-trash" title="Move to trash">${ICON.trash}<span class="fc-dt-trash-text">Trash</span></button>
  </div>
  <p class="fc-dt-error" role="alert"></p>
  <div class="fc-dt-tabs" role="tablist" aria-label="Item details">${DT_TABS.map(([id, label], i) => `<button type="button" class="fc-dt-tab${i === 0 ? ' is-on' : ''}" role="tab" id="fc-dt-t-${id}" aria-controls="fc-dt-p-${id}" aria-selected="${i === 0}" tabindex="${i === 0 ? 0 : -1}" data-tab="${id}">${label}<span class="fc-dt-count fc-dt-tab-count"></span></button>`).join('')}</div>
  <div class="fc-dt-page" data-page="info" id="fc-dt-p-info" role="tabpanel" aria-labelledby="fc-dt-t-info"><div class="fc-dt-fields"></div></div>
  <div class="fc-dt-page" data-page="abstract" id="fc-dt-p-abstract" role="tabpanel" aria-labelledby="fc-dt-t-abstract" hidden></div>
  <section class="fc-dt-sec fc-dt-tags-sec fc-dt-page" data-page="tags" id="fc-dt-p-tags" role="tabpanel" aria-labelledby="fc-dt-t-tags" hidden>
    <div class="fc-dt-tags"></div>
    <input class="fc-dt-input fc-dt-tag-input" type="text" placeholder="Add a tag and press Enter" autocomplete="off">
  </section>
  <section class="fc-dt-sec fc-dt-page" data-page="files" id="fc-dt-p-files" role="tabpanel" aria-labelledby="fc-dt-t-files" hidden>
    <h3 class="fc-dt-sec-title">Attachments <span class="fc-dt-count fc-dt-att-count"></span></h3>
    <div class="fc-dt-list fc-dt-atts"></div>
  </section>
  <section class="fc-dt-sec fc-dt-page" data-page="notes" id="fc-dt-p-notes" role="tabpanel" aria-labelledby="fc-dt-t-notes" hidden>
    <h3 class="fc-dt-sec-title">Notes <span class="fc-dt-count fc-dt-note-count"></span></h3>
    <div class="fc-dt-list fc-dt-notes"></div>
    <input class="fc-dt-input fc-dt-note-input" type="text" placeholder="Add a note and press Enter" autocomplete="off">
    <p class="fc-dt-error fc-dt-note-error" role="alert"></p>
  </section>
</div>`;

function plain(html: string): string {
  const t = document.createElement('template');
  t.innerHTML = html;
  return (t.content.textContent ?? '').replace(/\s+/g, ' ').trim();
}

export function mountDetail(engine: Engine, host: HTMLElement): void {
  const placeholder = host.querySelector<HTMLElement>('.fc-empty');
  const root = el(SHELL);
  root.setAttribute('data-title-field', titleFieldMode());
  host.append(root);
  const status = q(root, '.fc-dt-status');
  const error = q(root, '.fc-dt-error');
  const fieldsHost = q(root, '.fc-dt-fields');
  const tagsHost = q(root, '.fc-dt-tags');
  const tagInput = q<HTMLInputElement>(root, '.fc-dt-tag-input');
  const attsHost = q(root, '.fc-dt-atts');
  const notesHost = q(root, '.fc-dt-notes');
  const attCount = q(root, '.fc-dt-att-count');
  const noteCount = q(root, '.fc-dt-note-count');
  const trashBtn = q<HTMLButtonElement>(root, '.fc-dt-trash');
  const trashText = q(root, '.fc-dt-trash-text');
  const pdfBtn = q<HTMLButtonElement>(root, '.fc-dt-pdf');
  const pdfText = q(root, '.fc-dt-pdf-text');
  const sysBtn = q<HTMLButtonElement>(root, '.fc-dt-sys');
  const arxivBtn = q<HTMLButtonElement>(root, '.fc-dt-arxiv');
  const tabs = Array.from(root.querySelectorAll<HTMLButtonElement>('.fc-dt-tab'));
  const pages = Array.from(root.querySelectorAll<HTMLElement>('.fc-dt-page'));
  const abstractPage = q(root, '.fc-dt-page[data-page="abstract"]');

  const rows: Row[] = FIELDS.map((spec) => {
    const node = fieldRow(spec);
    (spec.key === 'abstract' ? abstractPage : fieldsHost).append(node);
    return { spec, node, control: q<Control>(node, '.fc-dt-input'), busy: null };
  });

  let page = 'info';
  const showPage = (id: string): void => {
    if (id === page) return;
    page = id;
    for (const t of tabs) {
      const on = t.dataset.tab === id;
      setClass(t, 'is-on', on);
      if (t.getAttribute('aria-selected') !== String(on)) t.setAttribute('aria-selected', String(on));
      const index = on ? 0 : -1;
      if (t.tabIndex !== index) t.tabIndex = index;
    }
    for (const p of pages) setHidden(p, p.dataset.page !== id);
  };
  q(root, '.fc-dt-tabs').addEventListener('click', (e) => {
    const t = (e.target as Element).closest<HTMLButtonElement>('.fc-dt-tab');
    if (t?.dataset.tab) showPage(t.dataset.tab);
  });
  q(root, '.fc-dt-tabs').addEventListener('keydown', (e) => {
    const at = tabs.findIndex((t) => t.dataset.tab === page);
    const next = e.key === 'ArrowRight' ? at + 1 : e.key === 'ArrowLeft' ? at - 1 : e.key === 'Home' ? 0 : e.key === 'End' ? tabs.length - 1 : null;
    if (next === null) return;
    e.preventDefault();
    const t = tabs[(next + tabs.length) % tabs.length];
    showPage(t.dataset.tab ?? 'info');
    t.focus();
  });
  const tabCount = (id: string, n: number): void => {
    const t = tabs.find((x) => x.dataset.tab === id);
    if (t) setText(q(t, '.fc-dt-tab-count'), n ? String(n) : '');
  };

  let full: Fulltext | null = null;
  let fullFor = '';
  let fullAsk: AbortController | null = null;
  const paintFull = (): void => {
    const pdf = full?.pdf_attachment_id ?? null;
    const canGet = !!full?.can_fetch_pdf;
    setText(pdfText, 'View paper');
    setTitle(pdfBtn, pdf ? `View the paper in FormCite (${isMac ? 'Cmd' : 'Ctrl'}+O)` : canGet ? 'Get the open-access PDF from arXiv, attach it and view it in FormCite' : 'This item has no PDF attached');
    setDisabled(pdfBtn, !pdf && !canGet);
    setClass(pdfBtn, 'is-off', !pdf && !canGet);
    setDisabled(sysBtn, !pdf);
    setClass(sysBtn, 'is-off', !pdf);
    setDisabled(arxivBtn, !full?.arxiv_url);
    setClass(arxivBtn, 'is-off', !full?.arxiv_url);
    setTitle(arxivBtn, full?.arxiv_url ? `Open ${full.arxiv_url} in the web browser` : 'This item has no arXiv identifier');
  };
  const loadFull = (id: string): void => {
    fullAsk?.abort();
    if (id !== fullFor) { full = null; fullFor = id; paintFull(); }
    const ask = new AbortController();
    fullAsk = ask;
    detailApi.fulltext(id, ask.signal).then((f) => { if (fullFor === id && !ask.signal.aborted) { full = f; paintFull(); } }, () => undefined);
  };
  pdfBtn.addEventListener('click', () => {
    const id = model.current?.id;
    if (id && full && (full.pdf_attachment_id || full.can_fetch_pdf)) engine.dispatch('item.view', id);
  });
  sysBtn.addEventListener('click', () => {
    const pdf = full?.pdf_attachment_id;
    if (!pdf) return;
    setDisabled(sysBtn, true);
    model.open(pdf).then(
      (r) => { const via = String(r.opened_with ?? r.via ?? ''); toast(via === 'formpdf' ? 'Opened in FormPDF.' : 'Opened in the system PDF viewer.'); },
      (err: Error) => showError(`Open PDF: ${err.message}`),
    ).finally(() => paintFull());
  });
  reader.events.on('show', (d) => {
    if (d.itemId === model.current?.id && full?.pdf_attachment_id !== d.attachmentId) { loadFull(d.itemId); void model.load(d.itemId); }
  });
  arxivBtn.addEventListener('click', () => {
    const id = model.current?.id;
    if (!id) return;
    detailApi.openArxiv(id).then((r) => toast(`Opened ${r.url}.`), (err: Error) => showError(`Open on arXiv: ${err.message}`));
  });

  const crSec = el(CREATORS);
  (rows.find((r) => r.spec.key === 'title')?.node ?? fieldsHost.firstElementChild)?.after(crSec);
  const crBox = q(crSec, '.fc-dt-cr-box');
  const crError = q(crSec, '.fc-dt-cr-error');
  const crHead = q(crSec, '.fc-dt-cr-head');
  const showCrError = (text: string): void => { setText(crError, text); setTitle(crError, text); };
  let draft: Creator[] = [];
  let draftFor = '';
  let crBusy: Disposer | null = null;

  function paintCreators(): void {
    const id = model.current?.id ?? '';
    const saved = model.creators.map((c) => ({ ...c }));
    const extra = id === draftFor ? draft.filter((d) => !saved.some((s) => s.key === d.key) && !model.creators.some((s) => s.key === d.key) && creatorBlank(d)) : [];
    draftFor = id;
    draft = [...saved, ...extra];
    patchList(crBox, draft, { key: (c) => c.key, create: creatorRow, update: fillCreator });
  }

  const nodeOf = (key: string): HTMLElement | null => crBox.querySelector<HTMLElement>(`.fc-dt-cr[data-key="${CSS.escape(key)}"]`);
  const indexOf = (node: HTMLElement): number => draft.findIndex((c) => c.key === node.dataset.key);

  function syncDraft(): void {
    for (const node of crBox.querySelectorAll<HTMLElement>('.fc-dt-cr')) {
      const i = indexOf(node);
      if (i >= 0) draft[i] = readRow(node, draft[i]);
    }
  }

  async function saveCreators(next: Creator[], row: HTMLElement | null): Promise<void> {
    crBusy?.();
    crBusy = delayedIndicator(() => setClass(crHead, 'is-saving', true), () => setClass(crHead, 'is-saving', false));
    draft = next;
    try {
      await model.saveCreators(next);
      showCrError('');
      paintCreators();
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      showCrError(`Creators: ${msg}`);
      draft = model.creators.map((c) => ({ ...c }));
      patchList(crBox, draft, { key: (c) => c.key, create: creatorRow, update: fillCreator });
      if (row?.isConnected) setClass(row, 'is-error', true);
    } finally {
      crBusy?.();
      crBusy = null;
    }
  }

  function commitRow(node: HTMLElement): void {
    if (!model.current) return;
    syncDraft();
    const i = indexOf(node);
    if (i < 0) return;
    if (creatorBlank(draft[i]) && !model.creators.some((c) => c.key === draft[i].key)) return;
    void saveCreators([...draft], node);
  }

  function addCreator(): void {
    if (!model.current) return;
    syncDraft();
    const c = newCreator(draft.length ? draft[draft.length - 1].role : 'author');
    draft.push(c);
    patchList(crBox, draft, { key: (x) => x.key, create: creatorRow, update: fillCreator });
    const node = nodeOf(c.key);
    if (node) { q<HTMLInputElement>(node, '.fc-dt-cr-family').focus(); node.scrollIntoView({ block: 'nearest' }); }
  }

  function moveRow(node: HTMLElement, by: number): void {
    syncDraft();
    const i = indexOf(node);
    const j = i + by;
    if (i < 0 || j < 0 || j >= draft.length) return;
    const next = [...draft];
    [next[i], next[j]] = [next[j], next[i]];
    draft = next;
    const other = nodeOf(next[i].key);
    if (other) {
      other.dataset.key = next[j].key;
      node.dataset.key = next[i].key;
      fillCreator(node, next[i]);
      fillCreator(other, next[j]);
      other.scrollIntoView({ block: 'nearest' });
    }
    void saveCreators(next, node);
  }

  const crArmed = new Map<string, number>();
  function removeRow(node: HTMLElement, btn: HTMLElement): void {
    const key = node.dataset.key ?? '';
    const disarm = (): void => { clearTimeout(crArmed.get(key)); crArmed.delete(key); setClass(btn, 'is-armed', false); setTitle(btn, 'Remove creator'); };
    if (!crArmed.has(key)) {
      setClass(btn, 'is-armed', true);
      setTitle(btn, 'Click again to remove');
      crArmed.set(key, window.setTimeout(disarm, 3000));
      return;
    }
    disarm();
    syncDraft();
    const next = draft.filter((c) => c.key !== key);
    draft = next;
    patchList(crBox, draft, { key: (x) => x.key, create: creatorRow, update: fillCreator });
    void saveCreators(next, null);
  }

  function toggleSingle(node: HTMLElement): void {
    syncDraft();
    const i = indexOf(node);
    if (i < 0) return;
    const c = draft[i];
    draft[i] = c.single
      ? { ...c, single: false, family: c.literal, given: '', literal: '' }
      : { ...c, single: true, literal: [c.given, c.family].filter((s) => s.trim()).join(' '), family: '', given: '' };
    fillCreator(node, draft[i]);
    q<HTMLInputElement>(node, '.fc-dt-cr-family').focus();
    if (!creatorBlank(draft[i])) void saveCreators([...draft], node);
  }

  q(crSec, '.fc-dt-cr-add').addEventListener('click', addCreator);
  crBox.addEventListener('click', (e) => {
    const btn = (e.target as Element).closest<HTMLElement>('.fc-dt-cr-btn');
    const node = btn?.closest<HTMLElement>('.fc-dt-cr');
    if (!btn || !node || !model.current) return;
    if (btn.classList.contains('fc-dt-cr-up')) moveRow(node, -1);
    else if (btn.classList.contains('fc-dt-cr-down')) moveRow(node, 1);
    else if (btn.classList.contains('fc-dt-cr-x')) removeRow(node, btn);
    else if (btn.classList.contains('fc-dt-cr-single')) toggleSingle(node);
  });
  crBox.addEventListener('change', (e) => {
    const node = (e.target as Element).closest<HTMLElement>('.fc-dt-cr');
    if (node && (e.target as Element).classList.contains('fc-dt-cr-role')) commitRow(node);
  });
  crBox.addEventListener('focusout', (e) => {
    const node = (e.target as Element).closest<HTMLElement>('.fc-dt-cr');
    const to = e.relatedTarget as Node | null;
    if (!node || (to && node.contains(to))) return;
    syncDraft();
    const i = indexOf(node);
    if (i >= 0 && creatorBlank(draft[i]) && !model.creators.some((c) => c.key === draft[i].key)) {
      draft.splice(i, 1);
      node.remove();
      return;
    }
    commitRow(node);
  });
  crBox.addEventListener('keydown', (e) => {
    const target = e.target as HTMLElement;
    const node = target.closest<HTMLElement>('.fc-dt-cr');
    if (!node || !(target instanceof HTMLInputElement || target instanceof HTMLSelectElement)) return;
    if (e.key === 'Escape') {
      const saved = model.creators.find((c) => c.key === node.dataset.key);
      const i = indexOf(node);
      if (saved && i >= 0) { draft[i] = { ...saved }; fillCreator(node, saved); }
      else if (i >= 0) { draft.splice(i, 1); node.remove(); }
      showCrError('');
      target.blur();
    } else if (e.key === 'Enter' && target instanceof HTMLInputElement) {
      e.preventDefault();
      const last = node === crBox.lastElementChild;
      commitRow(node);
      if (last && (target.classList.contains('fc-dt-cr-given') || node.classList.contains('is-single'))) addCreator();
    } else if (e.altKey && (e.key === 'ArrowUp' || e.key === 'ArrowDown')) {
      e.preventDefault();
      const key = node.dataset.key ?? '';
      moveRow(node, e.key === 'ArrowUp' ? -1 : 1);
      const moved = nodeOf(key);
      const cls = Array.from(target.classList).find((c) => c.startsWith('fc-dt-cr-'));
      if (moved && cls) q<HTMLElement>(moved, `.${cls}`).focus();
    }
  });

  let loadBusy: Disposer | null = null;
  const showError = (text: string): void => { setText(error, text); setTitle(error, text); };

  const model = new DetailModel(engine.library, {
    state(state: DetailState, message: string) {
      setClass(root, 'is-empty', state === 'empty');
      if (placeholder) setHidden(placeholder, state !== 'empty');
      if (state === 'loading') {
        if (!loadBusy) loadBusy = delayedIndicator(() => setText(status, 'Loading'), () => setText(status, ''));
      } else if (loadBusy) { loadBusy(); loadBusy = null; }
      setClass(root, 'is-loading', state === 'loading');
      showError(state === 'error' ? message : '');
      if (state !== 'ready') disarmTrash();
      if (state === 'empty') { fullAsk?.abort(); full = null; fullFor = ''; paintFull(); }
    },
    item(item: ItemDetail) { paint(item); },
  });

  function paint(item: ItemDetail): void {
    for (const r of rows) {
      const text = fieldText(item, r.spec.key);
      if (r.control instanceof HTMLSelectElement && text && !TYPES.includes(text) && !r.control.querySelector(`option[value="${CSS.escape(text)}"]`)) {
        r.control.append(el(`<option value="${escapeHtml(text)}">${escapeHtml(text)}</option>`));
      }
      if (r.control instanceof HTMLTextAreaElement) {
        if (r.control.value !== text && document.activeElement !== r.control) r.control.value = text;
      } else setValue(r.control, text);
      fit(r.control);
      setClass(r.node, 'is-error', false);
    }
    paintCreators();
    paintTags(item.tags);
    paintAttachments(item.attachments ?? []);
    paintNotes(item.notes ?? []);
    tabCount('tags', item.tags.length);
    tabCount('files', (item.attachments ?? []).length);
    tabCount('notes', (item.notes ?? []).length);
    loadFull(item.id);
  }

  function paintTags(tags: string[]): void {
    patchList(tagsHost, tags, {
      key: (t) => t.toLowerCase(),
      create: (t) => el(`<span class="fc-dt-tag"><span class="fc-dt-tag-name">${escapeHtml(t)}</span><button type="button" class="fc-dt-tag-x" title="Remove tag">${ICON.remove}</button></span>`),
      update: (node, t) => setText(q(node, '.fc-dt-tag-name'), t),
    });
  }

  function paintAttachments(list: Attachment[]): void {
    setText(attCount, String(list.length));
    patchList(attsHost, list, {
      key: (a) => a.id,
      create: (a) => el(`<div class="fc-dt-item"><span class="fc-dt-item-name">${escapeHtml(a.name)}</span><span class="fc-dt-item-meta">${escapeHtml(sizeText(a.size))}</span><button type="button" class="fc-dt-btn fc-dt-open" title="Open in the system viewer">${ICON.open}<span>Open</span></button></div>`),
      update: (node, a) => { setText(q(node, '.fc-dt-item-name'), a.name); setText(q(node, '.fc-dt-item-meta'), sizeText(a.size)); },
    });
  }

  function paintNotes(list: Note[]): void {
    setText(noteCount, String(list.length));
    patchList(notesHost, list, {
      key: (n) => n.id,
      create: (n) => el(`<div class="fc-dt-item fc-dt-note"><textarea class="fc-dt-note-body" spellcheck="true" rows="1">${escapeHtml(plain(n.body))}</textarea><button type="button" class="fc-dt-btn fc-dt-note-del" title="Delete note">${ICON.remove}<span class="fc-dt-note-del-text">Delete</span></button></div>`),
      update: (node, n) => {
        const box = q<HTMLTextAreaElement>(node, '.fc-dt-note-body');
        const text = plain(n.body);
        if (box.value !== text && document.activeElement !== box) box.value = text;
        box.dataset.saved = text;
      },
    });
    for (const box of notesHost.querySelectorAll<HTMLTextAreaElement>('.fc-dt-note-body')) if (box.dataset.saved === undefined) box.dataset.saved = box.value;
  }

  const noteInput = q<HTMLInputElement>(root, '.fc-dt-note-input');
  const noteError = q(root, '.fc-dt-note-error');
  const showNoteError = (text: string): void => { setText(noteError, text); setTitle(noteError, text); };

  noteInput.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter') return;
    e.preventDefault();
    const body = noteInput.value.trim();
    if (!body) return;
    setDisabled(noteInput, true);
    model.addNote(body).then((notes) => { noteInput.value = ''; showNoteError(''); paintNotes(notes); }, (err: Error) => showNoteError(`Notes: ${err.message}`))
      .finally(() => setDisabled(noteInput, false));
  });

  function saveNote(box: HTMLTextAreaElement): void {
    const id = box.closest<HTMLElement>('.fc-dt-note')?.dataset.key;
    if (!id || box.value.trim() === (box.dataset.saved ?? '')) return;
    const node = box.closest<HTMLElement>('.fc-dt-note');
    model.editNote(id, box.value).then(
      (notes) => { if (node) setClass(node, 'is-error', false); showNoteError(''); paintNotes(notes); },
      (err: Error) => { if (node) setClass(node, 'is-error', true); showNoteError(`Notes: ${err.message}`); },
    );
  }

  notesHost.addEventListener('focusout', (e) => {
    const box = e.target as HTMLElement;
    if (box instanceof HTMLTextAreaElement) saveNote(box);
  });
  notesHost.addEventListener('keydown', (e) => {
    const box = e.target as HTMLElement;
    if (!(box instanceof HTMLTextAreaElement)) return;
    if (e.key === 'Escape') { box.value = box.dataset.saved ?? ''; box.blur(); }
    else if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); saveNote(box); }
  });

  const noteArmed = new Map<string, number>();
  notesHost.addEventListener('click', (e) => {
    const btn = (e.target as Element).closest<HTMLButtonElement>('.fc-dt-note-del');
    const id = btn?.closest<HTMLElement>('.fc-dt-note')?.dataset.key;
    if (!btn || !id) return;
    const label = q(btn, '.fc-dt-note-del-text');
    const disarm = (): void => { clearTimeout(noteArmed.get(id)); noteArmed.delete(id); setClass(btn, 'is-armed', false); setText(label, 'Delete'); };
    if (!noteArmed.has(id)) {
      setClass(btn, 'is-armed', true);
      setText(label, 'Confirm');
      noteArmed.set(id, window.setTimeout(disarm, 3000));
      return;
    }
    disarm();
    setDisabled(btn, true);
    model.deleteNote(id).then((notes) => { showNoteError(''); paintNotes(notes); }, (err: Error) => { setDisabled(btn, false); showNoteError(`Notes: ${err.message}`); });
  });

  async function commit(row: Row): Promise<void> {
    if (!model.current) return;
    const value = row.control.value;
    row.busy?.();
    row.busy = delayedIndicator(() => setClass(row.node, 'is-saving', true), () => setClass(row.node, 'is-saving', false));
    try {
      const changed = await model.save(row.spec, value);
      setClass(row.node, 'is-error', false);
      setTitle(row.node, '');
      if (changed) showError('');
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      setClass(row.node, 'is-error', true);
      setTitle(row.node, msg);
      showError(`${row.spec.label}: ${msg}`);
    } finally {
      row.busy?.();
      row.busy = null;
    }
  }

  onTitleFieldMode((m) => {
    if (root.getAttribute('data-title-field') !== m) root.setAttribute('data-title-field', m);
    for (const r of rows) fit(r.control);
  });

  for (const row of rows) {
    if (row.control.classList.contains('fc-dt-title')) {
      const control = row.control;
      new ResizeObserver(() => markOverflow(control)).observe(control);
      row.control.addEventListener('input', () => {
        if (/[\r\n]/.test(row.control.value)) row.control.value = row.control.value.replace(/\s*[\r\n]+\s*/g, ' ');
        fit(row.control);
      });
    }
    row.control.addEventListener(row.control instanceof HTMLSelectElement ? 'change' : 'blur', () => { void commit(row); });
    row.control.addEventListener('keydown', (ev) => {
      const e = ev as KeyboardEvent;
      if (e.key === 'Escape' && model.current) {
        row.control.value = fieldText(model.current, row.spec.key);
        fit(row.control);
        row.control.blur();
      } else if (e.key === 'Enter' && row.control.classList.contains('fc-dt-title')) {
        e.preventDefault();
        if (!e.isComposing) void commit(row);
      } else if (e.key === 'Enter' && (row.spec.kind !== 'block' || e.metaKey || e.ctrlKey)) {
        e.preventDefault();
        void commit(row);
      }
    });
  }

  tagInput.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter') return;
    e.preventDefault();
    const name = tagInput.value.trim();
    if (!name) return;
    model.addTag(name).then((tags) => { tagInput.value = ''; paintTags(tags); }, (err: Error) => showError(`Tags: ${err.message}`));
  });

  tagsHost.addEventListener('click', (e) => {
    const x = (e.target as Element).closest('.fc-dt-tag-x');
    const tag = x?.closest<HTMLElement>('.fc-dt-tag');
    const name = tag ? q(tag, '.fc-dt-tag-name').textContent ?? '' : '';
    if (!name) return;
    model.removeTag(name).then(paintTags, (err: Error) => showError(`Tags: ${err.message}`));
  });

  attsHost.addEventListener('click', (e) => {
    const btn = (e.target as Element).closest<HTMLButtonElement>('.fc-dt-open');
    const id = btn?.closest<HTMLElement>('.fc-dt-item')?.dataset.key;
    if (!btn || !id) return;
    setDisabled(btn, true);
    model.open(id).then(
      (r) => { const via = String(r.opened_with ?? r.via ?? ''); toast(via ? `Opened with ${via}.` : 'Opened.'); },
      (err: Error) => showError(`Open: ${err.message}`),
    ).finally(() => setDisabled(btn, false));
  });

  let armed = 0;
  function disarmTrash(): void {
    if (armed) { clearTimeout(armed); armed = 0; }
    setClass(trashBtn, 'is-armed', false);
    setText(trashText, 'Trash');
  }
  trashBtn.addEventListener('click', () => {
    if (!model.current) return;
    if (!armed) {
      setClass(trashBtn, 'is-armed', true);
      setText(trashText, 'Confirm');
      armed = window.setTimeout(disarmTrash, 4000);
      return;
    }
    disarmTrash();
    setDisabled(trashBtn, true);
    model.trash().then(() => toast('Moved to trash.'), (err: Error) => showError(`Trash: ${err.message}`)).finally(() => setDisabled(trashBtn, false));
  });

  if (engine.library.selected) void model.load(engine.library.selected);
}
