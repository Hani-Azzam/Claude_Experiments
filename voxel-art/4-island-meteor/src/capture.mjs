// Renders frames of the film. Resumable: frames that exist are skipped, so start it again after a stop.
// node capture.mjs <framesDir> [--size 1080x1920] [--fps 30] [--part 0 --parts 3] [--from 0 --to 60] [--quality 1]
// Start one process per part (0/3, 1/3, 2/3 ...), then: sh encode.sh <framesDir> <fps> <out.mp4>
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path';
const a = process.argv.slice(2), dir = a[0], opt = (k, d) => { const i = a.indexOf('--' + k); return i < 0 ? d : a[i + 1]; }; if (!dir || dir.startsWith('--')) { console.error('node capture.mjs <framesDir> [--size WxH] [--fps n] [--part i --parts n] [--from s --to s] [--quality q]'); process.exit(1); }
const [w, h] = opt('size', '1080x1920').split('x').map(Number), fps = +opt('fps', 30), part = +opt('part', 0), parts = +opt('parts', 1), from = +opt('from', 0), to = +opt('to', 60), quality = +opt('quality', 1); fs.mkdirSync(dir, { recursive: true });
const { b, p } = await createRequire(import.meta.url)('./browser.cjs')(); const N = Math.round(60 * fps), t0 = Date.now(); let done = 0;
for (let i = Math.round(from * fps); i < Math.min(N, Math.round(to * fps)); i++) { if (i % parts !== part) continue; const f = path.join(dir, String(i).padStart(5, '0') + '.png'); if (fs.existsSync(f)) continue;
  const u = await p.evaluate(([t, o]) => { window.renderFilm(t, o); return document.querySelector('canvas').toDataURL('image/png'); }, [i / fps, { width: w, height: h, quality }]); fs.writeFileSync(f + '.tmp', Buffer.from(u.split(',')[1], 'base64')); fs.renameSync(f + '.tmp', f); if (++done % 25 === 0) console.log(`part ${part}: frame ${i}, ${((Date.now() - t0) / 1000 / done).toFixed(2)} s per frame`); }
await b.close(); console.log(`part ${part} done, ${done} frames, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
