import type { CommandRegistry } from './commands';
import { Emitter } from './events';

export type Grant = 'read' | 'write';

export interface PendingRequest {
  id: string;
  host: string;
  name: string;
  scope: Grant;
  askedAt: number;
  expiresAt: number;
}

export interface ConnectedApp {
  id: string;
  host: string;
  name: string;
  scope: Grant;
  createdAt: number;
  lastUsedAt: number | null;
  revoked: boolean;
}

export interface ConnectionsTransport {
  requests(): Promise<PendingRequest[]>;
  apps(): Promise<ConnectedApp[]>;
  waiting(): Promise<PendingRequest[]>;
  approve(id: string, scope: Grant): Promise<void>;
  deny(id: string): Promise<void>;
  withdraw(id: string): Promise<void>;
  revoke(id: string): Promise<void>;
}

export interface ConnectionsStatus {
  loaded: boolean;
  loading: boolean;
  error: string;
}

export interface ConnectionsEvents {
  'request:add': PendingRequest;
  'request:update': PendingRequest;
  'request:remove': string;
  'request:arrived': PendingRequest[];
  'waiting:add': PendingRequest;
  'waiting:update': PendingRequest;
  'waiting:remove': string;
  'app:add': ConnectedApp;
  'app:update': ConnectedApp;
  'app:remove': string;
  'busy': { id: string; busy: boolean };
  'status': ConnectionsStatus;
  'count': number;
}

function sameRequest(a: PendingRequest, b: PendingRequest): boolean {
  return a.host === b.host && a.name === b.name && a.scope === b.scope && a.askedAt === b.askedAt && a.expiresAt === b.expiresAt;
}

function sameApp(a: ConnectedApp, b: ConnectedApp): boolean {
  return a.host === b.host && a.name === b.name && a.scope === b.scope && a.createdAt === b.createdAt && a.lastUsedAt === b.lastUsedAt && a.revoked === b.revoked;
}

export class Connections {
  readonly events = new Emitter<ConnectionsEvents>();
  private readonly requests = new Map<string, PendingRequest>();
  private readonly apps = new Map<string, ConnectedApp>();
  private readonly waiting = new Map<string, PendingRequest>();
  private readonly busy = new Set<string>();
  private status: ConnectionsStatus = { loaded: false, loading: false, error: '' };
  private transport: ConnectionsTransport | null = null;
  private inflight: Promise<void> | null = null;

  attach(transport: ConnectionsTransport): void {
    this.transport = transport;
  }

  getStatus(): Readonly<ConnectionsStatus> { return this.status; }
  listRequests(): PendingRequest[] { return [...this.requests.values()]; }
  listApps(): ConnectedApp[] { return [...this.apps.values()]; }
  isBusy(id: string): boolean { return this.busy.has(id); }
  pendingCount(): number { return this.requests.size; }

  refresh(): Promise<void> {
    if (this.inflight) return this.inflight;
    const t = this.transport;
    if (!t) return Promise.resolve();
    this.setStatus({ ...this.status, loading: true });
    this.inflight = Promise.all([t.requests(), t.apps(), t.waiting()])
      .then(([reqs, apps, waiting]) => {
        this.mergeRequests(reqs);
        this.mergeWaiting(waiting);
        this.mergeApps(apps);
        this.setStatus({ loaded: true, loading: false, error: '' });
      })
      .catch((err: unknown) => {
        this.setStatus({ ...this.status, loading: false, error: err instanceof Error ? err.message : String(err) });
      })
      .finally(() => { this.inflight = null; });
    return this.inflight;
  }

  approve(id: string, scope: Grant): Promise<boolean> {
    return this.act(id, (t) => t.approve(id, scope), () => this.dropRequest(id), true);
  }

  deny(id: string): Promise<boolean> {
    return this.act(id, (t) => t.deny(id), () => this.dropRequest(id), false);
  }

  withdraw(id: string): Promise<boolean> {
    return this.act(id, (t) => t.withdraw(id), () => {
      if (this.waiting.delete(id)) this.events.emit('waiting:remove', id);
    }, false);
  }

  revoke(id: string): Promise<boolean> {
    return this.act(id, (t) => t.revoke(id), () => {
      const app = this.apps.get(id);
      if (app && !app.revoked) {
        const next = { ...app, revoked: true };
        this.apps.set(id, next);
        this.events.emit('app:update', next);
      }
    }, false);
  }

