import type { Engine } from '../engine';
import {
  LOG_ROWS, chooseAccent, chooseTheme, currentAppearance, describeEntry, desktopLinux, onShellPref, prefs, setShellPref, shellPref, themeOptions, validContact,
  type ShellPref,
} from '../engine/preferences';
import type { LibraryInfo, NetOverview, NetService } from '../io/preferences';
import { showDockTourAgain } from '../dock-adapter';
import { movableDialog } from './dialog-move';
import { onAndroid } from './android';
import { delayedIndicator, el, escapeHtml, isMac, patchList, q, setChecked, setClass, setDisabled, setHidden, setText, setTitle, setValue } from './dom';
import { icon } from './icons';
import { loadWindowKey } from '../io/window-key';
import { mountDetailPrefs } from './pref-detail';
import { mountProviderPrefs } from './pref-providers';
import { entryStatus, setEntry, type EntryStatus } from './desktop-entry';
import { mountInterfaceSize, SCALE_ROWS } from './interface-size';
import { ALL_THEMES, DARK_THEMES, isOwnLook, LIGHT_THEMES, onSystemKind, OWN_THEMES, readLook, setLook, shownTheme, type ThemeEntry } from './themes';

const SWITCH = '<label class="fc-pr-switch"><input type="checkbox" role="switch"><span class="fc-pr-knob" aria-hidden="true"></span></label>';

const LOG_SLOTS = Array.from({ length: LOG_ROWS }, () => '<li class="fc-pr-log-row"><span class="fc-pr-log-when"></span><span class="fc-pr-log-what"></span><span class="fc-pr-log-res"></span></li>').join('');

function themeGrid(kind: 'dark' | 'light', label: string, list: ThemeEntry[]): string {
  const picks = list.map((t, i) => `${isOwnLook(kind, t.id) && !isOwnLook(kind, list[i - 1]?.id ?? '') ? '<span class="fc-theme-more">More looks</span>' : ''}<button type="button" class="fc-theme-pick" role="radio" aria-checked="false" data-kind="${kind}" data-v="${escapeHtml(t.id)}"><span class="fc-swatch" data-${kind}="${escapeHtml(t.id)}" aria-hidden="true"><span class="fc-swatch-bar"></span><span class="fc-swatch-line"></span></span><span class="fc-theme-name">${escapeHtml(t.label)}</span></button>`).join('');
  return `<div class="fc-pr-themes"><span class="fc-pr-label">${label}</span><div class="fc-theme-grid" role="radiogroup" aria-label="${label}" data-grid="${kind}">${picks}</div><span class="fc-pr-hint">Used whenever the appearance is ${kind}.</span></div>`;
}

function themeList(): string {
  const rows = ALL_THEMES.map((t) => `${t === OWN_THEMES[0] ? '<li class="fc-theme-more" role="presentation">More looks</li>' : ''}<li class="fc-theme-row" role="option" aria-selected="false" data-kind="${t.kind}" data-v="${escapeHtml(t.id)}"><span class="fc-swatch fc-swatch-sm" data-${t.kind}="${escapeHtml(t.id)}" aria-hidden="true"><span class="fc-swatch-bar"></span><span class="fc-swatch-line"></span></span><span class="fc-theme-name">${escapeHtml(t.name)}</span></li>`).join('');
  return `<div class="fc-pr-themes"><span class="fc-pr-label" id="fc-pr-all-label">All themes</span><ul class="fc-theme-list" role="listbox" tabindex="0" aria-labelledby="fc-pr-all-label">${rows}</ul><span class="fc-pr-hint">Picking one also switches the appearance to its kind.</span></div>`;
}

const PS = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"';
const RAIL_ICONS: Record<string, string> = {
  general: `<svg ${PS}><circle cx="12" cy="12" r="3"/><path d="M12 3.5v2.2M12 18.3v2.2M3.5 12h2.2M18.3 12h2.2M6 6l1.6 1.6M16.4 16.4 18 18M6 18l1.6-1.6M16.4 7.6 18 6"/></svg>`,
  menus: `<svg ${PS}><rect x="3.5" y="4.5" width="17" height="15" rx="2"/><path d="M3.5 9h17M7 6.8h.01M10 6.8h.01"/></svg>`,
  agents: `<svg ${PS}><rect x="5" y="8" width="14" height="10.5" rx="3"/><path d="M12 8V5M9.5 12.5h.01M14.5 12.5h.01M9.5 15.5h5"/><circle cx="12" cy="4" r="1"/></svg>`,
  providers: `<svg ${PS}><path d="M12 3.5 19.5 7.7v8.6L12 20.5 4.5 16.3V7.7z"/><path d="M4.5 7.7 12 12l7.5-4.3M12 12v8.5"/></svg>`,
};
const FOLD_ICON = `<span class="icon" style="width:16px;height:16px" aria-hidden="true"><svg ${PS}><rect x="3.5" y="4.5" width="17" height="15" rx="2"/><path d="M9 4.5v15M15.5 10l-2 2 2 2"/></svg></span>`;
const RAIL_KEY = 'formcite.prefsRailCollapsed';
const railIcon = (id: string, size: number): string => (RAIL_ICONS[id] ? `<span class="icon" style="width:${size}px;height:${size}px" aria-hidden="true">${RAIL_ICONS[id]}</span>` : icon(id === 'appearance' ? 'sliders' : id === 'network' ? 'link' : 'library', size));

