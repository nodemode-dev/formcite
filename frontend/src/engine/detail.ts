import { detailApi, type CslName, type ItemDetail, type Note } from '../io/detail';
import type { Library } from './library';

export type FieldKind = 'line' | 'block' | 'type';

export interface FieldSpec { key: string; label: string; kind: FieldKind; sendKey: string }

export const FIELDS: FieldSpec[] = [
  { key: 'type', label: 'Type', kind: 'type', sendKey: 'type' },
  { key: 'title', label: 'Title', kind: 'line', sendKey: 'title' },
  { key: 'issued', label: 'Date', kind: 'line', sendKey: 'issued' },
  { key: 'container-title', label: 'Container', kind: 'line', sendKey: 'container-title' },
  { key: 'volume', label: 'Volume', kind: 'line', sendKey: 'volume' },
  { key: 'issue', label: 'Issue', kind: 'line', sendKey: 'issue' },
  { key: 'page', label: 'Pages', kind: 'line', sendKey: 'page' },
  { key: 'DOI', label: 'DOI', kind: 'line', sendKey: 'DOI' },
  { key: 'URL', label: 'URL', kind: 'line', sendKey: 'URL' },
  { key: 'abstract', label: 'Abstract', kind: 'block', sendKey: 'abstract' },
];

export const TYPES = [
  'article-journal', 'article-magazine', 'article-newspaper', 'book', 'chapter', 'paper-conference',
  'report', 'thesis', 'webpage', 'dataset', 'software', 'manuscript', 'article', 'document',
];

export const ROLES = [
  'author', 'editor', 'translator', 'container-author', 'collection-editor', 'composer', 'director',
  'editorial-director', 'illustrator', 'interviewer', 'original-author', 'recipient', 'reviewed-author',
  'chair', 'compiler', 'contributor', 'curator', 'executive-producer', 'guest', 'host', 'narrator',
  'organizer', 'performer', 'producer', 'script-writer', 'series-creator',
];

export interface Creator { key: string; role: string; family: string; given: string; literal: string; single: boolean }

let creatorSeq = 0;
export function newCreator(role = 'author'): Creator {
  return { key: `c${++creatorSeq}`, role, family: '', given: '', literal: '', single: false };
}

export function creatorBlank(c: Creator): boolean {
  return c.single ? !c.literal.trim() : !c.family.trim() && !c.given.trim();
}

function sameCreator(a: Creator, b: Creator): boolean {
  return a.role === b.role && a.single === b.single && a.family === b.family && a.given === b.given && a.literal === b.literal;
}

function readCreators(item: ItemDetail): Creator[] {
  const out: Creator[] = [];
  const csl = item.csl ?? {};
  for (const role of ROLES) {
    const list = csl[role];
    if (!Array.isArray(list)) continue;
    for (const n of list as CslName[]) {
      const literal = n.literal ?? '';
      out.push({ ...newCreator(role), family: n.family ?? '', given: n.given ?? '', literal, single: !!literal && !n.family && !n.given });
    }
  }
  return out;
}

function creatorFields(next: Creator[], before: Creator[]): Record<string, unknown> {
  const fields: Record<string, unknown> = {};
  for (const c of before) fields[c.role] = '';
  for (const c of next) {
    if (creatorBlank(c)) continue;
    const name: CslName = c.single ? { literal: c.literal.trim() } : {};
    if (!c.single) {
      if (c.family.trim()) name.family = c.family.trim();
      if (c.given.trim()) name.given = c.given.trim();
    }
    const list = Array.isArray(fields[c.role]) ? (fields[c.role] as CslName[]) : [];
    list.push(name);
    fields[c.role] = list;
  }
  return fields;
}

function nameText(n: CslName): string {
  if (n.literal) return n.literal;
  return [n.family, n.given].filter(Boolean).join(', ');
}

function dateText(v: unknown): string {
  if (!v || typeof v !== 'object') return typeof v === 'string' ? v : '';
  const d = v as { 'date-parts'?: unknown[][]; raw?: string; literal?: string };
  const parts = d['date-parts']?.[0];
  if (Array.isArray(parts) && parts.length) return parts.map((p) => String(p).padStart(2, '0')).join('-');
  return d.raw ?? d.literal ?? '';
}

export function fieldText(item: ItemDetail, key: string): string {
  const csl = item.csl ?? {};
  if (key === 'type') return String(csl.type ?? item.type ?? '');
  const v = csl[key];
  if (key === 'author') return Array.isArray(v) ? (v as CslName[]).map(nameText).join('; ') : '';
  if (key === 'issued') return dateText(v);
  if (v === undefined || v === null) return '';
  return String(v);
}

