import type { ConnectedApp, ConnectionsTransport, Grant, PendingRequest } from '../engine/connections';
import { api } from './api';

type Row = Record<string, unknown>;

function when(v: unknown): number {
  if (typeof v === 'number' && Number.isFinite(v)) return v < 1e12 ? v * 1000 : v;
  if (typeof v === 'string' && v) { const t = Date.parse(v); return Number.isNaN(t) ? 0 : t; }
  return 0;
}

const text = (v: unknown): string => (typeof v === 'string' ? v : v == null ? '' : String(v));
const grant = (v: unknown): Grant => (v === 'write' ? 'write' : 'read');

function rows(data: unknown, field: string): Row[] {
  const list = Array.isArray(data) ? data : (data as Row | null)?.[field];
  return Array.isArray(list) ? list.filter((r): r is Row => !!r && typeof r === 'object') : [];
}

export function toRequest(r: Row): PendingRequest {
  return {
    id: text(r.id ?? r.request_id),
    host: text(r.host),
    name: text(r.name || r.host),
    scope: grant(r.scope),
    askedAt: when(r.requested_at ?? r.asked_at ?? r.created_at ?? r.created),
    expiresAt: when(r.expires_at ?? r.expires),
  };
}

export function toApp(r: Row): ConnectedApp {
  const used = r.last_used_at ?? r.last_used;
  return {
    id: text(r.id),
    host: text(r.host),
    name: text(r.name || r.host),
    scope: grant(r.scope),
    createdAt: when(r.created_at ?? r.created),
    lastUsedAt: used == null ? null : when(used),
    revoked: Boolean(r.revoked),
  };
}

export const serviceTransport: ConnectionsTransport = {
  requests: async () => rows(await api.get<unknown>('/service/requests'), 'requests').map(toRequest).filter((r) => r.id),
  apps: async () => rows(await api.get<unknown>('/service/tokens'), 'tokens').map(toApp).filter((a) => a.id),
  waiting: async () => rows(await api.get<unknown>('/cite/v1/pair/approved/waiting'), 'requests').map(toRequest).filter((r) => r.id),
  approve: async (id, scope) => { await api.post(`/service/requests/${encodeURIComponent(id)}/approve`, { scope }); },
  deny: async (id) => { await api.post(`/service/requests/${encodeURIComponent(id)}/deny`, {}); },
  withdraw: async (id) => { await api.post(`/service/requests/${encodeURIComponent(id)}/withdraw`, {}); },
  revoke: async (id) => { await api.del(`/service/tokens/${encodeURIComponent(id)}`); },
};
