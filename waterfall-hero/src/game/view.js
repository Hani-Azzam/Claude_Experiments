/* What the player sees: camera, small lives, particles, lettering. The hero is drawn by hero-view.js. Advances with the simulation (120 a second),
   uses its own seeded dice, and never changes the rules. Reports small extra sounds through emit(). */
const FALLS = [[98, 226, 1, .75], [346, 262, .5, .3], [446, 262, .5, .35], [952, 262, .5, .3], [1310, 252, .7, .4], [1564, 240, 2, 1], [2126, 250, .8, .5], [3340, 280, 2, .9], [3430, 280, 2, 1], [3560, 280, 2, 1], [3820, 280, 2, .9], [3950, 280, 2, .9]];

function makeView(sim, R, A, SPR, emit) {
  const S = sim.S, LV = sim.LV, TAU = Math.PI * 2, clamp = (v, a, b) => v < a ? a : v > b ? b : v, BODY_H = LV.physics.body_h, ease = u => u < 0 ? 0 : u > 1 ? 1 : u * u * (3 - 2 * u);
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, rr = (a, b) => a + (b - a) * rnd();
  const V = { t: 0, camx: 0, camy: 0, s: 0, look: 0, fy: 0, parts: [], ref: 232, clock: 0, stop: 0, kx: 0, ky: 0, attacked: 0, threw: 0, title: 1, titleFade: 1, hud: 0, hudPop: 9, zoneT: 99, zoneName: '', glow: 0, flare: 0, rings: [], wetFx: 0, touch: false, moved: 0, jumped: 0, resultsT: 0, safe: { l: 0, r: 0, t: 0, b: 0 }, button: null, hintK: 0, restLook: 0 };
  const frogs = LV.ambient.filter(a => a.kind === 'frog').map(a => ({ x: a.x, y: a.y, hx: a.x, hy: a.y, st: 0, t: rr(0, 3), fl: false }));
  const others = LV.ambient.filter(a => a.kind !== 'frog'), wide = () => R.vw > R.vh * 1.05;
  /* where leaves fly, blossoms fall (and out of which tree) and drops fall from the roof */
  const AIR = LV.air || { leaf: [2330, 3200], blossom: [4430, 4600, 4800], drip: [1600, 2260, 1640, 2290] }, PATH = LV.path || 4060, seen = () => LV.camera && LV.camera.find ? LV.camera.find(c => S.x > c.x0 && S.x < c.x1) : null, WATCH = LV.arena ? sim.WATCH : 0;
  const surfaceY = x => { const w = LV.water.find(w => x >= w.x0 && x <= w.x1); return w ? w.y + 2 : 268; };

  // ---- particles ----------------------------------------------------------------------------------------------
  const anim = (n, x, y, o) => V.parts.push(Object.assign({ k: 'anim', n, x, y, t: 0 }, o));
  const px = (x, y, vx, vy, c, life, g = 300, o) => V.parts.push(Object.assign({ k: 'px', x, y, vx, vy, c, life, g, t: 0 }, o));
  const drops = (x, y, n, v, sp = 40) => { for (let i = 0; i < n; i++) px(x + rr(-5, 5), y - rr(0, 3), rr(-sp, sp), -rr(v * .4, v), MIST + Math.floor(rr(0, 12)), rr(.35, .7), 420); };

  const drawTests = typeof addTestTargets !== 'undefined' && !sim.world && !sim.monsters ? addTestTargets(sim) : null;      // stand-ins: see test-targets.js
  const hero = makeHeroView(sim, R, SPR, V, { px, anim, rr, emit }, A.hero);
  const slam = typeof makeSlamView !== 'undefined' ? makeSlamView(sim, R, SPR, V, { px, anim, rr, emit, hero }, A, A.hero) : null;      // the ground slam, and platforms that break: see slam-view.js
  const things = sim.world ? makeThingsView(sim, R, SPR, V, { px, anim, rr, emit, hero, sprites: A.sprites, layers: () => A.layers }, A.things) : null;      // [world] the living world, see things-view.js

  /*[two]*/const two = LV.two ? makeTwoView(sim, R, SPR, V, { px, anim, rr, emit, hero, slam, things, drops, sprites: A.sprites, snap: () => snap(), say: s => say(s), parts: o => parts(o), lettering: e => lettering(e), monsters: () => monsters }, A) : null;      // level two: everything the teams draw, see two-view.js/*[/two]*/
  const monsters = sim.monsters ? makeMonstersView(sim, R, SPR, V, { px, anim, rr, emit, hero, hero1: A.hero, snap: () => snap() }, A.monsters) : null;      // [monsters] skeletons, see monsters-view.js

  function onEvent(e) {
    const f = S.face; hero.onEvent(e); if (slam) slam.onEvent(e); if (things) things.onEvent(e); if (monsters) monsters.onEvent(e); /*[two]*/if (two) two.onEvent(e); /*[/two]*/if (e.type === 'swing') V.attacked = 1; if (e.type === 'throw') V.threw = 1;
    if (e.type === 'jump') { anim('dust', S.x - f * 3, S.y + 1); if (e.surface === 'water') drops(S.x, S.y - 4, 8, 90); if (!V.jumped) V.jumped = 1; }
    if (e.type === 'land' && e.v > 90) { if (e.surface === 'water') anim('splash_small', S.x, S.y - 3, { over: 1 }); else if (e.v <= 250) anim('dust', S.x, S.y + 1); if (e.surface === 'crystal') anim('sparkle', S.x, S.y + 2); if (e.kind === 4 || e.kind === 5) anim('ripple', S.x, S.y + 8); }
    if (e.type === 'turn') anim('dust', S.x + f * -4, S.y + 1);
    if (e.type === 'splash') { if (e.big) { anim('splash', S.x, e.y + 3, { over: 1 }); anim('ripple', S.x, e.y + 5); drops(S.x, e.y, 16, 150, 60); } else { anim('splash_small', S.x, S.y - 3, { over: 1 }); drops(S.x, S.y - 4, 7, 90); } V.wetFx = 1.2; }
    if (e.type === 'underfall') { drops(S.x, S.y - BODY_H, 12, 80, 60); V.wetFx = 1.2; }
    if (e.type === 'petal') { anim('sparkle', e.x, e.y, { over: 1 }); for (let i = 0; i < 6; i++) { const a = i / 6 * TAU; px(e.x, e.y, Math.cos(a) * 34, Math.sin(a) * 34 - 8, 230 + i % 3, .5, 20); } V.hudPop = 0; }
    if (e.type === 'secret') { anim('sparkle_gold', e.x - 8, e.y - 6, { over: 1 }); anim('sparkle_gold', e.x + 9, e.y - 3, { over: 1, t: -.12 }); anim('sparkle_gold', e.x, e.y + 8, { over: 1, t: -.24 }); say('A hidden place'); }
    if (e.type === 'lantern') { V.glow = 1; V.flare = Math.max(V.flare, .8); V.rings.push({ x: e.x, y: e.y - 26, r: 0 }); for (let i = 0; i < 4; i++) anim('sparkle_gold', e.x + [0, -11, 12, 2][i], e.y - 28 + [0, 3, -4, -13][i], { t: -.12 * i, over: 1 }); for (let i = 0; i < 12; i++) px(e.x + rr(-3, 3), e.y - 26, rr(-22, 22), -rr(10, 46), 196 + i % 6, rr(.6, 1.3), 24); }
    if (e.type === 'wavestart') { hero.kick(0, 5); V.flare = Math.max(V.flare, .5); for (let i = 0; i < 26; i++) { const x = V.camx + rr(0, R.vw); anim('dust', x, 249, { t: -rr(0, .5) }); } }      // [one] the ground trembles before a wave
    if (e.type === 'waveend' && MOONS[e.n]) { const m = MOONS[e.n]; m.t = 0; V.flare = Math.max(V.flare, .7); V.rings.push({ x: m.x, y: m.y, r: 0 }); for (let i = 0; i < 5; i++) anim('sparkle', m.x + [0, -9, 10, 4, -5][i], m.y + [0, -6, -3, 9, 10][i], { t: -.1 * i, over: 1 }); for (let i = 0; i < 22; i++) px(m.x + rr(-5, 5), m.y + rr(-5, 5), rr(-16, 16), -rr(14, 70), i % 3 ? 24 : 230, rr(.7, 1.5), -8, { over: 1 }); }
    if (e.type === 'ambush' && e.x > V.camx - 20 && e.x < V.camx + R.vw + 20) { hero.kick(0, 2); for (let i = 0; i < 6; i++) anim('dust', e.x + rr(-16, 16), e.y + 1, { t: -rr(0, .25) }); }      // the earth stirs before the second half of a fight
    if (e.type === 'gateopen') { V.flare = 1; V.glow = 1; hero.kick(0, 4); }
    if (e.type === 'checkpoint') V.glow = Math.max(V.glow, .5);
    if (e.type === 'zone') say(LV.zones[e.id - 1].name);
    if (e.type === 'lilysink' || e.type === 'lilyback') anim('ripple', e.x, e.y + 8);
    if (e.type === 'respawn') { V.wetFx = 1.6; snap(); }
    if (e.type === 'bump') px(S.x, S.y - BODY_H, 0, 20, 21, .3);
  }
  /* [one] the standing stones of the last stand: each wave won lights the moon that is carved into one of them, and a beam rises from it */
  const MOONS = (LV.arena && LV.arena.stones || []).filter(q => SPR[q[0]]).map(([n, x, y, a, b, c, d]) => { const s = SPR[n], f = s.frames[0], Q = s.sheet || A.sprites, dots = []; for (let j = b; j < d; j++) for (let i = a; i < c; i++) if (Q.px[(f[1] + j) * Q.w + f[0] + i] === 10) dots.push([x - s.ax + i, y - s.ay + j]); const m = k => dots.reduce((q, p) => q + p[k], 0) / (dots.length || 1); return { dots, x: m(0), y: m(1), t: 99 }; });
  const HALO = []; for (let b = -12; b < 13; b++) for (let a = -12; a < 13; a++) { const k = 1 - Math.hypot(a, b) / 12; if (k > 0) HALO.push([a, b, k]); }
  function moons(camx, camy) {
    const won = LV.arena && sim.stand ? sim.stand.won : 0; for (let i = 0; i < Math.min(won, MOONS.length); i++) {
      const m = MOONS[i], x = m.x - camx, y = m.y - camy; if (x < -60 || x > R.vw + 60) continue; const up = ease(m.t / .7), all = won >= MOONS.length ? ease((MOONS[MOONS.length - 1].t - .8) / .9) : 0, beam = Math.max(m.t < 2.4 ? ease(m.t / .25) * (1 - ease((m.t - 1) / 1.4)) : 0, .5 * all);
      R.light(A.layers.world, camx, camy, { x: m.x, y: m.y, r: 40 * up + 1.5 * Math.sin(V.t * 2 + i * 2), a: .48 });
      if (beam > .02) for (let j = Math.round(y) + 2; j >= 0; j--) { const k = beam * (.75 - .55 * (y - j) / (y + 1)), w = 3 + (y - j) * .035; for (let q = Math.ceil(x - w); q <= x + w; q++) if (q >= 0 && q < R.vw && j < R.vh && k * (1 - Math.abs(q - x) / (w + 1)) > B8[((j + camy) & 7) * 8 + (q + camx & 7)]) R.fb[j * R.vw + q] = j > y - 30 ? 25 : 26; }
      const s = (.42 + .1 * Math.sin(V.t * 2.2 + i)) * up, mx = Math.round(m.x), my = Math.round(m.y); for (const [a, b, k] of HALO) if (k * s > B8[((b + my) & 7) * 8 + (a + mx & 7)]) R.dot(x + a, y + b, 27);
      for (const [a, b] of m.dots) R.dot(a - camx, b - camy, m.t < .35 ? 230 : 24);
    }
  }
  const say = s => { V.zoneName = s; V.zoneT = 0; };

  // ---- camera -------------------------------------------------------------------------------------------------
  const wantS = /*[two]*/(f => () => two ? two.wantS(f()) : f())(/*[/two]*/() => { if (S.mode === 'end') return (wide() ? .44 : .40) * R.vw - (LV.goal.x - 34 - S.x) * 0; const k = wide() ? 36 : 30, h = seen(); if (h && h.middle) return (.5 - .07 * V.look) * R.vw; if (h && h.ahead && !wide()) return .4 * R.vw - (k + h.ahead) * V.look; return (wide() ? .42 : .4) * R.vw - k * V.look; }/*[two]*/)/*[/two]*/;
  function wantY() {
    const free = 320 - R.vh; if (free <= 0) return 0;
    if (S.ground && Math.abs(S.foot - V.ref) > 11) V.ref = S.foot; let y = clamp(V.ref - .674 * R.vh, 0, free);        // small steps do not move the camera
    const h = seen(); if (h && h.up && wide()) y = clamp(y - h.up, 0, free); const w = /*[two]*/LV.two ? 0 : /*[/two]*/clamp((310 - S.x) / 80, 0, 1); y = y * (1 - ease(w)) + .6 * free * ease(w);
    const top = Math.min(58, R.vh * .3), bot = Math.min(50, R.vh * .27);
    if (!S.ground || S.mode === 'lost') { if (S.y - y < top) y = S.y - top; if (S.y - y > R.vh - bot * .8) y = S.y - R.vh + bot * .8; }
    return clamp(y, 0, free);
  }
  function snap() { V.look = .6; V.ref = S.foot; V.s = wantS(); V.fy = wantY(); V.lastX = S.x; place(); }
  function place() { V.camx = clamp(Math.floor(S.x + .5) - Math.round(V.s), 0, sim.LV.w - R.vw); V.camy = clamp(Math.round(V.fy), 0, Math.max(0, 320 - R.vh)); if (WATCH && S.gate && S.t - S.gateT < WATCH) { const t = S.t - S.gateT, k = ease(t / .7) * ease((WATCH - t) / .7); V.camx = Math.round(V.camx + (clamp(LV.goal.x - .56 * R.vw, 0, sim.LV.w - R.vw) - V.camx) * k); } /*[two]*/if (two) two.place(); /*[/two]*/}      // the gate opens before his eyes
  function camera() {
    const dx = S.x - V.lastX; V.lastX = S.x; const aim = things && things.aim();      // [world] the camera looks after what he throws, as far as he stays in the picture himself
    const going = S.moveT > .15 || (!S.ground && Math.abs(S.vx) > 50);
    if (going) V.look += (S.face - V.look) * 1.7 * DT;
    V.s += dx * .35; const want = aim ? clamp(aim.dir > 0 ? Math.min(wantS(), R.vw - 46 - (aim.x - S.x)) : Math.max(wantS(), 46 + S.x - aim.x), 28, R.vw - 34) : wantS(), d = want - V.s, z = 2; if (Math.abs(d) > z) V.s += (d - Math.sign(d) * z) * (S.mode === 'end' ? 2 : 5) * DT;
    V.s = clamp(V.s, 24, R.vw - 30);
    const dy = wantY() - V.fy, fast = S.slam.at === 'dive' ? 48 : dy > 0 && (S.vy > 120 || S.slam.at === 'hit') ? 8 : 3.4; if (Math.abs(dy) > .5) V.fy += dy * fast * DT;
    place();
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
      if (mid > AIR.leaf[0] && mid < AIR.leaf[1] && rnd() < DT * 3.2) V.parts.push({ k: 'leaf', n: 'leaf', x: V.camx - 6 + rr(0, R.vw * .8), y: V.camy + rr(-4, R.vh * .6), vx: rr(34, 60), vy: rr(8, 18), p: rr(0, 6), t: 0, life: 6 });
      if (mid > AIR.blossom[0] && rnd() < DT * (S.mode === 'end' ? 9 : 3)) V.parts.push({ k: 'leaf', n: 'blossom_leaf', x: rr(AIR.blossom[1], AIR.blossom[2]), y: rr(120, 175), vx: rr(-24, -8), vy: rr(12, 22), p: rr(0, 6), t: 0, life: 6 });
      if (mid > AIR.drip[0] && mid < AIR.drip[1] && rnd() < DT * 1.5) { const x = Math.floor(V.camx + rr(0, R.vw)); let y = 20; while (y < 200 && sim.GRID[y * LV.w + x] === 1) y++; if (y > 30 && x > AIR.drip[2] && x < AIR.drip[3]) V.parts.push({ k: 'drip', x, y, vy: 0, t: 0, life: 4 }); }
      if (S.wind && S.wind.kind === 'fall' && rnd() < DT * 40) px(S.x + rr(-8, 8), S.y - BODY_H, rr(-50, 50), -rr(10, 60), MIST + Math.floor(rr(0, 12)), .4, 420, { over: 1 });
      if (V.wetFx > 0) { V.wetFx -= DT; if (S.mode !== 'lost' && rnd() < DT * 16 * V.wetFx) px(S.x + rr(-6, 6), S.y - rr(4, 22), 0, 20, MIST + Math.floor(rr(0, 12)), .5, 420, { over: 1 }); }
      if (S.wind && S.wind.kind === 'updraft' && rnd() < DT * 14) px(S.x + rr(-10, 10), S.y + rr(0, 10), 0, -rr(90, 140), 11, .45, 0);
    }
    for (let i = V.parts.length - 1; i >= 0; i--) {
      const p = V.parts[i]; p.t += DT; let dead = false;
      if (p.k === 'anim') dead = p.t * 1000 / SPR[p.n].ms >= SPR[p.n].frames.length;
      else if (p.k === 'star') dead = p.t > p.life;
      else if (p.k === 'px' || p.k === 'chunk') { p.x += p.vx * DT; p.y += p.vy * DT; p.vy += p.g * DT; dead = p.t > p.life; }
      else if (p.k === 'leaf') { p.x += (p.vx + 14 * Math.sin(V.t * 1.3 + p.p)) * DT; p.y += (p.vy + 10 * Math.sin(p.t * 2.4 + p.p)) * DT; dead = p.t > p.life; }
      else if (p.k === 'drip') { p.vy = Math.min(240, p.vy + 420 * DT); const y0 = p.y; p.y += p.vy * DT; const xi = Math.floor(p.x); for (let y = Math.floor(y0); y <= p.y; y++) if (y > 60 && y < 320 && y > y0 && (sim.GRID[y * LV.w + xi] || (!LV.one && xi > 1904 && xi < 2140 && y > 264))) { anim(sim.GRID[y * LV.w + xi] ? 'splash_small' : 'ripple', p.x, y); emit('drip', { v: vol(p.x) }); dead = true; break; } dead = dead || p.t > p.life; }
      if (dead) V.parts.splice(i, 1);
    }
    for (let i = V.rings.length - 1; i >= 0; i--) { V.rings[i].r += 150 * DT; if (V.rings[i].r > 230) V.rings.splice(i, 1); }
  }

  function tick() {
    V.t += DT; for (const m of MOONS) m.t += DT; if (V.started) for (const e of S.events) onEvent(e);
    V.glow = Math.max(0, V.glow - DT * .5); const end = S.mode === 'end' ? ease((S.modeT - 1.6) / 2.5) : 0; V.flare = Math.max(end, V.flare - DT * .32);
    V.hudPop += DT; V.zoneT += DT; if (V.started) { V.titleFade = Math.max(0, V.titleFade - DT * 1.6); V.hud = Math.min(1, V.hud + DT * .8); if (Math.abs(S.vx) > 20) V.moved = 1; }
    V.resultsT = S.mode === 'end' && S.modeT > sim.END_RESULTS ? V.resultsT + DT : 0;
    hero.tick(); if (slam) slam.tick(); if (things) things.tick(); if (monsters) monsters.tick(); if (LV.one/*[two]*/ && !LV.two/*[/two]*/) { const up = sim.monsters.all.filter(t => !/asleep|broken|gone/.test(t.state.mode) && Math.abs(t.state.x - S.x) < 260).length, st = sim.stand && /rising|fight|rest/.test(sim.stand.at) ? .45 + .2 * sim.stand.wave : 0, want = S.mode === 'play' ? Math.min(1, Math.max(st, up ? .3 + .14 * up : 0)) : 0; V.drive = (V.drive || 0) + (want - (V.drive || 0)) * DT * (want > (V.drive || 0) ? 3 : .45); } /*[two]*/if (two) two.tick(); /*[/two]*/life(); camera();
  }
  /* One beat of the clock, the same for the page, the film and the pictures. A hit holds the world for a moment (V.stop): the rules simply
     are not stepped then, so a recorded run stays exact. next() gives the buttons, heard(e) gets every event. false = held. */
  function advance(next, heard) {
    V.clock++; const calm = Math.exp(-DT * 16); V.kx *= calm; V.ky *= calm;
    if (V.stop > 0) { V.stop -= DT; V.t += DT; return false; }
    if (V.started) { sim.view = { x0: V.camx, x1: V.camx + R.vw }; sim.step(next()); if (heard) for (const e of S.events) heard(e); } tick(); return true;
  }
  function start() { V.started = true; V.zoneT = -.7; V.zoneName = LV.zones[S.zone - 1].name; }
  function reset() { seed = 7; Object.assign(V, { parts: [], rings: [], started: false, titleFade: 1, title: 1, hud: 0, zoneT: 99, glow: 0, flare: 0, wetFx: 0, resultsT: 0, moved: 0, jumped: 0, attacked: 0, threw: 0, clock: 0 }); hero.reset(); if (slam) { slam.reset(); slam.st.tried = slam.st.told = 0; } if (things) things.reset(); if (monsters) monsters.reset(); /*[two]*/if (two) two.reset(); /*[/two]*/for (const g of frogs) { g.x = g.hx; g.y = g.hy; g.st = 0; } snap(); }

  // ---- picture ------------------------------------------------------------------------------------------------
  function draw() {
    /*[two]*/if (two) return two.draw();/*[/two]*/
    const { camx, camy } = V, vw = R.vw, vh = R.vh, L = A.layers, X = x => x - camx, Y = y => y - camy, T = V.t, cx = camx + vw / 2, vis = (x, m = 50) => x > camx - m && x < camx + vw + m;
    const E = S.mode === 'end' ? S.modeT : 0, GE = !LV.arena ? E : S.gate ? S.t - S.gateT - .3 : 0;      // GE: how long the gate has been opening
    const BACK = ['far', 'hills', 'mid'], offs = BACK.map(k => R.off(k, camx, camy)), rows = [vh, vh, vh, vh]; for (let i = 2; i >= 0; i--) { const s = R.solidFrom(L[BACK[i]]) - offs[i][1]; rows[i] = offs[i][0] >= 0 && offs[i][0] + vw <= L[BACK[i]].w && offs[i][1] + vh <= L[BACK[i]].h ? Math.max(0, Math.min(rows[i + 1], s)) : rows[i + 1]; }      // rows[i]: below it layer i hides what is behind
    R.sky(L.sky, ...R.off('sky', camx, camy), rows[0]);
    // now and then a shooting star
    const sn = Math.floor(T / 11), su = (T - sn * 11 - 2) / .55; if (su > 0 && su < 1) { const a = (sn * 97 + 31) % vw, b = 6 + (sn * 53) % Math.floor(vh * .18); for (let i = 0; i < 9; i++) { const u = su - i * .035; if (u > 0) R.dot(a + u * 74, b + u * 24, i < 2 ? CREAM : i < 5 ? 26 : 27); } }
    const [mr, mx, my] = R.moonAt(LV.moonX ? LV.moonX(cx) : cx), r = clamp(Math.round(mr), 12, 48), mX = Math.round(mx), mY = Math.round(my);
    if (E > 2.5) { const a = ease((E - 3) / 3); for (let y = Math.max(0, mY - 100); y < Math.min(vh, mY + 100); y++) for (let x = Math.max(0, mX - 100); x < Math.min(vw, mX + 100); x++) { const dx = x - mX, dy = y - mY, d = Math.sqrt(dx * dx + dy * dy); if (d < r) continue; const ray = .5 + .5 * Math.sin(Math.atan2(dy, dx) * 14 + T * .5), k = (1 - (d - r) / 52) * a * (.35 + .4 * ray); if (k > B8[(y & 7) * 8 + (x & 7)]) R.fb[y * vw + x] = d < r * 1.35 ? 26 : 27; } }
    const MF = LV.moonFade; R.put('moon_' + r, mX, mY, 0, false, MF ? { fade: Math.min(cx > MF[0] ? ease((cx - MF[1]) / (MF[2] - MF[1])) : 1, ease((clearMoon(offs, mX, mY, r) - .1) / .3)) } : null);      // [one] at the end of the cavern it comes out slowly: through the cracks of the rock it would be white splinters. And it fades when a mountain leaves only a sliver of it
    BACK.forEach((k, i) => R.behind(L[k], ...offs[i], L.world, camx, camy, rows[i + 1]));
    R.layer(L.world, camx, camy);
    LV.lanterns.forEach((l, i) => { if (S.lit[i] && vis(l.x, 80)) { const age = S.t - S.litAt[i]; R.light(L.world, camx, camy, { x: l.x, y: l.y - 26, r: (i ? 68 : 58) * ease(age * 1.4) + 1.5 * Math.sin(T * 9 + i), a: i ? 1.05 : .55 }); } });
    if (MOONS.length) moons(camx, camy);
    for (const g of V.rings) R.light(L.world, camx, camy, { x: g.x, y: g.y, r: g.r + 28, ring: g.r, a: 1.5 * (1 - g.r / 230) });
    if (camx + vw > PATH && mr >= 30) R.path(`moonpath_${mr < 36 ? 32 : mr < 44 ? 40 : 48}`, mX, Y(227), PATH - camx);

    // shrine
    const gx = LV.goal.gate.x, gy = LV.goal.gate.y;
    if (vis(gx, 80)) {
      const gf = GE > .8 ? Math.floor((GE - .8) / .11) : -1;
      if (gf >= 11) R.put('gate_rays', X(gx), Y(gy), Math.floor(T * 1000 / 140), false, { fade: ease((GE - 2) / 1.2) });
      if (gf < 0) R.put('gate_closed', X(gx), Y(gy)); else R.put(gf < 14 ? 'gate_opening' : 'gate_open', X(gx), Y(gy), gf < 14 ? gf : 0);
      if (E > 2.6) { let n = 0; for (let i = 0; i < S.lit.length; i++) if (S.lit[i]) { const u = ease((E - 2.8 - n * .22) / 3); n++; if (u <= 0) continue; const lx = (LV.one ? 5100 - n * 9 - u * 4 : 4572 - n * 21 - u * 14) + 2 * Math.sin(T * .8 + i), ly = (LV.one ? 258 : 262) + (i * 5) % 11 + Math.round(.6 * Math.sin(T * 1.7 + i * 2)); if (vis(lx, 5)) { const q = (a, b, c) => R.dot(X(lx) + a, Y(ly) + b, c); for (let a = -1; a < 2; a++) { q(a, -3, 11); q(a, -2, 196 + (i + a + 6) % 6); q(a, -1, 198 + (i + a + 4) % 4); q(a, 0, 29); } for (let b = 2; b < 9; b += 2) { q((b & 2) - 1, b, 197); q((b & 2), b, 199); if (b < 5) q((b & 2) - 2, b, 204); } } } }
    }
    LV.lanterns.forEach((l, i) => {
      if (!vis(l.x)) return; const age = S.t - S.litAt[i]; R.put(!S.lit[i] ? 'lantern_off' : age < .4 ? 'lantern_ignite' : 'lantern_on', X(l.x), Y(l.y), age < .4 ? Math.floor(age / .08) : 0);
      if (S.lit[i]) for (let j = 0; j < 9; j++) { if (j > 2 && age > 7) break; const out = 90 * Math.exp(-age * 1.7) + (j > 2 && age > 4 ? (age - 4) * 26 : 0), ra = 12 + j % 3 * 4 + out, a = T * (1.1 + j * .13) + j * 2.3; glowfly(X(l.x) + ra * Math.cos(a), Y(l.y - 26) + ra * .62 * Math.sin(a * 1.13), j % 4 === 1 || Math.sin(T * 2 + j * 2) < -.5 ? 1 : 2); }
    });
    LV.moonstones.forEach((s, i) => {
      if (sim.gone('stone', i)) return;
      const xm = s.x + (s.w >> 1), N = s.w === 26 ? 'moonstone' : 'moonstone_' + s.w; if (!vis(xm)) return; const y = Y(s.y); let on = sim.stoneOn(i, S.t), into = 9, left = 9;
      if (s.phase !== null) { const p = ((S.t / s.period + s.phase) % 1) * s.period; into = p; left = s.on - p; if (!on) { const back = s.period - p; if (back < .24) return R.put(N + '_appear', X(xm), y, Math.floor((.24 - back) / .06)); } }
      else { const age = S.t - S.litAt[+s.lantern.slice(1)]; if (age > .2 && age < .5) return R.put(N + '_appear', X(xm), y, Math.floor((age - .2) / .075)); }
      if (!on) return R.put(N + '_off', X(xm), y);
      if (left < s.warn) return R.put(N + '_warn', X(xm), y, Math.floor((s.warn - left) / (left > .4 ? .14 : .08)));
      R.put(N + '_halo', X(xm), y, 0, false, { only: R.isBack }); R.put(N, X(xm), y);
      if (into < .16) R.put('sparkle', X(xm), y + 2, Math.floor(into / .05));
    });
    LV.lilies.forEach((l, i) => { if (!vis(l.x) || sim.gone('lily', i)) return; const q = S.lilies[i], lx = l.x + (l.w >> 1); if (q.gone > 0) { const u = l.back_after - q.gone; if (u < .44) R.put('lily_sink', X(lx), Y(l.y), Math.floor(u / .11)); else if (q.gone < .33) R.put('lily_sink', X(lx), Y(l.y), Math.floor(q.gone / .11)); } else R.put('lily', X(lx), Y(l.y) + (q.load > .55 ? (Math.floor(T * 16) & 1) : 0), Math.floor(T / .3)); });
    for (const l of LV.logs) { if (sim.gone('log', LV.logs.indexOf(l))) continue; const x = sim.logX(l, S.t); if (vis(x)) R.put('log', X(Math.floor(x + .5)), Y(l.y), Math.floor(T / .32)); }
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
    if (things) things.behind(camx, camy);                         // [world]
    if (slam) slam.behind(camx, camy);
    parts(0);

    if (drawTests) drawTests(R, camx, camy); if (monsters) monsters.behind(camx, camy);      // [monsters]
    // the hero; when he falls in he sinks behind the water line
    const y = Y(S.y); if (S.mode !== 'lost') hero.draw(camx, camy, S.inWater && !things ? Math.round(y) - 4 : undefined); else if (S.modeT < .4) { const keep = S.y; S.y += S.modeT * 75; hero.draw(camx, camy, Math.round(Y(keep)) - 4); S.y = keep; } else if (S.modeT > .85) hero.draw(camx, camy);
    if (S.inWater && !things) { const q = Math.floor(T * 5) & 1; for (let i = -9; i < 10; i++) if ((i + 20 + q) % 5 < 3) R.dot(X(S.x) + i, y - 4 + (Math.abs(i) > 6 ? 1 : 0), MIST + (i + 12) % 12); }
    if (things) { things.inHands(camx, camy); things.before(camx, camy); }      // [world]
    hero.swooshes(camx, camy); hero.blade(camx, camy); if (monsters) monsters.front(camx, camy);      // [monsters]
    if (slam) slam.before(camx, camy);
    parts(1);
    hero.before(camx, camy); R.layer(L.front, camx, camy); R.layer(L.fg, ...R.off('fg', camx, camy)); hero.after(); if (LV.dark) { R.shade(camx, camy, lamps()); if (monsters) monsters.eyes(camx, camy); } if (R.fh > vh) { R.fb.fill(INK, vh * vw); R.layer(L.bank, R.off('fg', camx, camy)[0], -296, R.fh); }

    // the petals found return to the moon
    if (E > 2.4) { let n = 0; for (let i = 0; i < S.petals.length; i++) if (S.petals[i]) { const u = (E - 2.7 - n * .07) / 2.1; n++; if (u <= 0 || u >= 1) continue; const a = ease(u), x0 = X(gx), y0 = Y(gy - 40), w = Math.sin(u * Math.PI), an = i * 2.4 + u * 5; R.put('petal', x0 + (mX - x0) * a + Math.cos(an) * 34 * w, y0 + (mY - y0) * a + Math.sin(an) * 22 * w, Math.floor(T / .09) + i); } }
    if (S.mode === 'lost') { const m = S.modeT, x = X(S.x), y = Y(Math.min(S.y, 300)) - 8, big = Math.hypot(vw, vh) * .75; if (m > .3) R.iris(x, y, m < .85 ? big * (1 - ease((m - .3) / .5)) - 18 : big * ease((m - .85) / .4) - 18); }
    if (S.mode !== 'lost') R.nudge(Math.round(V.kx), Math.round(V.ky));
    if (monsters) monsters.over(); lettering(E);      // [monsters]
    let warm = 0; LV.lanterns.forEach((l, i) => { if (S.lit[i]) warm = Math.max(warm, 1 - Math.hypot(l.x - S.x, (l.y - 26 - S.y + 16) * 1.3) / 74); });
    if (things) warm = Math.max(warm, things.warm());      // [world]
    return { pal: R.palette(LV.tone ? LV.tone(cx) : cx, T * 1000, V.glow, V.flare, Math.max(0, warm)) };
  }
  /* [one] how much of the moon the mountains leave to be seen, 0 to 1 */
  function clearMoon(offs, x, y, r) { let n = 0, all = 0; for (let b = -3; b < 4; b++) for (let a = -3; a < 4; a++) { if (a * a + b * b > 10) continue; all++; let hid = 0; ['far', 'hills', 'mid'].forEach((k, i) => { const L = A.layers[k], q = x + offs[i][0] + Math.round(a * r / 3.3), w = y + offs[i][1] + Math.round(b * r / 3.3); if (q >= 0 && q < L.w && w >= 0 && w < L.h && L.px[w * L.w + q] !== 255) hid = 1; }); if (!hid) n++; } return n / all; }
  /* [one] what lights up the dark: the lanterns, everything that burns or glows, the places of the level where light falls in, and a little round himself */
  function lamps() { const L = things.lamps(); L.push([S.x, S.y - 15, 72, .86]); LV.lanterns.forEach((l, i) => { if (S.lit[i]) L.push([l.x, l.y - 26, 104, 1]); }); for (const q of LV.glows || []) L.push(q); return L.filter(q => q[0] > V.camx - q[2] && q[0] < V.camx + R.vw + q[2]); }
  /* a firefly: 253 and 254 are its two dimmer greens */
  const glowfly = (x, y, l) => { x = Math.round(x); y = Math.round(y); if (l === 2) { R.dot(x - 1, y, 254); R.dot(x + 1, y, 254); R.dot(x, y - 1, 254); R.dot(x, y + 1, 254); R.dot(x, y, 33); } else R.dot(x, y, l ? 253 : 254); };
  function parts(over) {
    for (const p of V.parts) { if ((p.over || 0) !== over || p.t < 0) continue; const x = p.x - V.camx, y = p.y - V.camy; if (p.k === 'anim') R.put(p.n, x, y, Math.floor(p.t * 1000 / SPR[p.n].ms)); else if (p.k === 'leaf') R.put(p.n, x, y, Math.floor(p.t / .11), false, { fade: Math.min(1, p.t * 3, (p.life - p.t) * 2) }); else if (p.k === 'drip') { R.dot(x, y, 88); R.dot(x, y - 1, 92); } else if (p.k === 'star') { const n = p.r, k = p.t < .04 ? 1 : .6; for (let i = 0; i <= n * k; i++) for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1], [.6, .6], [-.6, .6], [.6, -.6], [-.6, -.6]]) R.dot(x + a * i, y + b * i, i < n * .5 ? 230 : 24); R.rect(Math.round(x) - 2, Math.round(y) - 2, 5, 5, 230); }
      else if (p.k === 'chunk') { const z = p.t > p.life * .7 ? 1 : p.s; R.rect(Math.round(x), Math.round(y), z, z, p.c); if (z > 1) R.dot(x + z - 1, y + z - 1, 20); } else if (p.t < p.life * .7 || B8[(p.x * 7 | 0) & 63] < .5) R.dot(x, y, p.c); }
  }

  // ---- lettering ----------------------------------------------------------------------------------------------
  function logo(cx, y, fade) {
    /*[two]*/if (two) return two.logo(cx, y, fade);/*[/two]*/
    if (LV.world && !LV.one) { R.text(LV.name, cx, y + 8, CREAM, { center: true, fade }); const w = textW(LV.name); for (let i = -6; i < w + 6; i++) if (fade >= 1 || B8[i & 7] < fade) R.dot(cx - (w >> 1) + i, y + 21, 72 + ((i >> 2) + 40) % 16); return; }      // [world]
    const s1 = LV.one ? 'The Champion at the' : 'Down the', s2 = 'Moonlit River', w = textW(s2, LOGO, 1), x = Math.round(cx - w / 2), ok = (a, b) => fade >= 1 || B8[(b & 7) * 8 + (a & 7)] < fade;
    R.text(s1, x + 3, y, CREAM2, { fade }); const x1 = x + textW(s1) + 8; for (let i = 0; i < w - textW(s1) - 12; i++) if (ok(x1 + i, y + 5) && (i % 3 < 2)) R.dot(x1 + i, y + 5, 27);
    const y2 = y + 12; eachPixel(s2, x, y2, (a, b) => { for (let j = -1; j < 3; j++) for (let i = -1; i < 2; i++) if (ok(a + i, b + j)) R.dot(a + i, b + j, INK); }, LOGO, 1);
    eachPixel(s2, x, y2, (a, b, r) => { if (ok(a, b)) R.dot(a, b, r < 6 ? CREAM : r < 9 ? (B8[(b & 7) * 8 + (a & 7)] < (r - 5) / 4 ? CREAM2 : CREAM) : r < 12 ? (B8[(b & 7) * 8 + (a & 7)] < (r - 8) / 4 ? CREAM3 : CREAM2) : CREAM3); }, LOGO, 1);
    eachPixel(s2, x, y2, (a, b, r) => { const d = 13 - r; if (d > 7) return; const yy = y2 + 16 + d, sx = d < 3 ? 0 : Math.round(Math.sin(V.t * 1.7 + d * .9) * .8); if (d < 5 || B8[(yy & 7) * 8 + (a & 7)] < (1.25 - d * .13)) if (ok(a, yy)) R.dot(a + sx, yy, [10, 10, 10, 9, 9, 9, 8, 8][d]); }, LOGO, 1);   // the name mirrored in still water
    for (let i = 0; i < w + 14; i++) { const e = Math.min(i, w + 13 - i) / 14; if (B8[(i * 3) & 7] < e && ok(x - 7 + i, y2 + 15)) R.dot(x - 7 + i, y2 + 15, 72 + ((i >> 2) + 40) % 16); }
  }
  function lettering(E) {
    const vw = R.vw, vh = R.vh, s = V.safe, w = wide();
    if (V.titleFade > 0) {
      const cx = w ? Math.round(Math.max(vw * .5 + 34, 200)) : vw >> 1, y = Math.max(s.t + 6, w ? Math.round(vh * /*[two]*/(LV.two ? .1 : /*[/two]*/.26/*[two]*/)/*[/two]*/) : 8); logo(cx, y, V.titleFade);
      if (!V.started && V.t % 1.6 < 1.15) R.text(V.touch ? 'Tap to begin' : 'Press any key', cx, w ? y + 52 : vh - 28, CREAM, { center: true });
    }
    if (V.hud > 0 && S.mode !== 'end' && S.petals.length) {
      const x = s.l + 5, y = s.t + 4 - Math.round((1 - ease(V.hud)) * 20), pop = V.hudPop < .5; R.put('petal', x + 6, y + 6 - (pop ? Math.round(3 * Math.sin(V.hudPop / .5 * Math.PI)) : 0), pop ? Math.floor(V.hudPop / .06) : 0);
      const n = String(S.petalCount); R.text(n, x + 15, y + 3, pop ? 230 : CREAM); R.text('/' + S.petals.length, x + 17 + textW(n), y + 3, 26);
    }
    if (V.zoneT < 3.4 && V.zoneT > 0) {
      const f = Math.min(1, V.zoneT * 2.2, (3.4 - V.zoneT) * 1.8), y = s.t + (w ? Math.round(vh * .17) : 21), tw = textW(V.zoneName), cx = !w ? vw >> 1 : R.moonAt(V.camx + vw / 2)[1] > vw * .385 ? Math.max(s.l + 30 + (tw >> 1), Math.round(vw * .22)) : Math.round(vw * .7); R.text(V.zoneName, cx, y, CREAM, { center: true, fade: f });
      const k = Math.round(ease(V.zoneT * 1.1) * 22); for (const d of [-1, 1]) for (let i = 0; i < k; i++) { const xx = cx + d * ((tw >> 1) + 6 + i); if (B8[((y + 3) & 7) * 8 + (xx & 7)] < f * (1 - i / 30)) { R.dot(xx, y + 4, INK); R.dot(xx, y + 3, i === 0 ? CREAM : 26); } }
    }
    if (things) things.hints();                                // [world] how to lift, throw and set down
    const keyed = V.started && !V.touch && !V.noHints && S.mode === 'play'/*[two]*/ && !(sim.thief && sim.thief.state.mode === 'open')/*[/two]*/, asked = slam && V.started && slam.hint();
    if (keyed && !asked) {               // small key hints over the hero, only until used
      const hx = Math.round(S.x) - V.camx, hy = Math.round(S.y) - V.camy - 52, key = (x, y, g) => { R.rect(x, y, 13, 12, INK); R.rect(x + 1, y + 1, 11, 9, 9); R.rect(x + 1, y + 1, 11, 1, 11); R.rect(x + 2, y + 2, 9, 7, 7); g.forEach((r, j) => [...r].forEach((c, i) => c === '#' && R.dot(x + 4 + i, y + 3 + j, CREAM))); };
      if (things && ((V.moved && !V.grabbed && S.grab.cand >= 0) || S.grab.at !== 'free')) ; else      // [world] things-view.js shows its own hint
      if (!V.moved && V.zoneT > .4 && S.petalCount === 0) { const b = V.t % 1 < .5 ? 0 : 1; key(hx - 14, hy, ['..#..', '.##..', '#####', '.##..', '..#..']); key(hx + 2, hy - b, ['..#..', '..##.', '#####', '..##.', '..#..']); }
      else if (!V.jumped && S.x > 60) { const b = V.t % .8 < .4 ? 0 : 1; key(hx - 6, hy - b, ['..#..', '.###.', '#####', '..#..', '..#..']); }
      else if (V.jumped && !V.attacked) { const b = V.t % .8 < .4 ? 0 : 1; key(hx - 6, hy - b, ['...#.', '...#.', '...#.', '.#.#.', '..#..']); }
      else if (V.attacked && !V.threw && S.blade.at === 'hand') { const b = V.t % .8 < .4 ? 0 : 1; key(hx - 6, hy - b, ['#..#.', '#.#..', '##...', '#.#..', '#..#.']); }
    }
    V.button = null;
    /*[two]*/if (two) V.button = two.results(); else/*[/two]*/
    if (V.resultsT > 0) {
      const u = ease(V.resultsT * 1.6), pw = 128, ph = LV.one ? 117 : 104, x = w ? Math.max(s.l + 8, Math.round(vw * .035)) : (vw - pw) >> 1, y = Math.round((w ? Math.max(s.t + 4, (vh - ph) * .3) : s.t + 6) + (1 - u) * 12), f = u, mx = x + (pw >> 1);
      R.rect(x + 2, y, pw - 4, ph, INK, f); R.rect(x, y + 2, pw, ph - 4, INK, f); R.rect(x + 2, y + 2, pw - 4, ph - 4, 21, f); R.rect(x + 3, y + 3, pw - 6, 1, 23, f); R.rect(x + 3, y + ph - 4, pw - 6, 1, 23, f); R.rect(x + 3, y + 3, 1, ph - 6, 23, f); R.rect(x + pw - 4, y + 3, 1, ph - 6, 23, f);
      for (let i = 0; i < pw - 8; i++) { const h = [2, 3, 1, 4, 2, 1, 3, 2, 5, 1, 2][(i * 7 + (i >> 3)) % 11]; if (i < 30 - h * 3 || i > pw - 38 + h * 3) for (let j = 0; j < h; j++) if (B8[j * 8 + (i & 7)] < f) R.dot(x + 4 + i, y + 3 + j, j ? 17 : 19); }
      if (u > .7) {
        R.text(LV.one ? 'Victory' : 'Journey complete', mx, y + 11, CREAM, { center: true });
        const secs = Math.floor(S.runTicks / 120), time = ['Time', `${Math.floor(secs / 60)}:${String(secs % 60).padStart(2, '0')}`], petals = ['Moon petals', `${S.petalCount}/${S.petals.length}`], secret = ['Hidden places', `${S.secrets.reduce((a, b) => a + b, 0)}/${S.secrets.length}`], rows = LV.one ? [time, ['Skeletons', `${S.bones}/${LV.foes}`], ['Things smashed', String(S.smashed)], petals, secret] : [petals, ['Lanterns', `${S.lit.reduce((a, b) => a + b, 0)}/8`], secret, time];
        rows.forEach((r, i) => { if (V.resultsT < .7 + i * .28) return; const yy = y + 27 + i * 12; R.text(r[0], x + 13, yy, 26); for (let q = x + 17 + textW(r[0]); q < x + pw - 17 - textW(r[1]); q += 3) R.dot(q, yy + 6, 23); R.text(r[1], x + pw - 13, yy, (r === petals && S.petalCount === S.petals.length) || (r[0] === 'Skeletons' && S.bones >= LV.foes) ? 230 : CREAM, { right: true }); });
        if (V.resultsT > 1.9) { const bw = 70, bh = 17, bx = mx - (bw >> 1), by = y + ph - bh - 6, on = V.t % 1.4 < .7; R.rect(bx + 1, by, bw - 2, bh, 10); R.rect(bx, by + 1, bw, bh - 2, 10); R.rect(bx + 1, by + 1, bw - 2, bh - 3, on ? 9 : 8); R.rect(bx + 2, by + 1, bw - 4, 1, 11); R.text('Play again', mx, by + 5, CREAM, { center: true }); V.button = { x: bx, y: by, w: bw, h: bh }; }
      }
    }
  }
  /* [one] the same for a level that says itself what is heard where: LV.sound. drive: how hot the fight is, 0 to 1, a little more in the last stand; mood: number of the place */
  function heard(q) {
    const m = (V.camx + R.vw / 2) * .35 + S.x * .65, on = L => { let b = 0; for (const [x0, x1, w, s] of L) b = Math.max(b, s * clamp(Math.min(m - x0, x1 - m) / w + .5, 0, 1)); return b; }; let fall = 0, pan = 0, press = 0;
    for (const [x, y, wd, a] of q.falls) { const d = Math.hypot((x - m) / wd, (y - S.y) * .4), g = a / (1 + (d / 60) ** 2); fall += g; pan += g * clamp((x - m) / 160, -1, 1); } for (const f of LV.falls) if (S.x > f.x0 - 6 && S.x < f.x1 + 6 && S.y > f.y0 && S.y < f.y1 + 9) press = 1;
    return { fall: Math.min(1.5, fall), pan: fall ? clamp(pan / fall, -.7, .7) : 0, river: on(q.river), cave: on(q.cave), wind: on(q.wind), night: on(q.night), lift: 0, press, lit: S.lit.reduce((a, b) => a + b, 0), end: S.mode === 'end' ? S.modeT : 0, drive: V.drive || 0, mood: (LV.zones.find(z => S.x < z.x1) || { id: 6 }).id };
  }
  /* how loud each part of the night is, seen from the camera */
  function ambience() {
    /*[two]*/if (two) return two.ambience();/*[/two]*/
    if (LV.sound) return heard(LV.sound);      // [one]
    if (LV.world) { const f = (LV.falls || [])[0], x = V.camx + R.vw / 2, d = f ? (f.x0 + f.x1) / 2 - x : 999; return { fall: 1 / (1 + (d / 110) ** 2), pan: clamp(d / 160, -.7, .7), river: .7 * clamp(1 - Math.abs(LV.water_x - x) / 260, 0, 1), cave: 0, wind: .25, night: .9, lift: 0, press: f && S.x > f.x0 - 6 && S.x < f.x1 + 6 && S.y > f.y0 ? 1 : 0, lit: 1, end: 0 }; }      // [world]
    const cx = V.camx + R.vw / 2, m = cx * .35 + S.x * .65; let fall = 0, pan = 0; for (const [x, y, wd, a] of FALLS) { const d = Math.hypot((x - m) / wd, (y - S.y) * .4), g = a / (1 + (d / 60) ** 2); fall += g; pan += g * clamp((x - m) / 160, -1, 1); } pan = fall ? pan / fall : 0;
    const band = (a, b, f) => clamp((m - a) / f, 0, 1) * clamp((b - m) / f, 0, 1);
    return { fall: Math.min(1.5, fall), pan: clamp(pan, -.7, .7), river: Math.max(band(-400, 1540, 120), .8 * band(1880, 2200, 80), .55 * band(4130, 5400, 120)), cave: band(1590, 2260, 90), wind: Math.max(band(2330, 3200, 120), .45 * band(3200, 4150, 80)), night: Math.max(band(-500, 1560, 100), .9 * band(2300, 3250, 100), band(4100, 5600, 100)), lift: S.wind && S.wind.kind === 'updraft' ? 1 : 0, press: S.wind && S.wind.kind === 'fall' ? 1 : 0, lit: S.lit.reduce((a, b) => a + b, 0), end: S.mode === 'end' ? S.modeT : 0 };
  }
  V.lastX = S.x;
  function rebuilt() { V.parts.length = V.rings.length = 0; hero.reset(); if (slam) slam.reset(); things.rebuild(); V.flare = .5; say('Everything stands again'); snap(); }      // [world] after RESET
  return { V, hero, slam, things, /*[two]*/two, /*[/two]*/rebuilt, tick, advance, draw, start, reset, snap, ambience, say };
}
if (typeof module !== 'undefined') module.exports = { makeView };
