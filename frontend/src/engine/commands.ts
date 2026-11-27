export interface Command {
  id: string;
  title: string;
  run(args: unknown): void;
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
