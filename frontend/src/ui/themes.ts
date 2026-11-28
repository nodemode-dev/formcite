import { saveLook } from '../io/look';

export interface ThemeEntry { id: string; label: string }

export const DARK_THEMES: ThemeEntry[] = [
  { id: 'default', label: 'Default' }, { id: 'studio', label: 'Studio' }, { id: 'night', label: 'Night' },
  { id: 'graphite', label: 'Graphite' }, { id: 'midnight', label: 'Midnight' }, { id: 'forest', label: 'Forest' },
  { id: 'ember', label: 'Ember' }, { id: 'violet', label: 'Violet' }, { id: 'slate', label: 'Slate' },
  { id: 'mono', label: 'Mono' }, { id: 'ocean', label: 'Ocean' }, { id: 'rose', label: 'Rose' },
  { id: 'terminal', label: 'Terminal' }, { id: 'amoled', label: 'AMOLED' }, { id: 'contrast', label: 'High contrast' },
];

export const LIGHT_THEMES: ThemeEntry[] = [
  { id: 'default', label: 'Default' }, { id: 'paper', label: 'Paper' }, { id: 'sand', label: 'Sand' },
  { id: 'sage', label: 'Sage' }, { id: 'mist', label: 'Mist' }, { id: 'contrast', label: 'High contrast' },
];

export type ThemeKind = 'dark' | 'light';
export interface KindedTheme extends ThemeEntry { kind: ThemeKind; name: string }

export const ALL_THEMES: KindedTheme[] = [
  ...DARK_THEMES.map((t) => ({ ...t, kind: 'dark' as const, name: `${t.label} · dark` })),
  ...LIGHT_THEMES.map((t) => ({ ...t, kind: 'light' as const, name: `${t.label} · light` })),
];

const systemLight = window.matchMedia('(prefers-color-scheme: light)');
export const systemKind = (): ThemeKind => (systemLight.matches ? 'light' : 'dark');
export const kindOfMode = (mode: string): ThemeKind => (mode === 'light' || mode === 'dark' ? mode : systemKind());
export function onSystemKind(fn: () => void): void { systemLight.addEventListener('change', fn); }

export function shownTheme(mode: string): { kind: ThemeKind; id: string } {
  const kind = kindOfMode(mode);
  const look = readLook();
  return { kind, id: kind === 'dark' ? look.dark : look.light };
}

export const LOOK_KEY = 'formcite.look';
const OLED = ['amoled'];

export interface Look { dark: string; light: string }

const pick = (list: ThemeEntry[], v: unknown): string => (typeof v === 'string' && list.some((t) => t.id === v) ? v : 'default');

export function readLook(): Look {
  try {
    const s = JSON.parse(localStorage.getItem(LOOK_KEY) || 'null') as Partial<Look> | null;
    if (s && typeof s === 'object') return { dark: pick(DARK_THEMES, s.dark), light: pick(LIGHT_THEMES, s.light) };
  } catch (e) {
    console.error('[theme] read failed:', e);
  }
  return { dark: 'default', light: 'default' };
}

function attr(root: HTMLElement, name: string, value: string | null): void {
  if (value === null) { if (root.hasAttribute(name)) root.removeAttribute(name); } else if (root.getAttribute(name) !== value) root.setAttribute(name, value);
}

let frame = 0;
export function applyLook(look: Look = readLook()): void {
  const root = document.documentElement;
  attr(root, 'data-switching', '');
  cancelAnimationFrame(frame);
  frame = requestAnimationFrame(() => { frame = requestAnimationFrame(() => attr(root, 'data-switching', null)); });
  attr(root, 'data-dark-theme', look.dark);
  attr(root, 'data-light-theme', look.light);
  attr(root, 'data-oled', OLED.includes(look.dark) ? '' : null);
}

export function setLook(patch: Partial<Look>): void {
  const look = { ...readLook(), ...patch };
  try {
    localStorage.setItem(LOOK_KEY, JSON.stringify(look));
  } catch (e) {
    console.error('[theme] save failed:', e);
  }
  saveLook({ dark: look.dark, light: look.light });
  applyLook(look);
}
