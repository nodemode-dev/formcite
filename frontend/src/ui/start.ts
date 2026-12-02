import type { Engine } from '../engine';
import { Adding } from '../engine/add';
import { el } from './dom';
import { icon } from './icons';
import { toast } from './toast';

const S = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"';
const glyph = (size: number, paths: string): string => `<span class="icon" style="width:${size}px;height:${size}px" aria-hidden="true"><svg ${S}>${paths}</svg></span>`;
const INBOX = glyph(22, '<path d="M4 13.5h4.5l1.5 2.5h4l1.5-2.5H20"/><path d="M6.2 5.5h11.6L20 13.5V18a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 18v-4.5z"/>');
const SEARCH = glyph(22, '<circle cx="11" cy="11" r="6"/><path d="m20 20-4.5-4.5"/>');
const PLUS = glyph(14, '<path d="M12 5v14M5 12h14"/>');
const UPLOAD = glyph(14, '<path d="M12 15V4.5M7.5 9 12 4.5 16.5 9"/><path d="M5 15v3.5A1.5 1.5 0 0 0 6.5 20h11a1.5 1.5 0 0 0 1.5-1.5V15"/>');
const PDF = glyph(14, '<path d="M7 3.5h7l4 4v12a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1v-15a1 1 0 0 1 1-1z"/><path d="M14 3.5v4h4"/>');

const ACTIONS = `<div class="fc-start-actions">
      <button type="button" class="fc-btn is-primary" data-start="add">${PLUS}<span>Add by identifier</span></button>
      <button type="button" class="fc-btn" data-start="import">${UPLOAD}<span>Import a file</span></button>
      <label class="fc-btn fc-start-pick">${PDF}<span>Choose a PDF</span><input type="file" accept=".pdf,application/pdf" multiple hidden></label>
    </div>
    <p class="fc-start-hint">Paste an arXiv id such as <code>arXiv:2402.06196</code>, a DOI, an ISBN or a PubMed ID.</p>`;

const say = (key: string, title: string, sub: string): string => `<div class="fc-start-say" data-say="${key}"><h3 class="fc-start-title">${title}</h3><p class="fc-start-sub">${sub}</p></div>`;

export const DETAIL_START = `<div class="fc-empty fc-empty-center fc-start" data-start-in="detail">
  <div class="fc-start-box">
    <span class="fc-start-icon">${icon('panelRight', 22)}</span>
    <div class="fc-start-says">
      ${say('pick', 'No item selected', 'Select an item in the list to see its abstract, identifiers and files here. The arrow keys move through the list.')}
      ${say('wait', 'Details show here', 'Once the list has items, the one you select opens here with its abstract, identifiers, files and notes.')}
    </div>
    <div class="fc-start-swap">
      <div class="fc-start-do">${ACTIONS}</div>
      <dl class="fc-start-forms">
        <dt>arXiv</dt><dd><code>arXiv:2402.06196</code>, the bare id or an arxiv.org link</dd>
        <dt>DOI</dt><dd><code>10.</code> and the rest, or a doi.org link</dd>
        <dt>ISBN</dt><dd>10 or 13 digits, with or without hyphens</dd>
        <dt>PubMed</dt><dd>a PMID or a PubMed link</dd>
        <dt>Files</dt><dd>BibTeX, RIS, CSL-JSON and PDF</dd>
      </dl>
    </div>
  </div>
</div>`;

const LIST_START = `<div class="fc-empty fc-empty-center fc-start fc-il-empty" data-start-in="list" data-kind="library" hidden>
  <div class="fc-start-box">
    <span class="fc-start-icon"><span class="fc-start-glyph" data-for="add">${INBOX}</span><span class="fc-start-glyph" data-for="search">${SEARCH}</span></span>
    <div class="fc-start-says">
      ${say('library', 'Your library is empty', 'Add a paper by its identifier, import a BibTeX, RIS or CSL-JSON file, or choose a PDF and FormCite identifies it.')}
      ${say('scope', 'No items here yet', 'Items you add, or file here from All items, show in this list.')}
      ${say('search', 'No items match this search', 'Try fewer words, or search for a creator, a year or a tag.')}
    </div>
    ${ACTIONS}
  </div>
</div>`;

export function reviewStart(glyphName: string, title: string, sub: string, actions: string): string {
  return `<div class="fc-start fc-rv-empty" data-start-in="review" hidden>
  <div class="fc-start-box">
    <span class="fc-start-icon">${icon(glyphName, 22)}</span>
    <div class="fc-start-says">${say('review', title, sub)}</div>
    <div class="fc-start-actions">${actions}</div>
  </div>
</div>`;
}

export const OPEN_ITEMS = '<button type="button" class="fc-btn" data-start="items">Open Items</button>';
export const IMPORT_FILE = `<button type="button" class="fc-btn" data-start="import">${UPLOAD}<span>Import a file</span></button>`;

export type ListKind = 'library' | 'scope' | 'search';

export function listStart(): HTMLElement {
  return el(LIST_START);
}

export function markList(node: HTMLElement, kind: ListKind): void {
  if (node.dataset.kind !== kind) node.dataset.kind = kind;
}

export function bindStart(engine: Engine, scope: HTMLElement): void {
  const adding = new Adding(engine.library);
  const openAdd = (tab: 'id' | 'import'): void => {
    document.querySelector<HTMLButtonElement>(`.fc-add-tab[data-tab="${tab}"]`)?.click();
    document.querySelector<HTMLButtonElement>('.fc-add-open')?.click();
  };
  scope.addEventListener('click', (e) => {
    const a = (e.target as Element).closest<HTMLElement>('.fc-start [data-start]')?.dataset.start;
    if (a === 'add') openAdd('id');
    else if (a === 'import') openAdd('import');
    else if (a === 'items') document.querySelector<HTMLButtonElement>('.fc-nav-item[data-view="library"]')?.click();
  });
  scope.addEventListener('change', (e) => {
    const pick = e.target instanceof HTMLInputElement && e.target.closest('.fc-start-pick') ? e.target : null;
    if (!pick) return;
    const files = Array.from(pick.files ?? []);
    pick.value = '';
    void (async () => {
      for (const f of files) {
        const r = await adding.identify(f);
        toast(`${f.name}: ${r.text}`, r.ok ? 'info' : 'error');
      }
    })();
  });
}
