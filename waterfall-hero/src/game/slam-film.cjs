/* node slam-film.cjs out.mp4   the ground slam and the fights with two blows as a film: on the ground, through a slab, a beam, a bridge, a deck and a moon stone; a swordsman, an archer, a slam into a group, the blade through a row. Without a name it only plays the fights and prints them.
   320 x 180 enlarged 4 times, pictures from the game's code in node, sound from the pages' own synth for exactly the same buttons (private copies of the pages in work/slam).
   strip.png next to it: consecutive pictures. Needs playwright and ffmpeg, and all three pages freshly built. */
const fs = require('fs'), path = require('path'), { spawn } = require('child_process'), png = require('./png.cjs'), out = process.argv[2], ROOT = path.join(__dirname, '../../'), TMP = ROOT + 'work/slam/', W = 320, H = 180, K = 4, J = 4, R = 2, L = 1, H_ = 32;
const keys = s => { const a = []; s.replace(/([JRLDH_]+)(\d+)/g, (_, c, n) => { let b = 0; for (const q of c) b |= { J, R, L, D: 64, H: H_, _: 0 }[q]; for (let i = 0; i < n; i++) a.push(b); }); return a; };
/* a small player for the fights: looks at the skeletons and returns buttons. go: run until x, then wait for w; strike: one blow at whoever is near, the next one not before `gap` steps, so each blow can be seen */
const A = 8, SP = 16, gone = s => s.mode === 'gone' || s.mode === 'broken', up = s => !!s && !gone(s) && !/asleep|waking/.test(s.mode);
function brain(plan) {
  let key = 0, left = 0, wait = 0, part = 0, n = 0, all = null; const f = g => {
    const S = g.sim.S; all = all || g.sim.monsters.all.map(t => t.state).filter(s => s.mode !== 'gone'); f.over = all.every(gone) && S.blade.at === 'hand'; const near = all.filter(s => !gone(s)).sort((a, b) => Math.abs(a.x - S.x) - Math.abs(b.x - S.x))[0]; if (left > 0 && !--left) key = 0; if (wait > 0) { wait--; return key; }
    const t = { S, all, near, n: n++, d: near ? near.x - S.x : 999, tap: (k, len = 6, after = 0) => { if (!left) { key = k; left = len; wait = after; } return 0; }, next: (w = 0) => { part++; n = 0; wait = w; return 0; }, to: x => S.x < x - 3 ? R : S.x > x + 3 ? L : 0, arrow: d => g.sim.monsters.arrows.some(a => a.state.at === 'fly' && a.state.by === 'monster' && Math.abs(a.state.x - S.x) < d) };
    return (plan[part] ? plan[part](t) || 0 : 0) | (left > 0 ? key : 0);
  }; return f;
}
const finish = (gap = 20, by = 44) => t => { if (!t.near) return t.next(); if (up(t.near) && Math.abs(t.d) < by && Math.sign(t.d) === t.S.face && !t.S.act) return t.tap(A, 6, gap); return Math.abs(t.d) > by - 8 || Math.sign(t.d) !== t.S.face ? (t.d > 0 ? R : L) : 0; };
/* page, where he starts, buttons (or a player and how many steps he has), 1 = also in the strip */
const SCENES = [
  ['world', 196, 236, '_40J35_4J6_145', 1], ['world', 276, 200, '_35J35_4J6_150'], ['world', 1000, 144, '_35J35_4J6_175', 1], ['world', 1484, 250, '_45J35_4J6_175'], ['world', 2666, 232, '_35J35_4J6_190'], ['world', 128, 236, '_25H6_75J35_4J6_170'],
  ['river', 2450, 172, '_35J35_4J6_185', 1], ['river', 1727, 210, '_35J35_4J6_115'],
  /* a swordsman: one blow, he limps on, the second blow ends it */
  ['mon', 2494, 280, [brain([t => t.S.x < 2522 ? R : t.next(), t => up(t.near) && t.d < 42 ? (t.tap(A), t.next(8)) : 0, t => t.n < 42 ? L : t.next(), t => t.n < 5 ? R : up(t.near) && t.d < 40 && t.near.mode === 'winding' && t.near.t > .15 ? (t.tap(A), t.next()) : 0]), 640, [2560, 2640, 250]]],
  /* an archer: two arrows sent back to him */
  ['mon', 2590, 280, [brain([t => t.S.x < 2622 ? R : t.next(), t => t.near && t.arrow(40) && !t.S.act ? t.tap(A) : 0]), 800, [2690, 2760, 250]]],
  /* an archer on the bridge: the slam takes it from under him, and the sword is there first */
  ['mon', 2550, 172, [brain([t => t.n > 20 && t.S.x < 2580 ? R : t.n > 20 ? t.next() : 0, t => up(t.near) ? t.next(20) : 0, t => t.n < 30 ? J : t.n < 36 ? 0 : t.n < 42 ? J : t.S.slam.at || t.n < 130 ? 0 : t.next(), finish(14)]), 900, [2590, 2640, 0]]],
  /* three swordsmen: a jump into the middle, the slam, and the sword for the rest */
  ['mon', 2822, 280, [brain([t => t.S.x < 2856 ? R : t.next(), t => t.all.every(up) && t.d < 44 ? t.next() : 0, t => t.n < 30 ? R | J : t.n < 36 ? R : t.n < 42 ? J : t.S.slam.at ? 0 : t.n > 90 ? t.next(10) : 0, finish(16)]), 760, [2890, 3000, 250]]],
  /* a swordsman and two archers: the blade through the row, on through them, and it comes back */
  ['mon', 2940, 280, [brain([t => t.S.x < 2990 ? R : t.next(), t => t.all.filter(up).length > 1 && t.d < 50 ? (t.tap(SP), t.next(12)) : 0, t => t.S.blade.at !== 'hand' && t.S.x < 3128 ? R : t.next(), finish(10)]), 700, [3004, 3150, 250]]]];