export function sizeText(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export type DetailState = 'empty' | 'loading' | 'ready' | 'error';

export interface DetailListener {
  state(state: DetailState, message: string): void;
  item(item: ItemDetail): void;
}

export class DetailModel {
  private seq = 0;
  private abort: AbortController | null = null;
  current: ItemDetail | null = null;
  creators: Creator[] = [];

  constructor(private readonly library: Library, private readonly out: DetailListener) {
    library.events.on('selected', (id) => { void this.load(id); });
    library.events.on('item:changed', (id) => { if (id === this.current?.id) void this.load(id, true); });
    library.events.on('library:switched', () => { void this.load(null); });
  }

  async load(id: string | null, quiet = false): Promise<void> {
    const mine = ++this.seq;
    this.abort?.abort();
    this.abort = null;
    if (!id) { this.current = null; this.out.state('empty', ''); return; }
    const ctl = new AbortController();
    this.abort = ctl;
    if (!quiet) this.out.state('loading', '');
    try {
      const item = await detailApi.item(id, ctl.signal);
      if (mine !== this.seq) return;
      this.creators = this.reconcile(item);
      this.current = item;
      this.out.item(item);
      this.out.state('ready', '');
    } catch (err) {
      if (mine !== this.seq || ctl.signal.aborted) return;
      this.out.state('error', err instanceof Error ? err.message : String(err));
    }
  }

  async save(spec: FieldSpec, text: string): Promise<boolean> {
    const item = this.current;
    if (!item) return false;
    const value = text.trim();
    if (value === fieldText(item, spec.key)) return false;
    if (spec.key === 'title' && !value) throw new Error('A title is required.');
    const next = await detailApi.editField(item.id, spec.sendKey, value);
    if (this.current?.id === item.id) this.current = next;
    this.library.itemChanged(item.id);
    return true;
  }

  private reconcile(item: ItemDetail): Creator[] {
    const fresh = readCreators(item);
    if (item.id !== this.current?.id) return fresh;
    const pool = [...this.creators];
    const matched = fresh.map((c) => {
      const i = pool.findIndex((p) => sameCreator(p, c));
      return i < 0 ? c : { ...c, key: pool.splice(i, 1)[0].key };
    });
    if (pool.length || matched.some((c) => !this.creators.some((p) => p.key === c.key))) return matched;
    return this.creators.map((p) => matched.find((c) => c.key === p.key) ?? p);
  }

  async saveCreators(next: Creator[]): Promise<Creator[]> {
    const item = this.current;
    if (!item) return [];
    const kept = next.filter((c) => !creatorBlank(c)).map((c) => ({ ...c }));
    const same = kept.length === this.creators.length && kept.every((c, i) => c.key === this.creators[i].key && sameCreator(c, this.creators[i]));
    if (same) return this.creators;
    const updated = await detailApi.editFields(item.id, creatorFields(kept, this.creators));
    if (this.current?.id === item.id) { this.current = updated; this.creators = kept; }
    this.library.itemChanged(item.id);
    return kept;
  }

  async addTag(name: string): Promise<string[]> {
    const item = this.current;
    const clean = name.trim();
    if (!item || !clean) return item?.tags ?? [];
    const out = await detailApi.addTags(item.id, [clean]);
    item.tags = out.tags;
    this.library.tagsChanged();
    this.library.itemChanged(item.id);
    return out.tags;
  }

  async removeTag(name: string): Promise<string[]> {
    const item = this.current;
    if (!item) return [];
    const out = await detailApi.removeTags(item.id, [name]);
    item.tags = out.tags;
    this.library.tagsChanged();
    this.library.itemChanged(item.id);
    return out.tags;
  }

  async trash(): Promise<void> {
    const item = this.current;
    if (!item) return;
    await detailApi.trash(item.id);
    this.library.itemsRemoved([item.id]);
  }

  open(attachmentId: string) { return detailApi.openAttachment(attachmentId); }

  async addNote(body: string): Promise<Note[]> {
    const item = this.current;
    const clean = body.trim();
    if (!item || !clean) return item?.notes ?? [];
    const note = await detailApi.noteAdd(item.id, clean);
    item.notes = [...(item.notes ?? []), note];
    return item.notes;
  }

  async editNote(noteId: string, body: string): Promise<Note[]> {
    const item = this.current;
    if (!item) return [];
    const clean = body.trim();
    if (!clean) throw new Error('A note cannot be empty; delete it instead.');
    const note = await detailApi.noteEdit(noteId, clean);
    item.notes = (item.notes ?? []).map((n) => (n.id === noteId ? note : n));
    return item.notes;
  }

  async deleteNote(noteId: string): Promise<Note[]> {
    const item = this.current;
    if (!item) return [];
    await detailApi.noteDelete(noteId);
    item.notes = (item.notes ?? []).filter((n) => n.id !== noteId);
    return item.notes;
  }
}
