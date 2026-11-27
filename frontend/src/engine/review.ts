import type { DupMember } from '../io/review';

export type DupField = 'title' | 'first_creator' | 'year' | 'doi' | 'created_at';

export const DUP_FIELDS: { key: DupField; label: string }[] = [
  { key: 'title', label: 'Title' },
  { key: 'first_creator', label: 'Creator' },
  { key: 'year', label: 'Year' },
  { key: 'doi', label: 'DOI' },
  { key: 'created_at', label: 'Added' },
];

export function fieldText(m: DupMember, key: DupField): string {
  const v = m[key];
  if (key === 'created_at') return typeof v === 'number' && v > 0 ? new Date(v * (v < 1e12 ? 1000 : 1)).toISOString().slice(0, 10) : '';
  return v === null || v === undefined ? '' : String(v);
}

export function differing(members: DupMember[]): Set<DupField> {
  const out = new Set<DupField>();
  for (const f of DUP_FIELDS) {
    if (f.key === 'created_at') continue;
    const first = fieldText(members[0], f.key).trim().toLowerCase();
    if (members.some((m) => fieldText(m, f.key).trim().toLowerCase() !== first)) out.add(f.key);
  }
  return out;
}

export function groupKey(members: DupMember[]): string {
  return members.map((m) => m.id).sort().join('+');
}

export function defaultKeep(members: DupMember[]): string {
  let best = members[0];
  for (const m of members) if (m.created_at < best.created_at) best = m;
  return best.id;
}

export function plural(n: number, one: string, many: string): string {
  return n === 1 ? `1 ${one}` : `${n} ${many}`;
}
