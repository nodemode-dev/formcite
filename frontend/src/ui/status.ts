import type { Engine, EngineStatus } from '../engine';
import { readHealth } from '../io/api';
import { hasWindowKey, loadWindowKey, wasLaunched } from '../io/window-key';
import { delayedIndicator, q, setClass, setText } from './dom';
import { toast } from './toast';

const POLL_MS = 10000;

function label(s: EngineStatus): string {
  if (s.link === 'up') return s.version ? `Engine ${s.version} reachable` : 'Engine reachable';
  if (s.link === 'down') return 'Engine not reachable';
  return 'Checking engine';
}

export function bindStatus(engine: Engine, host: HTMLElement): void {
  const node = q<HTMLElement>(host, '.fc-st-engine');
  const text = q<HTMLElement>(node, '.fc-st-text');
  let ready = false;
  let shown = false;
  const paint = (): void => {
    const s = engine.getState().engine;
    setText(text, label(s));
    setClass(node, 'is-up', s.link === 'up');
    setClass(node, 'is-down', s.link === 'down');
  };
  const stop = delayedIndicator(
    () => { shown = true; setText(text, 'Checking engine'); },
    () => { ready = true; paint(); },
  );
  let link = engine.getState().engine.link;
  engine.events.on('engine:status', () => {
    const next = engine.getState().engine.link;
    if (next !== link) {
      if (next === 'down' && link === 'up') toast('The engine stopped. FormCite will reconnect when it is back.', 'error', { ms: 0, key: 'engine-link' });
      else if (next === 'up' && link === 'down') toast('The engine is back.', 'info', { key: 'engine-link' });
      link = next;
    }
    if (ready) { paint(); return; }
    if (!shown) { ready = true; stop(); paint(); return; }
    stop();
  });
}

export async function probeEngine(engine: Engine): Promise<void> {
  if (!hasWindowKey() && !wasLaunched()) await loadWindowKey();
  const h = await readHealth();
  engine.dispatch('engine.status.set', h
    ? { link: 'up', version: h.version, window: h.window }
    : { link: 'down', version: '', window: '' });
}

export function watchEngine(engine: Engine): void {
  let busy = false;
  const tick = async (): Promise<void> => {
    if (busy) return;
    busy = true;
    try { await probeEngine(engine); } finally { busy = false; }
  };
  void tick();
  window.setInterval(() => { void tick(); }, POLL_MS);
}
