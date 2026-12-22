import type { Engine } from '../engine';
import { api } from '../io/api';
import { chooseTheme, currentAppearance, shellPref } from '../engine/preferences';
import { detailApi } from '../io/detail';
import { VERSION } from '../version';
import { isMac } from './dom';
import { openPaper } from './reader';
import { anyDialogOpen, MenuBar, PopupMenu, type MenuDef, type MenuItem, type MenuSource } from './menu';
import { inTauri, isLinuxShell, NativeMenus, wantsNativeMenus } from './native-menu';
import { ALL_THEMES, FAMILY_THEMES, OWN_THEMES, setLook, shownTheme, type KindedTheme } from './themes';
import { immersive, onAndroid, setImmersive } from './android';
import { toast } from './toast';
import '../styles/menu.css';

interface Entry { label: string; keys?: string }

const themeCommand = (t: KindedTheme): string => `view.theme.${t.kind}.${t.id}`;

const ENTRIES: Record<string, Entry> = {
  'app.about': { label: 'About FormCite' },
  'app.home': { label: 'Home', keys: 'Mod+Shift+H' },
  'app.preferences': { label: 'Preferences…', keys: 'Mod+,' },
  'library.add': { label: 'Add by Identifier…', keys: 'Mod+N' },
  'library.import': { label: 'Import…', keys: 'Mod+I' },
  'library.export': { label: 'Export…', keys: 'Mod+E' },
  'collection.new': { label: 'New Collection', keys: 'Mod+Shift+N' },
  'edit.undo': { label: 'Undo', keys: 'Mod+Z' },
  'edit.redo': { label: 'Redo', keys: 'Mod+Shift+Z' },
  'edit.cut': { label: 'Cut', keys: 'Mod+X' },
  'edit.copy': { label: 'Copy', keys: 'Mod+C' },
  'edit.paste': { label: 'Paste', keys: 'Mod+V' },
  'edit.select-all': { label: 'Select All', keys: 'Mod+A' },
  'edit.find': { label: 'Find in Items', keys: 'Mod+F' },
  'view.items': { label: 'Items', keys: 'Mod+1' },
  'view.duplicates': { label: 'Duplicates', keys: 'Mod+2' },
  'view.trash': { label: 'Trash', keys: 'Mod+3' },
  'view.connections': { label: 'Connections', keys: 'Mod+4' },
  'view.dock': { label: 'Agent Dock', keys: 'Mod+J' },
  'view.desktop-titlebar': { label: "Use the Desktop's Titlebar" },
  'view.zoom-in': { label: 'Zoom In' },
  'view.zoom-out': { label: 'Zoom Out' },
  'view.actual-size': { label: 'Actual Size' },
  'agents.install.claude': { label: 'Install Claude Code' },
  'agents.install.codex': { label: 'Install Codex' },
  'agents.install.opencode': { label: 'Install OpenCode' },
  'agents.install.grok': { label: 'Install Grok Build' },
  'agents.install.cursor': { label: 'Install Cursor' },
  'agents.install.antigravity': { label: 'Install Antigravity' },
  'agents.install.ollama': { label: 'Install Ollama' },
  'item.view': { label: 'View Paper', keys: 'Mod+O' },
  'item.open': { label: 'Open in System Viewer', keys: 'Mod+Shift+O' },
  'item.copy-citation': { label: 'Copy Citation', keys: 'Mod+Shift+C' },
  'item.copy-bibliography': { label: 'Copy Bibliography Entry', keys: 'Mod+Alt+C' },
  'item.trash': { label: 'Move to Trash', keys: 'Mod+Backspace' },
  'connections.refresh': { label: 'Check for Connection Requests' },
  'window.minimize': { label: 'Minimize', keys: 'Mod+M' },
  'window.zoom': { label: 'Zoom' },
  'window.fullscreen': { label: 'Enter Full Screen' },
  'window.close': { label: 'Close Window', keys: 'Mod+W' },
  'help.about': { label: 'About FormCite' },
  'view.appearance.system': { label: 'System' },
  'view.appearance.light': { label: 'Light' },
  'view.appearance.dark': { label: 'Dark' },
  ...Object.fromEntries(FAMILY_THEMES.map((t) => [themeCommand(t), { label: t.label }])),
  ...Object.fromEntries(OWN_THEMES.map((t) => [themeCommand(t), { label: t.name }])),
};

