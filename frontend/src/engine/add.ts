import * as io from '../io/add';
import type { Library, Scope } from './library';

export type Outcome = { ok: true; text: string; ids: string[] } | { ok: false; text: string };

const IMPORT_EXT = new Map<string, string>();

export function errorText(err: unknown): string {
  return err instanceof Error ? err.message : String(err);
}

function titleOf(rec: Record<string, unknown>): string {
  const t = rec.title;
  return typeof t === 'string' && t ? t : 'Untitled';
}

export function scopeForExport(scope: Scope): io.ExportScope | null {
  if (scope.kind === 'all') return {};
  if (scope.kind === 'collection') return { collection: scope.id };
  if (scope.kind === 'tag') return { tag: scope.label || scope.id };
  return null;
}

export class Adding {
  formats: io.FormatInfo[] = [];
  keywordsAsTags = false;

  constructor(private readonly library: Library) {}

  async loadFormats(): Promise<io.FormatInfo[]> {
    this.formats = (await io.listFormats()).filter((f) => f.available);
    IMPORT_EXT.clear();
    for (const f of this.formats) for (const e of f.extensions) IMPORT_EXT.set(e.replace(/^\./, '').toLowerCase(), f.name);
    return this.formats;
  }

  formatForName(fileName: string): string | null {
    const ext = fileName.split('.').pop()?.toLowerCase() ?? '';
    return IMPORT_EXT.get(ext) ?? null;
  }

  async preview(text: string): Promise<Outcome> {
    try {
      const p = await io.lookupPreview(text.trim());
      const dup = p.duplicates[0];
      const head = `${p.source.kind} ${p.source.value}: ${titleOf(p.record)}`;
      return { ok: true, ids: [], text: dup ? `${head}. Already in the library as ${dup.id}.` : head };
    } catch (err) {
      return { ok: false, text: errorText(err) };
    }
  }

  async add(text: string): Promise<Outcome> {
    try {
      const r = await io.addFromIdentifier(text.trim());
      if (!r.added) return { ok: true, ids: [], text: `Already in the library as ${r.duplicate_of}; nothing was added.` };
      this.library.itemsAdded([r.item.id]);
      return { ok: true, ids: [r.item.id], text: `Added: ${r.item.title || r.item.id}.` };
    } catch (err) {
      return { ok: false, text: errorText(err) };
    }
  }

  async importText(text: string, format: string | null): Promise<Outcome> {
    try {
      const r = await io.importText(text, format, this.keywordsAsTags);
      this.library.itemsAdded(r.added);
      if (r.items_tagged) this.library.tagsChanged();
      const parts = [`Imported ${r.added.length} as ${r.format}`];
      if (r.keywords_as_tags) parts.push(`${(r.tags_created ?? 0) + (r.tags_reused ?? 0)} tags added`);
      if (r.skipped.length) parts.push(`${r.skipped.length} already in the library`);
      if (r.failed.length) parts.push(`${r.failed.length} failed: ${r.failed[0].error}`);
      return { ok: true, ids: r.added, text: parts.join(', ') + '.' };
    } catch (err) {
      return { ok: false, text: errorText(err) };
    }
  }

  async exportScope(format: string): Promise<{ ok: true; text: string; body: string; name: string } | { ok: false; text: string }> {
    const scope = scopeForExport(this.library.scope);
    if (!scope) return { ok: false, text: 'This scope cannot be exported; choose All items, a collection or a tag.' };
    try {
      const body = await io.exportText(format, scope);
      const ext = this.formats.find((f) => f.name === format)?.extensions[0]?.replace(/^\./, '') ?? 'txt';
      return { ok: true, body, name: `formcite.${ext}`, text: `Exported ${this.library.scope.label} as ${format}.` };
    } catch (err) {
      return { ok: false, text: errorText(err) };
    }
  }

  async identify(source: string | File): Promise<Outcome> {
    try {
      const r = typeof source === 'string' ? await io.identifyPath(source) : await io.identifyUpload(source);
      if (r.added && r.item) this.library.itemsAdded([r.item.id]);
      else if (r.duplicate_of) this.library.itemChanged(r.duplicate_of);
      if (!r.found) return { ok: false, text: r.message };
      return { ok: true, ids: r.added && r.item ? [r.item.id] : [], text: r.message };
    } catch (err) {
      return { ok: false, text: errorText(err) };
    }
  }
}
