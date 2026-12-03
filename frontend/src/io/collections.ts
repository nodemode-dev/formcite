import { api } from './api';
import { sideApi, type CollectionRow } from './side';

export async function findCollection(key: string): Promise<CollectionRow> {
  const wanted = key.trim();
  const rows = await sideApi.collections();
  const byId = rows.find((c) => c.id === wanted);
  if (byId) return byId;
  const named = rows.filter((c) => c.name.toLowerCase() === wanted.toLowerCase());
  if (named.length === 1) return named[0];
  throw new Error(named.length ? `${named.length} collections are named ${wanted}; give the id` : `no collection ${wanted}`);
}

export const collectionsApi = {
  find: findCollection,
  create: (name: string, parentId: string | null) => sideApi.createCollection(name, parentId),
  addItems: (id: string, itemIds: string[]) =>
    api.post<CollectionRow>(`/library/collections/${encodeURIComponent(id)}/items`, { item_ids: itemIds }),
};
