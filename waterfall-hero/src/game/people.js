/* The people of level two, rules: beggar thief, real beggar, fire pot man, fat pirate, their pots and barrels. Deterministic: 120 steps a second, own dice, no clock, no screen, no drawing. docs/level-two.md
     addPeople(sim, PLAY) -> { all, group(g), come(person, x, y, how), busy(x, r), roll(pirate, dir), drive(), ... }
     how: {} awake at once, { sit: 1 } waits at his post, { hop: 1 } jumps in over a rail, { door: 1 } steps out of a door
   state.mode  everybody: away sit rise down gone.   awake: idle walk wind act rest hurt, in the air state.air = 1.   pirate besides: open clap sore lift throw roll back up flee.   real beggar: sit look thank cower
   state.post where he waits; lo, hi the stretch he never leaves; wake = 1 wakes him; out = x he crawls to when beaten; plop = 1: there he drops over the edge
   No blood: who is beaten is knocked over, loses his coins, sees stars and crawls off. All numbers to tune stand here. */
const PEOPLE = {
  /* see: wakes when the hero is this near, rush: seconds of a running hero's way on top. wind: seconds of warning. gap: seconds between two daggers of a group */
  beggar: { hp: 2, w: 6, h: 27, see: 96, rush: .28, seeY: 46, rise: .55, walk: 78, back: 56, from: 54, near: 26, stop: 38, far: 48, room: 15, react: .18, wind: .45, act: .26, dash: 190, rest: .8, cool: [.3, .75], gap: .85, stagger: .45, reach: [2, -25, 23, -4], lose: 320, give: 170, climb: 1.4, leap: 84 },
  potman: { hp: 2, w: 6, h: 33, see: 150, rush: .1, seeY: 90, rise: .32, walk: 40, back: 40, from: 165, close: 34, near: 84, far: 158, react: .22, wind: .6, act: .12, rest: .33, cool: [.9, 1.5], stagger: .5, lose: 340, give: 150, turn: .96 },
  /* clap from..rest, barrel, hit: see section 4 of the plan */
  pirate: { hp: 3, w: 11, h: 36, see: 170, rush: .2, seeY: 60, rise: .5, walk: 46, lose: 420, react: .25,
    clap: { from: 34, wind: .7, sure: .3, act: .1, reach: 42, high: 34, rest: .95, cost: 2, push: 34, daze: .3 },
    barrel: { from: [84, 150], wind: .8, land: 56, air: .36, v: 150, back: 260, r: 8, cost: 1, rest: 1.5, life: 330 },
    hit: { push: 104, t: .55, lie: .8, up: .2, storm: [84, 80, .25], angry: .7, quick: .5, flee: [.8, 180] } },
  poor: { near: 46, scare: 54 },
  pot: { air: .75, grav: 900, r: 5, burn: 1.2, wide: 13, back: 300, up: 110 }, TOKEN: 1.5,
  GRAV: 950, HARD: 35, LIES: .75, CRAWL: [30, 1.5, .5], STRONG: { swing3: 1, bash: 1, thrown: 1, slamwave: 1, slam: 1, barrel: 1 }, FORGET: 480
};

