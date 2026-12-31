// Turns a seed into an island: a list of voxels, each with a birth time, a colour change time and a
// dissolve delay. Nothing is hand placed. Every rule below runs on the grid.
import { mulberry, hash3, noise3, clamp, smooth, lerp } from './rng.js';
import { PALETTES } from './palettes.js';

export const T = {
  loop: 16, land: 0.72, rock: [0.72, 3.2], grass: [2.8, 4.3], water: [4.15, 6.1], trees: [5.75, 8.1],
  build: [8.0, 9.55], life: 9.5, dissolve: 13.55, flight: 1.55, done: 10.2,
};
export const S = { TERRAIN: 0, BUILD: 1, LEAF: 2, WATER: 3, WOOD: 4, DECOR: 5, FALL: 6, DRIFT: 7, SMOKE: 8, FLY: 9, BUBBLE: 10, SAIL: 11, OBJ: 12, CORE: 13, DUST: 14 };
// Where the camera stands around the island at a given second, relative to the waterfall. Trees, meadow and sheep are laid out for it.
export const orbit = (t) => { const w = (x) => x + .42 * Math.sin((x / 16) * Math.PI * 2) * 16 / (Math.PI * 2); return -(w(t) - w(5.2)) / 16 * Math.PI * 2; };
export const SEED_Y = 17;
const NX = 80, NY = 80, NZ = 80, OX = 40, OY = 36, OZ = 40;
const at = (x, y, z) => ((y + OY) * NZ + (z + OZ)) * NX + (x + OX);
const N4 = [[1, 0], [-1, 0], [0, 1], [0, -1]];
const N6 = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
const hex = (h) => parseInt(h.slice(1), 16);

export function pickPalette(seed) {
  const r = mulberry(seed ^ 0x51f15e)(); let sum = 0; for (const p of PALETTES) sum += p.weight;
  let a = r * sum; for (const p of PALETTES) { a -= p.weight; if (a <= 0) return p; } return PALETTES[0];
}

// Records for one mesh. Objects (sheep, birds, clouds, seed, sails) use the same layout.
const GRP = { now: 0 }; // which thing a voxel belongs to: 0 ground, 1.. trees, 100 building, 200 crystal crown
class Voxels {
  constructor() { this.n = 0; for (const k of ['x', 'y', 'z', 'birth', 'swap', 'dis', 'style', 'sway', 'rnd', 'ca', 'cb', 'emis', 'lamp', 'obj', 'solid', 'grp']) this[k] = []; }
  add(o) {
    this.x.push(o.x); this.y.push(o.y); this.z.push(o.z); this.birth.push(o.birth ?? 0); this.swap.push(o.swap ?? 999);
    this.dis.push(o.dis ?? 99); this.style.push(o.style ?? 0); this.sway.push(o.sway ?? 0); this.rnd.push(o.rnd ?? 0);
    this.ca.push(o.ca); this.cb.push(o.cb ?? o.ca); this.emis.push(o.emis ?? 0); this.lamp.push(0); this.obj.push(o.obj ?? 0); this.solid.push(o.solid ?? 1); this.grp.push(o.grp ?? GRP.now);
    return this.n++;
  }
}

const ramp = (r, k) => hex(r[clamp(Math.floor(k * r.length), 0, r.length - 1)]);
const jit = (c, h, amt = 7) => { // tiny per voxel value change, keeps the hue
  const d = (h - .5) * 2 * amt; const f = (v) => clamp(Math.round(v + d), 0, 255);
  return (f(c >> 16) << 16) | (f((c >> 8) & 255) << 8) | f(c & 255);
};

// Options for a different build of island: palette id, R0 (radius), spring (height of the spring), knoll [height, radius], kind of building, deep (length of the root).
export const OPT = {};
export function* generate(seed) {
  for (let attempt = 0; attempt < 12; attempt++) {
    const r = yield* tryGenerate(seed, attempt);
    if (r) { r.attempt = attempt; return r; }
  }
  throw new Error('no island for seed ' + seed);
}
export function generateNow(seed) { const g = generate(seed); let s; do s = g.next(); while (!s.done); return s.value; }