const html = { world: 'playground.html', river: 'index.html', mon: 'monsters.html' }, game = { world: './world-game.cjs', river: './node-game.cjs', mon: './monsters-game.cjs' };
function start(sim, view, x, y, only) { const S = sim.S; if (only) for (const t of sim.monsters.all) if (t.home.x < only[0] || t.home.x > only[1] || t.home.y < only[2]) t.state.mode = 'gone'; S.x = x; S.y = y; S.vx = S.vy = 0; S.ground = false; S.kind = 1; S.standing = -1; S.zone = 6; S.lit.fill(1); S.litAt.fill(-99); view.snap(); view.V.noHints = true; view.V.titleFade = 0; view.V.zoneT = 99; view.V.title = 0; }
/* the buttons of a played scene */
function play(page, x, y, [f, n, only]) { const g = require(game[page]).load(W, H), a = []; g.view.V.touch = false; g.view.reset(); g.view.start(); start(g.sim, g.view, x, y, only); for (let i = 0, rest = 110; i < n && rest > 0; i++) { if (f.over) rest--; g.view.advance(() => { const k = f(g); a.push(k); return k; }, e => { if (/monhurt|break|hurt|^slam$|throw|catch/.test(e.type)) console.log('   ', x, (i / 120).toFixed(2), e.type, e.kind || '', e.how || '', e.move || '', e.n || ''); }); } return a; }
(async () => {
  for (const c of SCENES) if (Array.isArray(c[3])) { c[5] = c[3][2]; c[3] = play(c[0], c[1], c[2], c[3]); } else c[3] = keys(c[3]); if (!out) return console.log((SCENES.reduce((n, c) => n + c[3].length, 0) / 120).toFixed(1), 's'); const { chromium } = require('playwright'), b = await chromium.launch(), sound = [], ends = []; fs.mkdirSync(TMP, { recursive: true });
  for (const [i, [page, x, y, k, , only]] of SCENES.entries()) {
    const a = k; const text = fs.readFileSync(ROOT + html[page], 'utf8').replace('demoKeys = demoRun(); demoI = 0; block = false; const amb', () => `demoKeys = ${JSON.stringify(a)}; demoI = 0; block = false; (${start})(sim, view, ${x}, ${y}, ${JSON.stringify(only)}); const amb`); if (!text.includes('block = false; (function start')) throw Error('page has changed');
    fs.writeFileSync(TMP + 'film.html', text); const p = await b.newPage({ viewport: { width: W * K, height: H * K } }); p.on('pageerror', e => { throw e; }); await p.goto('file://' + TMP + 'film.html'); const s = Buffer.from(await p.evaluate(() => game.renderAudio(0, .05)), 'base64'), n = Math.floor(a.length / 120 * 44100), q = new Int16Array(n * 2), v = new Int16Array(s.buffer, s.byteOffset, s.length >> 1); for (let j = 0; j < n * 2; j++) q[j] = (v[j] || 0) * Math.min(1, j / 2 / 3000, (n - j / 2) / 5000); sound.push(Buffer.from(q.buffer)); ends.push(await p.evaluate(() => [game.sim.S.x, game.sim.S.y])); await p.close();
  }
  await b.close(); fs.unlinkSync(TMP + 'film.html'); const pcm = Buffer.concat(sound); fs.writeFileSync(TMP + 'film.pcm', pcm);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${W}x${H}`, '-r', 60, '-i', '-', '-f', 's16le', '-ar', 44100, '-ac', 2, '-i', TMP + 'film.pcm', '-vf', `scale=${W * K}:${H * K}:flags=neighbor`, '-c:v', 'libx264', '-threads', 2, '-preset', 'slow', '-crf', process.env.CRF || 20, '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] }); let frames = 0; const strip = [];
  for (const [i, [page, x, y, k, show, only]] of SCENES.entries()) {
    const a = k; const g = require(game[page]).load(W, H); g.view.V.touch = false; g.view.reset(); g.view.start(); start(g.sim, g.view, x, y, only); let n = 0, from = -1;
    for (let beat = 0, s = 0; beat < a.length; beat++) { g.view.advance(() => a[s++] || 0); if (from < 0 && g.sim.S.slam.at) from = n; if (beat & 1) { const f = g.shot(null, 1); n++; frames++; if (from >= 0 && strip.filter(q => q[0] === i).length < 16 && show && n % 2 === 0) strip.push([i, f, Math.round(g.sim.S.x - g.view.V.camx)]); if (!ff.stdin.write(f)) await new Promise(r => ff.stdin.once('drain', r)); } }
    if (Math.hypot(ends[i][0] - g.sim.S.x, ends[i][1] - g.sim.S.y) > 9) console.log('NOTE scene', i, 'sound and picture end in different places', ends[i], g.sim.S.x, g.sim.S.y);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); fs.unlinkSync(TMP + 'film.pcm');
  const C = 16, cw = 104, k = 2, rows = strip.length / C, B = Buffer.alloc(C * cw * k * rows * H * k * 3, 30); strip.forEach(([, f, sx], j) => { const cx = Math.max(0, Math.min(W - cw, sx - 48)); for (let yy = 0; yy < H * k - k; yy++) for (let xx = 0; xx < cw * k - k; xx++) { const s = ((yy / k | 0) * W + cx + (xx / k | 0)) * 3, d = ((Math.floor(j / C) * H * k + yy) * C * cw * k + (j % C) * cw * k + xx) * 3; B[d] = f[s]; B[d + 1] = f[s + 1]; B[d + 2] = f[s + 2]; } }); png.writeRGB(path.join(path.dirname(out), 'strip.png'), C * cw * k, rows * H * k, B);
  console.log(out, (frames / 60).toFixed(1), 's', (fs.statSync(out).size / 1e6).toFixed(1), 'MB');
})();
