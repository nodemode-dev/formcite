import type { ConnectedApp, Engine, Grant, PendingRequest, ViewId } from '../engine';
import { hasWindowKey } from '../io/window-key';
import { serviceTransport } from '../io/service';
import { el, q, setClass, setDisabled, setHidden, setText } from './dom';
import { icon } from './icons';
import { toast } from './toast';

export const CHECK_MS = 5000;
const TICK_MS = 1000;

export const CONNECTIONS_PANE = `
<section class="fc-pane fc-conn" aria-label="Connections">
  <h2 class="fc-pane-head">${icon('link', 14)}<span>Connections</span></h2>
  <div class="fc-pane-body fc-conn-body">
    <p class="fc-conn-intro">Apps on this computer, such as other Form apps or your own agents, can ask to use your library. If you approve one, it can search and cite from your library, or also add to it when you allow that. Nothing leaves this computer, and you can take the access back here at any time.</p>
    <p class="fc-conn-error" role="status" aria-live="polite"></p>
    <div class="fc-conn-cols">
      <section class="fc-conn-group" aria-labelledby="fc-conn-pending-head">
        <h3 class="fc-section-head" id="fc-conn-pending-head">${icon('info', 14)}<span>Waiting for your answer</span></h3>
        <div class="fc-conn-rows" data-list="requests"><p class="fc-conn-empty">No app is asking right now.</p></div>
      </section>
      <section class="fc-conn-group" aria-labelledby="fc-conn-waiting-head">
        <h3 class="fc-section-head" id="fc-conn-waiting-head">${icon('info', 14)}<span>Approved, waiting for the app to collect</span></h3>
        <div class="fc-conn-rows" data-list="waiting"><p class="fc-conn-empty">No approved request is waiting.</p></div>
      </section>
      <section class="fc-conn-group" aria-labelledby="fc-conn-apps-head">
        <h3 class="fc-section-head" id="fc-conn-apps-head">${icon('link', 14)}<span>Connected apps</span></h3>
        <div class="fc-conn-rows" data-list="apps"><p class="fc-conn-empty">No apps are connected.</p></div>
      </section>
    </div>
  </div>
</section>`;

const asks = (g: Grant): string => (g === 'write' ? 'Asks to search, cite and add to your FormCite library' : 'Asks to search and cite from your FormCite library');
const may = (g: Grant): string => (g === 'write' ? 'Can search, cite and add to your FormCite library' : 'Can search and cite from your FormCite library');

function span(ms: number): string {
  const m = Math.round(ms / 60000);
  if (m < 1) return 'less than a minute';
  if (m < 60) return m === 1 ? '1 minute' : `${m} minutes`;
  const h = Math.round(m / 60);
  return h === 1 ? '1 hour' : `${h} hours`;
}

function expiry(r: PendingRequest, now: number): string {
  if (!r.expiresAt) return '';
  const left = r.expiresAt - now;
  return left <= 0 ? 'This request has expired' : `Expires in ${span(left)}`;
}

function lastUsed(a: ConnectedApp, now: number): string {
  if (a.revoked) return 'Access removed';
  if (!a.lastUsedAt) return 'Not used yet';
  const ago = now - a.lastUsedAt;
  return ago < 60000 ? 'Last used just now' : `Last used ${span(ago)} ago`;
}

function requestRow(r: PendingRequest): HTMLElement {
  const n = el(`<article class="fc-conn-row">
    <div class="fc-conn-main"><span class="fc-conn-name"></span><span class="fc-conn-host"></span><span class="fc-conn-what"></span><span class="fc-conn-when"></span></div>
    <div class="fc-conn-actions"><div class="fc-conn-act">
      <button type="button" class="fc-btn is-primary" data-act="approve">Approve</button>
      <button type="button" class="fc-btn" data-act="approve-read">Approve reading only</button>
      <button type="button" class="fc-btn" data-act="deny">Deny</button>
    </div></div>
  </article>`);
  n.dataset.key = r.id;
  updateRequestRow(n, r, Date.now());
  return n;
}

function updateRequestRow(n: HTMLElement, r: PendingRequest, now: number): void {
  setText(q(n, '.fc-conn-name'), r.name);
  setText(q(n, '.fc-conn-host'), r.host);
  setText(q(n, '.fc-conn-what'), asks(r.scope));
  setText(q(n, '.fc-conn-when'), expiry(r, now));
  setHidden(q(n, '[data-act="approve-read"]'), r.scope !== 'write');
  const gone = !!r.expiresAt && r.expiresAt <= now;
  setClass(n, 'is-expired', gone);
  for (const b of n.querySelectorAll<HTMLButtonElement>('[data-act="approve"], [data-act="approve-read"]')) setDisabled(b, gone || n.classList.contains('is-busy'));
}

function waitingRow(r: PendingRequest): HTMLElement {
  const n = el(`<article class="fc-conn-row is-waiting">
    <div class="fc-conn-main"><span class="fc-conn-name"></span><span class="fc-conn-host"></span><span class="fc-conn-what"></span><span class="fc-conn-when"></span></div>
    <div class="fc-conn-actions"><div class="fc-conn-act"><button type="button" class="fc-btn" data-act="withdraw">Withdraw approval</button></div></div>
  </article>`);
  n.dataset.key = r.id;
  updateWaitingRow(n, r, Date.now());
  return n;
}