  private async act(id: string, run: (t: ConnectionsTransport) => Promise<void>, done: () => void, reloadApps: boolean): Promise<boolean> {
    const t = this.transport;
    if (!t || this.busy.has(id)) return false;
    this.setBusy(id, true);
    try {
      await run(t);
      done();
      if (reloadApps) {
        const [waiting, apps] = await Promise.all([t.waiting(), t.apps()]);
        this.mergeWaiting(waiting);
        this.mergeApps(apps);
      }
      return true;
    } catch (err) {
      this.setStatus({ ...this.status, error: err instanceof Error ? err.message : String(err) });
      return false;
    } finally {
      this.setBusy(id, false);
    }
  }

  private setBusy(id: string, on: boolean): void {
    if (on === this.busy.has(id)) return;
    if (on) this.busy.add(id); else this.busy.delete(id);
    this.events.emit('busy', { id, busy: on });
  }

  private setStatus(next: ConnectionsStatus): void {
    const s = this.status;
    if (s.loaded === next.loaded && s.loading === next.loading && s.error === next.error) return;
    this.status = next;
    this.events.emit('status', next);
  }

  private dropRequest(id: string): void {
    if (!this.requests.delete(id)) return;
    this.events.emit('request:remove', id);
    this.events.emit('count', this.requests.size);
  }

  private mergeRequests(list: PendingRequest[]): void {
    const before = this.requests.size;
    const seen = new Set(list.map((r) => r.id));
    for (const id of [...this.requests.keys()]) if (!seen.has(id)) { this.requests.delete(id); this.events.emit('request:remove', id); }
    const arrived: PendingRequest[] = [];
    for (const r of list) {
      const old = this.requests.get(r.id);
      if (!old) { this.requests.set(r.id, r); this.events.emit('request:add', r); arrived.push(r); }
      else if (!sameRequest(old, r)) { this.requests.set(r.id, r); this.events.emit('request:update', r); }
    }
    if (arrived.length && this.status.loaded) this.events.emit('request:arrived', arrived);
    if (this.requests.size !== before || arrived.length) this.events.emit('count', this.requests.size);
  }

  private mergeWaiting(list: PendingRequest[]): void {
    const seen = new Set(list.map((r) => r.id));
    for (const id of [...this.waiting.keys()]) if (!seen.has(id)) { this.waiting.delete(id); this.events.emit('waiting:remove', id); }
    for (const r of list) {
      const old = this.waiting.get(r.id);
      if (!old) { this.waiting.set(r.id, r); this.events.emit('waiting:add', r); }
      else if (!sameRequest(old, r)) { this.waiting.set(r.id, r); this.events.emit('waiting:update', r); }
    }
  }

  private mergeApps(list: ConnectedApp[]): void {
    const seen = new Set(list.map((a) => a.id));
    for (const id of [...this.apps.keys()]) if (!seen.has(id)) { this.apps.delete(id); this.events.emit('app:remove', id); }
    for (const a of list) {
      const old = this.apps.get(a.id);
      if (!old) { this.apps.set(a.id, a); this.events.emit('app:add', a); }
      else if (!sameApp(old, a)) { this.apps.set(a.id, a); this.events.emit('app:update', a); }
    }
  }
}

function idOf(args: unknown): string {
  const id = (args as { id?: unknown } | null)?.id;
  if (typeof id !== 'string' || !id) throw new Error('connections: id required');
  return id;
}

export function registerConnectionCommands(commands: CommandRegistry, c: Connections): void {
  commands.register({ id: 'connections.refresh', title: 'Check for connection requests', run: () => { void c.refresh(); } });
  commands.register({
    id: 'connections.approve',
    title: 'Approve a connection request',
    run: (args) => {
      const scope = (args as { scope?: unknown }).scope;
      void c.approve(idOf(args), scope === 'write' ? 'write' : 'read');
    },
  });
  commands.register({ id: 'connections.deny', title: 'Deny a connection request', run: (args) => { void c.deny(idOf(args)); } });
  commands.register({ id: 'connections.withdraw', title: 'Withdraw an approval', run: (args) => { void c.withdraw(idOf(args)); } });
  commands.register({ id: 'connections.revoke', title: 'Remove an app\'s access', run: (args) => { void c.revoke(idOf(args)); } });
}
