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

export async function loadWindowKey(): Promise<boolean> {
  if (key) return true;
  const code = takeLaunchCode();
  if (code) {
    launched = true;
    key = await exchange({ code });
    return key !== '';
  }
  if (launched) return false;
  key = await exchange();
  return key !== '';
}

export const hasWindowKey = (): boolean => key !== '';
export const wasLaunched = (): boolean => launched;
export const keyHeaders = (): Record<string, string> => (key ? { [HEADER]: key } : {});
