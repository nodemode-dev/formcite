import { onShellPref } from '../engine/preferences';
import { el, q, setClass } from './dom';

type Edge = 'North' | 'South' | 'East' | 'West' | 'NorthEast' | 'NorthWest' | 'SouthEast' | 'SouthWest';
const EDGES: Edge[] = ['North', 'South', 'East', 'West', 'NorthEast', 'NorthWest', 'SouthEast', 'SouthWest'];
const SVG = 'viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.1" aria-hidden="true" focusable="false"';
const MAX = `<svg ${SVG}><rect x="2.5" y="2.5" width="7" height="7"/></svg>`;
const RESTORE = `<svg ${SVG}><rect x="2.5" y="4" width="5.5" height="5.5"/><path d="M4 4V2.5h5.5V8H8"/></svg>`;

const root = document.documentElement;
const own = (): boolean => root.getAttribute('data-fc-frame') === 'own';
const win = async () => (await import('@tauri-apps/api/window')).getCurrentWindow();

export function captionHtml(): string {
  return `<div class="fc-caption" role="group" aria-label="Window">
    <button type="button" class="fc-cap-btn" data-cap="min" aria-label="Minimize" title="Minimize"><svg ${SVG}><path d="M2.5 6.5h7"/></svg></button>
    <button type="button" class="fc-cap-btn" data-cap="max" aria-label="Maximize" title="Maximize">${MAX}</button>
    <button type="button" class="fc-cap-btn is-close" data-cap="close" aria-label="Close" title="Close"><svg ${SVG}><path d="M3 3l6 6M9 3l-6 6"/></svg></button>
  </div>`;
}

export async function useDesktopTitlebar(on: boolean): Promise<void> {
  if (!root.hasAttribute('data-fc-frame')) return;
  const want = on ? 'system' : 'own';
  if (root.getAttribute('data-fc-frame') !== want) root.setAttribute('data-fc-frame', want);
  await (await win()).setDecorations(on).catch(() => undefined);
}

export function mountTitlebar(row: HTMLElement): void {
  if (!root.hasAttribute('data-fc-frame')) return;
  const max = q<HTMLButtonElement>(row, '[data-cap="max"]');
  let maximized = false;
  const showMax = async (): Promise<void> => {
    const now = await (await win()).isMaximized().catch(() => false);
    if (now === maximized) return;
    maximized = now;
    max.innerHTML = now ? RESTORE : MAX;
    max.setAttribute('aria-label', now ? 'Restore' : 'Maximize');
    max.title = now ? 'Restore' : 'Maximize';
    setClass(root, 'is-maximized', now);
  };
  row.addEventListener('click', (ev) => {
    const cap = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-cap]')?.dataset.cap;
    if (!cap) return;
    void win().then((w) => (cap === 'min' ? w.minimize() : cap === 'max' ? w.toggleMaximize() : w.close())).catch(() => undefined);
  });
  const edges = el('<div class="fc-edges" aria-hidden="true"></div>');
  for (const edge of EDGES) {
    const handle = el(`<div class="fc-edge" data-edge="${edge}"></div>`);
    handle.addEventListener('pointerdown', (ev) => {
      if (ev.button !== 0 || !own() || maximized) return;
      ev.preventDefault();
      void win().then((w) => w.startResizeDragging(edge)).catch(() => undefined);
    });
    edges.append(handle);
  }
  document.body.append(edges);
  window.addEventListener('resize', () => { void showMax(); }, { passive: true });
  onShellPref((pref, on) => { if (pref === 'desktopTitlebar') void useDesktopTitlebar(on); });
  void showMax();
}
