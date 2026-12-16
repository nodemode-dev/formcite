const HEADER = 'x-formcite-window-key';
const KEPT = 'formcite.windowKey';

let key = '';
let launched = false;

function takeLaunchCode(): string {
  const params = new URLSearchParams(location.hash.replace(/^#/, ''));
  const code = params.get('launch') ?? '';
  if (!params.has('launch')) return '';
  params.delete('launch');
  const rest = params.toString();
  history.replaceState(history.state, '', location.pathname + location.search + (rest ? `#${rest}` : ''));
  return code;
}

async function exchange(body?: { code: string }): Promise<string> {
  try {
    const res = await fetch('/api/window/key', {
      method: 'POST',
      headers: body === undefined ? undefined : { 'content-type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
    const data = res.ok ? await res.json() as { key?: unknown } : {};
    return typeof data.key === 'string' ? data.key : '';
  } catch {
    return '';
  }
}

let pending: Promise<boolean> | null = null;

function kept(): string {
  try { return sessionStorage.getItem(KEPT) ?? ''; } catch { return ''; }
}

function keep(value: string): void {
  try { if (value) sessionStorage.setItem(KEPT, value); else sessionStorage.removeItem(KEPT); } catch { void 0; }
}

async function keptWorks(value: string): Promise<boolean> {
  try {
    return (await fetch('/api/window/look', { headers: { [HEADER]: value } })).ok;
  } catch {
    return false;
  }
}

async function claim(): Promise<boolean> {
  const given = (window as { __FORMCITE_WINDOW_KEY?: unknown }).__FORMCITE_WINDOW_KEY;
  if (typeof given === 'string' && given) {
    launched = true;
    key = given;
    return true;
  }
  const code = takeLaunchCode();
  if (code) {
    launched = true;
    const got = await exchange({ code });
    if (got) { key = got; keep(got); }
    if (key) return true;
  }
  const held = kept();
  if (held && await keptWorks(held)) {
    launched = true;
    key = held;
  } else if (held) {
    keep('');
  }
  return key !== '';
}

export function loadWindowKey(): Promise<boolean> {
  if (key) return Promise.resolve(true);
  pending ??= claim().finally(() => { pending = null; });
  return pending;
}

export const hasWindowKey = (): boolean => key !== '';
export const wasLaunched = (): boolean => launched;
export const keyHeaders = (): Record<string, string> => (key ? { [HEADER]: key } : {});
