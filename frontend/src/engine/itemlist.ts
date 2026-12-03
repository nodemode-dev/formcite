import type { Library } from './library';
import { fetchPosition, fetchRow, fetchRows, isUnknown, type PositionAnswer, type Row, type RowPosition, type RowQuery } from '../io/itemlist';

export const PAGE = 200;
const INSERT_MAX = 12;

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

  constructor(private lib: Library, private sink: ListSink) {
    lib.events.on('library:stale', () => this.refresh());
  }

  at(i: number): Row | undefined { return this.cache.get(i); }
  indexOf(id: string): number { return this.index.get(id) ?? -1; }
  get loaded(): boolean { return this.ready; }

  reload(from = 0): void {
    this.generation++;
    this.settled = false;
    for (const c of this.pending.values()) c.abort();
    this.pending.clear();
    this.spans.clear();
    void this.load(Math.max(0, from), PAGE, true);
  }

  private near = 0;

  refresh(): void {
    if (this.ready) this.reload(this.near);
  }

  private settled = false;

  private asked = '';

  private trim(): void {
    for (const i of Array.from(this.cache.keys())) {
      if (i < this.total) continue;
      const r = this.cache.get(i);
      this.cache.delete(i);
      if (r && this.index.get(r.id) === i) this.index.delete(r.id);
    }
  }

  ensure(first: number, last: number): void {
    this.near = Math.max(0, Math.floor(first));
    if (!this.ready || !this.settled) return;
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
    const where = this.where();
    const key = JSON.stringify(where);
    if (fresh) this.asked = key;
    this.pending.set(offset, ctl);
    this.spans.set(offset, [ctl, limit]);
    if (fresh) this.sink.busy(true);
    try {
      const res = await fetchRows({ ...where, offset, limit }, ctl.signal);
      if (gen !== this.generation || key !== this.asked || key !== JSON.stringify(this.where())) return;
      if (fresh) { this.cache.clear(); this.index.clear(); this.settled = true; }
      res.rows.forEach((r, k) => { if (res.offset + k < res.total) { this.cache.set(res.offset + k, r); this.index.set(r.id, res.offset + k); } });
      if (fresh || res.total !== this.total) {
        this.total = res.total;
        this.ready = true;
        this.trim();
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

  private where(): Omit<RowQuery, 'offset' | 'limit'> {
    return { scope: this.lib.scope, q: this.lib.query, sort: this.lib.sort };
  }

  private commit(next: Map<number, Row>, total: number): void {
    this.cache = next;
    this.index.clear();
    for (const [i, r] of this.cache) this.index.set(r.id, i);
    for (const c of this.pending.values()) c.abort();
    this.pending.clear();
    this.spans.clear();
    this.total = Math.max(0, total);
    this.trim();
    this.lib.setCounts({ shown: this.total, total: this.total });
    this.sink.reset(this.total);
  }

  private queue: Promise<void> = Promise.resolve();

  remove(ids: string[]): Promise<void> {
    this.queue = this.queue.then(() => this.removeNow(ids));
    return this.queue;
  }

  insert(ids: string[]): Promise<void> {
    this.queue = this.queue.then(() => this.insertNow(ids));
    return this.queue;
  }

  private async removeNow(ids: string[]): Promise<void> {
    if (!this.ready) return;
    if (!this.settled) { this.refresh(); return; }
    const gen = this.generation;
    const gone = new Set<number>();
    const unseen: string[] = [];
    for (const id of new Set(ids)) { const i = this.indexOf(id); if (i >= 0) gone.add(i); else unseen.push(id); }
    if (unseen.length) {
      let answers: PositionAnswer[];
      try { answers = await Promise.all(unseen.map((id) => fetchPosition(id, this.where(), true))); } catch (e) {
        if (gen === this.generation) this.sink.error(e instanceof Error ? e.message : String(e));
        return;
      }
      if (gen !== this.generation) return;
      for (const a of answers) {
        if (a === null || a === 'unknown') { this.reload(); return; }
        if (a.index >= 0) gone.add(a.index);
      }
      const after = (answers[0] as RowPosition).total;
      if (after !== this.total - gone.size) { this.reload(); return; }
    }
    if (!gone.size) return;
    const order = Array.from(gone).sort((a, b) => a - b);
    const next = new Map<number, Row>();
    for (const [i, r] of this.cache) {
      if (gone.has(i)) continue;
      let lo = 0, hi = order.length;
      while (lo < hi) { const m = (lo + hi) >> 1; if (order[m] < i) lo = m + 1; else hi = m; }
      next.set(i - lo, r);
    }
    this.commit(next, this.total - gone.size);
  }

  private async insertNow(ids: string[]): Promise<void> {
    if (!this.ready) return;
    if (!this.settled) { this.refresh(); return; }
    const gen = this.generation;
    const fresh = Array.from(new Set(ids)).filter((id) => this.indexOf(id) < 0);
    if (!fresh.length) return;
    if (fresh.length > INSERT_MAX || this.total === 0) { this.refresh(); return; }
    let answers: PositionAnswer[];
    try { answers = await Promise.all(fresh.map((id) => fetchPosition(id, this.where()))); } catch (e) {
      if (gen === this.generation) this.sink.error(e instanceof Error ? e.message : String(e));
      return;
    }
    if (gen !== this.generation) return;
    const placed: { at: number; id: string; row?: Row }[] = [];
    let total = this.total;
    for (let k = 0; k < fresh.length; k++) {
      const a = answers[k];
      if (a === 'unknown') continue;
      if (a === null) { this.reload(); return; }
      if (a.index >= 0) { placed.push({ at: a.index, id: fresh[k] }); total = a.total; }
    }
    if (!placed.length) return;
    if (total !== this.total + placed.length) { this.reload(); return; }
    let rows: Row[];
    try { rows = await Promise.all(placed.map((p) => fetchRow(p.id))); } catch (e) {
      if (gen !== this.generation) return;
      if (isUnknown(e)) { this.reload(); return; }
      this.sink.error(e instanceof Error ? e.message : String(e));
      return;
    }
    if (gen !== this.generation) return;
    placed.forEach((p, k) => { p.row = rows[k]; });
    placed.sort((a, b) => a.at - b.at);
    const ats = placed.map((p) => p.at);
    const next = new Map<number, Row>();
    let c = 0;
    for (const i of Array.from(this.cache.keys()).sort((a, b) => a - b)) {
      while (c < ats.length && ats[c] <= i + c) c++;
      next.set(i + c, this.cache.get(i) as Row);
    }
    for (const p of placed) next.set(p.at, p.row as Row);
    this.commit(next, total);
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
