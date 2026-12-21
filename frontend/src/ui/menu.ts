import { el, isMac, q, setClass, setDisabled, setText, setTitle } from './dom';

export type MenuItem = string | '-' | SubMenu;
export interface SubMenu { label: string; items: MenuItem[] }
const isSub = (i: MenuItem): i is SubMenu => typeof i === 'object';

export interface MenuSource {
  has(id: string): boolean;
  label(id: string): string;
  keys(id: string): string | undefined;
  enabled(id: string): boolean;
  checked(id: string): boolean | undefined;
  why?(id: string): string;
  run(id: string): void;
}

export interface MenuDef { label: string; items: MenuItem[] | (() => MenuItem[]) }

const MENU_SHARE = 0.75, MENU_PAD = 4;
export const menuCap = (top: number): number => Math.max(0, Math.min(Math.floor(window.innerHeight * MENU_SHARE), Math.floor(window.innerHeight - top - MENU_PAD)));
export const barFloor = (): number => { const r = document.querySelector('.fc-menubar')?.getBoundingClientRect(); return r && r.height > 0 ? r.bottom + MENU_PAD : MENU_PAD; };

const CHECK_SVG = '<svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.5 8.5 6.5 11.5 12.5 4.5"/></svg>';
const CHEVRON_SVG = '<svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 2.5 8 6l-3.5 3.5"/></svg>';
const MORE_SVG = '<svg viewBox="0 0 12 8"><path d="M1.5 1.5 6 6l4.5-4.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';

const MAC_KEYS: Record<string, string> = { Mod: '⌘', Shift: '⇧', Alt: '⌥', Ctrl: '⌃', Backspace: '⌫', Delete: '⌦', Enter: '↩', Escape: '⎋', Tab: '⇥', Space: 'Space' };
const PC_KEYS: Record<string, string> = { Mod: 'Ctrl', Backspace: 'Backspace', Delete: 'Del', Escape: 'Esc' };

export function keyLabel(combo: string | undefined): string {
  if (!combo) return '';
  const parts = combo.split('+');
  if (isMac) return parts.map((p) => MAC_KEYS[p] ?? p.toUpperCase()).join('');
  return parts.map((p) => PC_KEYS[p] ?? (p.length === 1 ? p.toUpperCase() : p)).join('+');
}

export const anyDialogOpen = (): boolean => !!document.querySelector('.fc-add.is-open, .cv-prefs-scrim:not([hidden]),[role="dialog"][aria-modal="true"].is-open, dialog[open]');

export class PopupMenu {
  readonly panel: HTMLElement;
  private readonly list: HTMLElement;
  private rows: Array<{ id: string; node: HTMLButtonElement }> = [];
  private subs: Array<{ sub: SubMenu; node: HTMLButtonElement; menu: PopupMenu }> = [];
  private key = '';
  private openSub: PopupMenu | null = null;
  private subTop = 0;
  private floor: number | null = null;
  onClose: (() => void) | null = null;

  constructor(private readonly src: MenuSource, private readonly parent: PopupMenu | null = null, standalone = false) {
    this.panel = el<HTMLElement>(`<div class="fc-menu" role="menu" hidden><div class="fc-menu-list" role="none"></div><div class="fc-menu-more" aria-hidden="true">${MORE_SVG}</div></div>`);
    this.list = q(this.panel, '.fc-menu-list');
    document.body.appendChild(this.panel);
    this.panel.addEventListener('contextmenu', (e) => e.preventDefault());
    this.list.addEventListener('scroll', () => { if (this.list.scrollTop !== this.subTop) this.closeSub(); this.showMore(); }, { passive: true });
    if (standalone) {
      document.addEventListener('pointerdown', (e) => { if (this.isOpen && !this.contains(e.target as Node)) this.close(); }, true);
      document.addEventListener('keydown', (e) => { if (this.isOpen) this.standaloneKey(e); }, true);
      window.addEventListener('blur', () => this.close());
      window.addEventListener('resize', () => this.close());
    }
  }

  get isOpen(): boolean { return !this.panel.hidden; }

  contains(t: Node): boolean { return this.panel.contains(t) || !!this.openSub?.contains(t); }

