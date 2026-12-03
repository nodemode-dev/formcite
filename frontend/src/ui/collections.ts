import type { Engine } from '../engine';
import { collectionsApi } from '../io/collections';
import { toast } from './toast';

export const COLLECTION_COMMANDS = {
  create: 'collection.new',
  addSelection: 'collection.add-selection',
  show: 'collection.show',
} as const;

type Args = Record<string, unknown>;

const text = (args: unknown, key: string): string => {
  const v = args && typeof args === 'object' ? (args as Args)[key] : undefined;
  return typeof v === 'string' ? v.trim() : '';
};

const failed = (what: string) => (e: unknown): void => { toast(`${what}: ${e instanceof Error ? e.message : String(e)}`, 'error'); };

export function registerCollectionCommands(engine: Engine, openView: (view: string) => void, askName: () => void): void {
  const lib = engine.library;
  const show = (id: string, label: string): void => {
    lib.setScope({ kind: 'collection', id, label });
    if (lib.view !== 'library') openView('library');
  };
  engine.commands.register({ id: COLLECTION_COMMANDS.create, title: 'New collection', run: (args) => {
    const name = text(args, 'name');
    if (!name) { openView('library'); askName(); return; }
    const parent = text(args, 'parent');
    void (parent ? collectionsApi.find(parent).then((p) => p.id) : Promise.resolve(null))
      .then((parentId) => collectionsApi.create(name, parentId))
      .then((made) => { lib.collectionsChanged(); show(made.id, made.name); }, failed('Could not make the collection'));
  } });
  engine.commands.register({ id: COLLECTION_COMMANDS.addSelection, title: 'Add the selected item to a collection', run: (args) => {
    const item = text(args, 'item') || lib.selected || '';
    if (!item) { toast('Select an item first.', 'error'); return; }
    void collectionsApi.find(text(args, 'collection'))
      .then((c) => collectionsApi.addItems(c.id, [item]).then((row) => {
        lib.collectionsChanged();
        lib.itemChanged(item);
        if (lib.scope.kind === 'collection' && lib.scope.id === c.id) lib.itemsAdded([item]);
        toast(`Added to ${row.name}.`);
      }), failed('Could not add to the collection'));
  } });
  engine.commands.register({ id: COLLECTION_COMMANDS.show, title: 'Show a collection', run: (args) => {
    void collectionsApi.find(text(args, 'collection')).then((c) => show(c.id, c.name), failed('Could not show the collection'));
  } });
}
