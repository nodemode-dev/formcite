import type { Engine, Scope, SortKey } from '../engine';
import { ALL } from '../engine';
import { describeCommand, type ArgSpec } from '../engine/bridge';
import { chooseAccent, chooseTheme, prefs, setShellPref, setTitleFieldMode } from '../engine/preferences';
import { startBridge } from '../io/bridge';
import { fetchPosition } from '../io/itemlist';
import { sideApi } from '../io/side';
import { openPreferences } from './preferences';
import { ALL_THEMES, setLook } from './themes';
import { toast } from './toast';

const ID: Record<string, ArgSpec> = { id: { type: 'string', description: 'An item id; the selected item when left out.' } };
const NEED_ID: Record<string, ArgSpec> = { id: { type: 'string', required: true, description: 'An item id.' } };
const SORTS: readonly SortKey[] = ['title', 'creator', 'year', 'type', 'added', 'updated'];
const SECTIONS = ['general', 'appearance', 'network', 'libraries', 'menus', 'agents', 'providers'] as const;
const VIEWS: Record<string, string> = { library: 'Items', duplicates: 'Duplicates', trash: 'Trash', titles: 'Needs a title', connections: 'Connections', home: 'Home' };

const str = (v: unknown): string => (typeof v === 'string' ? v : '');
const itemId = (a: Record<string, unknown>, engine: Engine): string => str(a.id) || engine.library.selected || '';
const press = (sel: string): void => { document.querySelector<HTMLElement>(sel)?.click(); };
const openView = (view: string): void => press(`.fc-nav-item[data-view="${view}"]`);

function type(input: HTMLInputElement | null, text: string): void {
  if (!input) return;
  input.value = text;
  input.dispatchEvent(new Event('input', { bubbles: true }));
}

async function reveal(engine: Engine, id: string): Promise<void> {
  const lib = engine.library;
  if (lib.view !== 'library') openView('library');
  lib.select(id);
  const at = await fetchPosition(id, { scope: lib.scope, q: lib.query, sort: lib.sort }).catch(() => null);
  const scroll = document.querySelector<HTMLElement>('.fc-il-scroll');
  const row = document.querySelector<HTMLElement>('.fc-il-row');
  if (!at || typeof at !== 'object' || !scroll || !row || !row.offsetHeight) return;
  const top = at.index * row.offsetHeight;
  if (top < scroll.scrollTop || top + row.offsetHeight > scroll.scrollTop + scroll.clientHeight) scroll.scrollTop = Math.max(0, top - (scroll.clientHeight - row.offsetHeight) / 2);
}

async function scopeFor(kind: string, key: string): Promise<Scope> {
  if (kind === 'all') return ALL;
  if (kind === 'unfiled') return { kind: 'unfiled', id: '', label: 'Unfiled' };
  if (kind === 'collection') {
    const found = (await sideApi.collections()).find((c) => c.id === key || c.name.toLowerCase() === key.toLowerCase());
    if (!found) throw new Error(`no collection ${key}`);
    return { kind: 'collection', id: found.id, label: found.name };
  }
  if (kind === 'tag') {
    const found = (await sideApi.tags()).find((t) => t.id === key || t.name.toLowerCase() === key.toLowerCase());
    if (!found) throw new Error(`no tag ${key}`);
    return { kind: 'tag', id: found.id, label: found.name };
  }
  return { kind: 'batch', id: key, label: `Import ${key}` };
}

function addDialog(tab: 'id' | 'import' | 'export'): HTMLElement | null {
  press(`.fc-add-tab[data-tab="${tab}"]`);
  press('.fc-add-open');
  return document.querySelector<HTMLElement>(`.fc-add-sec[data-sec="${tab}"]`);
}

function failed(what: string): (e: unknown) => void {
  return (e) => toast(`${what}: ${e instanceof Error ? e.message : String(e)}`, 'error');
}

function windowCall(act: 'minimize' | 'toggleMaximize'): void {
  void import('@tauri-apps/api/window').then(({ getCurrentWindow }) => getCurrentWindow()[act]()).catch(() => undefined);
}

