import { isMac, setValue } from './dom';
import { UI_SCALE_EVENT, UI_SCALE_MAX, UI_SCALE_MIN, UI_SCALE_PRESETS, readScale, scaleChord, setScale, syncScale } from './ui-scale';

const pct = (scale: number): number => Math.round(scale * 100);
const presets = UI_SCALE_PRESETS.map((s) => `<option value="${pct(s)}">${pct(s)}%</option>`).join('');

export const SCALE_ROWS = `
      <div class="fc-pr-row" data-row="scale"><label class="fc-pr-label" for="fc-pr-scale">Interface size</label><select class="fc-pr-input" id="fc-pr-scale">${presets}<option value="custom">Custom</option></select></div>
      <div class="fc-pr-row" data-row="scale-custom"><label class="fc-pr-label" for="fc-pr-scale-custom">Custom size (%)</label><input class="fc-pr-input" id="fc-pr-scale-custom" type="number" min="${pct(UI_SCALE_MIN)}" max="${pct(UI_SCALE_MAX)}" step="5" inputmode="numeric"></div>
      <p class="fc-pr-note">A custom size can be ${pct(UI_SCALE_MIN)} to ${pct(UI_SCALE_MAX)}%. View, Zoom In, Zoom Out and Actual Size change it too, as do ${isMac ? 'Cmd' : 'Ctrl'} with + - 0, except in the paper reader, where those keys zoom the page.</p>`;

export function mountInterfaceSize(root: HTMLElement): void {
  const pick = root.querySelector<HTMLSelectElement>('#fc-pr-scale');
  const custom = root.querySelector<HTMLInputElement>('#fc-pr-scale-custom');
  if (!pick || !custom) return;
  const show = (scale: number): void => {
    const p = pct(scale);
    setValue(pick, UI_SCALE_PRESETS.some((s) => pct(s) === p) ? String(p) : 'custom');
    setValue(custom, String(p));
  };
  show(readScale());
  void syncScale().then(show);
  document.addEventListener(UI_SCALE_EVENT, (e) => show((e as CustomEvent<{ scale: number }>).detail.scale));
  pick.addEventListener('change', () => {
    if (pick.value === 'custom') { custom.focus(); return; }
    void setScale(Number(pick.value) / 100);
  });
  custom.addEventListener('change', () => {
    const n = Number(custom.value);
    if (Number.isFinite(n) && n > 0) void setScale(n / 100);
    else show(readScale());
  });
}

export function bindScaleKeys(): void {
  window.addEventListener('keydown', (e) => {
    if (e.defaultPrevented || e.repeat) return;
    if (scaleChord(e)) e.preventDefault();
  });
}
