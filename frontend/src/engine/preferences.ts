import { THEMES, readChoice, saveChoice, applyTheme } from '../ui/themes';
import type { Engine } from '.';
import {
  createLibrary, readCurrentLibrary, readLibraries, readNetLog, readNetwork, setContact, setNetworkEnabled, setServiceEnabled, useLibrary,
  type LibraryInfo, type NetLogEntry, type NetOverview,
} from '../io/preferences';

export const LOG_ROWS = 12;

export interface ThemeOption { id: string; label: string }

export const themeOptions = (): ThemeOption[] => Object.entries(THEMES).map(([id, t]) => ({ id, label: t.label }));

export function currentAppearance(): { theme: string; accent: string } {
  const c = readChoice();
  return { theme: c.theme, accent: c.accentColor };
}

export function chooseTheme(engine: Engine, id: string): void {
  engine.dispatch('theme.set', id);
}

export function chooseAccent(hex: string): void {
  if (!/^#[0-9a-fA-F]{6}$/.test(hex)) return;
  const choice = { ...readChoice(), accentColor: hex };
  saveChoice(choice);
  applyTheme(choice);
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
