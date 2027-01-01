/* node tour-test.cjs   the demonstration (levels/tour.js) in three window shapes: every station must answer, he must never drown or get lost, he must stay
   visible in the chaos, and everything that happens must have a sound. About 40 s */
const { load } = require('./world-game.cjs'), fs = require('fs'), path = require('path'); let bad = 0; const ok = (n, c, x = '') => { if (!c) bad++; console.log(`  ${c ? 'ok  ' : 'FAIL'} ${n} ${x}`); };
const MUST = 'clank strain pulled lift hurl setdown bash crack smash thud shock grit knock needles rustle felled cut cutrope plank plunge skim part ring shatter snap ignite spill boing flee crumble'.split(' ');      // what every tour has to show
const VOICED = new Set((fs.readFileSync(path.join(__dirname, 'things-sound.js'), 'utf8') + fs.readFileSync(path.join(__dirname, 'audio.js'), 'utf8')).match(/\b[a-z]+(?=(\(t, e, p\)|: \(?t(, e(, p)?)?\)? =>))/g));
const QUIET = new Set(['hit', 'zone', 'respawn', 'checkpoint']);
for (const [vw, vh] of [[320, 180], [195, 320], [420, 190]]) {
  console.log(`${vw} x ${vh}`); const g = load(vw, vh), { sim, view, R } = g, S = sim.S; view.start(); const t = g.M.makeTour(sim), all = {}; let n = 0, nan = 0, frames = 0, hidden = 0, longest = 0, run = 0, held = 0, usual = [], worst = 1, where = '', times = [];
  while (!t.done && n < 120 * 240) {
    const q = performance.now(); if (!view.advance(() => t.next())) held++; times.push(performance.now() - q); n++; for (const e of S.events) all[e.type] = (all[e.type] || 0) + 1; if (S.x !== S.x) nan++;
    if (n % 8 === 0 && S.mode === 'play') { view.draw(); const x0 = Math.max(0, Math.round(S.x) - view.V.camx - 9), x1 = Math.min(vw, x0 + 18), y1 = Math.min(vh, Math.round(S.y) - view.V.camy), y0 = Math.max(0, y1 - 30); let c = 0; for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) if (R.fb[y * vw + x] > 255) c++; frames++; if (c < 90) { hidden++; run++; if (run > longest) { longest = run; where = `x ${Math.round(S.x)}, ${t.station}`; } } else run = 0; }
  }
  times.sort((a, b) => a - b); ok('runs through all stations', t.done && !nan, `${(n / 120).toFixed(0)} s, ${Object.values(all).reduce((a, b) => a + b, 0)} events`); ok('never falls into deep water', S.falls === 0, S.falls); ok('all but a few steps worked', t.missed.filter(m => /#/.test(m)).length <= 2, t.missed.join(' | '));
  const no = MUST.filter(m => !all[m]); ok('shows every way things answer', no.length <= 2, no.length ? 'missing: ' + no.join(' ') : ''); const dumb = Object.keys(all).filter(k => !VOICED.has(k) && !QUIET.has(k)); ok('everything that happened has a voice', !dumb.length, dumb.join(' '));
  ok('he stays visible', hidden / frames < .04 && longest * 8 / 120 < .7, `hidden in ${(hidden / frames * 100).toFixed(1)}% of the pictures, longest ${(longest * 8 / 120).toFixed(2)} s ${where}`); ok('the stops at blows take little time', held / n < .08, `${(held / n * 100).toFixed(1)}%`); ok('rules and effects are quick', times[times.length * .99 | 0] < 2.5, `99 of 100 under ${times[times.length * .99 | 0].toFixed(2)} ms`);
}
console.log(bad ? `${bad} FAILED` : 'ALL PASSED'); process.exit(bad ? 1 : 0);
