/* What carries him comes back: platforms made of things (rope bridge, slabs on legs, hanging floors, beams and their posts, the big mushroom) grow again at home
   like the boughs and ledges of sim.js, 8 seconds after the last blow. Toys stay broken. Rules only, deterministic. addRegrow(sim) after addStand; the list is LV.regrow.
     what: kinds of LV.things that come back, or at: single entries [what, x]; not: entries that somebody else brings back (the last stand)
     ways: narrow places of the way [x0, x1, y0, y1]: something huge that was carried there and lies about crumbles after the same time
   A home is one entry of LV.things. st.t[k]: seconds until home k stands again, 0 = it stands. It is a target like everything else, so RESET, save and load work by themselves.
   What may hold it up: what it hangs on or stands on (that comes first), and the hero, as long as it would be put into his body: then it stays half grown (HOLD). Fire does not: the magic puts it out.
   Whoever comes down on it in the last CATCH seconds is caught: what looks finished carries him.
   Things in its place crumble. Events: platgrow and platback as for the boughs, with x0, x1 instead of i; hush: another one that grows with it makes the sound. */
const REGROW = { FOR: 8, GROW: .7, SOON: 2, HOLD: .35, CATCH: .3, LIFT: 12, LATE: 1e-6, SHOW: 320, LOOK: 4 };      // LIFT: boards this far above his feet take him up; SHOW: farther away it comes back without a show; LOOK: every so many steps it looks round

