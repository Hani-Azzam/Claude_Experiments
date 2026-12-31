// Packs a generated island into typed arrays, adds the moving cubes, and evaluates everything that is a function of time.
import { S, T, SEED_Y, generate, generateNow, orbit } from './generate.js';
export { orbit };
import { LIGHT } from './palettes.js';
import { mulberry, hash3, clamp, smooth, lerp } from './rng.js';
const hex = (h) => parseInt(h.slice(1), 16);

export class Pack { // growing instance buffer
  constructor(cap) { this.n = 0; this.cap = cap; this.A = new Float32Array(cap * 4); this.B = new Float32Array(cap * 4); this.C = new Uint8Array(cap * 4); this.D = new Uint8Array(cap * 4); this.E = new Uint32Array(cap * 2); this.F = new Uint8Array(cap * 4); this.G = new Uint8Array(cap * 4); }
  push(x, y, z, birth, swap, dis, style, rnd, ca, cb, emis = 0, lamp = 0, ao0 = 0xffffffff, ao1 = 0xffffffff, vis = null, obj = 0, extra = 0) {
    if (this.n >= this.cap) return; const i = this.n++, j = i * 4;
    this.A.set([x, y, z, birth], j); this.B.set([swap, dis, style, rnd], j); this.C.set([ca >> 16, (ca >> 8) & 255, ca & 255, emis * 255], j); this.D.set([cb >> 16, (cb >> 8) & 255, cb & 255, lamp * 255], j);
    this.E[i * 2] = ao0; this.E[i * 2 + 1] = ao1; if (vis) { this.F.set(vis.subarray(0, 4), j); this.G.set([vis[4], vis[5], obj, extra], j); } else { this.F.set([225, 225, 255, 190], j); this.G.set([225, 225, obj, extra], j); }
  }
}
export function bakeObject(vox, all) { // same corner occlusion as the island, for a small loose model
  const m = new Set(vox.map((v) => v[0] + ',' + v[1] + ',' + v[2])), has = (x, y, z) => (m.has(x + ',' + y + ',' + z) ? 1 : 0), out = [];
  for (const v of vox) { const [x, y, z] = v, e = [0, 0]; let open = 0; const vis = new Uint8Array(6).fill(230);
    for (let f = 0; f < 6; f++) { const ax = f >> 1, s = f & 1 ? -1 : 1, n = [0, 0, 0]; n[ax] = s; if (has(x + n[0], y + n[1], z + n[2])) { e[f > 2 ? 1 : 0] |= 0xff << ((f % 3) * 8); continue; } open = 1; const U = ax === 0 ? 1 : 0, W = ax === 2 ? 1 : 2; let bits = 0; for (let c = 0; c < 4; c++) { const du = c & 1 ? 1 : -1, dv = c & 2 ? 1 : -1, p = [x + n[0], y + n[1], z + n[2]], a = [...p], b = [...p], d = [...p]; a[U] += du; b[W] += dv; d[U] += du; d[W] += dv; const A = has(...a), B = has(...b); bits |= (A && B ? 0 : 3 - A - B - has(...d)) << (c * 2); } e[f > 2 ? 1 : 0] |= bits << ((f % 3) * 8); }
    if (open || all) out.push([v, e[0] >>> 0, e[1] >>> 0, vis]); }
  return out;
}
const N_BIRDS = 3;
export const OB = { seed: 1, sails: 2, sheep: 3, birds: 6, clouds: 11 };