  setItems(items: MenuItem[]): void {
    const key = JSON.stringify(items);
    if (key === this.key) return;
    this.key = key;
    this.closeSub();
    for (const s of this.subs) s.menu.panel.remove();
    this.list.replaceChildren();
    this.rows = [];
    this.subs = [];
    for (const item of items) {
      if (item === '-') { this.list.appendChild(el<HTMLElement>('<div class="fc-menu-sep" role="separator"></div>')); continue; }
      if (isSub(item)) {
        const node = el<HTMLButtonElement>(`<button class="fc-menu-item fc-menu-sub" role="menuitem" aria-haspopup="menu" type="button"><span class="fc-menu-check"></span><span class="fc-menu-label"></span><span class="fc-menu-keys">${CHEVRON_SVG}</span></button>`);
        setText(q(node, '.fc-menu-label'), item.label);
        const menu = new PopupMenu(this.src, this);
        menu.setItems(item.items);
        node.addEventListener('pointerenter', () => this.showSub(menu, node));
        node.addEventListener('click', () => this.showSub(menu, node));
        this.subs.push({ sub: item, node, menu });
        this.list.appendChild(node);
        continue;
      }
      if (!this.src.has(item)) continue;
      const node = el<HTMLButtonElement>(`<button class="fc-menu-item" role="menuitem" type="button"><span class="fc-menu-check">${CHECK_SVG}</span><span class="fc-menu-label"></span><span class="fc-menu-keys"></span></button>`);
      setText(q(node, '.fc-menu-keys'), keyLabel(this.src.keys(item)));
      node.addEventListener('pointerenter', () => this.closeSub());
      node.addEventListener('click', () => { this.root().close(); this.src.run(item); });
      this.rows.push({ id: item, node });
      this.list.appendChild(node);
    }
  }

  private root(): PopupMenu { let m: PopupMenu = this; while (m.parent) m = m.parent; return m; }

  items(): HTMLButtonElement[] { return Array.from(this.list.children).filter((n): n is HTMLButtonElement => n instanceof HTMLButtonElement && !n.disabled); }

  deepest(): PopupMenu { let m: PopupMenu = this; while (m.openSub?.isOpen) m = m.openSub; return m; }

  openSubAt(row: HTMLElement): PopupMenu | null {
    const s = this.subs.find((x) => x.node === row);
    if (!s) return null;
    this.showSub(s.menu, row);
    return s.menu;
  }

  leave(): boolean {
    const p = this.parent;
    if (!p) return false;
    const row = p.subs.find((x) => x.menu === this)?.node;
    p.closeSub();
    row?.focus();
    return true;
  }

  private showSub(menu: PopupMenu, row: HTMLElement): void {
    if (this.openSub === menu && menu.isOpen) return;
    this.closeSub();
    this.openSub = menu;
    this.subTop = this.list.scrollTop;
    setClass(row, 'is-open', true);
    menu.onClose = () => setClass(row, 'is-open', false);
    menu.openBeside(row.getBoundingClientRect());
  }

  private closeSub(): void {
    const s = this.openSub;
    this.openSub = null;
    s?.close();
  }

  openAt(x: number, y: number): void {
    this.floor = barFloor();
    this.refresh();
    this.panel.style.visibility = 'hidden';
    this.panel.hidden = false;
    this.panel.style.maxHeight = `${menuCap(this.floor)}px`;
    this.list.scrollTop = 0;
    const { width: w, height: h } = this.panel.getBoundingClientRect();
    const fitsRight = x + w <= window.innerWidth - MENU_PAD, fitsBelow = y + h <= window.innerHeight - MENU_PAD;
    const left = Math.max(MENU_PAD, Math.min(fitsRight ? x : x - w, window.innerWidth - w - MENU_PAD));
    const top = Math.max(this.floor, Math.min(fitsBelow ? y : y - h, window.innerHeight - h - MENU_PAD));
    this.panel.style.left = `${Math.round(left)}px`;
    this.panel.style.top = `${Math.round(top)}px`;
    this.showMore(true);
    this.panel.style.visibility = '';
  }

  openUnder(x: number, y: number): void {
    this.floor = y;
    this.refresh();
    this.panel.style.visibility = 'hidden';
    this.panel.hidden = false;
    this.panel.style.maxHeight = `${menuCap(y)}px`;
    this.list.scrollTop = 0;
    const w = this.panel.offsetWidth;
    const left = Math.max(MENU_PAD, Math.min(x, window.innerWidth - w - MENU_PAD));
    this.panel.style.left = `${Math.round(left)}px`;
    this.panel.style.top = `${Math.round(y)}px`;
    this.showMore(true);
    this.panel.style.visibility = '';
  }

