import type { Engine } from '../engine';
import {
  LOG_ROWS, chooseAccent, chooseTheme, currentAppearance, describeEntry, prefs, themeOptions, validContact,
} from '../engine/preferences';
import type { LibraryInfo, NetOverview, NetService } from '../io/preferences';
import { delayedIndicator, el, escapeHtml, mountOnce, patchList, q, setChecked, setClass, setDisabled, setText, setValue } from './dom';
import { icon } from './icons';
import { loadWindowKey } from '../io/window-key';
import { DARK_THEMES, LIGHT_THEMES, readLook, setLook, type ThemeEntry } from './themes';

const SWITCH = '<label class="fc-pr-switch"><input type="checkbox" role="switch"><span class="fc-pr-knob" aria-hidden="true"></span></label>';

const LOG_SLOTS = Array.from({ length: LOG_ROWS }, () => '<li class="fc-pr-log-row"><span class="fc-pr-log-when"></span><span class="fc-pr-log-what"></span><span class="fc-pr-log-res"></span></li>').join('');

function themeGrid(kind: 'dark' | 'light', label: string, list: ThemeEntry[]): string {
  const picks = list.map((t) => `<button type="button" class="fc-theme-pick" role="radio" aria-checked="false" data-kind="${kind}" data-v="${escapeHtml(t.id)}"><span class="fc-swatch" data-${kind}="${escapeHtml(t.id)}" aria-hidden="true"><span class="fc-swatch-bar"></span><span class="fc-swatch-line"></span></span><span class="fc-theme-name">${escapeHtml(t.label)}</span></button>`).join('');
  return `<div class="fc-pr-themes"><span class="fc-pr-label">${label}</span><div class="fc-theme-grid" role="radiogroup" aria-label="${label}" data-grid="${kind}">${picks}</div><span class="fc-pr-hint">Used whenever the appearance is ${kind}.</span></div>`;
}

function shell(): string {
  const themes = themeOptions().map((t) => `<option value="${escapeHtml(t.id)}">${escapeHtml(t.label)}</option>`).join('');
  return `
<div class="fc-pr">
  <section class="fc-pr-sec" data-sec="appearance" aria-labelledby="fc-pr-h-app">
    <h3 class="fc-section-head" id="fc-pr-h-app">${icon('sliders', 14)}<span>Appearance</span></h3>
    <div class="fc-pr-row"><label class="fc-pr-label" for="fc-pr-theme">Theme</label><select class="fc-pr-input" id="fc-pr-theme">${themes}</select></div>
    ${themeGrid('dark', 'Dark theme', DARK_THEMES)}
    ${themeGrid('light', 'Light theme', LIGHT_THEMES)}
    <div class="fc-pr-row"><label class="fc-pr-label" for="fc-pr-accent">Accent color</label><input class="fc-pr-color" id="fc-pr-accent" type="color"></div>
  </section>
  <section class="fc-pr-sec" data-sec="network" aria-labelledby="fc-pr-h-net">
    <h3 class="fc-section-head" id="fc-pr-h-net">${icon('link', 14)}<span>Network</span></h3>
    <p class="fc-pr-note">FormCite connects to nothing unless you or an agent asks for a lookup. Every call is listed below.</p>
    <div class="fc-pr-row" data-row="master"><div class="fc-pr-text"><span class="fc-pr-label">Allow network lookups</span><span class="fc-pr-hint" data-role="master-hint"></span></div>${SWITCH}</div>
    <div class="fc-pr-services" data-role="services"><p class="fc-pr-empty" data-role="services-empty"></p></div>
    <div class="fc-pr-row"><label class="fc-pr-label" for="fc-pr-contact">Contact address</label><input class="fc-pr-input" id="fc-pr-contact" type="email" autocomplete="off" placeholder="you@example.org" spellcheck="false"></div>
    <p class="fc-pr-hint fc-pr-line" data-role="contact-hint">Sent to the services that ask for a contact, and nowhere else.</p>
    <div class="fc-pr-row"><span class="fc-pr-label">Recent calls</span><button type="button" class="fc-btn" data-act="log-refresh">Refresh</button></div>
    <ul class="fc-pr-log" data-role="log" aria-label="Recent network calls">${LOG_SLOTS}</ul>
    <p class="fc-pr-error" data-role="net-error" role="alert"></p>
  </section>
  <section class="fc-pr-sec" data-sec="libraries" aria-labelledby="fc-pr-h-lib">
    <h3 class="fc-section-head" id="fc-pr-h-lib">${icon('library', 14)}<span>Libraries</span></h3>
    <div class="fc-pr-libs" data-role="libs"><p class="fc-pr-empty" data-role="libs-empty"></p></div>
    <form class="fc-pr-row" data-role="lib-form"><input class="fc-pr-input" type="text" name="name" placeholder="New library name" aria-label="New library name" autocomplete="off"><button type="submit" class="fc-btn">Create</button></form>
    <p class="fc-pr-error" data-role="lib-error" role="alert"></p>
  </section>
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

export function mountPreferences(engine: Engine, host: HTMLElement): void {
  mountOnce(host, shell());
  const root = q<HTMLElement>(host, '.fc-pr');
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

  const showAppearance = (): void => {
    const a = currentAppearance();
    setValue(theme, a.theme);
    setValue(accent, a.accent);
    const look = readLook();
    for (const b of root.querySelectorAll<HTMLElement>('.fc-theme-pick')) {
      const on = String(b.dataset.v === (b.dataset.kind === 'dark' ? look.dark : look.light));
      if (b.getAttribute('aria-checked') !== on) b.setAttribute('aria-checked', on);
    }
  };
  root.addEventListener('click', (ev) => {
    const b = (ev.target as Element).closest<HTMLElement>('.fc-theme-pick');
    if (!b || !b.dataset.v) return;
    setLook(b.dataset.kind === 'dark' ? { dark: b.dataset.v } : { light: b.dataset.v });
    showAppearance();
  });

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

  engine.events.on('theme:changed', (id) => setValue(theme, id));
  engine.library.events.on('view', (view) => {
    if (view !== 'preferences') return;
    showAppearance();
    void loadNetwork();
    void loadLibraries();
  });
  showAppearance();
}
