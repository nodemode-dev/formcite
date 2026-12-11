import './ui/boot-scale';
import { createEngine } from './engine';
import { activateAll } from './extensions/registry';
import { mountApp } from './ui/app';
import { currentAppearance } from './engine/preferences';
import { applyLook } from './ui/themes';
import { mountParity } from './ui/parity';
import { LiveFeed } from './engine/live';

applyLook();
const engine = createEngine(currentAppearance().theme);
activateAll(engine);
mountApp(engine);
mountParity(engine);
new LiveFeed(engine.library).start();
