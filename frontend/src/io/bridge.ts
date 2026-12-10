import type { Engine } from '../engine';
import { offered, runBridged, type BridgeRun } from '../engine/bridge';
import { api } from './api';
import { askPerson, CONSENT_COMMAND } from './consent';
import { loadWindowKey } from './window-key';

const WAIT_S = 20;
const BACKOFF_MS = [1000, 2000, 5000, 10000];
const SESSION = Array.from(crypto.getRandomValues(new Uint8Array(12)), (b) => b.toString(16).padStart(2, '0')).join('');

export function startBridge(engine: Engine): void {
  let published = '';
  let failures = 0;
  const publish = async (): Promise<void> => {
    const commands = offered(engine);
    const sign = commands.map((c) => c.id).join(',');
    if (sign === published) return;
    await api.put('/window/commands', { commands });
    published = sign;
  };
  const loop = async (): Promise<void> => {
    if (!(await loadWindowKey())) return;
    for (;;) {
      try {
        await publish();
        const asked = Date.now();
        const { run } = await api.get<{ run: BridgeRun | null }>(`/window/commands/next?wait=${WAIT_S}&session=${SESSION}`);
        failures = 0;
        if (!run) {
          if (Date.now() - asked < 1000) await new Promise((r) => { window.setTimeout(r, 1000); });
          continue;
        }
        if (run.command === CONSENT_COMMAND) { askPerson(run); continue; }
        const out = await runBridged(engine, run);
        await api.post(`/window/commands/runs/${encodeURIComponent(run.id)}`, out);
      } catch {
        published = '';
        const ms = BACKOFF_MS[Math.min(failures, BACKOFF_MS.length - 1)] ?? 10000;
        failures += 1;
        await new Promise((r) => { window.setTimeout(r, ms); });
      }
    }
  };
  void loop();
}
