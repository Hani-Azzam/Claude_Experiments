/* What the eye sees of the ground slam, and of platforms that break and grow back. Rules are in hero-sim.js (SLAM) and sim.js (PLATS); nothing here changes them.
   A platform of the river level is part of the painting: assets/breaks.* (made by src/breaks.py) holds what stands behind it. Its pieces are cut from its own pixels. */
const SLAMFX = { STOP: [.055, .1], THROUGH: .03, KICK: [6, 10], SHAKE: [1.6, 3, .26], MARK: 7, LIGHT: .13, LINE: .11, PIECES: 90, PUFFS: 110 };      // stop, kick, shake: from a small jump .. from high up
const DUST = { moss: [213, 214, 10, 11], stone: [9, 10, 11, 12], wood: [212, 213, 214, 227], leaf: [16, 17, 18, 19], crystal: [215, 216, 217, 230], water: [94, 91, 89, 24] };

/* unpacked breaks.png and breaks.json -> what stands behind platform i: x y w h and its colours, 254 = nothing changes here */
function readBreaks(img, J) {
  const cut = (d, i, front) => { const px = new Uint8Array(d.w * d.h); for (let y = 0; y < d.h; y++) for (let x = 0; x < d.w; x++) px[y * d.w + x] = img.px[(d.sy + y) * img.w + d.sx + x]; return { i, front, x: d.x, y: d.y, w: d.w, h: d.h, px }; };
  const out = J.platforms.map((d, i) => cut(d, i, false)); if (J.front) out.push(cut(J.front, J.front.of, true)); return out;
}

/* a platform that will come back (LV.regrow): until it grows, glints wake along the place where it stood and single sparks rise from it, a few at first, more and more towards the end, so that he sees that waiting is worth it.
   lines: [x0, x1, y at x0, y at x1] in the level; left: seconds until it stands */
function promise(R, lines, camx, camy, t, left, FOR = 8) {
  const u = Math.max(0, Math.min(1, (FOR - left) / (FOR - .7))); if (u < .1) return;
  for (const [x0, x1, y0, y1] of lines) for (let n = Math.ceil((x0 + 1) / 5), x = n * 5; x < x1 - 1; x = ++n * 5) {
    const y = y0 + (y1 - y0) * (x - x0) / Math.max(1, x1 - x0), X = Math.round(x + (n * 7 % 3) - 1) - camx, Y = Math.round(y) - camy, k = Math.sin(t * 2.3 + n * 2.4) - (.72 - .9 * u); if (k > 0) { R.dot(X, Y, k > .15 ? 24 : 12); if (k > .45) { R.dot(X - 1, Y, 11); R.dot(X + 1, Y, 11); R.dot(X, Y - 1, 11); R.dot(X, Y + 1, 11); } }
    if (n % 3 === 0) { const q = (t * .5 + n * .37) % 1; if (q < .35 + .6 * u) R.dot(X + Math.round(Math.sin(t * 2 + n) * 1.5), Y - 2 - Math.round(q * 20), q < .4 ? 12 : 11); }
  }
}

