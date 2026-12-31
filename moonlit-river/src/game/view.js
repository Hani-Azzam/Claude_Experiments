/* What the player sees: camera, fox poses, small lives, particles, lettering. Advances with the simulation (120 a second),
   uses its own seeded dice, and never changes the rules. Reports small extra sounds through emit(). */
const FALLS = [[98, 226, 1, .75], [346, 262, .5, .3], [446, 262, .5, .35], [952, 262, .5, .3], [1310, 252, .7, .4], [1564, 240, 2, 1], [2126, 250, .8, .5], [3340, 280, 2, .9], [3430, 280, 2, 1], [3560, 280, 2, 1], [3820, 280, 2, .9], [3950, 280, 2, .9]];

function makeView(sim, R, A, SPR, emit) {
  const S = sim.S, LV = sim.LV, TAU = Math.PI * 2, clamp = (v, a, b) => v < a ? a : v > b ? b : v, ease = u => u < 0 ? 0 : u > 1 ? 1 : u * u * (3 - 2 * u);
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, rr = (a, b) => a + (b - a) * rnd();
  const V = { t: 0, camx: 0, camy: 0, s: 0, look: 0, fy: 0, parts: [], anim: 'sit', frame: 0, runP: 0, lastStep: -1, ref: 232, title: 1, titleFade: 1, hud: 0, hudPop: 9, zoneT: 99, zoneName: '', glow: 0, flare: 0, rings: [], shake: 0, wetFx: 0, touch: false, moved: 0, jumped: 0, resultsT: 0, safe: { l: 0, r: 0, t: 0, b: 0 }, button: null, hintK: 0, restLook: 0 };
  const frogs = LV.ambient.filter(a => a.kind === 'frog').map(a => ({ x: a.x, y: a.y, hx: a.x, hy: a.y, st: 0, t: rr(0, 3), fl: false }));
  const others = LV.ambient.filter(a => a.kind !== 'frog'), wide = () => R.vw > R.vh * 1.05;
  const surfaceY = x => { const w = LV.water.find(w => x >= w.x0 && x <= w.x1); return w ? w.y + 2 : 268; };

  // ---- particles ----------------------------------------------------------------------------------------------
  const anim = (n, x, y, o) => V.parts.push(Object.assign({ k: 'anim', n, x, y, t: 0 }, o));
  const px = (x, y, vx, vy, c, life, g = 300, o) => V.parts.push(Object.assign({ k: 'px', x, y, vx, vy, c, life, g, t: 0 }, o));
  const drops = (x, y, n, v, sp = 40) => { for (let i = 0; i < n; i++) px(x + rr(-5, 5), y - rr(0, 3), rr(-sp, sp), -rr(v * .4, v), MIST + Math.floor(rr(0, 12)), rr(.35, .7), 420); };

  function onEvent(e) {
    const f = S.face;
    if (e.type === 'jump') { anim('dust', S.x - f * 3, S.y + 1); if (e.surface === 'water') drops(S.x, S.y - 4, 8, 90); if (!V.jumped) V.jumped = 1; }
    if (e.type === 'land' && e.v > 110) { if (e.surface === 'water') anim('splash_small', S.x, S.y - 3, { over: 1 }); else { anim('dust', S.x, S.y + 1); if (e.v > 215) for (let i = 0; i < 5; i++) px(S.x + rr(-6, 6), S.y - 1, rr(-34, 34), -rr(20, 60), e.surface === 'crystal' ? 217 : 18, rr(.25, .5)); } if (e.surface === 'crystal') anim('sparkle', S.x, S.y + 2); if (e.kind === 4 || e.kind === 5) anim('ripple', S.x, S.y + 8); }
    if (e.type === 'turn') anim('dust', S.x + f * -4, S.y + 1);
    if (e.type === 'splash') { if (e.big) { anim('splash', S.x, e.y + 3, { over: 1 }); anim('ripple', S.x, e.y + 5); drops(S.x, e.y, 16, 150, 60); } else { anim('splash_small', S.x, S.y - 3, { over: 1 }); drops(S.x, S.y - 4, 7, 90); } V.wetFx = 1; }
    if (e.type === 'underfall') { drops(S.x, S.y - 14, 12, 80, 60); V.wetFx = 1; }
    if (e.type === 'petal') { anim('sparkle', e.x, e.y, { over: 1 }); for (let i = 0; i < 6; i++) { const a = i / 6 * TAU; px(e.x, e.y, Math.cos(a) * 34, Math.sin(a) * 34 - 8, 230 + i % 3, .5, 20); } V.hudPop = 0; }
    if (e.type === 'secret') { anim('sparkle_gold', e.x - 8, e.y - 6, { over: 1 }); anim('sparkle_gold', e.x + 9, e.y - 3, { over: 1, t: -.12 }); anim('sparkle_gold', e.x, e.y + 8, { over: 1, t: -.24 }); say('A hidden place'); }
    if (e.type === 'lantern') { V.glow = 1; V.flare = Math.max(V.flare, .8); V.rings.push({ x: e.x, y: e.y - 26, r: 0 }); for (let i = 0; i < 4; i++) anim('sparkle_gold', e.x + [0, -11, 12, 2][i], e.y - 28 + [0, 3, -4, -13][i], { t: -.12 * i, over: 1 }); for (let i = 0; i < 12; i++) px(e.x + rr(-3, 3), e.y - 26, rr(-22, 22), -rr(10, 46), 196 + i % 6, rr(.6, 1.3), 24); }
    if (e.type === 'checkpoint') V.glow = Math.max(V.glow, .5);
    if (e.type === 'zone') say(LV.zones[e.id - 1].name);
    if (e.type === 'lilysink' || e.type === 'lilyback') anim('ripple', e.x, e.y + 8);
    if (e.type === 'respawn') { V.wetFx = 1; snap(); V.shake = .55; }
    if (e.type === 'bump') px(S.x, S.y - 13, 0, 20, 21, .3);
  }
  const say = s => { V.zoneName = s; V.zoneT = 0; };

  // ---- camera -------------------------------------------------------------------------------------------------
  const wantS = () => { if (S.mode === 'end') return (wide() ? .44 : .40) * R.vw - (LV.goal.x - 34 - S.x) * 0; const k = wide() ? 36 : 30; return (wide() ? .42 : .4) * R.vw - k * V.look; };
  function wantY() {
    const free = 320 - R.vh; if (free <= 0) return 0;
    if (S.ground && Math.abs(S.foot - V.ref) > 11) V.ref = S.foot; let y = clamp(V.ref - .674 * R.vh, 0, free);        // small steps do not move the camera
    const w = clamp((310 - S.x) / 80, 0, 1); y = y * (1 - ease(w)) + .6 * free * ease(w);
    const top = Math.min(46, R.vh * .25), bot = Math.min(50, R.vh * .27);
    if (!S.ground || S.mode === 'lost') { if (S.y - y < top) y = S.y - top; if (S.y - y > R.vh - bot * .8) y = S.y - R.vh + bot * .8; }
    return clamp(y, 0, free);
  }
  function snap() { V.look = .6; V.ref = S.foot; V.s = wantS(); V.fy = wantY(); V.lastX = S.x; place(); }
  function place() { V.camx = clamp(Math.floor(S.x + .5) - Math.round(V.s), 0, sim.LV.w - R.vw); V.camy = clamp(Math.round(V.fy), 0, Math.max(0, 320 - R.vh)); }
  function camera() {
    const dx = S.x - V.lastX; V.lastX = S.x;
    const going = S.moveT > .15 || (!S.ground && Math.abs(S.vx) > 50);
    if (going) V.look += (S.face - V.look) * 1.7 * DT;
    V.s += dx * .35; const d = wantS() - V.s, z = 2; if (Math.abs(d) > z) V.s += (d - Math.sign(d) * z) * (S.mode === 'end' ? 2 : 5) * DT;
    V.s = clamp(V.s, 24, R.vw - 30);
    const dy = wantY() - V.fy, fast = dy > 0 && S.vy > 120 ? 8 : 3.4; if (Math.abs(dy) > .5) V.fy += dy * fast * DT;
    place();
  }

  // ---- the fox's pose -----------------------------------------------------------------------------------------
  function pose() {
    const set = (a, ms) => { if (V.anim !== a) { V.anim = a; V.frame = 0; V.at = 0; } else V.at += DT; V.frame = Math.floor(V.at * 1000 / (ms || SPR['fox_' + a].ms)); };
    if (V.title > 0 && !V.started) return set('sit');
    if (V.shake > 0) { V.shake -= DT; if (V.shake <= 0) V.wetFx = 0; if (S.ground && Math.abs(S.vx) < 5) { if (rnd() < .12) drops(S.x, S.y - 9, 1, 90, 90); return set('shake'); } V.shake = 0; }
    if (S.mode === 'end' && S.ground && Math.abs(S.vx) < 2) { const E = S.modeT; return E < 2.5 ? set('idle') : E < 4.4 ? set('celebrate') : E < 7 ? set('lookup') : set('sit'); }
    if (!S.ground) {
      if (S.vy < -70 || S.jumpT < .1) return set('jump'); if (S.vy < 62) return set('apex'); return set('fall');
    }
    if (S.turnT < .07) return set('turn');
    const sp = Math.abs(S.vx);
    if (S.landT < (sp > 20 ? .06 : .13) && S.landV > 120) return set('land');
    if (sp > 10) {
      if (V.anim !== 'run') { V.anim = 'run'; V.runP = 1; V.lastStep = -1; } V.runP += sp * DT / 6.0; const f = Math.floor(V.runP) % 8; V.frame = f;
      if ((f === 1 || f === 5) && f !== V.lastStep) { emit('step', { surface: sim.surface(), n: S.standing, a: f }); if (sim.surface() === 'water') anim('splash_small', S.x + S.face * 4, S.y - 3, { over: 1 }); }
      V.lastStep = f; return;
    }
    if (V.wetFx && S.stillT > .45 && !S.inWater) { V.shake = .72; emit('shake'); return set('shake'); }
    if (S.stillT < 4) return set('idle');
    return set(S.stillT % 14 < 9 ? 'sit' : 'lookup');
  }

  // ---- life ---------------------------------------------------------------------------------------------------
  function life() {
    const mid = V.camx + R.vw / 2, near = (x, m = 60) => x > V.camx - m && x < V.camx + R.vw + m, vol = x => clamp(1 - Math.abs(x - mid) / R.vw, 0, 1);
    for (const g of frogs) {
      g.t += DT;
      if (g.st === 0) { if (g.t > g.next || !g.next) { if (g.next && near(g.x, 0) && rnd() < .6) emit('ribbit', { v: vol(g.x) }); g.next = g.t + rr(3, 8); } if (Math.abs(S.x - g.x) < 36 && Math.abs(S.y - g.y) < 40 && V.started) { g.st = 1; g.t = 0; g.dir = S.x < g.x ? 1 : -1; g.fl = g.dir < 0; g.x0 = g.x; g.y0 = g.y; emit('ribbit', { v: 1 }); } }
      else if (g.st === 1) { const u = g.t / .62, tx = 34, ty = surfaceY(g.x0 + g.dir * tx) + 6; g.x = g.x0 + g.dir * tx * u; g.y = g.y0 + (ty - g.y0) * u - 26 * 4 * u * (1 - u) * .8; if (u >= 1) { g.st = 2; g.t = 0; anim('splash_small', g.x, ty - 1, { over: 1 }); anim('ripple', g.x, ty); emit('plip', { v: vol(g.x) }); } }
      else if (g.t > 9 && Math.abs(S.x - g.hx) > 150) { g.st = 0; g.t = 0; g.x = g.hx; g.y = g.hy; }
    }
    for (const a of others) if (a.kind === 'fish' && near(a.x)) { const p = (V.t + a.x * .01) % a.period, q = (V.t - DT + a.x * .01) % a.period; for (const T of [0, .8]) if (p >= T && (q < T || q > p)) { const w = surfaceY(a.x); anim('splash_small', a.x + T * 22, w + 1); anim('ripple', a.x + T * 22, w + 2); emit('plip', { v: .7 * vol(a.x) }); } }
    for (const a of others) if (a.kind === 'owl' && near(a.x, 20) && V.started && rnd() < DT / 8) emit('hoot', { v: vol(a.x) });
    // wind carries leaves through the pines, blossoms fall by the shrine, drops fall in the cavern
    if (V.parts.length < 260) {
      if (mid > 2330 && mid < 3200 && rnd() < DT * 3.2) V.parts.push({ k: 'leaf', n: 'leaf', x: V.camx - 6 + rr(0, R.vw * .8), y: V.camy + rr(-4, R.vh * .6), vx: rr(34, 60), vy: rr(8, 18), p: rr(0, 6), t: 0, life: 6 });
      if (mid > 4430 && rnd() < DT * (S.mode === 'end' ? 9 : 3)) V.parts.push({ k: 'leaf', n: 'blossom_leaf', x: rr(4600, 4800), y: rr(120, 175), vx: rr(-24, -8), vy: rr(12, 22), p: rr(0, 6), t: 0, life: 6 });
      if (mid > 1600 && mid < 2260 && rnd() < DT * 1.5) { const x = Math.floor(V.camx + rr(0, R.vw)); let y = 20; while (y < 200 && sim.GRID[y * LV.w + x] === 1) y++; if (y > 30 && x > 1640 && x < 2290) V.parts.push({ k: 'drip', x, y, vy: 0, t: 0, life: 4 }); }
      if (S.wind && S.wind.kind === 'fall' && rnd() < DT * 40) px(S.x + rr(-7, 7), S.y - 13, rr(-50, 50), -rr(10, 60), MIST + Math.floor(rr(0, 12)), .4, 420, { over: 1 });
      if (S.wind && S.wind.kind === 'updraft' && rnd() < DT * 14) px(S.x + rr(-10, 10), S.y + rr(0, 10), 0, -rr(90, 140), 11, .45, 0);
    }
    for (let i = V.parts.length - 1; i >= 0; i--) {
      const p = V.parts[i]; p.t += DT; let dead = false;
      if (p.k === 'anim') dead = p.t * 1000 / SPR[p.n].ms >= SPR[p.n].frames.length;
      else if (p.k === 'px') { p.x += p.vx * DT; p.y += p.vy * DT; p.vy += p.g * DT; dead = p.t > p.life; }
      else if (p.k === 'leaf') { p.x += (p.vx + 14 * Math.sin(V.t * 1.3 + p.p)) * DT; p.y += (p.vy + 10 * Math.sin(p.t * 2.4 + p.p)) * DT; dead = p.t > p.life; }
      else if (p.k === 'drip') { p.vy = Math.min(240, p.vy + 420 * DT); const y0 = p.y; p.y += p.vy * DT; const xi = Math.floor(p.x); for (let y = Math.floor(y0); y <= p.y; y++) if (y > 60 && y < 320 && y > y0 && (sim.GRID[y * LV.w + xi] || (xi > 1904 && xi < 2140 && y > 264))) { anim(sim.GRID[y * LV.w + xi] ? 'splash_small' : 'ripple', p.x, y); emit('drip', { v: vol(p.x) }); dead = true; break; } dead = dead || p.t > p.life; }
      if (dead) V.parts.splice(i, 1);
    }
    for (let i = V.rings.length - 1; i >= 0; i--) { V.rings[i].r += 150 * DT; if (V.rings[i].r > 230) V.rings.splice(i, 1); }
  }

  function tick() {
    V.t += DT; if (V.started) for (const e of S.events) onEvent(e);
    V.glow = Math.max(0, V.glow - DT * .5); const end = S.mode === 'end' ? ease((S.modeT - 1.6) / 2.5) : 0; V.flare = Math.max(end, V.flare - DT * .32);
    V.hudPop += DT; V.zoneT += DT; if (V.started) { V.titleFade = Math.max(0, V.titleFade - DT * 1.6); V.hud = Math.min(1, V.hud + DT * .8); if (Math.abs(S.vx) > 20) V.moved = 1; }
    V.resultsT = S.mode === 'end' && S.modeT > sim.END_RESULTS ? V.resultsT + DT : 0;
    pose(); life(); camera();
  }
  function start() { V.started = true; V.zoneT = -.7; V.zoneName = LV.zones[S.zone - 1].name; }
  function reset() { seed = 7; Object.assign(V, { parts: [], rings: [], started: false, titleFade: 1, title: 1, hud: 0, zoneT: 99, glow: 0, flare: 0, shake: 0, wetFx: 0, resultsT: 0, anim: 'sit', at: 0, moved: 0, jumped: 0 }); for (const g of frogs) { g.x = g.hx; g.y = g.hy; g.st = 0; } snap(); }

  // ---- picture ------------------------------------------------------------------------------------------------
  function draw() {
    const { camx, camy } = V, vw = R.vw, vh = R.vh, L = A.layers, X = x => x - camx, Y = y => y - camy, T = V.t, cx = camx + vw / 2, vis = (x, m = 50) => x > camx - m && x < camx + vw + m;
    const E = S.mode === 'end' ? S.modeT : 0;
    R.sky(L.sky, ...R.off('sky', camx, camy));
    // now and then a shooting star
    const sn = Math.floor(T / 11), su = (T - sn * 11 - 2) / .55; if (su > 0 && su < 1) { const a = (sn * 97 + 31) % vw, b = 6 + (sn * 53) % Math.floor(vh * .18); for (let i = 0; i < 9; i++) { const u = su - i * .035; if (u > 0) R.dot(a + u * 74, b + u * 24, i < 2 ? CREAM : i < 5 ? 26 : 27); } }
    const [mr, mx, my] = R.moonAt(cx), r = clamp(Math.round(mr), 12, 48), mX = Math.round(mx), mY = Math.round(my);
    if (E > 2.5) { const a = ease((E - 3) / 3); for (let y = Math.max(0, mY - 100); y < Math.min(vh, mY + 100); y++) for (let x = Math.max(0, mX - 100); x < Math.min(vw, mX + 100); x++) { const dx = x - mX, dy = y - mY, d = Math.sqrt(dx * dx + dy * dy); if (d < r) continue; const ray = .5 + .5 * Math.sin(Math.atan2(dy, dx) * 14 + T * .5), k = (1 - (d - r) / 52) * a * (.35 + .4 * ray); if (k > B8[(y & 7) * 8 + (x & 7)]) R.fb[y * vw + x] = d < r * 1.35 ? 26 : 27; } }
    R.put('moon_' + r, mX, mY);
    for (const k of ['far', 'hills', 'mid']) R.layer(L[k], ...R.off(k, camx, camy));
    R.layer(L.world, camx, camy);
    LV.lanterns.forEach((l, i) => { if (S.lit[i] && vis(l.x, 80)) { const age = S.t - S.litAt[i]; R.light(L.world, camx, camy, { x: l.x, y: l.y - 26, r: (i ? 68 : 58) * ease(age * 1.4) + 1.5 * Math.sin(T * 9 + i), a: i ? 1.05 : .55 }); } });
    for (const g of V.rings) R.light(L.world, camx, camy, { x: g.x, y: g.y, r: g.r + 28, ring: g.r, a: 1.5 * (1 - g.r / 230) });
    if (camx + vw > 4060 && mr >= 30) R.path(`moonpath_${mr < 36 ? 32 : mr < 44 ? 40 : 48}`, mX, Y(227), 4060 - camx);

    // shrine
    const gx = LV.goal.gate.x, gy = LV.goal.gate.y;
    if (vis(gx, 80)) {
      const gf = E > .8 ? Math.floor((E - .8) / .11) : -1;
      if (gf >= 11) R.put('gate_rays', X(gx), Y(gy), Math.floor(T * 1000 / 140), false, { fade: ease((E - 2) / 1.2) });
      if (gf < 0) R.put('gate_closed', X(gx), Y(gy)); else R.put(gf < 14 ? 'gate_opening' : 'gate_open', X(gx), Y(gy), gf < 14 ? gf : 0);
      if (E > 2.6) { let n = 0; for (let i = 0; i < 8; i++) if (S.lit[i]) { const u = ease((E - 2.8 - n * .22) / 3); n++; if (u <= 0) continue; const lx = 4572 - n * 21 - u * 14 + 2 * Math.sin(T * .8 + i), ly = 262 + (i * 5) % 11 + Math.round(.6 * Math.sin(T * 1.7 + i * 2)); if (vis(lx, 5)) { const q = (a, b, c) => R.dot(X(lx) + a, Y(ly) + b, c); for (let a = -1; a < 2; a++) { q(a, -3, 11); q(a, -2, 196 + (i + a + 6) % 6); q(a, -1, 198 + (i + a + 4) % 4); q(a, 0, 29); } for (let b = 2; b < 9; b += 2) { q((b & 2) - 1, b, 197); q((b & 2), b, 199); if (b < 5) q((b & 2) - 2, b, 204); } } } }
    }
    LV.lanterns.forEach((l, i) => {
      if (!vis(l.x)) return; const age = S.t - S.litAt[i]; R.put(!S.lit[i] ? 'lantern_off' : age < .4 ? 'lantern_ignite' : 'lantern_on', X(l.x), Y(l.y), age < .4 ? Math.floor(age / .08) : 0);
      if (S.lit[i]) for (let j = 0; j < 9; j++) { if (j > 2 && age > 7) break; const out = 90 * Math.exp(-age * 1.7) + (j > 2 && age > 4 ? (age - 4) * 26 : 0), ra = 12 + j % 3 * 4 + out, a = T * (1.1 + j * .13) + j * 2.3; glowfly(X(l.x) + ra * Math.cos(a), Y(l.y - 26) + ra * .62 * Math.sin(a * 1.13), j % 4 === 1 || Math.sin(T * 2 + j * 2) < -.5 ? 1 : 2); }
    });
    LV.moonstones.forEach((s, i) => {
      const xm = s.x + (s.w >> 1), N = s.w === 26 ? 'moonstone' : 'moonstone_' + s.w; if (!vis(xm)) return; const y = Y(s.y); let on = sim.stoneOn(i, S.t), into = 9, left = 9;
      if (s.phase !== null) { const p = ((S.t / s.period + s.phase) % 1) * s.period; into = p; left = s.on - p; if (!on) { const back = s.period - p; if (back < .24) return R.put(N + '_appear', X(xm), y, Math.floor((.24 - back) / .06)); } }
      else { const age = S.t - S.litAt[+s.lantern.slice(1)]; if (age > .2 && age < .5) return R.put(N + '_appear', X(xm), y, Math.floor((age - .2) / .075)); }
      if (!on) return R.put(N + '_off', X(xm), y);
      if (left < s.warn) return R.put(N + '_warn', X(xm), y, Math.floor((s.warn - left) / (left > .4 ? .14 : .08)));
      R.put(N + '_halo', X(xm), y, 0, false, { only: R.isBack }); R.put(N, X(xm), y);
      if (into < .16) R.put('sparkle', X(xm), y + 2, Math.floor(into / .05));
    });
    LV.lilies.forEach((l, i) => { if (!vis(l.x)) return; const q = S.lilies[i], lx = l.x + (l.w >> 1); if (q.gone > 0) { const u = l.back_after - q.gone; if (u < .44) R.put('lily_sink', X(lx), Y(l.y), Math.floor(u / .11)); else if (q.gone < .33) R.put('lily_sink', X(lx), Y(l.y), Math.floor(q.gone / .11)); } else R.put('lily', X(lx), Y(l.y) + (q.load > .55 ? (Math.floor(T * 16) & 1) : 0), Math.floor(T / .3)); });
    for (const l of LV.logs) { const x = sim.logX(l, S.t); if (vis(x)) R.put('log', X(Math.floor(x + .5)), Y(l.y), Math.floor(T / .32)); }
    sim.PETALS.forEach((p, i) => { if (!S.petals[i] && vis(p.x, 10)) R.put('petal', X(p.x), Y(p.y) + Math.round(1.4 * Math.sin(T * 2.6 + i)), Math.floor(T / .11) + i); });
    for (const w of LV.wind) if (w.kind === 'updraft' && vis(w.x0)) for (let k = 0; k < 5; k++) { const yy = w.y1 - ((T * 100 + k * 61) % (w.y1 - w.y0)), xx = w.x0 + 6 + (k * 17) % (w.x1 - w.x0 - 10); R.put('updraft', X(xx), Y(yy), Math.floor(T / .07) + k, false, { fade: Math.min(1, (yy - w.y0) / 40) }); if (k & 1) R.put('leaf', X(xx) + 6 * Math.sin(yy * .07), Y(yy) - 9, Math.floor(T / .11) + k); }
    others.forEach((a, i) => {
      if (!vis(a.x, 30)) return;
      if (a.kind === 'owl') { const d = S.x - a.x, close = Math.abs(d) < 60; R.put('owl', X(a.x), Y(a.y), close ? (Math.floor(T * 2) % 7 === 0 ? 3 : 0) : Math.floor(T / .42), false); }
      if (a.kind === 'moth') R.put('moth', X(a.x) + a.r * Math.cos(T * 1.7 + i), Y(a.y) + a.r * .5 * Math.sin(T * 3.1 + i), Math.floor(T / .09));
      if (a.kind === 'fish') { const p = (T + a.x * .01) % a.period / .8; if (p < 1) { const w = surfaceY(a.x); R.put('fish', X(a.x) + p * 18, Y(w) - 34 * 4 * p * (1 - p) + 4, p < .36 ? 0 : p < .64 ? 1 : 2, false, { cut: Y(w) + 1 }); } }
    });
    for (const g of frogs) if (g.st < 2 && vis(g.x)) R.put(g.st ? 'frog_jump' : 'frog', X(g.x), Y(g.y), Math.floor(T / .38), g.fl);
    LV.fireflies.forEach((a, i) => { if (!vis(a.x, 30)) return; const k = (T * .35 + i * .37) % 1; let x = a.x + a.r * Math.cos(T * .5 + i * 2.1), y = a.y + a.r * .6 * Math.sin(T * .8 + i * 1.3); if (E > 3) { const u = ease((E - 3) / 4); y -= u * (40 + i % 5 * 14); } glowfly(X(x), Y(y), k < .5 ? 2 : k < .62 || k > .9 ? 1 : 0); });
    parts(0);

    // the fox
    if (S.mode !== 'lost' || S.modeT > .85) {
      const y = Y(S.y), o = S.inWater ? { cut: Math.round(y) - 4 } : null; R.put('fox_' + V.anim, X(Math.floor(S.x + .5)), y, V.frame, S.face < 0, o);
      if (S.inWater) { const q = Math.floor(T * 5) & 1; for (let i = -9; i < 10; i++) if ((i + 20 + q) % 5 < 3) R.dot(X(S.x) + i, y - 4 + (Math.abs(i) > 6 ? 1 : 0), MIST + (i + 12) % 12); }
    }
    parts(1);
    R.layer(L.front, camx, camy); R.layer(L.fg, ...R.off('fg', camx, camy)); if (R.fh > vh) { R.fb.fill(INK, vh * vw); R.layer(L.bank, R.off('fg', camx, camy)[0], -296, R.fh); }

    // the petals found return to the moon
    if (E > 2.4) { let n = 0; for (let i = 0; i < S.petals.length; i++) if (S.petals[i]) { const u = (E - 2.7 - n * .07) / 2.1; n++; if (u <= 0 || u >= 1) continue; const a = ease(u), x0 = X(gx), y0 = Y(gy - 40), w = Math.sin(u * Math.PI), an = i * 2.4 + u * 5; R.put('petal', x0 + (mX - x0) * a + Math.cos(an) * 34 * w, y0 + (mY - y0) * a + Math.sin(an) * 22 * w, Math.floor(T / .09) + i); } }
    if (S.mode === 'lost') { const m = S.modeT, x = X(S.x), y = Y(Math.min(S.y, 300)) - 8, big = Math.hypot(vw, vh) * .75; if (m > .3) R.iris(x, y, m < .85 ? big * (1 - ease((m - .3) / .5)) - 18 : big * ease((m - .85) / .4) - 18); }
    lettering(E);
    return { pal: R.palette(cx, T * 1000, V.glow, V.flare) };
  }
  /* a firefly: 253 and 254 are its two dimmer greens */
  const glowfly = (x, y, l) => { x = Math.round(x); y = Math.round(y); if (l === 2) { R.dot(x - 1, y, 254); R.dot(x + 1, y, 254); R.dot(x, y - 1, 254); R.dot(x, y + 1, 254); R.dot(x, y, 33); } else R.dot(x, y, l ? 253 : 254); };
  function parts(over) {
    for (const p of V.parts) { if ((p.over || 0) !== over || p.t < 0) continue; const x = p.x - V.camx, y = p.y - V.camy; if (p.k === 'anim') R.put(p.n, x, y, Math.floor(p.t * 1000 / SPR[p.n].ms)); else if (p.k === 'leaf') R.put(p.n, x, y, Math.floor(p.t / .11), false, { fade: Math.min(1, p.t * 3, (p.life - p.t) * 2) }); else if (p.k === 'drip') { R.dot(x, y, 88); R.dot(x, y - 1, 92); } else if (p.t < p.life * .7 || B8[(p.x * 7 | 0) & 63] < .5) R.dot(x, y, p.c); }
  }

  // ---- lettering ----------------------------------------------------------------------------------------------
  function logo(cx, y, fade) {
    const s1 = 'Down the', s2 = 'Moonlit River', w = textW(s2, LOGO, 1), x = Math.round(cx - w / 2), ok = (a, b) => fade >= 1 || B8[(b & 7) * 8 + (a & 7)] < fade;
    R.text(s1, x + 3, y, CREAM2, { fade }); const x1 = x + textW(s1) + 8; for (let i = 0; i < w - textW(s1) - 12; i++) if (ok(x1 + i, y + 5) && (i % 3 < 2)) R.dot(x1 + i, y + 5, 27);
    const y2 = y + 12; eachPixel(s2, x, y2, (a, b) => { for (let j = -1; j < 3; j++) for (let i = -1; i < 2; i++) if (ok(a + i, b + j)) R.dot(a + i, b + j, INK); }, LOGO, 1);
    eachPixel(s2, x, y2, (a, b, r) => { if (ok(a, b)) R.dot(a, b, r < 6 ? CREAM : r < 9 ? (B8[(b & 7) * 8 + (a & 7)] < (r - 5) / 4 ? CREAM2 : CREAM) : r < 12 ? (B8[(b & 7) * 8 + (a & 7)] < (r - 8) / 4 ? CREAM3 : CREAM2) : CREAM3); }, LOGO, 1);
    eachPixel(s2, x, y2, (a, b, r) => { const d = 13 - r; if (d > 7) return; const yy = y2 + 16 + d, sx = d < 3 ? 0 : Math.round(Math.sin(V.t * 1.7 + d * .9) * .8); if (d < 5 || B8[(yy & 7) * 8 + (a & 7)] < (1.25 - d * .13)) if (ok(a, yy)) R.dot(a + sx, yy, [10, 10, 10, 9, 9, 9, 8, 8][d]); }, LOGO, 1);   // the name mirrored in still water
    for (let i = 0; i < w + 14; i++) { const e = Math.min(i, w + 13 - i) / 14; if (B8[(i * 3) & 7] < e && ok(x - 7 + i, y2 + 15)) R.dot(x - 7 + i, y2 + 15, 72 + ((i >> 2) + 40) % 16); }
  }
  function lettering(E) {
    const vw = R.vw, vh = R.vh, s = V.safe, w = wide();
    if (V.titleFade > 0) {
      const cx = w ? Math.round(Math.max(vw * .5 + 34, 200)) : vw >> 1, y = Math.max(s.t + 6, w ? Math.round(vh * .26) : 8); logo(cx, y, V.titleFade);
      if (!V.started && V.t % 1.6 < 1.15) R.text(V.touch ? 'Tap to begin' : 'Press any key', cx, w ? y + 52 : vh - 28, CREAM, { center: true });
    }
    if (V.hud > 0 && S.mode !== 'end') {
      const x = s.l + 5, y = s.t + 4 - Math.round((1 - ease(V.hud)) * 20), pop = V.hudPop < .5; R.put('petal', x + 6, y + 6 - (pop ? Math.round(3 * Math.sin(V.hudPop / .5 * Math.PI)) : 0), pop ? Math.floor(V.hudPop / .06) : 0);
      const n = String(S.petalCount); R.text(n, x + 15, y + 3, pop ? 230 : CREAM); R.text('/' + S.petals.length, x + 17 + textW(n), y + 3, 26);
    }
    if (V.zoneT < 3.4 && V.zoneT > 0) {
      const f = Math.min(1, V.zoneT * 2.2, (3.4 - V.zoneT) * 1.8), y = s.t + (w ? Math.round(vh * .17) : 21), tw = textW(V.zoneName), cx = !w ? vw >> 1 : R.moonAt(V.camx + vw / 2)[1] > vw * .385 ? Math.max(s.l + 30 + (tw >> 1), Math.round(vw * .22)) : Math.round(vw * .7); R.text(V.zoneName, cx, y, CREAM, { center: true, fade: f });
      const k = Math.round(ease(V.zoneT * 1.1) * 22); for (const d of [-1, 1]) for (let i = 0; i < k; i++) { const xx = cx + d * ((tw >> 1) + 6 + i); if (B8[((y + 3) & 7) * 8 + (xx & 7)] < f * (1 - i / 30)) { R.dot(xx, y + 4, INK); R.dot(xx, y + 3, i === 0 ? CREAM : 26); } }
    }
    if (V.started && !V.touch && S.mode === 'play') {               // small key hints beside the fox, only until used
      const hx = Math.round(S.x) - V.camx, hy = Math.round(S.y) - V.camy - 40, key = (x, y, g) => { R.rect(x, y, 13, 12, INK); R.rect(x + 1, y + 1, 11, 9, 9); R.rect(x + 1, y + 1, 11, 1, 11); R.rect(x + 2, y + 2, 9, 7, 7); g.forEach((r, j) => [...r].forEach((c, i) => c === '#' && R.dot(x + 4 + i, y + 3 + j, CREAM))); };
      if (!V.moved && V.zoneT > .4 && S.petalCount === 0) { const b = V.t % 1 < .5 ? 0 : 1; key(hx - 14, hy, ['..#..', '.##..', '#####', '.##..', '..#..']); key(hx + 2, hy - b, ['..#..', '..##.', '#####', '..##.', '..#..']); }
      else if (!V.jumped && S.x > 60) { const b = V.t % .8 < .4 ? 0 : 1; key(hx - 6, hy - b, ['..#..', '.###.', '#####', '..#..', '..#..']); }
    }
    V.button = null;
    if (V.resultsT > 0) {
      const u = ease(V.resultsT * 1.6), pw = 128, ph = 104, x = w ? Math.max(s.l + 8, Math.round(vw * .035)) : (vw - pw) >> 1, y = Math.round((w ? Math.max(s.t + 4, (vh - ph) * .3) : s.t + 6) + (1 - u) * 12), f = u, mx = x + (pw >> 1);
      R.rect(x + 2, y, pw - 4, ph, INK, f); R.rect(x, y + 2, pw, ph - 4, INK, f); R.rect(x + 2, y + 2, pw - 4, ph - 4, 21, f); R.rect(x + 3, y + 3, pw - 6, 1, 23, f); R.rect(x + 3, y + ph - 4, pw - 6, 1, 23, f); R.rect(x + 3, y + 3, 1, ph - 6, 23, f); R.rect(x + pw - 4, y + 3, 1, ph - 6, 23, f);
      for (let i = 0; i < pw - 8; i++) { const h = [2, 3, 1, 4, 2, 1, 3, 2, 5, 1, 2][(i * 7 + (i >> 3)) % 11]; if (i < 30 - h * 3 || i > pw - 38 + h * 3) for (let j = 0; j < h; j++) if (B8[j * 8 + (i & 7)] < f) R.dot(x + 4 + i, y + 3 + j, j ? 17 : 19); }
      if (u > .7) {
        R.text('Journey complete', mx, y + 11, CREAM, { center: true });
        const secs = Math.floor(S.runTicks / 120), rows = [['Moon petals', `${S.petalCount}/${S.petals.length}`], ['Lanterns', `${S.lit.reduce((a, b) => a + b, 0)}/8`], ['Hidden places', `${S.secrets.reduce((a, b) => a + b, 0)}/4`], ['Time', `${Math.floor(secs / 60)}:${String(secs % 60).padStart(2, '0')}`]];
        rows.forEach((r, i) => { if (V.resultsT < .7 + i * .28) return; const yy = y + 27 + i * 12; R.text(r[0], x + 13, yy, 26); for (let q = x + 17 + textW(r[0]); q < x + pw - 17 - textW(r[1]); q += 3) R.dot(q, yy + 6, 23); R.text(r[1], x + pw - 13, yy, i === 0 && S.petalCount === 40 ? 230 : CREAM, { right: true }); });
        if (V.resultsT > 1.9) { const bw = 70, bh = 17, bx = mx - (bw >> 1), by = y + ph - bh - 6, on = V.t % 1.4 < .7; R.rect(bx + 1, by, bw - 2, bh, 10); R.rect(bx, by + 1, bw, bh - 2, 10); R.rect(bx + 1, by + 1, bw - 2, bh - 3, on ? 9 : 8); R.rect(bx + 2, by + 1, bw - 4, 1, 11); R.text('Play again', mx, by + 5, CREAM, { center: true }); V.button = { x: bx, y: by, w: bw, h: bh }; }
      }
    }
  }
  /* how loud each part of the night is, seen from the camera */
  function ambience() {
    const cx = V.camx + R.vw / 2, m = cx * .35 + S.x * .65; let fall = 0, pan = 0; for (const [x, y, wd, a] of FALLS) { const d = Math.hypot((x - m) / wd, (y - S.y) * .4), g = a / (1 + (d / 60) ** 2); fall += g; pan += g * clamp((x - m) / 160, -1, 1); } pan = fall ? pan / fall : 0;
    const band = (a, b, f) => clamp((m - a) / f, 0, 1) * clamp((b - m) / f, 0, 1);
    return { fall: Math.min(1.5, fall), pan: clamp(pan, -.7, .7), river: Math.max(band(-400, 1540, 120), .8 * band(1880, 2200, 80), .55 * band(4130, 5400, 120)), cave: band(1590, 2260, 90), wind: Math.max(band(2330, 3200, 120), .45 * band(3200, 4150, 80)), night: Math.max(band(-500, 1560, 100), .9 * band(2300, 3250, 100), band(4100, 5600, 100)), lift: S.wind && S.wind.kind === 'updraft' ? 1 : 0, press: S.wind && S.wind.kind === 'fall' ? 1 : 0, lit: S.lit.reduce((a, b) => a + b, 0), end: S.mode === 'end' ? S.modeT : 0 };
  }
  V.lastX = S.x;
  return { V, tick, draw, start, reset, snap, ambience, say };
}
if (typeof module !== 'undefined') module.exports = { makeView };
