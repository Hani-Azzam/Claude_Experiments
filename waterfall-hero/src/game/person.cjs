/* Two programs that play level one like people, for level-test.cjs (part regrow). Everything comes from seeds, the same every time.
   ready(g)                                gives a game of level-game.cjs (rules) what they need: g.step, g.fresh, the gate open
   vandal(g, seed, x0, x1, secs, type)     breaks, lifts, throws and carries what he finds between x0 and x1. type: mix, masher, carry, cut, slam, throw, push, blade
   runner(g, seed, goal, secs, {late})     an ordinary person who wants to go to the right: presses up to `late` seconds too early or too late */
const L = 1, R = 2, J = 4, A = 8, B = 16, H = 32, DN = 64;
/* zones of level one: [name, x0, x1, goal]; places where heavy things would hurt most */
const ZONES = [['pool', 150, 470, 566], ['garden', 566, 816, 900], ['hollow', 760, 900, 960], ['bridge', 900, 1110, 1180], ['bank', 1100, 1220, 1340], ['watch', 1220, 1392, 1450], ['longstone', 1400, 1600, 1645], ['curtain', 1590, 1760, 1830], ['cave', 1832, 2110, 2180], ['chain', 2110, 2340, 2410], ['wall', 2380, 2640, 2690], ['hollow2', 2680, 2860, 2900], ['tower', 2850, 3000, 3040], ['towers', 3000, 3250, 3290], ['glade', 3250, 3430, 3480], ['pines', 3426, 3600, 3690], ['shrine', 3660, 3900, 3990], ['crest', 3980, 4130, 4200], ['slope', 4100, 4310, 4370], ['gorge', 4290, 4540, 4580], ['archer', 4520, 4660, 4700], ['ring', 4640, 5020, 5130]];
const CHOKES = [840, 870, 1045, 1070, 1106, 1320, 1436, 1506, 1650, 1704, 2400, 2450, 2490, 2550, 2610, 2736, 2766, 3420, 3670, 3772, 3876, 4352, 4442, 4528, 5104, 5136];
function ready(g) {
  g.chokes = CHOKES; g.open = () => { g.S.gate = 1; g.S.gateT = -99; g.sim.stand.at = 'done'; }; g.fresh = () => { g.sim.reset(); g.open(); g.rec = null; return g; };
  g.step = i => { g.sim.view = { x0: g.S.x - 70, x1: g.S.x + 125 }; g.sim.step(i); if (g.seen) g.seen(); if (g.rec) { const r = g.rec, n = r.length; if (n && r[n - 2] === i) r[n - 1]++; else r.push(i, 1); } return g.S; }; return g.fresh();
}
const dice = seed => { let sd = (seed * 7919 + 13) % 2147483647 || 1; const f = () => (sd = sd * 16807 % 2147483647) / 2147483647; f(); f(); f.rr = (a, b) => a + (b - a) * f(); f.pick = a => a[Math.floor(f() * a.length)]; f.bell = s => (f() + f() + f() - 1.5) / 1.5 * s * 1.5; return f; };      // bell(s): mostly within +-s
const packRLE = a => { let s = ''; for (let i = 0; i < a.length; i += 2) s += (i ? ' ' : '') + a[i] + '*' + a[i + 1]; return s; };
const play = (g, s) => { for (const q of s.split(' ')) { const [m, n] = q.split('*').map(Number); for (let i = 0; i < n; i++) g.step(m); } };
function floorAt(g, x, y0 = 40) { const W = g.LV.w, G = g.sim.GRID, X = Math.round(x); const roof = X >= 1830 && X < 2690 ? 182 : y0; for (let y = roof; y < 318; y++) if (G[y * W + X] === 1) { let top = y; for (let q = X - 6; q < X + 6; q++) for (let k = y - 40; k < y; k++) if (k > roof && G[k * W + q] === 1) { top = Math.min(top, k); break; } return top; } return 320; }
function put(g, x, y) { const S = g.S; S.x = x; S.y = y === undefined ? floorAt(g, x) : y; S.vx = S.vy = 0; S.ground = false; S.kind = 1; S.standing = -1; while (g.sim.blocked(Math.round(S.x), Math.floor(S.y)) && S.y > 30) S.y--; if (g.sim.world) { g.sim.world.T.safeX = S.x; g.sim.world.T.safeY = S.y; } }
const deepAt = (g, x, y) => g.LV.water.find(w => w.kind === 'deep' && x > w.x0 && x < w.x1 && y > w.y + 4);
/* highest row between a and b that holds him at x, or 0: same answer as sim.support, without its slow parts */
function rowAt(g, x, a, b) { const sim = g.sim; const W = g.LV.w, G = sim.GRID, X = Math.floor(x + .5); a = Math.max(0, Math.ceil(a - 1e-6)); b = Math.min(319, Math.floor(b)); let best = 9999; scan: for (let y = a; y <= b; y++) for (let q = X - 6; q < X + 6; q++) if (q >= 0 && q < W && G[y * W + q]) { best = y; break scan; } const q = sim.world.support(x, a, b, best); if (q) best = q.y; return best === 9999 ? 0 : best; }
/* rows he could stand on above x, from the highest down, between ya and yb */
function rows(g, x, ya, yb) { const out = []; let a = ya; for (let i = 0; i < 6 && a <= yb; i++) { const y = rowAt(g, x, a, yb); if (!y) break; out.push(y); if (g.sim.GRID[y * g.LV.w + Math.round(x)] === 1) break; a = y + 8; } return out; }

