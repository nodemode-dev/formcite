export type EngineLink = 'checking' | 'up' | 'down';
export type WindowMode = 'launch' | 'dev' | '';

export interface EngineStatus {
  link: EngineLink;
  version: string;
  window: WindowMode;
}

export interface AppState {
  engine: EngineStatus;
  theme: string;
}

export interface StateEvents {
  'engine:status': EngineStatus;
  'theme:changed': string;
}

export function initialState(theme: string): AppState {
  return { engine: { link: 'checking', version: '', window: '' }, theme };
}

export function sameStatus(a: EngineStatus, b: EngineStatus): boolean {
  return a.link === b.link && a.version === b.version && a.window === b.window;
}

export function isEngineStatus(v: unknown): v is EngineStatus {
  if (!v || typeof v !== 'object') return false;
  const s = v as Record<string, unknown>;
  return (s.link === 'checking' || s.link === 'up' || s.link === 'down')
    && typeof s.version === 'string'
    && (s.window === 'launch' || s.window === 'dev' || s.window === '');
}
