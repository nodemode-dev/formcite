type Handler<T> = (payload: T) => void;

export class Emitter<E> {
  private readonly handlers = new Map<keyof E, Set<Handler<never>>>();

  on<K extends keyof E>(name: K, fn: Handler<E[K]>): () => void {
    const set = this.handlers.get(name) ?? new Set<Handler<never>>();
    this.handlers.set(name, set);
    const h = fn as Handler<never>;
    set.add(h);
    return () => { set.delete(h); };
  }

  emit<K extends keyof E>(name: K, payload: E[K]): void {
    const set = this.handlers.get(name);
    if (!set) return;
    for (const fn of [...set]) (fn as Handler<E[K]>)(payload);
  }
}
