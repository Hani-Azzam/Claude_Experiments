/* The film of the automatic run: pictures from the real game code in node, sound from the page's own synth rendered offline.
   node capture.cjs out.mp4 vw vh scale [from] [to]      seconds, optional */
const { load } = require('./node-game.cjs'), { spawn, spawnSync } = require('child_process'), fs = require('fs'), path = require('path'), [out, vw, vh, k, from = 0, to = 999] = process.argv.slice(2), W = vw * k, H = vh * k;
const LEAD = 3.2, TAIL = 13;                                       // the title first, then the run, then ending and results
(async () => {
  const tmp = path.join(__dirname, '../../work/'); fs.mkdirSync(tmp, { recursive: true }); const wav = tmp + 'run.pcm', { chromium } = require('playwright');
  if (!fs.existsSync(wav) || !process.env.KEEP_SOUND) { const b = await chromium.launch(), p = await b.newPage(); p.on('pageerror', e => { throw e; }); await p.goto('file://' + path.join(__dirname, '../../index.html')); const s = await p.evaluate(a => window.game.renderAudio(a[0], a[1]), [LEAD, TAIL]); fs.writeFileSync(wav, Buffer.from(s, 'base64')); await b.close(); }
  if (vw === '0') return;
  const g = load(+vw, Math.min(320, +vh), null, +vh), F = 60, n = Math.round((LEAD + g.demo.length / 120 + TAIL) * F), a = Math.round(from * F), z = Math.min(n, Math.round(to * F));
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${vw}x${vh}`, '-r', F, '-i', '-', '-ss', from, '-f', 's16le', '-ar', 44100, '-ac', 2, '-i', wav, '-vf', `scale=${W}:${H}:flags=neighbor`, '-c:v', 'libx264', '-threads', 2, '-preset', 'slow', '-crf', process.env.CRF || 20, '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0, s = 0; i < z; i++) { const t = i - Math.round(LEAD * F); if (t === 0) g.view.start(); for (let q = 0; q < 2; q++) { if (t >= 0) g.sim.step(g.demo[s++] || 0); g.view.tick(); } if (i >= a && !ff.stdin.write(g.shot(null, 1))) await new Promise(r => ff.stdin.once('drain', r)); }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); console.log(out, ((z - a) / F).toFixed(1), 's');
})();