interface PrSection { id: string; label: string; body: string }

function section(s: PrSection): string {
  return `<section class="fc-pr-sec" data-sec="${s.id}" id="fc-pr-p-${s.id}" role="tabpanel" aria-labelledby="fc-pr-t-${s.id}">
    <h3 class="fc-pr-sechead"><button type="button" class="fc-pr-secfold" data-act="card" aria-expanded="true" aria-controls="fc-pr-b-${s.id}"><span class="fc-pr-secicon">${railIcon(s.id, 16)}</span><span class="fc-pr-seclabel">${s.label}</span>${icon('chevronDown', 14)}</button></h3>
    <div class="fc-pr-secbody" id="fc-pr-b-${s.id}">${s.body}</div>
  </section>`;
}

const group = (label: string, body: string): string => `<div class="fc-pr-group"><h4 class="fc-pr-glabel">${label}</h4>${body}</div>`;

function shell(withMenus: boolean): string {
  const themes = themeOptions().map((t) => `<option value="${escapeHtml(t.id)}">${escapeHtml(t.label)}</option>`).join('');
  const sections: PrSection[] = [
    { id: 'general', label: 'General', body: group('Startup', `
      <div class="fc-pr-row" data-row="home"><div class="fc-pr-text"><span class="fc-pr-label">Show Home at launch</span><span class="fc-pr-hint">Off opens FormCite on Items.</span></div>${SWITCH}</div>
      <p class="fc-pr-note">Home holds the ways to add references and the library at a glance. Open it at any time from the side panel or with the Home command.</p>
      <div class="fc-pr-row" data-row="menu-entry" hidden><div class="fc-pr-text"><span class="fc-pr-label">Add to the applications menu (AppImage)</span><span class="fc-pr-hint">Off removes FormCite's entry and keeps it out.</span></div>${SWITCH}</div>`) },
    { id: 'appearance', label: 'Appearance', body: group('Theme', `
      <div class="fc-pr-row" data-row="mode"><label class="fc-pr-label" for="fc-pr-theme">Theme</label><select class="fc-pr-input" id="fc-pr-theme">${themes}</select><span class="fc-pr-hint" data-role="mode-hint"></span></div>
      ${themeGrid('dark', 'Dark theme', DARK_THEMES)}
      ${themeGrid('light', 'Light theme', LIGHT_THEMES)}
      ${themeList()}
      <div class="fc-pr-row"><label class="fc-pr-label" for="fc-pr-accent">Accent color</label><input class="fc-pr-color" id="fc-pr-accent" type="color"></div>`)
      + group('Interface size', SCALE_ROWS)
      + group('Details pane', '<div class="fc-pref-slot" data-slot="detail"></div>') },
    { id: 'network', label: 'Network', body: group('Lookups', `
      <p class="fc-pr-note">FormCite connects to nothing unless you or an agent asks for a lookup. Every call is listed below.</p>
      <div class="fc-pr-row" data-row="master"><div class="fc-pr-text"><span class="fc-pr-label">Allow network lookups</span><span class="fc-pr-hint" data-role="master-hint"></span></div>${SWITCH}</div>
      <div class="fc-pr-services" data-role="services"><p class="fc-pr-empty" data-role="services-empty"></p></div>
      <div class="fc-pr-row"><label class="fc-pr-label" for="fc-pr-contact">Contact address</label><input class="fc-pr-input" id="fc-pr-contact" type="email" autocomplete="off" placeholder="you@example.org" spellcheck="false"></div>
      <p class="fc-pr-hint fc-pr-line" data-role="contact-hint">Sent to the services that ask for a contact, and nowhere else.</p>`)
      + group('Recent calls', `
      <div class="fc-pr-row"><span class="fc-pr-label">The last ${LOG_ROWS} calls</span><button type="button" class="fc-btn" data-act="log-refresh">Refresh</button></div>
      <ul class="fc-pr-log" data-role="log" aria-label="Recent network calls">${LOG_SLOTS}</ul>
      <p class="fc-pr-error" data-role="net-error" role="alert"></p>`) },
    { id: 'libraries', label: 'Libraries', body: group('Libraries in the data folder', `
      <div class="fc-pr-libs" data-role="libs"><p class="fc-pr-empty" data-role="libs-empty"></p></div>
      <form class="fc-pr-row" data-role="lib-form"><input class="fc-pr-input" type="text" name="name" placeholder="New library name" aria-label="New library name" autocomplete="off"><button type="submit" class="fc-btn">Create</button></form>
      <p class="fc-pr-error" data-role="lib-error" role="alert"></p>`) },
    ...(withMenus ? [{ id: 'menus', label: 'Titlebar', body: group('Window frame', `
      <div class="fc-pr-row" data-row="menus"><div class="fc-pr-text"><span class="fc-pr-label">Use the desktop's titlebar</span><span class="fc-pr-hint">Also View, Use the Desktop's Titlebar.</span></div>${SWITCH}</div>
      <p class="fc-pr-note">Off draws FormCite's own titlebar, with the menus in it. On gives the window your desktop's titlebar, and the menus move to a row of their own under it.</p>`) }] : []),
    { id: 'agents', label: 'Agents', body: group('Dock', `
      <div class="fc-pr-row" data-row="dock"><div class="fc-pr-text"><span class="fc-pr-label">Show the agent dock</span><span class="fc-pr-hint">Also the agent button at the top right, View, Agent Dock, or ${isMac ? 'Cmd' : 'Ctrl'}+J.</span></div>${SWITCH}</div>
      <p class="fc-pr-note">The dock holds the agent terminals beside your library. Apps that ask to use the library are answered under Connections.</p>
      <div class="fc-pr-row" data-row="tour"><div class="fc-pr-text"><span class="fc-pr-label">Agent dock tour</span><span class="fc-pr-hint" data-role="tour-hint">Shown once, the first time the dock opens.</span></div><button type="button" class="fc-btn" data-act="tour">Show agent dock tour again</button></div>`) },
    { id: 'providers', label: 'Providers', body: group('Language model providers', '<div class="fc-pref-slot" data-slot="providers"></div>') },
  ];
  const tabs = sections.map((s) => `<button type="button" class="cv-prefs-railtab" role="tab" id="fc-pr-t-${s.id}" aria-controls="fc-pr-p-${s.id}" aria-selected="false" tabindex="-1" title="${s.label}" data-go="${s.id}"><span class="cv-prefs-tabicon">${railIcon(s.id, 18)}</span><span class="cv-prefs-tablabel">${s.label}</span></button>`).join('');
  return `
<div class="cv-prefs-scrim" hidden>
  <div class="cv-prefs-dlg fc-pr" role="dialog" aria-modal="true" aria-labelledby="fc-pr-title" tabindex="-1">
    <div class="cv-prefs-rail"><nav class="cv-prefs-nav" role="tablist" aria-label="Preference sections" aria-orientation="vertical">${tabs}</nav><button type="button" class="cv-prefs-fold" data-act="fold" aria-expanded="true">${FOLD_ICON}</button></div>
    <svg class="cv-prefs-wire" aria-hidden="true"><path class="cv-prefs-wire-shade"></path><path class="cv-prefs-wire-line"></path></svg>
    <span class="cv-prefs-port" aria-hidden="true"></span>
    <header class="cv-prefs-head"><span class="cv-prefs-headicon">${icon('settings', 16)}</span><h2 class="cv-prefs-title" id="fc-pr-title">Preferences</h2><button type="button" class="cv-prefs-close" data-act="close" title="Close" aria-label="Close preferences">${icon('close', 16)}</button></header>
    <div class="cv-prefs-pages">${sections.map(section).join('')}</div>
    <footer class="cv-prefs-foot"><button type="button" class="fc-btn is-primary" data-act="done">Done</button></footer>
  </div>
</div>`;
}

