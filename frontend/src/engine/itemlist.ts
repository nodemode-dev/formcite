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
    void this.load(0, true);
  }

  ensure(first: number, last: number): void {
    if (!this.ready) return;
    const lo = Math.floor(Math.max(0, first) / PAGE);
    const hi = Math.floor(Math.max(0, Math.min(last, this.total - 1)) / PAGE);
    for (let p = lo; p <= hi; p++) {
      if (!this.cache.has(p * PAGE) && !this.pending.has(p)) void this.load(p, false);
    }
  }

  private async load(page: number, fresh: boolean): Promise<void> {
    const gen = this.generation;
    const ctl = new AbortController();
    this.pending.set(page, ctl);
    if (fresh) this.sink.busy(true);
    try {
      const res = await fetchRows({ scope: this.lib.scope, q: this.lib.query, sort: this.lib.sort, offset: page * PAGE, limit: PAGE }, ctl.signal);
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
      if (this.pending.get(page) === ctl) this.pending.delete(page);
      if (fresh && gen === this.generation) this.sink.busy(false);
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