function updateWaitingRow(n: HTMLElement, r: PendingRequest, now: number): void {
  setText(q(n, '.fc-conn-name'), r.name);
  setText(q(n, '.fc-conn-host'), r.host);
  setText(q(n, '.fc-conn-what'), may(r.scope));
  setText(q(n, '.fc-conn-when'), r.expiresAt && r.expiresAt <= now ? 'Not collected in time' : r.expiresAt ? `Collect within ${span(r.expiresAt - now)}` : '');
}

function appRow(a: ConnectedApp): HTMLElement {
  const n = el(`<article class="fc-conn-row">
    <div class="fc-conn-main"><span class="fc-conn-name"></span><span class="fc-conn-host"></span><span class="fc-conn-what"></span><span class="fc-conn-when"></span></div>
    <div class="fc-conn-actions">
      <div class="fc-conn-act"><button type="button" class="fc-btn" data-act="revoke">Remove access</button></div>
      <div class="fc-conn-act fc-conn-confirm"><span class="fc-conn-ask">Remove its access?</span>
        <button type="button" class="fc-btn is-danger" data-act="revoke-yes">Remove</button>
        <button type="button" class="fc-btn" data-act="revoke-no">Keep</button>
      </div>
    </div>
  </article>`);
  n.dataset.key = a.id;
  updateAppRow(n, a, Date.now());
  return n;
}

function updateAppRow(n: HTMLElement, a: ConnectedApp, now: number): void {
  setText(q(n, '.fc-conn-name'), a.name);
  setText(q(n, '.fc-conn-host'), a.host);
  setText(q(n, '.fc-conn-what'), a.revoked ? 'Can no longer use your library' : may(a.scope));
  setText(q(n, '.fc-conn-when'), lastUsed(a, now));
  setClass(n, 'is-revoked', a.revoked);
  if (a.revoked) setClass(n, 'is-confirming', false);
}