const APP_MENU: MenuItem[] = ['app.home', 'app.preferences'];

export const MENUS: MenuDef[] = [
  { label: 'File', items: ['library.add', 'library.import', 'library.export', '-', 'collection.new', '-', 'app.home'] },
  { label: 'Edit', items: ['edit.undo', 'edit.redo', '-', 'edit.cut', 'edit.copy', 'edit.paste', 'edit.select-all', '-', 'edit.find'] },
  { label: 'View', items: ['view.items', 'view.duplicates', 'view.trash', 'view.connections', '-', { label: 'Appearance', items: ['view.appearance.system', 'view.appearance.light', 'view.appearance.dark'] }, { label: 'Theme', items: [...FAMILY_THEMES.map(themeCommand), '-', ...OWN_THEMES.map(themeCommand)] }, '-','view.zoom-in', 'view.zoom-out', 'view.actual-size', '-', 'view.dock', { label: 'Install Agent Program', items: ['agents.install.claude', 'agents.install.codex', 'agents.install.opencode', 'agents.install.grok', 'agents.install.cursor', 'agents.install.antigravity', 'agents.install.ollama'] }, 'view.desktop-titlebar'] },
  { label: 'Library', items: ['item.view', 'item.open', '-', 'item.copy-citation', 'item.copy-bibliography', '-', 'item.trash', '-', 'connections.refresh'] },
  { label: 'Window', items: () => (onAndroid() ? ['window.fullscreen', '-', 'view.dock'] : ['window.minimize', 'window.zoom', 'window.fullscreen', '-', 'window.close']) },
  { label: 'Help', items: ['help.about'] },
];

const IN_WINDOW: MenuDef[] = [{ label: 'FormCite', items: ['app.about', '-', ...APP_MENU] }, ...MENUS];

const NOT_TEXT = new Set(['button', 'checkbox', 'radio', 'range', 'color', 'file', 'submit', 'reset', 'image']);
const isField = (a: Element | null): a is HTMLElement => {
  if (a instanceof HTMLTextAreaElement) return !a.readOnly && !a.disabled;
  if (a instanceof HTMLInputElement) return !NOT_TEXT.has(a.type) && !a.readOnly && !a.disabled;
  return a instanceof HTMLElement && a.isContentEditable;
};

let lastField: HTMLElement | null = null;
const field = (): HTMLElement | null => (isField(document.activeElement) ? document.activeElement as HTMLElement : lastField?.isConnected ? lastField : null);

const EDIT_COMMANDS: Record<string, string> = { 'edit.undo': 'undo', 'edit.redo': 'redo', 'edit.cut': 'cut', 'edit.copy': 'copy', 'edit.select-all': 'selectAll' };

function editAction(id: string): void {
  const f = field();
  if (!f) return;
  f.focus({ preventScroll: true });
  if (id === 'edit.paste') {
    void navigator.clipboard?.readText().then((text) => { if (text) document.execCommand('insertText', false, text); }).catch(() => { document.execCommand('paste'); });
    return;
  }
  document.execCommand(EDIT_COMMANDS[id]);
}

function windowAction(id: string): void {
  void import('@tauri-apps/api/window').then(({ getCurrentWindow }) => {
    const w = getCurrentWindow();
    if (id === 'window.minimize') return w.minimize();
    if (id === 'window.zoom') return w.toggleMaximize();
    if (id === 'window.close') return w.close();
    return undefined;
  }).catch(() => undefined);
}

let bound: Engine | null = null;

