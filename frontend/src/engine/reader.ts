import { Emitter } from './events';
import { readerApi } from '../io/reader';

export type ReaderPhase = 'idle' | 'resolving' | 'fetching' | 'loading' | 'ready' | 'error';
export type SideTab = 'thumbs' | 'outline';

export interface ReaderDoc { itemId: string; attachmentId: string; title: string; name: string }

export interface ReaderState {
  phase: ReaderPhase;
  itemId: string | null;
  doc: ReaderDoc | null;
  progress: number | null;
  message: string;
}

export interface ReaderPrefs { side: boolean; tab: SideTab; darkPage: boolean }

export interface ReaderEvents {
  'state': ReaderState;
  'show': ReaderDoc;
  'close': null;
  'prefs': ReaderPrefs;
}

export interface Spot { page: number; scale: string }

const SPOTS_KEY = 'formcite.reader.spots';
const PREFS_KEY = 'formcite.reader.prefs';
const SPOTS_KEPT = 300;
const DEFAULT_PREFS: ReaderPrefs = { side: true, tab: 'thumbs', darkPage: false };

function readJson<T>(key: string): T | null {
  try { return JSON.parse(localStorage.getItem(key) || 'null') as T | null; } catch { return null; }
}

function writeJson(key: string, value: unknown): void {
  try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) { console.error('[reader] save failed:', e); }
}

const errText = (e: unknown): string => (e instanceof Error ? e.message : String(e));

export class ReaderModel {
  readonly events = new Emitter<ReaderEvents>();
  private _state: ReaderState = { phase: 'idle', itemId: null, doc: null, progress: null, message: '' };
  private _prefs: ReaderPrefs = { ...DEFAULT_PREFS, ...(readJson<Partial<ReaderPrefs>>(PREFS_KEY) ?? {}) };
  private ask = 0;

  get state(): Readonly<ReaderState> { return this._state; }
  get prefs(): Readonly<ReaderPrefs> { return this._prefs; }

  setPrefs(next: Partial<ReaderPrefs>): void {
    const merged = { ...this._prefs, ...next };
    if (merged.side === this._prefs.side && merged.tab === this._prefs.tab && merged.darkPage === this._prefs.darkPage) return;
    this._prefs = merged;
    writeJson(PREFS_KEY, merged);
    this.events.emit('prefs', merged);
  }

  private set(next: Partial<ReaderState>): void {
    this._state = { ...this._state, ...next };
    this.events.emit('state', this._state);
  }

  async open(itemId: string): Promise<void> {
    const ask = ++this.ask;
    const same = this._state.doc?.itemId === itemId && (this._state.phase === 'ready' || this._state.phase === 'loading');
    if (same && this._state.doc) { this.events.emit('show', this._state.doc); return; }
    this.set({ phase: 'resolving', itemId, progress: null, message: '' });
    try {
      const item = await readerApi.item(itemId);
      if (ask !== this.ask) return;
      const title = String(item.csl.title ?? '').trim() || 'Untitled';
      let pdf = item.attachments.find((a) => a.mime === 'application/pdf' || /\.pdf$/i.test(a.name)) ?? null;
      if (!pdf) {
        const full = await readerApi.fulltext(itemId);
        if (ask !== this.ask) return;
        if (!full.can_fetch_pdf) throw new Error('This item has no PDF attached, and FormCite knows no open-access copy to get.');
        this.set({ phase: 'fetching', message: 'Getting the PDF from arXiv' });
        const got = await readerApi.fetchPdf(itemId);
        if (ask !== this.ask) return;
        pdf = got.attachment;
      }
      const doc: ReaderDoc = { itemId, attachmentId: pdf.id, title, name: pdf.name || `${title}.pdf` };
      this.set({ phase: 'loading', doc, progress: 0, message: 'Opening the paper' });
      this.events.emit('show', doc);
    } catch (e) {
      if (ask !== this.ask) return;
      this.set({ phase: 'error', message: errText(e) });
    }
  }

  progress(attachmentId: string, fraction: number | null): void {
    if (this._state.doc?.attachmentId !== attachmentId || this._state.phase !== 'loading') return;
    const p = fraction === null ? null : Math.max(0, Math.min(1, fraction));
    if (p === this._state.progress) return;
    this.set({ progress: p });
  }

  loaded(attachmentId: string): void {
    if (this._state.doc?.attachmentId !== attachmentId) return;
    this.set({ phase: 'ready', progress: 1, message: '' });
  }

  failed(attachmentId: string, error: unknown): void {
    if (this._state.doc?.attachmentId !== attachmentId) return;
    this.set({ phase: 'error', message: `The PDF could not be opened: ${errText(error)}` });
  }

  close(): void {
    if (this._state.phase === 'resolving' || this._state.phase === 'fetching' || this._state.phase === 'error') {
      this.ask++;
      this.set({ phase: 'idle', itemId: null, doc: null, progress: null, message: '' });
    }
    this.events.emit('close', null);
  }

  spot(attachmentId: string): Spot | null {
    const all = readJson<Record<string, Spot>>(SPOTS_KEY);
    const found = all?.[attachmentId];
    return found && Number.isInteger(found.page) && found.page > 0 ? found : null;
  }

  remember(attachmentId: string, spot: Spot): void {
    const all = readJson<Record<string, Spot>>(SPOTS_KEY) ?? {};
    const was = all[attachmentId];
    if (was && was.page === spot.page && was.scale === spot.scale) return;
    delete all[attachmentId];
    all[attachmentId] = spot;
    const keys = Object.keys(all);
    for (const k of keys.slice(0, Math.max(0, keys.length - SPOTS_KEPT))) delete all[k];
    writeJson(SPOTS_KEY, all);
  }
}

export const reader = new ReaderModel();
