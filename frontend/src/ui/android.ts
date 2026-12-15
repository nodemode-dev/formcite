import { api } from '../io/api';
import { toast } from './toast';
import '../styles/android.css';

interface Platform { os?: string; form?: string }
interface Bridge {
  saveText(token: string, name: string, mime: string, text: string): void;
  termuxAllow(token: string): void;
  termuxCheck(token: string): void;
  termuxRun(token: string, id: string): void;
  immersive(token: string, on: boolean): void;
}
export interface TermuxState { installed: boolean; permitted: boolean; answered: boolean; agents: Array<{ id: string; program: string; label: string }>; steps: string[]; note: string }
interface Imported { added?: string[]; skipped?: unknown[]; failed?: unknown[] }

declare global {
  interface Window {
    __FORM_PLATFORM__?: Platform;
    FormciteAndroid?: Bridge;
    __formciteAndroidDone?: (token: string, said: string) => void;
    __formciteOpen?: (paths: string[]) => void;
  }
}

const waiting = new Map<string, (said: string) => void>();
let serial = 0;

export const onAndroid = (): boolean => window.__FORM_PLATFORM__?.os === 'android';
const bridge = (): Bridge | null => (onAndroid() && window.FormciteAndroid ? window.FormciteAndroid : null);

function ask(run: (b: Bridge, token: string) => void): Promise<string> {
  const b = bridge();
  if (!b) return Promise.resolve('');
  const token = `t${++serial}`;
  return new Promise((done) => {
    waiting.set(token, done);
    run(b, token);
  });
}

let full = false;
export const immersive = (): boolean => full;
export async function setImmersive(on: boolean): Promise<void> {
  full = (await ask((b, t) => b.immersive(t, on))) === 'on';
}

export const saveOnDevice =(name: string, mime: string, text: string): Promise<string> => ask((b, t) => b.saveText(t, name, mime, text));
export const termuxAllow = (): Promise<string> => ask((b, t) => b.termuxAllow(t));
export const termuxRun = async (id: string): Promise<boolean> => (await ask((b, t) => b.termuxRun(t, id))) === 'ok';

export async function termuxCheck(): Promise<TermuxState> {
  const said = await ask((b, t) => b.termuxCheck(t));
  try {
    return JSON.parse(said) as TermuxState;
  } catch {
    return { installed: false, permitted: false, answered: false, agents: [], steps: [], note: 'FormCite could not ask Termux.' };
  }
}

function showForm(): void {
  const root = document.documentElement;
  const p = window.__FORM_PLATFORM__;
  const form = p?.os === 'android' && (p.form === 'desktop' || p.form === 'tablet' || p.form === 'phone') ? p.form : '';
  if (!form) return;
  if (root.getAttribute('data-fc-os') !== 'android') root.setAttribute('data-fc-os', 'android');
  if (root.getAttribute('data-fc-form') !== form) root.setAttribute('data-fc-form', form);
}

async function importShared(paths: string[]): Promise<void> {
  for (const path of paths) {
    const name = path.split('/').pop() ?? path;
    try {
      const r = await api.post<Imported>('/library/import', { path });
      const skipped = r.skipped?.length ?? 0;
      const failed = r.failed?.length ?? 0;
      toast(`${name}: ${r.added?.length ?? 0} added${skipped ? `, ${skipped} already in the library` : ''}${failed ? `, ${failed} could not be read` : ''}.`);
    } catch (e) {
      toast(`${name} could not be imported: ${e instanceof Error ? e.message : String(e)}`, 'error');
    }
  }
}

export function startAndroid(): void {
  if (!onAndroid()) return;
  showForm();
  window.addEventListener('form-platform', showForm);
  window.__formciteAndroidDone = (token, said) => {
    const done = waiting.get(token);
    waiting.delete(token);
    done?.(said);
  };
  window.__formciteOpen = (paths) => { void importShared(paths); };
}