export const CHUNKS = 5;
export function packWorld(R) {
  const V = R.V, P = R.palette, mk = (ids) => { const p = new Pack(ids.length); for (const i of ids) p.push(V.x[i], V.y[i], V.z[i], V.birth[i], V.swap[i], V.dis[i], V.style[i] + V.sway[i], V.rnd[i], V.ca[i], V.cb[i], V.emis[i], V.lamp[i], R.ao[i * 2], R.ao[i * 2 + 1], R.vis.subarray(i * 6, i * 6 + 6)); return p; };
  // The core is only seen while the island grows or falls apart. It is cut into chunks by age so that only the growing rim
  // is drawn, and in each chunk the cubes that stay for the collapse come first (55 percent, the gaps never show).
  const size = Math.ceil(R.core.length / CHUNKS), keep = (i) => ((Math.imul(i, 2654435761) >>> 0) / 4294967296 < .55 ? 0 : 1), chunks = [], order = [];
  for (let k = 0; k < CHUNKS; k++) { const c = R.core.slice(k * size, (k + 1) * size), a = c.filter((i) => !keep(i)), b = c.filter(keep); order.push(...a, ...b); let t0 = 99, t1 = 0; for (const i of c) { t0 = Math.min(t0, V.birth[i]); t1 = Math.max(t1, V.swap[i]); } chunks.push({ n: c.length, stay: a.length, t0, t1 }); }
  const shell = mk(R.shell), core = mk(order), dyn = new Pack(5200), rnd = mulberry(R.seed * 77 + 5), rr = (a, b) => a + (b - a) * rnd();
  const obj = (vox, id, birth, dis, style = S.OBJ) => { for (const [v, e0, e1, vis] of bakeObject(vox)) dyn.push(v[0] - (v[5] ?? 0), v[1], v[2], birth, 999, dis + rnd() * .12, style + (v[4] || 0), rnd(), v[3], v[3], v[6] || 0, 0, e0, e1, vis, id); };
  { const v = []; for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) for (let z = -1; z <= 1; z++) { const q = Math.abs(x) + Math.abs(y) + Math.abs(z); v.push([x, y, z, hex(q === 3 ? '#c98a4b' : q === 2 ? '#e0a45c' : '#f6cf86')]); }
    v.push([0, 2, 0, hex('#6fae4e')], [0, 3, 0, hex('#83c257')], [1, 4, 0, hex('#a3d76c')], [2, 4, 0, hex('#8fcf62')], [-1, 3, 0, hex('#a3d76c')], [-1, 4, 0, hex('#bfe48a')]); obj(v, OB.seed, -1, 99); }
  if (R.hub) { const b = bakeObject(R.sails.map((s) => [s[0], s[1], s[2], s[3]])); for (const [v, e0, e1, vis] of b) dyn.push(v[0], v[1], v[2], T.build[1] - .25 + Math.hypot(v[0], v[1]) * .07, 999, .3 + rnd() * .2, S.OBJ, rnd(), v[3], v[3], 0, 0, e0, e1, vis, OB.sails); }
  const w0 = hex(P.wool[0]), w1 = hex(P.wool[1]), fc = hex(P.face);
  R.sheep.forEach((s, i) => { const v = []; for (let z = -2; z <= 1; z++) for (let x = -1; x <= 1; x++) for (let y = 1; y <= 3; y++) { if ((y === 3 || y === 1) && Math.abs(x) === 1 && (z === -2 || z === 1)) continue; v.push([x, y, z, (x + y + z) & 1 ? w0 : w1]); }
    for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) v.push([x, 0, z, fc]); for (let x = -1; x <= 1; x++) for (let y = 3; y <= 4; y++) if (y === 3 || x === 0 || true) v.push([x, y, 2, x === 0 ? fc : y === 4 ? (Math.abs(x) === 1 ? w1 : fc) : fc, .25]); v.push([0, 3, 3, fc, .25], [0, 4, 3, fc, .25], [0, 5, 2, w1, .25]); obj(v, OB.sheep + i, s.t0, .45); });
  // Three gulls: long body, dark eye, small beak, wings two deep and three long with dark tips. Style .5 flaps, .75 is a half size cube.
  const [bA, bW, bT] = ({ winter: ['#e0676a', '#c94f57', '#5b2f45'], lagoon: ['#ff8f7a', '#f0705f', '#8c3a4e'] }[P.id] || ['#ffffff', '#aebfd8', '#46506e']).map(hex), bill = hex('#f0a043'), eye = hex('#2b2b3d');
  for (let i = 0; i < N_BIRDS; i++) { const v = [[0, 0, -1, bA], [0, 0, 0, bA], [0, 0, 1, bA], [0, 1, 2, bA], [0, 0, 2, bA], [0, 0, -2, bW], [0, 0, -3, bT], [.36, 1.14, 2.12, eye, .75], [-.36, 1.14, 2.12, eye, .75], [0, .86, 2.7, bill, .75], [0, .86, 3.06, bill, .75]];
    for (const q of [-1, 1]) v.push([q, 0, 0, bW, .5], [q, 0, 1, bA, .5], [q * 2, 0, 0, bW, .5], [q * 2, 0, 1, bA, .5], [q * 3, 0, 0, bT, .5], [q * 3, 0, -1, bT, .5]); obj(v, OB.birds + i, T.life, .1); }
  R.clouds = []; const cr = mulberry(4242); // the sky keeps the same clouds from one island to the next
  for (let i = 0; i < 6; i++) { const v = [], n = 4 + (i % 3), m = new Map(); for (let k = 0; k < n; k++) { const cx = (k - (n - 1) / 2) * 3.3, q = (k % 2 ? 3.1 : 2.1) + cr() * 1.1 - Math.abs(k - (n - 1) / 2) * .35, cz = (k % 2 ? -1 : 1) * cr() * 2.2; for (let x = -6; x <= 6; x++) for (let y = 0; y <= 5; y++) for (let z = -5; z <= 5; z++) if (Math.hypot(x / 1.12, y - .4, z) < q) m.set([Math.round(cx) + x, y, Math.round(cz) + z].join(), 1); }
    for (const k of m.keys()) { const [x, y, z] = k.split(',').map(Number); v.push([x, y, z, hex(P.cloud[y > 0 ? 0 : 1])]); } obj(v, OB.clouds + i, -1, 99); R.clouds.push({ a: i * 1.0472 + cr() * .5, r: 47 + cr() * 15, y: -19 + cr() * 15 + (i % 3 === 0 ? 4 : 0), s: .8 + cr() * .3, p: cr() * 7 }); }
  const foam = hex(P.foam), wL = hex(P.water[2]);
  for (const l of R.lips) { const out = Math.atan2(l.z, l.x); for (let k = 0; k < 25; k++) dyn.push(l.x, l.y - .1, l.z, l.t, out, 99, S.FALL, (k + rnd() * .6) / 25, k % 3 ? wL : hex(P.water[1]), foam); }
  for (let k = 0; k < 9; k++) dyn.push(0, R.springY - .6, 0, R.tWater, 999, 99, S.BUBBLE, k / 9, wL, foam);
  for (let k = 0; k < 18; k++) dyn.push(0, R.springY - .9, 0, T.land, (k + rnd() * .7) / 18 * 6.283, 99, S.DUST, rnd(), hex(P.soil[k % 3]), hex(P.soil[2]));
  if (R.chimney) for (let k = 0; k < 7; k++) dyn.push(...R.chimney, T.build[1], 999, 99, S.SMOKE, k / 7, hex(P.smoke), hex(P.smoke));
  const start = P.id === 'winter' ? 2.6 : T.trees[1] - .9;
  for (let k = 0; k < P.driftN; k++) { const a = rnd() * 7, q = Math.sqrt(rnd()) * 29, fall = 24, per = P.driftFall < .4 ? 9 : 6.2 / P.driftFall, near = P.driftFall > .9 && R.treeSpots.length ? R.treeSpots[k % R.treeSpots.length] : null; dyn.push(near ? near[0] + rr(-4, 4) - 1 : Math.cos(a) * q - 3, near ? rr(13, 17) : rr(15, 26), near ? near[1] + rr(-4, 4) : Math.sin(a) * q - 1, start, per, 99, S.DRIFT, rnd(), hex(P.drift[k % P.drift.length]), hex(P.drift[k % P.drift.length]), P.driftFall < .4 ? .3 : 0, 0, 0xffffffff, 0xffffffff, null, 0, P.driftFall < .4 ? 7 : fall); }
  const halo = []; for (const g of R.glows) halo.push([g[0], g[1], g[2], T.build[1], g[3], g[4], 0, rnd()]);
  const nf = P.id === 'winter' ? 12 : 26; for (let k = 0; k < nf; k++) { const c = R.V, s = k % 2 ? R.treeSpots[(k >> 1) % R.treeSpots.length] : [R.pond[0] + rr(-7, 7), R.pond[2] + rr(-7, 7)], x = s[0] + rr(-4, 4), z = s[1] + rr(-4, 4), y = R.pond[1] + rr(3, 9), id = rnd(); dyn.push(x, y, z, 0, 999, .2 + rnd() * .5, S.FLY, id, 0xffdc6b, 0xffdc6b, 1); halo.push([x, y, z, 0, 1.6, .38, 1, id]); }
  halo.push([0, 0, 0, 0, 8.5, .34, 2, 0]);
  return { shell, core, chunks, dyn, halo };
}

