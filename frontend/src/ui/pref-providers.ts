import { clearProviderKey, listModels, LOCAL_PRESETS, onProviders, readProviders, saveProviders, setAssistant, setProviderKey, type Provider, type ProviderState } from '../io/providers';
import { el, escapeHtml, patchList, q, setChecked, setDisabled, setHidden, setText, setValue } from './dom';

const SWITCH = '<label class="fc-pr-switch"><input type="checkbox" role="switch"><span class="fc-pr-knob" aria-hidden="true"></span></label>';
const errText = (e: unknown): string => (e instanceof Error ? e.message : String(e));

let state: ProviderState | null = null;

function editable(p: Provider): boolean {
  return p.kind === 'custom' || LOCAL_PRESETS.has(p.id);
}

function rowHtml(p: Provider): string {
  const id = `fc-pv-${escapeHtml(p.id)}`;
  return `<div class="fc-pv-row">
    <div class="fc-pv-head"><div class="fc-pr-text"><span class="fc-pr-label" data-f="name"></span><span class="fc-pr-hint" data-f="state"></span></div><button type="button" class="fc-btn" data-act="remove" hidden>Remove</button></div>
    <div class="fc-pr-row"><label class="fc-pr-label" for="${id}-url">Address</label><input class="fc-pr-input" id="${id}-url" data-f="url" type="url" autocomplete="off" spellcheck="false"></div>
    <div class="fc-pr-row"><label class="fc-pr-label" for="${id}-model">Model</label><div class="fc-pv-pair"><input class="fc-pr-input" id="${id}-model" data-f="model" list="${id}-models" autocomplete="off" spellcheck="false" placeholder="Type a model or list them"><datalist id="${id}-models"></datalist><button type="button" class="fc-btn" data-act="models">List Models</button></div></div>
    <div class="fc-pr-row"><label class="fc-pr-label" for="${id}-key">Key</label><div class="fc-pv-pair"><input class="fc-pr-input" id="${id}-key" data-f="key" type="password" autocomplete="off" spellcheck="false"><button type="button" class="fc-btn" data-act="key">Save Key</button><button type="button" class="fc-btn" data-act="unkey">Remove Key</button></div></div>
  </div>`;
}

function update(row: HTMLElement, p: Provider): void {
  if (!state) return;
  const key = state.keys.find((k) => k.id === p.id);
  const ready = state.ready.includes(p.id);
  setText(q(row, '[data-f="name"]'), p.name);
  const said = `${state.providers.active === p.id ? 'In use. ' : ''}${ready ? 'Ready' : 'Not ready'}${key?.present ? `, key ending ${key.last4 ?? 'saved'}` : LOCAL_PRESETS.has(p.id) || p.kind === 'custom' ? '' : ', no key yet'}.`;
  setText(q(row, '[data-f="state"]'), said);
  const url = q<HTMLInputElement>(row, '[data-f="url"]');
  setValue(url, p.base_url);
  if (url.readOnly === editable(p)) url.readOnly = !editable(p);
  setValue(q<HTMLInputElement>(row, '[data-f="model"]'), p.model);
  const keyBox = q<HTMLInputElement>(row, '[data-f="key"]');
  const placeholder = key?.present ? `Saved, ending ${key.last4 ?? ''}`.trim() : 'Paste a key';
  if (keyBox.placeholder !== placeholder) keyBox.placeholder = placeholder;
  setHidden(q(row, '[data-act="unkey"]'), !key?.present);
  setHidden(q(row, '[data-act="remove"]'), p.kind !== 'custom');
}

