import type { DockAdapter, DockAgentStatus, DockChannel, DockProgram, DockState, DockTerminal, PtyKind } from './dock/adapter';
import { Dock } from './dock/dock';
import { EngineError } from './io/api';
import { outsideAgents } from './io/consent';
import { keyHeaders } from './io/window-key';
import { isMac } from './ui/dom';
import './styles/dock-tokens.css';
import './dock/dock.css';
import './styles/terminal.css';

export const DOCK_KEY = 'formcite.dock';
export const DOCK_SIZES = { minHeight: 140, maxHeightShare: 0.7, defaultHeight: 280, minWidth: 380, maxWidthShare: 0.6, defaultWidth: 460, keepWidth: 520 };
const RIGHT_FROM = 980;
export type OwnKind = 'antigravity' | 'grok';
const KINDS: Array<PtyKind | OwnKind> = ['shell', 'claude', 'codex', 'cursor', 'antigravity', 'grok'];
const PROGRAMS: Array<DockProgram | OwnKind> = ['claude', 'codex', 'cursor', 'antigravity', 'grok'];

export interface DockHandle { toggle(): void; open(): void; close(): void; install(kind: string): void }

async function call<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  const headers: Record<string, string> = body === undefined ? keyHeaders() : { 'content-type': 'application/json', ...keyHeaders() };
  const r = await fetch(`/api${path}`, body === undefined ? { method, headers } : { method, headers, body: JSON.stringify(body) });
  if (!r.ok) {
    const said = (await r.json().catch(() => ({}))) as { detail?: unknown };
    throw new EngineError(typeof said.detail === 'string' ? said.detail : r.statusText, r.status);
  }
  return r.json() as Promise<T>;
}

export function reserveDock(): void {
  const html = document.documentElement;
  let s: Partial<DockState> = {};
  try {
    const raw = localStorage.getItem(DOCK_KEY);
    const own: unknown = raw ? JSON.parse(raw) : null;
    s = own && typeof own === 'object' ? own as Partial<DockState> : {};
  } catch { s = {}; }
  const z = DOCK_SIZES;
  const maxW = Math.min(window.innerWidth * z.maxWidthShare, window.innerWidth - z.keepWidth);
  const h = Math.round(Math.max(z.minHeight, Math.min(window.innerHeight * z.maxHeightShare, typeof s.h === 'number' ? s.h : z.defaultHeight)));
  const w = Math.round(Math.max(z.minWidth, Math.min(maxW, typeof s.w === 'number' ? s.w : z.defaultWidth)));
  const right = s.side === 'right' && window.innerWidth >= RIGHT_FROM && maxW >= z.minWidth;
  const want: Array<[string, string]> = [['data-ft-dock', s.open === true ? 'open' : 'closed'], ['data-ft-dock-side', right ? 'right' : 'bottom'], ['data-ft-dock-h', String(h)], ['data-ft-dock-w', String(w)]];
  for (const [name, value] of want) if (html.getAttribute(name) !== value) html.setAttribute(name, value);
  const sizes: Array<[string, string]> = [['--ft-dock-size', `${h}px`], ['--ft-dock-wsize', `${w}px`]];
  for (const [name, value] of sizes) if (html.style.getPropertyValue(name) !== value) html.style.setProperty(name, value);
}

function socketChannel(socket: WebSocket): DockChannel {
  let data = (_chunk: string | Uint8Array): void => undefined;
  let exit = (): void => undefined;
  let closed = (): void => undefined;
  socket.binaryType = 'arraybuffer';
  socket.addEventListener('message', (msg) => {
    if (typeof msg.data === 'string') { data(msg.data); return; }
    try { if ((JSON.parse(new TextDecoder().decode(msg.data as ArrayBuffer)) as { type?: string }).type === 'exit') exit(); } catch { return; }
  });
  socket.addEventListener('close', () => closed());
  const send = (frame: string): void => {
    if (socket.readyState === WebSocket.OPEN) socket.send(frame);
    else if (socket.readyState === WebSocket.CONNECTING) socket.addEventListener('open', () => socket.send(frame), { once: true });
  };
  return {
    send: (chunk) => send(JSON.stringify({ type: 'input', data: chunk })),
    resize: (cols, rows) => send(JSON.stringify({ type: 'resize', cols, rows })),
    onData: (handler) => { data = handler; },
    onExit: (handler) => { exit = handler; },
    onClose: (handler) => { closed = handler; },
    close: () => socket.close(),
  };
}

interface EngineTerminal { id: string; title: string; kind?: string; alive?: boolean; tip?: string }
type Said = Partial<Record<DockProgram | OwnKind, { installed?: unknown; version?: unknown; install?: unknown; signedIn?: unknown; note?: unknown; label?: unknown }>>;
const text = (v: unknown): string => (typeof v === 'string' ? v : '');
const record = (x: EngineTerminal): DockTerminal<OwnKind> => ({ id: x.id, title: x.title, alive: x.alive !== false, kind: KINDS.find((k) => k === x.kind) ?? 'shell', ...(x.tip ? { tip: x.tip } : {}) });
const mod = (e: KeyboardEvent): boolean => (isMac ? e.metaKey && !e.ctrlKey : e.ctrlKey && !e.metaKey);