export function mountParity(engine: Engine): void {
  const lib = engine.library;
  const own: Array<[string, string, (a: Record<string, unknown>) => void]> = [
    ['item.select', 'Select an item and show it', (a) => { void reveal(engine, str(a.id)); }],
    ['list.search', 'Search the items list', (a) => { if (lib.view !== 'library') openView('library'); lib.setQuery(str(a.text)); }],
    ['list.sort', 'Sort the items list', (a) => { lib.setSort({ key: (SORTS.includes(a.key as SortKey) ? a.key : 'added') as SortKey, desc: a.desc === true }); }],
    ['list.scope', 'Show a collection, tag, import or the whole library', (a) => {
      void scopeFor(str(a.kind) || 'all', str(a.id)).then((s) => { lib.setScope(s); if (lib.view !== 'library') openView('library'); }, failed('Could not show that'));
    }],
    ['view.titles', 'Needs a title', () => openView('titles')],
    ['view.show', 'Show a view', (a) => openView(str(a.view))],
    ['prefs.open', 'Open Preferences at a section', (a) => openPreferences(str(a.section) || undefined)],
    ['prefs.close', 'Close Preferences', () => press('.cv-prefs-close')],
    ['appearance.mode', 'Appearance: system, light or dark', (a) => chooseTheme(engine, str(a.mode))],
    ['appearance.theme', 'Pick the dark or light theme', (a) => {
      const kind = str(a.kind) === 'light' ? 'light' : 'dark';
      setLook(kind === 'dark' ? { dark: str(a.theme) } : { light: str(a.theme) });
      chooseTheme(engine, kind);
    }],
    ['appearance.accent', 'Accent color', (a) => chooseAccent(str(a.color))],
    ['prefs.home-at-launch', 'Show Home at launch', (a) => setShellPref('homeAtLaunch', a.on === true)],
    ['prefs.title-field', 'Details pane title field', (a) => setTitleFieldMode(str(a.mode) === 'grow' ? 'grow' : 'fixed')],
    ['library.use', 'Switch library', (a) => {
      void prefs.useLibrary(str(a.name)).then(() => lib.librarySwitched(), failed('Could not switch library'));
    }],
    ['add.identifier', 'Add by identifier in the Add dialog', (a) => {
      const sec = addDialog('id');
      type(sec?.querySelector<HTMLInputElement>('input') ?? null, str(a.identifier));
      if (a.then === 'preview' || a.then === 'add') sec?.querySelector<HTMLElement>(`[data-act="${a.then}"]`)?.click();
    }],
    ['add.close', 'Close the Add dialog', () => press('.fc-add.is-open [data-close]')],
    ['reader.page', 'Go to a page of the open paper', (a) => {
      const box = document.querySelector<HTMLInputElement>('.fc-rd-page');
      if (!box) return;
      box.value = String(a.page);
      box.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true }));
    }],
    ['reader.find', 'Find in the open paper', (a) => {
      const bar = document.querySelector<HTMLElement>('.fc-rd-find');
      if (bar?.hidden) press('.fc-rd-bar [data-act="find"]');
      type(document.querySelector<HTMLInputElement>('.fc-rd-find-q'), str(a.text));
    }],
    ['reader.close', 'Close the paper', () => press('.fc-rd-back')],
    ['window.minimize', 'Minimize', () => windowCall('minimize')],
    ['window.zoom', 'Zoom', () => windowCall('toggleMaximize')],
  ];
  for (const [id, title, run] of own) {
    if (engine.commands.has(id)) continue;
    engine.commands.register({ id, title, run: (args) => run(args && typeof args === 'object' ? args as Record<string, unknown> : {}) });
  }

  const asId = (a: Record<string, unknown>, e: Engine): string => itemId(a, e);
  describeCommand('item.select', { args: NEED_ID, group: 'item', settle: 500, said: (a) => `Selected ${str(a.id)}; the details pane shows it.` });
  for (const id of ['item.open', 'item.copy-citation', 'item.copy-bibliography', 'item.view', 'item.open-system']) describeCommand(id, { args: ID, group: 'item', adapt: asId, settle: id === 'item.view' ? 1500 : 400 });
  describeCommand('item.trash', { args: ID, group: 'item', adapt: asId, write: true, said: (a, e) => `Moved ${itemId(a, e) || 'the selected item'} to the Trash; restore_items brings it back.` });
  describeCommand('list.search', { args: { text: { type: 'string', description: 'Words to search for; left out or empty clears the search.' } }, group: 'list', settle: 600 });
  describeCommand('list.sort', { args: { key: { type: 'string', required: true, enum: SORTS }, desc: { type: 'boolean' } }, group: 'list', settle: 500 });
  describeCommand('list.scope', { args: { kind: { type: 'string', required: true, enum: ['all', 'unfiled', 'collection', 'tag', 'batch'] }, id: { type: 'string', description: 'The collection or tag id or name, or the import batch id.' } }, group: 'list', settle: 700 });
  for (const id of ['app.home', 'view.items', 'view.duplicates', 'view.trash', 'view.titles', 'view.connections', 'view.dock']) describeCommand(id, { group: 'view' });
  describeCommand('view.show', { args: { view: { type: 'string', required: true, enum: Object.keys(VIEWS) } }, group: 'view' });
  describeCommand('edit.find', { group: 'list' });
  describeCommand('app.preferences', { group: 'prefs' });
  describeCommand('prefs.open', { args: { section: { type: 'string', enum: SECTIONS } }, group: 'prefs' });
  describeCommand('prefs.close', { group: 'prefs' });
  describeCommand('appearance.mode', { args: { mode: { type: 'string', required: true, enum: ['system', 'light', 'dark'] } }, group: 'prefs' });
  describeCommand('appearance.theme', { args: { kind: { type: 'string', required: true, enum: ['dark', 'light'] }, theme: { type: 'string', required: true, enum: ALL_THEMES.map((t) => t.id).filter((v, i, all) => all.indexOf(v) === i) } }, group: 'prefs' });
  describeCommand('appearance.accent', { args: { color: { type: 'string', required: true, description: 'A color as #rrggbb.' } }, group: 'prefs' });
  describeCommand('prefs.home-at-launch', { args: { on: { type: 'boolean', required: true } }, group: 'prefs' });
  describeCommand('prefs.title-field', { args: { mode: { type: 'string', required: true, enum: ['grow', 'fixed'] } }, group: 'prefs' });
  describeCommand('view.desktop-titlebar', { group: 'prefs' });
  describeCommand('library.use', { args: { name: { type: 'string', required: true } }, group: 'library', write: true, settle: 800 });
  describeCommand('library.add', { group: 'library' });
  describeCommand('library.import', { group: 'library' });
  describeCommand('library.export', { group: 'library' });
  describeCommand('add.identifier', { args: { identifier: { type: 'string', required: true }, then: { type: 'string', enum: ['preview', 'add'] } }, group: 'library', write: true, settle: 600 });
  describeCommand('add.close', { group: 'library' });
  describeCommand('collection.new', { args: { name: { type: 'string' }, parent: { type: 'string' } }, group: 'collection', write: true });
  describeCommand('collection.add-selection', { args: { collection: { type: 'string', required: true, description: 'A collection id or exact name.' }, item: { type: 'string', description: 'An item id; the selected item when left out.' } }, group: 'collection', write: true, settle: 600 });
  describeCommand('collection.show', { args: { collection: { type: 'string', required: true } }, group: 'collection', settle: 600 });
  const shown = (sel: string): string => document.querySelector<HTMLElement>(sel)?.textContent?.trim() ?? '';
  describeCommand('reader.page', { args: { page: { type: 'integer', required: true } }, group: 'reader', settle: 600,
    said: () => `The paper shows page ${document.querySelector<HTMLInputElement>('.fc-rd-page')?.value ?? '?'} ${shown('.fc-rd-of')}.` });
  describeCommand('reader.find', { args: { text: { type: 'string', required: true } }, group: 'reader', settle: 1500,
    said: (a) => `Find "${str(a.text)}": ${shown('.fc-rd-find-n') || 'searching'}.` });
  describeCommand('reader.close', { group: 'reader' });
  describeCommand('window.minimize', { group: 'window' });
  describeCommand('window.zoom', { group: 'window' });
  startBridge(engine);
}
