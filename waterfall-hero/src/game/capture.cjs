/* The film of the automatic run: pictures from the real game code in node, sound from the page's own synth rendered offline.
   node capture.cjs out.mp4 vw vh scale [from] [to]      seconds, optional */
const { load } = require('./node-game.cjs'), { spawn, spawnSync } = require('child_process'), fs = require('fs'), path = require('path'), [out, vw, vh, k, from = 0, to = 999] = process.argv.slice(2), W = vw * k, H = vh * k;
const LEAD = 3.2, TAIL = 13;                                       // the title first, then the run, then ending and results
(async () => {
  const tmp = path.join(__dirname, '../../work/'); fs.mkdirSync(tmp, { recursive: true }); const wav = tmp + 'run.pcm', { chromium } = require('playwright');
  if (!fs.existsSync(wav) || !process.env.KEEP_SOUND) { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: vw * k, height: Math.min(320, vh) * k } }); p.on('pageerror', e => { throw e; }); await p.goto('file://' + path.join(__dirname, '../../index.html')); const same = await p.evaluate(() => [game.layout.vw, game.layout.vh]); if (same[0] !== +vw) console.log('note: the page shows', same.join(' x '), 'so the blade sounds are timed for that width'); const s = await p.evaluate(a => window.game.renderAudio(a[0], a[1]), [LEAD, TAIL]); fs.writeFileSync(wav, Buffer.from(s, 'base64')); await b.close(); }
  if (vw === '0') return;
  // counted in beats of the clock: a hit holds the world for a moment without using a button of the recording
  const F = 60, a = Math.round(from * F), z = Math.round(to * F), g = load(+vw, Math.min(320, +vh), null, +vh); let n = 0;
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${vw}x${vh}`, '-r', F, '-i', '-', '-ss', from, '-f', 's16le', '-ar', 44100, '-ac', 2, '-i', wav, '-vf', `scale=${W}:${H}:flags=neighbor,pad=ceil(iw/2)*2:ceil(ih/2)*2`, '-c:v', 'libx264', '-threads', 2, '-preset', 'slow', '-crf', process.env.CRF || 20, '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const it = (function* () { let s = 0, left = TAIL * 120; for (let i = 0; left > 0; i++) { if (i === Math.round(LEAD * 120)) g.view.start(); g.view.advance(() => g.demo[s++] || 0); if (s >= g.demo.length) left--; if (i & 1) yield; } })();
  for (const _ of it) { if (n >= z) break; if (n >= a && !ff.stdin.write(g.shot(null, 1))) await new Promise(r => ff.stdin.once('drain', r)); n++; }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); console.log(out, ((n - a) / F).toFixed(1), 's');
})();
