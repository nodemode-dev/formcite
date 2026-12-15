export interface Command {
  id: string;
  title: string;
  keys?: string;
  run(args: unknown): void;
}

export interface ShellHooks {
  home(): void;
  preferences(): void;
  toggleDock(): void;
  toggleDesktopTitlebar(): void;
  install(kind: string): void;
}

export const INSTALL_COMMANDS: Array<[string, string]> = [['claude', 'Claude Code'], ['codex', 'Codex'], ['opencode', 'OpenCode'], ['grok', 'Grok Build'], ['cursor', 'Cursor'], ['antigravity', 'Antigravity'], ['ollama', 'Ollama']];

export const SHELL_COMMANDS = {
  home: 'app.home',
  preferences: 'app.preferences',
  dock: 'view.dock',
  desktopTitlebar: 'view.desktop-titlebar',
} as const;

export function registerShellCommands(commands: CommandRegistry, hooks: ShellHooks): void {
  commands.register({ id: SHELL_COMMANDS.home, title: 'Home', run: () => hooks.home() });
  commands.register({ id: SHELL_COMMANDS.preferences, title: 'Preferences...', keys: 'Mod+,', run: () => hooks.preferences() });
  commands.register({ id: SHELL_COMMANDS.dock, title: 'Agent Dock', run: () => hooks.toggleDock() });
  commands.register({ id: SHELL_COMMANDS.desktopTitlebar, title: "Use the Desktop's Titlebar", run: () => hooks.toggleDesktopTitlebar() });
  for (const [kind, name] of INSTALL_COMMANDS) commands.register({ id: `agents.install.${kind}`, title: `Install ${name}`, run: () => hooks.install(kind) });
}

export function matchesKeys(e: KeyboardEvent, keys: string): boolean {
  const parts = keys.split('+');
  const key = parts.pop() ?? '';
  const mod = parts.includes('Mod');
  const mac = /Mac|iPhone|iPad/.test(navigator.platform);
  const modDown = mac ? e.metaKey : e.ctrlKey;
  return e.key === key && modDown === mod && e.shiftKey === parts.includes('Shift') && e.altKey === parts.includes('Alt') && (mac ? !e.ctrlKey : !e.metaKey);
}

export class CommandRegistry {
  private readonly commands = new Map<string, Command>();

  register(cmd: Command): () => void {
    if (this.commands.has(cmd.id)) throw new Error(`duplicate command: ${cmd.id}`);
    this.commands.set(cmd.id, cmd);
    return () => { if (this.commands.get(cmd.id) === cmd) this.commands.delete(cmd.id); };
  }

  has(id: string): boolean {
    return this.commands.has(id);
  }

  list(): readonly Command[] {
    return [...this.commands.values()];
  }

  run(id: string, args?: unknown): void {
    const cmd = this.commands.get(id);
    if (!cmd) throw new Error(`unknown command: ${id}`);
    cmd.run(args);
  }
}
