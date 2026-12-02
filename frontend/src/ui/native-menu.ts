import type { MenuDef, MenuItem, MenuSource } from './menu';
import { VERSION } from '../version';

export const MENUS_IN_WINDOW_KEY = 'formcite.menusInWindow';

export function menusInWindow(): boolean {
  try { return localStorage.getItem(MENUS_IN_WINDOW_KEY) === '1'; } catch { return false; }
}

export const inTauri = (): boolean => '__TAURI_INTERNALS__' in window;
export const isMacShell = (): boolean => inTauri() && /Mac/.test(navigator.platform);
export const wantsNativeMenus = (): boolean => isMacShell() && !menusInWindow();

export function accelerator(combo: string | undefined): string | null {
  if (!combo) return null;
  const names: Record<string, string> = { Mod: 'CmdOrCtrl', Alt: 'Alt', Shift: 'Shift', Ctrl: 'Ctrl', Delete: 'Delete', Backspace: 'Backspace', Escape: 'Escape', Enter: 'Enter', Tab: 'Tab', Space: 'Space', ',': ',', '.': '.', '/': '/', '[': '[', ']': ']', '=': '=', '-': '-' };
  const out: string[] = [];
  for (const p of combo.split('+')) {
    if (names[p]) out.push(names[p]);
    else if (/^[A-Za-z0-9]$/.test(p)) out.push(p.toUpperCase());
    else if (/^F([1-9]|1[0-2])$/.test(p)) out.push(p);
    else return null;
  }
  return out.join('+');
}

export const PREDEFINED: Record<string, 'Undo' | 'Redo' | 'Cut' | 'Copy' | 'Paste' | 'SelectAll' | 'Minimize' | 'Maximize' | 'Fullscreen' | 'CloseWindow'> = {
  'edit.undo': 'Undo', 'edit.redo': 'Redo', 'edit.cut': 'Cut', 'edit.copy': 'Copy', 'edit.paste': 'Paste', 'edit.select-all': 'SelectAll',
  'window.minimize': 'Minimize', 'window.zoom': 'Maximize', 'window.fullscreen': 'Fullscreen', 'window.close': 'CloseWindow',
};

type Api = typeof import('@tauri-apps/api/menu');
interface Live { setEnabled(on: boolean): Promise<void>; setChecked?(on: boolean): Promise<void> }

export class NativeMenus {
  private items: Array<{ id: string; item: Live }> = [];
  private building = false;
  private again = false;
  private stateTimer = 0;

  constructor(private readonly src: MenuSource, private readonly menus: () => MenuDef[], private readonly appMenu: MenuItem[]) {
    for (const ev of ['pointerup', 'keyup', 'focusin', 'focusout'] as const) window.addEventListener(ev, () => { if (this.items.length) this.refresh(); }, { passive: true });
  }

  async build(): Promise<void> {
    if (this.building) { this.again = true; return; }
    this.building = true;
    try {
      const api: Api = await import('@tauri-apps/api/menu');
      const items: typeof this.items = [];
      const make = (spec: MenuItem): Promise<unknown> => create(spec).catch((e: unknown) => { console.error('[menus] left out of the menu bar:', typeof spec === 'object' ? spec.label : spec, e); return null; });
      const create = async (spec: MenuItem): Promise<unknown> => {
        if (spec === '-') return api.PredefinedMenuItem.new({ item: 'Separator' });
        if (typeof spec === 'object') return api.Submenu.new({ text: spec.label, items: (await Promise.all(spec.items.map(make))).filter(Boolean) as never[] });
        const pre = PREDEFINED[spec];
        if (pre) return api.PredefinedMenuItem.new({ item: pre });
        if (!this.src.has(spec)) return null;
        const acc = accelerator(this.src.keys(spec));
        const opts = { text: this.src.label(spec), enabled: this.src.enabled(spec), action: () => { this.src.run(spec); this.refresh(); } };
        const checked = this.src.checked(spec);
        let item: Live;
        if (checked !== undefined) {
          const copts = { ...opts, checked };
          try { item = await api.CheckMenuItem.new(acc ? { ...copts, accelerator: acc } : copts); } catch { item = await api.CheckMenuItem.new(copts); }
        } else {
          try { item = await api.MenuItem.new(acc ? { ...opts, accelerator: acc } : opts); } catch { item = await api.MenuItem.new(opts); }
        }
        items.push({ id: spec, item });
        return item;
      };
      const fixed = (opts: Parameters<Api['PredefinedMenuItem']['new']>[0]): Promise<unknown> => api.PredefinedMenuItem.new(opts).catch((e: unknown) => { console.error('[menus] left out of the menu bar:', opts?.item, e); return null; });
      const app = await api.Submenu.new({ text: 'FormCite', items: (await Promise.all([
        fixed({ item: { About: { name: 'FormCite', version: VERSION, copyright: 'Copyright (C) 2026 NodeAgentc, Inc.', license: 'GPL-3.0-only' } }, text: 'About FormCite' }),
        fixed({ item: 'Separator' }),
        ...this.appMenu.map(make),
        fixed({ item: 'Separator' }),
        fixed({ item: 'Services' }),
        fixed({ item: 'Separator' }),
        fixed({ item: 'Hide' }),
        fixed({ item: 'HideOthers' }),
        fixed({ item: 'ShowAll' }),
        fixed({ item: 'Separator' }),
        fixed({ item: 'Quit' }),
      ])).filter(Boolean) as never[] });
      const top: unknown[] = [app];
      for (const def of this.menus()) {
        const list = typeof def.items === 'function' ? def.items() : def.items;
        const made = (await Promise.all(list.map(make))).filter(Boolean);
        if (made.length) top.push(await api.Submenu.new({ text: def.label, items: made as never[] }));
      }
      const menu = await api.Menu.new({ items: top as never[] });
      await menu.setAsAppMenu();
      this.items = items;
      document.documentElement.classList.add('has-native-menus');
    } finally {
      this.building = false;
      if (this.again) { this.again = false; void this.build(); }
    }
  }

  refresh(): void {
    if (this.stateTimer) return;
    this.stateTimer = window.setTimeout(() => {
      this.stateTimer = 0;
      for (const { id, item } of this.items) {
        void item.setEnabled(this.src.enabled(id)).catch(() => undefined);
        const checked = this.src.checked(id);
        if (checked !== undefined && item.setChecked) void item.setChecked(checked).catch(() => undefined);
      }
    }, 150);
  }
}
