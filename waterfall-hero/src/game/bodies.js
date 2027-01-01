/* The stuff the world is made of: bodies (boxes and balls), ropes and bridges, water. No drawing, no sound, no knowledge of the hero or the catalogue.
   Deterministic, 120 steps a second; the whole state is plain data (P), so it can be saved and restored like the rest of the simulation.
   Units: pixels, seconds, radians (positive = clockwise on the screen), weight = square pixels x density (water = 1).
   x0 y0 x1 y1 of a body are its surrounding box. mode: 1 free, 2 fixed (rooted, hanging from rock), 3 in the hero's hands. zz: asleep. */
const MATERIALS = {
  /*          density  bounce  friction  hard: how much it hurts others   burns: seconds until burnt, 0 = never   catches: seconds in a flame until alight */
  stone:   { den: 2.4, bounce: .12, fric: .75, hard: 1,   burns: 0,  catches: 0,   sound: 'stone' },
  soil:    { den: 1.8, bounce: 0,   fric: .9,  hard: .5,  burns: 0,  catches: 0,   sound: 'moss' },
  wood:    { den: .5,  bounce: .18, fric: .65, hard: .7,  burns: 8,  catches: .7,  sound: 'wood' },
  leaf:    { den: .3,  bounce: .3,  fric: .6,  hard: .2,  burns: 2,  catches: .12, sound: 'leaf' },
  rope:    { den: .4,  bounce: 0,   fric: .6,  hard: .1,  burns: 2,  catches: .25, sound: 'rope' },
  crystal: { den: 1.5, bounce: .3,  fric: .4,  hard: .9,  burns: 0,  catches: 0,   sound: 'crystal' },
  clay:    { den: 1.1, bounce: .2,  fric: .5,  hard: .5,  burns: 0,  catches: 0,   sound: 'clay' },
  metal:   { den: 1.9, bounce: .25, fric: .5,  hard: 1,   burns: 0,  catches: 0,   sound: 'metal' }
};
const BODY_G = 1100, MAX_V = 620, MAX_BODIES = 240, MAX_ROPES = 48, SLOP = .3, ITER = 10;
const PI2 = Math.PI * 2;
/* own sine and cosine: only + and *, so every browser gets the same digits */
function sinD(a) { a -= PI2 * Math.round(a / PI2); if (a > Math.PI / 2) a = Math.PI - a; else if (a < -Math.PI / 2) a = -Math.PI - a; const q = a * a; return a * (1 - q / 6 * (1 - q / 20 * (1 - q / 42 * (1 - q / 72 * (1 - q / 110 * (1 - q / 156)))))); }
const cosD = a => sinD(a + Math.PI / 2);

/* signed distance to the rock in pixels: > 0 in the open, < 0 inside. Felzenszwalb's two passes over both halves. */
function distanceMap(GRID, W, H) {
  const far = 1e6, N = Math.max(W, H), f = new Float64Array(N), v = new Int32Array(N), z = new Float64Array(N + 1), d = new Float64Array(N), out = new Float32Array(W * H);
  const line = n => { let k = 0; v[0] = 0; z[0] = -1e20; z[1] = 1e20; for (let q = 1; q < n; q++) { let s; do { const p = v[k]; s = ((f[q] + q * q) - (f[p] + p * p)) / (2 * q - 2 * p); } while (s <= z[k] && --k > -1); k++; v[k] = q; z[k] = s; z[k + 1] = 1e20; } k = 0; for (let q = 0; q < n; q++) { while (z[k + 1] < q) k++; const t = q - v[k]; d[q] = t * t + f[v[k]]; } };
  for (const side of [1, 0]) {
    const a = new Float64Array(W * H); for (let i = 0; i < a.length; i++) a[i] = (GRID[i] === 1) === (side === 1) ? 0 : far;
    for (let x = 0; x < W; x++) { for (let y = 0; y < H; y++) f[y] = a[y * W + x]; line(H); for (let y = 0; y < H; y++) a[y * W + x] = d[y]; }
    for (let y = 0; y < H; y++) { for (let x = 0; x < W; x++) f[x] = a[y * W + x]; line(W); for (let x = 0; x < W; x++) { const q = Math.sqrt(d[x]) - .5; if (q > 0) out[y * W + x] = side ? q : -q; } }
  }
  return out;
}