  private openBeside(row: DOMRect): void {
    this.refresh();
    this.panel.style.visibility = 'hidden';
    this.panel.hidden = false;
    const floor = this.root().floor, pad = MENU_PAD;
    this.panel.style.maxHeight = floor === null ? '' : `${menuCap(floor)}px`;
    this.list.scrollTop = 0;
    const w = this.panel.offsetWidth, h = this.panel.offsetHeight;
    const right = row.right - 2, left = row.left - w + 2;
    const x = right + w <= window.innerWidth - pad ? right : Math.max(pad, left);
    const y = Math.max(floor ?? pad, Math.min(row.top - pad, window.innerHeight - h - pad));
    this.panel.style.left = `${Math.round(x)}px`;
    this.panel.style.top = `${Math.round(y)}px`;
    this.showMore(true);
    this.panel.style.visibility = '';
  }

  private showMore(instant = false): void {
    const l = this.list;
    const more = this.root().floor !== null && !this.panel.hidden && l.scrollHeight - l.clientHeight - l.scrollTop > 1;
    if (instant) setClass(this.panel, 'no-fade', true);
    setClass(this.panel, 'has-more', more);
    if (instant) { void getComputedStyle(this.panel.lastElementChild ?? this.panel).opacity; setClass(this.panel, 'no-fade', false); }
  }

  private refresh(): void {
    for (const r of this.rows) {
      setText(q(r.node, '.fc-menu-label'), this.src.label(r.id));
      setDisabled(r.node, !this.src.enabled(r.id));
      const why = this.src.why?.(r.id) ?? '';
      if (why || r.node.dataset.why) { setTitle(r.node, why); r.node.dataset.why = why; }
      const checked = this.src.checked(r.id);
      setClass(r.node, 'is-checkable', checked !== undefined);
      setClass(r.node, 'is-checked', !!checked);
      if (checked !== undefined) { if (r.node.getAttribute('role') !== 'menuitemcheckbox') r.node.setAttribute('role', 'menuitemcheckbox'); if (r.node.getAttribute('aria-checked') !== String(checked)) r.node.setAttribute('aria-checked', String(checked)); }
    }
  }

  private returnTo: HTMLElement | null = null;

  openAtFromKeyboard(x: number, y: number, keyboard: boolean): void {
    const from = document.activeElement;
    this.returnTo = from instanceof HTMLElement && !from.closest('.fc-menu') ? from : null;
    this.openAt(x, y);
    if (keyboard) this.items()[0]?.focus();
  }

  private standaloneKey(e: KeyboardEvent): void {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const stop = (): void => { e.preventDefault(); e.stopPropagation(); };
    const cur = this.deepest(), items = cur.items(), at = items.findIndex((n) => n === document.activeElement);
    const go = (i: number): void => { if (items.length) items[(i + items.length) % items.length].focus(); };
    if (e.key === 'ArrowDown') { stop(); go(at + 1); }
    else if (e.key === 'ArrowUp') { stop(); go(at < 0 ? -1 : at - 1); }
    else if (e.key === 'Home') { stop(); go(0); }
    else if (e.key === 'End') { stop(); go(-1); }
    else if (e.key === 'ArrowRight') { stop(); const sub = at >= 0 ? cur.openSubAt(items[at]) : null; sub?.items()[0]?.focus(); }
    else if (e.key === 'ArrowLeft') { stop(); cur.leave(); }
    else if ((e.key === 'Enter' || e.key === ' ') && at >= 0) { stop(); const sub = cur.openSubAt(items[at]); if (sub) sub.items()[0]?.focus(); else items[at].click(); }
    else if (e.key === 'Escape') { stop(); if (!cur.leave()) { const back = this.returnTo; this.close(); if (back?.isConnected) back.focus(); } }
    else if (e.key === 'Tab') { stop(); this.close(); }
  }

  close(): void {
    this.closeSub();
    if (this.panel.hidden) return;
    this.panel.hidden = true;
    this.returnTo = null;
    this.onClose?.();
  }
}

