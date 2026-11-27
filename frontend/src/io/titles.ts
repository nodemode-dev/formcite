import { api } from './api';
import { detailApi } from './detail';

export interface Identifier { kind: string; field: string; value: string }
export interface UntitledItem {
  id: string;
  type: string;
  creators: string[];
  year: number | null;
  container: string;
  identifiers: Identifier[];
  files: string[];
  added: string;
  batch_id: string | null;
}
export interface UntitledPage { total: number; limit: number; offset: number; items: UntitledItem[] }
export interface Suggestion { title: string; reason: string }
export interface Suggestions { id: string; suggestions: Suggestion[]; identifiers: Identifier[] }
export interface LookedUp { id: string; title: string; service: string; reason: string }

const enc = encodeURIComponent;

export const titlesApi = {
  untitled: (limit = 200, offset = 0) => api.get<UntitledPage>(`/library/untitled?limit=${limit}&offset=${offset}`),
  suggest: (id: string) => api.get<Suggestions>(`/library/items/${enc(id)}/title-suggestions`),
  lookUp: (id: string) => api.post<LookedUp>(`/library/items/${enc(id)}/title-lookup`),
  setTitle: (id: string, title: string) => detailApi.editFields(id, { title }),
};