const BUILT_IN: Record<string, { has(): boolean; run(): void; enabled?(): boolean; checked?(): boolean }> = {
  'app.about': { has: () => true, run: () => { toast(`FormCite ${VERSION}`); } },
  'help.about': { has: () => true, run: () => { toast(`FormCite ${VERSION}`); } },
  ...Object.fromEntries(['edit.undo', 'edit.redo', 'edit.cut', 'edit.copy', 'edit.paste', 'edit.select-all'].map((id) => [id, { has: () => true, run: () => editAction(id), enabled: () => !!field() }])),
  ...Object.fromEntries(['window.minimize', 'window.zoom', 'window.close'].map((id) => [id, { has: inTauri, run: () => windowAction(id) }])),
  'window.fullscreen': { has: onAndroid, run: () => { void setImmersive(!immersive()); }, checked: () => immersive() },
  ...Object.fromEntries(['system', 'light', 'dark'].map((mode) => [`view.appearance.${mode}`, { has: () => true, enabled: () => !!bound, run: () => { if (bound) chooseTheme(bound, mode); }, checked: () => currentAppearance().theme === mode }])),
  ...Object.fromEntries(ALL_THEMES.map((t) => [themeCommand(t), {
    has: () => true,
    enabled: () => !!bound,
    run: () => { if (!bound) return; setLook(t.kind === 'dark' ? { dark: t.id } : { light: t.id }); chooseTheme(bound, t.kind); },
    checked: () => { const s = shownTheme(currentAppearance().theme); return s.kind === t.kind && s.id === t.id; },
  }])),
};

function makeSource(run: (id: string) => void, isEnabled?: (id: string) => boolean): MenuSource {
  return {
    has: (id) => id in ENTRIES && (BUILT_IN[id] ? BUILT_IN[id].has() : id === 'view.desktop-titlebar' ? isLinuxShell() : !(id.startsWith('agents.install.') && onAndroid())),
    label: (id) => ENTRIES[id]?.label ?? id,
    keys: (id) => ENTRIES[id]?.keys,
    enabled: (id) => { const b = BUILT_IN[id]; if (b) return b.enabled ? b.enabled() : true; if ((ITEM_COMMANDS as readonly string[]).includes(id) && !bound?.library.selected) return false; return isEnabled ? isEnabled(id) : true; },
    checked: (id) => (id === 'view.desktop-titlebar' ? shellPref('desktopTitlebar') : BUILT_IN[id]?.checked?.()),
    run: (id) => { const b = BUILT_IN[id]; if (b) b.run(); else run(id); },
  };
}

function comboOf(e: KeyboardEvent): string {
  const parts: string[] = [];
  if (isMac ? e.metaKey : e.ctrlKey) parts.push('Mod');
  if (isMac && e.ctrlKey) parts.push('Ctrl');
  if (e.altKey) parts.push('Alt');
  if (e.shiftKey) parts.push('Shift');
  const k = /^Key[A-Z]$/.test(e.code) ? e.code.slice(3) : /^Digit[0-9]$/.test(e.code) ? e.code.slice(5) : e.code === 'Comma' ? ',' : e.key;
  parts.push(k);
  return parts.join('+');
}

const norm = (combo: string): string => { const p = combo.split('+'); const key = p.pop() ?? ''; const order = ['Mod', 'Ctrl', 'Alt', 'Shift']; return [...order.filter((m) => p.includes(m)), key.length === 1 ? key.toUpperCase() : key].join('+'); };
const FIELD_KEYS = new Set(['A', 'C', 'V', 'X', 'Z', 'Backspace', 'Delete']);

function bindKeys(src: MenuSource): void {
  const byCombo = new Map<string, string>();
  for (const [id, entry] of Object.entries(ENTRIES)) if (entry.keys && (!id.startsWith('edit.') || id === 'edit.find')) byCombo.set(norm(entry.keys), id);
  window.addEventListener('keydown', (e) => {
    if (e.defaultPrevented || e.repeat || anyDialogOpen() || document.querySelector('.fc-menu:not([hidden])')) return;
    const combo = norm(comboOf(e));
    if (!combo.startsWith('Mod+')) return;
    const id = byCombo.get(combo);
    if (!id || !src.has(id) || !src.enabled(id)) return;
    if (isField(document.activeElement) && FIELD_KEYS.has(combo.split('+').pop() ?? '')) return;
    e.preventDefault();
    src.run(id);
  });
}

