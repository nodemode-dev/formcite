import { api } from './api';
import { hasWindowKey } from './window-key';

export interface SavedLook { mode: string; dark: string; light: string; accent: string; title_field: string; home: string; titlebar: string; dock: string; tour: string; saved: boolean }
export type LookPatch = Partial<Omit<SavedLook, 'saved'>>;

const WAIT_MS = 250;
const WAIT_TRIES = 40;

let pending: LookPatch = {};
let sending = false;

async function keyReady(): Promise<boolean> {
  for (let i = 0; i < WAIT_TRIES; i += 1) {
    if (hasWindowKey()) return true;
    await new Promise((r) => setTimeout(r, WAIT_MS));
  }
  return hasWindowKey();
}

async function flush(): Promise<void> {
  if (sending) return;
  sending = true;
  try {
    if (!(await keyReady())) return;
    while (Object.keys(pending).length) {
      const body = pending;
      pending = {};
      try {
        await api.put<SavedLook>('/window/look', body);
      } catch (e) {
        pending = { ...body, ...pending };
        console.error('[look] engine save failed:', e);
        return;
      }
    }
  } finally {
    sending = false;
  }
}

export function saveLook(patch: LookPatch): void {
  pending = { ...pending, ...patch };
  void flush();
}

export const engineHasLook = (): boolean => document.documentElement.getAttribute('data-fc-saved') === '1';
