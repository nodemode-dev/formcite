import type { Engine } from '.';
import {
  createLibrary, readCurrentLibrary, readLibraries, readNetLog, readNetwork, setContact, setNetworkEnabled, setServiceEnabled, useLibrary,
  type LibraryInfo, type NetLogEntry, type NetOverview,
} from '../io/preferences';
import { engineHasLook, saveLook } from '../io/look';
import { accentInk, NEW_LOOK, readLook } from '../ui/themes';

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
  return { theme: NEW_LOOK.mode, accentColor: NEW_LOOK.accent };
}

function saveAppearance(a: Appearance): void {
  try {
    let kept: Record<string, unknown> = {};
    try {
      const s = JSON.parse(localStorage.getItem(KEY) || 'null') as unknown;
      if (s && typeof s === 'object' && !Array.isArray(s)) kept = s as Record<string, unknown>;
    } catch { kept = {}; }
    localStorage.setItem(KEY, JSON.stringify({ ...kept, ...a }));
  } catch (e) {
    console.error('[appearance] save failed:', e);
  }
  saveLook({ mode: normalizeMode(a.theme), accent: isHex(a.accentColor) ? a.accentColor.toLowerCase() : '' });
}

export function applyAppearance(a: Appearance = readAppearance()): void {
  const root = document.documentElement;
  const mode = normalizeMode(a.theme);
  const resolved = mode === 'system' ? (lightQuery.matches ? 'light' : 'dark') : mode;
  if (root.dataset.theme !== resolved) root.dataset.theme = resolved;
  if (root.dataset.themePref !== mode) root.dataset.themePref = mode;
  if (isHex(a.accentColor) && a.accentColor.toLowerCase() !== OLD_DEFAULT_ACCENT) {
    root.style.setProperty('--accent', a.accentColor);
    root.style.setProperty('--accent-contrast', accentInk(a.accentColor));
  } else {
    root.style.removeProperty('--accent');
    root.style.removeProperty('--accent-contrast');
  }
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

export type TitleField = 'fixed' | 'grow';

const DETAIL_KEY = 'formcite.detail';
export const TITLE_FIELD_OPTIONS: { id: TitleField; label: string }[] = [{ id: 'grow', label: 'Grow with the title' }, { id: 'fixed', label: 'Fixed height' }];
const titleFieldListeners = new Set<(m: TitleField) => void>();

function readDetailPrefs(): Record<string, unknown> {
  try {
    const s = JSON.parse(localStorage.getItem(DETAIL_KEY) || 'null') as unknown;
    if (s && typeof s === 'object' && !Array.isArray(s)) return s as Record<string, unknown>;
  } catch (e) {
    console.error('[detail prefs] read failed:', e);
  }
  return {};
}

export function titleFieldMode(): TitleField {
  return readDetailPrefs().titleField === 'grow' ? 'grow' : 'fixed';
}

export function setTitleFieldMode(mode: TitleField): void {
  const m: TitleField = mode === 'grow' ? 'grow' : 'fixed';
  try {
    localStorage.setItem(DETAIL_KEY, JSON.stringify({ ...readDetailPrefs(), titleField: m }));
  } catch (e) {
    console.error('[detail prefs] save failed:', e);
  }
  saveLook({ title_field: m });
  for (const fn of titleFieldListeners) fn(m);
}

export function onTitleFieldMode(fn: (m: TitleField) => void): () => void {
  titleFieldListeners.add(fn);
  return () => { titleFieldListeners.delete(fn); };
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

export type ShellPref = 'homeAtLaunch' | 'desktopTitlebar' | 'dockShown';

const SHELL_PREFS: Record<ShellPref, { key: string; fallback: boolean; send: (on: boolean) => Parameters<typeof saveLook>[0] }> = {
  homeAtLaunch: { key: 'formcite.homeAtLaunch', fallback: true, send: (on) => ({ home: on ? 'launch' : 'off' }) },
  desktopTitlebar: { key: 'formcite.desktopTitlebar', fallback: false, send: (on) => ({ titlebar: on ? 'desktop' : 'own' }) },
  dockShown: { key: 'formcite.dockShown', fallback: false, send: (on) => ({ dock: on ? 'shown' : 'hidden' }) },
};
const shellListeners = new Set<(pref: ShellPref, on: boolean) => void>();

export function shellPref(pref: ShellPref): boolean {
  const p = SHELL_PREFS[pref];
  try {
    const v = localStorage.getItem(p.key);
    return v === null ? p.fallback : v === '1';
  } catch {
    return p.fallback;
  }
}

export function setShellPref(pref: ShellPref, on: boolean): void {
  const p = SHELL_PREFS[pref];
  try { localStorage.setItem(p.key, on ? '1' : '0'); } catch (e) { console.error('[shell prefs] save failed:', e); }
  saveLook(p.send(on));
  for (const fn of shellListeners) fn(pref, on);
}

export function onShellPref(fn: (pref: ShellPref, on: boolean) => void): () => void {
  shellListeners.add(fn);
  return () => { shellListeners.delete(fn); };
}

export const desktopLinux = (): boolean => '__TAURI_INTERNALS__' in window && /Linux/.test(navigator.platform);

function moveLocalLookToEngine(): void {
  if (engineHasLook()) return;
  let found = false;
  try { found = [KEY, DETAIL_KEY, 'formcite.look'].some((k) => localStorage.getItem(k) !== null); } catch { found = false; }
  if (!found) return;
  const a = readAppearance();
  const look = readLook();
  saveLook({ mode: a.theme, accent: a.accentColor.toLowerCase(), dark: look.dark, light: look.light, title_field: titleFieldMode() });
}

moveLocalLookToEngine();
