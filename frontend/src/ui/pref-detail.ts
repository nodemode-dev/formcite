import type { Engine } from '../engine';
import { TITLE_FIELD_OPTIONS, onTitleFieldMode, setTitleFieldMode, titleFieldMode, type TitleField } from '../engine/preferences';
import { el, escapeHtml, q } from './dom';

export function mountDetailPrefs(slot: HTMLElement, engine: Engine): void {
  void engine;
  if (slot.querySelector('#fc-pr-title-field')) return;
  const options = [...TITLE_FIELD_OPTIONS].sort((a, b) => Number(b.id === 'fixed') - Number(a.id === 'fixed')).map((o) => `<option value="${o.id}">${escapeHtml(o.label)}</option>`).join('');
  const row = el(`<div class="fc-pr-row"><label class="fc-pr-label" for="fc-pr-title-field">Title field</label><select class="fc-pr-input" id="fc-pr-title-field">${options}</select></div>`);
  const select = q<HTMLSelectElement>(row, 'select');
  select.value = titleFieldMode();
  slot.append(row);
  select.addEventListener('change', () => setTitleFieldMode(select.value as TitleField));
  onTitleFieldMode((m) => { if (select.value !== m) select.value = m; });
}
