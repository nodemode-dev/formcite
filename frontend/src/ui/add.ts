import type { Engine } from '../engine';
import { Adding } from '../engine/add';
import { el, q, setClass, setHidden, setText } from './dom';

const S = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"';
const PLUS = `<svg ${S}><path d="M12 5v14M5 12h14"/></svg>`;
const CLOSE = `<svg ${S}><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>`;

type Tab = 'id' | 'import' | 'export';

const DIALOG = `
<div class="fc-add" hidden>
  <div class="fc-add-scrim" data-close></div>
  <div class="fc-add-panel" role="dialog" aria-modal="true" aria-label="Add to the library">
    <div class="fc-add-head">
      <div class="fc-add-tabs" role="tablist">
        <button type="button" class="fc-add-tab is-on" data-tab="id" role="tab">By identifier</button>
        <button type="button" class="fc-add-tab" data-tab="import" role="tab">Import</button>
        <button type="button" class="fc-add-tab" data-tab="export" role="tab">Export</button>
      </div>
      <button type="button" class="fc-add-x" data-close aria-label="Close">${CLOSE}</button>
    </div>
    <div class="fc-add-body"></div>
  </div>
</div>`;

export function mountAdd(engine: Engine, host: HTMLElement): void {
  const adding = new Adding(engine.library);
  const overlay = document.getElementById('overlay-root') ?? document.body;
  const open = el<HTMLButtonElement>(`<button type="button" class="fc-btn fc-add-open" title="Add, import or export">${PLUS}<span>Add</span></button>`);
  host.append(open);
  const dlg = el<HTMLElement>(DIALOG);
  overlay.append(dlg);
  const body = q<HTMLElement>(dlg, '.fc-add-body');
  const tabs = Array.from(dlg.querySelectorAll<HTMLButtonElement>('.fc-add-tab'));
  const sections = new Map<Tab, HTMLElement>();

  const show = (tab: Tab): void => {
    for (const t of tabs) setClass(t, 'is-on', t.dataset.tab === tab);
    for (const [k, s] of sections) setHidden(s, k !== tab);
  };
  const close = (): void => { setHidden(dlg, true); open.focus(); };

  open.addEventListener('click', () => { setHidden(dlg, false); });
  for (const t of tabs) t.addEventListener('click', () => show(t.dataset.tab as Tab));
  for (const c of dlg.querySelectorAll('[data-close]')) c.addEventListener('click', close);
  dlg.addEventListener('keydown', (e) => { if (e.key === 'Escape') close(); });

  void body; void setText; void adding;
}
