import { createEngine } from './engine';
import { activateAll } from './extensions/registry';
import { mountApp } from './ui/app';
import { readChoice } from './ui/themes';

const engine = createEngine(readChoice().theme);
activateAll(engine);
mountApp(engine);
