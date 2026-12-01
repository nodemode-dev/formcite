const HEADER = 'x-formcite-window-key';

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

async function claim(): Promise<boolean> {
  const code = takeLaunchCode();
  if (code) {
    launched = true;
    const got = await exchange({ code });
    if (got) key = got;
    return key !== '';
  }
  if (launched) return key !== '';
  const got = await exchange();
  if (got) key = got;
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
