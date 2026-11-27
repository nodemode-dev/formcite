import { api, EngineError } from './api';
import type { Scope, Sort } from '../engine/library';

export interface Row {
  id: string;
  type: string;
  title: string;
  creator: string;
  year: string;
  container: string;
  added: number;
  updated: number;
  attachments: number;
  tags: string[];
}

export interface RowPage { total: number; offset: number; rows: Row[] }

export interface RowQuery { scope: Scope; q: string; sort: Sort; offset: number; limit: number }

let rowsRoute: boolean | null = null;

function str(v: unknown): string { return v === null || v === undefined ? '' : String(v); }

function fromItem(i: Record<string, unknown>): Row {
  return {
    id: str(i.id),
    type: str(i.type),
    title: str(i.title),
    creator: str(i.first_creator ?? i.creator),
    year: str(i.year),
    container: str(i.container),
    added: Number(i.created_at ?? 0),
    updated: Number(i.updated_at ?? 0),
    attachments: Number(i.attachments ?? 0),
    tags: Array.isArray(i.tags) ? i.tags.map(str) : [],
  };
}

function scopeParams(scope: Scope, legacy: boolean): URLSearchParams {
  const p = new URLSearchParams();
  if (!legacy) {
    p.set('scope', scope.kind);
    if (scope.id) p.set('id', scope.id);
    return p;
  }
  if (scope.kind === 'collection') p.set('collection', scope.id);
  else if (scope.kind === 'tag') p.set('tag', scope.id);
  else if (scope.kind === 'batch') p.set('batch', scope.id);
  return p;
}

async function fromRows(rq: RowQuery, signal?: AbortSignal): Promise<RowPage> {
  const p = scopeParams(rq.scope, false);
  if (rq.q) p.set('q', rq.q);
  p.set('sort', rq.sort.key);
  p.set('desc', String(rq.sort.desc));
  p.set('offset', String(rq.offset));
  p.set('limit', String(rq.limit));
  return api.get<RowPage>(`/library/rows?${p}`, signal);
}

async function fromItems(rq: RowQuery, signal?: AbortSignal): Promise<RowPage> {
  const p = scopeParams(rq.scope, true);
  p.set('sort', rq.sort.key === 'added' ? 'created' : rq.sort.key);
  p.set('desc', String(rq.sort.desc));
  p.set('offset', String(rq.offset));
  p.set('limit', String(rq.limit));
  const page = await api.get<{ items: Record<string, unknown>[]; total: number; offset: number }>(`/library/items?${p}`, signal);
  return { total: page.total, offset: page.offset, rows: page.items.map(fromItem) };
}

export async function fetchRows(rq: RowQuery, signal?: AbortSignal): Promise<RowPage> {
  if (rowsRoute !== false) {
    try {
      const page = await fromRows(rq, signal);
      rowsRoute = true;
      return page;
    } catch (e) {
      if (!(e instanceof EngineError) || (e.status !== 404 && e.status !== 405)) throw e;
      rowsRoute = false;
    }
  }
  return fromItems(rq, signal);
}

export interface RowPosition { index: number; total: number }

export function isUnknown(e: unknown): boolean {
  return e instanceof EngineError && e.status === 404 && e.message !== 'Not Found';
}

export type PositionAnswer = RowPosition | 'unknown' | null;

export async function fetchPosition(id: string, rq: Omit<RowQuery, 'offset' | 'limit'>, trashed = false): Promise<PositionAnswer> {
  if (rowsRoute === false) return null;
  const p = scopeParams(rq.scope, false);
  if (rq.q) p.set('q', rq.q);
  p.set('sort', rq.sort.key);
  p.set('desc', String(rq.sort.desc));
  if (trashed) p.set('include_trashed', 'true');
  try {
    const pos = await api.get<RowPosition & { include_trashed?: boolean }>(`/library/rows/${encodeURIComponent(id)}/position?${p}`);
    return trashed && pos.include_trashed !== true ? null : { index: pos.index, total: pos.total };
  } catch (e) {
    if (e instanceof EngineError && e.status === 404 && e.message !== 'Not Found') return 'unknown';
    if (e instanceof EngineError && (e.status === 404 || e.status === 405)) return null;
    throw e;
  }
}

export async function fetchRow(id: string): Promise<Row> {
  if (rowsRoute !== false) {
    try { return await api.get<Row>(`/library/rows/${encodeURIComponent(id)}`); } catch (e) {
      if (!(e instanceof EngineError) || e.status !== 405) throw e;
    }
  }
  const item = await api.get<{ item?: Record<string, unknown> } & Record<string, unknown>>(`/library/items/${encodeURIComponent(id)}`);
  return fromItem(item.item ?? item);
}
