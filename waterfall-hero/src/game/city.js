/* Level two, the city that answers: awnings, columns, washing lines, oil, kiln, racks, net and crane, dyers' basins, stalls, gates, fruit, crates. Rules only, deterministic (docs/level-two.md).
   Two sorts of things: loose ones (KINDS below) belong to the living world of things.js: struck, kicked, lifted, thrown, burnt by its rules. Fixed ones (FIX) stand until something fells them, each is one target with plain state.
   What carries him comes back after 8 seconds (S.gone of sim.js, columns by themselves); toys stay broken until he comes back at a lamp.
   Where things stand: CITY_PLACES. The names of toys and tricks are those of levels/level-two.js, TWO.thief. */
const CITY_KINDS = {
  crate:  { box: [18, 16], mat: 'wood', hp: 4, brk: 430, run: 'shove', grab: 1, stand: 1, sp: ['c_crate'] },
  basket: { box: [12, 9], mat: 'wood', hp: 1, brk: 420, run: 'shove', grab: 1, sp: ['c_basket'] },
  melon:  { r: 6, mat: 'leaf', mass: 110, hp: 1, brk: 200, run: 'shove', grab: 1, sp: ['c_melon'] },
  fruit:  { r: 3, mat: 'leaf', mass: 40, hp: 2, brk: 0, run: 'kick', grab: 1, sp: ['c_orange', 'c_apple', 'c_fig', 'c_cheese'] },
  slice:  { r: 3, mat: 'leaf', hp: 1, brk: 0, run: 'kick', piece: 1, sp: ['c_slice'] },
  tun:    { r: 7, mat: 'wood', hp: 4, brk: 420, run: 'shove', grab: 1, stand: 1, sp: ['c_cask'] },
  amphora:{ box: [12, 24], mat: 'clay', hp: 2, brk: 165, run: 'shove', grab: 1, stand: 1, sp: ['c_jar', 'c_jarb'] },
  oiljar: { box: [12, 24], mat: 'clay', hp: 1, brk: 165, run: 'shove', grab: 1, stand: 1, sp: ['c_oiljar'] },
  pithos: { box: [22, 31], mat: 'clay', mass: 700, hp: 5, brk: 210, run: 'push', grab: 1, stand: 1, sp: ['c_pithos'] },
  drum:   { box: [13, 10], mat: 'stone', hp: 4, brk: 520, run: 'shove', grab: 1, stand: 1, piece: 1, sp: ['c_drum', 'c_cap'] },
  plantpot:{ box: [12, 22], mat: 'clay', hp: 2, brk: 180, run: 'shove', grab: 1, sp: ['c_plant'] },
  bust:   { box: [11, 20], mat: 'stone', hp: 5, brk: 330, run: 'shove', grab: 1, stand: 1, sp: ['c_bust'] },
  brick:  { box: [8, 4], mat: 'stone', hp: 2, brk: 520, run: 'kick', grab: 1, piece: 1, sp: ['c_brick'] },
  slat:   { box: [10, 4], mat: 'wood', hp: 2, brk: 480, run: 'kick', grab: 1, piece: 1, sp: ['c_plank', 'c_plank2'] },
  shardc: { r: 2.6, mat: 'clay', hp: 1, brk: 480, run: 'kick', piece: 1, sp: ['c_shard0', 'c_shard1', 'c_shard2'] }
};
/* [kind, x, more]. lo: in the alley under the roofs. Everything else stands on the highest ground or roof at x */
const CITY_PLACES = {
  loose: [['crate', 246], ['basket', 282], ['plantpot', 432], ['crate', 590], ['crate', 590, { up: 16 }], ['basket', 648], ['tun', 748], ['tun', 762], ['amphora', 812, { v: 1 }], ['plantpot', 884], ['crate', 1052], ['basket', 1096], ['plantpot', 1156], ['amphora', 1350], ['oiljar', 1372],
    ['bust', 1450], ['amphora', 1590], ['bust', 1796], ['crate', 1976], ['basket', 2110], ['amphora', 2196, { v: 1 }], ['plantpot', 2312], ['amphora', 2484], ['crate', 2530], ['bust', 2640], ['plantpot', 2916],
    ['amphora', 2990, { v: 1 }], ['plantpot', 3044], ['plantpot', 3110], ['crate', 3190], ['amphora', 3276], ['plantpot', 3360], ['bust', 3520], ['melon', 3600], ['melon', 3614], ['crate', 3742], ['plantpot', 3786], ['amphora', 3856], ['plantpot', 3992],
    ['tun', 3010, 'lo'], ['crate', 3060, 'lo'], ['amphora', 3148, 'lo'], ['tun', 3220, 'lo'], ['pithos', 3380, 'lo'], ['basket', 3470, 'lo'], ['crate', 3560, 'lo'], ['crate', 3560, { lo: 1, up: 16 }], ['oiljar', 3690, 'lo'], ['amphora', 3730, { lo: 1, v: 1 }], ['tun', 3880, 'lo'], ['basket', 3925, 'lo'],
    ['plantpot', 4060], ['pithos', 4206], ['amphora', 4472, { v: 1 }], ['amphora', 4492], ['crate', 4600], ['crate', 4646], ['oiljar', 4716], ['bust', 4828], ['bust', 4962], ['pithos', 5036], ['plantpot', 5222], ['tun', 5270], ['tun', 5284], ['tun', 5277, { up: 13 }], ['pithos', 5322],
    ['plantpot', 5476], ['crate', 5560], ['basket', 5640], ['tun', 5716], ['crate', 5800], ['amphora', 5884], ['oiljar', 5916], ['crate', 6070], ['basket', 6140], ['plantpot', 6174], ['amphora', 6318, { v: 1 }], ['tun', 6352], ['crate', 6440]],
  stalls: [[400, 0], [556, 1], [1008, 0], [1120, 2], [1700, 1], [1846, 2], [3400, 0], [3622, 1], [4050, 0], [4880, 2], [5230, 0], [5600, 2], [6420, 1]],      // x, what it sells: 0 fruit, 1 bread and cheese, 2 pots
  columns: [[1612, 162], [1640, 162, 1], [1683, 162], [1727, 162], [1770, 162], [1813, 162], [1857, 162], [1900, 162, 1], [1945, 162], [2378, 160], [2414, 160], [2450, 160], [2486, 160], [2522, 160], [2558, 160]],      // x, top, 1: loose
  awnings: [[98, 180, 172, 0], [478, 566, 174, 0, 470], [2304, 2362, 176, 2], [4236, 4302, 184, 1], [5940, 6006, 182, 0], [5756, 5802, 188, 1]],      // no platforms: [x0, x1, y, colour, peg of its rope]
  lines: [[3004, 78, 3126, 76, 3070], [3850, 82, 3972, 84, 3880], [254, 166, 292, 162], [3134, 196, 3168, 198], [3544, 190, 3578, 192], [5453, 176, 5500, 178], [5814, 170, 5872, 172], [6086, 178, 6150, 176]],
  racks: [[5076, 1], [5106, 1], [5136, 1], [5166, 1], [4438, 2], [5020, 3]],      // those with the same number stand in a row
  /* what is only painted still answers a stroke: splinters, dust, a sound. [x0, x1, height, material] */
  touch: [[104, 118, 50, 'wood'], [212, 229, 42, 'wood'], [300, 308, 44, 'stone'], [388, 416, 46, 'wood'], [480, 598, 60, 'stone'], [614, 686, 36, 'clay'], [708, 782, 40, 'clay'], [890, 922, 62, 'stone'], [974, 1046, 36, 'clay'], [1068, 1136, 40, 'clay'], [1177, 1191, 40, 'stone'], [1205, 1235, 62, 'stone'], [1255, 1269, 40, 'stone'], [1304, 1386, 40, 'rope'], [1457, 1471, 40, 'stone'], [1538, 1572, 60, 'stone'], [2004, 2012, 62, 'stone'], [2096, 2104, 62, 'stone'], [2135, 2165, 62, 'stone'], [2200, 2296, 60, 'stone'], [2315, 2329, 40, 'stone'], [2538, 2555, 42, 'wood'], [2572, 2590, 62, 'stone'], [2616, 2660, 62, 'stone'], [2860, 2872, 40, 'stone'],
    [2978, 3050, 44, 'clay'], [3070, 3088, 44, 'wood'], [3184, 3216, 56, 'stone'], [3232, 3264, 56, 'stone'], [3360, 3380, 46, 'stone'], [3392, 3490, 62, 'stone'], [3504, 3524, 46, 'stone'], [3592, 3668, 46, 'clay'], [3680, 3732, 40, 'stone'], [3770, 3788, 44, 'wood'], [3862, 3932, 46, 'rope'], [4130, 4150, 60, 'stone'], [4462, 4522, 60, 'clay'], [4582, 4608, 60, 'clay'], [4670, 4704, 50, 'fire'], [4726, 4762, 54, 'clay'], [4836, 4908, 60, 'stone'], [4926, 4942, 46, 'stone'], [5278, 5322, 46, 'wood'], [5338, 5356, 42, 'wood'], [5356, 5370, 62, 'stone'], [5396, 5452, 62, 'stone'], [5514, 5532, 44, 'wood'], [5552, 5584, 48, 'clay'], [5632, 5664, 50, 'wood'], [5732, 5742, 62, 'wood'], [5884, 5926, 52, 'rope'], [6156, 6292, 62, 'stone'], [6303, 6320, 44, 'wood'], [6434, 6454, 46, 'wood']],
  kilns: [4330], oil: [4290, 4760], melons: [860], carpets: [1290], jars: [2290], doves: [[3460, 118]], nets: [[5700, 5770, 146]], ropes: [[6200, 6290]], casks: [6470],
  dogs: [1780], hens: [888, 905, 922, 1186], splash: [[2008, 2100, 226, 'BLU'], [6018, 6066, 250, 'SAF']], basins: ['VER', 'ULT'], gates: [2610, 5390]
};
const CITY = { BACK: 8, GROW: .7, GATE: 14, GATE_H: 70, SPRING: 475, TANGLE: .7, OIL: 14, FIRE: 4.5, HELP: { orange: 0, apple: 1, fig: 2, cheese: 3 } };

