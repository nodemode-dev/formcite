import { api, EngineError } from './api';
import { keyHeaders } from './window-key';

export interface CollectionRow {
  id: string;
  parent_id: string | null;
  name: string;
  position: number;
  item_count: number;
}

export interface TagRow {
  id: string;
  name: string;
  item_count: number;
}

async function patch<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`/api${path}`, {
    method: 'PATCH',
    headers: { 'content-type': 'application/json', ...keyHeaders() },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    let detail: unknown = res.statusText;
    try { detail = (await res.json()).detail ?? detail; } catch { void 0; }
    throw new EngineError(typeof detail === 'string' ? detail : JSON.stringify(detail), res.status);
  }
  return (await res.json()) as T;
}

export const sideApi = {
  collections: () => api.get<CollectionRow[]>('/library/collections'),
  createCollection: (name: string, parentId: string | null = null) =>
    api.post<CollectionRow>('/library/collections', { name, parent_id: parentId }),
  renameCollection: (id: string, name: string) =>
    patch<CollectionRow>(`/library/collections/${encodeURIComponent(id)}`, { name }),
  deleteCollection: (id: string) =>
    api.del<{ id: string; deleted: boolean }>(`/library/collections/${encodeURIComponent(id)}`),
  scopeTotal: async (scope: 'all' | 'unfiled') =>
    (await api.get<{ total: number }>(`/library/rows?scope=${scope}&limit=1`)).total,
  tags: () => api.get<TagRow[]>('/library/tags'),
  renameTag: (id: string, name: string) =>
    patch<TagRow>(`/library/tags/${encodeURIComponent(id)}`, { name }),
  deleteTag: (id: string) =>
    api.del<{ id: string; deleted: boolean }>(`/library/tags/${encodeURIComponent(id)}`),
};