function makeSlamView(sim, R, SPR, V, fx, A, J) {
  const S = sim.S, LV = sim.LV, { px, anim, rr, hero } = fx, W = LV.w, H = LV.h, clamp = (v, a, b) => v < a ? a : v > b ? b : v, ramp = n => 256 + J.ramps[n], mix = (a, k) => a[0] + (a[1] - a[0]) * k;
  const kick = (x, y) => { if (!(sim.world && sim.world.T.joltSlam === false)) hero.kick(x, y); };      // option on the pause page
  const pieces = [], puffs = [], stones = [], marks = [], st = { line: null, front: null, shake: 0, big: 0, clock: 0, tried: 0, hint: 0, told: 0 }, B = (A.layers.breaks || []).map(b => ({ ...b, full: null, bare: false }));
  const solid = (x, y) => { x = Math.floor(x); y = Math.floor(y); return x < 0 || x >= W || y < 0 || y >= H ? 0 : sim.GRID[y * W + x]; }, ground = (x, y, up = 9, down = 12) => { for (let q = Math.round(y) - up; q <= y + down; q++) if (solid(x, q) && !solid(x, q - 1)) return q; return null; }, k01 = p => clamp((p - SLAM.POWER[0]) / (SLAM.POWER[1] - SLAM.POWER[0]), 0, 1);
  const wet = (x, y) => { const w = LV.water.find(w => x > w.x0 && x < w.x1 && y > w.y); return w ? w.y : null; };

  /* ---- the painted layer: with and without the platform ---- */
  const layer = b => b.front ? A.layers.front : A.layers.world;
  for (const b of B) { const L = layer(b); b.full = new Uint8Array(b.w * b.h).fill(254); for (let y = 0; y < b.h; y++) for (let x = 0; x < b.w; x++) if (b.px[y * b.w + x] !== 254) b.full[y * b.w + x] = L.px[(b.y + y) * L.w + b.x + x]; }
  function paint(b, bare) { if (b.bare === bare) return; b.bare = bare; const L = layer(b), from = bare ? b.px : b.full; for (let y = 0; y < b.h; y++) for (let x = 0; x < b.w; x++) { const v = from[y * b.w + x]; if (v !== 254) L.px[(b.y + y) * L.w + b.x + x] = v; } R.changed(L, b.x, b.y, b.w, b.h); }
  const sync = () => { for (const b of B) paint(b, S.gone[b.i] > 0); };
  /* the picture of a platform: { x, y, w, h, px } with 255 where there is nothing. Single dots of light around it do not count as matter */
  function picture(i, x0) {
    const p = sim.PLATS[i]; if (p.what === 'ledge') {
      const b = B.find(b => b.i === i && !b.front); if (!b) return null; const q = b.full, w = b.w, out = new Uint8Array(w * b.h).fill(255), has = (x, y) => x >= 0 && y >= 0 && x < w && y < b.h && q[y * w + x] < 254; for (let y = 0; y < b.h; y++) for (let x = 0; x < w; x++) if (has(x, y)) { const n = has(x - 1, y) + has(x + 1, y) + has(x, y - 1) + has(x, y + 1); if (n > 1) out[y * w + x] = q[y * w + x]; } return { x: b.x, y: b.y, w, h: b.h, px: out };
    }
    const s = SPR[p.what === 'stone' ? (p.x1 - p.x0 === 26 ? 'moonstone' : 'moonstone_' + (p.x1 - p.x0)) : p.what], f = s.frames[0], Q = s.sheet || A.sprites, out = new Uint8Array(f[2] * f[3]); for (let y = 0; y < f[3]; y++) for (let x = 0; x < f[2]; x++) out[y * f[2] + x] = Q.px[(f[1] + y) * Q.w + f[0] + x];
    return { x: Math.round((x0 === undefined ? p.x0 : x0) + (p.x1 - p.x0) / 2) - s.ax - (p.what === 'log' ? (p.x1 - p.x0) / 2 : 0), y: p.y - s.ay, w: f[2], h: f[3], px: out };
  }

  /* ---- making ---- */
  function puff(x, y, vx, vy, r, life, m) { if (puffs.length >= SLAMFX.PUFFS) puffs.shift(); puffs.push({ x, y, vx, vy, r, life, t: 0, c: DUST[m] || DUST.moss }); }
  function stone(x, y, vx, vy, c, s) { if (stones.length > 70) stones.shift(); stones.push({ x, y, vx, vy, c, s, t: 0, n: 0, life: rr(.6, 1.3) }); }
  /* it bursts: cut into blocks of about a hand's width with ragged edges; those under him are thrown down and aside, the far ones follow a moment later */
  function burst(e) {
    const g = picture(e.i, e.x0), m = e.material; if (!g) return; const size = m === 'wood' ? 11 : m === 'crystal' ? 8 : 10, seed = e.i * 37 + 5, rag = (y, k) => ((y * 7 + k * 13 + seed) % 5) - 2, cuts = []; for (let x = 0; x < g.w; x += size) cuts.push(x); cuts.push(g.w);
    for (let k = 0; k < cuts.length - 1; k++) for (let j = 0; j < Math.ceil(g.h / 16); j++) {
      const a = Math.max(0, cuts[k] - 2), b = Math.min(g.w, cuts[k + 1] + 2), y0 = j * 16, y1 = Math.min(g.h, y0 + 16), w = b - a, h = y1 - y0, out = new Uint8Array(w * h).fill(255); let n = 0;
      for (let y = y0; y < y1; y++) for (let x = a; x < b; x++) { if (x < cuts[k] + (k ? rag(y, k) : 0) || x >= cuts[k + 1] + (k < cuts.length - 2 ? rag(y, k + 1) : 0)) continue; const v = g.px[y * g.w + x]; if (v !== 255) { out[(y - y0) * w + x - a] = v; n++; } }
      if (n < 5) continue; const cx = g.x + a + w / 2, cy = g.y + y0 + h / 2, d = cx - e.x, near = clamp(1 - Math.abs(d) / 30, 0, 1); if (pieces.length >= SLAMFX.PIECES) pieces.shift();
      pieces.push({ x: cx, y: cy, w, h, px: out, turn: 0, spin: rr(.05, .13) * (rr(0, 1) < .5 ? -1 : 1), at: 0, vx: (d < 0 ? -1 : 1) * rr(12, 40 + 110 * near), vy: near > 0 ? rr(-70, 120) : rr(-20, 20), t: -Math.abs(d) / 420, n: 0, m, life: rr(.9, 1.5) });
    }
    for (let i = 0; i < 12; i++) puff(e.x + rr(-16, 16), e.y + rr(0, 7), rr(-110, 110), rr(-60, 40), rr(2, 4.5), rr(.25, .5), m);
    const c = { wood: [30, 31, 214], stone: [9, 10, 11], leaf: [17, 18, 19], crystal: [216, 217, 230] }[m] || [9, 10, 11]; for (let i = 0; i < 14; i++) stone(e.x + rr(-14, 14), e.y + rr(-2, 6), rr(-150, 150), -rr(20, 230), c[i % 3], i % 3 ? 1 : 2); if (m === 'leaf' && SPR.leaf) for (let i = 0; i < 9; i++) V.parts.push({ k: 'leaf', n: 'leaf', x: e.x + rr(-18, 18), y: e.y + rr(-6, 6), vx: rr(-60, 60), vy: rr(-10, 26), p: rr(0, 6), t: 0, life: rr(1, 2) });
    if (m === 'crystal') for (let i = 0; i < 10; i++) px(e.x + rr(-16, 16), e.y + rr(-3, 5), rr(-90, 90), -rr(10, 130), i & 1 ? 230 : 217, rr(.3, .7), 260, { over: 1 });
    if (e.kind === 'veil') { anim('splash', e.x, e.y + 4, { over: 1 }); for (let i = 0; i < 16; i++) px(e.x + rr(-12, 12), e.y, rr(-90, 90), -rr(20, 120), 88 + i % 12, rr(.3, .7), 420, { over: 1 }); }
  }
  /* cracks that run out from the sword: [x, y, how far along], the same lines first as light, then as a dark mark in solid ground */
  function mark(x, y, k) {
    const pts = [], walk = (a, b, ang, n, deep, at) => { for (let i = 0; i < n; i++) { ang += rr(-.34, .34); a += Math.cos(ang); b += Math.sin(ang); if (b < -7) b = -7; pts.push([Math.round(a), Math.round(b), at + i]); if (deep && rr(0, 1) < .075) walk(a, b, ang + (rr(0, 1) < .5 ? -1 : 1) * rr(.6, 1.1), n * .4, deep - 1, at + i); } };
    for (const a of [.1, .55, 1.15, 1.95, 2.55, 3.04]) walk(0, 0, a + rr(-.12, .12), (a < .3 || a > 2.9 ? 26 : 17) + (a < .3 || a > 2.9 ? 30 : 17) * k * rr(.7, 1.2), 2, 0); if (marks.length > 7) marks.shift(); marks.push({ x: Math.round(x), y: Math.round(y), pts, t: 0, far: Math.max(...pts.map(p => p[2])) });
  }

  function onEvent(e) {
    const f = e.dir || S.face, C = ramp('s1');
    if (e.type === 'slamup') { st.tried = 1; for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283, r = rr(18, 30); px(S.x + Math.cos(a) * r, S.y - 18 + Math.sin(a) * r, -Math.cos(a) * r * 7.5, -Math.sin(a) * r * 7.5, i & 1 ? C + 1 : C + 2, .12, 0, { over: 1 }); } for (const d of [-1, 1]) puff(S.x + d * 4, S.y, d * rr(20, 50), rr(10, 30), 2.4, .3, 'moss'); }
    if (e.type === 'slamtop' && e.armed) V.parts.push({ k: 'star', x: S.x + f * 8, y: S.y - 30, r: 6, t: 0, life: .07, over: 1 });
    if (e.type === 'slamdive') { st.line = { x: S.x, y: S.y - 6, f, t: 0, end: -1, sword: S.blade.at === 'hand' && !(S.grab && S.grab.b >= 0) }; for (const d of [-1, 1]) for (let i = 0; i < 3; i++) puff(S.x + d * rr(2, 8), S.y - rr(0, 10), d * rr(30, 80), -rr(0, 20), rr(1.6, 3), .24, 'water'); }
    if (e.type === 'platbreak') { burst(e); V.stop = Math.max(V.stop, SLAMFX.THROUGH); kick(0, 4); st.shake = Math.max(st.shake, .1); }
    if (e.type === 'platgrow' || e.type === 'platback') { const p = e.i === undefined ? e : sim.PLATS[e.i]; const n = e.h ? Math.round((p.x1 - p.x0 + e.h) / 12) : 0; for (let i = 0; i < (e.type === 'platback' ? 5 : 9) + n; i++) px(rr(p.x0, p.x1), e.y + rr(-2, e.h || 6), rr(-8, 8), -rr(6, 30), e.material === 'crystal' ? 216 + i % 3 : e.material === 'wood' ? (e.h && i % 3 ? 213 + i % 2 : 19) : e.h && e.material === 'stone' ? 9 + i % 3 : 17 + i % 3, rr(.4, .9), -10); }
    if (e.type === 'slam') {
      const k = k01(e.power), x = e.x + f * (e.armed ? 9 : 5), water = e.surface === 'water', m = water ? 'water' : e.surface === 'wood' ? 'wood' : e.surface === 'stone' ? 'stone' : e.surface === 'crystal' ? 'crystal' : 'moss'; if (st.line) { st.line.end = 0; st.line.t = 0; }
      V.stop = Math.max(V.stop, mix(SLAMFX.STOP, k)); kick(0, mix(SLAMFX.KICK, k)); st.shake = SLAMFX.SHAKE[2] + .12 * k; st.big = mix(SLAMFX.SHAKE, k); st.front = { x: e.x, y: e.y, r: e.r, t: 0, l: S.slam.l, rr: S.slam.rr };
      if (solid(x, e.y + 2) === 1 && !water) mark(x, e.y, k); V.parts.push({ k: 'star', x, y: e.y - 3, r: 9 + 7 * k, t: 0, life: .09, over: 1 });
      for (let i = 0; i < 20 + 18 * k; i++) { const d = i & 1 ? 1 : -1, u = rr(.15, 1), v = (120 + 170 * k) * u * 1.6; puff(e.x + d * rr(4, 12), e.y - 1 - rr(0, 2), d * v, -rr(4, 34 + 50 * k) * (1.25 - u), rr(2, 3.4) + (2.6 + 3.6 * k) * rr(.3, 1), rr(.34, .52) + .26 * k, m); }
      if (water) { for (const d of [-16, 0, 16]) anim(d ? 'splash_small' : 'splash', e.x + d, e.y - 10, { over: 1, t: -Math.abs(d) * .003 }); drops(e.x, e.y - 14, 22, 190 + 90 * k); }
      else { const c = m === 'wood' ? [30, 31, 214] : m === 'stone' ? [9, 10, 11] : [211, 213, 10]; for (let i = 0; i < 10 + 12 * k; i++) { const d = rr(-1, 1), X = e.x + d * (14 + e.r * .8), y = ground(X, e.y); if (y !== null) stone(X, y - 1, d * 40, -rr(70, 130 + 130 * k) * (1.15 - Math.abs(d) * .5), c[i % 3], i % 3 ? 1 + (i & 1) : 3); } for (let i = 0; i < 6 + 6 * k; i++) px(x + rr(-3, 3), e.y - 2, rr(-130, 130), -rr(60, 240), i & 1 ? C : C + 1, rr(.12, .28), 300, { over: 1 }); }
    }
    if (e.type === 'slamsplash') { const k = k01(e.power), y = e.y, x = e.x; if (st.line) { st.line.end = 0; st.line.t = 0; } V.stop = Math.max(V.stop, .05); kick(0, 7); st.shake = .3; st.big = 2; for (const d of [-22, -11, 0, 11, 22]) anim(Math.abs(d) > 15 ? 'splash_small' : 'splash', x + d, y + 3, { over: 1, t: -Math.abs(d) * .004 }); for (const d of [-26, 0, 26]) anim('ripple', x + d, y + 6, { t: -Math.abs(d) * .005 }); drops(x, y, 46 + 20 * k, 330 + 90 * k); for (let i = 0; i < 14; i++) { const d = i & 1 ? 1 : -1; puff(x + d * rr(3, 14), y - 2, d * rr(40, 210), -rr(10, 90), rr(2, 5), rr(.3, .6), 'water'); } for (let i = 0; i < 34; i++) { const a = rr(-1, 1); stone(x + a * 11, y - 3, a * 120, -rr(140, 300 + 110 * k) * (1.15 - Math.abs(a) * .6), [24, 89, 91, 94][i & 3], i % 3 ? 2 : 3); } for (let i = 0; i < 9; i++) puff(x + rr(-6, 6), y - rr(0, 10), rr(-26, 26), -rr(120, 330), rr(2.5, 5), rr(.25, .45), 'water'); }
  }
  const drops = (x, y, n, v) => { for (let i = 0; i < n; i++) { const a = rr(-1, 1); px(x + a * 9, y, a * 130, -v * rr(.35, 1) * (1.1 - Math.abs(a) * .6), i % 5 ? 88 + i % 12 : 24, rr(.5, 1.1), 620, { over: 1 }); } };

  /* ---- each step ---- */
  function tick() {
    st.clock += DT; sync(); if (st.line) { const q = st.line; q.t += DT; if (q.end < 0) { q.x = S.x; if (S.slam.at !== 'dive') { q.end = 0; q.t = 0; } } else if (q.t > SLAMFX.LINE) st.line = null; } if (st.front && (st.front.t += DT) > SLAM.WAVE.T + .05) st.front = null;
    if (st.shake > 0) { st.shake -= DT; const a = Math.max(0, st.big * st.shake / .3); if (a > .5) kick(0, (Math.floor(st.clock * 30) & 1 ? 1 : -1) * a); }
    for (let i = puffs.length - 1; i >= 0; i--) { const c = puffs[i], k = 1 - 4.4 * DT; if ((c.t += DT) > c.life) { puffs.splice(i, 1); continue; } c.vx *= k; c.vy = c.vy * k - 12 * DT; const nx = c.x + c.vx * DT; if (solid(nx, c.y - 5) === 1) c.vx *= -.2; else c.x = nx; c.y += c.vy * DT; }
    for (let i = stones.length - 1; i >= 0; i--) { const b = stones[i]; b.t += DT; b.vy += 720 * DT; const nx = b.x + b.vx * DT, ny = b.y + b.vy * DT; if (solid(nx, b.y - 2) === 1) b.vx *= -.4; else b.x = nx; const y = b.vy > 0 ? ground(b.x, ny, 4, 1) : null; if (y !== null && y <= ny + 1 && b.n < 3) { b.y = y - 1; b.vy *= -.38; b.vx *= .6; b.n++; } else b.y = ny; const w = wet(b.x, b.y); if (b.t > b.life || (w !== null && b.vy > 0)) stones.splice(i, 1); }
    for (let i = pieces.length - 1; i >= 0; i--) {
      const b = pieces[i]; b.t += DT; if (b.t < 0) continue; if (b.lie) { if ((b.lie -= DT) <= 0) pieces.splice(i, 1); continue; } b.vy = Math.min(520, b.vy + 900 * DT); if ((b.at += DT) > Math.abs(b.spin) && b.n < 2) { b.at = 0; b.turn = (b.turn + (b.spin < 0 ? 3 : 1)) & 3; } const hh = (b.turn & 1 ? b.w : b.h) / 2, nx = b.x + b.vx * DT, ny = b.y + b.vy * DT; if (solid(nx, b.y) === 1) b.vx *= -.3; else b.x = nx;
      const w = wet(b.x, ny); if (w !== null) { anim('splash_small', b.x, w + 1, { over: 1 }); anim('ripple', b.x, w + 3); fx.emit('plip', { v: .8 }); pieces.splice(i, 1); continue; }
      if (b.vy > 0 && (solid(b.x, ny + hh - 2) === 1 || (b.t > .15 && solid(b.x, ny + hh - 2) === 2 && !solid(b.x, b.y + hh - 7)))) { const y = ground(b.x, ny + hh - 2, 8, 3); b.y = (y === null ? ny + hh : y) - hh + 1; b.n++; if (b.n > 1 || b.vy < 90) { b.lie = b.life; } else { if (b.vy > 200) { for (let q = 0; q < 3; q++) puff(b.x + rr(-5, 5), b.y + hh - 1, rr(-50, 50), -rr(4, 20), rr(1.6, 3), .35, b.m === 'leaf' ? 'leaf' : b.m); fx.emit('rubble', { material: b.m, x: b.x, v: clamp(b.vy / 500, .2, 1) }); } b.vy *= -.26; b.vx *= .5; } } else b.y = ny;
      if (b.y > H + 30) pieces.splice(i, 1);
    }
    for (let i = marks.length - 1; i >= 0; i--) if ((marks[i].t += DT) > SLAMFX.MARK) marks.splice(i, 1);
    // [one] a place of the level where it is useful for the first time: the sign stays while he stands there, until he has done it once
    const spot = !st.tried && V.started && !V.noHints && S.mode === 'play' && V.zoneT > 3.2 && (LV.signs || []).find(q => S.x > q.x0 && S.x < q.x1 && S.y > q.y - 90 && S.y < q.y + 4); if (spot) st.hint = .4; st.spot = spot && S.ground ? 1 : 0;
    // the first times he is in the air over something that breaks: a sign, until he has done it once
    if (st.hint > 0) st.hint -= DT; else if (!st.tried && V.started && !V.noHints && V.jumped && st.told < 4 && S.mode === 'play' && !S.ground && !S.slam.at && S.airT > .1 && sim.breakable(S.x, S.y, 96)) { st.hint = 2.4; st.told++; } if (st.tried) st.hint = 0;
  }

  /* ---- drawing ---- */
  function disc(x, y, r, c, u) { const vw = R.vw, vh = R.vh, fb = R.fb, q = Math.ceil(r), r2 = r * r + .4, gone = clamp((u - .15) / .85, 0, 1); x = Math.round(x); y = Math.round(y); for (let j = Math.max(-q, -y); j <= Math.min(q, vh - 1 - y); j++) for (let i = Math.max(-q, -x); i <= Math.min(q, vw - 1 - x); i++) { const d = i * i + j * j; if (d > r2 || (gone && B8[((y + j) & 7) * 8 + ((x + i) & 7)] < gone * (.5 + d / r2))) continue; const l = -(i * .6 + j) / r; fb[(y + j) * vw + x + i] = l > .78 && gone < .3 ? c[3] : l > .3 ? c[2] : l > -.75 || r < 3 ? c[1] : c[0]; } }
  function block(b, camx, camy) { const t = b.turn, w = t & 1 ? b.h : b.w, h = t & 1 ? b.w : b.h, x = Math.round(b.x - w / 2) - camx, y = Math.round(b.y - h / 2) - camy, fade = b.lie ? Math.min(1, b.lie / .5) : 1; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const [u, v] = t === 0 ? [i, j] : t === 1 ? [j, b.h - 1 - i] : t === 2 ? [b.w - 1 - i, b.h - 1 - j] : [b.w - 1 - j, i], c = b.px[v * b.w + u]; if (c !== 255 && (fade >= 1 || B8[(j & 7) * 8 + (i & 7)] < fade)) R.dot(x + i, y + j, c); } }
  /* a platform that is coming back: it thickens out of single dots, from its middle to its ends */
  function growing(camx, camy) { sim.PLATS.forEach((p, i) => { const g = S.gone[i]; if (LV.regrow && g > sim.GONE.GROW && p.x1 > camx - 20 && p.x0 < camx + R.vw + 20) promise(R, [[p.x0, p.x1, p.y, p.y]], camx, camy, st.clock, g, sim.GONE.FOR); if (!(g > 0 && g < sim.GONE.GROW) || p.x1 < camx - 20 || p.x0 > camx + R.vw + 20) return; const q = picture(i, p.what === 'log' ? sim.logX(LV.logs[p.n], S.t) : undefined), u = 1 - g / sim.GONE.GROW; if (q) for (let y = 0; y < q.h; y++) for (let x = 0; x < q.w; x++) { const v = q.px[y * q.w + x], X = q.x + x - camx, Y = q.y + y - camy; if (v !== 255 && B8[(Y & 7) * 8 + (X & 7)] < u * 1.9 - Math.abs(x / q.w - .5) * 1.8) R.dot(X, Y, v); } }); }
  function cracks(camx, camy) {
    const C = ramp('s1'); for (const m of marks) { const u = m.t / SLAMFX.LIGHT, light = u < 1, show = m.far * Math.min(1, u * 2.2 + .25), fade = Math.min(1, (SLAMFX.MARK - m.t) / 1.5); m.pts.forEach(([a, b, at], i) => { if (at > show) return; const x = m.x + a, y = m.y + b, s = solid(x, y); if (s !== 1) return; if (light) { R.dot(x - camx, y - camy, at < show * .5 ? C : C + 1); if (u < .6 && at < 8 && solid(x + 1, y) === 1) R.dot(x + 1 - camx, y - camy, C + 1); } else if (fade >= 1 || B8[(y & 7) * 8 + (x & 7)] < fade) { R.dot(x - camx, y - camy, m.t < .5 && at < 9 ? C + 3 : INK); if (i % 4 === 0 && solid(x + 1, y + 1) === 1) R.dot(x + 1 - camx, y + 1 - camy, 11); } }); }
  }
  function behind(camx, camy) {
    growing(camx, camy); cracks(camx, camy); for (const b of pieces) block(b, camx, camy);
    const q = st.line; if (q) { const C = ramp('s1'), x = Math.round(q.end < 0 ? S.x : q.x) - camx, y1 = Math.round(S.y) - camy - (q.sword ? 8 : 26), far = q.sword ? 9 : 5, dim = q.sword ? 0 : 1, u = q.end < 0 ? 0 : q.t / SLAMFX.LINE, y0 = Math.round(q.y - camy + (y1 - q.y + camy) * u * u); for (let y = y0; y < y1; y++) { const k = (y - y0) / Math.max(1, y1 - y0); if (y < 0 || y >= R.vh) continue; R.dot(x + q.f * far, y, (k > .45 ? C : C + 1) + dim); if (k > .25 && u < .5 && q.sword) R.dot(x + q.f * far - 1, y, k > .7 ? C + 1 : C + 2);      // without the sword in front of him only the wind beside his body
       if ((k > .5 || (y & 3) < 2) && u < .6) { if (k > .2) R.dot(x - q.f * 6, y, C + 2); if (k > .55) R.dot(x + q.f * 2, y, k > .8 ? C + 1 : C + 2); } } }
  }
  function before(camx, camy) {
    for (const c of puffs) { const u = c.t / c.life, r = c.r * (.55 + .8 * Math.sqrt(u)); disc(c.x - camx, c.y - camy, r, c.c, u); }
    for (const b of stones) { const x = Math.round(b.x) - camx, y = Math.round(b.y) - camy - b.s + 1; R.rect(x, y, b.s, b.s, b.c); if (b.s > 1) R.dot(x + b.s - 1, y + b.s - 1, 20); }
    const q = st.front; if (q) { const C = ramp('s1'), r = q.r * Math.min(1, (q.t + DT) / SLAM.WAVE.T), u = Math.min(1, q.t / (SLAM.WAVE.T + .05)), h = Math.round((11 - 7 * u)); for (const [d, far] of [[-1, q.l], [1, q.rr]]) { if (r > far + 4) continue; for (let j = 0; j < h; j++) { const X = q.x + d * (r - j * j * .14), y = ground(X, q.y, 10, 12); if (y === null) continue; R.dot(X - camx, y - 1 - j - camy, j < h * .5 ? C : C + 1); R.dot(X - d - camx, y - 1 - j - camy, j < h * .6 ? C + 1 : C + 2); if (j < 4) for (let i = 2; i < 12 - j * 2; i++) R.dot(X - d * i - camx, y - 1 - j - camy, C + 2 + (i > 6 ? 1 : 0)); } } }      // the front of the wave
  }
  /* the sign beside him: a key with an arrow down, and the board under it that breaks. On a phone the jump button glows at the same time */
  function hint() {
    if (st.hint <= 0 || S.mode !== 'play') return false; if (st.hint < .3 && (Math.floor(V.t * 30) & 1)) return true; const side = S.face > 0 ? -1 : 1, x = clamp(Math.round(S.x) - V.camx + side * 27, 12, R.vw - 13), b = (V.t % .9) / .9, down = b < .45 ? 0 : b < .6 ? 3 : 2, y = clamp(Math.round(S.y) - V.camy - 44, 26, R.vh - 40) + down, k = b < .55 ? 0 : Math.min(7, Math.round((b - .55) * 18));
    const first = st.spot && V.t % 1.8 < .9;                       // on the ground: first up, then down
    R.rect(x - 7, y, 15, 14, INK); R.rect(x - 6, y + 1, 13, 11, 9); R.rect(x - 6, y + 1, 13, 1, 11); R.rect(x - 5, y + 2, 11, 9, 7); ['...#...', '...#...', '...#...', '#######', '.#####.', '..###..', '...#...'].forEach((r, q) => [...r].forEach((c, n) => c === '#' && R.dot(x - 3 + n, y + 3 + (first ? 6 - q : q), CREAM))); if (first) return true;
    for (const d of [-1, 1]) { const X = x + (d < 0 ? -10 : 1) + d * (k >> 1), Y = y + 17 - down + k; R.rect(X - 1, Y - 1, 12, 5, INK); for (let n = 0; n < 10; n++) { const q = Math.round((d < 0 ? n : 9 - n) * k * .07); R.dot(X + n, Y + q, 19); R.dot(X + n, Y + 1 + q, 227); R.dot(X + n, Y + 2 + q, 213); } } return true;
  }
  function reset() { pieces.length = puffs.length = stones.length = marks.length = 0; st.line = st.front = null; st.shake = 0; st.hint = 0; sync(); }
  return { onEvent, tick, behind, before, hint, reset, st, pieces, get asks() { return st.hint > 0; } };
}
if (typeof module !== 'undefined') module.exports = { makeSlamView, readBreaks, SLAMFX };