function serviceRow(s: NetService): HTMLElement {
  const row = el(`<div class="fc-pr-service"><div class="fc-pr-text"><span class="fc-pr-label" data-f="name"></span><span class="fc-pr-hint" data-f="host"></span><span class="fc-pr-hint" data-f="purpose"></span></div>${SWITCH}</div>`);
  const input = q<HTMLInputElement>(row, 'input');
  input.setAttribute('aria-label', s.name);
  return row;
}

function libRow(l: LibraryInfo): HTMLElement {
  const row = el('<div class="fc-pr-lib"><div class="fc-pr-text"><span class="fc-pr-label" data-f="name"></span><span class="fc-pr-hint" data-f="root"></span></div><span class="fc-pr-badge" data-f="badge"></span><button type="button" class="fc-btn" data-act="use">Switch</button></div>');
  row.dataset.name = l.name;
  return row;
}

export interface PrefsDialog {
  open(section?: string): void;
  close(): void;
  isOpen(): boolean;
}

let dialog: PrefsDialog | null = null;

export function openPreferences(section?: string): void {
  dialog?.open(section);
}

function pressOpeners(on: boolean): void {
  for (const b of document.querySelectorAll<HTMLElement>('[data-prefs-open]')) if (b.getAttribute('aria-expanded') !== String(on)) b.setAttribute('aria-expanded', String(on));
}

