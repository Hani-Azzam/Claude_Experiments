/* node slam-river.cjs [spots.json]   the ground slam in the river level, and with the skeletons: down from every platform, moon stone, lily pad and log; what breaks comes back; then players
   who press anything and slam. Nobody may end inside rock, outside the level or in a place he cannot leave. About a minute.
   spots.json: every place where he stood after a slam; python3 ../checker.py spots.json then proves that the goal can be reached from each of them. */
const river = require('./node-game.cjs'), mon = require('./monsters-game.cjs'), fs = require('fs'), LEFT = 1, RIGHT = 2, JUMP = 4, ATTACK = 8, SPECIAL = 16, DOWN = 64; let bad = 0; const ok = (n, c, x = '') => { if (!c) bad++; console.log(`  ${c ? 'ok  ' : 'FAIL'} ${n} ${x}`); };
const spots = new Map(), g = river.load(195, 320), { sim, view } = g, S = sim.S, P = sim.PLATS, full = Uint8Array.from(sim.GRID), L = view.V;
const inRock = s => s.S.mode === 'play' && s.blocked(Math.floor(s.S.x + .5), Math.floor(s.S.y)), outside = s => !(s.S.x > 2 && s.S.x < 4799 && s.S.y > -130 && s.S.y < 330);
/* can he get away from here? several simple players try for up to ten seconds each (by then every platform stands again); drowning counts: he is back at a lantern */
function free(s) {
  const from = s.save(), x = s.S.x; let best = 0, how = ''; for (const [d, every, hold] of [[RIGHT, 54, 40], [LEFT, 54, 40], [RIGHT, 90, 40], [LEFT, 90, 40], [RIGHT, 0, 0], [LEFT, 0, 0], [0, 0, 0]]) { s.load(from); const falls = s.S.falls; for (let i = 0; i < 1200; i++) { const wait = d && i < 1 ? 0 : d; s.step(wait | (every && i % every < hold ? JUMP : 0)); best = Math.max(best, Math.abs(s.S.x - x)); if (best > 90 || s.S.falls > falls || s.S.mode === 'end') { s.load(from); return true; } } }
  s.load(from); return false;
}
console.log('down from every platform'); view.start(); let through = 0, rock = 0, out = 0, stuck = [], stays = [], notBack = [], picture = 0;
const world0 = g.view.slam.st && Uint8Array.from(require('./png.cjs').read(require('path').join(__dirname, '../../assets/world.png')).px);
P.forEach((p, i) => { for (const part of [.5, .08, .92]) for (const face of [1, -1]) {
  sim.reset(); view.reset(); view.start(); S.lit.fill(1); S.litAt.fill(-99); S.checkpoint = 1; if (p.what === 'stone' && sim.LV.moonstones[p.n].phase !== null) { while (!sim.stoneOn(p.n, S.t) || sim.stoneOn(p.n, S.t - .4)) { S.tick++; S.t = S.tick / 120; } }
  const x0 = p.what === 'log' ? sim.logX(sim.LV.logs[p.n], S.t) : p.x0; S.x = x0 + (p.x1 - p.x0) * part; S.y = p.y - 1; S.vy = 0; S.ground = false; S.kind = 1; S.face = face; S.prevIn = 0; for (let k = 0; k < 30; k++) sim.step(0); if (!S.ground) { stays.push(`${p.kind}@${p.x0} not stood on`); continue; }
  let broke = 0; for (let t = 0; t < 2 && !broke; t++) { let top = 0; for      /* from the deck under the high bough he lands on the bough first */ (let k = 0; k < 220; k++) { sim.step(!top && S.vy > -50 && !S.ground && k > 8 ? (top = k, 0) : !top || (k > top && k < top + 6) ? JUMP : 0); for (const e of S.events) { if (e.type === 'platbreak') { broke = 1; through++; } if (e.type === 'slam') spots.set(`${Math.round(S.x)},${Math.round(S.y)}`, [Math.round(S.x), Math.round(S.y)]); } if (inRock(sim)) rock++; if (outside(sim)) out++; } }
  if (!broke) stays.push(`${p.kind}@${p.x0}`); if (part === .5 && face === 1) { view.slam.tick(); const w = g.view; } if (!free(sim)) stuck.push(`${p.kind}@${p.x0} at ${S.x.toFixed(0)},${S.y}`); for (let k = 0; k < 1100; k++) sim.step(0); if (S.gone.some(v => v > 0)) { S.x = 2340; S.y = 150; S.ground = false; for (let k = 0; k < 120; k++) sim.step(0); }      // it waits while he stands in it
  if (S.gone.some(v => v > 0)) notBack.push(p.kind + '@' + p.x0);
} });
ok('every platform breaks under him', !stays.length, `${through} broken; ${stays.join(', ')}`); ok('never inside rock, never outside', !rock && !out, `${rock} ${out}`); ok('he always gets away', !stuck.length, stuck.join('; ')); ok('all of them stand again after about 8 s', !notBack.length, notBack.join()); ok('and the ground is exactly as before', full.every((v, i) => v === sim.GRID[i]));
{ const spot = P.findIndex(p => p.x0 === 2420), p = P[spot]; sim.reset(); S.x = 2450; S.y = p.y; S.ground = true; S.kind = 2; for (let k = 0; k < 100; k++) sim.step(k < 34 || (k >= 40 && k < 46) ? JUMP : 0); let back = 0, n = 0; for (; n < 2400 && !back; n++) { S.x = 2450; S.y = p.y + 12; S.vy = 0; S.ground = false; sim.step(0); if (!(S.gone[spot] > 0)) back = 1; } const waited = !back; for (n = 0; n < 200 && S.gone[spot] > 0; n++) { S.x = 2300; S.y = 150; S.vy = 0; sim.step(0); } ok('a platform does not grow back around him, but as soon as he has left', waited && n < 120, `${(n / 120).toFixed(1)} s`); }

