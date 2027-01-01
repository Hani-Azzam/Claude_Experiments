/* The matter that flies about in the living world: clouds of dust and smoke, water, splinters that come to rest, speed lines, cracks that grow,
   rumble and the short stop at a blow. Only for the eye: nothing here changes the rules. Used by things-view.js.
   Sizes everywhere follow one number, heavy(m) = 0 (a jar) .. 1 (the biggest rock), so that big things look big and small things quick. */
const CLOUD = {                                                    // [shade, body, light, glint] of a cloud by what it is made of
  stone: [8, 9, 10, 11], soil: [211, 212, 213, 214], moss: [212, 213, 214, 10], wood: [212, 213, 214, 227], clay: [28, 29, 214, 227], leaf: [16, 17, 18, 19], crystal: [215, 216, 217, 230], metal: [8, 9, 10, 27], smoke: [20, 21, 212, 213], steam: [10, 27, 26, 25], rope: [212, 213, 214, 227], foam: [94, 91, 89, 24], water: [10, 27, 26, 25]
};
const BITS = { stone: 'bit_stone', wood: 'bit_wood', clay: 'bit_clay', leaf: 'bit_leaf', crystal: 'bit_crystal', metal: 'bit_glass', soil: 'bit_soil', rope: 'bit_rope', moss: 'bit_soil' };
const FX = { CLOUDS: 90, BITS: 240, BLOBS: 160, STOP_MAX: .13, STOP_BACK: .11, LIE: 3.2 };      // most at once; longest stop for one blow and how fast new stops are allowed again; seconds splinters lie still
const heavy = m => Math.max(0, Math.min(1, Math.sqrt(m / 2200)));

