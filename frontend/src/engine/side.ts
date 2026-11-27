import type { CollectionRow, TagRow } from '../io/side';
import type { Scope } from './library';

export interface TreeEntry {
  id: string;
  name: string;
  depth: number;
  count: number;
  parentId: string | null;
}

export function flattenTree(rows: CollectionRow[]): TreeEntry[] {
  const children = new Map<string | null, CollectionRow[]>();
  const known = new Set(rows.map((r) => r.id));
  for (const r of rows) {
    const parent = r.parent_id && known.has(r.parent_id) ? r.parent_id : null;
    const list = children.get(parent) ?? [];
    list.push(r);
    children.set(parent, list);
  }
  for (const list of children.values()) {
    list.sort((a, b) => a.position - b.position || a.name.localeCompare(b.name, undefined, { sensitivity: 'base' }));
  }
  const out: TreeEntry[] = [];
  const seen = new Set<string>();
  const walk = (parent: string | null, depth: number): void => {
    for (const r of children.get(parent) ?? []) {
      if (seen.has(r.id)) continue;
      seen.add(r.id);
      out.push({ id: r.id, name: r.name, depth, count: r.item_count, parentId: parent });
      walk(r.id, depth + 1);
    }
  };
  walk(null, 0);
  return out;
}

export function sortTags(rows: TagRow[]): TagRow[] {
  return [...rows].sort((a, b) => a.name.localeCompare(b.name, undefined, { sensitivity: 'base' }));
}

export function scopeKey(scope: Pick<Scope, 'kind' | 'id'>): string {
  return `${scope.kind}:${scope.id}`;
}

export function formatCount(n: number | null): string {
  if (n === null || n < 0) return '';
  if (n < 10000) return String(n);
  return `${Math.floor(n / 1000)}k`;
}

export function cleanName(raw: string): string {
  return raw.replace(/\s+/g, ' ').trim();
}
