import type { Engine } from '../engine';
import { SHELL_COMMANDS } from '../engine/commands';
import { q, setClass } from './dom';
import { icon } from './icons';
import { openPreferences } from './preferences';
import { toast } from './toast';
import '../styles/side-panel.css';

const NAV_MIN = 180, NAV_MAX = 420, NAV_DEFAULT = 232, NAV_COLLAPSE = 120;
const WIDTH_KEY = 'formcite.homeNav';
const HIDDEN_KEY = 'formcite.homeNavHidden';
const LEFT = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M15.41 7.41L14 6l-6 6 6 6 1.41-1.41L10.83 12z"/></svg>';
const RIGHT = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M10 6L8.59 7.41 13.17 12l-4.58 4.59L10 18l6-6z"/></svg>';
const glyph = (svg: string): string => `<span class="icon" style="width:14px;height:14px" aria-hidden="true">${svg}</span>`;

export const SIDE_FOOT = `<div class="fc-side-foot">
        <button type="button" class="fc-nav-item fc-side-agents" data-side="agents" title="Claude Code, Codex, OpenCode, Grok Build, Cursor, Antigravity">${icon('agent', 14)}<span>Agents</span><span></span></button>
        <button type="button" class="fc-nav-item" data-side="local" title="Your library stays on this computer">${icon('library', 14)}<span>Local only</span><span></span></button>
        <button type="button" class="fc-nav-item" data-side="preferences" data-prefs-open aria-haspopup="dialog" aria-expanded="false">${icon('settings', 16)}<span>Preferences</span><span></span></button>
      </div>`;

export const SIDE_SEAM = `<div class="fc-side-seam" role="separator" aria-orientation="vertical" aria-label="Resize the side panel" tabindex="0" aria-valuemin="${NAV_MIN}" aria-valuemax="${NAV_MAX}" aria-valuenow="${NAV_DEFAULT}" title="Drag to resize, double-click to reset"></div>
    <button type="button" class="fc-side-tab fc-side-hide" title="Hide the side panel" aria-label="Hide the side panel">${glyph(LEFT)}</button>
    <button type="button" class="fc-side-tab fc-side-show" title="Show the side panel" aria-label="Show the side panel">${glyph(RIGHT)}</button>`;

export function mountSidePanel(engine: Engine, panes: HTMLElement): void {
  const seam = q<HTMLElement>(panes, '.fc-side-seam');
  const side = q<HTMLElement>(panes, '.fc-side');
  const hideTab = q<HTMLElement>(panes, '.fc-side-hide');
  const showTab = q<HTMLElement>(panes, '.fc-side-show');
  let width = NAV_DEFAULT;
  const paint = (w: number): void => {
    width = Math.round(Math.max(NAV_MIN, Math.min(NAV_MAX, w)));
    const px = `${width}px`;
    if (panes.style.getPropertyValue('--fc-nav-w') === px) return;
    panes.style.setProperty('--fc-nav-w', px);
    seam.setAttribute('aria-valuenow', String(width));
  };
  const save = (): void => {
    try {
      localStorage.setItem(WIDTH_KEY, `${width}px`);
      localStorage.setItem(HIDDEN_KEY, panes.classList.contains('is-nav-hidden') ? '1' : '0');
    } catch (e) {
      console.error('[side panel] save failed:', e);
    }
  };
  const hide = (on: boolean): void => { setClass(panes, 'is-nav-hidden', on); save(); };
  try {
    const kept = parseFloat(localStorage.getItem(WIDTH_KEY) ?? '');
    if (Number.isFinite(kept)) paint(kept);
    setClass(panes, 'is-nav-hidden', localStorage.getItem(HIDDEN_KEY) === '1');
  } catch (e) {
    console.error('[side panel] read failed:', e);
  }
  hideTab.addEventListener('click', () => { hide(true); showTab.focus({ preventScroll: true }); });
  showTab.addEventListener('click', () => { hide(false); hideTab.focus({ preventScroll: true }); });
  seam.addEventListener('pointerdown', (e) => {
    if (e.button !== 0) return;
    e.preventDefault();
    seam.setPointerCapture(e.pointerId);
    const x0 = e.clientX;
    const start = side.getBoundingClientRect().width || width;
    setClass(seam, 'is-dragging', true);
    const move = (ev: PointerEvent): void => {
      const raw = start + ev.clientX - x0;
      if (raw < NAV_COLLAPSE) { paint(start); end(); hide(true); return; }
      paint(raw);
    };
    const end = (): void => {
      setClass(seam, 'is-dragging', false);
      seam.removeEventListener('pointermove', move);
      seam.removeEventListener('pointerup', end);
      seam.removeEventListener('pointercancel', end);
      save();
    };
    seam.addEventListener('pointermove', move);
    seam.addEventListener('pointerup', end);
    seam.addEventListener('pointercancel', end);
  });
  seam.addEventListener('dblclick', () => { paint(NAV_DEFAULT); save(); });
  seam.addEventListener('keydown', (e) => {
    const step = e.shiftKey ? 32 : 8;
    const to = e.key === 'ArrowRight' ? width + step : e.key === 'ArrowLeft' ? width - step : e.key === 'Home' ? NAV_MIN : e.key === 'End' ? NAV_MAX : e.key === 'Enter' ? NAV_DEFAULT : NaN;
    if (Number.isNaN(to)) return;
    e.preventDefault();
    paint(to);
    save();
  });
  q<HTMLElement>(side, '.fc-side-foot').addEventListener('click', (e) => {
    const act = e.target instanceof Element ? e.target.closest<HTMLElement>('[data-side]')?.dataset.side : undefined;
    if (act) e.stopPropagation();
    if (act === 'agents') openPreferences('agents');
    else if (act === 'preferences') engine.dispatch(SHELL_COMMANDS.preferences);
    else if (act === 'local') toast('Your library stays in the FormCite folder on this computer. Nothing is sent anywhere unless you ask for a lookup.');
  });
}
