import { el } from './dom';
import { toast } from './toast';

export interface EntryStatus { outcome: string; appimage: boolean; enabled: boolean; path: string }

const KEY = 'desktop-entry';
const ADDED = 'FormCite was added to your applications menu. You can remove it now or turn this off at any time in Settings.';
let known: Promise<EntryStatus | null> | null = null;

async function call<T>(name: string, args?: Record<string, unknown>): Promise<T | null> {
  if (!('__TAURI_INTERNALS__' in window)) return null;
  try {
    const { invoke } = await import('@tauri-apps/api/core');
    return await invoke<T>(name, args);
  } catch {
    return null;
  }
}

export function entryStatus(): Promise<EntryStatus | null> {
  known ??= call<EntryStatus>('desktop_entry_status');
  return known;
}

export async function setEntry(on: boolean): Promise<boolean> {
  const done = await call<string>('desktop_entry_set', { on });
  known = null;
  await entryStatus();
  return done !== null;
}

export function announceEntry(): void {
  void entryStatus().then((s) => {
    if (s?.outcome !== 'added') return;
    toast(ADDED, 'info', { key: KEY, ms: 0 });
    const node = document.querySelector<HTMLElement>(`#toast-root .fc-toast[data-key="${KEY}"]`);
    if (!node || node.querySelector('.fc-toast-act')) return;
    const act = el<HTMLButtonElement>('<button type="button" class="fc-toast-act">Remove</button>');
    act.addEventListener('click', () => {
      node.querySelector<HTMLButtonElement>('.fc-toast-close')?.click();
      void setEntry(false).then((ok) => toast(ok ? 'FormCite was removed from your applications menu.' : 'FormCite could not change your applications menu.', ok ? 'info' : 'error'));
    });
    node.firstElementChild?.after(act);
  });
}
