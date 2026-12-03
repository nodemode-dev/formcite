import { keyHeaders } from './window-key';

export type Change = [seq: number, kind: string, item: string | null, ref: string | null, origin: string];

export type FeedMessage =
  | { t: 'hello'; lib: string; seq: number; stale: boolean; switched: boolean }
  | { t: 'changes'; lib: string; seq: number; ch: Change[] }
  | { t: 'stale'; lib: string; seq: number }
  | { t: 'switch' };

export async function readFeed(since: number | null, lib: string, on: (m: FeedMessage) => void, signal: AbortSignal): Promise<void> {
  const p = new URLSearchParams();
  if (since !== null) p.set('since', String(since));
  if (lib) p.set('lib', lib);
  const res = await fetch(`/api/changes/stream?${p}`, { headers: keyHeaders(), signal, cache: 'no-store' });
  if (!res.ok || !res.body) throw new Error(`changes feed answered ${res.status}`);
  const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
  let buf = '';
  for (;;) {
    const { value, done } = await reader.read();
    if (done) return;
    buf += value;
    let cut = buf.indexOf('\n\n');
    while (cut >= 0) {
      const frame = buf.slice(0, cut);
      buf = buf.slice(cut + 2);
      cut = buf.indexOf('\n\n');
      const data = frame.split('\n').filter((l) => l.startsWith('data: ')).map((l) => l.slice(6)).join('\n');
      if (!data) continue;
      try { on(JSON.parse(data) as FeedMessage); } catch { void 0; }
    }
  }
}