/* the picture: what breaks is taken out of the painting and put back to the last pixel */
{ const A = require('path').join(__dirname, '../../assets/'), png = river.png, now = river.load(320, 180), s = now.sim; now.view.start(); s.S.gone.fill(8); now.view.advance(() => 0); const L1 = now.view; let same = 1; const shot1 = now.shot(null, 1); s.S.gone.fill(0); s.reset(); L1.reset(); const a = png.read(A + 'world.png').px; const fresh = river.load(320, 180); for (const x of [40, 430, 900, 1100, 1790, 2040, 2450, 2790, 2990, 3120, 3570]) { for (const q of [now, fresh]) { q.sim.reset(); q.view.reset(); q.view.V.t = 50; q.sim.S.x = x; q.sim.S.y = 150; q.sim.S.ground = false; q.view.snap(); } if (Buffer.compare(now.shot(null, 1), fresh.shot(null, 1))) same = 0; } ok('the painting is put back to the last pixel', same); }

/* ---- players who press anything ---- */
function play(make, players, seconds, name) {
  let seed = 21, steps = 0, rock = 0, out = 0, nan = 0, stuck = [], slams = 0, plats = 0, ends = 0, falls = 0, lost = 0; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  for (let p = 0; p < players; p++) {
    const s = make(), Q = s.S; Q.lit.fill(1); Q.litAt.fill(-99); s.goCheckpoint(p % 8); let inp = 0, bias = p % 2 ? .66 : .5;
    for (let i = 0; i < seconds * 120; i++) {
      if (i % 9 === 0) { const near = s.breakable(Q.x, Q.y, 200); inp = (rnd() < .75 ? (rnd() < bias ? RIGHT : LEFT) : 0) | (rnd() < .45 ? JUMP : 0) | (rnd() < .2 ? ATTACK : 0) | (rnd() < .08 ? SPECIAL : 0) | (rnd() < (near ? .35 : .06) ? DOWN : 0); if (i % 2400 === 0) bias = 1.16 - bias; if (i % 1080 === 1071) { const q = s.PLATS[Math.floor(rnd() * 26)]; if (!(s.S.gone[s.PLATS.indexOf(q)] > 0)) { Q.x = (q.x0 + q.x1) / 2; Q.y = q.y; Q.vy = 0; Q.ground = false; } } }
      s.step(inp); steps++; for (const e of Q.events) { if (e.type === 'slam') { slams++; spots.set(`${Math.round(Q.x)},${Math.round(Q.y)}`, [Math.round(Q.x), Math.round(Q.y)]); } if (e.type === 'platbreak') plats++; } if (!(Q.x === Q.x && Q.y === Q.y && Q.vy === Q.vy)) nan++; if (inRock(s)) { rock++; if (rock < 4) console.log('       in rock', Q.x.toFixed(1), Q.y, Q.slam.at, 'player', p); } if (outside(s)) out++;
      if (i % 1800 === 1799 && Q.mode === 'play' && !free(s)) stuck.push(`${Q.x.toFixed(0)},${Q.y.toFixed(0)}`); if (Q.mode === 'end') { ends++; s.reset(); Q.lit.fill(1); Q.litAt.fill(-99); s.goCheckpoint(Math.floor(rnd() * 7)); }
    } falls += Q.falls;
  }
  ok(`${name}: ${players} players, ${(steps / 7200).toFixed(0)} minutes: never in rock, outside or stuck`, !rock && !out && !nan && !stuck.length, `${slams} slams, ${plats} platforms broken, ${falls} falls into the water, ${ends} reached the goal ${stuck.join('; ')}`);
}
console.log('players who press anything, and slam'); play(() => { sim.reset(); return sim; }, 20, 90, 'river');
play(() => mon.rules().sim, 8, 60, 'with skeletons');

/* ---- skeletons and the slam ---- */
{ const W = (list, x, y) => { const q = mon.rules({ monsters: list, start: { x, y, lantern: 4, zone: 4 } }), s = q.S; for (let i = 0; i < 260; i++) { q.sim.step(0); if (q.sim.health) q.sim.health.state.hp = 10; } return q; };
  const hit = q => { const s = q.S, ev = []; for (let k = 0; k < 130; k++) { q.sim.step(k < 34 || (k >= 38 && k < 44) ? JUMP : 0); for (const e of s.events) if (/break|monhurt|slam$|platbreak/.test(e.type)) ev.push([k, e.type, e.x]); } return ev; };
  let q = W([['sword', 2560, 280]], 2530, 280); const m = q.mon.all[0].state; q.S.x = m.x; let ev = hit(q); ok('a slam on top of a skeleton breaks him at once', ev.some(e => e[1] === 'break'), ev.map(e => e[1]).join());
  q = W([['bow', 2456, 174], ['sword', 2426, 174]], 2440, 174); q.S.x = 2440; ev = hit(q); for (let k = 0; k < 200; k++) q.sim.step(0); ok('who stands on the platform that breaks comes down with it', q.mon.all.every(t => t.state.mode === 'gone' || t.state.mode === 'broken' || t.state.y > 260), q.mon.all.map(t => `${t.state.mode} ${t.state.y}`).join(', ')); }
if (process.argv[2]) { fs.writeFileSync(process.argv[2], JSON.stringify([...spots.values()])); console.log(`       ${spots.size} places written`); }
console.log(bad ? `${bad} FAILED` : 'ALL PASSED'); process.exit(bad ? 1 : 0);