export function mountProviderPrefs(slot: HTMLElement): { load(): void } {
  slot.append(el(`<div class="fc-pv">
    <div class="fc-pr-row" data-row="assistant"><div class="fc-pr-text"><span class="fc-pr-label">Turn on the Assistant</span><span class="fc-pr-hint">A tab in the agent dock that runs FormCite's own commands with the provider in use.</span></div>${SWITCH}</div>
    <div class="fc-pr-row"><label class="fc-pr-label" for="fc-pv-active">Provider in use</label><select class="fc-pr-input" id="fc-pv-active"></select></div>
    <p class="fc-pr-note">Keys are kept in your system's password store, or, where there is none, sealed in a file only you can read. Each is sent only to the address beside it.</p>
    <div class="fc-pv-list" role="list"></div>
    <form class="fc-pv-add" data-role="add">
      <h5 class="fc-pr-label">Add your own provider (OpenAI-compatible)</h5>
      <input class="fc-pr-input" name="name" placeholder="Name" aria-label="Name" autocomplete="off" required>
      <input class="fc-pr-input" name="url" type="url" placeholder="https://example.org/v1" aria-label="Address" autocomplete="off" spellcheck="false" required>
      <input class="fc-pr-input" name="model" placeholder="Model" aria-label="Model" autocomplete="off" spellcheck="false">
      <input class="fc-pr-input" name="key" type="password" placeholder="Key (optional)" aria-label="Key" autocomplete="off">
      <button type="submit" class="fc-btn">Add</button>
    </form>
    <p class="fc-pr-error" data-role="pv-error" role="alert"></p>
  </div>`));
  const list = q<HTMLElement>(slot, '.fc-pv-list');
  const active = q<HTMLSelectElement>(slot, '#fc-pv-active');
  const assistant = q<HTMLInputElement>(slot, '[data-row="assistant"] input');
  const error = q<HTMLElement>(slot, '[data-role="pv-error"]');
  const add = q<HTMLFormElement>(slot, '[data-role="add"]');
  assistant.setAttribute('aria-label', 'Turn on the Assistant');
  const fail = (e: unknown): void => setText(error, errText(e));
  const ok = (): void => setText(error, '');
  const change = (id: string, patch: Partial<Provider>): void => {
    if (!state) return;
    const next = { ...state.providers, list: state.providers.list.map((p) => (p.id === id ? { ...p, ...patch } : p)) };
    void saveProviders(next).then(ok, fail);
  };

  const draw = (s: ProviderState): void => {
    state = s;
    setChecked(assistant, s.assistant.enabled);
    const opts = s.providers.list.map((p) => `${p.id}\n${p.name}`).join('\n\n');
    if (active.dataset.opts !== opts) {
      active.dataset.opts = opts;
      active.replaceChildren(...s.providers.list.map((p) => { const o = document.createElement('option'); o.value = p.id; o.textContent = p.name; return o; }));
    }
    setValue(active, s.providers.active);
    patchList(list, s.providers.list, {
      key: (p) => p.id,
      create: (p) => { const row = el(rowHtml(p)); row.setAttribute('role', 'listitem'); update(row, p); return row; },
      update,
    });
  };

  list.addEventListener('change', (ev) => {
    const box = ev.target as HTMLInputElement;
    const row = box.closest<HTMLElement>('.fc-pv-row');
    const id = row?.dataset.key;
    if (!id) return;
    if (box.dataset.f === 'url' && !box.readOnly) change(id, { base_url: box.value.trim() });
    if (box.dataset.f === 'model') change(id, { model: box.value.trim() });
  });
  list.addEventListener('click', (ev) => {
    const b = (ev.target as HTMLElement).closest<HTMLButtonElement>('button[data-act]');
    const row = b?.closest<HTMLElement>('.fc-pv-row');
    const id = row?.dataset.key;
    if (!b || !row || !id || !state) return;
    const act = b.dataset.act;
    if (act === 'key') {
      const box = q<HTMLInputElement>(row, '[data-f="key"]');
      if (!box.value.trim()) { box.focus(); return; }
      setDisabled(b, true);
      void setProviderKey(id, box.value).then(() => { box.value = ''; ok(); }, fail).finally(() => setDisabled(b, false));
    } else if (act === 'unkey') {
      void clearProviderKey(id).then(ok, fail);
    } else if (act === 'remove') {
      void saveProviders({ ...state.providers, list: state.providers.list.filter((p) => p.id !== id) }).then(ok, fail);
    } else if (act === 'models') {
      setDisabled(b, true);
      void listModels(id).then((rows) => {
        q<HTMLElement>(row, 'datalist').replaceChildren(...rows.map((m) => { const o = document.createElement('option'); o.value = m.id; return o; }));
        setText(error, rows.length ? '' : 'The provider listed no models; type one instead.');
        q<HTMLInputElement>(row, '[data-f="model"]').focus();
      }, fail).finally(() => setDisabled(b, false));
    }
  });
  active.addEventListener('change', () => { if (state) void saveProviders({ ...state.providers, active: active.value }).then(ok, fail); });
  assistant.addEventListener('change', () => { void setAssistant(assistant.checked).then(ok, fail); });
  add.addEventListener('submit', (ev) => {
    ev.preventDefault();
    if (!state) return;
    const data = new FormData(add);
    const taken = new Set(state.providers.list.map((p) => p.id));
    let n = 1;
    while (taken.has(`custom-${n}`)) n++;
    const id = `custom-${n}`;
    const row: Provider = { id, kind: 'custom', name: String(data.get('name') ?? '').trim(), base_url: String(data.get('url') ?? '').trim(), model: String(data.get('model') ?? '').trim(), key_ref: `provider:${id}` };
    const key = String(data.get('key') ?? '').trim();
    void saveProviders({ ...state.providers, list: [...state.providers.list, row] })
      .then(() => (key ? setProviderKey(id, key) : null))
      .then(() => { add.reset(); ok(); }, fail);
  });
  onProviders(draw);
  return { load: () => { void readProviders().then(ok, fail); } };
}