function addCity(sim, PLAY) {
  const S = sim.S, LV = sim.LV, GRID = sim.GRID, world = sim.world, { Y, P, T } = world, rr = Y.rr, W = LV.w, line = PLAY.line, clamp = (v, a, b) => v < a ? a : v > b ? b : v, all = [], PL = CITY_PLACES, roofs = (PLAY.data.platforms || []).filter(p => p[3] === 'roof');
  const top = (x, lo) => { const r = lo ? null : roofs.find(p => x >= p[0] && x < p[1]); return r ? r[2] : line(x); }, near = (x, y, r = 40) => Math.abs(S.x - x) < r && Math.abs(S.y - y) < 60;

  /* ---- the loose things: new kinds for the living world ---- */
  for (const k in CITY_KINDS) { KINDS[k] = CITY_KINDS[k]; world.MAKE[k] = (x, y, o) => { const q = Object.assign({}, o), up = q.up || 0; delete q.up; delete q.lo; return world.spawn(k, x, y - up, Object.assign({ stands: 1 }, q)); }; }
  for (const [k, x, o] of PL.loose) { const q = o === 'lo' ? { lo: 1 } : o || {}; PLAY.city.push([k, x, top(x, q.lo), q]); }
  const toss = (k, x, y, vx, vy, o) => { const b = world.spawn(k, x, y, Object.assign({ vx, vy, va: rr(-9, 9) }, o)); if (b) b.re = 1; return b; };
  const broke = (kind, x, y, material, dir, more) => { S.smashed++; sim.ev('citybreak', Object.assign({ kind, x, y, material, dir: dir || 0 }, more)); world.noise(x, 1); };
  const toy = (kind, x0, x1, strong, y) => sim.ev('toy', { kind, x: (x0 + x1) / 2, y: y === undefined ? line((x0 + x1) / 2) : y, x0, x1, strong: strong ? 1 : 0 });
  /* whoever of the street people stands there is struck: by the same contract as a thing that is thrown */
  const crush = (x0, x1, y, dir, id) => { id = id || ++S.hitId; for (let x = x0 + 20; ; x += 48) { const X = Math.min(x, x1 - 14); T.bursts.push({ id, x: X, y: y - 8, dir: dir || 1 }); if (x >= x1 - 14) break; } };
  /* the flying blade makes a toy only swing, unless the thief is right there: on a wide screen it would waste them all (rule SPARE of the plan) */
  const spare = (h, x0, x1) => h.move === 'blade' && !(sim.thief && sim.thief.near && sim.thief.near(x0, x1));
  const strong = h => h.power >= 3 || h.move === 'slam' || (h.from === 'thrown' && !h.burst && h.power >= 1.6);

  /* ---- platforms: fell(i) is what a slam does to them ---- */
  const PLATS = sim.PLATS, plats = PLAY.data.platforms.map((p, i) => i).filter(i => PLAY.data.platforms[i][0] < (PLAY.data.ship || W)), kindOf = i => PLATS[i].kind;
  function fell(i, dir, power, x) { const p = PLATS[i]; if (S.gone[i] > 0) return false; S.gone[i] = sim.GONE.FOR; for (const q of p.cells) GRID[q] = 0; Y.wakeNear({ x0: p.x0, x1: p.x1, y0: p.y - 2, y1: p.low + 6 }); sim.ev('platbreak', { i, x: x === undefined ? (p.x0 + p.x1) / 2 : x, y: p.y, x0: p.x0, x1: p.x1, material: p.material, kind: p.kind, dir: dir || 0, power: power || 3, own: 1 }); after(i, dir || 0); return true; }
  /* what a broken platform does to those below it, and to the heap that stood on it. Also after a slam of the hero: see the last step */
  function after(i, dir) { const p = PLATS[i]; if (p.kind === 'awning') clothDown(p.x0, p.x1, p.y, dir); if (p.kind === 'roof') crush(p.x0, p.x1, line(Math.round((p.x0 + p.x1) / 2)), dir); for (const [a, b] of stacks) if (b === i) me.state.drop.push([a, S.t + .12]); }
  const stacks = plats.filter(i => kindOf(i) === 'crates').map(i => [i, plats.find(j => j !== i && kindOf(j) === 'crates' && Math.abs(PLATS[j].x0 - PLATS[i].x0) < 8 && PLATS[j].y > PLATS[i].y)]).filter(q => q[1] !== undefined);      // [upper, lower]

  /* one fixed thing. o: { material, start: state at the beginning, box(s), hit(h, s), step(s, dt) } */
  function fix(kind, x, o) {
    const s = {}, t = { kind: 'city_' + kind, name: kind, x, material: o.material || 'wood', state: s, toy: o.toy, x0: o.x0 === undefined ? x - 10 : o.x0, x1: o.x1 === undefined ? x + 95 : o.x1, o,
      reset() { for (const k in s) delete s[k]; Object.assign(s, { m: 0, t: 0, sw: 0, sv: 0 }, JSON.parse(JSON.stringify(o.start || {}))); if (o.onReset) o.onReset(s); },
      box: () => o.box ? o.box(s) : null, hit: h => h.move === 'arrow' || (h.burst && o.calm) || (h.from === 'thrown' && !h.burst && h.power < .8) ? false : !!o.hit(h, s),      // what rolls about does not fell anything
      step(dt) { s.t += dt; if (s.sw || s.sv) { s.sv += (-s.sw * 130 - s.sv * 5) * dt; s.sw = clamp(s.sw + s.sv * dt, -1.2, 1.2); if (Math.abs(s.sw) < .004 && Math.abs(s.sv) < .02) s.sw = s.sv = 0; } if (o.step) o.step(s, dt); } };
    t.reset(); sim.addTarget(t); all.push(t); return t;
  }
  const sway = (s, h, k = 1) => { s.sv += h.dir * (2 + 1.5 * Math.min(4, h.power)) * k; }, B = (x0, y0, x1, y1) => ({ x0, y0, x1, y1 }), fires = (x0, y0, x1, y1) => S.tick % 12 === 0 && world.burns(x0, y0, x1, y1);

  /* ---- awnings: throw him up when he keeps JUMP pressed; three strokes cut them, a slam or fire brings them down on whoever stands below ---- */
  function clothDown(x0, x1, y, dir) { const g = line((x0 + x1) / 2); sim.ev('clothfall', { x: (x0 + x1) / 2, y, x0, x1, g }); toy('awning', x0 - 4, x1 + 4, 0); crush(x0, x1, g, dir || 1); }
  for (const i of plats.filter(i => kindOf(i) === 'awning')) { const p = PLATS[i]; fix('awning', (p.x0 + p.x1) / 2, { material: 'rope', i, calm: 1, x0: p.x0, x1: p.x1, start: { hp: 4 }, box: () => S.gone[i] > 0 ? null : B(p.x0 + 2, p.y + 3, p.x1 - 2, p.y + 20),
    hit(h, s) { if (S.ground && Math.abs(S.y - p.y) < 6 && h.from === 'hero') return false; sway(s, h); s.hp -= h.move === 'blade' ? 1 : Math.min(3, h.power); sim.ev('rip', { x: clamp(h.dir > 0 ? h.x1 : h.x0, p.x0, p.x1), y: p.y + 12, dir: h.dir }); if (s.hp <= 0) fell(i, h.dir, h.power, S.x); return true; },
    step(s) { if (S.gone[i] > 0) { s.hp = 4; return; } if (fires(p.x0, p.y, p.x1, p.y + 20)) { s.m += .1; if (s.m > .5) { s.m = 0; sim.ev('ignite', { x: (p.x0 + p.x1) / 2, y: p.y + 8 }); fell(i, 1, 2); } } } }); }
  for (const [x0, x1, y, c, peg] of PL.awnings) { const t = fix(peg ? 'rope' : 'awning2', peg || (x0 + x1) / 2, { material: 'rope', calm: 1, toy: !!peg, x0, x1, y, c, peg, start: { hp: 4 },
    box: s => s.m ? null : peg ? B(peg - 7, line(peg) - 50, x1 - 2, line(peg)) : B(x0 + 2, y + 3, x1 - 2, y + 20),
    hit(h, s) { const at = peg && h.x0 < peg + 7, low = h.y0 < y + 20 && h.x1 > x0; if (!at && !low) return false; sway(s, h); if (peg && spare(h, x0, x1)) return true; s.hp -= at ? 9 : h.move === 'blade' ? 1 : Math.min(3, h.power); if (s.hp <= 0) this.drop(s, h.dir, h.from === 'hero'); return true; },
    drop(s, dir) { s.m = 1; s.t = 0; S.smashed++; clothDown(x0, x1, y, dir); if (peg) { sim.ev('cutrope', { x: peg, y: line(peg) - 20, kind: 'rope', dir }); toy('rope', x0 - 8, x1 + 12, 1); } },
    step(s, dt) { if (s.m === 1 && s.t > CITY.BACK) { s.m = 0; s.hp = 4; sim.ev('platback', { x: (x0 + x1) / 2, y, x0, x1, material: 'leaf', hush: 1 }); } else if (!s.m && fires(x0, y, x1, y + 20)) this.drop(s, 1); } }); t.drop = d => t.state.m ? false : (t.o.drop(t.state, d), true); }

  /* ---- scaffolds, shelves and heaps of crates: a third stroke or a few small ones break them as a slam does ---- */
  for (const i of plats.filter(i => /scaffold|shelf|crates/.test(kindOf(i)))) { const p = PLATS[i], low = stacks.find(q => q[0] === i), foot = low ? PLATS[low[1]].y : line(Math.round((p.x0 + p.x1) / 2)); fix('stack', (p.x0 + p.x1) / 2, { i, x0: p.x0, x1: p.x1, start: { hp: 9 }, box: () => S.gone[i] > 0 ? null : B(p.x0 + 2, p.y + 4, p.x1 - 2, foot),
    hit(h, s) { if (S.ground && Math.abs(S.y - p.y) < 6 && h.from === 'hero' && h.move !== 'slam') return false; sway(s, h, .35); s.hp -= h.burst ? 1.5 : h.power >= 3 ? 6 : h.power; sim.ev('chips', { x: clamp(h.dir > 0 ? h.x1 - 8 : h.x0 + 8, p.x0, p.x1), y: (h.y0 + h.y1) / 2, dir: h.dir, material: 'wood' }); if (s.hp <= 0) { fell(i, h.dir, h.power); this.spill(h.dir); } return true; },
    spill(dir) { const y = p.y + 12; if (p.kind === 'shelf') for (let k = 0; k < 7; k++) toss('shardc', rr(p.x0, p.x1), y + rr(0, 20), dir * rr(20, 120), -rr(20, 120), { v: k }); if (p.kind === 'crates' && rr(0, 1) < .7) for (let k = 0; k < 4; k++) toss('fruit', rr(p.x0 + 6, p.x1 - 6), y, dir * rr(20, 120), -rr(40, 120), { v: k & 1 }); crush(p.x0, p.x1, foot, dir); },
    step(s) { if (S.gone[i] > 0) s.hp = 9; } }); }

  /* ---- columns: a third stroke, a slam close by or something heavy, and it falls like a tree. Without its columns the beam comes down too ---- */
  const beams = plats.filter(i => kindOf(i) === 'architrave'), cols = PL.columns.map(([x, y, loose]) => { const g = line(x), H = g - y; return fix('column', x, { material: 'stone', toy: !!loose, H, y0: y, loose: loose || 0, x0: x - 6, x1: x + 95, start: { a: 0, va: 0, d: 1, hp: loose ? 3 : 7 }, box: s => s.m ? null : B(x - 7, y + 4, x + 7, g),
    hit(h, s) { sway(s, h, .25); if (loose && spare(h, x, x + 95)) return true; s.hp -= strong(h) ? 7 : h.burst ? 2 : loose ? .5 : 1; sim.ev('chips', { x: x + h.dir * 5, y: clamp((h.y0 + h.y1) / 2, y, g - 4), dir: h.dir, material: 'stone' }); if (s.hp <= 0) { s.m = 1; s.t = 0; s.d = h.dir || 1; s.a = .05; s.va = 1.5; S.smashed++; sim.ev('topple', { x, y: g - H / 2, dir: s.d, kind: 'column' }); } return true; },
    step(s, dt) {
      if (s.m === 1) { s.va += 17 * Math.sin(s.a + .25) * dt; s.a += s.va * dt; if (s.a > 1.5) { const d = s.d, x1 = x + d * (H + 10); s.m = 2; s.t = 0; s.a = 1.5; for (let k = 0; k < 4; k++) { const X = clamp(x + d * (12 + k * 15), 10, W - 10), b = toss('drum', X, Math.min(line(Math.round(X)), g) - 8, d * rr(20, 90), -rr(30, 110), { v: k === 3 ? 1 : 0, a: d * 1.57 }); if (b) b.va = d * rr(1, 6); } world.shock(x + d * H * .6, g, .8); crush(Math.min(x, x1), Math.max(x, x1), g, d); toy('column', Math.min(x - 4, x1), Math.max(x + 4, x1) + 16, 1); sim.ev('crash', { x: x + d * H * .6, y: g, x0: Math.min(x, x1), x1: Math.max(x, x1), material: 'stone', dir: d }); } }
      else if (s.m === 2 && s.t > CITY.BACK) { s.m = 3; s.t = 0; } else if (s.m === 3 && s.t > CITY.GROW) { s.m = 0; s.a = s.va = 0; s.hp = loose ? 3 : 7; s.sw = s.sv = 0; }
    } }); });
  function bear() { for (const i of beams) { const p = PLATS[i], own = cols.filter(c => c.x > p.x0 && c.x < p.x1); if (!(S.gone[i] > 0) && own.filter(c => !c.state.m).length < own.length * .5) fell(i, 1, 3); } }

  /* ---- stalls: struck they tip over and everything rolls into the street. The thief pulls them down behind him: then the heap lies in the way until it is struck or jumped over ---- */
  const GOODS = [['fruit', 0], ['fruit', 1], ['melon', 0], ['fruit', 0], ['fruit', 1], ['melon', 0]], BREAD = [['fruit', 3], ['fruit', 3], ['basket', 0], ['fruit', 3], ['fruit', 3]];
  PL.stalls.forEach(([x, v], n) => { const g = top(x), id = 'cstall' + n, t = fix('stall', x, { v, g, x0: x - 20, x1: x + 20, start: { hp: 3, hx: x, d: 1, want: 0 }, onReset: () => sim.two && sim.two.wall(id, null), box: s => s.m === 0 ? B(x - 19, g - 46, x + 19, g) : s.m === 1 ? B(s.hx - 18, g - 20, s.hx + 18, g) : null,
    hit(h, s) { if (s.m === 0) { sway(s, h); s.hp -= h.burst ? 1.5 : h.power; if (s.hp <= 0 || h.power >= 2) this.tip(s, h.dir, 0); return true; } if (s.t < .25) return false; s.hp -= Math.max(1, h.power); if (s.hp > 0) { sway(s, h, .3); return true; } s.m = 2; s.want = 0; sim.two.wall(id, null); broke('heap', s.hx, g - 8, 'wood', h.dir, { v }); for (let k = 0; k < 4; k++) toss('slat', s.hx + rr(-12, 12), g - 10, h.dir * rr(40, 190), -rr(40, 150), { v: k & 1 }); return true; },
    tip(s, d, thief) { s.m = 1; s.t = 0; s.d = d || 1; s.hx = x + s.d * (thief ? 21 : 16); s.hp = thief ? 1 : 2; s.want = thief; broke('stall', x, g - 24, 'wood', s.d, { v, thief }); toy('stall', s.hx - 24, s.hx + 26, 0, g); if (!thief) crush(Math.min(x, s.hx) - 14, Math.max(x, s.hx) + 20, g, s.d);
      if (v === 2) for (let k = 0; k < 9; k++) toss('shardc', x + rr(-16, 16), g - 28, s.d * rr(10, 150), -rr(20, 150), { v: k }); else for (const [k, q] of v ? BREAD : GOODS) toss(k, x + rr(-14, 14), g - 30 - rr(0, 6), s.d * rr(30, 170), -rr(50, 170), { v: q }); },
    step(s) { if (s.want && s.t > .18) { if (sim.two.wall(id, [Math.round(s.hx) - 13, g - 20, Math.round(s.hx) + 13, g])) s.want = 0; } } }); t.pull = d => t.state.m ? false : (t.o.tip(t.state, d, 1), true); });

  /* ---- racks of pots: one pushes the next ---- */
  const racks = PL.racks.map(([x, row], n) => { const g = line(x), id = 'crack' + n, H = 52; const t = fix('rack', x, { toy: row === 1 && !n, row, g, x0: x - 14, x1: x + 110, start: { a: 0, va: 0, d: 1, hp: 3, want: 0, thief: 0 }, onReset: () => sim.two && sim.two.wall(id, null), box: s => s.m < 1 ? B(x - 14, g - H, x + 14, g) : s.m === 2 ? B(x + s.d * 26 - 24, g - 18, x + s.d * 26 + 24, g) : null,
    hit(h, s) { if (s.m < 1) { sway(s, h, .4); if (spare(h, x, x + 110)) return true; s.hp -= h.burst ? 1.5 : Math.max(1.5, h.power); if (s.hp <= 0) this.push(s, h.dir); return true; } if (s.t < .25) return false; s.m = 3; sim.two.wall(id, null); broke('heap', x + s.d * 26, g - 8, 'wood', h.dir, { v: 2 }); for (let k = 0; k < 4; k++) toss(k & 1 ? 'slat' : 'shardc', x + s.d * rr(8, 40), g - 9, h.dir * rr(40, 180), -rr(40, 140), { v: k }); return true; },
    push(s, d) { s.m = 1; s.t = 0; s.d = d || 1; s.va = 1.1; s.a = .03; sim.ev('topple', { x, y: g - 26, dir: s.d, kind: 'rack' }); },
    step(s, dt) { if (s.m === 1) { const was = s.a; s.va += 15 * Math.sin(s.a + .15) * dt; s.a += s.va * dt; if (was < .5 && s.a >= .5) { const q = racks.find(r => r.o.row === row && !r.state.m && (r.x - x) * s.d > 0 && Math.abs(r.x - x) < 44); if (q) q.o.push(q.state, s.d); toy('rack', Math.min(x, x + s.d * 46) - 4, Math.max(x, x + s.d * 46) + 4, 1); }
        if (s.a > 1.42) { s.m = 2; s.t = 0; s.a = 1.45; broke('rack', x + s.d * 26, g - 10, 'clay', s.d); for (let k = 0; k < 6; k++) toss('shardc', x + s.d * rr(10, 50), g - rr(6, 16), s.d * rr(10, 130), -rr(30, 140), { v: k }); crush(Math.min(x, x + s.d * 52), Math.max(x, x + s.d * 52), g, s.d); s.want = s.thief; } }
      if (s.want && sim.two.wall(id, [Math.round(x + s.d * 27) - 19, g - 20, Math.round(x + s.d * 27) + 19, g])) s.want = 0; } }); t.pull = d => t.state.m ? false : (t.state.thief = 1, t.o.push(t.state, d), true); return t; });

  /* ---- washing lines: cut, the cloths fly ---- */
  for (const [x0, y0, x1, y1, at] of PL.lines) fix('line', at || (x0 + x1) / 2, { material: 'rope', toy: !!at, x0, x1, y0, y1, pole: !!at, box: s => s.m ? null : B(x0, Math.min(y0, y1), x1, Math.max(y0, y1) + 30),
    hit(h, s) { sway(s, h); if (at && spare(h, x0, x1)) return true; if (h.burst) return false; this.cut(s, h.dir, h.x0 / 2 + h.x1 / 2); return true; }, cut(s, d, x) { s.m = 1; s.t = 0; s.d = d || 1; s.cut = clamp(x, x0 + 4, x1 - 4); S.smashed++; sim.ev('cutrope', { x: s.cut, y: y0 + 6, kind: 'rope', dir: d }); sim.ev('washfall', { x: s.cut, y: y0, x0, x1, dir: d }); toy('line', x0, x1 + 14, 0, y0 + 50); crush(x0, x1, y0 + 52, d); }, step(s) { if (!s.m && fires(x0, Math.min(y0, y1), x1, Math.max(y0, y1) + 28)) this.cut(s, 1, (x0 + x1) / 2); } });

  /* ---- what lies on the ground: oil and water. Oil makes everybody slip, and fire runs over it ---- */
  const pools = fix('pools', 0, { material: 'rope', start: { list: [], v: 0 }, hit: () => false,
    step(s, dt) {
      for (const e of S.events) if (e.type === 'smash' && e.kind === 'oiljar') pour('oil', e.x, e.y, e.dir || 1, 52); else if (e.type === 'spill') for (const q of s.list) if (q.k === 'oil' && e.x > q.x0 - 20 && e.x < q.x1 + 20 && !q.fire) light(q);
      let on = null; for (let i = s.list.length - 1; i >= 0; i--) {
        const q = s.list[i]; q.t += dt; const a = q.x0, b = q.x1; if (q.x1 < q.to) q.x1 = Math.min(q.to, q.x1 + 170 * dt); if (q.x0 > q.from) q.x0 = Math.max(q.from, q.x0 - 170 * dt); const y = line(Math.round((q.x0 + q.x1) / 2)), me = S.ground && S.x > q.x0 - 4 && S.x < q.x1 + 4 && Math.abs(S.y - line(Math.round(S.x))) < 3; if (me) on = q;
        if (q.k === 'oil') {
          if (q.fire > 0) { q.fire += dt; if (S.tick % 90 === 0) crush(q.x0, q.x1, y, 1); if (S.tick % 60 === 0) for (let x = q.x0 + 8; x < q.x1; x += 26) T.flames.push({ x, y: line(Math.round(x)) - 1, vx: 0, vy: 0, t: 0, life: .7, on: 0 }); if (q.fire > CITY.FIRE) { s.list.splice(i, 1); continue; } }
          else { if (S.tick % 10 === 0) crush(q.x0, q.x1, y, 1, q.id); if (fires(q.x0, y - 5, q.x1, y + 1)) light(q); }
        } else if (S.tick % 12 === 0) { T.flames = T.flames.filter(f => !(f.x > q.x0 - 6 && f.x < q.x1 + 6 && Math.abs(f.y - y) < 14)); for (const o of s.list) if (o.fire > 0 && o.x0 < q.x1 && o.x1 > q.x0) { o.fire = 0; o.t = CITY.OIL - 1; sim.ev('quench', { x: (o.x0 + o.x1) / 2, y }); } for (const b of P.b) if (b.on && b.burn > 0 && b.x > q.x0 && b.x < q.x1 && Math.abs(b.y1 - y) < 8) b.wetness = 8; }
        if (q.t > CITY.OIL) s.list.splice(i, 1);
      }
      if (on && on.k === 'oil' && !on.fire && !(S.prevIn & 3) && Math.abs(S.vx) < Math.abs(s.v) && S.mode === 'play') S.vx = s.v * .992; s.v = S.vx;      // he slides on when he lets go
    } });
  function light(q) { q.fire = .01; sim.ev('oilfire', { x: (q.x0 + q.x1) / 2, y: line(Math.round((q.x0 + q.x1) / 2)), x0: q.x0, x1: q.x1 }); }
  function pour(k, x, y, d, len) { const g = line(Math.round(x)); if (y < g - 34) return; const L = pools.state.list; if (L.length > 7) L.shift(); const down = clamp(line(Math.round(x + 20)) - line(Math.round(x - 20)), -20, 20) * 1.2; L.push({ k, x0: x - 4, x1: x + 4, from: x - (d < 0 ? len : len * .25) - Math.max(0, -down), to: x + (d > 0 ? len : len * .25) + Math.max(0, down), t: 0, fire: 0, id: ++S.hitId }); sim.ev('pour', { k, x, y: g, dir: d }); }
  for (const x of PL.oil) fix('oil', x, { material: 'clay', toy: 1, box: s => s.m ? null : B(x - 12, line(x) - 34, x + 12, line(x)), hit(h, s) { sway(s, h, .3); if (spare(h, x, x + 95)) return true; s.m = 1; s.t = 0; const g = line(x); broke('oil', x, g - 16, 'clay', h.dir); for (let k = 0; k < 7; k++) toss('shardc', x + rr(-9, 9), g - rr(6, 28), h.dir * rr(10, 130), -rr(30, 140), { v: k }); pour('oil', x, g, h.dir, 84); toy('oil', x - 14, x + 96, 1); return true; } });
  for (const x of PL.jars) fix('waterjar', x, { material: 'clay', toy: 1, box: s => s.m ? null : B(x - 12, line(x) - 38, x + 12, line(x)), hit(h, s) { sway(s, h, .3); if (spare(h, x, x + 95)) return true; s.m = 1; s.t = 0; const g = line(x); broke('waterjar', x, g - 24, 'clay', h.dir); for (let k = 0; k < 7; k++) toss('shardc', x + rr(-9, 9), g - rr(14, 34), h.dir * rr(10, 130), -rr(30, 140), { v: 2 }); pour('water', x, g, h.dir, 84); toy('waterjar', x - 14, x + 96, 0); return true; } });

  /* ---- melons, carpet, pigeon house, casks, rope over the street ---- */
  for (const x of PL.melons) fix('melons', x, { material: 'leaf', toy: 1, box: s => s.m ? null : B(x - 20, line(x) - 30, x + 20, line(x)), hit(h, s) { if (spare(h, x, x + 95)) { sway(s, h, .3); return true; } s.m = 1; S.smashed++; const g = line(x); [[-13, 6], [0, 6], [13, 6], [-7, 17], [7, 17], [0, 28]].forEach(([a, b], k) => toss('melon', x + a, g - b, h.dir * rr(50, 210), -rr(10, 130))); sim.ev('topple', { x, y: g - 10, dir: h.dir, kind: 'melons' }); toy('melons', x - 14, x + 100, 0); crush(x - 10, x + 70, g, h.dir); return true; } });
  for (const x of PL.carpets) fix('carpet', x, { material: 'rope', toy: 1, box: s => s.m ? null : B(x - 8, line(x) - 26, x + 8, line(x)), hit(h, s) { if (spare(h, x, x + 95)) { sway(s, h); return true; } s.m = 1; s.t = 0; S.smashed++; sim.ev('carpet', { x, y: line(x), dir: 1 }); toy('carpet', x - 6, x + 100, 0); crush(x, x + 84, line(x), 1); return true; } });
  for (const [x, y] of PL.doves) fix('pigeons', x, { material: 'stone', toy: 1, y, start: { hp: 5 }, box: s => s.m > 1 ? null : B(x - 15, y - 44, x + 15, y), hit(h, s) { sway(s, h, .2); if (!s.m && !spare(h, x, x + 95)) { s.m = 1; s.t = 0; sim.ev('flock', { x, y: y - 30, n: 12, dir: 1 }); toy('pigeons', x - 14, x + 96, 0, y); } s.hp -= h.power; if (s.hp <= 0) { s.m = 2; broke('dove', x, y - 24, 'stone', h.dir); for (let k = 0; k < 7; k++) toss('brick', x + rr(-10, 10), y - rr(16, 40), h.dir * rr(20, 140), -rr(20, 120)); } return true; } });
  for (const x of PL.casks) fix('barrels', x, { material: 'wood', toy: 1, box: s => s.m ? null : B(x - 24, line(x) - 34, x + 24, line(x)), hit(h, s) { sway(s, h, .3); if (spare(h, x, x + 95)) return true; s.m = 1; S.smashed++; const g = line(x); [[-15, 7], [0, 7], [15, 7], [-8, 20], [8, 20]].forEach(([a, b], k) => { const c = toss('tun', x + a, g - b, h.dir * (120 + k * 22), -rr(0, 60)); if (c) { c.va = h.dir * 14; c.hurled = .8; } }); sim.ev('topple', { x, y: g - 12, dir: h.dir, kind: 'barrels' }); toy('barrels', x - 10, x + 110, 1); return true; } });
  for (const [x, x1] of PL.ropes) fix('rope', x, { material: 'rope', toy: 1, x0: x, x1, low: 1, box: () => B(x - 8, line(x) - 14, x + 8, line(x)), hit(h, s) { sway(s, h); if (spare(h, x, x1) || (s.m && s.t < 3)) return true; s.m = 1; s.t = 0; sim.ev('tight', { x: (x + x1) / 2, y: line(x) - 8, x0: x, x1 }); toy('rope', x, x1 + 6, 1); crush(x, x1, line(x), 1); return true; }, step(s) { if (s.m && s.t > 6) s.m = 0; } });

  /* ---- net and crane: cut the rope at the peg, or strike the net itself ---- */
  for (const [x, nx, ny] of PL.nets) fix('net', x, { material: 'rope', toy: 1, nx, ny, x0: nx - 26, x1: nx + 30, start: { y: ny + 8, vy: 0 }, box: s => s.m ? null : B(x - 7, ny + 6, nx + 20, line(x)), hit(h, s) { const peg = h.x0 < x + 7 && h.x1 > x - 7 && h.y1 > line(x) - 50, net = h.x1 > nx - 18 && h.y0 < s.y + 42; if (!peg && !net) return false; sway(s, h, .6); if (spare(h, x, nx + 30)) return true; s.m = 1; s.t = 0; s.vy = 30; S.smashed++; sim.ev('cutrope', { x: peg ? x : nx, y: peg ? line(x) - 24 : s.y, kind: 'rope', dir: h.dir }); return true; },
    step(s, dt) { if (s.m !== 1) return; s.vy += 1100 * dt; s.y += s.vy * dt; const g = line(nx); if (s.y + 40 >= g) { s.m = 2; s.t = 0; s.y = g; world.shock(nx, g, .7); crush(nx - 26, nx + 28, g, 1); toy('net', nx - 30, nx + 32, 1); sim.ev('crash', { x: nx, y: g, x0: nx - 24, x1: nx + 24, material: 'rope', dir: 0 }); for (let k = 0; k < 6; k++) toss(k < 4 ? 'fruit' : 'melon', nx + rr(-18, 18), g - 16, rr(-120, 150), -rr(40, 150), { v: k & 1 }); } } });

  /* ---- kiln: always burning. What is held into its mouth burns; broken it throws its fire along the street ---- */
  for (const x of PL.kilns) fix('kiln', x, { material: 'stone', start: { hp: 16 }, calm: 1, box: s => s.m ? null : B(x - 26, line(x) - 54, x + 26, line(x)), hit(h, s) { const g = line(x); sway(s, h, .12); s.hp -= h.power; sim.ev('sparks', { x: clamp(h.dir > 0 ? x - 18 : x + 18, h.x0, h.x1), y: g - 22, dir: h.dir, n: 4 + 3 * h.power }); if (s.hp <= 0) { s.m = 1; s.t = 0; broke('kiln', x, g - 28, 'stone', h.dir); world.shock(x, g, .8); for (let k = 0; k < 9; k++) toss('brick', x + rr(-20, 20), g - rr(18, 50), h.dir * rr(20, 200), -rr(40, 200)); for (let k = 0; k < 9; k++) T.flames.push({ x: x + rr(-10, 10), y: g - 8, vx: h.dir * rr(40, 260), vy: -rr(60, 200), t: 0, life: rr(3, 4.5), on: 0 }); crush(x - 20, x + 90 * h.dir, g, h.dir); toy('kiln', x - 30, x + 90, 1); } return true; },
    step(s) { if (!s.m && S.tick % 60 === 0 && Math.abs(S.x - x) < 300) for (const a of [-4, 4]) T.flames.push({ x: x + a, y: line(x) - 2, vx: 0, vy: 0, t: 0, life: .6, on: 0 }); } });

  /* ---- the two gates ---- */
  const gates = PL.gates.map((x, i) => { const g = line(x), id = 'cgate' + i, box = [x - 14, g - CITY.GATE_H, x - 4, g]; return fix('gate', x, { material: 'wood', calm: 1, x0: x - 14, x1: x - 4, g, start: { hp: CITY.GATE, want: 0, up: 1 }, onReset: () => sim.two && sim.two.wall(id, null), box: s => s.m === 1 ? B(x - 16, g - CITY.GATE_H, x - 2, g) : null,
    hit(h, s) { if (h.from !== 'hero' && h.from !== 'thrown') return false; s.hp = Math.max(0, s.hp - Math.min(4, h.power)); sway(s, h, .15); sim.ev('gatecrack', { i, hp: s.hp, x: x - 9, y: clamp((h.y0 + h.y1) / 2, g - 60, g - 8), dir: h.dir }); if (s.hp <= 0) { s.m = 2; s.t = 0; sim.two.wall(id, null); broke('gate', x - 9, g - 34, 'wood', h.dir); for (let k = 0; k < 8; k++) toss('slat', x - 9 + rr(-4, 4), g - rr(8, 64), h.dir * rr(40, 220), -rr(20, 150), { v: k & 1 }); crush(x - 6, x + 40, g, h.dir); sim.ev('gateopen', { i, x: x - 9, y: g - 30, how: 'broken' }); } return true; },
    step(s, dt) { const to = s.m === 1 ? 0 : 1; if (s.up !== to && s.m < 2) { s.up = to ? Math.min(1, s.up + dt * 1.6) : Math.max(0, s.up - dt * 4.5); if (!s.up) { world.shock(x - 9, g, .4); sim.ev('gatedown', { i, x: x - 9, y: g }); } } if (s.m === 1 && s.want && sim.two.wall(id, box)) s.want = 0; } }); });
  const shut = i => { const q = gates[i]; if (!q || q.state.m) return false; Object.assign(q.state, { m: 1, t: 0, hp: CITY.GATE, want: 1 }); sim.ev('gateshut', { i, x: q.x - 9, y: q.o.g - 40 }); return true; };
  const open = i => { const q = gates[i]; if (!q || q.state.m !== 1) return false; q.state.m = 0; q.state.want = 0; sim.two.wall('cgate' + i, null); sim.ev('gateopen', { i, x: q.x - 9, y: q.o.g - 30, how: 'up' }); return true; };

  /* ---- water of the fountain and the vats, basins of the dyers, animals ---- */
  for (const [x0, x1, g, c] of PL.splash) fix('splash', (x0 + x1) / 2, { material: 'stone', calm: 1, x0, x1, g, c, box: () => B(x0, g - 24, x1, g), hit(h, s) { if (s.q > S.t) return false; s.q = S.t + .18; sim.ev('dyesplash', { x: clamp(h.dir > 0 ? h.x1 - 10 : h.x0 + 10, x0 + 4, x1 - 4), y: g - 20, c, v: .3 + .2 * h.power }); return true; }, start: { q: 0 } });
  fix('basins', 0, { hit: () => false, step() { LV.water.forEach((w, i) => { for (const b of P.b) if (b.on && b.mode === 1 && b.x > w.x0 && b.x < w.x1 && b.y > w.y + 2) { sim.ev('dyesplash', { x: b.x, y: w.y - 2, c: PL.basins[i % 2], v: clamp(Math.sqrt(b.m) / 18, .3, 1) }); Y.remove(b); } }); } });
  for (const [x0, x1, h0, m] of PL.touch) fix('touch', (x0 + x1) / 2, { material: m === 'fire' ? 'stone' : m, x0, x1, calm: 1, start: { q: 0 }, box: () => B(x0, line(Math.round((x0 + x1) / 2)) - h0, x1, line(Math.round((x0 + x1) / 2))), hit(h, s) { if (h.from === 'hero' && s.q !== h.id) { s.q = h.id; const x = clamp(h.dir > 0 ? h.x1 - 9 : h.x0 + 9, x0, x1), y = clamp((h.y0 + h.y1) / 2, line(Math.round(x)) - h0 + 3, line(Math.round(x)) - 4); if (m === 'fire') sim.ev('sparks', { x, y, dir: h.dir, n: 4 }); else sim.ev('chips', { x, y, dir: h.dir, material: m, soft: 1 }); } return false; } });      // no stop of the picture for these: he only brushes them
  const SOME = () => sim.thief && sim.thief.state ? sim.thief.state.x : -999;
  for (const x of PL.dogs) fix('dog', x, { box: () => null, hit: () => false, step(s) { const d = Math.min(Math.abs(S.x - x), Math.abs(SOME() - x)); if (!s.m && d < 24) { s.m = 1; s.t = 0; sim.ev('bark', { x, y: line(x) }); } else if (s.m && s.t > 2.4 && d > 60) s.m = 0; else if (s.m && s.t > 1.1 && s.t - 1 / 120 <= 1.1) sim.ev('bark', { x, y: line(x) }); } });
  for (const x of PL.hens) fix('hen', x, { start: { x, y: 0, vy: 0, d: 1, wait: 0 }, box: () => null, hit: () => false, step(s, dt) { const a = S.x - s.x, b = SOME() - s.x, q = Math.abs(a) < Math.abs(b) ? a : b; if (!s.m) { if (Math.abs(q) < 22 || (T.noise > .5 && Math.abs(T.noiseX - s.x) < 70)) { s.m = 1; s.t = 0; s.d = q > 0 ? -1 : 1; if (S.tick % 2) s.d = -s.d; s.vy = -rr(70, 130); sim.ev('cluck', { x: s.x, y: line(x) }); } } else { s.vy += 260 * dt; s.y = Math.min(0, s.y + s.vy * dt); s.x = clamp(s.x + s.d * 74 * dt, x - 70, x + 70); if (s.t > .9 && s.y >= 0) { s.m = 0; s.vy = 0; } } } });

  /* ---- each step: springing cloth, falling stacks, coming back at a lamp; and the cloth he is caught in ---- */
  const me = fix('hands', 0, { start: { tangle: 0, drop: [] }, box: () => null, hit: () => false, step(s, dt) {
    for (const e of S.events.slice()) {
      if (e.type === 'land' && S.kind === 2) { const i = plats.find(i => kindOf(i) === 'awning' && S.x > PLATS[i].x0 - 6 && S.x < PLATS[i].x1 + 6 && Math.abs(S.y - PLATS[i].y) < 3); if (i !== undefined && !(S.gone[i] > 0)) { const up = (S.prevIn & 4) && e.v > 150 && S.slam.at !== 'hit'; sim.ev('spring', { i, x: S.x, y: S.y, v: e.v, up: up ? 1 : 0 }); if (up) { S.ground = false; S.vy = -CITY.SPRING; S.jumping = false; S.airT = 0; S.jumpT = 0; S.slam.calm = .16; } } }
      if (e.type === 'platbreak' && !e.own && plats.includes(e.i)) after(e.i, e.dir);
      if (e.type === 'heroback') { const i = S.checkpoint, a = LV.lanterns[i].x - 70, b = LV.lanterns[i + 1] ? LV.lanterns[i + 1].x + 10 : W; for (const t of all) if (t !== me && t.x >= a && t.x < b && t.name !== 'gate' && t.name !== 'column') t.reset(); pools.state.list = []; s.tangle = 0; }
    }
    for (let k = s.drop.length - 1; k >= 0; k--) if (S.t >= s.drop[k][1]) { fell(s.drop[k][0], 1, 2); s.drop.splice(k, 1); }
    bear(); if (s.tangle > 0) { s.tangle = Math.max(0, s.tangle - dt); if (S.act) s.tangle = 0; }
  } });

  /* ---- for the other teams ---- */
  const nearest = (f, x, r) => { let b = null, d = r; for (const t of all) if (f(t) && Math.abs(t.x - x) < d) { d = Math.abs(t.x - x); b = t; } return b; };
  function trick(kind, x) {
    if (kind === 'stall') { const q = nearest(t => t.name === 'stall' && !t.state.m, x, 44); return !!q && q.pull(-1); }
    if (kind === 'shelf') { const q = nearest(t => t.name === 'rack' && !t.state.m, x, 60); return !!q && q.pull(-1); }
    if (kind === 'awning') { const q = nearest(t => t.name === 'awning' || t.name === 'awning2', x, 110); if (!q) return false; const did = q.name === 'awning' ? fell(q.o.i, -1, 2) : q.drop(-1); if (did && S.x > q.x0 - 30 && S.x < q.x1 + 30 && S.y > line(q.x) - 40) me.state.tangle = CITY.TANGLE; return did; }
    if (kind === 'gate') { const i = gates.findIndex(q => Math.abs(q.x - x) < 60); return i >= 0 && shut(i); } return false;
  }
  return { all, toys: all.filter(t => t.toy).map(t => ({ kind: t.name, x: t.x, x0: t.x0, x1: t.x1, state: t.state })), gates: gates.map(q => ({ x: q.x, get shut() { return q.state.m === 1; }, get hp() { return q.state.hp; } })), trick, shut, open, pour, fell, pools: pools.state, me: me.state,
    /* in the cloth he gets on only half as fast; a stroke cuts him free */
    input: i => me.state.tangle > 0 && !(i & 8) ? (S.tick & 2 ? i & ~7 : i & ~4) : i };
}
if (typeof module !== 'undefined') module.exports = { addCity, CITY, CITY_KINDS, CITY_PLACES };