export function mountMenus(host: HTMLElement, run: (id: string) => void, isEnabled?: (id: string) => boolean): void {
  document.addEventListener('focusin', (e) => {
    const t = e.target as Element | null;
    if (isField(t)) lastField = t;
    else if (t && !t.closest('.fc-menu, .fc-menubar')) lastField = null;
  });
  const src = makeSource(run, isEnabled);
  if (wantsNativeMenus()) {
    const native = new NativeMenus(src, () => MENUS, APP_MENU);
    void native.build().catch((e: unknown) => { console.error('[menus] the macOS menu bar could not be built:', e); bindKeys(src); });
    bound?.library.events.on('selected', () => native.refresh());
    return;
  }
  new MenuBar(host, src, IN_WINDOW.filter((def) => (typeof def.items === 'function' ? def.items() : def.items).some((i) => i !== '-' && (typeof i !== 'string' || src.has(i)))));
  bindKeys(src);
}

let styleName: Promise<string> | null = null;
const citeStyle = (): Promise<string> => {
  styleName ??= api.get<{ common: string[]; styles: string[] }>('/format/styles').then((s) => s.common[0] ?? s.styles[0] ?? 'apa').catch((e) => { styleName = null; throw e; });
  return styleName;
};

const errText = (e: unknown): string => (e instanceof Error ? e.message : String(e));

async function copyFormatted(id: string, kind: 'cite' | 'bibliography'): Promise<void> {
  try {
    const style = await citeStyle();
    const out = await api.post<{ text: string; style?: string }>(`/format/${kind}`, { ids: [id], style });
    await navigator.clipboard.writeText(out.text);
    toast(kind === 'cite' ? `Citation copied (${out.style ?? style}).` : `Bibliography entry copied (${out.style ?? style}).`);
  } catch (e) {
    toast(`Could not copy: ${errText(e)}`, 'error');
  }
}

async function openFirstAttachment(id: string): Promise<void> {
  try {
    const item = await detailApi.item(id);
    const first = item.attachments[0];
    if (!first) { toast('This item has no attachment to open.'); return; }
    await detailApi.openAttachment(first.id);
  } catch (e) {
    toast(`Could not open: ${errText(e)}`, 'error');
  }
}

async function trashItem(engine: Engine, id: string): Promise<void> {
  try {
    await detailApi.trash(id);
    engine.library.itemsRemoved([id]);
  } catch (e) {
    toast(`Could not move to Trash: ${errText(e)}`, 'error');
  }
}

export const ITEM_COMMANDS = ['item.view', 'item.open', 'item.copy-citation', 'item.copy-bibliography', 'item.trash'] as const;

export function itemAction(engine: Engine, cmd: string, id: string): void {
  if (cmd === 'item.view') openPaper(id);
  else if (cmd === 'item.open') void openFirstAttachment(id);
  else if (cmd === 'item.copy-citation') void copyFormatted(id, 'cite');
  else if (cmd === 'item.copy-bibliography') void copyFormatted(id, 'bibliography');
  else if (cmd === 'item.trash') void trashItem(engine, id);
}

export function registerItemCommands(engine: Engine): void {
  bound = engine;
  for (const cmd of ITEM_COMMANDS) {
    engine.commands.register({ id: cmd, title: ENTRIES[cmd].label, run: (args) => {
      const id = typeof args === 'string' && args ? args : engine.library.selected;
      if (id) itemAction(engine, cmd, id);
    } });
  }
}

const ROW_ITEMS: MenuItem[] = ['item.view', 'item.open', '-', 'item.copy-citation', 'item.copy-bibliography', '-', 'item.trash'];
let rowMenu: PopupMenu | null = null;
let rowId = '';

export function openRowMenu(engine: Engine, id: string, x: number, y: number, keyboard = false): void {
  rowId = id;
  if (!rowMenu) {
    rowMenu = new PopupMenu({
      has: (c) => c in ENTRIES,
      label: (c) => ENTRIES[c].label,
      keys: (c) => ENTRIES[c].keys,
      enabled: () => !!rowId,
      checked: () => undefined,
      run: (c) => itemAction(engine, c, rowId),
    }, null, true);
    rowMenu.setItems(ROW_ITEMS);
  }
  rowMenu.close();
  rowMenu.openAtFromKeyboard(x, y, keyboard);
}