export const fails = {}; const fail = (k) => { fails[k] = (fails[k] || 0) + 1; return null; };
function* tryGenerate(seed, attempt) {
  const O = OPT[seed] || {}, P = O.palette ? PALETTES.find((p) => p.id === O.palette) : pickPalette(seed), R = mulberry(Math.imul(seed, 2654435761) + attempt * 7919), sd = (seed * 131 + attempt * 17) | 0;
  const rr = (a, b) => a + (b - a) * R(), ri = (a, b) => Math.floor(rr(a, b + 1)), pick = (a) => a[Math.floor(R() * a.length)];
  GRP.now = 0; const V = new Voxels(), occ = new Int32Array(NX * NY * NZ); // occ: voxel index + 1
  const inGrid = (x, y, z) => x > -OX && x < OX - 1 && z > -OZ && z < OZ - 1 && y > -OY && y < NY - OY - 1;
  const put = (o, force) => {
    if (!inGrid(o.x, o.y, o.z)) return -1; const i = at(o.x, o.y, o.z);
    if (occ[i] && !force) return -1;
    o.rnd ??= hash3(o.x, o.y, o.z, sd);
    const id = V.add(o); occ[i] = id + 1; return id;
  };

  // ---- 1. Outline ---------------------------------------------------------------------------------
  const R0 = O.R0 ? (R(), O.R0) : rr(23.3, 25.2), ph = [R() * 7, R() * 7, R() * 7], am = [rr(.05, .1), rr(.04, .075), rr(.02, .045)];
  const Rad = (a) => R0 * (1 + am[0] * Math.sin(2 * a + ph[0]) + am[1] * Math.sin(3 * a + ph[1]) + am[2] * Math.sin(5 * a + ph[2]));
  const G = 34, W = 2 * G + 1, ci = (x, z) => (z + G) * W + (x + G), within = (x, z) => Math.abs(x) <= G && Math.abs(z) <= G;
  const land = new Uint8Array(W * W), cells = [], edgeK = new Float32Array(W * W);
  for (let z = -G; z <= G; z++) for (let x = -G; x <= G; x++) {
    const r = Math.hypot(x, z), RR = Rad(Math.atan2(z, x)) + (noise3(x * .22, 0, z * .22, sd) - .5) * 3.2;
    edgeK[ci(x, z)] = clamp(1 - r / RR); if (r < RR) land[ci(x, z)] = 1;
  }
  const isLand = (x, z) => within(x, z) && land[ci(x, z)] === 1;
  for (let k = 0; k < 2; k++) for (let z = -G; z <= G; z++) for (let x = -G; x <= G; x++) // shave stray cells
    if (isLand(x, z) && N4.filter(([a, b]) => isLand(x + a, z + b)).length < 2) land[ci(x, z)] = 0;
  { // keep only what is connected to the middle
    const seen = new Uint8Array(W * W), q = [[0, 0]]; seen[ci(0, 0)] = 1;
    while (q.length) { const [x, z] = q.pop(); cells.push([x, z]); for (const [a, b] of N4) if (isLand(x + a, z + b) && !seen[ci(x + a, z + b)]) { seen[ci(x + a, z + b)] = 1; q.push([x + a, z + b]); } }
    land.set(seen);
  }

  // ---- 2. Heights: a spring terrace, a knoll behind it, terraces of two -------------------------------
  const waterDir = R() * Math.PI * 2, side = 1, wd = [Math.cos(waterDir), Math.sin(waterDir)];
  const buildDir = waterDir + side * rr(1.75, 2.3), Rb = Rad(buildDir) * .56;
  const B = { x: Math.round(Math.cos(buildDir) * Rb), z: Math.round(Math.sin(buildDir) * Rb) };
  const kd = waterDir - side * rr(2.0, 2.75), KN = { x: Math.cos(kd) * 10.5, z: Math.sin(kd) * 10.5, h: rr(6, 8.5), r: rr(8.5, 10.5) }; if (O.knoll) { KN.h = O.knoll[0]; KN.r = O.knoll[1]; if (O.knoll[2]) { KN.x *= O.knoll[2]; KN.z *= O.knoll[2]; } };
  const H = new Int16Array(W * W), h = (x, z) => H[ci(x, z)];
  const springH = O.spring ? (R(), O.spring) : ri(5, 6);
  for (const [x, z] of cells) {
    const r = Math.hypot(x, z) / R0;
    let v = springH * smooth(.72, .12, r) + (noise3(x * .085, 3, z * .085, sd) - .5) * 4.2 + .6;
    const k = Math.hypot(x - KN.x, z - KN.z) / KN.r; v += KN.h * smooth(1, .15, k) * (.8 + .4 * noise3(x * .2, 9, z * .2, sd));
    v = Math.max(0, v);
    let t = 2 * Math.round(v / 2); if (Math.abs(v - t) > .72 && noise3(x * .3, 5, z * .3, sd) > .5) t += Math.sign(v - t); // broken ledges
    H[ci(x, z)] = t;
  }
  const kind0 = pick(['cottage', 'windmill', 'cottage', 'windmill', 'tower']), kind = O.kind || kind0;
  const flat = kind === 'cottage' ? 6.4 : 5.4;
  { // level a pad for the building
    let s = 0, n = 0; for (const [x, z] of cells) if (Math.hypot(x - B.x, z - B.z) < 5) { s += h(x, z); n++; }
    if (n < 60) return fail('pad'); B.y = clamp(2 * Math.round(s / n / 2), 2, O.spring ? 8 : 6);
    for (const [x, z] of cells) { const d = Math.hypot(x - B.x, z - B.z); if (d < flat) H[ci(x, z)] = B.y; else if (d < flat + 2.5) H[ci(x, z)] = Math.round(lerp(B.y, h(x, z), (d - flat) / 2.5)); }
  }
  yield;

  // ---- 3. Water course: spring, stream, pond, lip ---------------------------------------------------
  const WL = new Int16Array(W * W).fill(-99), PD = new Uint8Array(W * W); // water level, pond flag
  const Rw = Rad(waterDir), pc = [wd[0] * Rw * .55, wd[1] * Rw * .55], perp = [-wd[1], wd[0]];
  const meander = rr(2.2, 4) * (R() < .5 ? 1 : -1), pr = rr(5.2, 6.4), exitA = rr(-.35, .35);
  const path = [];
  for (let i = 0; i <= 60; i++) { const s = i / 60, m = Math.sin(s * Math.PI) * meander; path.push([pc[0] * s + perp[0] * m, pc[1] * s + perp[1] * m, 0]); }
  const ex = [Math.cos(waterDir + exitA), Math.sin(waterDir + exitA)];
  for (let i = 1; i <= 60; i++) { const s = i / 60; path.push([pc[0] + ex[0] * s * 22 + perp[0] * Math.sin(s * 6) * 1.2, pc[1] + ex[1] * s * 22 + perp[1] * Math.sin(s * 6) * 1.2, 1]); }
  let lev = h(0, 0), pondLev = 99; const P0 = [];
  for (const [x, z] of cells) { const a = Math.atan2(z - pc[1], x - pc[0]), d = Math.hypot(x - pc[0], z - pc[1]); if (d < pr * (1 + .16 * Math.sin(2 * a + ph[1]) + .1 * Math.sin(3 * a + ph[2]))) { P0.push([x, z, d]); } }
  if (P0.length < 45) return fail('pond');
  { const hs = P0.map(([x, z]) => h(x, z)).sort((a, b) => a - b); pondLev = clamp(hs[hs.length >> 1], 1, Math.max(1, lev - 3)); }
  if (lev < 4) lev = 4;
  const levels = path.map(([x, z, out]) => {
    const X = Math.round(x), Z = Math.round(z);
    if (out) return pondLev; if (isLand(X, Z)) lev = Math.max(pondLev, Math.min(lev, h(X, Z))); return lev;
  });
  for (const [x, z] of cells) {
    let bd = 1e9, bi = 0; for (let i = 0; i < path.length; i++) { const d = (x - path[i][0]) ** 2 + (z - path[i][1]) ** 2; if (d < bd) { bd = d; bi = i; } }
    const wide = bi < 6 ? 1.9 : bi > 60 ? 1.75 : 1.35;
    if (bd < wide * wide) { WL[ci(x, z)] = levels[bi]; }
  }
  for (const [x, z] of P0) { WL[ci(x, z)] = pondLev; PD[ci(x, z)] = 1; }
  for (const [x, z, d] of P0) H[ci(x, z)] = pondLev - (d < pr * .55 ? 3 : d < pr * .82 ? 2 : 1);
  const wl = (x, z) => (within(x, z) ? WL[ci(x, z)] : -99);
  for (const [x, z] of cells) { // stream beds are one deep, banks are always high enough to hold the water
    if (wl(x, z) > -99) { if (!PD[ci(x, z)]) H[ci(x, z)] = wl(x, z) - 1; continue; }
    let need = -99; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) need = Math.max(need, wl(x + a, z + b));
    if (need > h(x, z)) H[ci(x, z)] = need; else if (need > -99 && h(x, z) - need > 3) H[ci(x, z)] = need + 2;
    const pd = Math.hypot(x - pc[0], z - pc[1]); if (pd < pr + 3.4 && h(x, z) > pondLev + 2) H[ci(x, z)] = Math.max(pondLev + 2, need);
  }
  const top = (x, z) => (isLand(x, z) ? h(x, z) : -99);

  // The flow itself: a small cellular automaton. Water falls if it can, otherwise it spreads sideways.
  const wet = new Map(), order = [], key = (x, y, z) => at(x, y, z), lips = new Map(); let tick = 0;
  const wetAdd = (x, y, z, t, fall) => { const k = key(x, y, z); if (!wet.has(k)) { const c = { x, y, z, t, fall }; wet.set(k, c); order.push(c); } };
  for (const [x, z] of [[0, 0], [1, 0], [0, 1], [-1, 0], [0, -1]]) if (wl(x, z) > -99) wetAdd(x, wl(x, z), z, 0, 0);
  for (let grew = true; grew && tick < 220; tick++) {
    grew = false; const n = order.length;
    for (let i = 0; i < n; i++) {
      const c = order[i]; if (c.t > tick) { grew = true; continue; }
      const solidBelow = c.y - 1 <= top(c.x, c.z), wetBelow = wet.has(key(c.x, c.y - 1, c.z));
      if (!solidBelow && !wetBelow) { wetAdd(c.x, c.y - 1, c.z, tick + 1, 1); grew = true; continue; }
      if (c.y > wl(c.x, c.z)) continue; // a falling column does not spread
      for (const [a, b] of N4) {
        const X = c.x + a, Z = c.z + b;
        if (!isLand(X, Z)) { const k = X + ',' + Z; if (!lips.has(k)) { lips.set(k, { x: X, z: Z, y: c.y, t: tick + 1 }); grew = true; } continue; }
        if (c.y <= top(X, Z) || wet.has(key(X, c.y, Z))) continue;
        if (wl(X, Z) === -99) return fail('leak'); // leak, should be impossible
        wetAdd(X, c.y, Z, tick + 1 + (R() < .25 ? 1 : 0), c.y > wl(X, Z) ? 1 : 0); grew = true;
      }
    }
  }
  if (lips.size < 2 || order.length < 60) return fail('dry');
  const maxTick = Math.max(...[...lips.values()].map((l) => l.t)), tw = (t) => T.water[0] + .25 + (T.water[1] - T.water[0] - .25) * Math.min(1.12, t / maxTick);
  yield;

  // ---- 4. Rock and soil ------------------------------------------------------------------------------
  const spikes = Array.from({ length: 6 }, () => { const a = R() * 7, d = R() * R0 * .55; return [Math.cos(a) * d, Math.sin(a) * d, rr(2.5, 5), rr(3, 7)]; });
  const maxD = R0 * 1.3, disOf = (x, z) => .02 + .5 * Math.pow(edgeK[ci(x, z)] ?? 0, .8) + noise3(x * .16, 1, z * .16, sd + 5) * .2;
  const growT = (x, y, z) => { // rings of cubes, one pulse after the other
    const d = Math.min(.999, Math.hypot(x, z, (y - 5) * .95) / maxD), q = Math.pow(d, .92) * 8, k = Math.floor(q);
    return T.rock[0] + (T.rock[1] - T.rock[0]) * ((k + (q - k) * .55) / 8) + hash3(x, y, z, sd) * .07;
  };
  // Grass spreads as an Eden growth from the spring.
  const gt = new Int16Array(W * W).fill(-1); { let fr = [[0, 0]], t = 0; gt[ci(0, 0)] = 0; while (fr.length) { t++; const nx = []; for (const c of fr) { let left = false; for (const [a, b] of N4) { const X = c[0] + a, Z = c[1] + b; if (!isLand(X, Z) || gt[ci(X, Z)] >= 0) continue; if (R() < .62) { gt[ci(X, Z)] = t; nx.push([X, Z]); } else left = true; } if (left) nx.push(c); } fr = nx; } for (const [x, z] of cells) if (gt[ci(x, z)] < 0) gt[ci(x, z)] = t; }
  let gmax = 1; for (const [x, z] of cells) gmax = Math.max(gmax, gt[ci(x, z)]);
  const tg = (x, z) => T.grass[0] + (T.grass[1] - T.grass[0]) * Math.pow(gt[ci(x, z)] / gmax, .9);
  const rockTop = (x, z) => { // steep knoll cells show bare rock
    let m = 0; for (const [a, b] of N4) m = Math.max(m, h(x, z) - top(x + a, z + b)); return h(x, z) >= springH + 3 && noise3(x * .35, 2, z * .35, sd) > .56;
  };
  let minY = 0; const blockCrown = [];
  for (const [x, z] of cells) {
    const k = edgeK[ci(x, z)], n = noise3(x * .17, 7, z * .17, sd);
    let D = 2.4 + (O.deep || 21) * Math.pow(k, .74) * (.6 + .72 * n);
    for (const s of spikes) D += s[3] * smooth(s[2], 0, Math.hypot(x - s[0], z - s[1]));
    D = 2 * Math.round(D / 2) + (hash3(x, 1, z, sd) > .75 ? 1 : 0);
    const bot = Math.max(-30, -Math.round(D)), H0 = h(x, z), soilD = 3 + Math.round(noise3(x * .2, 4, z * .2, sd) * 2);
    minY = Math.min(minY, bot); const w = wl(x, z), isW = w > -99, bare = !isW && rockTop(x, z);
    const nearW = P.sand && !isW && Math.hypot(x - pc[0], z - pc[1]) < pr + 2.6 && h(x, z) <= pondLev + 1, beach = nearW || (P.sand && !isW && k < .1 + .08 * n && H0 <= 2);
    for (let y = bot; y <= H0; y++) {
      const dep = H0 - y, nn = noise3(x * .28, y * .5, z * .28, sd + 2) * .75 + hash3(x, y, z, sd + 3) * .3, o = { x, y, z, style: S.TERRAIN, birth: growT(x, y, z), dis: disOf(x, z) + hash3(x, y, z, 9) * .12 + clamp(y - 2, 0, 12) * .006 };
      if (isW && dep < 2) { o.ca = jit(ramp(P.sand || P.soil, nn), R()); }
      else if (dep < soilD && !bare) {
        o.ca = jit(ramp(P.soil, nn * .55 + .45 * (1 - dep / soilD)), hash3(x, y, z, 1));
        if (dep === 0 && !isW) {
          const g = noise3(x * .13, 8, z * .13, sd) * .7 + hash3(x, 3, z, sd) * .22 + clamp(H0 / 9) * .14;
          let c = ramp(P.grass, g); if (beach) c = ramp(P.sand, nn); else if (P.ground2 && noise3(x * .24, 11, z * .24, sd) > .66 && hash3(x, 5, z, sd) > .35) c = ramp(P.ground2, hash3(x, 6, z, sd));
          o.cb = jit(c, hash3(x, y, z, 2), 5); o.swap = tg(x, z);
        } else if (!isW && !beach && dep === 1 && hash3(x, 2, z, sd) > .42) { o.cb = jit(ramp(P.grassSide, nn), .5); o.swap = tg(x, z) + .12; }
      } else { // rock, in soft strata
        const band = noise3(x * .06, y * .34, z * .06, sd + 7) * .8 + nn * .28 + clamp((y - bot) / 26) * .2 - .08;
        o.ca = jit(ramp(P.rock, band), hash3(x, y, z, 4), 6);
        if (bare && dep === 0 && P.snow) { o.cb = jit(ramp(P.grass, nn), .5); o.swap = tg(x, z); }
      }
      const dt = h(0, 0) - y, md = Math.abs(x) + Math.abs(z); // the clod the seed lands on: whole just before the hit, the wave starts from it
      if (Math.max(Math.abs(x), Math.abs(z)) <= 1 && dt >= 0 && dt <= 2 - Math.max(0, md - (dt ? 0 : 1))) { o.birth = .2 + md * .035 + dt * .03; o.sway = .5; }
      put(o);
    }
  }
  for (const [x, z] of cells) { // hanging vines and embedded crystals
    if (wl(x, z) === -99 && N4.some(([a, b]) => !isLand(x + a, z + b)) && hash3(x, 21, z, sd) > .87) {
      const o = N4.find(([a, b]) => !isLand(x + a, z + b)), X = x + o[0], Z = z + o[1], len = 2 + Math.floor(hash3(x, 22, z, sd) * 5);
      if ([...lips.values()].some((l) => Math.hypot(l.x - X, l.z - Z) < 3)) continue;
      for (let i = 0; i < len; i++) { const y = h(x, z) - i; if (y < -24) break; put({ x: X, y, z: Z, style: S.LEAF, ca: jit(P.snow ? hex(P.snow[1]) : ramp(P.leaves[P.id === 'sakura' ? 2 : 0], .85 - i / len * .8), .5), birth: tg(x, z) + .25 + i * .09, dis: disOf(x, z) * .8, sway: 0 }); }
    }
  }
  for (let i = 0, n = 0; i < 400 && n < 5; i++) {
    const [x, z] = pick(cells); let y = -33; while (y < 0 && !occ[at(x, y, z)]) y++; if (y > -5) continue; n++;
    const len = ri(1, 3); for (let k = 0; k <= len; k++) put({ x, y: y - k, z, style: S.TERRAIN, ca: ramp(P.crystal, k / 3 + .2), emis: .55, birth: T.rock[1] + .1 + k * .1, dis: disOf(x, z) }, k === 0);
    for (const [a, b] of N4) if (R() < .5) put({ x: x + a, y, z: z + b, style: S.TERRAIN, ca: hex(P.crystal[0]), emis: .4, birth: T.rock[1] + .2, dis: disOf(x, z) });
  }
  let crown = null; if (O.crown) { // spires of crystal on the summit. They stand in a hollow and are part of the voxel set, so they get their own corner shading.
    let bx = 0, bz = 0, bh = -1; for (const [x, z] of cells) if (Math.hypot(x - KN.x, z - KN.z) < 5 && h(x, z) > bh) { bh = h(x, z); bx = x; bz = z; } crown = [bx, bh, bz]; GRP.now = 200;
    for (const [dx, dz, w, up, lx, lz] of O.crown) for (let y = -4; y <= up; y++) { const q = w * (y > up - w * 2.2 ? (up - y) / (w * 2.2) : 1) + .3, cx = bx + dx + lx * Math.max(0, y) * .16, cz = bz + dz + lz * Math.max(0, y) * .16; for (let x = -3; x <= 3; x++) for (let z = -3; z <= 3; z++) if (Math.abs(x) + Math.abs(z) <= q) { const X = Math.round(cx) + x, Y = bh + y, Z = Math.round(cz) + z, k = clamp(y / up) * .55 + hash3(X, Y, Z, 3) * .45; if (!inGrid(X, Y, Z)) continue; const o = occ[at(X, Y, Z)]; if (o && V.grp[o - 1] === 200) continue; put({ x: X, y: Y, z: Z, style: S.TERRAIN, ca: jit(ramp(O.gem, k), hash3(X, Y, Z, 5), 6), emis: .9, birth: 0, dis: 99, grp: 200 }, true); } }
    GRP.now = 0; for (let a = -4; a <= 4; a++) for (let c = -4; c <= 4; c++) if (a * a + c * c < 18 && within(bx + a, bz + c)) blockCrown.push([bx + a, bz + c]); }
  for (const c of order) {
    const surf = !wet.has(key(c.x, c.y + 1, c.z)), pond = PD[ci(c.x, c.z)] === 1 && !c.fall;
    const near = N4.some(([a, b]) => { const f = wet.get(key(c.x + a, c.y + 1, c.z + b)); return f && f.fall; });
    const deep = pond ? clamp((pondLev - h(c.x, c.z) - 1) / 2) : 0;
    put({ x: c.x, y: c.y, z: c.z, style: S.WATER, ca: near ? hex(P.foam) : jit(ramp(P.water, c.fall ? .95 : pond ? .8 - deep * .7 + hash3(c.x, c.y, c.z, 1) * .2 : .55 + hash3(c.x, c.y, c.z, 1) * .4), .5), cb: hex(P.foam), birth: tw(c.t), swap: c.t, sway: (surf ? .5 : 0) + (pond ? .25 : 0) + (c.fall ? .125 : 0), dis: disOf(c.x, c.z) + .1 });
  }
  yield;

  // ---- 5. Building -----------------------------------------------------------------------------------
  const blocked = new Uint8Array(W * W), block = (x, z, r) => { for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) if (within(Math.round(x + a), Math.round(z + b)) && a * a + b * b <= r * r + 1) blocked[ci(Math.round(x + a), Math.round(z + b))] = 1; };
  for (const [x, z] of blockCrown) blocked[ci(x, z)] = 1;
  const glows = [], sails = [], bl = [], toC = [-B.x, -B.z];
  const rot = Math.abs(toC[0]) > Math.abs(toC[1]) ? (toC[0] > 0 ? 1 : 3) : (toC[1] > 0 ? 0 : 2); // the door looks at the middle
  const spin = (x, z) => { for (let i = 0; i < rot; i++) [x, z] = [z, -x]; return [x, z]; };
  const b = (x, y, z, c, e = {}) => bl.push({ x, y, z, c, ...e });
  let chimney = null, doorZ, hub = null;
  const cGlass = hex(P.glass);
  if (kind === 'cottage') {
    const X0 = -4, X1 = 3, Z0 = -3, Z1 = 3, hw = 4; doorZ = Z1;
    for (let x = X0; x <= X1; x++) for (let z = Z0; z <= Z1; z++) {
      const ed = x === X0 || x === X1 || z === Z0 || z === Z1, cor = (x === X0 || x === X1) && (z === Z0 || z === Z1); if (!ed) continue;
      for (let y = 1; y <= hw; y++) {
        let c = y === 1 ? ramp(P.stone, hash3(x, y, z, sd)) : cor || y === hw ? ramp(P.timber, hash3(x, y, z, sd)) : ramp(P.wall, hash3(x, y, z, sd)), e = {};
        if (z === Z1 && x >= -3 && x <= -2 && y <= 3) { c = hex(P.door); if (x === -2 && y === 2) c = hex('#e8c25a'); }
        if (((z === Z1 && x >= 0 && x <= 1) || (z === Z0 && (x === -2 || x === -1 || x === 1 || x === 2)) || ((x === X0 || x === X1) && z >= -1 && z <= 0)) && y >= 2 && y <= 3) { c = cGlass; e = { win: 1 }; }
        b(x, y, z, c, e);
      }
    }
    b(-1, 1, Z1 + 1, ramp(P.timber, 1)); b(0, 1, Z1 + 1, hex(P.flowers[0])); b(1, 1, Z1 + 1, hex(P.flowers[1 % P.flowers.length])); b(2, 1, Z1 + 1, hex(P.flowers[P.flowers.length > 2 ? 2 : 0]));
    for (let k = 0; k <= 4; k++) for (let x = X0 - 1; x <= X1 + 1; x++) for (const s of k === 4 ? [0] : [-1, 1]) {
      const z = s * (4 - k), y = hw + 1 + k - 0; const gab = x === X0 - 1 || x === X1 + 1;
      let c = gab ? ramp(P.wall, .9) : jit(ramp(P.roof, (k % 2 ? .7 : .35) + (hash3(x, k, z, sd) - .5) * .5), hash3(x, y, z, sd)); if (P.snow && (!gab) && hash3(x >> 1, k, s, sd) > .3) c = ramp(P.snow, hash3(x, k, z, 2));
      b(x, y, z, c, { roof: 1 }); if (k < 4) b(x, y, z - s, gab ? ramp(P.wall, .5) : ramp(P.roof, .1), { roof: 1 });
      if (!gab && k > 0 && (x === X0 || x === X1)) for (let q = -(3 - k) - 1; q <= 3 - k + 1; q++) if (Math.abs(q) < 4 - k) b(x, y, q, k === 2 && q === 0 ? cGlass : ramp(P.wall, hash3(q, y, x, sd)), k === 2 && q === 0 ? { win: 1 } : {});
    }
    for (let x = X0; x <= X1; x += X1 - X0) for (let q = -3; q <= 3; q++) b(x, hw + 1, q, ramp(P.wall, hash3(q, 5, x, sd)));
    for (let y = hw + 3; y <= hw + 6; y++) b(2, y, -2, ramp(P.stone, hash3(1, y, 1, sd)));
    chimney = [2, hw + 7, -2]; block(B.x, B.z, 6);
  } else if (kind === 'windmill') {
    const ht = 11; doorZ = 3;
    for (let y = 1; y <= ht; y++) { const q = y <= 2 ? 3 : y <= 7 ? 3 - (y > 4 ? .45 : .2) : 2.3; for (let x = -3; x <= 3; x++) for (let z = -3; z <= 3; z++) {
      const f = (X, Z) => Math.max(Math.abs(X), Math.abs(Z)) <= q + .3 && Math.abs(X) + Math.abs(Z) <= q * 1.5 + .4; if (!f(x, z) || (f(x + 1, z) && f(x - 1, z) && f(x, z + 1) && f(x, z - 1))) continue;
      let c = y <= 2 ? ramp(P.stone, hash3(x, y, z, sd)) : y === 7 ? ramp(P.timber, hash3(x, y, z, sd)) : ramp(P.wall, hash3(x, y, z, sd)), e = {};
      if (z >= 2.5 && x === 0 && y <= 3) c = hex(P.door);
      if (((Math.abs(x) >= 2 && z === 0) || (z <= -2 && x === 0)) && (y === 5 || y === 6)) { c = cGlass; e = { win: 1 }; }
      if (z >= 2 && x === 0 && y === 5) { c = cGlass; e = { win: 1 }; }
      if (((Math.abs(x) >= 2 && Math.abs(z) <= 1) || (z <= -2 && Math.abs(x) <= 1)) && y === 4) c = ramp(P.timber, .4); // sill
      if (((Math.abs(x) >= 2 && Math.abs(z) === 1) || (z <= -2 && Math.abs(x) === 1)) && (y === 5 || y === 6)) c = ramp(P.timber, .1); // frame
      b(x, y, z, c, e); } }
    [[3, 3.4], [2, 2.6], [1, 1.5], [0, .6]].forEach(([, q], k) => { for (let x = -3; x <= 3; x++) for (let z = -3; z <= 3; z++) if (Math.hypot(x, z) <= q) { let c = jit(ramp(P.roof, .2 + k * .2 + hash3(x, k, z, sd) * .25), hash3(z, k, x, 1)); if (P.snow && k < 4 && hash3(x, k, z, 7) > .35) c = ramp(P.snow, .9); b(x, ht + 1 + k, z, c, { roof: 1 }); } });
    hub = [0, 9, 4]; b(0, 9, 3, ramp(P.timber, 0)); block(B.x, B.z, 5);
    for (let k = 0; k < 4; k++) for (let i = 1; i <= 7; i++) { const d = [[1, 0], [0, 1], [-1, 0], [0, -1]][k], q = [d[1], -d[0]]; sails.push([d[0] * i, d[1] * i, 0, ramp(P.timber, .9)]); if (i > 1) for (let j = 1; j <= 2; j++) sails.push([d[0] * i + q[0] * j, d[1] * i + q[1] * j, 0, hex(P.sail[(i + (j >> 1)) % 4 === 0 ? 1 : 0])]); }
    sails.push([0, 0, 0, hex(P.roof[1])]); sails.push([0, 0, 1, hex(P.roof[2])]);
  } else { // little stone watchtower with a lantern room
    const ht = 9; doorZ = 3;
    for (let y = 1; y <= ht; y++) { const q = y <= 1 ? 3.3 : 2.75; for (let x = -3; x <= 3; x++) for (let z = -3; z <= 3; z++) { const f = (X, Z) => Math.hypot(X, Z) <= q; if (!f(x, z) || (y > 1 && f(x + 1, z) && f(x - 1, z) && f(x, z + 1) && f(x, z - 1))) continue;
      const stripe = P.id === 'lagoon' ? (y >= 4 && y <= 5) || y === 8 : false; let c = y <= 2 ? ramp(P.stone, hash3(x, y, z, sd)) : stripe ? ramp(P.roof, hash3(x, y, z, sd)) : ramp(P.wall, hash3(x, y, z, sd)), e = {};
      if (z >= 2 && x === 0 && y <= 3) c = hex(P.door); if (((z >= 2 && x === 0) || (Math.abs(x) >= 2 && z === 0) || (z <= -2 && x === 0)) && y >= 5 && y <= 6) { c = cGlass; e = { win: 1 }; } b(x, y, z, c, e); } }
    for (let x = -3; x <= 3; x++) for (let z = -3; z <= 3; z++) { const d = Math.hypot(x, z); if (d <= 3.7) b(x, ht + 1, z, ramp(P.timber, hash3(x, 0, z, sd))); if (d > 2.9 && d <= 3.7 && (x + z) % 2 === 0) b(x, ht + 2, z, ramp(P.timber, 1)); if (Math.max(Math.abs(x), Math.abs(z)) <= 1) for (let y = 2; y <= 3; y++) b(x, ht + y, z, (Math.abs(x) + Math.abs(z)) === 2 ? ramp(P.timber, 0) : cGlass, (Math.abs(x) + Math.abs(z)) === 2 ? {} : { win: 1 }); }
    [2.9, 1.9, .9].forEach((q, k) => { for (let x = -3; x <= 3; x++) for (let z = -3; z <= 3; z++) if (Math.hypot(x, z) <= q) { let c = jit(ramp(P.roof, .3 + k * .25), hash3(x, k, z, 3)); if (P.snow && hash3(x, k, z, 7) > .35) c = ramp(P.snow, .9); b(x, ht + 4 + k, z, c, { roof: 1 }); } }); b(0, ht + 7, 0, hex('#e8c25a')); block(B.x, B.z, 5);
  }
  const bh = Math.max(...bl.map((o) => o.y)), windows = [], doorCell = spin(kind === 'cottage' ? -3 : 0, doorZ + 1);
  bl.sort((p, q) => p.y - q.y || hash3(p.x, 0, p.z, 5) - hash3(q.x, 0, q.z, 5));
  GRP.now = 100; bl.forEach((o, i) => { const [x, z] = spin(o.x, o.z), birth = T.build[0] + (T.build[1] - T.build[0] - .35) * (.75 * o.y / bh + .25 * i / bl.length);
    const id = put({ x: x + B.x, y: o.y + B.y, z: z + B.z, style: S.BUILD, ca: o.c, birth, dis: disOf(B.x, B.z) * .7 + (bh - o.y) * .02 + hash3(o.x, o.y, o.z, 6) * .1, emis: o.win ? 1 : 0 });
    if (id >= 0 && o.win) windows.push({ x: x + B.x, y: o.y + B.y, z: z + B.z, d: spin(Math.abs(o.x) > Math.abs(o.z) ? Math.sign(o.x) : 0, Math.abs(o.x) > Math.abs(o.z) ? 0 : Math.sign(o.z)) }); });
  GRP.now = 0; // a path from the door, and a lantern
  const DX = doorCell[0] + B.x, DZ = doorCell[1] + B.z, fwd = spin(0, 1), stones = [];
  { let x = DX, z = DZ; for (let i = 0; i < 16; i++) { if (!isLand(x, z) || wl(x, z) > -99) break; stones.push([x, z]); const dx = -x, dz = -z; if (i < 2 ? Math.abs(fwd[0]) : Math.abs(dx) > Math.abs(dz)) x += Math.sign(i < 2 ? fwd[0] : dx); else z += Math.sign(i < 2 ? fwd[1] : dz); } }
  stones.forEach(([x, z], i) => { const id = occ[at(x, h(x, z), z)] - 1; blocked[ci(x, z)] = 1; if (id >= 0) { V.cb[id] = jit(i % 3 === 2 ? V.cb[id] : ramp(P.stone, .3 + hash3(x, 1, z, sd) * .7), .5); V.ca[id] = V.cb[id] === V.ca[id] ? V.ca[id] : V.ca[id]; } });
  const lampP = [DX + fwd[0] * 2 + (fwd[1] ? 2 : 0), DZ + fwd[1] * 2 + (fwd[0] ? 2 : 0)]; let lantern = null;
  if (isLand(...lampP) && wl(...lampP) === -99) { const y = h(...lampP); for (let i = 1; i <= 3; i++) put({ x: lampP[0], y: y + i, z: lampP[1], style: S.BUILD, ca: i === 3 ? hex(P.lampGlass) : ramp(P.timber, 0), emis: i === 3 ? 1 : 0, birth: T.build[0] + .3 + i * .1, dis: .3 }); put({ x: lampP[0], y: y + 4, z: lampP[1], style: S.BUILD, ca: ramp(P.timber, 0), birth: T.build[0] + .72, dis: .3 }); lantern = [lampP[0], y + 3, lampP[1]]; block(...lampP, 1); }

  // ---- 6. A pasture for the sheep, then trees around everything -----------------------------------------
  const freeFlat = (x, z, r) => { for (let a = -r; a <= r; a++) for (let c = -r; c <= r; c++) if (a * a + c * c <= r * r + 1) { const X = x + a, Z = z + c; if (!isLand(X, Z) || wl(X, Z) > -99 || blocked[ci(X, Z)] || h(X, Z) !== h(x, z)) return false; } return true; };
  const camDir = (t) => [Math.cos(waterDir + orbit(t)), Math.sin(waterDir + orbit(t))], front = camDir(10.4);
  let past = null, pb = -1e9; for (let r = 7; r >= 3; r--) for (const [x, z] of cells) { if (!freeFlat(x, z, r)) continue; const v = r * 5 + (x * front[0] + z * front[1]) * .8 + R() * 5; if (v > pb) { pb = v; past = { c: [x, z], r }; } }
  const keep = past ? Math.max(5.2, past.r * .8 + 1.4) : 0, spots = [], wideTrees = P.id === 'sakura' || P.id === 'lagoon';
  // How much a tree on this cell would cover the pond, the building or the meadow while they are on show.
  const shows = [[pc[0], pondLev, pc[1], 8.6, 10.6, 1], [pc[0] * .7, pondLev + 1, pc[1] * .7, 8.6, 10.6, .6], [pc[0] - perp[0] * 3, pondLev, pc[1] - perp[1] * 3, 8.6, 10.6, .7], [B.x, B.y + 5, B.z, 8.6, 13.4, 1.3]]; if (past) shows.push([past.c[0], h(...past.c) + 2, past.c[1], 9.6, 11.6, 1]);
  const rTree = wideTrees ? 5.4 : 3.6, covers = (x, z) => { let c = 0; for (const [X, Y, Z, t0, t1, w] of shows) for (let i = 0; i < 5; i++) { const d = camDir(lerp(t0, t1, i / 4)), along = (x - X) * d[0] + (z - Z) * d[1], off = Math.abs((x - X) * d[1] - (z - Z) * d[0]); if (along < 1 || along * .36 > h(x, z) + 10 - Y) continue; c += w * smooth(rTree + 2, rTree - 1.5, off) / 5; } return c; };
  const cand = cells.filter(([x, z]) => freeFlat(x, z, 1) && Math.hypot(x, z) < Rad(Math.atan2(z, x)) * .9 && Math.hypot(x, z) > 4 && (!past || Math.hypot(x - past.c[0], z - past.c[1]) > keep));
  const want = wideTrees ? ri(6, 7) : ri(7, 8);
  for (let k = 0; k < want && cand.length; k++) { let best = null, bs = -1; for (let i = 0; i < 60; i++) { const c = pick(cand); let d = 14; for (const s of spots) d = Math.min(d, Math.hypot(c[0] - s[0], c[1] - s[1])); const db = Math.hypot(c[0] - B.x, c[1] - B.z); if (db < 8.5) continue; const fr = (c[0] - B.x) * -B.x + (c[1] - B.z) * -B.z; if (d < (wideTrees ? 7 : 5.6)) continue; const v = Math.min(d, 10) + 20 - covers(...c) * 9 - (fr > 0 && db < 13 ? 5 : 0); if (v > bs) { bs = v; best = c; } } if (!best || (spots.length >= 5 && bs < 14)) break; spots.push(best); }
  if (spots.length < 4) return fail('trees');
  spots.sort((a, c) => Math.hypot(a[0], a[1]) - Math.hypot(c[0], c[1]));
  const kinds = []; spots.forEach(([x, z], i) => { GRP.now = i + 1; const t0 = T.trees[0] + (T.trees[1] - T.trees[0] - .5) * i / Math.max(1, spots.length - 1), ty = P.trees[i === 0 ? 0 : Math.floor(R() * P.trees.length)]; tree(x, h(x, z), z, ty[0], ty[1], t0, i); kinds.push(ty[0]); block(x, z, 2); }); GRP.now = 0;
  yield;

  function tree(cx, cy, cz, type, li, t0, ti) {
    const L = P.leaves[li], dis = disOf(cx, cz) * .75, D = 1.15, leaf = new Map(), ph0 = hash3(cx, 1, cz, sd), snowy = P.snow && type !== 'cherry';
    const wood = (x, y, z, t, c) => put({ x: cx + x, y: cy + y, z: cz + z, style: S.WOOD, ca: c ?? jit(ramp(P.wood, hash3(x, y, z, sd)), .5), birth: t0 + t * D, dis: dis + y * .01, rnd: ph0, sway: Math.max(0, y - 3) ** 2 * .0009 }, false);
    const line = (a, c, t1, t2, col) => { const n = Math.ceil(Math.max(Math.abs(c[0] - a[0]), Math.abs(c[1] - a[1]), Math.abs(c[2] - a[2]))) || 1; for (let i = 0; i <= n; i++) { const s = i / n; wood(Math.round(lerp(a[0], c[0], s)), Math.round(lerp(a[1], c[1], s)), Math.round(lerp(a[2], c[2], s)), lerp(t1, t2, s), col?.(i)); } };
    const blob = (x, y, z, rx, ry, rz, t) => { for (let a = -Math.ceil(rx); a <= rx + 1; a++) for (let q = -Math.ceil(ry); q <= ry + 1; q++) for (let c = -Math.ceil(rz); c <= rz + 1; c++) { const X = Math.round(x) + a, Y = Math.round(y) + q, Z = Math.round(z) + c, d = Math.hypot((X - x) / rx, (Y - y) / ry, (Z - z) / rz) + (hash3(X + cx, Y, Z + cz, sd) - .5) * .22; if (d > 1.02) continue; const k = X + ',' + Y + ',' + Z, tt = t + d * .3; const o = leaf.get(k); if (!o || o.t > tt) leaf.set(k, { X, Y, Z, t: tt }); } };
    if (type === 'round') {
      const Ht = ri(4, 6), big = R() < .55; for (let y = 1; y <= Ht; y++) wood(0, y, 0, y / Ht * .35); if (big) for (const [a, c] of N4) if (R() < .6) wood(a, 1, c, .1);
      const a0 = R() * 7; for (let i = 0; i < 3; i++) { const a = a0 + i * 2.1 + rr(-.3, .3), l = rr(2, 3), e = [Math.cos(a) * l, Ht + rr(0, 1.4), Math.sin(a) * l]; line([0, Ht - 1, 0], e, .32, .5); const q = rr(1.9, 2.5); blob(e[0], e[1] + .6, e[2], q, q * .85, q, .5 + i * .08); }
      blob(0, Ht + 2.6, 0, 2.9, 2.5, 2.9, .62);
    } else if (type === 'cherry') {
      const lean = [rr(-1, 1), rr(-1, 1)], ky = 3; line([0, 1, 0], [lean[0], ky, lean[1]], 0, .22); for (const [a, c] of N4) if (R() < .5) wood(a, 1, c, .08);
      const a0 = R() * 7, n = ri(4, 5); for (let i = 0; i < n; i++) { const a = a0 + i * 6.283 / n + rr(-.25, .25), l = rr(3, 4.3), e = [lean[0] + Math.cos(a) * l, ky + rr(2.6, 4.2), lean[1] + Math.sin(a) * l], m = [lerp(lean[0], e[0], .55), lerp(ky, e[1], .4), lerp(lean[1], e[2], .55)]; line([lean[0], ky, lean[1]], m, .22, .36); line(m, e, .36, .5); const q = rr(2.3, 3); blob(e[0], e[1] + .7, e[2], q, q * .62, q, .5 + i * .06); if (R() < .8) { const x = Math.round(e[0] + Math.cos(a) * 1.6), z = Math.round(e[2] + Math.sin(a) * 1.6), y = Math.round(e[1]); for (let k = 0; k < 2; k++) leaf.set(`${x},${y - k},${z}`, { X: x, Y: y - k, Z: z, t: .85 + k * .05 }); } }
      blob(lean[0], ky + 5.6, lean[1], 3.1, 1.9, 3.1, .66);
    } else if (type === 'birch') {
      const Ht = ri(7, 8), w1 = hex('#efe7dc'), w2 = hex('#dcd3c9'), dk = hex('#5d5257'); for (let y = 1; y <= Ht; y++) wood(0, y, 0, y / Ht * .45, y % 2 === 0 && y < 5 ? dk : y % 3 ? w1 : w2);
      for (const [a, c] of N4) for (let y = 4; y <= 5; y++) if (y === 5 || hash3(a + cx, y, c + cz, sd) > .45) leaf.set(`${a},${y},${c}`, { X: a, Y: y, Z: c, t: .6 + (5 - y) * .1 }); // a skirt of leaves wraps the trunk
      for (const [a, c] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) leaf.set(`${a},5,${c}`, { X: a, Y: 5, Z: c, t: .62 });
      blob(0, Ht + .2, 0, 2.1, 3.5, 2.1, .5); const a = R() * 7; blob(Math.cos(a) * 1.4, Ht - 1, Math.sin(a) * 1.4, 1.7, 1.7, 1.7, .55); blob(-Math.cos(a) * 1.3, Ht - 2.4, -Math.sin(a) * 1.3, 1.6, 1.4, 1.6, .5);
    } else if (type === 'pine') {
      const Ht = ri(10, 12), base = rr(3.7, 4.4); for (let y = 1; y <= Ht - 2; y++) wood(0, y, 0, y / Ht * .45);
      for (let y = 3; y <= Ht; y++) { const k = (y - 3) / (Ht - 3), saw = (y - 3) % 3, q = Math.max(y === Ht ? 0 : .9, base * (1 - k * .86) * (1 - saw * .27)); for (let x = -5; x <= 5; x++) for (let z = -5; z <= 5; z++) { const d = Math.hypot(x, z); if (d <= q + .12 + (hash3(x + cx, y, z + cz, sd) - .5) * .3) leaf.set(`${x},${y},${z}`, { X: x, Y: y, Z: z, t: .35 + k * .5 + d * .04 }); } }
      leaf.set(`0,${Ht + 1},0`, { X: 0, Y: Ht + 1, Z: 0, t: .95 });
    } else { // palm
      const Ht = ri(7, 9), a = R() * 7, l = rr(2, 3.4), pts = []; for (let y = 1; y <= Ht; y++) { const s = (y / Ht) ** 1.7; const x = Math.round(Math.cos(a) * l * s), z = Math.round(Math.sin(a) * l * s); pts.push([x, y, z]); wood(x, y, z, y / Ht * .5, y % 2 ? ramp(P.wood, .9) : ramp(P.wood, .1)); }
      const [tx, ty, tz] = pts[pts.length - 1], n = 7, a0 = R(); leaf.set(`${tx},${ty + 1},${tz}`, { X: tx, Y: ty + 1, Z: tz, t: .52 });
      for (let i = 0; i < n; i++) { const g = a0 + i * 6.283 / n, len = 5 + (i % 2), dy = [1, 1, 1, 0, -1, -2, -3]; for (let k = 1; k <= len; k++) { const X = Math.round(tx + Math.cos(g) * k), Z = Math.round(tz + Math.sin(g) * k), Y = ty + dy[k - 1]; leaf.set(`${X},${Y},${Z}`, { X, Y, Z, t: .52 + k * .07 }); if (k > 1 && k < len) { const s = i % 2 ? 1 : -1, X2 = Math.round(tx + Math.cos(g) * k - s * Math.sin(g)), Z2 = Math.round(tz + Math.sin(g) * k + s * Math.cos(g)); if (!leaf.has(`${X2},${Y},${Z2}`)) leaf.set(`${X2},${Y},${Z2}`, { X: X2, Y, Z: Z2, t: .56 + k * .07 }); } } }
      for (const [p, q] of [[1, 0], [0, 1], [-1, -0]]) put({ x: cx + tx + p, y: cy + ty, z: cz + tz + q, style: S.DECOR, ca: hex('#7a4a35'), birth: t0 + 1.1, dis });
    }
    let y0 = 99, y1 = -99; for (const o of leaf.values()) { y0 = Math.min(y0, o.Y); y1 = Math.max(y1, o.Y); }
    for (const o of leaf.values()) {
      const hh = hash3(o.X + cx, o.Y, o.Z + cz, sd), k = clamp((o.Y - y0) / Math.max(1, y1 - y0)), up = !leaf.has(`${o.X},${o.Y + 1},${o.Z}`);
      let c = jit(ramp(L, .08 + .62 * k + (up ? .14 : -.04) + (hh - .5) * .34), hh, 5); if (snowy && up && (type === 'pine' ? (o.Y - 3) % 3 !== 0 ? hh > .3 : hh > .66 : hh > .4)) c = jit(ramp(P.snow, hh), .5, 3);
      const birth = t0 + o.t * D; put({ x: cx + o.X, y: cy + o.Y, z: cz + o.Z, style: S.LEAF, ca: jit(ramp(P.bud, hh), hh), cb: c, birth, swap: Math.min(birth + .55, t0 + D + .15 + k * .35), dis: dis + (1 - k) * .12 + hh * .1, rnd: ph0, sway: Math.max(0, o.Y - 2) ** 2 * .0009 });
    }
  }

  // ---- 7. Small life: tufts, flowers, bushes, stones, lilies, reeds ---------------------------------------
  let nDec = 0;
  for (const [x, z] of cells) {
    const q = hash3(x, 31, z, sd), y = h(x, z), w = wl(x, z);
    if (w > -99) { if (PD[ci(x, z)] && q < .052 && N4.every(([a, c]) => wl(x + a, z + c) > -99) && !P.snow) { const t = T.life + q * 6; put({ x, y: w, z, style: S.DECOR, ca: V.ca[occ[at(x, w, z)] - 1], cb: ramp(P.leaves[P.id === 'sakura' ? 2 : 1], .5), birth: t - 3.2, swap: t - 3.1, dis: disOf(x, z), sway: .5 }, true); if (q < .03) put({ x, y: w + 1, z, style: S.DECOR, ca: hex(P.id === 'sakura' ? '#fbd0da' : P.flowers[2]), birth: t, dis: disOf(x, z), sway: .7 }); } continue; }
    if (blocked[ci(x, z)] || occ[at(x, y + 1, z)]) continue;
    const t = T.trees[1] - .5 + hash3(x, 33, z, sd) * 1.1, inP = past && Math.hypot(x - past.c[0], z - past.c[1]) < past.r + .6, clump = noise3(x * .16, 13, z * .16, sd);
    if (inP) continue; const dis = disOf(x, z);
    if (q < P.flowerDensity * (clump > .52 ? 2.3 : .35)) { put({ x, y: y + 1, z, style: S.DECOR, ca: hex(P.flowers[Math.floor(hash3(x >> 2, 34, z >> 2, sd) * P.flowers.length)]), birth: t, dis, sway: .7 }); nDec++; }
    else if (q > .3 && q < .3 + .05 * smooth(.35, .7, clump) && !P.snow) put({ x, y: y + 1, z, style: S.DECOR, ca: ramp(P.grass, .95), birth: t - 1.5, dis, sway: .9 });
    else if (q > .985) { const open = (a, c) => isLand(x + a, z + c) && h(x + a, z + c) === y && !blocked[ci(x + a, z + c)]; if (open(1, 0) && open(0, 1) && open(-1, 0)) for (const [a, c, u] of [[0, 0, 1], [1, 0, 1], [0, 1, 1], [0, 0, 2], [-1, 0, 1]]) if (isLand(x + a, z + c) && h(x + a, z + c) === y && !blocked[ci(x + a, z + c)]) put({ x: x + a, y: y + u, z: z + c, style: S.DECOR, ca: jit(ramp(P.snow && u === 2 ? P.snow : P.leaves[0], .35 + u * .2 + hash3(x + a, u, z, 1) * .2), .5), birth: t + u * .1, dis }); }
    else if (q > .977) { put({ x, y: y + 1, z, style: S.DECOR, ca: ramp(P.rock, .8), birth: T.grass[1] + q, dis }); if (hash3(x, 1, z, 77) > .5 && isLand(x + 1, z) && h(x + 1, z) === y && !blocked[ci(x + 1, z)]) put({ x: x + 1, y: y + 1, z, style: S.DECOR, ca: ramp(P.rock, .6), birth: T.grass[1] + q, dis }); }
    else if (PD[ci(x, z)] === 0 && N4.some(([a, c]) => within(x + a, z + c) && PD[ci(x + a, z + c)]) && q > .9) { const n = 2 + (q > .94 ? 1 : 0); for (let i = 1; i <= n; i++) put({ x, y: y + i, z, style: S.WOOD, ca: i === n ? hex(P.snow ? '#d8c7a8' : '#a9764a') : ramp(P.leaves[P.id === 'sakura' ? 2 : 0], .6), birth: t + i * .08, dis, rnd: q, sway: i * i * .004 }); }
  }
  yield;

  // ---- 8. Bake: corner occlusion, sky visibility, lamp light. Split shell from core -------------------------
  // lamps
  const lamps = []; if (lantern) lamps.push([...lantern, 11, 1.15]);
  { const used = []; for (const w of windows) { if (used.some((u) => Math.hypot(u[0] - w.x, u[1] - w.y, u[2] - w.z) < 3)) continue; used.push([w.x, w.y, w.z]); if (used.length <= 5) lamps.push([w.x + w.d[0] * 1.2, w.y, w.z + w.d[1] * 1.2, 7.5, .42]); } }
  for (const w of windows) glows.push([w.x + w.d[0] * .8, w.y, w.z + w.d[1] * .8, 2.6, .35]); if (lantern) glows.push([...lantern, 6.5, .8]);
  const isWater = (i) => V.style[i - 1] === S.WATER, shell = [], core = [];
  for (let i = 0; i < V.n; i++) { if (occ[at(V.x[i], V.y[i], V.z[i])] !== i + 1) continue; let ex = 0; const me = V.style[i] === S.WATER; for (const [a, c, d] of N6) { const o = occ[at(V.x[i] + a, V.y[i] + c, V.z[i] + d)]; if (!o || (!me && isWater(o))) { ex = 1; break; } } (ex ? shell : core).push(i); }
  const ao = new Uint32Array(V.n * 2), vis = new Uint8Array(V.n * 6).fill(190);
  const solidA = (x, y, z) => { const o = occ[at(x, y, z)]; return o && V.style[o - 1] !== S.LEAF ? 1 : 0; }, solidL = (x, y, z) => (occ[at(x, y, z)] ? 1 : 0);
  const dirs = Array.from({ length: 11 }, (_, i) => { const u = (i + .5) / 11, a = i * 2.399963; return [Math.sqrt(u) * Math.cos(a), Math.sqrt(1 - u), Math.sqrt(u) * Math.sin(a)]; });
  let cnt = 0;
  for (const i of shell) {
    const x = V.x[i], y = V.y[i], z = V.z[i], solid = V.style[i] === S.LEAF ? solidL : solidA;
    for (let f = 0; f < 6; f++) {
      const ax = f >> 1, s = f & 1 ? -1 : 1, n = [0, 0, 0]; n[ax] = s; if (occ[at(x + n[0], y + n[1], z + n[2])] && !isWater(occ[at(x + n[0], y + n[1], z + n[2])])) continue;
      const U = ax === 0 ? 1 : 0, Vv = ax === 2 ? 1 : 2; let bits = 0;
      for (let c = 0; c < 4; c++) { const du = c & 1 ? 1 : -1, dv = c & 2 ? 1 : -1, p = [x + n[0], y + n[1], z + n[2]], a = [...p], bb = [...p], cc = [...p]; a[U] += du; bb[Vv] += dv; cc[U] += du; cc[Vv] += dv; const s1 = solid(...a), s2 = solid(...bb), s3 = solid(...cc); bits |= (s1 && s2 ? 0 : 3 - s1 - s2 - s3) << (c * 2); }
      ao[i * 2 + (f > 2 ? 1 : 0)] |= bits << ((f % 3) * 8);
      let open = 0, tot = 0;
      for (const d of dirs) { const v = [0, 0, 0]; v[ax] = d[1] * s; v[U] = d[0]; v[Vv] = d[2]; let hit = 0, px = x + n[0] * .55, py = y + n[1] * .55, pz = z + n[2] * .55; for (let k = 1; k <= 11; k++) { const q = k * (k < 6 ? .95 : 1.25); const X = Math.round(px + v[0] * q), Y = Math.round(py + v[1] * q), Z = Math.round(pz + v[2] * q); if (!inGrid(X, Y, Z)) break; const o = occ[at(X, Y, Z)]; if (o && o !== i + 1) { hit = V.style[o - 1] === S.LEAF ? .8 - k * .03 : 1 - k * .045; break; } } open += 1 - hit; tot++; }
      vis[i * 6 + f] = Math.round(255 * open / tot);
    }
    if (y > B.y - 6) { let L = 0; for (const l of lamps) { const dx = l[0] - x, dy = l[1] - y, dz = l[2] - z, d = Math.hypot(dx, dy, dz); if (d > l[3]) continue; if (d < 1.6) { L += l[4]; continue; } let bl = 0; const n = Math.ceil(d * 1.3); for (let k = 1; k < n; k++) { const q = k / n, o = occ[at(Math.round(x + dx * q), Math.round(y + dy * q), Math.round(z + dz * q))]; if (o && o !== i + 1 && !V.emis[o - 1]) { bl = 1; break; } } if (!bl) L += l[4] * (1 - d / l[3]) ** 1.6; } V.lamp[i] = clamp(L); }
    if (++cnt % 900 === 0) yield;
  }
  // interior faces show during growth and collapse, keep their occlusion open
  for (let i = 0; i < V.n; i++) for (let f = 0; f < 6; f++) { const w = i * 2 + (f > 2 ? 1 : 0), sh = (f % 3) * 8, ax = f >> 1, s = f & 1 ? -1 : 1; const X = V.x[i] + (ax === 0 ? s : 0), Y = V.y[i] + (ax === 1 ? s : 0), Z = V.z[i] + (ax === 2 ? s : 0), o = occ[at(X, Y, Z)]; if (o && !isWater(o)) ao[w] |= 0xff << sh; }
  shell.sort((a, c) => V.birth[a] - V.birth[c]); core.sort((a, c) => V.birth[a] - V.birth[c]);
  { const stay = core.splice(0); for (const i of stay) { let m = 0; for (const [a, c, d] of N6) { const o = occ[at(V.x[i] + a, V.y[i] + c, V.z[i] + d)]; if (o) m = Math.max(m, V.birth[o - 1]); }
    if (m > T.rock[1] + .2) { shell.push(i); continue; } // something built later covers it, so it shows for a while
    core.push(i); V.style[i] = S.CORE; V.swap[i] = m + .5; } // swap: when it is fully covered
    shell.sort((a, c) => V.birth[a] - V.birth[c]); }
  yield;

  // ---- 9. Movers ------------------------------------------------------------------------------------------
  const lipL = [...lips.values()], pr2 = { seed, attempt, palette: P, V, occ, ao, vis, shell, core, kind, B, hub: null, sails, chimney: null, springY: h(0, 0) + 1, glows, windows, lantern };
  pr2.lips = lipL.map((l) => ({ x: l.x, y: l.y, z: l.z, t: tw(l.t) })); pr2.tWater = T.water[0];
  if (hub) { const [x, z] = spin(hub[0], hub[2]); pr2.hub = { x: x + B.x, y: hub[1] + B.y, z: z + B.z, rot }; }
  if (chimney) { const [x, z] = spin(chimney[0], chimney[2]); pr2.chimney = [x + B.x, chimney[1] + B.y, z + B.z]; }
  // Sheep. A cell is only used if the whole animal fits there, whichever way it faces. Many random strolls are drawn and the one
  // in which the flock stays spread out on screen, and in view, wins. No room for three means two, or one.
  const fits = (x, z) => { const y = h(x, z); for (let a = -3; a <= 3; a++) for (let c = -3; c <= 3; c++) { const near = Math.min(Math.abs(a), Math.abs(c)), far = Math.max(Math.abs(a), Math.abs(c)); if (far === 3 && near > 1) continue;
    const X = x + a, Z = z + c; if (far < 3 && (!isLand(X, Z) || wl(X, Z) > -99)) return false; if (isLand(X, Z) && h(X, Z) > y) return false; if (near <= 1 && far < 3 && h(X, Z) !== y) return false;
    for (let q = 1; q <= 8; q++) { const o = occ[at(X, y + q, Z)]; if (o && (q > 1 || V.style[o - 1] !== S.DECOR)) return false; } } return true; };
  const room = new Set(), key2 = (x, z) => x + ',' + z; for (const [x, z] of cells) if (fits(x, z)) room.add(key2(x, z));
  if (!room.size && attempt < 8) return fail('meadow');
  pr2.room = [...room].map((k) => k.split(',').map(Number)).map(([x, z]) => [x, h(x, z) + 1, z]);
  let sheep = []; if (room.size) {
    const all = [...room].map((k) => k.split(',').map(Number)), near = past ? all.filter(([x, z]) => Math.hypot(x - past.c[0], z - past.c[1]) < 11) : all, home = near.length > 3 ? near : all;
    const PLAN = ['wggwwgw', 'ggwwgww', 'wwggwgw'], times = [9.8, 10.3, 10.8, 11.3, 11.9], where = (s, t) => { const q = clamp((t - s.t0 - .3) / .78, 0, 6.99), k = Math.floor(q), a = s.path[k], b = s.path[k + 1], f = smooth(0, .62, q - k); return [lerp(a[0], b[0], f), a[1], lerp(a[2], b[2], f)]; };
    const seen = (p, t) => { const d = camDir(t); let c = 0; for (const up of [1, 3]) { let hit = 0; for (let k = 4; k < 40 && !hit; k++) { const X = Math.round(p[0] + d[0] * k), Y = Math.round(p[1] + up + k * .3), Z = Math.round(p[2] + d[1] * k); if (!inGrid(X, Y, Z)) break; if (occ[at(X, Y, Z)]) hit = 1; } c += 1 - hit; } return c / 2; };
    for (let n = 3; n >= 1; n--) { let best = null, bs = -1e9;
      for (let tr = 0; tr < (n === 1 ? 40 : 160); tr++) { const fl = []; let ok = true;
        for (let s = 0; s < n && ok; s++) { ok = false; for (let i = 0; i < 12 && !ok; i++) { const c = pick(home); if (fl.every((o) => Math.hypot(c[0] - o.path[0][0], c[1] - o.path[0][2]) >= 6.5)) { fl.push({ path: [[c[0], h(...c) + 1, c[1]]], yaw: [0, 1, 2, 3].map((q) => [Math.sin(q * Math.PI / 2) * front[0] + Math.cos(q * Math.PI / 2) * front[1] + R() * .5, q]).sort((p, q) => q[0] - p[0])[0][1], t0: T.life + .1 + s * .24 }); ok = true; } } } if (!ok) continue;
        let steps = 0; for (let k = 1; k <= 7; k++) fl.forEach((s, j) => { const c = s.path[k - 1]; let nx = null; if (PLAN[j][k - 1] === 'w') for (let i = 0; i < 9 && !nx; i++) { const last = k > 1 && i < 4 ? [Math.sign(c[0] - s.path[k - 2][0]), Math.sign(c[2] - s.path[k - 2][2])] : null, d = last && (last[0] || last[1]) ? last : N4[Math.floor(R() * 4)], X = c[0] + d[0] * 2, Z = c[2] + d[1] * 2; if (!room.has(key2(X, Z)) || !room.has(key2(c[0] + d[0], c[2] + d[1])) || h(X, Z) + 1 !== c[1] || h(c[0] + d[0], c[2] + d[1]) + 1 !== c[1]) continue;
          if (fl.some((o) => o !== s && [k - 1, k, k + 1].some((q) => o.path[q] && Math.hypot(o.path[q][0] - X, o.path[q][2] - Z) < 6.5))) continue; nx = [X, c[1], Z]; steps++; } s.path.push(nx || c); });
        if (fl.some((s, j) => fl.some((o, i) => i < j && s.path.some((p, k) => [k - 1, k, k + 1].some((q) => o.path[q] && Math.hypot(o.path[q][0] - p[0], o.path[q][2] - p[2]) < 6.4))))) continue;
        let gap = 9, vis = 0, face = 0; for (const t of times) { const d = camDir(t), ps = fl.map((s) => where(s, t));
          for (const s of fl) { let f = [Math.sin(s.yaw * Math.PI / 2), Math.cos(s.yaw * Math.PI / 2)]; const k = Math.floor(clamp((t - s.t0 - .3) / .78, -1, 6)); for (let q = 0; q <= k; q++) { const u = s.path[q], v = s.path[q + 1]; if (u[0] !== v[0] || u[2] !== v[2]) f = [Math.sign(v[0] - u[0]), Math.sign(v[2] - u[2])]; } face += Math.min(.5, f[0] * d[0] + f[1] * d[1]); } // faces, not tails
          ps.forEach((p, i) => { vis += seen(p, t); for (let j = 0; j < i; j++) gap = Math.min(gap, Math.abs((p[0] - ps[j][0]) * d[1] - (p[2] - ps[j][2]) * d[0])); }); }
        vis /= times.length * n; face /= times.length * n; const v = gap * 1.2 + vis * 9 + face * 9 + Math.min(steps, n * 3) * .8 + fl.reduce((q, s) => q + s.path[0][0] * front[0] + s.path[0][2] * front[1], 0) / n * .12; if (v > bs) { bs = v; best = { fl, gap, vis, face }; } }
      if (best && (n === 1 || (best.gap >= 4.6 && best.vis >= .7))) { sheep = best.fl; pr2.flock = { n, gap: best.gap, vis: best.vis, face: best.face }; break; } } }
  pr2.sheep = sheep; pr2.treeSpots = spots; pr2.treeY = spots.map(([x, z]) => h(x, z)); pr2.treeKinds = kinds; pr2.pasture = past; pr2.minY = minY; pr2.cells = cells.length; pr2.waterCells = order.length; pr2.name = P.name;
  pr2.crown = crown; pr2.knoll = [KN.x, KN.h, KN.z, KN.r]; pr2.blastTop = h(0, 0); pr2.pond = [pc[0], pondLev, pc[1], pr]; pr2.waterDir = waterDir; pr2.buildDir = buildDir; pr2.R0 = R0; pr2.reach = Math.max(...cells.map(([x, z]) => Math.hypot(x, z)), ...lipL.map((l) => Math.hypot(l.x, l.z) + 2));
  let hi = 0; for (let i = 0; i < V.n; i++) hi = Math.max(hi, V.y[i]); pr2.maxY = hi;
  return pr2;
}
export const GRID = { NX, NY, NZ, OX, OY, OZ, at };
