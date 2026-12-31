// Renders one whole life cycle through window.renderAt, twice the size, two browsers, resumable.
// node capture.mjs <framesDir> [seed] [part] [parts]   then: sh encode.sh <framesDir>
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT || '/opt/node22/lib/node_modules/playwright'); const here = path.dirname(fileURLToPath(import.meta.url));
const [dir, seed = '207', part = '0', parts = '1'] = process.argv.slice(2), N = 480, FPS = 30; fs.mkdirSync(dir, { recursive: true });
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 720, height: 720 } }); await p.goto('file://' + (process.env.PAGE || path.join(here, '../index.html')) + '?capture');
for (let i = +part; i < N; i += +parts) { const f = path.join(dir, String(i).padStart(4, '0') + '.png'); if (fs.existsSync(f)) continue;
  const u = await p.evaluate(([t, s]) => { window.renderAt(t, s, { width: 720, height: 720, dpr: 2 }); return document.querySelector('canvas').toDataURL('image/png'); }, [i / FPS, +seed]); fs.writeFileSync(f + '.tmp', Buffer.from(u.split(',')[1], 'base64')); fs.renameSync(f + '.tmp', f); }
await b.close(); console.log('part', part, 'done');