function addRegrow(sim) {
  const LV = sim.LV, cfg = LV.regrow, world = sim.world; if (!cfg || !world) return null;
  const S = sim.S, { P, Y, T } = world, LIST = LV.things, HALF = LV.physics.body_w / 2, BH = LV.physics.body_h, st = {}, homes = [];
  const ORDER = ['bpost', 'frame', 'platform', 'log', 'raft0', 'raft', 'bridge', 'shroom'], SOLID = b => b.kind !== 'frame' && b.kind !== 'bpost';      // posts stand behind him, they are never in his way

  /* ---- the homes: each remembers how it looked when everything was whole, and what must stand before it ---- */
  LIST.forEach((q, i) => {
    if (cfg.at ? !cfg.at.some(([w, x]) => w === q[0] && x === q[1]) : !cfg.what.includes(q[0]) || (cfg.not || []).some(n => n[0] === q[0] && n[1] === q[1])) return;
    const copy = o => JSON.parse(JSON.stringify(o)), body = P.b.filter(b => b.on && b.of === i).sort((a, b) => a.seq - b.seq).map((b, j) => Object.assign(copy(b), { n: -1, seq: -1 - i * 8 - j })), rope = P.ropes.filter(r => r.on && r.of === i).map(copy); if (!body.length && !rope.length) return;
    const box = [1e9, 1e9, -1e9, -1e9]; for (const b of [...body, ...rope]) { box[0] = Math.min(box[0], b.x0); box[1] = Math.min(box[1], b.y0); box[2] = Math.max(box[2], b.x1); box[3] = Math.max(box[3], b.y1); }
    homes.push({ i, what: q[0], x: q[1], y: q[2], body, rope, box, needs: [], above: [], mat: q[0] === 'platform' ? 'stone' : q[0] === 'shroom' ? 'leaf' : 'wood' });
  });
  homes.sort((a, b) => ORDER.indexOf(a.what) - ORDER.indexOf(b.what) || b.y - a.y || a.x - b.x);
  const holds = (h, x, y) => h.body.some(b => b.kind !== 'frame' && x > b.x0 - 6 && x < b.x1 + 6 && y > b.y0 - 7 && y < b.y1 + 9);
  homes.forEach((h, k) => homes.slice(0, k).forEach((n, j) => { if (h.what === 'bridge' ? /bpost|frame/.test(n.what) && h.rope[0] && (holds(n, h.rope[0].A.x, h.rope[0].A.y) || holds(n, h.rope[0].B.x, h.rope[0].B.y)) : h.what === 'raft' ? n.what === 'frame' && holds(n, h.x, h.y) : h.what === 'platform' && n.what === 'platform' && h.y < n.y - 20 && Math.abs(h.x - n.x) < 50 && Math.abs(n.body[2].y0 - h.y) < 4) { h.needs.push(j); n.above.push(k); } }));
  const HOME = new Map(homes.map((h, k) => [h.i, k])), found = homes.map(() => ({ n: 0, main: null, rope: null })), busy = () => !api.off && LV.things === LIST;

  /* ---- is it whole? 0, or how much of it is missing ---- */
  const near = (b, q, dx, dy, a) => Math.abs(b.x - q.x) < dx && Math.abs(b.y - q.y) < dy && Math.abs(b.a) < a, tied = b => { let n = 0; for (const l of P.links) if (l.on && l.b === b.n) n++; return n; };
  const live = r => r && r.on && !r.cut && r.A.t && r.B.t;
  function missing(h, f) {
    const b = f.main, q = h.body[h.body.length - 1]; if (h.what === 'bridge') { if (!live(f.rope)) return 99; let n = 0; h.rope[0].planks.forEach((p, j) => { if (p.on && !f.rope.planks[j].on) n++; }); return n; }
    if (h.what === 'platform') return b && near(b, q, 14, 7, .25) ? 3 - f.n : 4 - f.n; if (h.what === 'frame') return 3 - f.n; if (h.what === 'raft') return b ? 2 - Math.min(2, tied(b)) : 3; if (h.what === 'log' || h.what === 'raft0') return b && near(b, q, 20, 12, .4) ? 0 : 1; return b ? 0 : 1;
  }
  const MAIN = { platform: /^slab/, frame: /^beam/, raft: /^raft/, raft0: /^raft/, log: /^log$/, bpost: /^bpost/, shroom: /^shroom/ };
  function look() {
    for (const f of found) { f.n = 0; f.main = f.rope = null; } for (const b of P.b) { if (!b.on || b.of < 0 || b.mode === 3) continue; const k = HOME.get(b.of); if (k === undefined) continue; const f = found[k]; f.n++; if (MAIN[homes[k].what].test(b.kind)) f.main = b; }
    for (const r of P.ropes) if (r.on && r.planks && HOME.has(r.of) && live(r)) found[HOME.get(r.of)].rope = r;
  }
  /* a post or beam that burnt through after what hung on it comes back together with that, but not before 2 seconds: one fire, one wait */
  const lately = h => P.b.some(b => b.on && b.char && (b.from === h.i || b.of === h.i)) ? h.above.reduce((t, k) => st.t[k] > 0 ? Math.min(t, Math.max(REGROW.SOON, st.t[k])) : t, REGROW.FOR) : REGROW.FOR;
  /* no flame and no burning lamp may wait under the new wood */
  function quench(h) {
    const [x0, y0, x1, y1] = h.box, at = (x, y) => x > x0 - 10 && x < x1 + 10 && y > y0 - 10 && y < y1 + 10; T.flames = T.flames.filter(f => !at(f.x, f.y)); for (const q of [...T.plants, ...T.trees]) if (q.fire > 0 && at(q.x, q.y - 3)) { q.fire = 0; q.char = 1; }
    for (const b of P.b) if (b.on && b.mode === 1 && (b.burn > 0 || b.burning && !world.linked(b)) && at(b.x, b.y)) { b.burn = b.burning = b.heat = 0; sim.ev('quench', { x: b.x, y: b.y }); } for (const r of P.ropes) if (r.on && r.fire && r.x1 > x0 && r.x0 < x1) for (let i = 0; i < r.fire.length; i++) if (r.fire[i] > 0 && at(r.X[i], r.Y[i])) r.fire[i] = r.heat[i] = 0;
  }

  /* ---- what lies about ---- */
  const standsOn = b => S.mode === 'play' && S.ground && S.kind === 6 && S.standing === b.n;
  const line = (r, x) => { for (let i = 0; i < r.X.length - 1; i++) { const a = r.X[i], b = r.X[i + 1]; if (x >= Math.min(a, b) && x <= Math.max(a, b) && b !== a) return r.Y[i] + (r.Y[i + 1] - r.Y[i]) * (x - a) / (b - a) - 1.5; } return null; };
  /* does it lie where the new one will be? What flies past does not count, nor what belongs to another home that is whole */
  function inPlace(h, b) {
    if (!b.on || b.mode !== 1 || b.vx * b.vx + b.vy * b.vy > 3600 || b.x1 < h.box[0] || b.x0 > h.box[2] || b.y1 < h.box[1] || b.y0 > h.box[3] || b.of === h.i) return false; const k = HOME.get(b.of); if (k !== undefined && !st.t[k]) return false;
    if (h.rope.length && h.what === 'bridge') { const r = h.rope[0], x = Math.max(r.X[0] + 1, Math.min(r.X[r.X.length - 1] - 1, b.x)), y = line(r, x), now = P.ropes.find(q => q.on && q.planks && q.of === h.i && live(q)), d = now && Y.deck(now, b.x); return !(d && Math.abs(b.y1 - d.y) < 5) && b.y1 > y + 2 && b.y0 < y + 2; }
    return h.body.some(q => SOLID(q) && Y.overRect(b, q.x0, q.y0, q.x1, q.y1, .6));
  }
  /* the old pieces go: dust at once, but what he holds stays in his hands (and goes as long after he let go of it as everything needs to grow) */
  function clear(h) {
    const home = b => h.body.some(q => q.kind === b.kind && near(b, q, 1.6, 1.6, .05)); quench(h); for (const j of h.needs) { quench(homes[j]); for (const b of P.b) if (b.on && b.of === homes[j].i) b.burn = b.heat = 0; }
    for (const b of P.b) { if (!b.on) continue; if (b.from === h.i || (b.of === h.i && (b.mode === 3 || !home(b)))) { b.of = b.from = -1; b.old = b.mode === 3 ? REGROW.FOR : .01; } else if (inPlace(h, b) && !standsOn(b) && !(b.die > 0)) { b.die = .6; const k = HOME.get(b.of); if (k !== undefined) st.miss[k] = 99; } }      // what is cleared away here is no new blow for its own home
  }

  /* ---- the hero ---- */
  const inBody = (q, x, y) => x + HALF - 1 > q.x0 && x - HALF + 1 < q.x1 && y - 1 > q.y0 && y - BH + 5 < q.y1;      // under a slab his hair touches it, as it always did
  /* would it be put into his body? A floor just above his feet takes him up instead. While he comes out of the water the place where he will stand counts */
  function inWay(h) {
    for (const [x, y] of S.mode === 'lost' ? [[S.x, S.y], [T.safeX, T.safeY]] : [[S.x, S.y]]) { let top = 1e9, hit = 0; for (const q of h.body) if (SOLID(q) && inBody(q, x, y)) { hit = 1; top = Math.min(top, q.y0); } if (hit && !(S.ground && S.mode === 'play' && y - top <= REGROW.LIFT && !sim.blocked(Math.floor(x + .5), Math.floor(top)))) return true; } return false;
  }
  function lift(h) { if (!S.ground || S.mode !== 'play') return; for (const b of P.b) if (b.on && b.of === h.i && SOLID(b) && world.standable(b) && inBody(b, S.x, S.y) && S.y - b.y0 <= REGROW.LIFT) { S.y = Math.round(b.y0); S.kind = 6; S.standing = b.n; T.rideN = -1; } }

  /* he is falling and about to touch the place where it will carry him */
  function catches(h) {
    if (S.mode !== 'play' || S.ground || !(S.vy > 0)) return false; const on = y => y !== null && y - S.y >= -1 && y - S.y < 5;
    if (h.what === 'bridge') { const X = h.rope[0].X; return S.x > X[0] && S.x < X[X.length - 1] && on(line(h.rope[0], S.x)); } return h.body.some(q => SOLID(q) && q.kind !== 'post' && S.x + HALF > q.x0 + 1 && S.x - HALF < q.x1 - 1 && on(q.y0));
  }
  function rush(k) { const a = homes[k].needs; if (a.some(j => st.t[j] > REGROW.GROW)) return; for (const j of a) if (st.t[j] > 0) rush(j); st.t[k] = REGROW.LATE; }

  /* ---- it stands again ---- */
  function sweep(h) { const y = h.what === 'bridge' ? line(h.rope[0], S.x) : null; for (const b of P.b) if (b.on && inPlace(h, b) && !(standsOn(b) && y !== null && S.y - y > REGROW.LIFT)) { sim.ev('crumble', { x: b.x, y: b.y, material: b.mat }); Y.remove(b); } }
  function build(h) {
    quench(h);
    for (const b of P.b) if (b.on && b.of === h.i) { if (b.mode === 3 || b.hurled > 0) { b.of = b.from = -1; b.old = b.mode === 3 ? REGROW.FOR : .01; continue; } if (T.rideN === b.n) T.rideN = -1; Y.remove(b); }
    for (const r of P.ropes) if (r.on && r.of === h.i) { if (S.kind === 7 && S.ground && S.standing === r.n && S.mode === 'play') { r.of = -1; r.old = 1; } else r.on = 0; }      // the loose end he stands on goes when he has left it
    const from = P.seq; world.make(h.i); P.b.filter(b => b.on && b.seq > from).sort((a, b) => a.seq - b.seq).forEach((b, j) => { const q = h.body[j]; if (!q) return; b.x = q.x; b.y = q.y; b.a = q.a; b.re = 1; if (!h.rope.length) b.zz = q.zz; Y.edges(b); });
    P.ropes.filter(r => r.on && r.of === h.i).forEach((r, j) => { const q = h.rope[j]; for (const n of ['X', 'Y', 'OX', 'OY']) r[n] = q[n].slice(); for (const n of ['x0', 'x1', 'y0', 'y1']) r[n] = q[n]; r.re = 1; if (r.planks) for (const p of r.planks) p.on = 0; });
    if (h.what === 'shroom') T.holes = T.holes.filter(q => !(q.sp === 'shroom_stub' && Math.abs(q.x - h.x) < 3));
  }
  /* a bridge comes back board by board: those that would cut through him wait until he is out of the way. Returns how many still wait */
  function boards(h) {
    const r = P.ropes.find(r => r.on && r.of === h.i && live(r)); if (!r) return 0; let left = 0, up = 1e9; const X = r.X, feet = S.y, play = S.mode === 'play';
    h.rope[0].planks.forEach((p, j) => {
      const q = r.planks[j]; if (!p.on || q.on) return; const a = Math.min(X[j], X[j + 1]), b = Math.max(X[j], X[j + 1]), y = line(r, Math.max(a + .01, Math.min(b - .01, S.x))), d = feet - y;
      if (play && S.x + HALF > a && S.x - HALF < b && y !== null && d > 3 && d < BH + 4) { if (!S.ground || d > REGROW.LIFT) { left++; return; } up = Math.min(up, y); } q.on = 1; q.hp = 3; q.v = p.v; q.re = 1; r.char[j] = r.heat[j] = r.fire[j] = 0;
    });
    if (up < 1e8) { for (let i = 1; i < X.length - 1; i++) { const k = 1 - Math.max(0, Math.abs(X[i] - S.x) - 12) / 30, d = feet + 1.5 - r.Y[i]; if (k > 0 && d > 0) { r.Y[i] += d * k; r.OY[i] = r.Y[i]; r.OX[i] = X[i]; } } S.kind = 7; S.standing = r.n; }      // the boards come up under his shoes, and the ropes lift him as they tighten
    Y.stir(r); return left;
  }
  const tell = (h, type) => { if (Math.abs((h.box[0] + h.box[2]) / 2 - S.x) < REGROW.SHOW) sim.ev(type, { x: (h.box[0] + h.box[2]) / 2, y: h.what === 'bridge' ? h.y + 4 : h.box[1], x0: h.box[0], x1: h.box[2], h: Math.round(h.box[3] - h.box[1]), material: h.mat, kind: h.what, hush: h.above.some(k => st.t[k] > 0) ? 1 : 0 }); };

  /* ---- something huge in a narrow place of the way ---- */
  const HUGE = /^(rock34|trunk|pulled|burnt|log)$/;
  function ways(dt) {
    for (const b of P.b) if (b.on && HUGE.test(b.kind)) {
      let in1 = false; if (b.mode === 1 && b.vx * b.vx + b.vy * b.vy < 400 && !(b.die > 0) && !HOME.has(b.of)) for (const [x0, x1, y0, y1] of cfg.ways) if (b.x > x0 && b.x < x1 && b.y > y0 && b.y < y1 && !(b.of >= 0 && LIST[b.of][1] > x0 && LIST[b.of][1] < x1)) { in1 = true; break; }
      if (!in1) b.way = 0; else if (b.way < REGROW.FOR) b.way += dt; else if (!standsOn(b)) b.die = .6;
    }
  }

  const t = { kind: 'regrow', material: 'wood', state: st, box: () => null, hit: () => false,
    reset() { for (const n of ['t', 'miss', 'part']) st[n] = homes.map(() => 0); },      // miss: how much was missing at the last look (99: all of it was cleared away, so nothing more can be), part: some boards lie already
    step(dt) {
      if (!busy()) return;
      if (S.tick % REGROW.LOOK === 0) {
        look(); const d4 = dt * REGROW.LOOK, fell = [];
        homes.forEach((h, k) => { const m = missing(h, found[k]); if (!m) { st.t[k] = st.miss[k] = st.part[k] = 0; return; } if (!st.t[k] || (m > st.miss[k] && (st.t[k] > REGROW.GROW || st.part[k]))) { st.t[k] = REGROW.FOR; st.part[k] = 0; if (h.above.length) fell.push(k); } st.miss[k] = Math.max(m, st.miss[k]); }); for (const k of fell) st.t[k] = lately(homes[k]);
        for (const b of P.b) if (b.on && b.old > 0) { if (b.mode === 3) b.old = REGROW.FOR; else if (!(b.hurled > 0) && !standsOn(b) && (b.old -= d4) <= 0) { b.old = 0; b.die = .6; } }
        for (const r of P.ropes) if (r.on && r.old && !(S.ground && S.kind === 7 && S.standing === r.n && S.mode === 'play')) r.on = 0; if (cfg.ways) ways(d4);
      }
      for (let k = 0; k < homes.length; k++) if (st.t[k] > REGROW.LATE && st.t[k] < REGROW.CATCH && !st.part[k] && catches(homes[k])) rush(k);
      for (let k = 0; k < homes.length; k++) {
        const was = st.t[k]; if (!(was > 0)) continue; const h = homes[k], G = REGROW.GROW; let g = was - dt; for (const j of h.needs) if (st.t[j] > g) g = st.t[j];
        if (was > G && g <= G) { clear(h); st.miss[k] = 99; tell(h, 'platgrow'); }      // the old pieces go in any case, he only holds up the new ones
        if (was <= G && h.what !== 'bridge' && inWay(h)) g = was > REGROW.HOLD ? Math.max(REGROW.HOLD, g) : Math.min(REGROW.HOLD, was + dt);      // half grown as long as he is in the way: it thins out again when he steps into it
        if (g <= 0) { g = REGROW.LATE; if (h.what === 'bridge') { if (!st.part[k]) { sweep(h); look(); if (!found[k].rope) build(h); } const wait = boards(h); if (!st.part[k]) { st.part[k] = 1; tell(h, 'platback'); } st.miss[k] = wait; if (!wait) g = 0; } else if (!inWay(h)) { sweep(h); build(h); lift(h); tell(h, 'platback'); g = 0; } if (!g) st.miss[k] = st.part[k] = 0; }
        st.t[k] = g;
      }
    } };
  const api = { t, state: st, homes, off: false, line, waits: inWay, get of() { return HOME; } };
  t.reset(); sim.addTarget(t); return sim.regrow = api;
}
if (typeof module !== 'undefined') module.exports = { addRegrow, REGROW };