function makeBodies(GRID, W, H, most = MAX_BODIES, ropesMost = MAX_ROPES) {      // most: a long level needs more room than the Proving Ground
  const DTB = 1 / 120, SDF = distanceMap(GRID, W, H);
  const P = { b: [], ropes: [], links: [], pools: [], falls: [], seq: 0, rng: 4321, tick: 0, warm: [] };
  const on = { impact: null, splash: null, load: null };                 // called back by things.js
  let warm = new Map();
  const rnd = () => (P.rng = (P.rng * 16807) % 2147483647) / 2147483647, rr = (a, b) => a + (b - a) * rnd();

  /* ---- ground ---- */
  const at = (x, y) => SDF[y * W + x];
  function sdf(x, y) {
    x -= .5; y -= .5; if (x < 0) x = 0; else if (x > W - 1.001) x = W - 1.001; if (y < 0) { if (y < -60) return 60; y = 0; } else if (y > H - 1.001) y = H - 1.001;
    const i = x | 0, j = y | 0, u = x - i, v = y - j, p = j * W + i; return (SDF[p] * (1 - u) + SDF[p + 1] * u) * (1 - v) + (SDF[p + W] * (1 - u) + SDF[p + W + 1] * u) * v;
  }
  const N = { x: 0, y: -1 };
  function slopeAt(x, y) { const e = 1.6, gx = sdf(x + e, y) - sdf(x - e, y), gy = sdf(x, y + e) - sdf(x, y - e), l = Math.sqrt(gx * gx + gy * gy); if (l < 1e-6) { N.x = 0; N.y = -1; } else { N.x = gx / l; N.y = gy / l; } return N; }

  /* ---- bodies ---- */
  function edges(b) { if (b.r) { b.x0 = b.x - b.r; b.x1 = b.x + b.r; b.y0 = b.y - b.r; b.y1 = b.y + b.r; } else { const c = b.c = cosD(b.a), s = b.s = sinD(b.a), ex = Math.abs(c) * b.hw + Math.abs(s) * b.hh, ey = Math.abs(s) * b.hw + Math.abs(c) * b.hh; b.x0 = b.x - ex; b.x1 = b.x + ex; b.y0 = b.y - ey; b.y1 = b.y + ey; } }
  function weigh(b, den) { const area = b.r ? Math.PI * b.r * b.r : 4 * b.hw * b.hh; b.area = area; b.m = Math.max(12, area * den); b.i = b.r ? b.m * b.r * b.r * .5 : b.m * (b.hw * b.hw + b.hh * b.hh) / 3; }
  /* one literal for all of them: every body has the same fields in the same order, which keeps the engine fast */
  const blank = () => ({ on: 1, n: 0, seq: 0, kind: '', sp: '', v: 0, mat: 'stone', mode: 1, x: 0, y: 0, a: 0, vx: 0, vy: 0, va: 0, hw: 4, hh: 4, r: 0, den: 0, m: 1, i: 1, area: 1, mass: 0, upright: 0, ghost: 0, zz: 0, rest: 0, touch: 0, onBody: 0, ok: false, pace: 999, wetness: 0, sunk: 0, was: 0, skips: 0, fly: 0, c: 1, s: 0, x0: 0, y0: 0, x1: 0, y1: 0, cx: 0, cy: 0, pass: 0, slip: 0, springy: 0,
    hp: 1, crack: 0, state: 0, piece: 0, dip: 0, dipv: 0, bend: 0, bendv: 0, ring: 0, ringV: 0, burn: 0, heat: 0, char: 0, burning: 0, wob: 0, wobv: 0, noId: 0, tid: 0, hurled: 0, mine: 0, bonk: 0, quiet: 0, age: 0, die: 0, base: 0, mount: -1, drop: 0, deep: 0, ax: 0, ay: 0, inside: 0, brushed: 0, lean: 0, strain: 0, flash: 0, lampless: 0, oil: 0, born: 0, beam: -1, hx: -999, of: -1, tough: 1, from: -1, old: 0, re: 0, way: 0 });      // of: which entry of the level it is, from: which one it is a piece of; old, re, way: see regrow.js
  function add(o) {
    let i = P.b.findIndex(b => !b.on); if (i < 0) { if (P.b.length < most) { i = P.b.length; P.b.push(null); } else { i = -1; for (let k = 0; k < P.b.length; k++) if (P.b[k].piece && (i < 0 || P.b[k].seq < P.b[i].seq)) i = k; if (i < 0) return null; remove(P.b[i]); } }
    const b = Object.assign(blank(), { n: i, seq: ++P.seq }, o);
    weigh(b, b.den || MATERIALS[b.mat].den); if (b.mass) { b.i *= b.mass / b.m; b.m = b.mass; } edges(b); P.b[i] = b; return b;
  }
  function remove(b) { if (!b || !b.on) return; wakeNear(b); b.on = 0; for (const q of P.links) if (q.on && q.b === b.n) q.on = 0; for (const r of P.ropes) if (r.on) for (const e of [r.A, r.B]) if (e.t === 2 && e.b === b.n) e.t = 0; }
  function wake(b) { if (b.mode !== 1) return; b.rest = 0; if (b.zz) { b.zz = 0; wakeNear(b); } }
  function wakeNear(b) { for (const o of P.b) if (o.on && o.zz && o !== b && o.x0 < b.x1 + 2 && o.x1 > b.x0 - 2 && o.y0 < b.y1 + 2 && o.y1 > b.y0 - 2) { o.zz = 0; o.rest = 0; wakeNear(o); } }
  /* a push at a point; weight counts */
  function push(b, jx, jy, px, py) { if (b.mode !== 1) return; wake(b); b.vx += jx / b.m; b.vy += jy / b.m; if (!b.upright && px !== undefined) b.va += ((px - b.x) * jy - (py - b.y) * jx) / b.i; }
  /* how deep the shape would sit in rock at x, y, a: for putting things down and carrying them */
  function depthAt(b, x, y, a) {
    if (b.r) return b.r - sdf(x, y); const c = cosD(a), s = sinD(a), nx = Math.max(1, Math.ceil(b.hw / 3)), ny = Math.max(1, Math.ceil(b.hh / 3)); let d = -99;
    for (let i = -nx; i <= nx; i++) for (let j = -ny; j <= ny; j++) { const u = b.hw * i / nx, v = b.hh * j / ny, q = -sdf(x + u * c - v * s, y + u * s + v * c); if (q > d) d = q; } return d;
  }
  /* highest point of the body above the strip xa..xb, or null */
  function topOver(b, xa, xb) {
    if (xb <= b.x0 || xa >= b.x1) return null; const a = Math.max(xa, b.x0), e = Math.min(xb, b.x1);
    if (b.r) { const q = b.x < a ? a - b.x : b.x > e ? b.x - e : 0; return b.y - Math.sqrt(Math.max(0, b.r * b.r - q * q)); }
    let best = 1e9; const X = [], Y = []; for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { X.push(b.x + u * b.hw * b.c - v * b.hh * b.s); Y.push(b.y + u * b.hw * b.s + v * b.hh * b.c); }
    for (let i = 0; i < 4; i++) { const k = (i + 1) & 3; if (X[i] >= a && X[i] <= e && Y[i] < best) best = Y[i]; const lo = Math.min(X[i], X[k]), hi = Math.max(X[i], X[k]); for (const q of [a, e]) if (q >= lo && q <= hi && hi - lo > 1e-6) { const y = Y[i] + (Y[k] - Y[i]) * (q - X[i]) / (X[k] - X[i]); if (y < best) best = y; } }
    return best > 1e8 ? null : best;
  }
  /* does an upright rectangle overlap the body by more than m pixels? */
  function overRect(b, x0, y0, x1, y1, m = 0) {
    if (b.x1 - m <= x0 || b.x0 + m >= x1 || b.y1 - m <= y0 || b.y0 + m >= y1) return false;
    if (b.r) { const dx = b.x < x0 ? x0 - b.x : b.x > x1 ? b.x - x1 : 0, dy = b.y < y0 ? y0 - b.y : b.y > y1 ? b.y - y1 : 0, q = b.r - m; return dx * dx + dy * dy < q * q; }
    const cx = (x0 + x1) / 2 - b.x, cy = (y0 + y1) / 2 - b.y, w = (x1 - x0) / 2, h = (y1 - y0) / 2, c = Math.abs(b.c), s = Math.abs(b.s);
    return Math.abs(cx * b.c + cy * b.s) < b.hw + w * c + h * s - m && Math.abs(-cx * b.s + cy * b.c) < b.hh + w * s + h * c - m;
  }

  /* ---- contacts ---- */
  const C = []; let nc = 0;
  function contact(a, b, nx, ny, px, py, dep, key) {                     // the normal points towards a; b may be null = ground
    let c = C[nc]; if (!c) c = C[nc] = { a: null, b: null, nx: 0, ny: 0, px: 0, py: 0, dep: 0, key: 0, svx: 0, svy: 0, rope: null, seg: 0, f: 0, ia: 0, ib: 0, ja: 0, jb: 0, ax: 0, ay: 0, bx: 0, by: 0, na: 0, nb: 0, ta: 0, tb: 0, mn: 0, mt: 0, mu: 0, vn: 0, goal: 0, pn: 0, pt: 0 }; nc++; c.a = a; c.b = b; c.nx = nx; c.ny = ny; c.px = px; c.py = py; c.dep = dep; c.key = key; c.svx = c.svy = 0; c.rope = null; c.seg = 0; a.touch = 1; if (b) b.touch = 1; return c;
  }
  const heavy = b => !b || b.mode !== 1 || b.zz;                         // does not give way
  const pts = []; function samples(b) { pts.length = 0; const nx = Math.max(1, Math.ceil(b.hw / 2.5)), ny = Math.max(1, Math.ceil(b.hh / 2.5)); const p = (u, v) => pts.push(b.x + u * b.c - v * b.s, b.y + u * b.s + v * b.c); for (let i = 0; i <= nx; i++) { const u = -b.hw + 2 * b.hw * i / nx; p(u, -b.hh); p(u, b.hh); } for (let j = 1; j < ny; j++) { const v = -b.hh + 2 * b.hh * j / ny; p(-b.hw, v); p(b.hw, v); } }
  const G = [0, 1, 2].map(() => ({ n: 0, nx: 0, ny: 0, lo: 0, hi: 0, lx: 0, ly: 0, ld: 0, hx: 0, hy: 0, hd: 0 }));
  function ground(b) {
    const far = b.r || Math.sqrt(b.hw * b.hw + b.hh * b.hh); let d0 = sdf(b.x, b.y), ng = 0; if (d0 < -1.5) { for (let i = 0; i < 4 && d0 < .5; i++) { const n = slopeAt(b.x, b.y); b.x += n.x * (1 - d0); b.y += n.y * (1 - d0); d0 = sdf(b.x, b.y); } b.vx *= .5; b.vy *= .5; edges(b); }      // never lost inside the rock
    const key = b.n * 8192 * 8;
    const feel = (x, y, d, nx, ny) => {
      for (let i = 0; i < ng; i++) { const g = G[i]; if (g.nx * nx + g.ny * ny > .75) { const t = -x * g.ny + y * g.nx; if (t < g.lo) { g.lo = t; g.lx = x; g.ly = y; g.ld = d; } if (t > g.hi) { g.hi = t; g.hx = x; g.hy = y; g.hd = d; } return; } }
      if (ng < 3) { const g = G[ng++]; g.nx = nx; g.ny = ny; g.lo = g.hi = -x * ny + y * nx; g.lx = g.hx = x; g.ly = g.hy = y; g.ld = g.hd = d; }
    };
    if (d0 < far + 1) {
      if (b.r) {
        if (d0 < b.r + .2) { const n = slopeAt(b.x, b.y), mx = n.x, my = n.y; feel(b.x - mx * b.r, b.y - my * b.r, b.r - d0, mx, my); if (b.r > 4) for (let k = 0; k < 8; k++) { const ux = [0, .7071, 1, .7071, 0, -.7071, -1, -.7071][k], uy = [1, .7071, 0, -.7071, -1, -.7071, 0, .7071][k]; if (ux * mx + uy * my < -.8) continue; const x = b.x + ux * b.r, y = b.y + uy * b.r, d = -sdf(x, y); if (d > .1) { const q = slopeAt(x, y); if (q.x * mx + q.y * my < .75) feel(x, y, d, q.x, q.y); } } }
      } else { samples(b); for (let i = 0; i < pts.length; i += 2) { const d = -sdf(pts[i], pts[i + 1]); if (d > -.25) { const n = slopeAt(pts[i], pts[i + 1]); feel(pts[i], pts[i + 1], d, n.x, n.y); } } }
      for (let i = 0; i < ng; i++) { const g = G[i], k = key + i * 2; contact(b, null, g.nx, g.ny, g.lx, g.ly, g.ld, k); if (g.hi - g.lo > 1.5) contact(b, null, g.nx, g.ny, g.hx, g.hy, g.hd, k + 1); }
    }
    if (b.vy > -5) {                                                      // thin ledges hold from above only
      if (b.r) { pts.length = 0; pts.push(b.x, b.y + b.r); } else if (d0 >= far + 1) samples(b); let lo = 1e9, hi = -1e9, ly = 0, hy = 0;
      for (let i = 0; i < pts.length; i += 2) { const x = Math.floor(pts[i]), y = Math.floor(pts[i + 1]); if (x < 0 || y < 1 || x >= W || y >= H || GRID[y * W + x] !== 2) continue; let q = y; while (q > 0 && GRID[(q - 1) * W + x] === 2) q--; if (pts[i + 1] - q > 5) continue; if (pts[i] < lo) { lo = pts[i]; ly = q; } if (pts[i] > hi) { hi = pts[i]; hy = q; } }
      if (hi > -1e9) { const bot = b.y1; contact(b, null, 0, -1, lo, ly, Math.max(0, Math.min(5, bot - ly)), key + 6); if (hi - lo > 2) contact(b, null, 0, -1, hi, hy, Math.max(0, Math.min(5, bot - hy)), key + 7); }
    }
  }
  const key2 = (a, b) => (a.n * 1024 + b.n + 65536 * 1024) * 8;
  function ballBall(a, b) { const dx = a.x - b.x, dy = a.y - b.y, r = a.r + b.r, q = dx * dx + dy * dy; if (q >= r * r) return; const d = Math.sqrt(q) || .01, nx = q < 1e-9 ? 0 : dx / d, ny = q < 1e-9 ? -1 : dy / d; contact(a, b, nx, ny, b.x + nx * b.r, b.y + ny * b.r, r - d, key2(a, b)); }
  function ballBox(a, b) {                                               // a ball, b box
    const dx = a.x - b.x, dy = a.y - b.y, u = dx * b.c + dy * b.s, v = -dx * b.s + dy * b.c, cu = Math.max(-b.hw, Math.min(b.hw, u)), cv = Math.max(-b.hh, Math.min(b.hh, v)); let nu = u - cu, nv = v - cv, q = nu * nu + nv * nv, dep;
    if (q >= a.r * a.r) return; if (q > 1e-9) { const d = Math.sqrt(q); nu /= d; nv /= d; dep = a.r - d; } else { const ex = b.hw - Math.abs(u), ey = b.hh - Math.abs(v); if (ex < ey) { nu = u < 0 ? -1 : 1; nv = 0; dep = a.r + ex; } else { nu = 0; nv = v < 0 ? -1 : 1; dep = a.r + ey; } }
    contact(a, b, nu * b.c - nv * b.s, nu * b.s + nv * b.c, b.x + cu * b.c - cv * b.s, b.y + cu * b.s + cv * b.c, dep, key2(a, b));
  }
  function boxBox(a, b) {
    const dx = a.x - b.x, dy = a.y - b.y; let best = 1e9, ref = null, inc = null, nx = 0, ny = 0, hn = 0, ht = 0, tx = 0, ty = 0;
    for (let k = 0; k < 4; k++) {
      const R = k < 2 ? b : a, O = k < 2 ? a : b, ax = k & 1 ? -R.s : R.c, ay = k & 1 ? R.c : R.s, half = k & 1 ? R.hh : R.hw, side = k & 1 ? R.hw : R.hh, sgn = k < 2 ? 1 : -1, d = (dx * ax + dy * ay) * sgn;
      const reach = O.hw * Math.abs(ax * O.c + ay * O.s) + O.hh * Math.abs(-ax * O.s + ay * O.c), pen = half + reach - Math.abs(d); if (pen <= 0) return;
      if (pen < best * .97 - .05) { best = pen; ref = R; inc = O; const s = d < 0 ? -1 : 1; nx = ax * s; ny = ay * s; hn = half; ht = side; tx = k & 1 ? R.c : -R.s; ty = k & 1 ? R.s : R.c; }
    }
    // the side of the other box that faces us, cut to the width of the reference side
    const iu = -(nx * inc.c + ny * inc.s), iv = -(-nx * inc.s + ny * inc.c); let e; const pt = (u, v) => [inc.x + u * inc.c - v * inc.s, inc.y + u * inc.s + v * inc.c];
    if (Math.abs(iu) > Math.abs(iv)) { const u = iu > 0 ? inc.hw : -inc.hw; e = [pt(u, -inc.hh), pt(u, inc.hh)]; } else { const v = iv > 0 ? inc.hh : -inc.hh; e = [pt(-inc.hw, v), pt(inc.hw, v)]; }
    let t0 = (e[0][0] - ref.x) * tx + (e[0][1] - ref.y) * ty, t1 = (e[1][0] - ref.x) * tx + (e[1][1] - ref.y) * ty, p0 = e[0], p1 = e[1]; if (t0 > t1) { let q = t0; t0 = t1; t1 = q; q = p0; p0 = p1; p1 = q; }
    if (t1 < -ht || t0 > ht) return; const mix = (t, A, B, ta, tb) => { const f = (t - ta) / (tb - ta); return [A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f]; }; const A = p0, B = p1, ta = t0, tb = t1; if (ta < -ht) { p0 = mix(-ht, A, B, ta, tb); } if (tb > ht) { p1 = mix(ht, A, B, ta, tb); }
    const to = ref === b ? 1 : -1, k = key2(a, b); let i = 0; for (const p of [p0, p1]) { const d = hn - ((p[0] - ref.x) * nx + (p[1] - ref.y) * ny); if (d > -.2) contact(a, b, nx * to, ny * to, p[0], p[1], d, k + i); i++; }
  }
  function pair(a, b) { if (a.r) { if (b.r) ballBall(a, b); else ballBox(a, b); } else if (b.r) ballBox(b, a); else boxBox(a, b); }

  /* ---- ropes, chains, vines and bridges: rows of points. A and B are the ends: t 0 loose, 1 tied to the world, 2 tied to a body ---- */
  function addRope(o) {
    let i = P.ropes.findIndex(r => !r.on); if (i < 0) { if (P.ropes.length >= ropesMost) return null; i = P.ropes.length; P.ropes.push(null); }
    const r = Object.assign({ on: 1, n: i, kind: 'rope', X: [], Y: [], OX: [], OY: [], len: 6, A: { t: 0 }, B: { t: 0 }, link: -1, planks: null, heat: [], fire: [], char: [], t: 0, wob: 0 }, o);
    for (let k = 0; k < r.X.length - 1; k++) { r.heat[k] = r.heat[k] || 0; r.fire[k] = r.fire[k] || 0; r.char[k] = r.char[k] || 0; } if (!r.OX.length) { r.OX = r.X.slice(); r.OY = r.Y.slice(); } return P.ropes[i] = r;
  }
  function strand(x0, y0, x1, y1, seg, slack = 0) { const d = Math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2) + slack, n = Math.max(1, Math.round(d / seg)), X = [], Y = []; for (let i = 0; i <= n; i++) { X.push(x0 + (x1 - x0) * i / n); Y.push(y0 + (y1 - y0) * i / n + slack * 1.5 * 4 * (i / n) * (1 - i / n)); } return { X, Y, len: d / n }; }
  const end = (r, e, i) => { if (!e.t) return false; if (e.t === 1) { r.X[i] = e.x; r.Y[i] = e.y; } else { const b = P.b[e.b]; r.X[i] = b.x + e.x * b.c - e.y * b.s; r.Y[i] = b.y + e.x * b.s + e.y * b.c; } return true; };
  function ropes() {
    for (const r of P.ropes) {
      if (!r.on) continue; r.t += DTB; const { X, Y, OX, OY } = r, n = X.length, bridge = r.kind === 'bridge', damp = bridge ? r.load ? .94 : .974 : .992; r.load = 0; let move = 0;
      if (r.still > 240 && !(r.A.t === 2 && !P.b[r.A.b].zz) && !(r.B.t === 2 && !P.b[r.B.b].zz)) continue;        // at rest: costs nothing until something touches it (see stir)
      for (let i = 0; i < n; i++) { let vx = (X[i] - OX[i]) * damp, vy = (Y[i] - OY[i]) * damp; const q = vx * vx + vy * vy; if (q > 25) { const k = 5 / Math.sqrt(q); vx *= k; vy *= k; } OX[i] = X[i]; OY[i] = Y[i]; X[i] += vx; Y[i] += vy + 700 * DTB * DTB; }
      const it = r.it || 5, soft = r.stiff || 1;
      for (let k = 0; k < it; k++) { const a = end(r, r.A, 0), b = end(r, r.B, n - 1); for (let i = 0; i < n - 1; i++) { const dx = X[i + 1] - X[i], dy = Y[i + 1] - Y[i], d = Math.sqrt(dx * dx + dy * dy) || .01, diff = (d - r.len) / d * soft; if (diff < 0 && !bridge && r.A.t && r.B.t) continue; const wa = i === 0 && a ? 0 : 1, wb = i === n - 2 && b ? 0 : 1, w = wa + wb; if (!w) continue; X[i] += dx * diff * wa / w; Y[i] += dy * diff * wa / w; X[i + 1] -= dx * diff * wb / w; Y[i + 1] -= dy * diff * wb / w; } }
      end(r, r.A, 0); end(r, r.B, n - 1); let lx = 1e9, hx = -1e9, ly = 1e9, hy = -1e9;
      for (let i = 0; i < n; i++) {
        if (!(i === 0 && r.A.t) && !(i === n - 1 && r.B.t)) { const d = sdf(X[i], Y[i]); if (d < 1) { const q = slopeAt(X[i], Y[i]); X[i] += q.x * (1 - d); Y[i] += q.y * (1 - d); OX[i] += (X[i] - OX[i]) * .5; } }
        const q = Math.abs(X[i] - OX[i]) + Math.abs(Y[i] - OY[i]); if (q > move) move = q; if (X[i] < lx) lx = X[i]; if (X[i] > hx) hx = X[i]; if (Y[i] < ly) ly = Y[i]; if (Y[i] > hy) hy = Y[i];
      }
      r.x0 = lx - 2; r.x1 = hx + 2; r.y0 = ly - 3; r.y1 = hy + 3; r.still = move < .02 ? (r.still || 0) + 1 : 0;
    }
  }
  const stir = r => { r.still = 0; };
  function shake(r, x, y, jx, jy, R = 14) { stir(r); for (let i = 0; i < r.X.length; i++) { const d = Math.abs(r.X[i] - x) + Math.abs(r.Y[i] - y); if (d < R) { const k = 1 - d / R; r.OX[i] -= jx * k * DTB; r.OY[i] -= jy * k * DTB; } } }
  /* cut between point i and i + 1 -> the two parts */
  function cutRope(r, i) {
    const take = (a, b) => ({ kind: r.kind, len: r.len, X: r.X.slice(a, b), Y: r.Y.slice(a, b), OX: r.OX.slice(a, b), OY: r.OY.slice(a, b), heat: r.heat.slice(a, b - 1), fire: r.fire.slice(a, b - 1), char: r.char.slice(a, b - 1), planks: r.planks ? r.planks.slice(a, b - 1).map(p => Object.assign({}, p)) : null, cut: 1, v: r.v, of: r.of, re: r.re });
    const n = r.X.length, a = take(0, i + 1), b = take(i + 1, n); a.A = r.A; a.B = { t: 0 }; b.A = { t: 0 }; b.B = r.B; if (r.link >= 0) { P.links[r.link].on = 0; const q = P.links[r.link]; if (P.b[q.b].on) wake(P.b[q.b]); }
    r.on = 0; const out = []; for (const q of [a, b]) if (q.X.length > 1 && (q.A.t || q.B.t || q.planks)) out.push(addRope(q)); return out;
  }
  /* height of a bridge at x, and which plank; null where nothing holds */
  function deck(r, x) { for (let i = 0; i < r.X.length - 1; i++) if (r.planks[i] && r.planks[i].on) { const a = r.X[i], b = r.X[i + 1], lo = Math.min(a, b), hi = Math.max(a, b); if (x >= lo && x <= hi && hi - lo > 2) { const f = (x - a) / (b - a); return { y: r.Y[i] + (r.Y[i + 1] - r.Y[i]) * f - 1.5, i, f }; } } return null; }
  function press(r, i, f, v) { stir(r); r.OY[i] -= v * (1 - f) * DTB; r.OY[i + 1] -= v * f * DTB; }
  function onBridge(b, r) {
    const spot = (x, y, k) => { const q = deck(r, x); if (!q) return; const dep = y - q.y; if (dep < -.2 || dep > 9 || b.y > q.y - 1) return; const c = contact(b, null, 0, -1, x, y, Math.max(0, dep), b.n * 65536 + 4096 + k); c.rope = r; c.seg = q.i; c.f = q.f; c.svy = ((r.Y[q.i] - r.OY[q.i]) * (1 - q.f) + (r.Y[q.i + 1] - r.OY[q.i + 1]) * q.f) / DTB; };
    if (b.vy < -20) return; if (b.r) spot(b.x, b.y + b.r, 0); else { let k = 0; for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) spot(b.x + u * b.hw * b.c - v * b.hh * b.s, b.y + u * b.hw * b.s + v * b.hh * b.c, k++); spot(b.x, b.y1, 9); }
  }

  /* ---- water: a row of springs for the surface; falls: columns that something may stand in ---- */
  function addPool(w) { const n = Math.ceil((w.x1 - w.x0) / 4) + 1; P.pools.push({ x0: w.x0, x1: w.x1, y: w.y, bed: w.bed || w.y + 40, kind: w.kind, h: new Array(n).fill(0), v: new Array(n).fill(0), calm: 999 }); }
  function surf(p, x) { const q = Math.max(0, Math.min(p.h.length - 1.001, (x - p.x0) / 4)), i = q | 0, f = q - i, h = p.h[i] * (1 - f) + p.h[i + 1] * f; return p.y - h / (1 + Math.abs(h) * .045); }      // high waves are pressed flat, so a wild pool stays a pool
  const poolAt = x => { for (const p of P.pools) if (x >= p.x0 && x <= p.x1) return p; return null; };
  function wave(p, x, width, v) { p.calm = 0; const a = Math.max(0, Math.floor((x - width - p.x0) / 4)), b = Math.min(p.v.length - 1, Math.ceil((x + width - p.x0) / 4)); for (let i = a; i <= b; i++) { const d = (p.x0 + i * 4 - x) / (width + 4); p.v[i] = Math.max(-260, Math.min(260, p.v[i] - v * (1 - d * d))); } }
  function waters() {
    for (const p of P.pools) {
      if (p.calm > 400) continue; const { h, v } = p, n = h.length; let e = 0; for (let i = 0; i < n; i++) v[i] = (v[i] - h[i] * 42 * DTB) * .9935;
      for (let k = 0; k < 2; k++) { let last = h[0]; for (let i = 0; i < n; i++) { const l = i ? last : h[i], r = i < n - 1 ? h[i + 1] : h[i]; last = h[i]; v[i] += (l + r - 2 * h[i]) * 700 * DTB * .5; } for (let i = 0; i < n; i++) { h[i] += v[i] * DTB * .5; if (h[i] > 15) { h[i] = 15; v[i] *= .5; } else if (h[i] < -11) { h[i] = -11; v[i] *= .5; } } }
      for (let i = 0; i < n; i++) { const q = Math.abs(h[i]) + Math.abs(v[i]) * .05; if (q > e) e = q; } p.calm = e < .04 ? p.calm + 1 : 0;
    }
  }
  function addFall(f) { const n = Math.ceil((f.x1 - f.x0) / 2); P.falls.push({ x0: f.x0, x1: f.x1, y0: f.y0, y1: f.y1, cy: new Array(n).fill(f.y1), ct: new Array(n).fill(f.y1) }); }
  /* something from y0 to y1 stands in the falling water over x0..x1: each column ends on it and goes on below only once it is free again */
  function part(f, x0, x1, y0, y1) { let hit = 0; const a = Math.max(0, Math.floor((x0 - f.x0) / 2)), b = Math.min(f.cy.length - 1, Math.ceil((x1 - f.x0) / 2) - 1); for (let i = a; i <= b; i++) if (f.cy[i] > y0 && y1 > f.y0) { if (f.cy[i] >= f.y1 - .5 || f.ct[i] < y1) { if (f.cy[i] > y1) { f.ct[i] = Math.max(y1, f.y0); hit = 1; } } f.cy[i] = Math.max(f.y0, y0); } return hit; }
  function falls() { for (const f of P.falls) for (let i = 0; i < f.cy.length; i++) { if (f.cy[i] < f.y1) f.cy[i] = Math.min(f.y1, f.cy[i] + 330 * DTB); if (f.ct[i] < f.y1) f.ct[i] = Math.min(f.y1, f.ct[i] + 330 * DTB); } }
  function swim(b) {
    const p = poolAt(b.x); if (!p) { b.sunk = 0; b.was = 0; return; } let f = 0;
    const float = (x, half, share) => { const s = surf(p, x), lo = half.y + half.e, q = Math.max(0, Math.min(1, (lo - s) / (2 * half.e))); if (q > 0) { const F = BODY_G * b.area * share * q * DTB; b.vy -= F / b.m; if (!b.upright) b.va -= (x - b.x) * F / b.i; } return q * share; };
    if (b.y1 < p.y - 16) { b.sunk = 0; } else if (b.r) f = float(b.x, { y: b.y, e: b.r }, 1); else { const long = b.hw >= b.hh, L = (long ? b.hw : b.hh) * .67, ux = long ? b.c : -b.s, uy = long ? b.s : b.c, e = Math.max(2, (b.y1 - b.y0) / 2 - Math.abs(uy) * L); for (const k of [-1, 0, 1]) f += float(b.x + ux * L * k, { y: b.y + uy * L * k, e }, 1 / 3); }
    const v = Math.sqrt(b.vx * b.vx + b.vy * b.vy), s = surf(p, b.x), size = (b.x1 - b.x0) / 2;
    if (f > 0) {
      if (b.was <= 0 && b.vx * b.vx > 220 * 220 && b.vy > 0 && b.vy < 210 && b.m < 900 && b.skips < 5 && b.fly > 0) {  // flat and fast: it skips over the water
        b.skips++; b.vy = -Math.max(70, b.vy * .8); b.vx *= .82; b.y -= f * 3; wave(p, b.x, 5, 90); if (on.splash) on.splash(b, p, s, 90, 'skip'); return;
      }
      if (b.was <= 0 && v > 45) { const k = Math.min(1, b.m / 700 + .25); wave(p, b.x, Math.max(5, size), b.vy * .75 * k + 20); if (on.splash) on.splash(b, p, s, v * (.4 + k), 'in'); }
      else { const i = Math.round((b.x - p.x0) / 4); if (f < .98 && i > 0 && i < p.v.length && v > 6) { p.calm = 0; p.v[i] -= b.vy * .05; } }
      const d = Math.max(0, 1 - 2.2 * f * DTB); b.vx *= d; b.vy *= Math.max(0, 1 - 8 * f * DTB); b.va *= Math.max(0, 1 - 4 * f * DTB); b.wetness = 8;
      if (b.was > 0 && b.was < .3 && f >= .3 && b.vy < -60) wave(p, b.x, size, b.vy * .2);
    }
    b.was = f > 0 ? .2 : Math.max(0, b.was - DTB); b.sunk = f;
  }

  /* ---- one step ---- */
  const list = [];
  function prepare(c) {
    const { a, b, nx, ny } = c, ia = heavy(a) ? 0 : 1 / a.m, ib = heavy(b) ? 0 : 1 / b.m, ja = heavy(a) || a.upright ? 0 : 1 / a.i, jb = heavy(b) || (b && b.upright) ? 0 : 1 / b.i;
    c.ia = ia; c.ib = ib; c.ja = ja; c.jb = jb; c.ax = c.px - a.x; c.ay = c.py - a.y; c.bx = b ? c.px - b.x : 0; c.by = b ? c.py - b.y : 0;
    const na = c.ax * ny - c.ay * nx, nb = c.bx * ny - c.by * nx, tx = -ny, ty = nx, ta = c.ax * ty - c.ay * tx, tb = c.bx * ty - c.by * tx;
    c.na = na; c.nb = nb; c.ta = ta; c.tb = tb; c.mn = ia + ib + ja * na * na + jb * nb * nb; c.mt = ia + ib + ja * ta * ta + jb * tb * tb; c.mn = c.mn ? 1 / c.mn : 0; c.mt = c.mt ? 1 / c.mt : 0;
    const A = MATERIALS[a.mat], B = b ? MATERIALS[b.mat] : MATERIALS.stone; c.mu = Math.sqrt(A.fric * B.fric) * (a.slip || (b && b.slip) ? .3 : 1);
    const vn = speedN(c); c.vn = vn; const e = b && b.springy ? 0 : Math.max(A.bounce, b ? B.bounce : 0) * (a.r ? 1.5 : 1); c.goal = vn < -55 ? -e * vn : 0; const w = warm.get(c.key); c.pn = w ? w[0] : 0; c.pt = w ? w[1] : 0; if (vn < -40) c.pn = c.pt = 0;
  }
  const speedN = c => { const { a, b } = c, vx = a.vx - a.va * c.ay - (b ? b.vx - b.va * c.by : c.svx), vy = a.vy + a.va * c.ax - (b ? b.vy + b.va * c.bx : c.svy); return vx * c.nx + vy * c.ny; };
  function apply(c, n, t) { const { a, b } = c, jx = c.nx * n - c.ny * t, jy = c.ny * n + c.nx * t; a.vx += jx * c.ia; a.vy += jy * c.ia; a.va += (c.ax * jy - c.ay * jx) * c.ja; if (b && c.ib) { b.vx -= jx * c.ib; b.vy -= jy * c.ib; b.va -= (c.bx * jy - c.by * jx) * c.jb; } }
  function solve(c) {
    const { a, b } = c; if (!c.mn) return;
    let dn = (c.goal - speedN(c)) * c.mn; const o = c.pn; c.pn = Math.max(0, o + dn); dn = c.pn - o; apply(c, dn, 0);
    const vx = a.vx - a.va * c.ay - (b ? b.vx - b.va * c.by : c.svx), vy = a.vy + a.va * c.ax - (b ? b.vy + b.va * c.bx : c.svy), vt = -vx * c.ny + vy * c.nx; let dt = -vt * c.mt; const q = c.pt, lim = c.mu * c.pn; c.pt = Math.max(-lim, Math.min(lim, q + dt)); apply(c, 0, c.pt - q);
  }
  function pull(q) {                                                      // a taut rope: never longer than it is
    const b = P.b[q.b]; if (!b.on || b.mode !== 1) return; const rx = q.x * b.c - q.y * b.s, ry = q.x * b.s + q.y * b.c, dx = b.x + rx - q.ax, dy = b.y + ry - q.ay, d = Math.sqrt(dx * dx + dy * dy) || .01; if (d < q.len - .5) return; if (!b.touch) { b.touch = 1; b.vx *= 1 - .6 * DTB; b.va *= 1 - .8 * DTB; }
    const nx = dx / d, ny = dy / d, vn = (b.vx - b.va * ry) * nx + (b.vy + b.va * rx) * ny, cr = rx * ny - ry * nx, bias = Math.max(-40, Math.min(60, (d - q.len) * 14)); let j = -(vn + bias) / (1 / b.m + cr * cr / b.i); const q0 = q.acc; q.acc = Math.min(0, q0 + j); j = q.acc - q0; b.vx += nx * j / b.m; b.vy += ny * j / b.m; b.va += cr * j / b.i;
  }
  function step() {
    P.tick++; const B = P.b; list.length = 0; nc = 0;
    let from = 1e9, to = -1e9; for (const b of B) if (b.on && b.mode === 1 && !b.zz) { const far = 130 + Math.max(b.hw || 0, b.hh || 0, b.r || 0) + Math.abs(b.vx) * .1; from = Math.min(from, b.x - far); to = Math.max(to, b.x + far); }      // what sleeps or stands fast matters only where something moves
    for (const b of B) {
      if (!b.on || b.mode !== 1) continue; if (b.zz) { if (b.x1 > from && b.x0 < to) list.push(b); continue; }
      b.touch = 0; if (b.fly > 0) b.fly -= DTB; if (b.wetness > 0) b.wetness -= DTB; b.vy += BODY_G * (b.fly > 0 ? .4 : 1) * DTB; swim(b); list.push(b);
    }
    for (const b of B) if (b.on && b.mode === 2 && (!b.ghost || b.deep) && b.x1 > from && b.x0 < to) list.push(b);      // a rock in the ground is as hard as a loose one
    for (const b of list) edges(b); list.sort((p, q) => p.x0 - q.x0 || p.n - q.n);
    for (const b of list) if (b.mode === 1 && !b.zz) { ground(b); for (const r of P.ropes) if (r.on && r.planks && b.x1 > r.x0 && b.x0 < r.x1 && b.y1 > r.y0 - 4 && b.y0 < r.y1) onBridge(b, r); }
    for (let i = 0; i < list.length; i++) { const a = list[i]; for (let k = i + 1; k < list.length; k++) { const b = list[k]; if (b.x0 > a.x1) break; if (a.y0 > b.y1 || a.y1 < b.y0 || (heavy(a) && heavy(b)) || (a.pass && a.pass === b.pass)) continue; const n0 = nc; pair(a, b); if (nc > n0) { touched(C[n0]); } } }
    for (let i = 0; i < nc; i++) prepare(C[i]); for (let i = 0; i < nc; i++) if (C[i].pn) apply(C[i], C[i].pn, C[i].pt); for (const q of P.links) q.acc = 0;
    for (let k = 0; k < ITER; k++) { for (const q of P.links) if (q.on) pull(q); if (k & 1) for (let i = nc - 1; i >= 0; i--) solve(C[i]); else for (let i = 0; i < nc; i++) solve(C[i]); }
    warm.clear(); for (let i = 0; i < nc; i++) { const c = C[i]; if (c.pn > 0) warm.set(c.key, [c.pn, c.pt]); if (c.rope && c.pn > 0) { press(c.rope, c.seg, c.f, Math.min(c.vn < -60 ? 160 : 44, 9 * Math.sqrt(c.pn / 1100))); c.rope.load = 1; if (c.vn > -60) { const a = c.a; a.vy += (c.svy - a.vy) * .12; a.va *= .96; a.vx *= .992; } } }      // heavy things sink in, and the swaying dies down
    for (const b of list) {
      if (b.mode !== 1 || b.zz) continue; const q = b.vx * b.vx + b.vy * b.vy; if (q > MAX_V * MAX_V) { const k = MAX_V / Math.sqrt(q); b.vx *= k; b.vy *= k; } b.va = Math.max(-22, Math.min(22, b.va));
      if (b.r && b.touch) { const d = 26 / b.r * DTB; b.va = Math.abs(b.va) < d ? 0 : b.va - Math.sign(b.va) * d; } else b.va *= .9985; if (b.upright) b.va = 0;
      b.cx = b.cy = 0; b.x += b.vx * DTB; b.y += b.vy * DTB; b.a += b.va * DTB; if (b.a > Math.PI) b.a -= PI2; else if (b.a < -Math.PI) b.a += PI2;
    }
    for (let k = 0; k < 2; k++) for (let i = 0; i < nc; i++) { const c = C[i], { a, b } = c, ia = c.ia, ib = c.ib; if (!(ia + ib)) continue; const moved = (ia ? a.cx * c.nx + a.cy * c.ny : 0) - (ib ? b.cx * c.nx + b.cy * c.ny : 0), d = c.dep - moved - SLOP; if (d <= 0) continue; const j = Math.min(3, d * .22) / (ia + ib); if (ia) { const q = j * ia; a.x += c.nx * q; a.y += c.ny * q; a.cx += c.nx * q; a.cy += c.ny * q; } if (ib) { const q = j * ib; b.x -= c.nx * q; b.y -= c.ny * q; b.cx -= c.nx * q; b.cy -= c.ny * q; } }
    for (const b of list) { if (b.mode !== 1 || b.zz) continue; if (b.x < 6) { b.x = 6; b.vx = Math.abs(b.vx) * .4; } else if (b.x > W - 6) { b.x = W - 6; b.vx = -Math.abs(b.vx) * .4; } if (b.y < -150) { b.y = -150; b.vy = Math.max(0, b.vy); } edges(b); }
    // who may sleep: slow for a while, and everything it touches is slow as well
    for (const b of list) if (b.mode === 1 && !b.zz) { b.pace = b.vx * b.vx + b.vy * b.vy; const slow = b.pace < 36 && Math.abs(b.va) < .25; b.rest = slow ? b.rest + DTB : 0; b.ok = b.rest > .35 && b.touch; b.onBody = 0; if (slow && b.touch) { b.vx *= .96; b.va *= .94; } }
    for (let i = 0; i < nc; i++) { const c = C[i]; if (c.rope) c.a.ok = false; if (c.b) { c.a.onBody = 1; c.b.onBody = 1; if (c.b.mode === 1 && !c.b.zz && !(c.b.rest > .35)) c.a.ok = false; if (c.a.mode === 1 && !c.a.zz && !(c.a.rest > .35)) c.b.ok = false; } }
    for (const b of list) if (b.ok && b.mode === 1 && !b.zz && !(b.sunk > 0 && b.sunk < 1)) { b.zz = 1; b.vx = b.vy = b.va = 0; } for (const b of list) b.ok = false;
    if (on.impact) for (let i = 0; i < nc; i++) { const c = C[i]; if (c.vn < -60) on.impact(c.a, c.b, -c.vn, c.px, c.py, c.nx, c.ny, c.rope, c.seg); }
    ropes(); waters(); falls(); for (const b of B) if (b.on && b.mode === 1 && !(b.x === b.x && b.y === b.y && b.a === b.a)) b.on = 0;
  }
  function touched(c) { const { a, b } = c; if (a.zz === b.zz) return; const z = a.zz ? a : b, w = a.zz ? b : a; if (!z.zz || w.mode !== 1) return; if (w.pace > 64 || Math.abs(w.va) > .6) wake(z); }

  const copy = o => JSON.parse(JSON.stringify(o));
  return {
    P, on, rnd, rr, sdf, slopeAt, at, add, remove, wake, wakeNear, push, edges, weigh, depthAt, topOver, overRect, addRope, strand, cutRope, deck, press, shake, stir, addPool, surf, poolAt, wave, addFall, part, step,
    link(b, x, y, ax, ay, len) { const q = { on: 1, b: b.n, x, y, ax, ay, len, acc: 0 }; let i = P.links.findIndex((l, i) => !l.on && !P.ropes.some(r => r.on && r.link === i)); if (i < 0) i = P.links.length; P.links[i] = q; return i; },
    clear() { Object.assign(P, { b: [], ropes: [], links: [], pools: [], falls: [], seq: 0, rng: 4321, tick: 0, warm: [] }); warm = new Map(); },
    save() { P.warm = [...warm]; return copy(P); }, load(o) { Object.assign(P, copy(o)); warm = new Map(P.warm); }
  };
}
if (typeof module !== 'undefined') module.exports = { makeBodies, MATERIALS, distanceMap, sinD, cosD };