/* ---------- somebody who breaks things ---------- */
function vandal(g, seed, x0, x1, secs, type = 'mix') {
  const { S, sim } = g, W = sim.world, r = dice(seed), P = () => W ? W.P : { b: [], ropes: [] }; let left = Math.round(secs * 120); const keep = g.rec; g.rec = []; const st = (i, n = 1) => { for (; n > 0 && left > 0; n--, left--) { g.step(i); if (!(S.x > 0 && S.y < 400)) throw new Error('out of the world'); } };
  const go = (x, near = 6, most = 420) => { let still = 0, last = S.x; for (let i = 0; i < most && left > 0; i++) { const d = x - S.x; if (Math.abs(d) < near) return true; const k = d > 0 ? R : L; let inp = k; if (S.ground && g.hop-- <= 0) { let gap = true; for (let y = S.y - 4; y < S.y + 30 && gap; y += 2) if (sim.support(S.x + Math.sign(d) * 12, y, y + 2, S.t)) gap = false; if (gap && deepAt(g, S.x + Math.sign(d) * 14, 290) || still > 10) g.jumpFor = 44; g.hop = 4; } if (g.jumpFor > 0) { g.jumpFor--; inp |= J; } st(inp); still = Math.abs(S.x - last) < .3 ? still + 1 : 0; last = S.x; if (still > 150) return false; } return Math.abs(x - S.x) < near; }; g.hop = 0; g.jumpFor = 0;
  const face = d => { if (S.face !== d) st(d > 0 ? R : L, 3); }, cut = n => { for (let i = 0; i < n; i++) { st(A, 6); st(0, 15); } }, jumpTo = d => { st(J | d, 30); };
  const slam = () => { st(0, 3); st(J, 26 + r() * 12 | 0); st(0, 4); st(DN, 8); st(0, 60); }, tap = () => { st(H, 6); st(0, 4); }, held = () => sim.hands && S.grab.b >= 0;
  const loose = () => { const a = P().b.filter(b => b && b.on && b.mode !== 3 && b.x > x0 && b.x < x1 && !/mark|lamppost|shard|stick|chunk/.test(b.kind)); for (const q of P().ropes) if (q && q.on && q.planks && q.x1 > x0 && q.x0 < x1) { a.push({ rope: q, kind: 'bridge', x: r.rr(q.x0, q.x1), y: q.y0, hw: 10, r: 0 }); } return a; };
  const plats = () => sim.PLATS.filter((p, i) => !S.gone[i] && p.x1 > x0 && p.x0 < x1);
  while (left > 0 && S.mode !== 'end') {
    if (S.mode !== 'play') { st(0, 10); continue; } if (S.x < x0 - 60 || S.x > x1 + 60) { go(r.rr(x0, x1), 10, 700); }
    const q = r(); if (type === 'masher' || (type === 'mix' && q < .2)) { for (let i = 0; i < 12 && left > 0; i++) { const d = S.x < x0 - 30 ? 0 : S.x > x1 + 30 ? .6 : r(); let inp = d < .46 ? R : d < .84 ? L : 0; const k = r(); inp |= k < .28 ? J : k < .55 ? A : k < .63 ? B : k < .85 ? H : k < .93 ? DN : 0; st(inp, 6 + r() * 46 | 0); } continue; }
    const list = loose(), b = list.length ? r.pick(list) : null; if (!b) { const p = plats(); if (p.length && r() < .7) { const a = r.pick(p); go((a.x0 + a.x1) / 2, 8); slam(); } else { go(r.rr(x0, x1), 8); cut(1); st(J, 20); } continue; }
    const big = /rock34|slab|rock20|log|trunk|pulled|raft|half|post|lump/.test(b.kind), what = type !== 'mix' ? type : r.pick(big ? ['carry', 'carry', 'carry', 'throw', 'cut', 'slam', 'push', 'blade'] : ['cut', 'slam', 'throw', 'blade', 'cut', 'carry']), side = r() < .5 ? -1 : 1, off = (b.r || b.hw || 8) + 14;
    if (what === 'cut') { go(b.x - side * off, 7); face(side); if (b.y < S.y - 46) { st(J, 24); cut(1); } else cut(3 + r() * 4 | 0); }
    else if (what === 'blade') { go(b.x - side * (off + 30), 9); face(side); if (b.y < S.y - 34) st(J, 18); st(B, 6); st(0, 70); }
    else if (what === 'slam') { go(b.x + r.rr(-6, 6), 7); slam(); if (r() < .4) slam(); }
    else if (what === 'push') { go(b.x - side * (off + 6), 7); st(side > 0 ? R : L, 120 + r() * 360 | 0); }
    else { /* lift it, carry it somewhere, throw it or set it down */ go(b.x - side * (off - 6), 7); face(side); for (let i = 0; i < 3 && !held() && left > 0; i++) { tap(); st(0, 50); } if (held()) { const c = g.chokes && g.chokes.filter(c => c > x0 - 40 && c < x1 + 40); if (what === 'carry') go(c && c.length && r() < .7 ? r.pick(c) + r.rr(-20, 20) : r.rr(x0, x1), 8, 600); face(r() < .5 ? 1 : -1); if (r() < .5) { st(H, 34); st(0, 40); if (held()) { tap(); st(0, 40); } } else { if (r() < .4) st(J, 16); tap(); st(0, 50); } } }
  }
  const out = g.rec; g.rec = keep; return packRLE(out);
}

