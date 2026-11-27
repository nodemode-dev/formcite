import { CommandRegistry } from './commands';
import { Connections, registerConnectionCommands } from './connections';
import { Emitter } from './events';
import { Library } from './library';
import { initialState, isEngineStatus, sameStatus, type AppState, type EngineStatus, type StateEvents } from './state';

export type { AppState, EngineStatus, EngineLink, WindowMode, StateEvents } from './state';
export type { Command } from './commands';
export type { ConnectedApp, ConnectionsStatus, Grant, PendingRequest } from './connections';
export type { Counts, LibraryEvents, Scope, ScopeKind, Sort, SortKey, ViewId } from './library';
export { ALL, Library } from './library';

export class Engine {
  readonly events = new Emitter<StateEvents>();
  readonly commands = new CommandRegistry();
  readonly connections = new Connections();
  readonly library = new Library();
  private state: AppState;

  constructor(theme: string) {
    this.state = initialState(theme);
    this.commands.register({
      id: 'engine.status.set',
      title: 'Set engine status',
      run: (args) => {
        if (!isEngineStatus(args)) throw new Error('engine.status.set: bad status');
        this.setEngineStatus(args);
      },
    });
    this.commands.register({
      id: 'theme.set',
      title: 'Set theme',
      run: (args) => {
        if (typeof args !== 'string' || !args) throw new Error('theme.set: theme id required');
        this.setTheme(args);
      },
    });
    registerConnectionCommands(this.commands, this.connections);
  }

  getState(): Readonly<AppState> {
    return this.state;
  }

  dispatch(id: string, args?: unknown): void {
    this.commands.run(id, args);
  }

  private setEngineStatus(next: EngineStatus): void {
    if (sameStatus(this.state.engine, next)) return;
    this.state = { ...this.state, engine: { ...next } };
    this.events.emit('engine:status', this.state.engine);
  }

  private setTheme(theme: string): void {
    if (this.state.theme === theme) return;
    this.state = { ...this.state, theme };
    this.events.emit('theme:changed', theme);
  }
}

export function createEngine(theme: string): Engine {
  return new Engine(theme);
}
