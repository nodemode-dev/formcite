import type { Engine } from '../engine';
import { DUP_FIELDS, defaultKeep, differing, fieldText, groupKey, plural, type DupField } from '../engine/review';
import { loadDuplicates, mergeGroup, type DupMember } from '../io/review';
import { delayedIndicator, el, patchList, q, setClass, setHidden, setText } from './dom';
import { OPEN_ITEMS, reviewStart } from './start';
import { toast } from './toast';

interface Group { key: string; members: DupMember[] }

const SHELL = `
<div class="fc-rv fc-rv-dups">
  <div class="fc-rv-bar">
    <span class="fc-rv-summary"></span>
    <div class="fc-rv-bar-act"><button type="button" class="fc-rv-btn" data-act="refresh">Look again</button></div>
  </div>
  <p class="fc-rv-note" role="status" aria-live="polite"></p>
  <div class="fc-rv-list" data-list="groups"></div>
  ${reviewStart('duplicates', 'No duplicates found', 'Items that share a DOI, or a title, year and first creator, show here side by side, so you can keep one and merge the rest into it.', OPEN_ITEMS)}
</div>`;

function memberNode(m: DupMember, name: string): HTMLElement {
  const fields = DUP_FIELDS.map((f) => `<div class="fc-rv-field" data-field="${f.key}"><span class="fc-rv-label">${f.label}</span><span class="fc-rv-value"></span></div>`).join('');
  const n = el(`<div class="fc-rv-member"><label class="fc-rv-pick"><input type="radio" name="${name}" value="${m.id}"><span>Keep this one</span></label>${fields}</div>`);
  return n;
}

function fillMember(n: HTMLElement, m: DupMember, diff: Set<DupField>, keep: boolean): void {
  for (const f of DUP_FIELDS) {
    const box = q(n, `[data-field="${f.key}"]`);
    const text = fieldText(m, f.key);
    const value = q(box, '.fc-rv-value');
    setText(value, text || 'None');
    if (value.title !== text) value.title = text;
    setClass(box, 'is-diff', diff.has(f.key));
  }
  setClass(n, 'is-keep', keep);
  const radio = q<HTMLInputElement>(n, 'input');
  if (radio.checked !== keep) radio.checked = keep;
}

export function mountDuplicates(engine: Engine, host: HTMLElement): void {
  host.append(el(SHELL));
  const root = q(host, '.fc-rv-dups');
  const list = q(root, '[data-list="groups"]');
  const summary = q(root, '.fc-rv-summary');
  const note = q(root, '.fc-rv-note');
  const none = q(root, '.fc-rv-empty');
  const keeps = new Map<string, string>();
  let groups: Group[] = [];
  let loadedOnce = false;
  let token = 0;

  const showNote = (text: string, error = false): void => {
    setText(note, text);
    setClass(note, 'is-error', error);
  };

  const keepOf = (g: Group): string => {
    const have = keeps.get(g.key);
    if (have && g.members.some((m) => m.id === have)) return have;
    const d = defaultKeep(g.members);
    keeps.set(g.key, d);
    return d;
  };

  const fillGroup = (n: HTMLElement, g: Group): void => {
    setClass(n, 'is-gone', false);
    setHidden(q(n, '.fc-rv-gone'), true);
    const diff = differing(g.members);
    const keep = keepOf(g);
    setText(q(n, '.fc-rv-gname'), plural(g.members.length, 'copy', 'copies') + (diff.size ? ` · differs in ${[...diff].map((k) => DUP_FIELDS.find((f) => f.key === k)?.label.toLowerCase()).join(', ')}` : ' · identical'));
    patchList(q(n, '.fc-rv-cols'), g.members, {
      key: (m) => m.id,
      create: (m) => { const c = memberNode(m, 'keep-' + g.key); fillMember(c, m, diff, m.id === keep); return c; },
      update: (c, m) => fillMember(c, m, diff, m.id === keep),
    });
  };

  const groupNode = (g: Group): HTMLElement => {
    const n = el(`<article class="fc-rv-group">
      <div class="fc-rv-ghead"><span class="fc-rv-gname"></span><div class="fc-rv-act"><button type="button" class="fc-rv-btn is-primary" data-act="merge">Merge into the one kept</button></div></div>
      <div class="fc-rv-cols"></div>
      <div class="fc-rv-gone" role="status" hidden><span class="fc-rv-gone-text"></span></div>
    </article>`);
    fillGroup(n, g);
    return n;
  };

  const paint = (): void => {
    setText(summary, groups.length ? plural(groups.length, 'set of duplicates', 'sets of duplicates') : 'No duplicates found');
    const quiet = !!list.querySelector('.is-gone');
    showNote('');
    setHidden(none, groups.length > 0 || quiet || !loadedOnce);
  };

  const render = (): void => {
    patchList(list, groups, { key: (g) => g.key, create: groupNode, update: fillGroup });
    paint();
  };

  const load = async (): Promise<void> => {
    const mine = ++token;
    const done = delayedIndicator(() => { if (!loadedOnce) showNote('Looking for duplicates'); }, () => undefined);
    try {
      const found = await loadDuplicates();
      if (mine !== token) return;
      groups = found.groups.map((members) => ({ key: groupKey(members), members }));
      loadedOnce = true;
      render();
    } catch (e) {
      if (mine === token) showNote((e as Error).message, true);
    } finally {
      done();
    }
  };

  root.addEventListener('change', (ev) => {
    const radio = ev.target as HTMLInputElement;
    const gnode = radio.closest<HTMLElement>('.fc-rv-group');
    const g = groups.find((x) => x.key === gnode?.dataset.key);
    if (!g || !gnode || radio.type !== 'radio') return;
    keeps.set(g.key, radio.value);
    fillGroup(gnode, g);
  });

  root.addEventListener('click', (ev) => {
    const btn = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-act]');
    if (!btn) return;
    if (btn.dataset.act === 'refresh') { void load(); return; }
    const gnode = btn.closest<HTMLElement>('.fc-rv-group');
    const g = groups.find((x) => x.key === gnode?.dataset.key);
    if (!g || !gnode) return;
    const keep = keepOf(g);
    const others = g.members.filter((m) => m.id !== keep).map((m) => m.id);
    const before = groups;
    groups = groups.filter((x) => x.key !== g.key);
    const kept = fieldText(g.members.find((m) => m.id === keep) ?? g.members[0], 'title') || 'Untitled';
    setText(q(gnode, '.fc-rv-gone-text'), `Merged into ${kept}. ${others.length === 1 ? 'The extra copy is' : 'The extra copies are'} in the trash.`);
    setHidden(q(gnode, '.fc-rv-gone'), false);
    setClass(gnode, 'is-gone', true);
    paint();
    mergeGroup(keep, others).then((res) => {
      engine.library.itemsRemoved(res.trashed);
      engine.library.itemChanged(res.kept);
      toast(`Merged ${plural(res.trashed.length, 'copy', 'copies')}. ${res.trashed.length === 1 ? 'The extra is' : 'The extras are'} in the trash.`, 'info');
    }).catch((e: Error) => { groups = before; render(); showNote(e.message, true); });
  });

  engine.library.events.on('view', (view) => { if (view === 'duplicates') void load(); });
  if (engine.library.view === 'duplicates') void load();
}
