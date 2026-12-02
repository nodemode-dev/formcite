import { api, EngineError } from './api';
import { keyHeaders } from './window-key';

export interface CslName { family?: string; given?: string; literal?: string }

export interface Attachment { id: string; name: string; mime: string; size: number; mode: string }
export interface Note { id: string; body: string }

export interface ItemDetail {
  id: string;
  type: string;
  csl: Record<string, unknown>;
  tags: string[];
  attachments: Attachment[];
  notes: Note[];
  trashed_at?: string | null;
}

export interface Fulltext { arxiv_id: string | null; arxiv_url: string | null; pdf_attachment_id: string | null; can_fetch_pdf: boolean }

export interface OpenResult { opened_with?: string; via?: string; [k: string]: unknown }

async function patch<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`/api${path}`, {
    method: 'PATCH',
    headers: { 'content-type': 'application/json', ...keyHeaders() },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    let detail = res.statusText;
    try { detail = (await res.json()).detail ?? detail; } catch { void 0; }
    throw new EngineError(typeof detail === 'string' ? detail : JSON.stringify(detail), res.status);
  }
  return (await res.json()) as T;
}

async function delWith<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`/api${path}`, {
    method: 'DELETE',
    headers: { 'content-type': 'application/json', ...keyHeaders() },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    let detail = res.statusText;
    try { detail = (await res.json()).detail ?? detail; } catch { void 0; }
    throw new EngineError(typeof detail === 'string' ? detail : JSON.stringify(detail), res.status);
  }
  return (await res.json()) as T;
}

const enc = encodeURIComponent;

export const detailApi = {
  item: (id: string, signal?: AbortSignal) => api.get<ItemDetail>(`/library/items/${enc(id)}`, signal),
  editField: (id: string, key: string, value: unknown) => patch<ItemDetail>(`/library/items/${enc(id)}`, { fields: { [key]: value } }),
  editFields: (id: string, fields: Record<string, unknown>) => patch<ItemDetail>(`/library/items/${enc(id)}`, { fields }),
  addTags: (id: string, names: string[]) => api.post<{ item_id: string; tags: string[] }>(`/library/items/${enc(id)}/tags`, { names }),
  removeTags: (id: string, names: string[]) => delWith<{ item_id: string; tags: string[] }>(`/library/items/${enc(id)}/tags`, { names }),
  trash: (id: string) => api.post<unknown>(`/library/items/${enc(id)}/trash`, {}),
  openAttachment: (attachmentId: string) => api.post<OpenResult>(`/library/attachments/${enc(attachmentId)}/open`, {}),
  fulltext: (id: string, signal?: AbortSignal) => api.get<Fulltext>(`/library/items/${enc(id)}/fulltext`, signal),
  fetchPdf: (id: string) => api.post<{ attached: boolean; attachment: Attachment }>(`/library/items/${enc(id)}/fulltext/pdf`, {}),
  openArxiv: (id: string) => api.post<{ url: string }>(`/library/items/${enc(id)}/open-arxiv`, {}),
  noteAdd: (id: string, body: string) => api.post<Note>(`/library/items/${enc(id)}/notes`, { body }),
  noteEdit: (noteId: string, body: string) => patch<Note>(`/library/notes/${enc(noteId)}`, { body }),
  noteDelete: (noteId: string) => delWith<unknown>(`/library/notes/${enc(noteId)}`, {}),
};