// ---- time ------------------------------------------------------------------------------------------------
const lin3 = (h) => { const c = hex(h); return [c >> 16, (c >> 8) & 255, c & 255].map((v) => (v / 255) ** 2.2); }, srgb3 = (h) => { const c = hex(h); return [c >> 16, (c >> 8) & 255, c & 255].map((v) => v / 255); };
const mix3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const KEYS = [[0, 'dawn'], [1.2, 'dawn'], [4.2, 'day'], [8.6, 'day'], [10.3, 'gold'], [10.9, 'gold'], [11.5, 'dusk'], [12.05, 'night'], [13.6, 'night'], [14.6, 'pre'], [15.6, 'dawn'], [16, 'dawn']];
export function lightAt(t, P) {
  let i = 0; while (i < KEYS.length - 2 && t > KEYS[i + 1][0]) i++; const [ta, a] = KEYS[i], [tb, b] = KEYS[i + 1], k = smooth(0, 1, clamp((t - ta) / (tb - ta))), A = LIGHT[a], B = LIGHT[b];
  const sky = (n) => (n === 'day' ? P.day : n === 'dawn' ? P.dawn : LIGHT[n].sky), m = (f, g) => mix3(lin3(A[f]).map((v) => v * A[g]), lin3(B[f]).map((v) => v * B[g]), k);
  // sun: rises, crosses, sinks. moon takes over at 11.7, sun returns at 14.15. Angles are relative to the waterfall.
  let az, el, dim = 1;
  if (t >= 11.7 && t < 14.15) { const q = (t - 11.7) / 2.45; az = -3.1 - q * .12; el = .78; dim = smooth(11.7, 12.15, t) * (1 - smooth(13.75, 14.15, t)); }
  else if (t >= 14.15) { const q = (t - 14.15) / 1.85; az = lerp(2.22, 2.008, q); el = lerp(.41, .452, q); dim = smooth(14.15, 14.75, t); }
  else { const q = clamp(t / 11.7); az = lerp(2.008, -.95, Math.pow(q, .9)); el = lerp(.452, .19, smooth(.45, 1, q)) + .34 * Math.sin(Math.PI * clamp(q * 1.02)) ** 1.1; dim = 1 - smooth(11.35, 11.7, t); }
  const night = smooth(11.2, 12.0, t) * (1 - smooth(13.7, 15.0, t));
  return { sun: m('sun', 'sunI').map((v) => v * dim), amb: m('amb', 'ambI'), gnd: m('gnd', 'gndI'), top: mix3(srgb3(sky(a)[0]), srgb3(sky(b)[0]), k), bot: mix3(srgb3(sky(a)[1]), srgb3(sky(b)[1]), k), az, el, night };
}
export function mixLight(a, b, k) { const o = {}; for (const q in a) o[q] = Array.isArray(a[q]) ? mix3(a[q], b[q], k) : lerp(a[q], b[q], k); return o; }