const itemsOf = (def: MenuDef): MenuItem[] => (typeof def.items === 'function' ? def.items() : def.items);

export class MenuBar {
  private readonly bars: Array<{ btn: HTMLButtonElement; menu: PopupMenu; def: MenuDef }> = [];
  private openIndex = -1;
  private returnTo: HTMLElement | null = null;
  private typed = '';
  private typedAt = 0;
  private altLone = false;
  private barBack: HTMLElement | null = null;

  constructor(host: HTMLElement, src: MenuSource, defs: MenuDef[]) {
    setClass(host, 'fc-menubar', true);
    if (host.getAttribute('role') !== 'menubar') host.setAttribute('role', 'menubar');
    for (const def of defs) {
      const btn = el<HTMLButtonElement>('<button class="fc-menu-btn" type="button" aria-haspopup="menu"></button>');
      setText(btn, def.label);
      host.appendChild(btn);
      const menu = new PopupMenu(src);
      menu.setItems(itemsOf(def));
      const idx = this.bars.length;
      menu.onClose = () => {
        if (this.openIndex === idx) {
          const inside = !!document.activeElement?.closest('.fc-menu'), back = this.returnTo;
          this.openIndex = -1;
          setClass(btn, 'is-open', false);
          this.returnTo = null;
          if (inside && back?.isConnected) back.focus();
        }
      };
      btn.addEventListener('pointerdown', (e) => {
        if (e.button !== 0) return;
        e.preventDefault();
        if (this.openIndex === idx) this.close(); else this.open(idx);
      });
      btn.addEventListener('pointerenter', () => { if (this.openIndex >= 0 && this.openIndex !== idx) this.open(idx); });
      this.bars.push({ btn, menu, def });
    }
    document.addEventListener('pointerdown', (e) => {
      if (this.openIndex < 0) return;
      const m = this.bars[this.openIndex];
      const t = e.target as Node;
      if (!m.menu.contains(t) && !m.btn.contains(t)) this.close();
    }, true);
    window.addEventListener('blur', () => this.close());
    window.addEventListener('resize', () => this.close());
    document.addEventListener('keydown', (e) => this.key(e), true);
    document.addEventListener('keyup', (e) => this.altUp(e), true);
    document.addEventListener('pointerdown', () => { this.altLone = false; }, true);
    window.addEventListener('blur', () => { this.altLone = false; setClass(document.documentElement, 'is-menu-mnemonics', false); });
  }

  get isOpen(): boolean { return this.openIndex >= 0; }

  private altUp(e: KeyboardEvent): void {
    if (e.key !== 'Alt') return;
    setClass(document.documentElement, 'is-menu-mnemonics', false);
    if (!this.altLone) return;
    this.altLone = false;
    if (this.openIndex >= 0 || anyDialogOpen() || !this.bars.length) return;
    e.preventDefault();
    const from = document.activeElement;
    this.barBack = from instanceof HTMLElement && !this.bars.some((b) => b.btn === from) ? from : this.barBack;
    this.bars[0].btn.focus();
  }

  private leaveBar(): void {
    const back = this.barBack;
    this.barBack = null;
    if (back?.isConnected && back !== document.body) back.focus(); else (document.activeElement as HTMLElement | null)?.blur();
  }

