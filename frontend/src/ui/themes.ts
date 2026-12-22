import { saveLook } from '../io/look';

export interface ThemeEntry { id: string; label: string }

const FAMILY_DARK: ThemeEntry[] = [
  { id: 'form-dark', label: 'FORM-DARK' }, { id: 'studio', label: 'Studio Dark' }, { id: 'night', label: 'NodeMode Dark' }, { id: 'graphite', label: 'GitHub Dark' },
  { id: 'midnight', label: 'Midnight Blue' }, { id: 'forest', label: 'Forest' }, { id: 'ember', label: 'Ember' }, { id: 'violet', label: 'Violet Haze' },
  { id: 'slate', label: 'Slate' }, { id: 'mono', label: 'Mono Ink' }, { id: 'ocean', label: 'Deep Ocean' }, { id: 'rose', label: 'Rose Noir' },
  { id: 'terminal', label: 'Terminal Green' }, { id: 'contrast', label: 'High Contrast' }, { id: 'amoled', label: 'AMOLED Black' },
  { id: 'graphite-grey', label: 'Graphite' }, { id: 'dusk', label: 'Dusk' }, { id: 'fjord', label: 'Fjord' }, { id: 'aurora', label: 'Aurora' }, { id: 'cocoa', label: 'Cocoa' },
];
const FAMILY_LIGHT: ThemeEntry[] = [
  { id: 'paper', label: 'Light' }, { id: 'sand', label: 'Sand' }, { id: 'paper-white', label: 'Paper' },
  { id: 'mist', label: 'Mist' }, { id: 'sage', label: 'Sage' }, { id: 'blossom', label: 'Blossom' },
];
const OWN_DARK: ThemeEntry[] = [{ id: 'default', label: 'FormCite' }];
const OWN_LIGHT: ThemeEntry[] = [{ id: 'default', label: 'FormCite' }, { id: 'contrast', label: 'High contrast' }];

export const DARK_THEMES: ThemeEntry[] = [...FAMILY_DARK, ...OWN_DARK];
export const LIGHT_THEMES: ThemeEntry[] = [...FAMILY_LIGHT, ...OWN_LIGHT];
export const isOwnLook = (kind: ThemeKind, id: string): boolean => (kind === 'dark' ? OWN_DARK : OWN_LIGHT).some((t) => t.id === id);

export const NEW_LOOK = { mode: 'dark', dark: 'form-dark', light: 'default', accent: '#ff7f66' } as const;

export function accentInk(hex: string): '#000000' | '#ffffff' {
  const h = hex.replace('#', '');
  const full = h.length === 3 ? h.split('').map((c) => c + c).join('') : h.slice(0, 6);
  const n = parseInt(full, 16);
  if (Number.isNaN(n)) return '#ffffff';
  const lin = (c: number): number => { const s = c / 255; return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4; };
  const lum = 0.2126 * lin((n >> 16) & 255) + 0.7152 * lin((n >> 8) & 255) + 0.0722 * lin(n & 255);
  return (lum + 0.05) / 0.05 >= 1.05 / (lum + 0.05) ? '#000000' : '#ffffff';
}

export type ThemeKind = 'dark' | 'light';
export interface KindedTheme extends ThemeEntry { kind: ThemeKind; name: string }

const kinded = (kind: ThemeKind, list: ThemeEntry[]): KindedTheme[] => list.map((t) => ({ ...t, kind, name: `${t.label} · ${kind}` }));
export const FAMILY_THEMES: KindedTheme[] = [...kinded('dark', FAMILY_DARK), ...kinded('light', FAMILY_LIGHT)];
export const OWN_THEMES: KindedTheme[] = [...kinded('dark', OWN_DARK), ...kinded('light', OWN_LIGHT)];
export const ALL_THEMES: KindedTheme[] = [...FAMILY_THEMES, ...OWN_THEMES];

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
const OLED = ['amoled', 'form-dark'];

export interface Look { dark: string; light: string }

const pick = (list: ThemeEntry[], v: unknown): string => (typeof v === 'string' && list.some((t) => t.id === v) ? v : 'default');

export function readLook(): Look {
  try {
    const s = JSON.parse(localStorage.getItem(LOOK_KEY) || 'null') as Partial<Look> | null;
    if (s && typeof s === 'object') return { dark: pick(DARK_THEMES, s.dark), light: pick(LIGHT_THEMES, s.light) };
  } catch (e) {
    console.error('[theme] read failed:', e);
  }
  let before = false;
  try { before = localStorage.getItem('formcite.theme') !== null; } catch { before = false; }
  return before ? { dark: 'default', light: 'default' } : { dark: NEW_LOOK.dark, light: NEW_LOOK.light };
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
