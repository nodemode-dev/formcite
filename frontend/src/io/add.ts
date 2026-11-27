import { api, EngineError } from './api';
import { keyHeaders } from './window-key';

export interface Brief { id: string; title?: string | null; year?: number | string | null }
export interface Source { kind: string; value: string }
export interface LookupPreview {
  record: Record<string, unknown>;
  source: Source;
  duplicates: Brief[];
}
export interface AddResult {
  added: boolean;
  duplicate_of: string | null;
  batch_id: string | null;
  item: { id: string; title?: string | null };
  source: Source;
}
export interface ImportResult {
  batch_id: string;
  format: string;
  added: string[];
  skipped: { index: number; title: string; duplicate_of: string }[];
  failed: { index: number; title: string; error: string }[];
  keywords_as_tags?: boolean;
  tags_created?: number;
  tags_reused?: number;
  items_tagged?: number;
}
export interface FormatInfo { name: string; available: boolean; extensions: string[] }
export interface IdentifyResult {
  file: string;
  found: boolean;
  added: boolean;
  duplicate_of?: string | null;
  item?: { id: string; title?: string | null };
  message: string;
}
export interface ExportScope { collection?: string; tag?: string; ids?: string[] }

export const lookupPreview = (text: string) => api.post<LookupPreview>('/library/lookup', { text });
export const addFromIdentifier = (text: string) => api.post<AddResult>('/library/items/from-identifier', { text });
export const importText = (text: string, format: string | null, keywordsAsTags = false) =>
  api.post<ImportResult>('/library/import', { text, format: format || null, keywords_as_tags: keywordsAsTags });
export const listFormats = () => api.get<FormatInfo[]>('/library/formats');
export const identifyPath = (path: string) => api.post<IdentifyResult>('/library/identify', { path });

export async function identifyUpload(file: File): Promise<IdentifyResult> {
  const res = await fetch(`/api/library/identify/upload?name=${encodeURIComponent(file.name)}`, {
    method: 'POST',
    headers: { ...keyHeaders(), 'content-type': 'application/pdf' },
    body: file,
  });
  if (!res.ok) {
    let detail = res.statusText;
    try { detail = String((await res.json()).detail ?? detail); } catch { void 0; }
    throw new EngineError(detail, res.status);
  }
  return res.json() as Promise<IdentifyResult>;
}

export async function exportText(format: string, scope: ExportScope): Promise<string> {
  const p = new URLSearchParams({ format });
  if (scope.collection) p.set('collection', scope.collection);
  if (scope.tag) p.set('tag', scope.tag);
  if (scope.ids && scope.ids.length) p.set('ids', scope.ids.join(','));
  const res = await fetch(`/api/library/export?${p.toString()}`, { headers: keyHeaders() });
  if (!res.ok) {
    let detail = res.statusText;
    try { detail = String((await res.json()).detail ?? detail); } catch { void 0; }
    throw new EngineError(detail, res.status);
  }
  return res.text();
}