function makeThingsFx(R, SPR, V, Y, hero, rr) {
  const clouds = [], bits = [], blobs = [], foams = [], bursts = [], shakes = [], clamp = (v, a, b) => v < a ? a : v > b ? b : v; let debt = 0, clock = 0;

  /* ---- making ---- */
  /* one round puff: starts small and dense, swells, is eaten away from its edge */
  const WET = { foam: 1, steam: 1, smoke: 1 }, wet = (x, y) => { const p = Y.poolAt(x); return p !== null && y > Y.surf(p, x) - 7; };
  function puff(x, y, vx, vy, r, life, m = 'stone', o) { if (!WET[m] && wet(x, y)) return;      // no dust on water
    let low = 1e6; for (let j = 0; j < 14; j++) if (Y.sdf(x, y + j) < .5) { low = Math.round(y + j); break; } if (clouds.length >= FX.CLOUDS) clouds.shift(); clouds.push(Object.assign({ low, x, y, vx, vy, r, life, c: CLOUD[m] || CLOUD.stone, t: 0, drag: 3.6, up: 14, over: 0 }, o)); }
  /* dust thrown out along the ground by a landing. f: 0 a tap .. 1 the biggest rock from high up */
  function dust(x, y, f, m, half = 6) {
    const firm = Y.sdf(x, y + 4) < 4, n = Math.round((3 + f * 13) * (firm ? 1 : .5)), v = (34 + 130 * f) * (firm ? 1 : .4); for      /* on something narrow it does not hang in the air beside it */ (let i = 0; i < n; i++) { const d = i & 1 ? 1 : -1, u = rr(.25, 1); puff(x + d * half * rr(.4, 1), y - 1 - rr(0, 2), d * v * u * 1.7, -rr(2, 14 + 34 * f) * (1.2 - u), rr(1.4, 2.2) + 3.6 * f * rr(.4, 1), rr(.26, .4) + .34 * f, m); }
  }
  /* dust that bursts out of something in all directions */
  function burst(x, y, w, h, f, m, dir = 0) { const n = Math.round(3 + f * 7); for (let i = 0; i < n; i++) puff(x + rr(-w, w) * .45, y + rr(-h, h) * .4, dir * rr(10, 70 + 110 * f) + rr(-1, 1) * (30 + 90 * f), rr(-1, .45) * (22 + 54 * f), rr(2, 3) + 5.4 * f * rr(.4, 1), rr(.24, .4) + .26 * f, m); }      // few and large: behind them one must see what breaks
  const has = n => SPR[n] !== undefined;
  function bit(n, x, y, vx, vy, life = .8, g = 620, o) { if (!has(n)) return; if (bits.length >= FX.BITS) bits.shift(); bits.push(Object.assign({ n, i: Math.floor(rr(0, 64)), x, y, vx, vy, g, life, t: 0, still: 0, spin: rr(8, 16) * (vx < 0 ? -1 : 1) }, o)); }
  /* splinters of a material: most go with the blow, the rest anywhere */
  function spray(m, x, y, n, dir, v, w = 4, h = 4) { for (let i = 0; i < n; i++) { const u = rr(0, 1); bit(BITS[m] || 'bit_stone', x + rr(-w, w), y + rr(-h, h), dir * v * u + rr(-v, v) * .5, -rr(.15, .9) * v * (1.1 - u * .5) - 20, rr(.5, .9)); } }
  /* water: blobs that stretch along their way, a ring of foam that runs over the surface, and a last jet where the hole closes */
  function splash(x, y, f, w = 6) {
    const n = Math.round(6 + f * 44), v = 76 + 270 * f; for (let i = 0; i < 2 + f * 11; i++) { const a = rr(-1, 1); puff(x + a * w, y - rr(0, 3), a * (26 + 90 * f), -rr(10, 30 + 130 * f) * (1.1 - Math.abs(a)), 1.5 + 3.4 * f * rr(.4, 1), rr(.16, .28) + .14 * f, 'foam', { over: 1, up: -40 }); } for (let i = 0; i < n; i++) { const a = rr(-1, 1), side = Math.abs(a) > .35 ? 1 : .55; blob(x + a * w * .8, y, a * (24 + 110 * f) * rr(.6, 1.1), -v * side * rr(.45, 1) * (1 - Math.abs(a) * .25), 1 + Math.round(rr(0, 1.1 + f * 1.3))); }
    for (const d of [-1, 1]) foams.push({ x: x + d * w, d, t: 0, life: .5 + .5 * f, v: 50 + 50 * f }); if (foams.length > 24) foams.splice(0, 2);
    if (f > .28) bursts.push({ k: 'jet', x, y, f, t: -.17 - .1 * f });
  }
  function blob(x, y, vx, vy, s = 1, o) { if (blobs.length >= FX.BLOBS) blobs.shift(); blobs.push(Object.assign({ x, y, vx, vy, s, t: 0 }, o)); }
  const drops = (x, y, n, v, sp, w = 6) => { for (let i = 0; i < n; i++) blob(x + rr(-w, w), y - rr(0, 3), rr(-sp, sp), -rr(v * .35, v), rr(0, 1) < .25 ? 2 : 1); };
  const light = (x, y, r, life, hue = 'hot', a = 1.5) => bursts.push({ k: 'light', x, y, r, life, hue, a, t: 0 });
  /* the world holds its breath at a blow: longer for big ones, never again and again in a chain */
  function stop(s) { const q = Math.min(s, FX.STOP_MAX - debt); if (q < .012) return; debt += q; V.stop = Math.max(V.stop, q); }
  /* the ground trembles after something heavy: a (pixels) fades over life */
  const rumble = (a, life) => { shakes.push({ a, life, t: 0 }); if (shakes.length > 4) shakes.shift(); };

  /* ---- each step ---- */
  function tick() {
    clock += DT; debt = Math.max(0, debt - FX.STOP_BACK * DT); let sx = 0, sy = 0;
    for (let i = shakes.length - 1; i >= 0; i--) { const s = shakes[i]; s.t += DT; if (s.t > s.life) { shakes.splice(i, 1); continue; } const a = s.a * (1 - s.t / s.life) ** 1.5; sy = Math.max(sy, a); } if (sy > .5) { const k = Math.floor(clock * 30) & 1 ? 1 : -1; sx = k * sy * .35; hero.kick(sx, k * sy); }
    for (let i = clouds.length - 1; i >= 0; i--) { const c = clouds[i], k = 1 - c.drag * DT; c.t += DT; if (c.t > c.life) { clouds.splice(i, 1); continue; } c.vx *= k; c.vy = c.vy * k - c.up * DT; c.x += c.vx * DT; const ny = c.y + c.vy * DT; if (c.vy > 0 && Y.sdf(c.x, ny) < 1) c.vy = 0; else c.y = ny; }
    for (let i = bits.length - 1; i >= 0; i--) {
      const b = bits[i]; b.t += DT; if (b.still) { if (b.t > FX.LIE) bits.splice(i, 1); continue; } b.vy += b.g * DT; if (b.g < 200) { b.vx *= 1 - 1.6 * DT; b.vy = Math.min(b.vy, 42); b.x += Math.sin(b.t * 7 + b.i) * 16 * DT; } const nx = b.x + b.vx * DT, ny = b.y + b.vy * DT; if (Y.sdf(nx, b.y - 1) < .5) b.vx *= -.4; else b.x = nx;
      if (b.vy > 0 && Y.sdf(b.x, ny) < .5) { b.vx *= .55; if (b.vy < 60) { b.still = 1; b.t = Math.max(0, FX.LIE - rr(.8, FX.LIE)); } else b.vy *= -.34; } else b.y = ny;
      const p = Y.poolAt(b.x); if (p && b.y > Y.surf(p, b.x) + 1) { if (b.vy > 80 && rr(0, 1) < .5) foams.push({ x: b.x, d: 1, t: 0, life: .2, v: 10 }); bits.splice(i, 1); } else if (!b.still && b.t > 5) bits.splice(i, 1);
    }
    for (let i = blobs.length - 1; i >= 0; i--) { const b = blobs[i]; b.t += DT; b.vy += 640 * DT; b.x += b.vx * DT; b.y += b.vy * DT; const p = Y.poolAt(b.x); if (b.t > 2 || (b.vy > 0 && ((p && b.y > Y.surf(p, b.x)) || (b.t > .05 && Y.sdf(b.x, b.y) < .3)))) { if (p && b.s > 1 && foams.length < 24) foams.push({ x: b.x, d: rr(-1, 1) < 0 ? -1 : 1, t: 0, life: .22, v: 16 }); blobs.splice(i, 1); } }
    for (let i = foams.length - 1; i >= 0; i--) { const q = foams[i]; q.t += DT; q.x += q.d * q.v * (1 - q.t / q.life) * DT; if (q.t > q.life) foams.splice(i, 1); }
    for (let i = bursts.length - 1; i >= 0; i--) { const q = bursts[i], was = q.t; q.t += DT; if (q.k === 'jet') { if (was < 0 && q.t >= 0) for (let j = 0; j < 5 + q.f * 9; j++) blob(q.x + rr(-2, 2), q.y, rr(-9, 9), -(90 + 175 * q.f) * rr(.35, 1), j < 3 ? 3 : 2); if (q.t >= 0) bursts.splice(i, 1); } else if (q.t > q.life) bursts.splice(i, 1); }
  }

  /* ---- drawing ---- */
  function disc(x, y, r, c, gone, low = 1e6) {
    const vw = R.vw, vh = R.vh, fb = R.fb; x = Math.round(x); y = Math.round(y); const q = Math.ceil(r), x0 = Math.max(-q, -x), x1 = Math.min(q, vw - 1 - x), y0 = Math.max(-q, -y), y1 = Math.min(q, vh - 1 - y, low - y), r2 = r * r + .4;
    for (let j = y0; j <= y1; j++) for (let i = x0; i <= x1; i++) { const d = i * i + j * j; if (d > r2) continue; if (gone > 0 && B8[((y + j) & 7) * 8 + ((x + i) & 7)] < gone * (.5 + 1 * d / r2)) continue; const l = -(i * .6 + j) / r; fb[(y + j) * vw + x + i] = l > .78 && gone < .3 ? c[3] : l > .3 ? c[2] : l > -.75 || r < 3 ? c[1] : c[0]; }      // broad light and shade, or a cloud is only noise
  }
  function drawClouds(camx, camy, over) { for (const c of clouds) if (c.over === over) { const u = c.t / c.life, r = c.r * (.55 + .75 * Math.sqrt(u)); if (c.x + r > camx && c.x - r < camx + R.vw) disc(c.x - camx, c.y - camy, r, c.c, clamp((u - .12) / .88, 0, 1), c.low - camy); } }
  function drawBits(camx, camy, put, body) {
    for (const b of bits) { const s = SPR[b.n], left = b.still ? FX.LIE - b.t : 1, on = body && !b.still && Math.abs(b.x - body.x) < 8 && b.y > body.y - 31 && b.y < body.y && b.t > .06; if (on && ((b.i + (clock * 60 | 0)) & 1)) continue;      // splinters never cover his face for long
      put(b.n, b.x - camx, b.y - camy, b.i + (s.turn && !b.still ? Math.floor(b.t * b.spin) : 0), left < .25 ? { fade: left / .25 } : null); }
  }
  function drawWater(camx, camy) {
    for (const b of blobs) { const x = b.x - camx, y = b.y - camy; if (x < -4 || x > R.vw + 4) continue; const v = Math.hypot(b.vx, b.vy) || 1, L = b.s === 1 ? Math.min(3, v / 70) : Math.min(5, v / 55), ux = b.vx / v, uy = b.vy / v, c = MIST + ((b.t * 20 | 0) % 4); for (let i = Math.ceil(L); i > 0; i--) R.dot(x - ux * i, y - uy * i, i > L * .6 ? 94 : 92); if (b.s > 1) { const q = b.s > 2 ? 2 : 1; for (let j = 0; j <= q; j++) for (let i = 0; i <= q; i++) R.dot(x + i, y + j, i + j === 0 ? 24 : i + j > q ? 94 : c); } else R.dot(x, y, c); }
    for (const q of foams) { const p = Y.poolAt(q.x); if (!p) continue; const u = q.t / q.life, L = Math.round(6 * (1 - u)) + 1; for (let i = 0; i < L; i++) if (u < .6 || (i & 1)) { const X = q.x - q.d * i; if (Y.poolAt(X)) R.dot(X - camx, Y.surf(p, X) - camy - (i < 2 && u < .5 ? 1 : 0), i < 2 ? 24 : 26); } }
  }
  /* air torn by something heavy: lines behind it, longer with speed, their number by its size */
  function streaks(b, camx, camy) {
    const v = Math.hypot(b.vx, b.vy); if (v < 210) return; const ux = b.vx / v, uy = b.vy / v, h = Math.max(2, (Math.abs(uy) * (b.x1 - b.x0) + Math.abs(ux) * (b.y1 - b.y0)) / 2 - 1), n = clamp(Math.round(h / 3), 2, 7), back = (Math.abs(ux) * (b.x1 - b.x0) + Math.abs(uy) * (b.y1 - b.y0)) / 2;
    for (let i = 0; i < n; i++) { const o = (i / (n - 1) * 2 - 1) * h, k = (i * 37 + b.seq * 11 + (clock * 40 | 0) * 5) % 9, L = (v - 150) * (.05 + .008 * k) * (1 - Math.abs(o) / h * .35), s = back * Math.sqrt(Math.max(.1, 1 - (o / h) ** 2 * .7)) + 1; for (let q = 0; q < L; q++) { if (q > L * .55 && (q + k) % 3 === 0) continue; R.dot(b.x - camx - ux * (s + q) - uy * o, b.y - camy - uy * (s + q) + ux * o, q < L * .35 ? 26 : q < L * .7 ? 27 : 10); } }
  }

  /* ---- cracks that grow with every blow: a line walks over the stone, branches, and a bit more of it is shown the more the thing has suffered ---- */
  const veins = new Map();
  function vein(b) {
    let v = veins.get(b.seq); if (v) return v; if (veins.size > 90) veins.clear(); let s = b.seq * 7919 + 17; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647, W = b.r || b.hw, H = b.r || b.hh, pts = [], walk = (x, y, a, n, deep, at = 0) => { for (let i = 0; i < n; i++) { a += (rnd() - .5) * 1.1; x += Math.cos(a); y += Math.sin(a); if (Math.abs(x) > W || Math.abs(y) > H) return; pts.push([x, y, at + i]); if (deep && rnd() < .13) walk(x, y, a + (rnd() < .5 ? -1 : 1) * (.7 + rnd() * .6), n * .45, deep - 1, at + i); } };
    const long = Math.max(W, H) * 1.7; for (let k = 0, n = b.r ? 3 : Math.max(3, Math.round(Math.max(W, H) / 9)); k < n; k++) { const a = b.r ? k * 2.1 + rnd() : rnd() * 6.28; walk(b.r ? (rnd() - .5) * 4 : (rnd() - .5) * W * 1.6, b.r ? (rnd() - .5) * 4 : (rnd() - .5) * H * 1.6, a, long * .5, 2); }
    v = pts.sort((p, q) => p[2] - q[2]); veins.set(b.seq, v); return v;
  }
  /* mark: what this body has just painted (so that cracks never leave it) */
  function cracks(b, X, Yy, inside) { const k = clamp(b.crack, 0, 1); if (k < .05) return; const v = vein(b), n = Math.floor(v.length * Math.min(1, k * 1.25)), c = cosD(b.a), s = sinD(b.a); for (let i = 0; i < n; i++) { const [x, y] = v[i], px = Math.round(X + x * c - y * s), py = Math.round(Yy + x * s + y * c); if (!inside(px, py)) continue; R.dot(px, py, 20); if (k > .5 && inside(px - 1, py + 1) && (i & 3) === 0) R.dot(px + 1, py + 1, 11); } }

  function reset() { clouds.length = bits.length = blobs.length = foams.length = bursts.length = shakes.length = 0; debt = 0; veins.clear(); }
  return { puff, dust, burst, bit, spray, splash, blob, drops, light, stop, rumble, tick, drawClouds, drawBits, drawWater, streaks, cracks, bursts, reset, disc, get clock() { return clock; } };
}
if (typeof module !== 'undefined') module.exports = { makeThingsFx, CLOUD, BITS, FX, heavy };
