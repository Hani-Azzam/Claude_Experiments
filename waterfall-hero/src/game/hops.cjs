/* node hops.cjs   every jump over deep water, tried in the real simulation: running at full speed, jump held to the end,
   take-off from 14 px before the edge to 12 px after it, at every moment of the clock when the next stone is lit and calm.
   Prints the take-off points that end in the water. */
const fs = require('fs'), path = require('path'), { makeSim, RIGHT, JUMP } = require('./sim.js'), png = require('./png.cjs');
const A = path.join(__dirname, '../../assets/'), LV = JSON.parse(fs.readFileSync(A + 'level.json')), sim = makeSim(LV, png.read(A + 'collision.png').px), S = sim.S, G = sim.GRID, W = LV.w;
const deep = x => LV.water.some(w => w.kind === 'deep' && x > w.x0 - 2 && x < w.x1), edges = [];
for (let x = 600; x < 4700; x++) for (let y = 60; y < 300; y++) if (G[y * W + x] && !G[(y - 1) * W + x]) { let next = false; for (let d = -5; d <= 5; d++) if (G[(y + d) * W + x + 1]) next = true; if (!next && deep(x + 3) && !(x > 3500 && y < 80)) edges.push({ n: 'rock', x: x + 1, y }); }
for (const l of LV.lilies) if (deep(l.x)) edges.push({ n: 'lily', x: l.x + l.w, y: l.y });
LV.moonstones.forEach((s, i) => { if (deep(s.x)) edges.push({ n: 'moon stone', x: s.x + s.w, y: s.y, i }); });
LV.logs.forEach((l, i) => edges.push({ n: 'log', log: i, y: l.y, x: l.xb + l.w }));
edges.sort((a, b) => a.x - b.x); let worst = 0;
const calm = (i, t) => { const s = LV.moonstones[i]; if (s.phase === null) return true; const p = ((t / s.period + s.phase) % 1) * s.period; return p < s.on - s.warn; };
for (const e of edges) {
  const bad = {}; let tries = 0, wet = 0;
  for (const hold of [6, 14, 999]) for (let o = -14; o <= 12; o++) for (let q = 0; q < 60; q++) {
    const t = q / 10; sim.reset(); S.prevIn = 0; S.lit.fill(1); S.litAt.fill(-99); S.tick = Math.round(t * 120); S.t = S.tick / 120;
    const ex = e.log === undefined ? e.x : sim.logX(LV.logs[e.log], t) + LV.logs[e.log].w; if (e.i !== undefined && !sim.stoneOn(e.i, t)) continue;
    const soon = LV.moonstones.findIndex((s, i) => i !== e.i && s.x > ex - 6 && s.x < ex + 50); if (soon >= 0 && !calm(soon, t)) continue;
    const far = LV.logs.find(l => { const g = sim.logX(l, t + .35) - ex; return l.xa > e.x - 90 && e.log !== LV.logs.indexOf(l) && g > 34 && g < 130 && l.xa < ex + 60; }); if (far) continue;            // the log is still far away: wait for it
    if (e.log !== undefined && sim.logX(LV.logs[e.log], t) < LV.logs[e.log].xb - 14) continue;            // leaving a log: only near its far end
    S.x = ex + o; S.y = e.y; S.vx = LV.physics.run; S.face = 1; S.ground = o <= 5; S.kind = 1; S.standing = -1; S.foot = e.y;
    if (S.ground) { if (!sim.support(S.x, e.y - 5, e.y + 5, t)) continue; } else { S.coyote = Math.max(.005, LV.physics.coyote - (o - 5) / LV.physics.run); }
    let end = 0; for (let k = 0; k < 200; k++) { sim.step(RIGHT | (k < hold ? JUMP : 0)); if (S.mode === 'lost') { end = 1; break; } if (S.ground && k > 3) break; }
    tries++; if (end) { wet++; const h = hold > 99 ? 'full' : hold; (bad[h] = bad[h] || {})[o] = 1 + ((bad[h] || {})[o] || 0); }
  }
  const f = bad.full || {}, inside = Object.keys(f).filter(o => o <= 6).length; worst += inside;
  console.log(`${e.n.padEnd(11)} edge ${e.log !== undefined ? 'moving' : e.x} y ${e.y}  ${String(wet).padStart(4)}/${tries} wet`, inside ? 'FULL JUMP FAILS at ' + Object.keys(f).sort((a, b) => a - b).join(' ') : Object.keys(f).length ? '(full jump fails only at ' + Object.keys(f).sort((a, b) => a - b).join(' ') + ')' : 'full jump always lands', Object.keys(bad).filter(h => h !== 'full').map(h => `| hold ${h}: ${Object.keys(bad[h]).sort((a, b) => a - b).join(' ')}`).join(' '));
}
console.log(worst ? `${worst} failing take-off points between -14 and +6` : 'ALL SAFE between -14 and +6');
