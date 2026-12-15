import type { DockAppTab } from '../dock/adapter';
import { termuxAllow, termuxCheck, termuxRun } from './android';
import { el, patchList, q, setHidden, setText } from './dom';

const ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4.5" width="18" height="15" rx="2"/><path d="M7 10l3 2-3 2M12 15h5"/></svg>';

export function termuxTab(): DockAppTab {
  return {
    id: 'termux',
    label: 'Termux Agents',
    icon: ICON,
    mount(host) {
      host.append(el(`<div class="fc-as">
        <p class="fc-dock-note" data-f="say" aria-live="polite">Asking Termux which agents it has.</p>
        <div class="fc-tx-body"><ol class="fc-tx-steps" hidden></ol><div class="fc-tx-agents" role="list"></div></div>
        <div class="fc-tx-foot"><button type="button" class="fc-btn" data-act="allow" hidden>Allow</button><button type="button" class="fc-btn" data-act="check">Check Again</button></div>
      </div>`));
      const say = q<HTMLElement>(host, '[data-f="say"]');
      const steps = q<HTMLOListElement>(host, '.fc-tx-steps');
      const agents = q<HTMLElement>(host, '.fc-tx-agents');
      const allow = q<HTMLButtonElement>(host, '[data-act="allow"]');
      const check = async (): Promise<void> => {
        setText(say, 'Asking Termux which agents it has.');
        const st = await termuxCheck();
        setHidden(allow, !st.installed || st.permitted);
        setHidden(steps, !st.steps.length);
        patchList(steps, st.steps, {
          key: (s) => s,
          create: (s) => { const li = document.createElement('li'); li.textContent = s; return li; },
          update: (li, s) => setText(li, s),
        });
        patchList(agents, st.agents, {
          key: (a) => a.id,
          create: (a) => {
            const b = el<HTMLButtonElement>('<button type="button" class="fc-btn" role="listitem"></button>');
            b.dataset.agent = a.id;
            setText(b, `Start ${a.label}`);
            return b;
          },
          update: (b, a) => setText(b, `Start ${a.label}`),
        });
        if (!st.installed) setText(say, 'Claude Code, Codex, OpenCode and Grok Build run on this device inside Termux. Install Termux from F-Droid or GitHub, then check again.');
        else if (!st.answered) setText(say, `${st.note || 'Termux did not answer.'} Two steps let FormCite start agents in it:`);
        else if (!st.agents.length) setText(say, 'Termux has none of Claude Code, Codex, OpenCode or Grok Build yet. Install one in Termux, then check again.');
        else setText(say, 'Each agent starts in a new Termux session and asks you to sign in the first time.');
      };
      agents.addEventListener('click', (ev) => {
        const b = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-agent]');
        if (b) void termuxRun(b.dataset.agent ?? '').then((ok) => { if (!ok) setText(say, `${(b.textContent ?? '').replace('Start ', '')} could not be started in Termux.`); });
      });
      allow.addEventListener('click', () => { void termuxAllow().then(() => check()); });
      q(host, '[data-act="check"]').addEventListener('click', () => { void check(); });
      void check();
    },
  };
}
