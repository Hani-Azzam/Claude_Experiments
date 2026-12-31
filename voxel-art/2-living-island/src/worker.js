// Builds the next island off the main thread, so the running one never stutters.
import { makeWorld } from './world.js';
onmessage = (e) => { const w = makeWorld(e.data), t = []; for (const k of ['shell', 'core', 'dyn']) for (const a of 'ABCDEFG') t.push(w.pack[k][a].buffer); postMessage({ seed: e.data, w }, t); };