function mountDialog(scrim: HTMLElement, onOpen: () => void): PrefsDialog {
  const frame = q<HTMLElement>(scrim, '.cv-prefs-dlg');
  const rail = q<HTMLElement>(frame, '.cv-prefs-rail');
  const nav = q<HTMLElement>(frame, '.cv-prefs-nav');
  const head = q<HTMLElement>(frame, '.cv-prefs-head');
  const pages = q<HTMLElement>(frame, '.cv-prefs-pages');
  const fold = q<HTMLButtonElement>(frame, '.cv-prefs-fold');
  const port = q<HTMLElement>(frame, '.cv-prefs-port');
  const shade = q<SVGPathElement>(frame, '.cv-prefs-wire-shade');
  const line = q<SVGPathElement>(frame, '.cv-prefs-wire-line');
  const tabs = Array.from(nav.querySelectorAll<HTMLButtonElement>('.cv-prefs-railtab'));
  const secs = Array.from(frame.querySelectorAll<HTMLElement>('.fc-pr-sec'));
  let shown = '';
  let wireRaf = 0;
  let wireD = '';
  let portY = -1;
  let lastFocus: HTMLElement | null = null;
  const closing = (): boolean => scrim.classList.contains('is-closing');
  const isOpen = (): boolean => !scrim.hidden && !closing();

  const drawWire = (): void => {
    if (scrim.hidden) return;
    const F = frame.getBoundingClientRect();
    const tab = tabs.find((t) => t.dataset.go === shown);
    if (!F.width || !tab) return;
    const N = nav.getBoundingClientRect();
    let T = tab.getBoundingClientRect();
    if (T.top < N.top || T.bottom > N.bottom) {
      nav.scrollTop += T.top < N.top ? T.top - N.top - 6 : T.bottom - N.bottom + 6;
      T = tab.getBoundingClientRect();
    }
    const R = rail.getBoundingClientRect();
    const H = head.getBoundingClientRect();
    const toY = Math.round(H.bottom - F.top);
    const fromX = Math.round(T.right - F.left);
    const fromY = Math.round(T.top - F.top + T.height / 2);
    const edge = R.right - F.left;
    const trunk = Math.round(edge - edge * 0.45);
    const dy = toY - fromY;
    const r = 10;
    const dir = dy > 0 ? 1 : -1;
    const d = Math.abs(dy) < 2 * r
      ? `M ${fromX} ${fromY} H ${trunk} V ${toY} H -7`
      : `M ${fromX} ${fromY} H ${trunk - r} a ${r} ${r} 0 0 ${dir > 0 ? 1 : 0} ${r} ${dir * r} V ${toY - dir * r} a ${r} ${r} 0 0 ${dir > 0 ? 0 : 1} ${r} ${dir * r} H -7`;
    if (d !== wireD) { wireD = d; shade.setAttribute('d', d); line.setAttribute('d', d); }
    if (toY !== portY) { portY = toY; port.style.transform = `translateY(${toY}px)`; }
  };
  const queueWire = (): void => {
    if (wireRaf) return;
    wireRaf = requestAnimationFrame(() => { wireRaf = 0; drawWire(); });
  };

  let spyRaf = 0;
  let spyMuted = 0;
  const mark = (id: string): void => {
    if (id === shown || !secs.some((s) => s.dataset.sec === id)) return;
    shown = id;
    for (const t of tabs) {
      const on = t.dataset.go === id;
      setClass(t, 'is-active', on);
      if (t.getAttribute('aria-selected') !== String(on)) t.setAttribute('aria-selected', String(on));
      const index = on ? 0 : -1;
      if (t.tabIndex !== index) t.tabIndex = index;
    }
    for (const s of secs) setClass(s, 'is-current', s.dataset.sec === id);
    queueWire();
  };
  const spy = (): void => {
    spyRaf = 0;
    if (!pages.clientHeight || performance.now() < spyMuted) return;
    const edge = pages.getBoundingClientRect().top + 24;
    let best = '';
    if (pages.scrollHeight > pages.clientHeight + 4 && pages.scrollTop + pages.clientHeight >= pages.scrollHeight - 2) best = secs[secs.length - 1]?.dataset.sec ?? '';
    else for (const s of secs) if (!best || s.getBoundingClientRect().top <= edge) best = s.dataset.sec ?? best;
    if (best) mark(best);
  };
  const queueSpy = (): void => { if (!spyRaf) spyRaf = requestAnimationFrame(spy); };
  const foldCard = (sec: HTMLElement, folded: boolean): void => {
    setClass(sec, 'is-folded', folded);
    setHidden(q(sec, '.fc-pr-secbody'), folded);
    q(sec, '.fc-pr-secfold').setAttribute('aria-expanded', String(!folded));
    queueWire();
    queueSpy();
  };
  const show = (id: string, smooth = true): void => {
    const sec = secs.find((s) => s.dataset.sec === id);
    if (!sec) return;
    spyMuted = performance.now() + 700;
    mark(id);
    if (sec.classList.contains('is-folded')) foldCard(sec, false);
    const top = sec.getBoundingClientRect().top - pages.getBoundingClientRect().top + pages.scrollTop - 12;
    pages.scrollTo({ top, behavior: smooth && !window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'smooth' : 'auto' });
  };
  pages.addEventListener('scroll', queueSpy, { passive: true });
  pages.addEventListener('click', (ev) => {
    const card = ev.target instanceof Element ? ev.target.closest('[data-act="card"]')?.closest<HTMLElement>('.fc-pr-sec') : null;
    if (card) foldCard(card, !card.classList.contains('is-folded'));
  });
  const spot = movableDialog(frame, head, 'formcite.dialogSpots', 'preferences');
  nav.addEventListener('click', (ev) => {
    const tab = ev.target instanceof Element ? ev.target.closest<HTMLButtonElement>('.cv-prefs-railtab') : null;
    if (tab?.dataset.go) show(tab.dataset.go);
  });
  nav.addEventListener('keydown', (ev) => {
    const at = tabs.findIndex((t) => t.dataset.go === shown);
    const next = ev.key === 'ArrowDown' ? at + 1 : ev.key === 'ArrowUp' ? at - 1 : ev.key === 'Home' ? 0 : ev.key === 'End' ? tabs.length - 1 : null;
    if (next === null) return;
    ev.preventDefault();
    const tab = tabs[(next + tabs.length) % tabs.length];
    show(tab.dataset.go ?? '');
    tab.focus();
  });

  let collapsed = false;
  try { collapsed = localStorage.getItem(RAIL_KEY) === '1'; } catch { collapsed = false; }
  const paintRail = (): void => {
    setClass(frame, 'is-rail-collapsed', collapsed);
    const label = collapsed ? 'Expand tabs' : 'Collapse tabs';
    setTitle(fold, label);
    if (fold.getAttribute('aria-label') !== label) fold.setAttribute('aria-label', label);
    if (fold.getAttribute('aria-expanded') !== String(!collapsed)) fold.setAttribute('aria-expanded', String(!collapsed));
  };
  fold.addEventListener('click', () => {
    collapsed = !collapsed;
    try { localStorage.setItem(RAIL_KEY, collapsed ? '1' : '0'); } catch (e) { console.error('[prefs] rail save failed:', e); }
    paintRail();
    queueWire();
  });
  paintRail();

  const focusables = (): HTMLElement[] => Array.from(frame.querySelectorAll<HTMLElement>('button, input, select, textarea, [tabindex]'))
    .filter((n) => n.tabIndex >= 0 && !(n as HTMLButtonElement).disabled && n.getClientRects().length > 0);
  const finish = (): void => { setClass(scrim, 'is-closing', false); setHidden(scrim, true); };
  const close = (): void => {
    if (!isOpen()) return;
    setClass(scrim, 'is-closing', true);
    pressOpeners(false);
    const back = lastFocus;
    lastFocus = null;
    if (scrim.contains(document.activeElement)) (document.activeElement as HTMLElement).blur();
    if (back?.isConnected) back.focus({ preventScroll: true });
    if (scrim.getAnimations().length === 0) finish();
  };
  const open = (section?: string): void => {
    if (isOpen()) { if (section) show(section); queueWire(); return; }
    if (closing()) setClass(scrim, 'is-closing', false);
    else lastFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    setHidden(scrim, false);
    spot.place();
    if (section) show(section, false);
    pressOpeners(true);
    onOpen();
    (tabs.find((t) => t.dataset.go === shown) ?? frame).focus({ preventScroll: true });
    queueWire();
  };

  scrim.addEventListener('animationend', (ev) => { if (ev.target === scrim && closing()) finish(); });
  scrim.addEventListener('pointerdown', (ev) => { if (ev.target === scrim) close(); });
  scrim.addEventListener('keydown', (ev) => {
    ev.stopPropagation();
    if (ev.key === 'Escape' || (ev.key === ',' && (isMac ? ev.metaKey : ev.ctrlKey))) { ev.preventDefault(); close(); return; }
    if (ev.key !== 'Tab' || ev.altKey || ev.ctrlKey || ev.metaKey) return;
    const list = focusables();
    const first = list[0];
    const last = list[list.length - 1];
    const at = document.activeElement;
    if (!first || !last) { ev.preventDefault(); frame.focus(); return; }
    if (ev.shiftKey && (at === first || at === frame || !frame.contains(at))) { ev.preventDefault(); last.focus(); }
    else if (!ev.shiftKey && (at === last || !frame.contains(at))) { ev.preventDefault(); first.focus(); }
  });
  document.addEventListener('focusin', (ev) => {
    if (isOpen() && ev.target instanceof Element && !scrim.contains(ev.target) && !ev.target.closest('.fc-dd-pop')) frame.focus({ preventScroll: true });
  });
  q(frame, '[data-act="close"]').addEventListener('click', close);
  q(frame, '[data-act="done"]').addEventListener('click', close);
  new ResizeObserver(queueWire).observe(frame);
  window.addEventListener('resize', queueWire);
  mark(secs[0]?.dataset.sec ?? '');
  return { open, close, isOpen };
}