function addPeople(sim, PLAY) {
  const S = sim.S, LV = sim.LV, G = sim.GRID, W = LV.w, H = LV.h, HALF = LV.physics.body_w / 2, BH = LV.physics.body_h, MON = sim.monsters, WORLD = sim.world, M = {}, all = [], pots = [], barrels = [], DEEP = LV.water.filter(w => w.kind === 'deep'), clamp = (v, a, b) => v < a ? a : v > b ? b : v, sgn = v => v < 0 ? -1 : 1;
  const rnd = () => (M.rng = M.rng * 16807 % 2147483647) / 2147483647, rr = (a, b) => a + (b - a) * rnd(), say = (type, s, o) => sim.ev(type, Object.assign({ x: s.x, y: s.y }, o));
  const solid = (x, y) => { x |= 0; y |= 0; return x < 0 || x >= W ? 1 : y < 0 || y >= H ? 0 : G[y * W + x]; }, ground = MON.ground, water = (x, y) => DEEP.find(w => x > w.x0 && x < w.x1 && y > w.y);
  const fair = () => S.mode === 'play' && sim.health.state.hp > 0, AWAKE = /^(rise|idle|walk|wind|act|rest|hurt|open|clap|sore|lift|throw|roll|back|up|flee)$/, awake = p => p.kind !== 'poor' && AWAKE.test(p.state.mode), beaten = p => /down|gone|away/.test(p.state.mode);
  /* what a narrow upright picture shows, made from his own movement and not from the camera: the same on every screen */
  const seen = (x, more = 0) => { const a = S.x - 72 + 30 * M.look; return x > a - more && x < a + 180 + more; };
  const set = (s, mode) => { s.was = s.mode; s.mode = mode; s.t = 0; };
  const settle = (x, y) => { for (let d = 0; d < 60; d++) for (const q of d ? [y + d, y - d] : [y]) if (ground(x, q, q) >= 0 && ground(x, q - 1, q - 1) < 0) return q; return y; };

  /* ---- one person ---- */
  function add(q) {
    const K = PEOPLE[q.kind], s = {}, first = { x: q.x, y: q.y }, nr = all.length;
    const p = { kind: q.kind, g: q.g || '', material: 'flesh', state: s, K, nr, away: q.away ? 1 : 0, onOut: null,
      reset() { if (!nr) M.rng = 48271; const y = settle(first.x, first.y); Object.assign(s, { kind: q.kind, nr, mode: q.away ? 'away' : 'sit', was: '', t: 0, x: first.x, y, post: first.x, posty: y, face: S.x < first.x ? -1 : 1, hp: K.hp || 1, lo: 0, hi: W, wake: 0, out: null, plop: 0, late: -1,
        dy: 0, on: -1, onx: 0, air: 0, vf: 0, vx: 0, drop: 0, top: 0, soft: 0, cool: rr(.1, .4), wait: 0, p: nr * 7 % 30, v: 0, turnT: 0, react: 0, behind: 0, hitDone: 0, stuck: 0, stuckD: 0, chip: 0, cut: 0, cutId: 0, high: 0, tell: 2 + nr * 37 % 30 / 10, tellT: 9, jolt: 9, j: nr * .29 % 1, has: 7, hat: 1, safe: 0, slide: 0, dir: 1, angry: 0, quick: 0, fled: 0, drum: 0, ph: 0, char: 0, heat: 0, lost: 0, gaveUp: 0, calm: 0, thanked: 0, pass: 0, over: 0 }); },
      box() { if (p.kind === 'poor' || beaten(p) || s.safe > 0) return null; const low = s.mode === 'sit' && p.kind === 'beggar' ? 22 : K.h; return { x0: s.x - K.w, x1: s.x + K.w, y0: s.y - low, y1: s.y }; },
      hit(h) { return p.kind === 'pirate' ? fatHit(p, h) : struck(p, h); }, step(dt) { live(p, dt); } };
    p.reset(); all.push(sim.addTarget(p)); return p;
  }

  /* ---- hits ---- */
  function blows(h) { if (h.move === 'barrel' || h.burst) return 2; if (HITS[h.move]) return HITS[h.move]; if (h.from !== 'thrown') return 1; const q = h.mass || (WORLD.P.b[h.self] || {}).m; return (q === undefined ? h.power >= 2.5 : q >= HITS.HEAVY) ? HITS.heavy : 1; }
  const near = (p, h) => /^slam/.test(h.move) ? Object.assign({}, h, { move: Math.abs(p.state.x - S.slam.x) < HITS.CLOSE && Math.abs(p.state.y - S.slam.y) < 12 ? 'slam' : h.move, dir: p.state.x === S.x ? h.dir : sgn(p.state.x - S.x) }) : h;
  function rubble(s, h) { if (h.from !== 'thrown' || h.burst) return false; const q = WORLD.P.b[h.self]; if (q && q.piece && !(q.hurled > 0) && q.m < HITS.HEAVY) return true; if (q && q.piece && q.m < 220) { if (s.chip > 0) return true; s.chip = .7; } return false; }      // small bits of broken things fly past; only what the hero threw by hand is a blow, and a shower of it is one blow
  /* what the same swing sent flying is no second hit for him, and the other way round: one press, one hit */
  function spared(s, h) {
    if (/^(swing|air)/.test(h.move)) { if (s.cutId === h.id) return true; s.cut = ONE_PRESS; return false; }
    if ((h.from !== 'thrown' && h.move !== 'sail' && h.move !== 'pot') || h.burst || h.move === 'barrel') return false; if (s.cut > 0) return true; if (/^(swing|air)/.test(S.act || '')) s.cutId = S.actId; return false;
  }
  function struck(p, h) {
    const s = p.state; if (beaten(p) || rubble(s, h)) return false; if (spared(s, h)) return h.from === 'hero'; h = near(p, h); const n = blows(h), asleep = s.mode === 'sit'; s.jolt = 0; if (asleep) say('personrise', s, { kind: p.kind, how: 'hit' });
    s.hp -= n; if (p.kind === 'potman' && s.has) { say('potdrop', s, { has: s.has, j: s.j, dir: h.dir }); s.has = 0; }
    say('personhurt', s, { kind: p.kind, hp: Math.max(0, s.hp), dir: h.dir, power: h.power, move: h.move, how: asleep ? 'sit' : 'hit' }); if (p.kind === 'potman' && s.hat) { s.hat = 0; say('hatoff', s, { dir: h.dir }); }
    if (s.hp <= 0) { fell(p, h); return true; } const strong = PEOPLE.STRONG[h.move] ? 2.2 : 1; s.behind = h.dir === s.face ? 1 : 0; s.vx = (h.dir || 1) * (KNOCK[h.move] || KNOCK.other) * 9.6 * strong; s.turnT = 0; set(s, 'hurt'); return true;
  }
  /* beaten for good: over he goes */
  function fell(p, h, how) {
    const s = p.state, big = p.kind === 'pirate', pw = .8 + .2 * Math.min(4, h.power || 1); s.hp = 0; set(s, 'down'); s.ph = 0; s.dir = h.dir || 1; s.face = -s.dir; s.air = 1; s.soft = 1; s.top = s.y; s.drop = 0; s.vf = -(big ? 150 : 185) * (how ? .35 : 1); s.vx = s.dir * (big ? 70 : 105) * pw * (how ? .3 : 1); s.safe = 0; s.slide = 0;
    M.beaten++; M.combo = M.comboT > 0 ? M.combo + 1 : 1; M.comboT = .6; say('persondown', s, { kind: p.kind, dir: s.dir, power: h.power || 1, move: h.move, how: how || 'hit', n: M.combo }); if (p.onOut) p.onOut(p, h);
  }
  function drowned(p, w) { const s = p.state, was = s.mode !== 'down'; say('personwater', { x: s.x, y: w.y }, { kind: p.kind }); set(s, 'gone'); if (was) { M.beaten++; if (p.onOut) p.onOut(p, { move: 'water', dir: s.dir, power: 1 }); } }

  /* ---- his place in the world: he goes with what carries him, and when it is gone he falls. true: he is in the air and does nothing else ---- */
  function carried(p, dt) {
    const s = p.state; if (s.dy) s.dy = Math.abs(s.dy) < 110 * dt ? 0 : s.dy - sgn(s.dy) * 110 * dt; if (s.chip > 0) s.chip -= dt; if (s.cut > 0) s.cut -= dt;
    if (!s.air) {
      const g = ground(s.x, Math.round(s.y) - 6, Math.round(s.y) + 8); if (g >= 0) {
        if (g !== s.y) { s.dy += s.y - g; s.y = g; } const q = WORLD.floor(s.x, g - 1, g + 2); if (q && q.kind === 6) { const b = WORLD.P.b[q.n]; if (s.on === b.n) { const d = clamp(b.x - s.onx, -4, 4); if (d && !WORLD.rock(s.x + d, s.y)) s.x += d; } s.on = b.n; s.onx = b.x; } else s.on = -1; if (q) WORLD.bear(q.kind, q.n, s.x, p.kind === 'pirate' ? 220 : 90); return flames(p, dt);
      }
      s.air = 1; s.on = -1; s.vf = s.drop = 0; s.top = s.y; s.soft = 0; if (!/sit|down|hurt|roll|away|gone/.test(s.mode)) set(s, 'idle');
    }
    s.vf = Math.min(560, s.vf + PEOPLE.GRAV * dt); if (s.vx) { const nx = s.x + s.vx * dt; if (nx < s.lo + 6 || nx > s.hi - 6 || WORLD.rock(nx, s.y - 1)) s.vx = 0; else s.x = nx; }
    s.drop += s.vf * dt; const d = Math.trunc(s.drop); if (!d) return true; s.drop -= d; if (d < 0) { if (!s.over && solid(s.x, s.y + d - p.K.h * .7) === 1) { s.vf = 0; return true; } s.y += d; s.top = Math.min(s.top, s.y); return true; }
    const w = water(s.x, s.y + d - 3); if (w || s.y + d > H + 8) { drowned(p, w || { y: H }); return true; } const g = s.over ? -1 : ground(s.x, s.y + 1, s.y + d); if (g < 0) { s.y += d; return true; }
    s.y = g; s.air = 0; s.drop = 0; const fall = s.y - s.top, hard = fall > PEOPLE.HARD && !s.soft, v = s.vf; s.vf = 0; s.soft = 0; if (s.mode !== 'down') s.vx = 0; say('personland', s, { kind: p.kind, v, hard: hard ? 1 : 0 }); s.top = s.y;
    if (s.mode === 'down') { if (!s.ph && v > 120) { s.air = 1; s.soft = 1; s.vf = -v * .3; s.vx *= .5; s.ph = 1; } else if (s.ph < 2) { s.ph = 2; s.t = 0; } return true; }
    if (hard) { const h = { move: 'fall', power: 1, dir: sgn(s.x - S.x) }; if (p.kind === 'pirate') fatHit(p, h); else fell(p, h, 'fall'); return true; }
    if (s.mode === 'sit') s.wake = 1; else if (s.mode === 'idle') s.wait = .12; return false;
  }
  /* real fire is worth one blow, once; the flames of their own pots they know */
  function flames(p, dt) { const s = p.state; if (s.char || beaten(p) || p.kind === 'poor') return false; s.heat = WORLD.burns(s.x - 5, s.y - 20, s.x + 5, s.y) && !pots.some(q => q.state.at === 'burn' && Math.abs(q.state.x - s.x) < 26) ? s.heat + dt : 0; if (s.heat > .2) { s.char = 1; say('personburn', s, { kind: p.kind }); p.hit({ id: 0, from: 'world', move: 'fire', power: 1, dir: -s.face }); return true; } return false; }
  /* a step to the side inside his own stretch */
  const go = (s, dx) => { const nx = s.x + dx; if (nx < s.lo + 4 && dx < 0 || nx > s.hi - 4 && dx > 0) return false; return MON.go(s, dx); };
  const faceTo = (s, d) => { if (d !== s.face) { s.face = d; s.turnT = .12; } };
  function crowded(p, v) { const s = p.state; for (const o of all) { const q = o.state; if (o === p || o.kind === 'poor' || beaten(o) || q.mode === 'sit' || Math.abs(q.y - s.y) > 14) continue; const e = q.x - s.x; if (e * v > 0 && Math.abs(e) < (p.kind === 'pirate' || o.kind === 'pirate' ? 26 : p.kind === o.kind ? 20 : 12)) return true; } return false; }
  function apart(p, dt) { const s = p.state; for (const o of all) { const q = o.state; if (o === p || o.kind === 'poor' || beaten(o) || q.mode === 'sit' || Math.abs(q.y - s.y) > 14) continue; const e = s.x - q.x, n = p.nr > o.nr; if (Math.abs(e) < 19 && (Math.abs(e) > .01 ? Math.abs(S.x - s.x) > Math.abs(S.x - q.x) || (Math.abs(S.x - s.x) === Math.abs(S.x - q.x) && n) : n)) { go(s, (e > .01 ? 1 : e < -.01 ? -1 : n ? 1 : -1) * 30 * dt); return; } } }

  /* ---- what he does ---- */
  function live(p, dt) {
    const s = p.state, K = p.K; if (s.mode === 'gone' || s.mode === 'away') return; const dx = S.x - s.x, ad = Math.abs(dx), dy = S.y - s.y; s.t += dt; s.jolt += dt; s.turnT = Math.max(0, s.turnT - dt); s.safe = Math.max(0, s.safe - dt);
    if (s.mode === 'down') return out(p, dt); if (ad > 460 && s.mode === 'sit') return; if (p.kind === 'poor') return poor(p, dt, dx, ad, dy);
    if (carried(p, dt)) return; if (s.mode === 'sit') return sits(p, dt, dx, ad, dy);
    if (s.mode === 'rise') { if (s.t >= K.rise) { set(s, 'idle'); s.cool = p.kind === 'pirate' ? .25 : rr(.05, .25); } return; }
    if (!p.away && ad > PEOPLE.FORGET) { s.lost += dt; if (s.lost > 1 && Math.abs(S.x - s.post) > PEOPLE.FORGET) p.reset(); return; } s.lost = 0;
    s.cool = Math.max(0, s.cool - dt); s.wait = Math.max(0, s.wait - dt); s.stuck = Math.max(0, s.stuck - dt); if (p.kind === 'potman') juggle(p, dt); if (p.kind === 'pirate') return fat(p, dt, dx, ad, dy);
    if (s.mode === 'hurt') { if (Math.abs(s.vx) > 4) { if (!go(s, s.vx * dt)) { const x = s.x + s.vx * dt; if (Math.abs(s.vx) > 60 && x > s.lo + 6 && x < s.hi - 6 && !WORLD.rock(x, s.y)) s.x = x; else s.vx = 0; } s.vx *= 1 - 9 * dt; } if (s.t >= K.stagger) { set(s, 'idle'); s.vx = 0; s.cool = Math.max(s.cool, .15); } return; }
    if (p.kind === 'beggar') knife(p, dt, dx, ad, dy); else thrower(p, dt, dx, ad, dy);
  }
  function sits(p, dt, dx, ad, dy) {
    const s = p.state, K = p.K; if (Math.abs(s.post - s.x) > 1) { s.x = s.post; s.y = settle(s.x, s.y); }
    if (p.kind === 'potman') juggle(p, dt); if (p.kind === 'beggar') { s.tellT += dt; s.tell -= dt; if (s.tell <= 0) { s.tell = rr(3.2, 6); s.tellT = 0; faceTo(s, sgn(dx)); if (ad < 220) say('persontell', s, { kind: p.kind }); } }
    if (s.late >= 0) { s.late -= dt; if (s.late < 0) s.wake = 1; }
    if (!s.wake && s.late < 0 && fair() && ad < K.see + Math.max(0, -S.vx * sgn(dx)) * K.rush && Math.abs(dy) < K.seeY && !WORLD.between(s.x, S.x, s.y)) { let c = 0; for (const o of all) { const q = o.state; if (o !== p && Math.abs(q.x - s.x) < 150) c = Math.max(c, q.late >= 0 ? q.late + .18 : q.mode === 'rise' ? .18 - q.t : 0); } if (c > 0) s.late = c; else s.wake = 1; }
    if (s.wake) { s.wake = 0; s.late = -1; s.face = sgn(dx); set(s, 'rise'); s.cool = .2; say('personrise', s, { kind: p.kind }); }
  }
  /* walks with v px a second in the direction of the hero (or away, v < 0). false: he can not */
  function stride(p, v, dt) { const s = p.state; if (!v || s.wait > 0) return still(p, dt); if ((s.stuck > 0 && v * s.stuckD > 0) || crowded(p, v)) return still(p, dt); if (!go(s, v * dt)) { s.stuck = .6; s.stuckD = v; return still(p, dt); } if (s.mode === 'idle') set(s, 'walk'); s.v = v * s.face < 0 ? -1 : 1; const was = Math.floor(s.p / 15); s.p += Math.abs(v) * dt; if (Math.floor(s.p / 15) !== was && Math.abs(S.x - s.x) < 240) say('personstep', s, { kind: p.kind, n: Math.floor(s.p / 15) & 1 }); return true; }
  function still(p, dt) { const s = p.state; if (s.mode === 'walk') { set(s, 'idle'); s.wait = .1; } s.v = 0; apart(p, dt); return false; }
  /* does he still follow the hero? He gives up the one who has run past, and who is far above or below */
  function follows(p, dx, dy) { const s = p.state, K = p.K, ad = Math.abs(dx); if (!fair()) return false; if (p.away || s.lo > 0 || s.hi < W) return ad < 460; return ad < K.lose && Math.abs(dy) < 190 && !(S.x - s.post > K.give + 170 && dx > K.give); }
  function look(p, dt, dx, ad) { const s = p.state; if (ad > 8 && sgn(dx) !== s.face) { s.react += dt; if (s.react > p.K.react) { s.react = 0; faceTo(s, sgn(dx)); } } else s.react = 0; }

  /* the beggar thief: comes near, lifts the dagger high, lunges */
  function knife(p, dt, dx, ad, dy) {
    const s = p.state, K = p.K;
    if (s.mode === 'wind') { if (s.t < K.wind * .6 && dx * s.face < -6) faceTo(s, sgn(dx)); if (ad < K.room && Math.abs(dy) < 26) go(s, -s.face * K.back * dt); if (s.t >= K.wind) { set(s, 'act'); s.hitDone = 0; say('stab', s, { dir: s.face }); } return; }
    if (s.mode === 'act') {
      if (dx * s.face > 13 || s.hitDone || dx * s.face < 0) go(s, s.face * K.dash * dt * (s.hitDone ? .3 : 1)); const [a, b, c, d] = K.reach, x0 = s.x + (s.face > 0 ? a : -c), x1 = s.x + (s.face > 0 ? c : -a);
      if (!s.hitDone && s.t > .03 && x1 > S.x - HALF && x0 < S.x + HALF && s.y + b < S.y && s.y + d > S.y - BH && !WORLD.between(s.x, S.x, s.y)) { s.hitDone = 1; sim.hurtHero({ power: 1, dir: s.face, from: 'dagger', x: clamp((x0 + x1) / 2, S.x - 6, S.x + 6), y: clamp(s.y - 15, S.y - 24, S.y - 4) }); }
      if (s.t >= K.act) { set(s, 'rest'); } return;
    }
    if (ad < K.room && Math.abs(dy) < 26) go(s, -sgn(dx || -s.face) * K.back * dt);
    if (s.mode === 'rest') { if (s.t >= K.rest) { set(s, 'idle'); s.cool = rr(K.cool[0], K.cool[1]); } return; }
    if (!follows(p, dx, dy)) { s.gaveUp = 1; if (p.away || fair()) return still(p, dt); const h = s.post - s.x; if (Math.abs(h) > 4) { faceTo(s, sgn(h)); stride(p, sgn(h) * K.walk * .6, dt); } else still(p, dt); return; } s.gaveUp = 0; look(p, dt, dx, ad);
    /* the hero stands on something above him: after a while he jumps up; below him: he jumps down */
    if (S.ground && Math.abs(dy) > 20 && ad < 120) { s.high += dt; if (s.high > K.climb) { s.high = 0; if (leap(p, dx, dy)) return; } } else s.high = Math.max(0, s.high - dt);
    const close = Math.abs(dy) < 30; if (close && s.cool <= 0 && ad < K.from && sgn(dx) === s.face && M.knife <= 0 && !all.some(o => o !== p && o.kind === 'beggar' && /wind|act/.test(o.state.mode) && Math.abs(o.state.x - s.x) < 160)) { M.knife = K.gap; set(s, 'wind'); say('personwind', s, { kind: p.kind, dir: s.face }); return; }
    const d = sgn(dx); stride(p, close && ad < K.near ? -d * K.back : ad > (s.mode === 'walk' && s.v > 0 ? K.stop : K.far) && !(Math.abs(dy) > 20 && ad < 30) ? d * K.walk : 0, dt);
  }
  /* a jump up onto what carries the hero, or down to him */
  function leap(p, dx, dy) {
    const s = p.state, d = sgn(dx || 1), up = -dy; if (up > p.K.leap || up < -90) return false; const vy = Math.sqrt(2 * PEOPLE.GRAV * (Math.max(0, up) + 14)), T = vy / PEOPLE.GRAV + Math.sqrt(2 * 14 / PEOPLE.GRAV) + (up < 0 ? .25 : 0), v = clamp(dx / T, -150, 150); if (solid(s.x, s.y - 32) === 1) return false;
    Object.assign(s, { air: 1, vf: -vy, vx: Math.abs(dx) < 12 ? d * 20 : v, soft: 1, top: s.y, drop: 0 }); faceTo(s, d); set(s, 'idle'); say('personjump', s, { kind: p.kind }); return true;
  }

  /* the fire pot man: three pots always on their way round. j: part of a turn done; has: which of the three there are; at every third of a turn his near hand takes one */
  function juggle(p, dt) { const s = p.state; if (!/^(sit|rise|idle|walk)$/.test(s.mode)) return; const was = Math.floor(s.j * 3 + 1e-9); s.j += dt / p.K.turn; const now = Math.floor(s.j * 3 + 1e-9); s.pass = now !== was ? 1 : 0; if (s.pass) { if (s.has !== 7) s.has |= 1 << (5 - now % 3) % 3; if (Math.abs(S.x - s.x) < 200) say('juggle', s, { n: now % 3 }); } if (s.j >= 1) s.j -= 1; }
  function thrower(p, dt, dx, ad, dy) {
    const s = p.state, K = p.K;
    if (s.mode === 'wind') { if (s.t < K.wind * .7 && dx * s.face < -6) faceTo(s, sgn(dx)); if (s.t >= K.wind) { set(s, 'act'); if (fair()) hurl(p); } return; }
    if (s.mode === 'act') { if (s.t >= K.act) set(s, 'rest'); return; } if (s.mode === 'rest') { if (s.t >= K.rest) { set(s, 'idle'); s.cool = rr(K.cool[0], K.cool[1]); } return; }
    if (!follows(p, dx, dy)) { s.gaveUp = 1; return still(p, dt); } s.gaveUp = 0; look(p, dt, dx, ad);
    if (s.pass && s.has === 7 && s.cool <= 0 && M.air <= 0 && ad < K.from && ad > K.close && Math.abs(dy) < 120 && sgn(dx) === s.face && seen(s.x, 4)) { M.air = K.wind + PEOPLE.TOKEN; set(s, 'wind'); say('potup', s, { dir: s.face }); return; }
    const d = sgn(dx); stride(p, ad < (s.v < 0 ? K.near + 14 : K.near) ? -d * K.back : ad > (s.v > 0 ? K.far - 26 : K.far) || !seen(s.x, s.v > 0 ? -8 : 0) ? d * K.walk : 0, dt);
  }
  /* in a high arc to where the hero will be */
  function hurl(p) {
    const s = p.state, P = PEOPLE.pot, q = pots.find(q => q.state.at === 'off'); if (!q) return; const x = s.x + s.face * 11, y = s.y - 30, aim = S.x + S.vx * P.air * rr(.4, .9) + rr(-9, 9), v = clamp((aim - x) / P.air, -240, 240), to = S.ground ? S.y : S.foot;
    Object.assign(q.state, { at: 'fly', x, y, vx: v, vy: clamp((to - 4 - y) / P.air - P.grav * P.air / 2, -460, -120), t: 0, back: 0, id: 0, who: p.nr, lit: 0 }); say('pot', q.state, { dir: s.face });
  }
  function addPot() {
    const s = {}, P = PEOPLE.pot, t = { kind: 'firepot', material: 'clay', state: s, reset() { Object.assign(s, { at: 'off', x: 0, y: 0, vx: 0, vy: 0, t: 0, back: 0, id: 0, who: 0, lit: 0 }); }, box: () => s.at === 'fly' && !s.back ? { x0: s.x - 7, x1: s.x + 7, y0: s.y - 7, y1: s.y + 7 } : null,
      hit(h) { if (h.from === 'monster' || h.from === 'people') return false; aimed(s, h, P.back, P.grav, P.up); s.id = ++S.hitId; s.t = 0; say('potback', s, { dir: h.dir, move: h.move }); return true; },      // every blow sends it back, to the next one of them
      step(dt) {
        if (s.at === 'off') return; s.t += dt;
        if (s.at === 'burn') { if (s.t > P.burn) s.at = 'off'; else if (s.t > .1 && s.t < P.burn - .25 && S.ground && Math.abs(s.x - S.x) < P.wide && Math.abs(s.y - S.y) < 16) sim.hurtHero({ power: 1, dir: Math.abs(S.vx) > 20 ? -sgn(S.vx) : sgn(S.x - s.x), from: 'fire', x: S.x, y: S.y - 4 }); return; }
        s.vy += P.grav * dt; s.x += s.vx * dt; s.y += s.vy * dt; if (s.x < 4 || s.x > W - 4 || s.y > H || s.t > 4) { s.at = 'off'; return; }
        const w = water(s.x, s.y); if (w) { s.at = 'off'; say('potwater', { x: s.x, y: w.y }); return; }
        if (s.back) { const q = others(s, 11); if (q && q.hit({ id: s.id, from: 'hero', move: 'pot', power: 2, dir: sgn(s.vx), pass: 0 })) { burst(s, q.state.y); return; } }
        else if (fair() && Math.abs(s.x - S.x) < 9 && s.y > S.y - 27 && s.y < S.y) { const dir = sgn(s.vx), y = S.y; sim.hurtHero({ power: 1, dir, from: 'pot', x: S.x - dir * 4, y: s.y }); const g = ground(s.x, Math.round(s.y), Math.round(y) + 60); burst(s, g < 0 ? y : g); return; }
        if (solid(s.x + sgn(s.vx) * 4, s.y) === 1 && s.vy < 60) { const g = ground(s.x - sgn(s.vx) * 5, Math.round(s.y), Math.min(H - 1, Math.round(s.y) + 90)); s.x -= sgn(s.vx) * 5; if (g < 0) { s.at = 'off'; return; } burst(s, g); return; }
        if (s.vy > 0) { const g = ground(s.x, Math.round(s.y - s.vy * dt) + 3, Math.round(s.y) + 4); if (g >= 0) burst(s, g); }
      } };
    t.reset(); pots.push(sim.addTarget(t));
  }
  function burst(s, y) { s.at = 'burn'; s.t = 0; s.y = y; say('potfire', s, { back: s.back }); for (const d of [-8, 0, 8]) WORLD.T.flames.push({ x: s.x + d, y: y - 3, vx: d * 2, vy: -20, t: 0, life: 1, on: 0 }); if (WORLD.T.flames.length > 40) WORLD.T.flames.splice(0, WORLD.T.flames.length - 40); }
  /* sent back: towards the nearest of them in this direction, else just away */
  function aimed(s, h, v, grav, up) { let b = null, bd = 300; for (const o of all) { const q = o.state, e = (q.x - s.x) * h.dir; if (o.kind !== 'poor' && !beaten(o) && e > -4 && e < bd && Math.abs(q.y - s.y) < 110) { bd = e; b = q; } } s.back = 1; if (b) { const T = Math.max(.1, bd / v); s.vx = h.dir * Math.max(v * .6, Math.min(v, bd / T)); s.vy = clamp((b.y - 16 - s.y) / T - grav * T / 2, -420, 200); } else { s.vx = h.dir * v; s.vy = -up; } }
  const others = (s, r) => all.find(o => o.kind !== 'poor' && !beaten(o) && !(o.state.safe > 0) && Math.abs(o.state.x - s.x) < r + (o.kind === 'pirate' ? 5 : 0) && s.y > o.state.y - o.K.h - 6 && s.y < o.state.y + 8);

  /* ---- the fat pirate ---- */
  const men = p => all.some(o => o.kind === 'beggar' && awake(o) && Math.abs(o.state.x - p.state.x) < 240);      // as long as his men fight he stays behind them and throws
  function fat(p, dt, dx, ad, dy) {
    const s = p.state, K = p.K, A = K.clap, B = K.barrel, Hi = K.hit, level = Math.abs(dy) < 50;
    if (s.slide > 0) { s.slide -= dt; if (!go(s, s.dir * Hi.push / Hi.t * dt)) { const x = s.x + s.dir * 1.2; if (!WORLD.rock(x, s.y) && x > s.lo + 8 && x < s.hi - 8) s.x = x; else s.slide = 0; } }
    if (!/roll|back|up|flee/.test(s.mode) && ad < 15 && S.y > s.y - 30 && S.y < s.y + 12 && S.mode === 'play') { const d = sgn(dx); for (let i = 0; i < 2 && Math.abs(S.x - s.x) < 15; i++) shove(d); if (S.vx * d < 0) S.vx = 0; }      // nobody runs through a fat man
    if (s.mode === 'roll') { if (s.t >= Hi.t) set(s, 'back'); return; } if (s.mode === 'back') { if (s.t >= Hi.lie - Hi.t) { set(s, 'up'); s.face = sgn(dx); } return; }
    if (s.mode === 'up') { if (s.t >= Hi.up) answer(p, dx, ad); return; }
    if (s.mode === 'flee') { if (!go(s, s.face * Hi.flee[1] * dt) || s.t > Hi.flee[0]) { faceTo(s, sgn(dx)); raise(p, 1); } return; }
    if (s.mode === 'open') {
      if (s.angry && ad > 20 && s.t < Hi.angry - Hi.storm[2]) { s.face = sgn(dx); s.p += Hi.storm[1] * dt; go(s, s.face * Hi.storm[1] * dt); } else if (s.t < A.wind - A.sure && dx * s.face < -4) s.face = sgn(dx);
      if (s.t >= (s.angry ? Hi.angry : A.wind)) { s.angry = 0; set(s, 'clap'); s.hitDone = 0; say('clap', s, { dir: s.face, x: s.x + s.face * 25, y: s.y - 21 }); } return;
    }
    if (s.mode === 'clap') {
      const d = dx * s.face; if (!s.hitDone && d > -6 && d < A.reach && S.y > s.y - A.high && S.y < s.y + 20 && fair()) { s.hitDone = 1; if (sim.hurtHero({ power: A.cost, dir: s.face, from: 'clap', x: S.x - s.face * 3, y: S.y - 18 })) { M.push = A.push; M.pushD = s.face; M.daze = A.daze; say('dazed', S, { dir: s.face }); } }
      if (s.t >= A.act) set(s, 'sore'); return;
    }
    if (s.mode === 'sore') { if (s.t >= A.rest) { if (s.hp < 2 && !s.fled) { answer(p, dx, ad); return; } set(s, 'idle'); s.cool = .15; } return; }
    if (s.mode === 'throw') { if (s.t >= .36) { set(s, 'idle'); s.cool = B.rest * rr(.9, 1.2); } return; }
    const care = follows(p, dx, dy); if (care && s.mode !== 'lift') look(p, dt, dx, ad);
    if (s.mode === 'lift') {
      if (ad > 8) { s.react += dt; if (sgn(dx) !== s.face && s.react > .2) { faceTo(s, sgn(dx)); s.react = 0; } } s.v = 0; const up = s.t > (s.quick ? Hi.quick : B.wind); if (!care && up && s.t > 4) { letgo(p); set(s, 'idle'); return; }
      if (ad < A.from && level && !s.quick && care) { letgo(p); wide(p, 0); return; }      // the hero is too near for it: he drops it and claps
      if (!up) return; if (ad > B.from[0] && ad < B.from[1] && seen(s.x, 4) && M.air <= 0 && care && sgn(dx) === s.face && Math.abs(dy) < 70) { M.air = PEOPLE.TOKEN; roll(p, s.face); return; }
      const v = ad >= B.from[1] - 4 || !seen(s.x, 4) ? K.walk : ad <= B.from[0] && !s.quick ? men(p) && ad > 48 ? -K.walk : K.walk : ad <= B.from[0] ? -K.walk : 0; if (v && care) { s.v = sgn(v); if (go(s, s.face * v * dt)) s.p += Math.abs(v) * dt; else { s.v = 0; if (v < 0 && s.quick) { s.quick = 0; } } } return;
    }
    if (!care) return still(p, dt);
    if (s.cool <= 0 && ad < A.from && level && sgn(dx) === s.face) { wide(p, 0); return; }
    if (s.cool <= 0 && ad > B.from[0] && level && sgn(dx) === s.face && !(ad > 210)) { raise(p, 0); return; }
    const d = sgn(dx); stride(p, men(p) && ad > 48 && ad < B.from[1] ? ad < B.from[0] + 12 ? -d * K.walk : 0 : ad > A.from * .8 ? d * K.walk : 0, dt);
  }
  function wide(p, angry) { const s = p.state; set(s, 'open'); s.angry = angry; s.react = 0; say('clapwarn', s, { dir: s.face, angry }); }
  function raise(p, quick) { const s = p.state; set(s, 'lift'); s.quick = quick; s.v = 0; s.react = 0; say('barrelup', s, { dir: s.face, quick }); }
  /* after a hit: first he is furious, then he is ashamed */
  function answer(p, dx, ad) { const s = p.state; s.face = sgn(dx); if (s.hp === 1 && !s.fled) { s.fled = 1; s.face = -sgn(dx); set(s, 'flee'); say('pirateflee', s, { dir: s.face }); } else if (ad < p.K.hit.storm[0]) wide(p, 1); else raise(p, 1); }
  function fatHit(p, h) {
    const s = p.state, A = p.K.clap; if (beaten(p) || s.safe > 0 || rubble(s, h)) return false; h = near(p, h); const held = s.mode === 'lift' && s.t > .3; s.hp--; s.safe = p.K.hit.lie + p.K.hit.up; s.jolt = 0; s.dir = h.dir || sgn(s.x - S.x);
    say('personhurt', s, { kind: 'pirate', hp: s.hp, dir: s.dir, power: h.power, move: h.move, how: held ? 'barrel' : 'hit' }); if (held) say('barrelburst', { x: s.x, y: s.y - 34 }, { how: 'head', dir: s.dir });
    if (s.hp <= 0) { fell(p, Object.assign({}, h, { dir: s.dir })); return true; }
    if (s.mode === 'clap' || (s.mode === 'open' && (s.angry || s.t > A.wind - A.sure))) return true;      // too late: it counts, but the clap comes
    s.slide = p.K.hit.t; s.face = -s.dir; set(s, 'roll'); say('pirateroll', s, { dir: s.dir, hp: s.hp }); return true;
  }
  /* ---- barrels ---- */
  function roll(p, dir) {
    const s = p.state, B = p.K.barrel, q = barrels.find(q => q.state.at === 'off'); if (!q) return null; s.face = dir || s.face; set(s, 'throw'); s.quick = 0;
    Object.assign(q.state, { at: 'fly', x: s.x + s.face * 8, y: s.y - 38, vx: s.face * B.land / B.air, vy: -(PEOPLE.GRAV * B.air * B.air / 2 - 30) / B.air, v: B.v, t: 0, back: 0, far: 0, p: 0, id: ++S.hitId, past: 0, soon: 0, hitT: 0 }); say('barrel', q.state, { dir: s.face }); return q;
  }
  /* he lets go of it: it stays there as a thing of the world, to be lifted and thrown */
  function letgo(p) { const s = p.state; cask(s.x - s.face * 14, s.y - 20, -s.face * 46, 0); say('barreldrop', s, { dir: -s.face }); }
  function cask(x, y, vx, vy) { const old = M.casks.filter(c => { const b = WORLD.P.b[c[0]]; return b && b.on && b.seq === c[1]; }); if (old.length > 3) { const b = WORLD.P.b[old[0][0]]; WORLD.smash(b, 1, 1); old.shift(); } const b = WORLD.spawn('cask', x, y, { vx, vy, va: vx / 8 }); if (b) old.push([b.n, b.seq]); M.casks = old; return b; }
  function addBarrel() {
    const B = PEOPLE.pirate.barrel, s = {}, t = { kind: 'barrel', material: 'wood', state: s, reset() { Object.assign(s, { at: 'off', x: 0, y: 0, vx: 0, vy: 0, v: 0, t: 0, back: 0, far: 0, p: 0, id: 0, past: 0, soon: 0, hitT: 0 }); }, box: () => s.at !== 'off' ? { x0: s.x - B.r, x1: s.x + B.r, y0: s.y - B.r, y1: s.y + B.r } : null,
      hit(h) { if (h.from === 'monster' || h.from === 'people') return false; if (/^(blade|slam|slamwave|thrown)$/.test(h.move)) { breaks(s, h.move, h.dir); return true; } if (s.back) return false; s.back = 1; s.far = 0; s.vx = (h.dir || 1) * B.back; s.v = B.back; s.vy = -70; s.at = 'fly'; s.id = ++S.hitId; say('barrelback', s, { dir: h.dir }); return true; },
      step(dt) {
        if (s.at === 'off') return; const d = sgn(s.vx); s.t += dt; s.x += s.vx * dt; s.p += s.vx * dt; s.far += Math.abs(s.vx) * dt; if (s.x < 8 || s.x > W - 8 || s.y > H) { s.at = 'off'; return; }
        const w = water(s.x, s.y + 2); if (w) { s.at = 'off'; say('potwater', { x: s.x, y: w.y }, { big: 1 }); return; }
        if (solid(s.x + d * B.r, s.y - 4) === 1) return breaks(s, 'wall', d);
        if (s.at === 'fly') { s.vy += PEOPLE.GRAV * dt; const y = s.y; s.y += s.vy * dt; if (s.vy > 0) { const g = ground(s.x, Math.round(y) + B.r - 1, Math.round(s.y) + B.r); if (g >= 0) { s.y = g - B.r; s.at = 'roll'; s.vx = d * s.v; say('barrelland', s, { v: s.vy, dir: d }); s.vy = 0; } } }
        else { const g = ground(s.x, Math.round(s.y) + B.r - 7, Math.round(s.y) + B.r + 7); if (g < 0) { s.at = 'fly'; s.vy = 0; } else s.y = g - B.r; if (s.far > B.life - 70) s.vx = d * Math.max(24, s.v * (B.life - s.far) / 70); if (s.far >= B.life - 4 && !s.back) { cask(s.x, s.y, d * 20, 0); s.at = 'off'; return; } if (s.far > B.life + 90) { breaks(s, 'end', d); return; } }
        for (let i = 0; i < sim.targets.length; i++) { const T = sim.targets[i].t; if (T.body === undefined) continue; const b = T.box(); if (!b || b === Infinity || s.x + B.r < b.x0 || s.x - B.r > b.x1 || s.y + B.r - 2 < b.y0 || s.y - B.r > b.y1 || sim.targets[i].seen.includes(s.id)) continue; sim.targets[i].seen.push(s.id); if (sim.targets[i].seen.length > 8) sim.targets[i].seen.shift(); T.hit({ id: s.id, from: 'thrown', move: 'thrown', self: -1, mass: 500, power: 2, dir: d, pass: 0, x0: s.x - B.r, x1: s.x + B.r, y0: s.y - B.r, y1: s.y + B.r }); }
        if (!s.back) {
          if (fair() && Math.abs(s.x - S.x) < B.r + 5 && s.y + B.r > S.y - BH && s.y - B.r + 2 < S.y) { const how = S.y < s.y + 2 && S.vy > 0 ? 'on' : ''; sim.hurtHero({ power: B.cost, dir: d, from: 'barrel', x: S.x - d * 4, y: s.y }); return breaks(s, 'hero' + how, d); }
          for (const o of all) { const q = o.state; if (o.kind === 'beggar' && /idle|walk/.test(q.mode) && !q.air && s.at === 'roll' && (q.x - s.x) * d > 4 && (q.x - s.x) * d < 26 && Math.abs(q.y - s.y - B.r) < 10) { Object.assign(q, { air: 1, vf: -230, vx: 0, soft: 1, top: q.y, drop: 0 }); set(q, 'idle'); say('personjump', q, { kind: o.kind, how: 'hop' }); } }      // his men know it and hop over it
        } else { const o = others(s, 14); if (o && o.hit({ id: s.id, from: 'hero', move: 'barrel', power: 3, dir: d, pass: 0 })) { if (o.kind === 'pirate') breaks(s, 'pirate', d); } }
      } };
    t.reset(); barrels.push(sim.addTarget(t));
  }
  function breaks(s, how, dir) { s.at = 'off'; say('barrelburst', s, { how, dir: dir || 1 }); }

  /* ---- the real beggar: nobody can hurt him, he only gets a fright ---- */
  function poor(p, dt, dx, ad, dy) {
    const s = p.state; if (carried(p, dt)) return; s.tell -= dt;
    const loud = ad < 200 && ((S.act && MOVES[S.act].box && ad < PEOPLE.poor.scare && Math.abs(dy) < 40) || S.events.some(e => /^(slam|potfire|barrelburst|smash|clap|personhurt)$/.test(e.type) && Math.abs(e.x - s.x) < 60 && Math.abs(e.y - s.y) < 50) || pots.some(q => q.state.at === 'fly' && Math.abs(q.state.x - s.x) < 40) || barrels.some(q => q.state.at !== 'off' && Math.abs(q.state.x - s.x) < 46));
    if (loud) { if (s.mode !== 'cower') { set(s, 'cower'); M.scared++; say('beggarscared', s); } s.calm = 1.3; } s.calm = Math.max(0, s.calm - dt);
    if (s.mode === 'cower') { if (s.calm <= 0) set(s, 'sit'); return; } const close = ad < PEOPLE.poor.near && Math.abs(dy) < 30;
    if (s.mode === 'sit') { if (close) faceTo(s, sgn(dx)); if (close && ad > 9 && s.tell <= 0) { set(s, !s.thanked && S.stillT > .5 ? 'thank' : 'look'); if (s.mode === 'thank') { s.thanked = 1; say('thanks', s); } else say('poorlook', s); } return; }
    if (s.mode === 'look' && s.t > 1 && !close) { set(s, 'sit'); s.tell = 1; } if (s.mode === 'look' && close && !s.thanked && S.stillT > .7 && s.t > .5) { s.thanked = 1; set(s, 'thank'); say('thanks', s); } if (s.mode === 'thank' && s.t > 1.5) { set(s, 'sit'); s.tell = 2; }
  }

  /* ---- beaten: he lies there with stars round his head, turns over, crawls off and is gone ---- */
  function out(p, dt) {
    const s = p.state, [v, T, F] = PEOPLE.CRAWL; if (s.ph < 2 || s.air) { carried(p, dt); if (s.mode === 'down' && s.t > 3 && s.ph < 2) { s.ph = 2; s.t = 0; } return; }
    if (s.ph === 2) { if (Math.abs(s.vx) > 3) { if (!go(s, s.vx * dt)) s.vx = 0; s.vx *= 1 - 7 * dt; } if (s.t > PEOPLE.LIES) { s.ph = 3; s.t = 0; s.vx = 0; s.face = s.out !== null ? sgn(s.out - s.x) : S.x < s.x ? 1 : -1; say('personcrawl', s, { kind: p.kind }); } if (carried(p, dt)) return; return; }
    if (s.ph === 3) { if (carried(p, dt)) return; const far = s.out === null ? 1e9 : Math.abs(s.out - s.x); if (s.plop && far < 4) { Object.assign(s, { ph: 4, air: 1, over: 1, soft: 1, vf: -170, vx: s.face * 40, top: s.y, drop: 0, t: 0 }); say('personjump', s, { kind: p.kind, how: 'over' }); return; } s.p += v * dt; if (!go(s, s.face * (s.out !== null ? 60 : v) * dt) && !s.plop) s.t += dt; if (!s.plop && s.t > T) { s.ph = 5; s.t = 0; } if (s.t > 4) { s.ph = 5; s.t = 0; } return; }
    if (s.ph === 4) { carried(p, dt); if (s.mode !== 'gone' && s.t > .85) { say('personwater', s, { kind: p.kind }); set(s, 'gone'); } return; }
    if (s.t > F) set(s, 'gone'); else { s.p += v * dt; go(s, s.face * v * dt); }
  }

  /* pushed: never into a wall, up small steps, never over an edge */
  function shove(d) { let up = 0; while (up < 4 && sim.blocked(Math.floor(S.x + d + .5), Math.floor(S.y) - up)) up++; if (up > 3 || (S.ground && !sim.support(S.x + d + d * HALF, S.y - 5, S.y + 5, S.t))) return false; S.x += d; if (up) S.y = Math.floor(S.y) - up; return true; }

  /* ---- what all share; runs last ---- */
  const group = { kind: 'people', material: 'flesh', state: M, box: () => null, hit: () => false, reset() { Object.assign(M, { rng: 48271, look: .6, knife: 0, air: 0, combo: 0, comboT: 0, beaten: 0, scared: 0, push: 0, pushD: 1, pushR: 0, daze: 0, casks: [], grab: 0 }); },
    step(dt) {
      if (S.moveT > .15 || (!S.ground && Math.abs(S.vx) > 50)) M.look += (S.face - M.look) * 1.7 * dt; M.knife = Math.max(0, M.knife - dt); M.air = Math.max(0, M.air - dt); M.comboT = Math.max(0, M.comboT - dt); M.daze = Math.max(0, M.daze - dt);
      if (M.push > 0) { if (S.mode !== 'play') M.push = 0; else { M.pushR += 230 * dt; while (M.pushR >= 1 && M.push > 0) { M.pushR--; M.push--; if (!shove(M.pushD)) M.push = 0; } } }
      if (S.events.some(e => e.type === 'heroback')) { M.look = .6; M.daze = M.push = 0; for (const q of pots.concat(barrels)) q.reset(); for (const p of all) if (!p.away && p.kind !== 'poor' && !beaten(p)) p.reset(); else if (p.away && awake(p)) p.state.cool = 1.2; }
    } };
  M.rng = 48271; KINDS.cask = { r: 8, mat: 'wood', hp: 4, brk: 300, run: 'shove', grab: 1, stand: 1, sp: ['cask'] }; if (!PARTS.cask) PARTS.cask = [['bplank_a', -4, -3], ['bplank_b', 4, -3], ['bplank_c', 0, 4], ['bplank_l', -5, 3], ['bplank_r', 5, 3]]; WORLD.MAKE.cask = (x, y, o) => WORLD.spawn('cask', x, y - 8, { stands: 1 });
  group.reset(); for (const q of PLAY.people || []) add(q); for (let i = 0; i < 5; i++) addPot(); for (let i = 0; i < 4; i++) addBarrel(); sim.addTarget(group);

  /* a rolling barrel is taken like any other thing: the moment he grabs, it becomes one */
  function input(i) {
    const press = i & 32 && !(M.grab & 32); M.grab = i; if (press && S.mode === 'play' && S.grab && S.grab.at === 'free') { const q = barrels.find(q => q.state.at !== 'off' && !q.state.back && Math.abs(q.state.x - S.x - S.face * 8) < 24 && Math.abs(q.state.y - S.y + 8) < 24); if (q) { const s = q.state; s.at = 'off'; cask(s.x, s.y, 0, 0); say('barrelcatch', s, { dir: S.face }); } }
    return M.daze > 0 && S.mode === 'play' ? 0 : i;
  }
  const api = { all, pots, barrels, shared: M, input, group: g => all.filter(p => p.g === g), awake, beaten, roll,
    come(p, x, y, how = {}) {
      const s = p.state; p.reset(); s.x = s.post = x; s.y = y === undefined ? settle(x, 200) : settle(x, y); s.posty = s.y; s.face = sgn(S.x - x); if (how.sit) { set(s, 'sit'); return p; }
      if (how.hop) { const f = how.hop < 0 ? -1 : 1, up = 26; Object.assign(s, { mode: 'idle', was: '', t: 0, x: x - f * 20, y: s.y + 6, air: 1, soft: 1, vf: -Math.sqrt(2 * PEOPLE.GRAV * up), vx: f * 46, top: s.y }); say('personjump', s, { kind: p.kind, how: 'in' }); return p; }
      set(s, 'rise'); if (how.door) { set(s, 'idle'); s.cool = .3; say('personrise', s, { kind: p.kind, how: 'door' }); } else say('personrise', s, { kind: p.kind, how: 'come' }); return p;
    },
    /* what flies, rolls and burns now, for programmed players */
    shots: () => pots.map((q, i) => ({ id: 'pot' + i, what: q.state.at === 'burn' ? 'fire' : 'pot', x: q.state.x, y: q.state.y, vx: q.state.at === 'burn' ? 0 : q.state.vx, back: q.state.back, on: q.state.at !== 'off' })).concat(barrels.map((q, i) => ({ id: 'barrel' + i, what: 'barrel', x: q.state.x, y: q.state.y, vx: q.state.vx, back: q.state.back, on: q.state.at !== 'off' }))).filter(q => q.on),
    busy: (x, r) => all.some(p => awake(p) && Math.abs(p.state.x - x) < r),
    drive() { let n = 0, big = 0; for (const p of all) if (awake(p) && !p.state.gaveUp && Math.abs(p.state.x - S.x) < 260) { n++; if (p.kind === 'pirate') big = 1; } return n ? Math.min(1, .28 + .12 * n + .3 * big) : 0; },
    /* the x that must be in the picture too: a pirate with a barrel */
    keep() { const p = all.find(p => p.kind === 'pirate' && awake(p) && Math.abs(p.state.x - S.x) < 170); return p ? p.state.x : undefined; } };
  if (PLAY.test) api.wish = () => { const k = api.keep(); return k === undefined ? null : { at: .5, keep: k }; };
  return api;
}
if (typeof module !== 'undefined') module.exports = { PEOPLE, addPeople };
