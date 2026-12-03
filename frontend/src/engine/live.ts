import { ALL, type Library } from './library';
import { readFeed, type Change, type FeedMessage } from '../io/changes';
import { loadWindowKey } from '../io/window-key';

const SETTLE_MS = 120;
const MAX_WAIT_MS = 600;
const RETRY_MS = [250, 1000, 2000, 5000, 10000];
const EDITS_MAX = 40;
const MARK_MS = 6000;

const marks = new Map<string, number>();

export function agentAdded(id: string): boolean {
  const until = marks.get(id);
  if (until === undefined) return false;
  if (until > Date.now()) return true;
  marks.delete(id);
  return false;
}

export class LiveFeed {
  private seq: number | null = null;
  private lib = '';
  private pending: Change[] = [];
  private settle: ReturnType<typeof setTimeout> | undefined;
  private first = 0;
  private stop = new AbortController();

  constructor(private readonly library: Library) {}

  start(): void {
    void this.run();
  }

  close(): void {
    this.stop.abort();
  }

  private async run(): Promise<void> {
    if (!(await loadWindowKey())) return;
    let failures = 0;
    while (!this.stop.signal.aborted) {
      try {
        await readFeed(this.seq, this.lib, (m) => this.take(m), this.stop.signal);
        failures = 0;
      } catch {
        if (this.stop.signal.aborted) return;
        await new Promise((r) => setTimeout(r, RETRY_MS[Math.min(failures, RETRY_MS.length - 1)]));
        failures++;
      }
    }
  }

  private take(m: FeedMessage): void {
    if (m.t === 'switch') return;
    if (m.t === 'hello') {
      const known = this.lib !== '';
      this.lib = m.lib;
      this.seq = m.seq;
      if (known && m.switched) { this.drop(); this.library.librarySwitched(); }
      else if (m.stale || !known) { this.drop(); this.library.stale(); }
      return;
    }
    this.seq = m.seq;
    if (m.t === 'stale') { this.drop(); this.library.stale(); return; }
    if (!m.ch.length) return;
    this.pending.push(...m.ch);
    const now = Date.now();
    if (!this.first) this.first = now;
    clearTimeout(this.settle);
    this.settle = setTimeout(() => this.flush(), now - this.first >= MAX_WAIT_MS ? 0 : SETTLE_MS);
  }

  private drop(): void {
    clearTimeout(this.settle);
    this.pending = [];
    this.first = 0;
  }

  private flush(): void {
    const batch = this.pending;
    this.drop();
    const lib = this.library;
    const scope = lib.scope;
    const added = new Set<string>();
    const removed = new Set<string>();
    const restored = new Set<string>();
    const edited = new Set<string>();
    let collections = false;
    let tags = false;
    let lost = false;
    const into = (on: boolean, id: string): void => {
      if (on) { added.add(id); removed.delete(id); } else { removed.add(id); added.delete(id); }
    };
    for (const [, kind, item, ref, origin] of batch) {
      const id = item ?? '';
      switch (kind) {
        case 'item.add':
          into(true, id);
          if (origin !== 'window') marks.set(id, Date.now() + MARK_MS);
          break;
        case 'item.trash':
        case 'item.delete':
          into(false, id);
          restored.delete(id);
          collections = tags = true;
          break;
        case 'item.restore':
          restored.add(id);
          removed.delete(id);
          collections = tags = true;
          break;
        case 'tag.add':
        case 'tag.remove':
          tags = true;
          edited.add(id);
          if (scope.kind === 'tag' && scope.id === ref) into(kind === 'tag.add', id);
          break;
        case 'tag.edit':
          tags = true;
          break;
        case 'tag.delete':
          tags = true;
          if (scope.kind === 'tag' && scope.id === ref) lost = true;
          break;
        case 'collection.add':
        case 'collection.edit':
          collections = true;
          break;
        case 'collection.delete':
          collections = true;
          if (scope.kind === 'collection' && scope.id === ref) lost = true;
          break;
        case 'collection.file':
        case 'collection.unfile':
          collections = true;
          if (scope.kind === 'collection' && scope.id === ref) into(kind === 'collection.file', id);
          else if (scope.kind === 'unfiled') into(kind === 'collection.unfile', id);
          break;
        default:
          if (id) edited.add(id);
      }
    }
    if (lost) {
      lib.setScope(ALL);
      added.clear(); removed.clear(); restored.clear();
    }
    for (const id of [...added, ...removed, ...restored]) edited.delete(id);
    if (removed.size) lib.itemsRemoved([...removed]);
    if (restored.size) lib.itemsRestored([...restored]);
    if (added.size) lib.itemsAdded([...added]);
    if (edited.size > EDITS_MAX) lib.stale();
    else for (const id of edited) lib.itemChanged(id);
    if (collections) lib.collectionsChanged();
    if (tags) lib.tagsChanged();
  }
}