function mountShellSwitches(root: HTMLElement): void {
  const rows: Array<[string, ShellPref]> = [['home', 'homeAtLaunch'], ['menus', 'desktopTitlebar'], ['dock', 'dockShown']];
  const boxes = new Map<ShellPref, HTMLInputElement>();
  for (const [row, pref] of rows) {
    const box = root.querySelector<HTMLInputElement>(`[data-row="${row}"] input`);
    if (!box) continue;
    box.setAttribute('aria-label', q(root, `[data-row="${row}"] .fc-pr-label`).textContent ?? '');
    setChecked(box, shellPref(pref));
    box.addEventListener('change', () => setShellPref(pref, box.checked));
    boxes.set(pref, box);
  }
  onShellPref((pref, on) => { const box = boxes.get(pref); if (box) setChecked(box, on); });
  setHidden(q(root, '[data-row="tour"]'), onAndroid());
  q(root, '[data-act="tour"]').addEventListener('click', () => {
    if (!showDockTourAgain(() => dialog?.close())) setText(q(root, '[data-role="tour-hint"]'), 'It starts the next time you open the agent dock.');
  });
  const entryRow = root.querySelector<HTMLElement>('[data-row="menu-entry"]');
  const entryBox = entryRow?.querySelector<HTMLInputElement>('input');
  if (!entryRow || !entryBox) return;
  entryBox.setAttribute('aria-label', q(entryRow, '.fc-pr-label').textContent ?? '');
  const showEntry = (s: EntryStatus | null): void => {
    setHidden(entryRow, !s?.appimage);
    if (s) setChecked(entryBox, s.enabled);
  };
  void entryStatus().then(showEntry);
  entryBox.addEventListener('change', () => { void setEntry(entryBox.checked).then(() => entryStatus()).then(showEntry); });
}

