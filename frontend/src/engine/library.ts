import { Emitter } from './events';

export type ScopeKind = 'all' | 'unfiled' | 'collection' | 'tag' | 'batch';
export interface Scope { kind: ScopeKind; id: string; label: string }

export type SortKey = 'title' | 'creator' | 'year' | 'type' | 'added' | 'updated';
export interface Sort { key: SortKey; desc: boolean }

export interface Counts { shown: number; total: number }

export type ViewId = 'library' | 'connections' | 'duplicates' | 'trash';

export interface LibraryEvents {
  'view': ViewId;
  'scope': Scope;
  'query': string;
  'sort': Sort;
  'selected': string | null;
  'item:changed': string;
  'items:added': string[];
  'items:removed': string[];
  'items:restored': string[];
  'collections:changed': null;
  'tags:changed': null;
  'library:switched': null;
  'library:stale': null;
  'counts': Counts;
}

export const ALL: Scope = { kind: 'all', id: '', label: 'All items' };

export class Library {
  readonly events = new Emitter<LibraryEvents>();
  private _scope: Scope = ALL;
  private _query = '';
  private _sort: Sort = { key: 'added', desc: true };
  private _selected: string | null = null;
  private _counts: Counts = { shown: 0, total: 0 };

  private _view: ViewId = 'library';

  get view(): ViewId { return this._view; }

  setView(next: ViewId): void {
    if (next === this._view) return;
    this._view = next;
    this.events.emit('view', next);
  }

  get scope(): Scope { return this._scope; }
  get query(): string { return this._query; }
  get sort(): Sort { return this._sort; }
  get selected(): string | null { return this._selected; }
  get counts(): Counts { return this._counts; }

  setScope(next: Scope): void {
    if (next.kind === this._scope.kind && next.id === this._scope.id && next.label === this._scope.label) return;
    this._scope = { ...next };
    this.events.emit('scope', this._scope);
  }

  setQuery(next: string): void {
    if (next === this._query) return;
    this._query = next;
    this.events.emit('query', next);
  }

  setSort(next: Sort): void {
    if (next.key === this._sort.key && next.desc === this._sort.desc) return;
    this._sort = { ...next };
    this.events.emit('sort', this._sort);
  }

  select(id: string | null): void {
    if (id === this._selected) return;
    this._selected = id;
    this.events.emit('selected', id);
  }

  setCounts(next: Counts): void {
    if (next.shown === this._counts.shown && next.total === this._counts.total) return;
    this._counts = { ...next };
    this.events.emit('counts', this._counts);
  }

  itemChanged(id: string): void { this.events.emit('item:changed', id); }
  itemsAdded(ids: string[]): void { if (ids.length) this.events.emit('items:added', ids); }
  itemsRestored(ids: string[]): void { if (ids.length) this.events.emit('items:restored', ids); }
  collectionsChanged(): void { this.events.emit('collections:changed', null); }
  tagsChanged(): void { this.events.emit('tags:changed', null); }

  stale(): void {
    this.events.emit('library:stale', null);
    this.collectionsChanged();
    this.tagsChanged();
    if (this._selected) this.itemChanged(this._selected);
  }

  librarySwitched(): void {
    this.select(null);
    this.setQuery('');
    this.setScope(ALL);
    this.events.emit('library:switched', null);
  }

  itemsRemoved(ids: string[]): void {
    if (!ids.length) return;
    if (this._selected && ids.includes(this._selected)) this.select(null);
    this.events.emit('items:removed', ids);
  }
}
