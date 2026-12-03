import type { Engine } from './index';

export type ArgType = 'string' | 'number' | 'integer' | 'boolean';

export interface ArgSpec {
  type: ArgType;
  required?: boolean;
  enum?: readonly string[];
  description?: string;
}

export interface CommandSpec {
  args?: Record<string, ArgSpec>;
  write?: boolean;
  group?: string;
  adapt?: (args: Record<string, unknown>, engine: Engine) => unknown;
  said?: (args: Record<string, unknown>, engine: Engine) => string;
  settle?: number;
}

export interface PublishedCommand {
  id: string;
  title: string;
  args: Record<string, ArgSpec>;
  write: boolean;
  group: string;
}

export interface BridgeRun { id: string; command: string; args: Record<string, unknown> }
export interface BridgeOutcome { ok: boolean; result?: Record<string, unknown>; error?: string }

const KEPT_FOR_THE_PERSON = /^(connections\.|engine\.|edit\.|network\.|service\.|window\.close$)/;
const specs = new Map<string, CommandSpec>();

export function describeCommand(id: string, spec: CommandSpec = {}): void {
  if (KEPT_FOR_THE_PERSON.test(id)) return;
  specs.set(id, spec);
}

export function offered(engine: Engine): PublishedCommand[] {
  const out: PublishedCommand[] = [];
  for (const cmd of engine.commands.list()) {
    const spec = specs.get(cmd.id);
    if (!spec) continue;
    out.push({ id: cmd.id, title: cmd.title, args: spec.args ?? {}, write: !!spec.write, group: spec.group ?? cmd.id.split('.')[0] ?? cmd.id });
  }
  return out;
}

function check(id: string, spec: CommandSpec, args: Record<string, unknown>): string | null {
  for (const key of Object.keys(args)) if (!spec.args?.[key]) return `${id} takes no argument ${key}`;
  for (const [name, want] of Object.entries(spec.args ?? {})) {
    const v = args[name];
    if (v === undefined || v === null || v === '') { if (want.required) return `${id} needs ${name}`; continue; }
    const ok = want.type === 'string' ? typeof v === 'string'
      : want.type === 'boolean' ? typeof v === 'boolean'
        : typeof v === 'number' && Number.isFinite(v) && (want.type === 'number' || Number.isInteger(v));
    if (!ok) return `${name} must be a ${want.type}`;
    if (want.enum && !want.enum.includes(String(v))) return `${name} must be one of ${want.enum.join(', ')}`;
  }
  return null;
}

export function snapshot(engine: Engine): Record<string, unknown> {
  const lib = engine.library;
  return { view: lib.view, scope: { kind: lib.scope.kind, id: lib.scope.id, label: lib.scope.label }, query: lib.query, sort: lib.sort, selected: lib.selected, shown: lib.counts.shown, total: lib.counts.total };
}

const pause = (ms: number): Promise<void> => new Promise((r) => { setTimeout(r, ms); });

export async function runBridged(engine: Engine, run: BridgeRun): Promise<BridgeOutcome> {
  const spec = specs.get(run.command);
  if (!spec || !engine.commands.has(run.command)) return { ok: false, error: `the window has no command ${run.command}` };
  const args = run.args && typeof run.args === 'object' ? run.args : {};
  const bad = check(run.command, spec, args);
  if (bad) return { ok: false, error: bad };
  try {
    const given = spec.adapt ? spec.adapt(args, engine) : (Object.keys(args).length ? args : undefined);
    engine.dispatch(run.command, given);
    await pause(spec.settle ?? 250);
    const said = spec.said ? spec.said(args, engine) : '';
    return { ok: true, result: { ...snapshot(engine), ...(said ? { said } : {}) } };
  } catch (e) {
    return { ok: false, error: e instanceof Error ? e.message : String(e) };
  }
}
