import { saveLook } from './io/look';

export const DOCK_KEY = 'formcite.dock';
const ATTR = 'data-fc-tour';
const root = document.documentElement;

function layout(): Record<string, unknown> {
  try {
    const v: unknown = JSON.parse(localStorage.getItem(DOCK_KEY) ?? 'null');
    return v && typeof v === 'object' ? v as Record<string, unknown> : {};
  } catch {
    return {};
  }
}

export const dockTourSeen = (): boolean => root.getAttribute(ATTR) === 'seen' || layout().seen === true;

export function setDockTourSeen(on: boolean): void {
  const word = on ? 'seen' : 'due';
  if (root.getAttribute(ATTR) !== word) root.setAttribute(ATTR, word);
  const { seen: _old, ...rest } = layout();
  try { localStorage.setItem(DOCK_KEY, JSON.stringify(on ? { ...rest, seen: true } : rest)); } catch (e) { console.error('[dock tour] save failed:', e); }
  saveLook({ tour: word });
}
