import { Emitter } from './events';

export const MAX_SUGGESTIONS = 5;

export interface TitleEvents { 'count': number }

export class TitleQueue {
  readonly events = new Emitter<TitleEvents>();
  private _count = -1;

  get count(): number { return Math.max(0, this._count); }
  get known(): boolean { return this._count >= 0; }

  setCount(next: number): number {
    const before = this._count;
    if (next === before) return 0;
    this._count = next;
    this.events.emit('count', next);
    return before < 0 ? 0 : next - before;
  }
}

export function checkTitle(text: string): string | null {
  return text.trim() ? null : 'Type a title or pick a suggestion first.';
}

export function knownLine(creators: string[], year: number | null, container: string, files: string[]): string {
  const who = creators.length ? (creators.length > 2 ? `${creators[0]} and ${creators.length - 1} others` : creators.join(' and ')) : 'No creator';
  return [who, year ? String(year) : 'no year', container, files[0] ?? ''].filter(Boolean).join(' · ');
}
