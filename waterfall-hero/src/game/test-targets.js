/* STAND-INS to try the moves on: straw dummies and loose stones. Delete this file (and its two lines in view.js and build.cjs) when the monsters
   and the living world are in. Each one is a target as described in SHARED-PLAN.md; addTestTargets returns a function that draws them. */
const TEST_DUMMIES = [[178, 227], [300, 216], [528, 196], [1194, 250], [2162, 204], [2606, 176], [3264, 174], [4222, 244], [4606, 250]];
const TEST_STONES = [[120, 236], [212, 238], [236, 238], [346, 232], [500, 196], [1140, 250], [1660, 232, 'crystal'], [2066, 204, 'crystal'], [2452, 174], [3190, 172], [3744, 108], [4196, 244], [4650, 250], [4766, 250]];
function addTestTargets(sim) {
  const G = sim.GRID, W = sim.LV.w, all = [], rock = (x, y) => y >= 0 && y < 320 && x >= 0 && x < W && G[(y | 0) * W + (x | 0)] === 1, top = (x, y) => { for (let q = y - 12; q < y + 14; q++) if (G[q * W + x]) return q; return y; };
  const add = (kind, x, y, hp, material, step, box, hit) => { const home = { x, y: top(x, y) }, st = {}, t = { kind, state: st, material, home, reset() { Object.assign(st, { x: home.x, y: home.y, vx: 0, vy: 0, hp, off: 0, a: 0, va: 0, still: true }); }, step: dt => { if (st.off > 0) { st.off -= dt; if (st.off <= 0) t.reset(); } else step(st, dt, t); }, box: () => st.off > 0 ? null : box(st), hit: h => { hit(st, h, t); if (st.hp <= 0) { st.off = 3; sim.ev('break', { x: st.x, y: st.y - 8, dir: h.dir, material: t.material }); } return true; } }; t.reset(); all.push(sim.addTarget(t)); };
  for (const [x, y] of TEST_DUMMIES) add('dummy', x, y, 9, 'wood', (s, dt) => { s.va += (-s.a * 260 - s.va * 7) * dt; s.a += s.va * dt; if (!G[s.y * W + s.x]) { s.off = 9; sim.ev('break', { x: s.x, y: s.y - 8, dir: 0, material: 'wood' }); } }, s => ({ x0: s.x - 7, x1: s.x + 7, y0: s.y - 29, y1: s.y }), (s, h) => { s.hp -= h.power; s.va += h.dir * (70 + 45 * h.power); });
  for (const [x, y, m] of TEST_STONES) add('stone', x, y, 5, m || 'stone', (s, dt) => {
    if (s.still && G[s.y * W + (s.x | 0)]) return; s.still = false; s.vy += 900 * dt; let nx = s.x + s.vx * dt; if (rock(nx + Math.sign(s.vx) * 5, s.y - 4)) { s.vx *= -.45; nx = s.x; } s.x = nx; const ny = s.y + s.vy * dt; let hit = false;
    if (s.vy > 0) for (let q = Math.floor(s.y) + 1; q <= Math.floor(ny) + 1; q++) if (q < 320 && G[q * W + (s.x | 0)]) { s.y = q; hit = true; break; } if (hit) { if (s.vy > 70) { s.vy *= -.38; s.vx *= .7; } else { s.vy = 0; s.vx *= Math.max(0, 1 - 7 * dt); if (Math.abs(s.vx) < 3) { s.vx = 0; s.still = true; } } } else s.y = ny;
    if (s.y > 312 || s.x < 6 || s.x > W - 6) s.off = 3;
  }, s => ({ x0: s.x - 6, x1: s.x + 6, y0: s.y - 9, y1: s.y }), (s, h) => { s.hp -= h.power; s.still = false; s.vx = h.dir * (50 + 45 * h.power); s.vy = -(70 + 35 * h.power); });
  const ROWS = ['...###...', '..#####..', '..#####..', '..#####..', '...###...', '....#....', '#########', '#########', '..#####..', '..#####..', '..#####..', '..#####..', '...###...', '..#####..', '..#####..', '...#.#...', '....#....', '....#....', '....#....', '....#....', '....#....', '....#....', '....#....', '....#....', '....#....', '...###...'], STONE = ['...#####...', '..#######..', '.#########.', '###########', '###########', '###########', '.#########.', '..#######..'];
  return function draw(R, camx, camy) {
    for (const t of all) {
      const s = t.state; if (s.x < camx - 30 || s.x > camx + R.vw + 30 || (s.off > 0 && t.kind === 'stone')) continue; const X = Math.round(s.x) - camx, Y = Math.round(s.y) - camy;
      if (t.kind === 'dummy') { const from = s.off > 0 ? 17 : 0; for (let p = 0; p < 2; p++) ROWS.forEach((r, j) => { if (j < from) return; const lean = Math.round(Math.max(-7, Math.min(7, s.a)) * (26 - j) / 26); for (let i = 0; i < 9; i++) if (r[i] === '#') { const x = X + i - 4 + lean, y = Y - 25 + j; if (!p) { R.dot(x - 1, y, 34); R.dot(x + 1, y, 34); R.dot(x, y - 1, 34); } else R.dot(x, y, j > 15 ? (i < 4 ? 30 : 29) : j === 5 || j === 12 ? 30 : i < 3 ? 32 : (i * 3 + j * 5) % 7 === 0 ? 30 : i > 5 ? 31 : j % 3 ? 32 : 31); } }); }
      else { const c = t.material === 'crystal' ? [215, 216, 217] : [8, 10, 12]; STONE.forEach((r, j) => { for (let i = 0; i < 11; i++) if (r[i] === '#') { const e = j === 7 || r[i + 1] !== '#' || r[i - 1] !== '#' && j > 4; R.dot(X + i - 5, Y - 8 + j, e ? 20 : j < 2 || (i < 4 && j < 4) ? c[2] : i + j > 9 ? c[0] : c[1]); } if (s.hp <= 3) R.dot(X + (j % 3) - 1, Y - 8 + j, 20); }); }
    }
  };
}
if (typeof module !== 'undefined') module.exports = { addTestTargets };