  private key(e: KeyboardEvent): void {
    const stop = (): void => { e.preventDefault(); e.stopPropagation(); };
    if (e.key === 'Alt') {
      if (!e.repeat && !isMac && this.openIndex < 0 && !anyDialogOpen() && !e.ctrlKey && !e.metaKey && !e.shiftKey) { this.altLone = true; setClass(document.documentElement, 'is-menu-mnemonics', true); }
      return;
    }
    this.altLone = false;
    if (this.openIndex < 0) {
      if (anyDialogOpen() || e.ctrlKey || e.metaKey) return;
      const at = this.bars.findIndex((b) => b.btn === document.activeElement);
      if (at >= 0 && !e.altKey && !e.shiftKey) {
        const focus = (i: number): void => this.bars[(i + this.bars.length) % this.bars.length].btn.focus();
        if (e.key === 'ArrowRight') { stop(); focus(at + 1); return; }
        if (e.key === 'ArrowLeft') { stop(); focus(at - 1); return; }
        if (e.key === 'Home') { stop(); focus(0); return; }
        if (e.key === 'End') { stop(); focus(-1); return; }
        if (e.key === 'ArrowDown' || e.key === 'ArrowUp' || e.key === 'Enter' || e.key === ' ') { stop(); this.open(at, true); return; }
        if (e.key === 'Escape') { stop(); this.leaveBar(); return; }
        if (e.key.length === 1 && /\S/.test(e.key)) {
          const hit = this.bars.findIndex((b) => (b.btn.textContent ?? '').trim().charAt(0).toLowerCase() === e.key.toLowerCase());
          if (hit >= 0) { stop(); this.open(hit, true); }
          return;
        }
      }
      if (e.key === 'F10' && !e.altKey && !e.shiftKey) { stop(); this.open(0, true); return; }
      if (!e.altKey || e.shiftKey || isMac || !/^Key[A-Z]$/.test(e.code)) return;
      const letter = e.code.slice(3).toLowerCase(), hits = this.bars.map((b, i) => (b.btn.textContent ?? '').trim().charAt(0).toLowerCase() === letter ? i : -1).filter((i) => i >= 0);
      if (!hits.length) return;
      stop();
      this.open(hits[0], true);
      return;
    }
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const cur = this.bars[this.openIndex].menu.deepest(), items = cur.items(), row = document.activeElement, at = items.findIndex((n) => n === row);
    const go = (i: number): void => { if (items.length) items[(i + items.length) % items.length].focus(); };
    if (e.key === 'ArrowDown') { stop(); go(at + 1); }
    else if (e.key === 'ArrowUp') { stop(); go(at < 0 ? -1 : at - 1); }
    else if (e.key === 'Home') { stop(); go(0); }
    else if (e.key === 'End') { stop(); go(-1); }
    else if (e.key === 'ArrowRight') { stop(); const sub = at >= 0 ? cur.openSubAt(items[at]) : null; if (sub) sub.items()[0]?.focus(); else this.open((this.openIndex + 1) % this.bars.length, true); }
    else if (e.key === 'ArrowLeft') { stop(); if (!cur.leave()) this.open((this.openIndex + this.bars.length - 1) % this.bars.length, true); }
    else if ((e.key === 'Enter' || e.key === ' ') && at >= 0) { stop(); const sub = cur.openSubAt(items[at]); if (sub) sub.items()[0]?.focus(); else items[at].click(); }
    else if (e.key === 'Escape') { stop(); if (!cur.leave()) this.close(); }
    else if (e.key === 'Tab') { stop(); this.close(); }
    else if (e.key.length === 1 && /\S/.test(e.key) && !e.shiftKey) {
      stop();
      const now = performance.now(), word = now - this.typedAt < 700 ? this.typed + e.key.toLowerCase() : e.key.toLowerCase();
      this.typed = word;
      this.typedAt = now;
      const starts = (n: HTMLElement): boolean => (n.querySelector('.fc-menu-label')?.textContent ?? '').trim().toLowerCase().startsWith(word);
      const from = word.length === 1 ? at + 1 : Math.max(0, at);
      for (let k = 0; k < items.length; k++) { const n = items[(from + k) % items.length]; if (starts(n)) { n.focus(); break; } }
    }
  }

  open(i: number, keyboard = false): void {
    const from = document.activeElement, keep = this.returnTo;
    this.shut();
    this.returnTo = keep ?? (keyboard && from instanceof HTMLElement && !from.closest('.fc-menu') ? from : null);
    const b = this.bars[i];
    b.menu.setItems(itemsOf(b.def));
    this.openIndex = i;
    setClass(b.btn, 'is-open', true);
    const r = b.btn.getBoundingClientRect();
    b.menu.openUnder(r.left, Math.max(r.bottom + MENU_PAD, barFloor()));
    if (keyboard) b.menu.items()[0]?.focus();
  }

  private shut(): void {
    if (this.openIndex < 0) return;
    const b = this.bars[this.openIndex];
    this.openIndex = -1;
    setClass(b.btn, 'is-open', false);
    b.menu.close();
  }

  close(): void {
    const inside = !!document.activeElement?.closest('.fc-menu');
    this.shut();
    const back = this.returnTo;
    this.returnTo = null;
    if (inside && back && back.isConnected) back.focus();
  }
}
