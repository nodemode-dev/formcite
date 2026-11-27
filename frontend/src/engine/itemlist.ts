import type { Library } from './library';
import { fetchRow, fetchRows, type Row } from '../io/itemlist';

export const PAGE = 200;

export interface ListSink {
  reset(total: number): void;
  rows(from: number, to: number): void;
  row(index: number): void;
  error(message: string): void;
  busy(on: boolean): void;
}

export class ItemListModel {
  total = 0;
  private cache = new Map<number, Row>();
  private index = new Map<string, number>();
  private pending = new Map<number, AbortController>();
  private generation = 0;
  private ready = false;

  constructor(private lib: Library, private sink: ListSink) {}

  at(i: number): Row | undefined { return this.cache.get(i); }
  indexOf(id: string): number { return this.index.get(id) ?? -1; }
  get loaded(): boolean { return this.ready; }

  reload(): void {
    this.generation++;
    for (const c of this.pending.values()) c.abort();
    this.pending.clear();
    this.spans.clear();
    void this.load(0, PAGE, true);
  }

  ensure(first: number, last: number): void {
    if (!this.ready) return;
    const lo = Math.max(0, first);
    const hi = Math.min(last, this.total - 1);
    let i = lo;
    while (i <= hi) {
      if (this.cache.has(i) || this.covered(i)) { i++; continue; }
      let j = i;
      while (j <= hi && j - i < PAGE && !this.cache.has(j) && !this.covered(j)) j++;
      void this.load(i, j - i, false);
      i = j;
    }
  }

  private covered(i: number): boolean {
    for (const [o, [, n]] of this.spans) if (i >= o && i < o + n) return true;
    return false;
  }

  private spans = new Map<number, [AbortController, number]>();

  private async load(offset: number, limit: number, fresh: boolean): Promise<void> {
    const gen = this.generation;
    const ctl = new AbortController();
    this.pending.set(offset, ctl);
    this.spans.set(offset, [ctl, limit]);
    if (fresh) this.sink.busy(true);
    try {
      const res = await fetchRows({ scope: this.lib.scope, q: this.lib.query, sort: this.lib.sort, offset, limit }, ctl.signal);
      if (gen !== this.generation) return;
      if (fresh) { this.cache.clear(); this.index.clear(); }
      res.rows.forEach((r, k) => { this.cache.set(res.offset + k, r); this.index.set(r.id, res.offset + k); });
      if (fresh || res.total !== this.total) {
        this.total = res.total;
        this.ready = true;
        this.lib.setCounts({ shown: res.total, total: res.total });
        this.sink.reset(res.total);
      }
      this.sink.rows(res.offset, res.offset + res.rows.length);
    } catch (e) {
      if (gen === this.generation && !ctl.signal.aborted) this.sink.error(e instanceof Error ? e.message : String(e));
    } finally {
      if (this.pending.get(offset) === ctl) { this.pending.delete(offset); this.spans.delete(offset); }
      if (fresh && gen === this.generation) this.sink.busy(false);
    }
  }

  remove(ids: string[]): void {
    if (!this.ready) return;
    const gone = new Set<number>();
    let unknown = 0;
    for (const id of ids) { const i = this.indexOf(id); if (i >= 0) gone.add(i); else unknown++; }
    if (unknown) { this.reload(); return; }
    if (!gone.size) return;
    const order = Array.from(gone).sort((a, b) => a - b);
    const next = new Map<number, Row>();
    for (const [i, r] of this.cache) {
      if (gone.has(i)) continue;
      let lo = 0, hi = order.length;
      while (lo < hi) { const m = (lo + hi) >> 1; if (order[m] < i) lo = m + 1; else hi = m; }
      next.set(i - lo, r);
    }
    this.cache = next;
    this.index.clear();
    for (const [i, r] of this.cache) this.index.set(r.id, i);
    for (const c of this.pending.values()) c.abort();
    this.pending.clear();
    this.spans.clear();
    this.total =Math.max(0, this.total - gone.size);
    this.lib.setCounts({ shown: this.total, total: this.total });
    this.sink.reset(this.total);
  }

  private guess(r: Row): number {
    const { key, desc } = this.lib.sort;
    const val = (x: Row): string | number => key === 'added' ? x.added : key === 'updated' ? x.updated : key === 'year' ? Number(x.year) || 0 : String(x[key] ?? '').toLowerCase();
    const v = val(r);
    const keys = Array.from(this.cache.keys()).sort((a, b) => a - b);
    for (const i of keys) {
      const w = val(this.cache.get(i) as Row);
      const c = typeof v === 'number' ? v - (w as number) : String(v).localeCompare(String(w));
      if (desc ? c > 0 : c < 0) return i;
    }
    return keys.length ? keys[keys.length - 1] + 1 : 0;
  }

  async insert(ids: string[]): Promise<void> {
    if (!this.ready) return;
    const gen = this.generation;
    for (const id of ids) {
      if (this.indexOf(id) >= 0) continue;
      try {
        const r = await fetchRow(id);
        if (gen !== this.generation) return;
        const off = Math.max(0, this.guess(r) - 4);
        const res = await fetchRows({ scope: this.lib.scope, q: this.lib.query, sort: this.lib.sort, offset: off, limit: 9 });
        if (gen !== this.generation) return;
        if (res.total === this.total) continue;
        const k = res.rows.findIndex((x) => x.id === id);
        if (k < 0 || res.total !== this.total + 1) { this.reload(); return; }
        const at = off + k;
        const next = new Map<number, Row>();
        for (const [i, x] of this.cache) next.set(i >= at ? i + 1 : i, x);
        next.set(at, res.rows[k]);
        this.cache = next;
        this.index.clear();
        for (const [i, x] of this.cache) this.index.set(x.id, i);
        for (const c of this.pending.values()) c.abort();
        this.pending.clear();
        this.spans.clear();
        this.total = res.total;
        this.lib.setCounts({ shown: this.total, total: this.total });
        this.sink.reset(this.total);
      } catch (e) {
        if (gen === this.generation) this.sink.error(e instanceof Error ? e.message : String(e));
        return;
      }
    }
  }

  async refreshOne(id: string): Promise<void> {
    const i = this.indexOf(id);
    if (i < 0) return;
    const gen = this.generation;
    try {
      const r = await fetchRow(id);
      if (gen !== this.generation || this.cache.get(i)?.id !== id) return;
      this.cache.set(i, r);
      this.sink.row(i);
    } catch (e) {
      this.sink.error(e instanceof Error ? e.message : String(e));
    }
  }
}