export function bindConnections(engine: Engine, host: HTMLElement): void {
  const c = engine.connections;
  const panes = q<HTMLElement>(host, '.fc-panes');
  const pane = q<HTMLElement>(host, '.fc-conn');
  const reqList = q<HTMLElement>(pane, '[data-list="requests"]');
  const appList = q<HTMLElement>(pane, '[data-list="apps"]');
  const waitList = q<HTMLElement>(pane, '[data-list="waiting"]');
  const waiting = new Map<string, PendingRequest>();
  const errorLine = q<HTMLElement>(pane, '.fc-conn-error');
  const count = q<HTMLElement>(host, '.fc-nav-count');
  const navs = Array.from(host.querySelectorAll<HTMLButtonElement>('.fc-nav-item'));
  const rowOf = (list: HTMLElement, id: string): HTMLElement | null => list.querySelector<HTMLElement>(`:scope > [data-key="${CSS.escape(id)}"]`);
  const requests = new Map<string, PendingRequest>();
  const apps = new Map<string, ConnectedApp>();

  c.events.on('request:add', (r) => { requests.set(r.id, r); if (!rowOf(reqList, r.id)) reqList.append(requestRow(r)); });
  c.events.on('request:update', (r) => { requests.set(r.id, r); const n = rowOf(reqList, r.id); if (n) updateRequestRow(n, r, Date.now()); });
  c.events.on('request:remove', (id) => { requests.delete(id); rowOf(reqList, id)?.remove(); });
  c.events.on('waiting:add', (r) => { waiting.set(r.id, r); if (!rowOf(waitList, r.id)) waitList.append(waitingRow(r)); });
  c.events.on('waiting:update', (r) => { waiting.set(r.id, r); const n = rowOf(waitList, r.id); if (n) updateWaitingRow(n, r, Date.now()); });
  c.events.on('waiting:remove', (id) => { waiting.delete(id); rowOf(waitList, id)?.remove(); });
  c.events.on('app:add', (a) => { apps.set(a.id, a); if (!rowOf(appList, a.id)) appList.append(appRow(a)); });
  c.events.on('app:update', (a) => { apps.set(a.id, a); const n = rowOf(appList, a.id); if (n) updateAppRow(n, a, Date.now()); });
  c.events.on('app:remove', (id) => { apps.delete(id); rowOf(appList, id)?.remove(); });
  c.events.on('busy', ({ id, busy }) => {
    const n = rowOf(reqList, id) ?? rowOf(appList, id) ?? rowOf(waitList, id);
    if (!n) return;
    setClass(n, 'is-busy', busy);
    for (const b of n.querySelectorAll<HTMLButtonElement>('button')) setDisabled(b, busy);
    const r = requests.get(id);
    if (r && !busy) updateRequestRow(n, r, Date.now());
  });
  c.events.on('status', (s) => {
    setClass(pane, 'is-loaded', s.loaded);
    setText(errorLine, s.error ? `Something went wrong: ${s.error}` : '');
  });
  c.events.on('count', (n) => {
    setText(count, n ? String(n) : '');
    setClass(count, 'is-on', n > 0);
    count.setAttribute('aria-label', n === 1 ? '1 app is waiting for your answer' : `${n} apps are waiting for your answer`);
  });
  const TOAST_KEY = 'connections-arrived';
  let dropToast: (() => void) | null = null;
  const openConnections = (): void => {
    if (panes.dataset.view !== 'connections') navs.find((b) => b.dataset.view === 'connections')?.click();
  };
  const askText = (list: PendingRequest[]): string => (list.length === 1
    ? `${list[0].name} asks to use your library. Open Connections to answer.`
    : `${list.length} apps ask to use your library. Open Connections to answer.`);
  const toastShown = (): boolean => !!document.querySelector(`#toast-root > [data-key="${TOAST_KEY}"]:not(.is-leaving)`);
  const settleToast = (): void => {
    if (!toastShown()) return;
    const now = Date.now();
    const open = Array.from(requests.values()).filter((r) => !r.expiresAt || r.expiresAt > now);
    if (!open.length) { dropToast?.(); dropToast = null; return; }
    dropToast = toast(askText(open), 'info', { key: TOAST_KEY, ms: 8000, onOpen: openConnections });
  };
  c.events.on('request:arrived', (list) => {
    dropToast = toast(askText(list), 'info', { key: TOAST_KEY, ms: 8000, onOpen: openConnections });
  });
  c.events.on('request:remove', settleToast);
  c.events.on('request:update', settleToast);

  host.addEventListener('click', (e) => {
    const t = e.target instanceof Element ? e.target : null;
    const nav = t?.closest<HTMLButtonElement>('.fc-nav-item');
    if (nav?.dataset.view === 'preferences') {
      engine.dispatch('app.preferences');
      return;
    }
    if (nav) {
      const view = (nav.dataset.view ?? 'library') as ViewId;
      if (panes.dataset.view !== view) panes.dataset.view = view;
      engine.library.setView(view);
      for (const b of navs) { setClass(b, 'is-active', b === nav); b.setAttribute('aria-current', b === nav ? 'page' : 'false'); }
      if (view === 'connections') engine.dispatch('connections.refresh');
      return;
    }
    const btn = t?.closest<HTMLButtonElement>('button[data-act]');
    const row = btn?.closest<HTMLElement>('.fc-conn-row');
    const id = row?.dataset.key;
    if (!btn || !row || !id || btn.disabled) return;
    const act = btn.dataset.act;
    if (act === 'approve') engine.dispatch('connections.approve', { id, scope: requests.get(id)?.scope ?? 'read' });
    else if (act === 'approve-read') engine.dispatch('connections.approve', { id, scope: 'read' });
    else if (act === 'withdraw') engine.dispatch('connections.withdraw', { id });
    else if (act === 'deny') engine.dispatch('connections.deny', { id });
    else if (act === 'revoke') { setClass(row, 'is-confirming', true); q<HTMLButtonElement>(row, '[data-act="revoke-no"]').focus(); }
    else if (act === 'revoke-no') { setClass(row, 'is-confirming', false); q<HTMLButtonElement>(row, '[data-act="revoke"]').focus(); }
    else if (act === 'revoke-yes') engine.dispatch('connections.revoke', { id });
  });

  window.setInterval(() => {
    if (document.visibilityState !== 'visible' || panes.dataset.view !== 'connections') return;
    const now = Date.now();
    for (const [id, r] of requests) { const n = rowOf(reqList, id); if (n) updateRequestRow(n, r, now); }
    for (const [id, a] of apps) { const n = rowOf(appList, id); if (n) updateAppRow(n, a, now); }
    for (const [id, r] of waiting) { const n = rowOf(waitList, id); if (n) updateWaitingRow(n, r, now); }
  }, TICK_MS);
}

export function watchConnections(engine: Engine): void {
  engine.connections.attach(serviceTransport);
  const check = (): void => {
    if (document.visibilityState !== 'visible' || !hasWindowKey()) return;
    engine.dispatch('connections.refresh');
  };
  check();
  window.setInterval(check, CHECK_MS);
  window.addEventListener('focus', check);
  document.addEventListener('visibilitychange', check);
}

export function navItems(): string {
  return `<div class="fc-nav" role="navigation" aria-label="Views">
    <button type="button" class="fc-nav-item is-active" data-view="library" aria-current="page">${icon('viewList', 14)}<span>Items</span><span></span></button>
    <button type="button" class="fc-nav-item" data-view="duplicates" aria-current="false">${icon('duplicates', 14)}<span>Duplicates</span><span></span></button>
    <button type="button" class="fc-nav-item" data-view="trash" aria-current="false">${icon('trash', 14)}<span>Trash</span><span></span></button>
    <button type="button" class="fc-nav-item" data-view="connections" aria-current="false">${icon('link', 14)}<span>Connections</span><span class="fc-nav-count"></span></button>
    <button type="button" class="fc-nav-item" data-view="preferences" aria-current="false">${icon('sliders', 14)}<span>Preferences</span><span></span></button>
  </div>`;
}
