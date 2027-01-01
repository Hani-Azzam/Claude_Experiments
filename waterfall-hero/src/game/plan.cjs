/* Finds the button presses of the demonstration run: a search over short moves, played in the real simulation,
   from one place of interest to the next.  Writes demo.json.   node plan.cjs */
const fs = require('fs'), path = require('path'), { makeSim, LEFT, RIGHT, JUMP, ATTACK, SPECIAL, unpackDemo, packDemo } = require('./sim.js'), png = require('./png.cjs');
const A = path.join(__dirname, '../../assets/'), LV = JSON.parse(fs.readFileSync(A + 'level.json')), G = png.read(A + 'collision.png').px, sim = makeSim(LV, G), S = sim.S;
const near = LV.moonstones.filter(s => s.phase !== null).map(s => [s.x - 110, s.x + s.w + 110]).concat(LV.logs.map(l => [l.xa - 110, l.xb + l.w + 110])), timed = x => near.some(n => x > n[0] && x < n[1]);
// the tour: 'p x' = that petal, 'at x y' = stand there, 'wait n' = look around for n steps, 'face d' = turn;
// 'combo' = three hits, 'air' = jump and cut, 'slam' = jump and down with the sword, 'throw' = the blade, and wait until it is back at every screen width, 'runcut' = one hit while running right
const TOUR = `wait 120|p 76|at 70 212|wait 20|p 98|at 148 236|face 1|wait 20|combo|wait 30|at 248 238|face 1|throw|p 295|p 396|p 411|wait 30|at 502 196|face 1|combo|air|wait 20|at 620 234|face -1|throw|p 758|p 833|p 1017|at 920 238|p 938|p 1001|wait 20|p 1065|p 1113|wait 20|at 1124 252|at 1164 250|face 1|air|combo|throw|p 1295|at 1530 244|wait 20|slam|at 1628 244|face 1|throw|p 1727|p 1771|p 1836|p 1866|at 1792 243|wait 20|at 1771 212|at 1842 216|wait 100|p 1975|p 2004|p 2047|p 2104|wait 20|at 2150 204|face 1|combo|at 2348 162|wait 60|p 2403|at 2450 174|slam|p 2560|at 2596 176|face 1|throw|p 2669|p 2789|wait 40|p 2902|p 2920|p 3008|wait 30|at 3222 172|face 1|combo|throw|p 3347|p 3410|p 3621|p 3564|p 3580|wait 40|at 3712 107|face 1|throw|p 3809|p 3867|p 3984|wait 20|at 4196 245|face 1|air|combo|throw|p 4350|p 4448|p 4511|p 4620|at 4596 250|face 1|combo|gate`.split('|');
const SHOW = { combo: [[ATTACK, 12], [0, 14], [ATTACK, 12], [0, 14], [ATTACK, 12], [0, 70]], air: [[JUMP, 24], [JUMP | ATTACK, 12], [JUMP, 12], [0, 60]], throw: [[SPECIAL, 12], [0, 168]], slam: [[JUMP, 36], [0, 5], [JUMP, 6], [0, 100]] };
const DIRS = [0, LEFT, RIGHT], MOVES = [];
for (const n of [6, 18, 40]) for (const d of [LEFT, RIGHT]) MOVES.push({ d, n, pen: 0 });
for (const n of [12]) MOVES.push({ d: 0, n, pen: 0 });
for (const d of DIRS) for (const h of [4, 12, 99]) { MOVES.push({ d, j: h, pen: 14 }); for (const sw of [14, 28, 46]) for (const e of DIRS) if (e !== d) MOVES.push({ d, j: h, sw, e, pen: 20 }); }
const inOf = (m, i) => (m.sw !== undefined && i >= m.sw ? m.e : m.d) | (m.j !== undefined && i < m.j ? JUMP : 0);
function play(m, hit) {                                             // returns steps used, or 0 if it ends in the water
  let i = 0, done = false;
  for (; i < 700; i++) {
    sim.step(inOf(m, i)); if (S.mode === 'lost') return 0; done = done || hit();
    if (S.mode === 'end') return i + 1;
    if (S.ground && i + 1 >= (m.n || 8)) return i + 1;
  }
  return 0;
}
class Heap { constructor() { this.a = []; } push(k, v) { const a = this.a; let i = a.length; a.push([k, v]); while (i) { const p = (i - 1) >> 1; if (a[p][0] <= a[i][0]) break; [a[p], a[i]] = [a[i], a[p]]; i = p; } } pop() { const a = this.a, r = a[0], l = a.pop(); if (a.length) { a[0] = l; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= a.length) break; if (c + 1 < a.length && a[c + 1][0] < a[c][0]) c++; if (a[i][0] <= a[c][0]) break; [a[c], a[i]] = [a[i], a[c]]; i = c; } } return r[1]; } }
function seek(tx, ty, isHit) {
  const start = sim.save(), heap = new Heap(), seen = new Set(), H = () => Math.abs(S.x - tx) / LV.physics.run * 120 * 1.15 + Math.abs(S.y - ty) * .3; let n = 0;
  const key = () => `${S.x >> 1},${S.y | 0},${S.vx > 66 ? 2 : S.vx < -66 ? 0 : 1},${timed(S.x) ? Math.floor(S.t % 6 / .15) : 0},${S.kind === 4 ? S.lilies[S.standing].load * 4 | 0 : 0},${S.prevIn & JUMP}`;
  heap.push(H(), { s: start, g: 0, m: null, p: null });
  while (heap.a.length && n < 200000) {
    const q = heap.pop(); sim.load(q.s); if (q.done) { const L = []; for (let e = q; e.m; e = e.p) L.unshift(e.m); console.log('  ', n, 'tries', L.length, 'moves', S.t.toFixed(1), 's'); return L; }
    const k0 = key(); if (seen.has(k0)) continue; seen.add(k0);
    for (const m of MOVES) {
      sim.load(q.s); n++; if (m.j !== undefined && (q.s.prevIn & JUMP)) continue; let hit = isHit(); const u = play(m, () => (hit = hit || isHit())); if (!u) continue;
      const d = m.d, rev = q.m && q.m.d && (m.e || d) && (m.e || d) !== q.m.d ? 16 : 0, g = q.g + u + m.pen + rev; if (!hit && seen.has(key())) continue;
      const mm = Object.assign({ used: u }, m); if (S.prevIn & JUMP) { sim.step(m.sw !== undefined ? m.e : m.d); if (S.mode === 'lost') continue; mm.used++; mm.rel = 1; }
      heap.push(g + (hit ? 0 : H()), { s: sim.save(), g, m: mm, p: q, done: hit });
    }
  }
  return null;
}
const REC = []; const push = v => { REC.push(v); sim.step(v); };
for (const T of TOUR) {
  const [c, a, b] = T.split(' '); process.stdout.write(T + (c === 'wait' ? '\n' : ''));
  if (c === 'face') { for (let i = 0; i < 4; i++) push(a > 0 ? RIGHT : LEFT); for (let i = 0; i < 14; i++) push(0); continue; }
  if (SHOW[c]) { for (const [v, n] of SHOW[c]) for (let i = 0; i < n; i++) push(v); if (S.blade.at !== 'hand' || S.mode !== 'play') throw Error(T + ' ended badly'); console.log(); continue; }
  if (c === 'wait') { for (let i = 0; i < +a; i++) push(0); continue; }
  let L; const s0 = sim.save();
  if (c === 'p') { const i = sim.PETALS.findIndex(p => p.x === +a); if (S.petals[i]) { console.log('   already'); continue; } L = seek(+a, sim.PETALS[i].y + 12, () => S.petals[i]); }
  else if (c === 'at') L = seek(+a, +b, () => S.ground && Math.abs(S.x - a) < 8 && Math.abs(S.y - b) < 6);
  else L = seek(LV.goal.x - 40, 252, () => S.mode === 'end');
  if (!L) { console.log('  NOT FOUND from', s0.x, s0.y); process.exit(1); }
  sim.load(s0);
  for (const m of L) for (let i = 0; i < m.used; i++) push(m.rel && i === m.used - 1 ? (m.sw !== undefined ? m.e : m.d) : inOf(m, i));
}
const steps = REC.length; for (let i = 0; i < 40; i++) REC.push(0);
const out = packDemo(REC);
fs.writeFileSync(path.join(__dirname, 'demo.json'), JSON.stringify({ steps, keys: out }));
sim.reset(); for (const v of unpackDemo(out)) sim.step(v);
console.log({ seconds: steps / 120, bytes: out.length, petals: S.petalCount, lanterns: S.lit.reduce((a, b) => a + b), secrets: S.secrets.join(''), falls: S.falls, jumps: S.jumps, mode: S.mode, x: S.x });
