import { keyHeaders } from './window-key';

export class EngineError extends Error {
  constructor(message: string, readonly status: number) {
    super(message);
  }
}

function readable(detail: unknown): string {
  if (!Array.isArray(detail)) return String(detail);
  return detail.map((d: { loc?: unknown[]; msg?: unknown }) => {
    const at = Array.isArray(d?.loc) ? d.loc.filter((x) => x !== 'body').join('.') : '';
    const msg = String(d?.msg ?? d);
    return at ? `${at}: ${msg}` : msg;
  }).join('; ');
}

async function call<T>(method: string, path: string, body?: unknown, signal?: AbortSignal): Promise<T> {
  const res = await fetch(`/api${path}`, {
    method,
    headers: body === undefined ? keyHeaders() : { 'content-type': 'application/json', ...keyHeaders() },
    body: body === undefined ? undefined : JSON.stringify(body),
    signal,
  });
  if (!res.ok) {
    let detail = res.statusText;
    try { detail = (await res.json()).detail ?? detail; } catch { void 0; }
    throw new EngineError(readable(detail), res.status);
  }
  return (await res.json()) as T;
}

export const api = {
  get: <T>(path: string, signal?: AbortSignal) => call<T>('GET', path, undefined, signal),
  post: <T>(path: string, body: unknown = {}) => call<T>('POST', path, body),
  put: <T>(path: string, body: unknown) => call<T>('PUT', path, body),
  del: <T>(path: string) => call<T>('DELETE', path),
};

export interface Health {
  status: string;
  app: string;
  version: string;
  window: 'launch' | 'dev';
}

export async function readHealth(timeoutMs = 4000): Promise<Health | null> {
  try {
    const h = await api.get<Partial<Health>>('/health', AbortSignal.timeout(timeoutMs));
    if (h.status !== 'ok' || h.app !== 'formcite') return null;
    return {
      status: h.status,
      app: h.app,
      version: typeof h.version === 'string' ? h.version : '',
      window: h.window === 'launch' ? 'launch' : 'dev',
    };
  } catch {
    return null;
  }
}
