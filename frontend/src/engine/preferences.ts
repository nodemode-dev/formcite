import type { Engine } from '.';
import {
  createLibrary, readCurrentLibrary, readLibraries, readNetLog, readNetwork, setContact, setNetworkEnabled, setServiceEnabled, useLibrary,
  type LibraryInfo, type NetLogEntry, type NetOverview,
} from '../io/preferences';

export const LOG_ROWS = 12;

export interface ThemeOption { id: string; label: string }

const KEY = 'formcite.theme';
const OLD_DEFAULT_ACCENT = '#a077e0';
const MODES: ThemeOption[] = [{ id: 'system', label: 'System' }, { id: 'light', label: 'Light' }, { id: 'dark', label: 'Dark' }];
const isHex = (v: unknown): v is string => typeof v === 'string' && /^#[0-9a-fA-F]{6}$/.test(v);
const lightQuery = window.matchMedia('(prefers-color-scheme: light)');

export const themeOptions = (): ThemeOption[] => MODES;

interface Appearance { theme: string; accentColor: string }

export function normalizeMode(v: unknown): string {
  if (v === 'system' || v === 'light' || v === 'dark') return v;
  return typeof v === 'string' && v ? 'dark' : 'system';
}

function readAppearance(): Appearance {
  try {
    const s = JSON.parse(localStorage.getItem(KEY) || 'null') as Partial<Appearance> | null;
    if (s && typeof s === 'object') return { theme: normalizeMode(s.theme), accentColor: isHex(s.accentColor) ? s.accentColor : '' };
  } catch (e) {
    console.error('[appearance] read failed:', e);
  }
  return { theme: 'system', accentColor: '' };
}

function saveAppearance(a: Appearance): void {
  try {
    localStorage.setItem(KEY, JSON.stringify(a));
  } catch (e) {
    console.error('[appearance] save failed:', e);
  }
}

export function applyAppearance(a: Appearance = readAppearance()): void {
  const root = document.documentElement;
  const mode = normalizeMode(a.theme);
  const resolved = mode === 'system' ? (lightQuery.matches ? 'light' : 'dark') : mode;
  if (root.dataset.theme !== resolved) root.dataset.theme = resolved;
  if (root.dataset.themePref !== mode) root.dataset.themePref = mode;
  if (isHex(a.accentColor) && a.accentColor.toLowerCase() !== OLD_DEFAULT_ACCENT) root.style.setProperty('--accent', a.accentColor);
  else root.style.removeProperty('--accent');
}

export function setMode(mode: string): void {
  const a = { ...readAppearance(), theme: normalizeMode(mode) };
  saveAppearance(a);
  applyAppearance(a);
}

lightQuery.addEventListener('change', () => { if (readAppearance().theme === 'system') applyAppearance(); });

export function currentAppearance(): { theme: string; accent: string } {
  const c = readAppearance();
  const shown = c.accentColor || getComputedStyle(document.documentElement).getPropertyValue('--accent').trim();
  return { theme: c.theme, accent: isHex(shown) ? shown : '#9a8cff' };
}

export function chooseTheme(engine: Engine, id: string): void {
  engine.dispatch('theme.set', normalizeMode(id));
}

export function chooseAccent(hex: string): void {
  if (!isHex(hex)) return;
  const a = { ...readAppearance(), accentColor: hex };
  saveAppearance(a);
  applyAppearance(a);
}

export function describeEntry(e: NetLogEntry): { when: string; what: string; result: string } {
  const when = e.time.replace('T', ' ').slice(0, 19);
  const result = e.error ? e.error : e.status === null ? 'no answer' : String(e.status);
  return { when, what: `${e.service} ${e.host}${e.path}`, result: `${result} · ${e.ms} ms` };
}

export function validContact(text: string): boolean {
  const t = text.trim();
  if (t === '') return true;
  const [name, domain] = t.split('@');
  return !!name && !!domain && domain.includes('.') && !/[\s<>(),]/.test(t) && t.length <= 254;
}

export function libraryNames(list: LibraryInfo[]): string[] { return list.map((l) => l.name); }

export const prefs = {
  network: (): Promise<NetOverview> => readNetwork(),
  switchNetwork: setNetworkEnabled,
  switchService: setServiceEnabled,
  contact: (text: string): Promise<NetOverview> => setContact(text.trim() === '' ? null : text.trim()),
  log: async (): Promise<NetLogEntry[]> => (await readNetLog(LOG_ROWS)).entries,
  libraries: readLibraries,
  currentLibrary: readCurrentLibrary,
  createLibrary,
  useLibrary,
};