export function mountPreferences(engine: Engine): void {
  if (dialog) return;
  const scrim = el(shell(desktopLinux()));
  (document.getElementById('overlay-root') ?? document.body).append(scrim);
  const root = q<HTMLElement>(scrim, '.fc-pr');
  const providers = mountProviderPrefs(q<HTMLElement>(root, '.fc-pref-slot[data-slot="providers"]'));
  dialog = mountDialog(scrim, () => {
    showAppearance();
    void loadNetwork();
    void loadLibraries();
    providers.load();
  });
  mountShellSwitches(root);
  mountInterfaceSize(root);
  mountDetailPrefs(q<HTMLElement>(root, '.fc-pref-slot[data-slot="detail"]'), engine);
  const theme = q<HTMLSelectElement>(root, '#fc-pr-theme');
  const accent = q<HTMLInputElement>(root, '#fc-pr-accent');
  const master = q<HTMLInputElement>(root, '[data-row="master"] input');
  const masterHint = q(root, '[data-role="master-hint"]');
  const services = q(root, '[data-role="services"]');
  const servicesEmpty = q(root, '[data-role="services-empty"]');
  const contact = q<HTMLInputElement>(root, '#fc-pr-contact');
  const contactHint = q(root, '[data-role="contact-hint"]');
  const logRows = Array.from(root.querySelectorAll<HTMLElement>('.fc-pr-log-row'));
  const netError = q(root, '[data-role="net-error"]');
  const libs = q(root, '[data-role="libs"]');
  const libsEmpty = q(root, '[data-role="libs-empty"]');
  const libForm = q<HTMLFormElement>(root, '[data-role="lib-form"]');
  const libName = q<HTMLInputElement>(libForm, 'input');
  const libCreate = q<HTMLButtonElement>(libForm, 'button');
  const libError = q(root, '[data-role="lib-error"]');
  const CONTACT_HINT = contactHint.textContent ?? '';
  let current = '';
  let net: NetOverview | null = null;

  const busy = (section: string): (() => void) => {
    const node = q(root, `[data-sec="${section}"]`);
    return delayedIndicator(() => setClass(node, 'is-busy', true), () => setClass(node, 'is-busy', false));
  };

  const modeHint = q(root, '[data-role="mode-hint"]');
  const list = q<HTMLElement>(root, '.fc-theme-list');
  const rows = Array.from(list.querySelectorAll<HTMLElement>('.fc-theme-row'));
  const showAppearance = (mode: string = currentAppearance().theme): void => {
    const a = currentAppearance();
    setValue(theme, mode);
    setValue(accent, a.accent);
    const look = readLook();
    for (const b of root.querySelectorAll<HTMLElement>('.fc-theme-pick')) {
      const on = String(b.dataset.v === (b.dataset.kind === 'dark' ? look.dark : look.light));
      if (b.getAttribute('aria-checked') !== on) b.setAttribute('aria-checked', on);
    }
    const shown = shownTheme(mode);
    for (const r of rows) {
      const on = String(r.dataset.kind === shown.kind && r.dataset.v === shown.id);
      if (r.getAttribute('aria-selected') !== on) r.setAttribute('aria-selected', on);
    }
    setText(modeHint, mode === 'system' ? `Following the system (${shown.kind})` : '');
    const on = rows.find((r) => r.getAttribute('aria-selected') === 'true');
    if (on && list.clientHeight > 0 && (on.offsetTop < list.scrollTop || on.offsetTop + on.offsetHeight > list.scrollTop + list.clientHeight)) list.scrollTop = on.offsetTop - (list.clientHeight - on.offsetHeight) / 2;
  };
  const pickRow = (r: HTMLElement): void => {
    const kind = r.dataset.kind === 'light' ? 'light' : 'dark';
    const id = r.dataset.v ?? 'default';
    setLook(kind === 'dark' ? { dark: id } : { light: id });
    chooseTheme(engine, kind);
    showAppearance(kind);
  };
  root.addEventListener('click', (ev) => {
    const r = (ev.target as Element).closest<HTMLElement>('.fc-theme-row');
    if (r) { pickRow(r); return; }
    const b = (ev.target as Element).closest<HTMLElement>('.fc-theme-pick');
    if (!b || !b.dataset.v) return;
    setLook(b.dataset.kind === 'dark' ? { dark: b.dataset.v } : { light: b.dataset.v });
    showAppearance();
  });
  list.addEventListener('keydown', (ev) => {
    if (ev.key !== 'ArrowDown' && ev.key !== 'ArrowUp') return;
    ev.preventDefault();
    const at = rows.findIndex((r) => r.getAttribute('aria-selected') === 'true');
    const next = rows[Math.max(0, Math.min(rows.length - 1, at + (ev.key === 'ArrowDown' ? 1 : -1)))];
    pickRow(next);
  });
  onSystemKind(() => showAppearance());

  const showNetwork = (n: NetOverview): void => {
    net = n;
    setChecked(master, n.enabled);
    setText(masterHint, n.forced_offline ? 'Held off by the FORMCITE_OFFLINE setting of this computer.' : n.enabled ? 'On. Individual services can still be turned off below.' : 'Off. No lookup will run.');
    setDisabled(master, n.forced_offline);
    const fill = (node: HTMLElement, s: NetService): void => {
      setText(q(node, '[data-f="name"]'), s.name);
      setText(q(node, '[data-f="host"]'), s.host);
      setText(q(node, '[data-f="purpose"]'), s.purpose);
      const input = q<HTMLInputElement>(node, 'input');
      setChecked(input, s.enabled);
      setDisabled(input, !n.enabled || n.forced_offline);
    };
    patchList(services, n.services, {
      key: (s) => s.name,
      create: (s) => { const node = serviceRow(s); fill(node, s); return node; },
      update: fill,
    });
    setText(servicesEmpty, n.services.length === 0 ? 'No services are declared.' : '');
    setValue(contact, n.contact ?? '');
  };

  const showLog = (entries: Awaited<ReturnType<typeof prefs.log>>): void => {
    logRows.forEach((row, i) => {
      const e = entries[i];
      const d = e ? describeEntry(e) : { when: '', what: i === 0 ? 'No calls yet.' : '', result: '' };
      setText(row.children[0], d.when);
      setText(row.children[1], d.what);
      setText(row.children[2], d.result);
      setTitle(row, e ? `${d.when}\n${d.what}\n${d.result}` : '');
      setClass(row, 'is-error', !!e && (e.error !== null || (e.status !== null && e.status >= 400)));
    });
  };

  const showLibraries = (list: LibraryInfo[]): void => {
    const fill = (node: HTMLElement, l: LibraryInfo): void => {
      setText(q(node, '[data-f="name"]'), l.name);
      setText(q(node, '[data-f="root"]'), l.root);
      const isCurrent = l.name === current;
      setText(q(node, '[data-f="badge"]'), isCurrent ? 'Current' : '');
      setClass(node, 'is-current', isCurrent);
      setDisabled(q<HTMLButtonElement>(node, 'button'), isCurrent);
    };
    patchList(libs, list, {
      key: (l) => l.name,
      create: (l) => { const node = libRow(l); fill(node, l); return node; },
      update: fill,
    });
    setText(libsEmpty, list.length === 0 ? 'No libraries yet.' : '');
  };

  const loadNetwork = async (): Promise<void> => {
    const done = busy('network');
    try {
      await loadWindowKey();
      const [n, log] = await Promise.all([prefs.network(), prefs.log()]);
      showNetwork(n);
      showLog(log);
      setText(netError, '');
    } catch (e) {
      setText(netError, e instanceof Error ? e.message : String(e));
    } finally { done(); }
  };

  const loadLibraries = async (): Promise<void> => {
    const done = busy('libraries');
    try {
      await loadWindowKey();
      const [list, cur] = await Promise.all([prefs.libraries(), prefs.currentLibrary()]);
      current = cur.name;
      showLibraries(list);
      setText(libError, '');
    } catch (e) {
      setText(libError, e instanceof Error ? e.message : String(e));
    } finally { done(); }
  };

  const write = async (box: HTMLInputElement, task: () => Promise<NetOverview>): Promise<void> => {
    const want = box.checked;
    const done = busy('network');
    try {
      showNetwork(await task());
      setText(netError, '');
    } catch (e) {
      setChecked(box, !want);
      setText(netError, e instanceof Error ? e.message : String(e));
    } finally { done(); }
  };

  const saveContact = async (): Promise<void> => {
    const text = contact.value;
    if (!validContact(text)) { setText(contactHint, 'That is not an email address.'); setClass(contactHint, 'is-bad', true); return; }
    if (net && (net.contact ?? '') === text.trim()) { setText(contactHint, CONTACT_HINT); setClass(contactHint, 'is-bad', false); return; }
    try {
      showNetwork(await prefs.contact(text));
      setText(contactHint, CONTACT_HINT);
      setClass(contactHint, 'is-bad', false);
    } catch (e) {
      setText(contactHint, e instanceof Error ? e.message : String(e));
      setClass(contactHint, 'is-bad', true);
    }
  };

  theme.addEventListener('change', () => chooseTheme(engine, theme.value));
  accent.addEventListener('input', () => chooseAccent(accent.value));
  master.addEventListener('change', () => { void write(master, () => prefs.switchNetwork(master.checked)); });
  services.addEventListener('change', (ev) => {
    const box = ev.target as HTMLInputElement;
    const row = box.closest<HTMLElement>('.fc-pr-service');
    if (!row?.dataset.key) return;
    void write(box, () => prefs.switchService(row.dataset.key ?? '', box.checked));
  });
  contact.addEventListener('blur', () => { void saveContact(); });
  contact.addEventListener('keydown', (ev) => { if (ev.key === 'Enter') { ev.preventDefault(); void saveContact(); } });
  q(root, '[data-act="log-refresh"]').addEventListener('click', () => { void loadNetwork(); });

  libs.addEventListener('click', (ev) => {
    const btn = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-act="use"]');
    const row = btn?.closest<HTMLElement>('.fc-pr-lib');
    if (!btn || !row?.dataset.name) return;
    const name = row.dataset.name;
    void (async () => {
      const done = busy('libraries');
      try {
        await prefs.useLibrary(name);
        current = name;
        await loadLibraries();
        engine.library.librarySwitched();
      } catch (e) {
        setText(libError, e instanceof Error ? e.message : String(e));
      } finally { done(); }
    })();
  });

  libForm.addEventListener('submit', (ev) => {
    ev.preventDefault();
    const name = libName.value.trim();
    if (!name) { setText(libError, 'Give the library a name.'); return; }
    setDisabled(libCreate, true);
    void (async () => {
      try {
        await prefs.createLibrary(name);
        libName.value = '';
        setText(libError, '');
        await loadLibraries();
      } catch (e) {
        setText(libError, e instanceof Error ? e.message : String(e));
      } finally { setDisabled(libCreate, false); }
    })();
  });

  engine.events.on('theme:changed', (id) => showAppearance(id));
  showAppearance();
}
