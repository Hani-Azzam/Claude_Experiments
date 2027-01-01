/* Draws one picture into an INDEXED framebuffer. Water, mist, aurora, stars, fireflies and flames move only because palette ranges turn. */
const B8 = [0,32,8,40,2,34,10,42,48,16,56,24,50,18,58,26,12,44,4,36,14,46,6,38,60,28,52,20,62,30,54,22,3,35,11,43,1,33,9,41,51,19,59,27,49,17,57,25,15,47,7,39,13,45,5,37,63,31,55,23,61,29,53,21].map(v => (v + .5) / 64);
const CREAM = 24, CREAM2 = 25, CREAM3 = 26, INK = 20, WARM = 249, TEAL = 38, MIST = 88, WHITE = 230;

function makeRenderer(A, LV, PAL, SPR) {
  const W = LV.w, H = LV.h, FX = LV.parallax.x, FY = LV.parallax.y;
  let vw = 0, vh = 0, fh = 0, fb = null;                           // vh: rows of the world (at most 320); fh: all rows, with the near bank below them on tall screens
  function size(w, h, all) { vw = w; vh = h; fh = Math.max(h, all || h); fb = new Uint16Array(w * fh).fill(INK); R.vw = w; R.vh = h; R.fh = fh; R.fb = fb; }

  // [world] LV.looks: a level built from pieces borrows its colours from parts of the river level: [x here, x there]
  // ---- palette ---------------------------------------------------------------------------------------------------
  const ZP = LV.looks ? LV.looks.map(([x, at]) => { const Z = PAL.zone_palettes; let k = 0; while (k < Z.length - 2 && at > Z[k + 1].x) k++; const f = Math.max(0, Math.min(1, (at - Z[k].x) / (Z[k + 1].x - Z[k].x))); return { x, colours: Z[k].colours.map((c, i) => c.map((v, j) => v + (Z[k + 1].colours[i][j] - v) * f)) }; }) : PAL.zone_palettes, base = new Float32Array(768), rgb = new Uint8ClampedArray(768), pal32 = new Uint32Array(512).fill(0xff000000), OWN = A.hero ? A.hero.colours : [];      // from 256 up: the hero's own colours, the same in every zone
  function palette(cx, ms, glow, flare, warm = 0) {
    let k = 0; while (k < ZP.length - 2 && cx > ZP[k + 1].x) k++;
    const a = ZP[k].colours, b = ZP[k + 1].colours, f = Math.max(0, Math.min(1, (cx - ZP[k].x) / Math.max(1, ZP[k + 1].x - ZP[k].x)));
    for (let i = 0; i < 256; i++) for (let c = 0; c < 3; c++) base[i * 3 + c] = a[i][c] + (b[i][c] - a[i][c]) * f;
    const amp = (s, n, r, g, b) => { for (let i = s; i < s + n; i++) { base[i * 3] *= r; base[i * 3 + 1] *= g; base[i * 3 + 2] *= b; } };
    if (glow > 0) { amp(196, 12, 1 + .5 * glow, 1 + .35 * glow, 1 + .2 * glow); amp(16, 4, 1 + .12 * glow, 1 + .1 * glow, 1); }
    if (flare > 0) { amp(100, 20, 1 + .7 * flare, 1 + .9 * flare, 1 + .8 * flare); amp(120, 20, 1 + .6 * flare, 1 + .7 * flare, 1 + .6 * flare); amp(140, 20, 1 + .25 * flare, 1 + .2 * flare, 1 + .3 * flare); }
    for (let i = 0; i < 768; i++) rgb[i] = Math.round(base[i]);
    for (const C of PAL.cycles) {
      const s = C.start, n = C.length, o = ms / PAL.loop_ms * n * C.turns_per_loop;
      for (let i = 0; i < n; i++) { let q = (i - o) % n; if (q < 0) q += n; const p = Math.floor(q) % n, r = q - Math.floor(q), u = (s + p) * 3, v = (s + (p + 1) % n) * 3; for (let c = 0; c < 3; c++) rgb[(s + i) * 3 + c] = Math.round(base[u + c] * (1 - r) + base[v + c] * r); }
    }
    for (let j = 0; j < 4; j++) { const u = (7 + j) * 3, w = [[70, 44, 40], [118, 74, 54], [178, 120, 74], [236, 180, 110]][j]; for (let c = 0; c < 3; c++) rgb[(WARM + j) * 3 + c] = rgb[u + c] * .42 + w[c] * (.62 + .1 * glow); }   // stone in lantern light
    rgb.set([206, 214, 96, 96, 122, 60], 759);                     // fireflies: 253 bright, 254 dim
    for (let i = 0; i < 256; i++) pal32[i] = 0xff000000 | rgb[i * 3 + 2] << 16 | rgb[i * 3 + 1] << 8 | rgb[i * 3];
    OWN.forEach(([a, b, c], i) => { pal32[256 + i] = 0xff000000 | Math.round(c * (1 - .09 * warm)) << 16 | Math.round(b * (1 - .01 * warm)) << 8 | Math.min(255, Math.round(a + (255 - a) * .1 * warm)); });      // a lantern close by warms him a little
    return pal32;
  }
  // how a colour looks one step brighter in lantern light, and in warm light
  const LIT = new Uint8Array(256).map((_, i) => i), HOT = new Uint8Array(256).map((_, i) => i), DIM = new Uint16Array(512).map((_, i) => i);
  for (const [s, n] of [[6, 7], [16, 4], [20, 4], [28, 4], [211, 4], [215, 3], [208, 3]]) for (let i = 0; i < n; i++) { LIT[s + i] = s + Math.min(n - 1, i + 1); DIM[s + i] = s + Math.max(0, i - 1); }
  for (let i = 0; i < 7; i++) HOT[6 + i] = [WARM, WARM, WARM + 1, WARM + 2, WARM + 3, WARM + 3, 32][i];
  for (let i = 0; i < 4; i++) { HOT[211 + i] = WARM + Math.min(3, i); HOT[20 + i] = i > 1 ? WARM : 21 + i; HOT[16 + i] = [17, 18, 19, 19][i]; }

  // ---- layers ----------------------------------------------------------------------------------------------------
  function layer(L, sx, sy, rows = vh) {
    const B = L.box; if (B) { if (sx + vw <= B[0] || sx >= B[2]) return; rows = Math.min(rows, B[3] - sy); }      // [world] box: where there is anything in this layer at all
    const px = L.px, w = L.w, x0 = Math.max(0, -sx), x1 = Math.min(vw, w - sx);
    for (let y = Math.max(0, -sy, B ? B[1] - sy : 0); y < rows; y++) { const yy = y + sy; if (yy >= L.h) break; let p = yy * w + sx + x0, q = y * vw + x0; const e = y * vw + x1; for (; q < e; q++, p++) { const v = px[p]; if (v !== 255) fb[q] = v; } }
  }
  function sky(L, sx, sy) { for (let y = 0; y < vh; y++) { const yy = Math.max(0, Math.min(L.h - 1, y + sy)), p = yy * L.w + sx; fb.set(L.px.subarray(p, p + vw), y * vw); } }
  /* lantern light: only the near world takes it, in ordered dither, by looking one step up its own colour ramp */
  function light(L, camx, camy, l) {
    const px = L.px, R2 = l.r, x0 = Math.max(0, Math.floor(l.x - R2 - camx)), x1 = Math.min(vw, Math.ceil(l.x + R2 - camx)), y0 = Math.max(0, Math.floor(l.y - R2 - camy)), y1 = Math.min(vh, Math.ceil(l.y + R2 - camy));
    const far2 = R2 * R2, near2 = l.ring > 26 ? (l.ring - 26) ** 2 : -1;
    for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
      const wx = x + camx, wy = y + camy, dx = wx - l.x, dy = wy - l.y, d2 = dx * dx + dy * dy; if (d2 > far2 || d2 < near2) continue;
      const v = px[wy * W + wx]; if (v === 255 || (LIT[v] === v && HOT[v] === v)) continue;
      const d = Math.sqrt(d2); let k;
      if (l.ring) { k = 1 - Math.abs(d - l.ring) / 26; if (k <= 0) continue; k *= l.a; } else { k = 1 - d / R2; if (k <= 0) continue; k = k * l.a * 1.5; }
      const t = B8[(wy & 7) * 8 + (wx & 7)], q = y * vw + x; if (fb[q] !== v) continue;
      if (k > t + .55) fb[q] = HOT[v]; else if (k > t) fb[q] = LIT[v];
    }
  }

  // ---- sprites ---------------------------------------------------------------------------------------------------
  const SP = A.sprites, isWater = v => v < 6 || (v >= 56 && v < 72) || (v >= 160 && v < 172), isBack = v => v < 40 || (v >= 208 && v < 256);
  function put(n, x, y, i = 0, flip = false, o = null) {
    const s = SPR[n], Q = s.sheet || SP, f = s.frames[s.loop ? ((i % s.frames.length) + s.frames.length) % s.frames.length : Math.max(0, Math.min(s.frames.length - 1, i))], w = f[2], h = f[3];
    const ax = f.length > 4 ? f[4] : s.ax, ay = f.length > 4 ? f[5] : s.ay;      // the hero's pictures are cut to size: each has its own anchor
    x = Math.round(x) - (flip ? w - 1 - ax : ax); y = Math.round(y) - ay;
    const x0 = Math.max(0, -x), x1 = Math.min(w, vw - x), y0 = Math.max(0, -y), y1 = Math.min(h, (o && o.cut !== undefined ? Math.min(vh, o.cut) : vh) - y), only = o && o.only, fade = o && o.fade !== undefined ? o.fade : 1, minX = o && o.minX !== undefined ? o.minX : -1e9, col = o ? o.col : undefined;
    for (let j = y0; j < y1; j++) for (let i2 = x0, r = (f[1] + j) * Q.w + f[0], q = (y + j) * vw + x; i2 < x1; i2++) {
      const v = Q.px[r + (flip ? w - 1 - i2 : i2)]; if (v === 255 || (only && !only(fb[q + i2])) || x + i2 < minX) continue;
      if (fade < 1 && B8[((y + j) & 7) * 8 + ((x + i2) & 7)] >= fade) continue;
      fb[q + i2] = col !== undefined ? col : v;
    }
  }
  /* the moon's path over the lake: each column runs down from the horizon and ends at the first land; reeds, leaves and stones in the water do not end it */
  function path(n, x, y, minX) {
    const s = SPR[n], f = s.frames[0], w = f[2], h = f[3]; x = Math.round(x) - s.ax; y = Math.round(y) - s.ay;
    for (let i = Math.max(0, -x, minX - x); i < Math.min(w, vw - x); i++) for (let j = 0, dry = 0; j < h && y + j < vh; j++) {
      if (y + j < 0) continue; const q = (y + j) * vw + x + i; if (!isWater(fb[q])) { if (++dry > 26) break; continue; } dry = 0; const v = SP.px[(f[1] + j) * SP.w + f[0] + i]; if (v !== 255) fb[q] = v;
    }
  }
  const dot = (x, y, c) => { x = Math.round(x); y = Math.round(y); if (x >= 0 && y >= 0 && x < vw && y < vh) fb[y * vw + x] = c; };
  const rect = (x, y, w, h, c, fade = 1) => { for (let j = Math.max(0, y); j < Math.min(vh, y + h); j++) for (let i = Math.max(0, x); i < Math.min(vw, x + w); i++) if (fade >= 1 || B8[(j & 7) * 8 + (i & 7)] < fade) fb[j * vw + i] = c; };
  function text(s, x, y, c = CREAM, o = {}) {
    const F = o.font || FONT, f = o.fade === undefined ? 1 : o.fade, ok = (a, b) => f >= 1 || B8[(b & 7) * 8 + (a & 7)] < f;
    if (o.center) x -= textW(s, F) >> 1; if (o.right) x -= textW(s, F); x |= 0; y |= 0;
    if (o.edge !== false) eachPixel(s, x, y, (a, b) => { for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) if (ok(a + i, b + j)) dot(a + i, b + j, INK); }, F);
    eachPixel(s, x, y, (a, b, r) => { if (ok(a, b)) dot(a, b, typeof c === 'function' ? c(a, b, r) : c); }, F);
  }
  /* moves the whole picture by a few pixels; the rim repeats */
  function nudge(dx, dy) {
    if (!dx && !dy) return; const o = fb.slice(0, vw * vh); for (let y = 0; y < vh; y++) { const s = Math.max(0, Math.min(vh - 1, y - dy)) * vw; for (let x = 0; x < vw; x++) fb[y * vw + x] = o[s + Math.max(0, Math.min(vw - 1, x - dx))]; }
  }
  /* closing and opening circle with a dithered rim */
  function iris(cx, cy, r) { for (let y = 0; y < fh; y++) for (let x = 0; x < vw; x++) { const d = Math.sqrt((x - cx) ** 2 + (y - cy) ** 2); if (d - r > (B8[(y & 7) * 8 + (x & 7)] - .5) * 34) fb[y * vw + x] = INK; } }

  function moonAt(cx) {
    const K = LV.moon.keys, t = Math.max(0, Math.min(1, (vh - 190) / 130)), g = k => [k.r, (k.sx === null ? 52 / vw : k.sx) * vw, k.y_sideways + (k.y_upright - k.y_sideways) * t];
    for (let i = 0; i < K.length - 1; i++) if (cx <= K[i + 1].cx) { const f = Math.max(0, (cx - K[i].cx) / (K[i + 1].cx - K[i].cx)), a = g(K[i]), b = g(K[i + 1]); return a.map((v, j) => v + (b[j] - v) * f); }
    return g(K[K.length - 1]);
  }
  const off = (k, camx, camy) => { const R0 = .6 * (320 - vh); return [Math.floor(camx * FX[k]), Math.floor(R0 + (camy - R0) * FY[k])]; };

  const R = { size, palette, layer, sky, light, put, path, dot, rect, text, iris, nudge, moonAt, off, isWater, isBack, LIT, HOT, DIM, pal32, rgb, vw: 0, vh: 0, fh: 0, fb: null, W, H };
  return R;
}
if (typeof module !== 'undefined') module.exports = { makeRenderer };