export function formciteDock(): DockAdapter<OwnKind> {
  const words = { app: 'FormCite', noun: 'library', start: './formcite boot' };
  return {
    words: { ...words, example: 'find the items with no year and fill them in', lead: 'Ask an agent to work on your library through FormCite.' },
    strings: {
      askPlaceholder: 'Ask Claude Code to work on your {noun}',
      empty: 'No terminal is open. Start a shell with the plus button or Claude Code with the agent button.',
      tourPanelBody: 'This panel runs a terminal, or an agent such as Claude Code, beside your {noun}. It stays out of the way until you open it.',
      tourChatBody: 'Type what you want in this line, for example "{example}", and press Enter. Claude Code opens in a tab and works in {app}.',
      consentAlwaysAll: 'Always allow this tool, for any outside agent, until {app} restarts',
    },
    consent: { subscribe: (onAdd, onWithdraw) => outsideAgents.subscribe(onAdd, onWithdraw), answer: (id, choice) => outsideAgents.answer(id, choice) },
    placement: {
      mode: 'own',
      storage: { key: DOCK_KEY },
      sizes: DOCK_SIZES,
      canDockRight: () => window.innerWidth >= RIGHT_FROM,
    },
    isDockChord: (e) => mod(e) && !e.altKey && !e.shiftKey && (e.code === 'Backquote' || e.code === 'KeyJ'),
    chordLabel: () => `${isMac ? 'Cmd' : 'Ctrl'}+J`,
    tabs: () => ({ builtin: ['shell', 'claude', 'codex', 'cursor', 'antigravity', 'grok'] }),
    classes: { iconButton: 'fc-dock-ibtn', button: 'fc-btn', primaryButton: 'is-primary', input: 'fc-dock-input', select: 'fc-dock-input', note: 'fc-dock-note' },
    t: (_key, english) => english,
    onTheme: (handler) => {
      new MutationObserver(handler).observe(document.documentElement, { attributes: true, attributeFilter: ['data-dark-theme', 'data-light-theme', 'data-theme-pref', 'data-oled'] });
    },
    keyHeaders,
    errors: {
      message: (err) => (err instanceof EngineError ? err.message : null),
      kind: (err) => {
        if (err instanceof TypeError) return 'unreachable';
        if (!(err instanceof EngineError)) return null;
        if (err.status === 403) return 'refused';
        if (err.status === 409) return 'notInstalled';
        if (err.status === 404 || err.status === 405) return 'oldEngine';
        return err.status === 502 || err.status === 503 || err.status === 504 ? 'unreachable' : null;
      },
    },
    terminal: {
      list: async () => (await call<{ terminals: EngineTerminal[] }>('/terminal')).terminals.map(record),
      open: async (kind, o) => {
        const size = { cols: o.cols, rows: o.rows };
        if (kind === 'shell') return record(await call<EngineTerminal>('/terminal', 'POST', size));
        if (kind === 'claude') return record(await call<EngineTerminal>('/terminal/claude', 'POST', { ...size, ...(o.prompt ? { prompt: o.prompt } : {}), ...(o.resume ? { resume: o.resume } : {}) }));
        return record(await call<EngineTerminal>('/terminal/agent', 'POST', { ...size, kind }));
      },
      restart: async (id) => { await call<EngineTerminal>(`/terminal/${encodeURIComponent(id)}/restart`, 'POST', {}); },
      close: async (id) => { await call<{ ok: boolean }>(`/terminal/${encodeURIComponent(id)}`, 'DELETE'); },
      channel: async (id) => {
        const { ticket } = await call<{ ticket: string }>('/terminal/ticket', 'POST', {});
        const proto = location.protocol === 'https:' ? 'wss:' : 'ws:';
        return socketChannel(new WebSocket(`${proto}//${location.host}/api/terminal/${encodeURIComponent(id)}/stream?ticket=${encodeURIComponent(ticket)}`));
      },
    },
    install: async (kind, o) => record(await call<EngineTerminal>('/agents/install', 'POST', { kind, cols: o.cols, rows: o.rows })),
    agentStatus: async () => {
      let said: Said;
      try { said = await call<Said>('/agent/status'); } catch { return null; }
      const out: DockAgentStatus<OwnKind> = {};
      for (const kind of PROGRAMS) {
        const s = said[kind];
        if (s) out[kind] = { installed: s.installed === true, version: text(s.version) || null, install: text(s.install), signedIn: typeof s.signedIn === 'boolean' ? s.signedIn : null, ...(text(s.note) ? { note: text(s.note) } : {}) };
      }
      return out;
    },
  };
}

export function mountDock(host: HTMLElement): DockHandle {
  reserveDock();
  const dock = new Dock(formciteDock());
  dock.mount(host, host.querySelector(':scope > .fc-status'));
  return {
    toggle: () => dock.toggle(),
    open: () => { if (!dock.isOpen()) dock.toggle(true); },
    close: () => { if (dock.isOpen()) dock.toggle(false); },
    install: (kind) => { void dock.install(kind); },
  };
}
