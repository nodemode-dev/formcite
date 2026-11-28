import type { Engine, EngineStatus } from '../engine';
import { readHealth } from '../io/api';
import { hasWindowKey, loadWindowKey, wasLaunched } from '../io/window-key';
import { VERSION } from '../version';
import { delayedIndicator, el, q, setClass, setText } from './dom';
import { toast } from './toast';

const POLL_MS = 10000;
const RECONNECT_MS = 30000;

function label(s: EngineStatus): string {
  if (s.link === 'up') return s.version ? `Engine ${s.version} reachable` : 'Engine reachable';
  if (s.link === 'down') return 'Engine not reachable';
  return 'Checking engine';
}

type LiveState = 'live' | 'reconnecting' | 'down';

function liveState(link: EngineStatus['link']): LiveState {
  return link === 'up' ? 'live' : link === 'down' ? 'down' : 'reconnecting';
}

function mountLive(engine: Engine, host: HTMLElement): void {
  const head = host.querySelector<HTMLElement>('.fc-sb-head');
  if (!head) return;
  const box = el<HTMLElement>(`<span class="fc-sb-live" title="Version ${VERSION}"><span class="fc-sb-dot" data-state="reconnecting" aria-hidden="true"></span><span class="fc-sb-version">${VERSION}</span></span>`);
  head.appendChild(box);
  const dot = q<HTMLElement>(box, '.fc-sb-dot');
  let lostAt = 0;
  let timer = 0;
  const write = (): void => {
    const link = engine.getState().engine.link;
    let next = liveState(link);
    if (link === 'down' && dot.dataset.state === 'live') lostAt = Date.now();
    if (link !== 'down') lostAt = 0;
    if (next === 'down' && lostAt && Date.now() - lostAt < RECONNECT_MS) {
      next = 'reconnecting';
      window.clearTimeout(timer);
      timer = window.setTimeout(write, RECONNECT_MS - (Date.now() - lostAt) + 50);
    }
    if (dot.dataset.state !== next) dot.dataset.state = next;
  };
  write();
  engine.events.on('engine:status', write);
}

export function bindStatus(engine: Engine, host: HTMLElement): void {
  mountLive(engine, host);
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