// how far the camera pulls back, where it looks, how steep. Slow, wide moves only.
const track = (keys, t) => { let i = 0; while (i < keys.length - 2 && t > keys[i + 1][0]) i++; return lerp(keys[i][1], keys[i + 1][1], smooth(keys[i][0], keys[i + 1][0], t)); };
export const camDist = (t) => track([[0, .66], [.7, .62], [3.3, 1.0], [5, .96], [6.4, 1.0], [8.4, .96], [9.6, .92], [11.4, .94], [13.6, .92], [14.6, 1.04], [16, .66]], t);
export const camFit = (t, R) => lerp(1, clamp(R.reach / 28, .98, 1.14), smooth(1, 3.2, t) * (1 - smooth(13.8, 15.6, t))); // wide islands need more room
export const camY = (t) => track([[0, 10], [.8, 5.5], [3.2, -4], [6, -4.5], [9, 1], [11.5, -.6], [13.6, -.6], [14.6, 8], [16, 10]], t);
export const camEl = (t) => track([[0, .24], [3, .36], [5, .46], [8, .4], [11.2, .27], [13, .36], [14.9, .62], [16, .24]], t);

const LAND = 1.5; // half the seed's height: it is squashed towards the ground, not towards its middle
export const thud = (t) => { const s = t - T.land; return s > 0 && s < 1.4 ? 1.25 * Math.exp(-s * 5.5) * Math.sin(s * 11) : 0; }; // the clod gives way under the hit
export function seedPose(t, tD, R) { // returns [y, scale, squash, spin, glow]
  const floor = R.springY - 1 + .5, up = 1 - smooth(T.water[0] - .25, T.water[0] + .1, t); let y, s = 1, sq = 1, sp = .41, gl = 1;
  const hov = .34, a = t - T.land;
  if (t < hov) { const q = Math.sin(t / hov * Math.PI); y = SEED_Y + q * 1.3; sq = 1 + .1 * q; sp = t * 1.2; }
  else if (a < 0) { const q = (t - hov) / (T.land - hov); sq = 1 + .28 * q; y = lerp(SEED_Y, floor + LAND * sq, q * q); gl = 1 - q * .4; }
  else { sq = (1 - .5 * Math.exp(-a * 7) * Math.cos(a * 20)) * (1 + (1 - up) * .3); s = up; y = floor + LAND * sq * s - thud(t); gl = .6 * (1 - smooth(0, .7, a)); }
  if (tD > 0) { // the next seed forms in the middle of the swirl. One that is still planted lifts off again
    const k = clamp((tD - .75) / 1.5), s1 = smooth(0, 1, k) * (1 + .1 * Math.sin(tD * 14) * k * (1 - k) * 4), l = smooth(0, 1.2, tD), had = s > .01;
    return [had ? lerp(y, SEED_Y, l) : SEED_Y, had ? lerp(s, 1, l) : s1, had ? lerp(sq, 1, l) : 1, had ? lerp(sp, tD * 1.2 - 2.94, l) : tD * 1.2 - 2.94, Math.max(gl * (1 - l), smooth(.2, 1, k))]; }
  return [y, s, sq, sp, gl];
}
export function objects(R, t, w, tD, wc, phi, A, B, az = 0) { // uniforms for everything that moves as one piece
  A.fill(0); B.fill(0); for (let i = 0; i < 17; i++) B[i * 4 + 2] = 1;
  const set = (i, x, y, z, s, yaw = 0, roll = 0, sq = 1, fl = 0) => { A[i * 4] = x; A[i * 4 + 1] = y; A[i * 4 + 2] = z; A[i * 4 + 3] = s; B[i * 4] = yaw; B[i * 4 + 1] = roll; B[i * 4 + 2] = sq; B[i * 4 + 3] = fl; };
  const [sy, ss, sq, sp] = seedPose(t, tD, R); if (ss > .01) set(OB.seed, 0, sy, 0, ss, sp + Math.PI / 2 - phi, 0, sq);
  if (R.hub) { const q = Math.max(0, w - T.build[1] - .2), ang = q < 1.5 ? q * q * .4 : .9 + (q - 1.5) * 1.2; set(OB.sails, R.hub.x, R.hub.y, R.hub.z, 1, R.hub.rot * Math.PI / 2, ang); }
  R.sheep.forEach((s, i) => { if (t < s.t0) return; const k0 = clamp((t - s.t0) / .4), pop = 1 + 2.4 * (k0 - 1) ** 3 + 1.4 * (k0 - 1) ** 2, step = .78, n = s.path.length - 1; let q = Math.max(0, (w - s.t0 - .3 - i * .25) / step); q %= n * 2; let k = Math.floor(q), f = q - k; const back = k >= n; if (back) { k = 2 * n - 1 - k; } const a = back ? s.path[k + 1] : s.path[k], b = back ? s.path[k] : s.path[k + 1], moving = a !== b && (a[0] !== b[0] || a[2] !== b[2]);
    // face the last direction walked, turning during the first part of a hop
    const face = (j) => { for (let c = 0; c < 2 * n && j >= 0; j--, c++) { const jj = j % (2 * n), bk = jj >= n, u = bk ? 2 * n - 1 - jj : jj, p = bk ? s.path[u + 1] : s.path[u], r = bk ? s.path[u] : s.path[u + 1]; if (p[0] !== r[0] || p[2] !== r[2]) return Math.atan2(r[0] - p[0], r[2] - p[2]); } return s.yaw * Math.PI / 2; };
    const qa = Math.max(0, (w - s.t0 - .3 - i * .25) / step), j = Math.floor(qa), y1 = face(j), y0 = face(j - 1), dy = Math.atan2(Math.sin(y1 - y0), Math.cos(y1 - y0)), yaw = y0 + dy * smooth(0, .3, f);
    const still = (j) => { if (j < 0) return false; const jj = j % (2 * n), u = jj >= n ? 2 * n - 1 - jj : jj, p = s.path[u], r = s.path[u + 1]; return p[0] === r[0] && p[2] === r[2]; };
    const m = clamp(f / .62), g = moving ? smooth(0, 1, m) : 0, hop = moving ? Math.sin(m * Math.PI) * 1.7 : 0, land = moving && f > .62 ? Math.exp(-(f - .62) * 14) * .22 : 0;
    const down = !moving && qa > 0 ? (still(j - 1) ? 1 : smooth(.05, .3, f)) * (still(j + 1) ? 1 : 1 - smooth(.72, .95, f)) : 0, dip = down * (1 + .1 * Math.sin(w * 15)); // head down in the grass, chewing
    set(OB.sheep + i, lerp(a[0], b[0], g), a[1] + hop + (1 - k0) * 2, lerp(a[2], b[2], g), .92 * pop, yaw, 0, 1 - land + hop * .05, dip); });
  if (t > T.life - .3) for (let i = 0; i < N_BIRDS; i++) { const lead = Math.max(0, w - T.life + .3), off = [[0, 0], [-7.5, 4], [-13.5, 1]][i], a = -lead * .46 + phi - .1, r = 21 + off[1] + 26 * Math.exp(-lead * 1.6), aa = a - off[0] / 19, beat = clamp(Math.sin(w * 1.3 + i * 1.9) * 2 + .9, .12, 1); // flap, then glide
    set(OB.birds + i, Math.cos(aa) * r, 22.5 + Math.sin(w * 1.1 + i * 2) * 1 + [0, 3.2, -.6][i] + 5 * smooth(2.2, 4.2, lead), Math.sin(aa) * r, .8 * smooth(0, .5, lead), Math.atan2(Math.sin(aa), -Math.cos(aa)), -.36, 1, .3 + Math.sin(w * 8.5 + i * 1.3) * .95 * beat); }
  R.clouds.forEach((c, i) => { const a = c.a + phi + Math.sin(wc / 16 * Math.PI * 2 + c.p) * .1; const near = Math.max(0, Math.cos(a - phi - az)); // clouds sink out of the way when they pass in front
    set(OB.clouds + i, Math.cos(a) * c.r, c.y - near * near * 17 + Math.sin(wc / 8 * Math.PI * 2 + c.p) * .5, Math.sin(a) * c.r, c.s, Math.PI / 2 - a); });
}

// What the renderer needs once the arrays are packed.
const slim = (R) => { const { seed, palette, kind, hub, sheep, clouds, springY, waterDir, reach } = R; return { seed, palette, kind, hub, sheep, clouds, springY, waterDir, reach }; };
export const makeWorld = (seed) => { const r = generateNow(seed), pack = packWorld(r); return { R: slim(r), pack }; };
export function* makeWorldSliced(seed) { const r = yield* generate(seed); yield; const pack = packWorld(r); return { R: slim(r), pack }; }
