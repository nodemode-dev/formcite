import { api } from './api';

export interface TrashedItem {
  id: string;
  title: string;
  year: number | null;
  first_creator: string;
  type: string;
  trashed_at: number | null;
}

export interface TrashPage { items: TrashedItem[]; total: number }

export interface DupMember {
  id: string;
  title: string;
  year: number | null;
  first_creator: string;
  doi: string;
  created_at: number;
}

export interface DupGroups { groups: DupMember[][]; count: number }

export interface MergeResult { kept: string; trashed: string[] }

export const loadTrash = (): Promise<TrashPage> =>
  api.get<TrashPage>('/library/items?trashed=true&sort=updated&desc=true&limit=500');

export const restoreItem = (id: string): Promise<unknown> => api.post(`/library/items/${encodeURIComponent(id)}/restore`);

export const purgeItem = (id: string): Promise<unknown> => api.del(`/library/items/${encodeURIComponent(id)}`);

export const emptyTrash = (): Promise<unknown> => api.del('/library/trash');

export const loadDuplicates = (): Promise<DupGroups> => api.get<DupGroups>('/library/duplicates');

export const mergeGroup = (keep: string, others: string[]): Promise<MergeResult> =>
  api.post<MergeResult>('/library/duplicates/merge', { keep, others });
