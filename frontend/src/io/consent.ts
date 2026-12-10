import type { ConsentChoice, ConsentRequest } from '../dock/adapter';
import type { BridgeRun } from '../engine/bridge';
import { api } from './api';

export const CONSENT_COMMAND = 'consent.ask';
const CHOICES: readonly ConsentChoice[] = ['deny', 'once', 'always'];

type Add = (request: ConsentRequest) => void;
type Withdraw = (id: string) => void;

let add: Add | null = null;
let withdraw: Withdraw | null = null;
const waiting = new Map<string, { request: ConsentRequest; timer: number }>();
const early: ConsentRequest[] = [];

const text = (v: unknown): string => (typeof v === 'string' ? v : '');

function request(run: BridgeRun): ConsentRequest {
  const a = run.args ?? {};
  const offers = Array.isArray(a.answers) ? a.answers.filter((c): c is ConsentChoice => CHOICES.includes(c as ConsentChoice)) : [];
  const expires = typeof a.expires === 'number' ? a.expires : Date.now() + 90_000;
  return { id: run.id, agent: text(a.agent) || 'Outside agent', what: text(a.what), offers: offers.length ? offers : ['deny', 'once'], always: 'all', expires, escape: 'deny' };
}

function settle(id: string, choice: ConsentChoice | null): void {
  const held = waiting.get(id);
  if (!held) return;
  window.clearTimeout(held.timer);
  waiting.delete(id);
  withdraw?.(id);
  if (choice) void api.post(`/window/commands/runs/${encodeURIComponent(id)}`, { ok: true, result: { choice } }).catch(() => undefined);
}

export function askPerson(run: BridgeRun): void {
  if (waiting.has(run.id)) return;
  const shown = request(run);
  const timer = window.setTimeout(() => settle(run.id, null), Math.max(0, (shown.expires ?? 0) - Date.now()));
  waiting.set(run.id, { request: shown, timer });
  if (add) add(shown); else early.push(shown);
}

export const outsideAgents = {
  subscribe(onAdd: Add, onWithdraw: Withdraw): void {
    add = onAdd;
    withdraw = onWithdraw;
    for (const r of early.splice(0)) if (waiting.has(r.id)) onAdd(r);
  },
  answer(id: string, choice: ConsentChoice): Promise<void> {
    const held = waiting.get(id);
    settle(id, held && held.request.offers.includes(choice) ? choice : 'deny');
    return Promise.resolve();
  },
};
