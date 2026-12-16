import type { DockAppTab } from '../dock/adapter';
import type { Engine } from '../engine';
import { offered, runBridged, type PublishedCommand } from '../engine/bridge';
import { answerTurn, onProviders, providerState, readProviders, startTurn, type ProviderState, type ToolSpec } from '../io/providers';
import { el, q, setDisabled, setHidden, setText } from './dom';
import { openPreferences } from './preferences';

const ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3.5l1.9 4.6 4.6 1.9-4.6 1.9L12 16.5l-1.9-4.6L5.5 10l4.6-1.9z"/><path d="M18.5 15.5l.8 1.9 1.9.8-1.9.8-.8 1.9-.8-1.9-1.9-.8 1.9-.8z"/></svg>';
const MOST_LINES = 200;

const toolName = (id: string): string => id.replace(/\./g, '__');
const errText = (e: unknown): string => (e instanceof Error ? e.message : String(e));

function tool(c: PublishedCommand): ToolSpec {
  const properties: Record<string, unknown> = {};
  const required: string[] = [];
  for (const [name, a] of Object.entries(c.args)) {
    properties[name] = { type: a.type, ...(a.enum ? { enum: [...a.enum] } : {}), ...(a.description ? { description: a.description } : {}) };
    if (a.required) required.push(name);
  }
  return { name: toolName(c.id), description: `${c.title}${c.write ? ' (changes the library)' : ''}. Window command ${c.id}.`, schema: { type: 'object', properties, ...(required.length ? { required } : {}) } };
}

function said(s: ProviderState | null): string {
  if (!s) return 'Reading the providers.';
  if (!s.assistant.enabled) return 'The Assistant is off. Turn it on in Preferences, Providers, and choose a provider there.';
  const p = s.providers.list.find((x) => x.id === s.providers.active);
  if (!p || !s.ready.includes(p.id)) return `${p?.name ?? 'The provider in use'} is not ready: give it a model, and a key if it is hosted, in Preferences, Providers.`;
  return `Ask in plain words. The Assistant uses ${p.name} (${p.model}) and runs FormCite's own commands in this window.`;
}

export function assistantTab(engine: Engine): DockAppTab {
  return {
    id: 'assistant',
    label: 'Assistant',
    icon: ICON,
    mount(host) {
      host.append(el(`<div class="fc-as">
        <p class="fc-dock-note" data-f="say" aria-live="polite"></p>
        <ol class="fc-as-log" aria-live="polite"></ol>
        <form class="fc-as-ask"><input class="fc-dock-input" type="text" spellcheck="false" placeholder="Ask the Assistant to do something in FormCite" aria-label="Ask the Assistant"><button type="submit" class="fc-btn is-primary">Ask</button><button type="button" class="fc-btn" data-act="prefs">Providers</button></form>
      </div>`));
      const say = q<HTMLElement>(host, '[data-f="say"]');
      const log = q<HTMLOListElement>(host, '.fc-as-log');
      const form = q<HTMLFormElement>(host, '.fc-as-ask');
      const input = q<HTMLInputElement>(form, 'input');
      const send = q<HTMLButtonElement>(form, 'button[type="submit"]');
      let busy = false;
      const line = (kind: 'you' | 'said' | 'ran' | 'error', text: string): void => {
        const li = el<HTMLLIElement>(`<li class="fc-as-line" data-kind="${kind}"></li>`);
        setText(li, text);
        log.append(li);
        while (log.children.length > MOST_LINES) log.firstElementChild?.remove();
        li.scrollIntoView({ block: 'nearest' });
      };
      const ready = (): boolean => {
        const s = providerState();
        return !!s && s.assistant.enabled && s.ready.includes(s.providers.active);
      };
      const show = (s: ProviderState): void => {
        setText(say, said(s));
        setDisabled(send, busy || !ready());
        setHidden(log, !log.children.length);
      };
      const off = onProviders(show);
      if (!providerState()) void readProviders().catch((e: unknown) => setText(say, errText(e)));
      q(form, '[data-act="prefs"]').addEventListener('click', () => openPreferences('providers'));
      form.addEventListener('submit', (ev) => {
        ev.preventDefault();
        const question = input.value.trim();
        if (!question || busy || !ready()) return;
        input.value = '';
        busy = true;
        setDisabled(send, true);
        setHidden(log, false);
        line('you', question);
        void ask(question).catch((e: unknown) => line('error', errText(e))).finally(() => {
          busy = false;
          const s = providerState();
          if (s) show(s);
        });
      });
      const ask = async (question: string): Promise<void> => {
        const commands = offered(engine);
        const byName = new Map(commands.map((c) => [toolName(c.id), c.id]));
        let turn = await startTurn(question, commands.map(tool));
        for (;;) {
          if (turn.text.trim()) line('said', turn.text.trim());
          if (!turn.calls.length) return;
          const results: Array<{ id: string; text: string }> = [];
          for (const call of turn.calls) {
            const command = byName.get(call.name) ?? call.name;
            const out = await runBridged(engine, { id: call.id, command, args: call.args });
            line(out.ok ? 'ran' : 'error', out.ok ? `Ran ${command}${typeof out.result?.said === 'string' ? `: ${out.result.said}` : ''}` : `${command}: ${out.error ?? 'did not run'}`);
            results.push({ id: call.id, text: JSON.stringify(out) });
          }
          turn = await answerTurn(turn.id, results);
        }
      };
      return off;
    },
  };
}