/* ---------- an ordinary person who wants to go on ----------
   sees the floor ahead, decides late (reaction), presses jump up to `late` seconds too early or too late, holds it for a length that is often wrong,
   steers in the air towards the place he wants to reach and lets go a bit too early or late. When he does not get on he tries: again, a longer run-up, a strike, a slam, waiting, going back */
function runner(g, seed, goal, secs, o = {}) {
  const { S, sim } = g, W = sim.world, r = dice(seed * 31 + 5), late = o.late || .12, log = { falls: 0, t: 0, best: S.x, stuckAt: 0, tries: {} }; let left = Math.round(secs * 120); const all = left; if (o.rec) g.rec = [];
  let over = false; const st = (i, n = 1) => { for (; n > 0 && left > 0 && !over; n--, left--) { g.step(i); if (S.events.some(e => e.type === 'lost')) { log.falls++; (log.at = log.at || []).push(Math.round(S.x)); } if (S.x > log.best) log.best = S.x; if (S.x >= goal && S.ground || S.mode === 'end') over = true; } };
  const sup = (x, a, b) => sim.support(x, a, b, S.t), blockedAt = (x, y) => sim.blocked(Math.round(x), Math.floor(y));
  /* looks at the next 130 px: where the floor he walks on ends, what stands in the way, where the next place to land is */
  function look(f) {
    let y = S.y, edge = 0, wall = 0; for (let d = 2; d < 130; d += 3) { const x = S.x + f * d, t = rowAt(g, x, y - 6, y + 7); if (t) { if (blockedAt(x, t)) { wall = d; break; } y = t; } else { if (blockedAt(x, y)) wall = d; else edge = d; break; } }
    const q = { f, edge, wall, y }; if (edge) { /* harmless drop, or deep water? While he falls he goes on a little */ const x = S.x + f * (edge + 3), low = rowAt(g, x, y, 318) || 320, far = Math.sqrt(2 * (low - y) / 1790) * 110; q.low = low; q.deadly = low > 318 || [0, far / 2, far, far + 8].some(d => { const X = x + f * d, t = rowAt(g, X, y, 318); return !t || !!deepAt(g, X, t); }); if (q.deadly) for (let d = edge + 8; d < edge + 110; d += 4) { const X = S.x + f * d, rr = rows(g, X, y - 54, y + 70).filter(t => !deepAt(g, X, t) && !blockedAt(X, t)); if (rr.length) { if (!q.land) { q.land = d; q.landY = rr[0]; } q.far = d; } else if (q.land) break; } }
    return q;
  }
  const react = () => st(0, r.rr(.14, .3) * 120 | 0);
  /* a jump over a gap or on to something: take-off when the edge is `m` px ahead, with his mistakes */
  function leap(f, q) {
    const d = f > 0 ? R : L, err = r.bell(late), m = q.wall ? r.rr(10, 26) : 7; let wait = (q.edge || q.wall) - m, n = Math.round((wait / 110 + err) * 120); while (n-- > 0 && S.ground && !over && left > 0 && S.mode === 'play') st(d);
    const hold = r() < .25 ? r.rr(.07, .2) : r.rr(.2, .5), aim = q.land ? S.x + f * (q.land + Math.min(14, (q.far - q.land) / 2 + 4)) - f * 0 : S.x + f * 200, tgt = q.land ? aim - f * 0 : aim; (log.leaps = log.leaps || []).push([Math.round(S.x), Math.round(S.y), Math.round(hold * 100) / 100, q.edge ? 'edge' : 'wall', q.land ? Math.round(tgt) : 0, q.landY || 0]); let h = Math.round(hold * 120), i = 0; st(d | J); h--; const release = Math.round(r.bell(late) * 120);
    let passed = 0; for (; i < 120 && !over && left > 0 && S.mode === 'play'; i++) { if (S.ground && i > 2) break; if ((tgt - S.x) * f < 6) passed++; const steer = passed > Math.max(0, release + 6) ? 0 : d; st(steer | (h-- > 0 ? J : 0)); }
    if (S.ground && (q.land || q.deadly)) st(d, r.rr(0, late * 1.5) * 120 | 0);      // he lets go a little too late
    if (q.land || q.deadly) st(0, r.rr(.1, .3) * 120 | 0);
  }
  if (W && S.grab.b >= 0) { st(H, 6); st(0, 30); } let mark = S.x, eye = 0, mood = 0, lastTry = left;
  while (!over && left > 0) {
    if (S.mode !== 'play') { st(0, 6); if (S.mode === 'play') react(); continue; } if (!S.ground) { st(R); continue; }
    if (Math.abs(S.x - mark) > 26 && S.x > mark) { mark = S.x; lastTry = left; mood = 0; } if (++eye % 3) { st(R); continue; } const q = look(1);
    if (lastTry - left > 120 * 1.6) { /* he does not get on: something else */ mood++; lastTry = left; const k = r.pick(['back', 'back', 'strike', 'strike', 'hop', 'hop', 'wait', 'slam', 'lift', 'far']); log.tries[k] = (log.tries[k] || 0) + 1; react();
      const away = n => { const w = look(-1); for (let i = 0; i < n && left > 0 && S.ground; i++) { if (i % 6 === 0) { const w = look(-1); if (w.deadly && w.edge < 16) break; if (w.wall && w.wall < 8) { st(L | J, 30); while (!S.ground && left > 0 && S.mode === 'play') st(L); } } st(L); } };
      if (k === 'back') away(r.rr(20, 70)); else if (k === 'far') away(r.rr(70, 190)); else if (k === 'strike') { if (S.face < 0) st(R, 3); for (let i = 0; i < 4; i++) { st(A, 7); st(0, 16); } } else if (k === 'hop') { st(R | J, r.rr(24, 60) | 0); while (!S.ground && left > 0 && S.mode === 'play') st(R); } else if (k === 'wait') st(0, r.rr(100, 260) | 0); else if (k === 'slam') { st(J, 30); st(0, 6); st(J, 8); st(0, 60); } else if (k === 'lift' && W) { st(H, 7); st(0, 50); if (S.grab.b >= 0) { st(L, 20); st(H, 7); st(0, 30); } }
      continue; }
    if (q.wall && q.wall < 34) { leap(1, q); continue; }
    if (q.edge && q.deadly && q.edge < 44) { if (log.falls && r() < .5 && q.edge > 14) { /* careful after a fall: walks up to the edge, stops, then jumps */ st(R, Math.max(0, Math.round((q.edge - r.rr(8, 14)) / 110 * 120))); st(0, r.rr(20, 50) | 0); const z = look(1); if (z.edge) leap(1, z); continue; } leap(1, q); continue; }
    st(R);
    }
  log.t = (all - left) / 120; log.ok = over; log.x = Math.round(S.x); log.y = Math.round(S.y); log.best = Math.round(log.best); if (o.rec) { log.inputs = packRLE(g.rec); g.rec = null; } return log;
}
module.exports = { ready, ZONES, CHOKES, put, floorAt, rows, deepAt, vandal, runner, dice, packRLE, play, L, R, J, A, B, H, DN };
