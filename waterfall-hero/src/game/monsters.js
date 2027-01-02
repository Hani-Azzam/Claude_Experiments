/* Monsters and the hero's health. Rules only: deterministic, 120 steps a second, own seeded dice, no drawing and no sound.
   Everything is a target of sim.js (see SHARED-PLAN.md), so save, load and RESET work by themselves.
     addHealth(sim)           gives sim.hurtHero({ power, dir, from, x, y }) -> true if it hurt: the only way anything touches the hero
     addMonsters(sim, level, art)  level = { monsters: [[kind, x, y], ...], start: { x, y, lantern, zone } }; call it after everything else that is a target
                              art = assets/monsters.json: which bones each picture shows, when they click, where the arrow starts. Never changes what a monster does
   monsters-view.js draws from the same state; names and times of the pictures: docs/monster-sprites.md. */

/* ---- numbers to tune ---- */
const HEALTH = { on: true, full: 10, safe: .8, shown: .2, push: 7, pushT: .12, down: 1.3, safeBack: 1.6 };      // seconds and pixels. on: false = nothing can hurt him (he still flinches)
const MONSTERS = {
  /* hp: how many blows he takes; every swing and each pass of the blade is one (see HITS). From the first blow on he is drawn with bones missing (pictures skel_s2_, skel_b2_). stagger: seconds he reels after it. wakeX/wakeY: he rises when the hero is this near; rush: seconds of a running hero's way on top, so the rise is seen before he arrives. hears: or when something loud happens this near.
     sight: follows the hero within this, lose: gives up beyond it, leash: never farther from home. walk: px a second (the hero runs 110).
     near..far: stays between these distances, room: closer than this he makes way (the hero never stands inside him). The archer hears him from farther away: he needs time for an arrow. react: seconds before he turns round. lands: seconds into the cut until the blade is down in front of him and hurts. gap: seconds between two attacks of this kind by anyone in a group */
  sword: { hp: 2, stagger: .45, weapon: 'sword', wakeX: 90, rush: .28, wakeY: 54, hears: 110, sight: 230, lose: 300, leash: 340, rise: 1.25, walk: 52, back: 48, near: 20, stop: 27, far: 33, room: 15, react: .3, turn: .18,
    attack: 'cut', from: 36, high: 34, wind: .45, act: .12, rest: .75, cool: [.35, .8], gap: 1.05, lands: .045, step: 7, box: [2, -32, 30, -3], damage: 1 },
  bow: { hp: 2, stagger: .45, weapon: 'bow', wakeX: 126, rush: .17, wakeY: 54, hears: 110, sight: 230, lose: 300, leash: 260, rise: 1.25, walk: 42, back: 34, near: 58, stop: 104, far: 128, room: 24, react: .3, turn: .18,
    attack: 'shot', from: 215, high: 95, wind: .9, act: .12, rest: .7, cool: [.95, 1.25], gap: .95, aimed: .12, damage: 1 }
};
/* how many blows one hit is worth (all others 1), what weighs as much as a medium rock (754; a small one is 271), CLOSE: who stands this near when the slam lands is hit by the blow itself, not by its wave, how far the first blow pushes him back (pixels),
   and how long a heap that was struck needs to stand up. Until its skull is on (two thirds of that) it only jolts: nobody is gone before he has risen */
const HITS = { slam: 2, heavy: 2, HEAVY: 700, CLOSE: 28 }, KNOCK = { swing1: 8, swing2: 8, swing3: 13, air: 9, blade: 9, arrow: 6, bash: 11, thrown: 11, slamwave: 13, other: 8 }, JOLTED = .65, SKULL_ON = .67, ONE_PRESS = .45;
/* [one] among things: a strong blow pushes this much farther, and over an edge; how high he steps onto a log or a slab; the fall that breaks him (px a second: 260 is about 35 px); seconds in flames until his bones are black */
const AMONG = { PUSH: 2.2, STRONG: { swing3: 1, bash: 1, thrown: 1, slamwave: 1, slam: 1 }, RUBBLE: 220, CLIMB: 12, OVER: 38, BREAKS: 260, FIRE: .16, JUMP_DOWN: 40 };
/* [one] the second half of a fight (after: 1 in the list of the level): seconds of quiet once the last one of the first half has fallen, seconds between two of them, how near to the hero and how far from him one may push up, and how many may be up around him by then */
const WAITS = { QUIET: .7, GAP: .55, NEAR: 38, FAR: 250, MOST: 4 };
/* px a second. An arrow needs 0.75 s from the edge of the narrow (195 px) picture to the hero, after 0.9 s of drawing the bow; grav makes the flat arc */
const ARROW = { glint: .12, speed: 190, grav: 70, steep: .47, from: { '': [19, -20], _u: [17, -25], _d: [18, -14] }, half: 6, max: 12, stuck: 5, fade: .8, life: 4, back: 330, backStrong: 420,
  sword: { swing1: 'back', swing2: 'back', swing3: 'back', air: 'cut', blade: 'cut', bash: 'back' } };                // what the hero's moves do to an arrow
const BONES = { max: 120, grav: 900, life: 5.5, fade: 1.2, bounce: .42, deep: .7 };
/* used only without assets/monsters.json (the art says for every picture which bones it shows, and where). The real list: kind, where it sits in a skeleton that faces right; r: half its thickness, l: half its length, lie: turn steps (of 16) between two ways to lie */
const PIECE = { skull: { r: 4, l: 4, lie: 0 }, ribs: { r: 4, l: 4, lie: 4 }, pelvis: { r: 2, l: 3, lie: 8 }, arm: { r: 1, l: 3, lie: 8 }, hand: { r: 1, l: 3, lie: 8 }, thigh: { r: 1, l: 4, lie: 8 }, shin: { r: 1, l: 4, lie: 8 },
  sword: { r: 2, l: 9, lie: 8 }, bow: { r: 3, l: 9, lie: 8, off: 4 }, arrow: { r: 1, l: 6, lie: 8 }, arrow_a: { r: 1, l: 3, lie: 8 }, arrow_b: { r: 1, l: 3, lie: 8 } };
const SKELETON = [['skull', 1, -27], ['ribs', 0, -18], ['pelvis', 0, -12], ['arm', -4, -19], ['arm', 4, -19], ['hand', -6, -14], ['hand', 7, -15], ['thigh', -2, -9], ['thigh', 2, -9], ['shin', -3, -4], ['shin', 3, -4]];
const HELD = { sword: ['sword', 11, -14], bow: ['bow', 9, -18] };
/* how bones fly: speed along the hit, speed up, and how much each differs; times (.75 + .25 x power). FAN: on top of that away from his middle, px a second for each px: so they open like a fan and do not fall in one heap */
const FLY = { swing1: [150, 150, .8], swing2: [115, 215, .8], swing3: [210, 205, .8], air: [140, 150, .9], blade: [235, 150, .9], bash: [180, 180, .8], slam: [70, 265, .9], slamwave: [150, 190, .9], thrown: [165, 160, .8], arrow: [140, 130, .8], other: [110, 120, .8] }, FAN = [4, 5], COMBO = .6;      // COMBO: skeletons that break within this many seconds count as one blow (event break: n)
const ASLEEP = 'asleep', WAKING = 'waking', IDLE = 'idle', WALK = 'walking', TURN = 'turning', WIND = 'winding', ACT = 'attacking', REST = 'recovering', HURT = 'hurt', BROKEN = 'broken', GONE = 'gone';
const CLICKS = [1, 3, 5, 7, 9, 10].map(i => i / 12);                // parts of the rise at which a bone clicks into place: feet, legs, ribs, arms, skull, weapon
const FORGET = 480, STEP_UP = 6, STEP_DOWN = 6;                          // farther than any picture is wide: an unseen skeleton lies down at home again; largest step up and down

/* ---- the hero's health ---- */
function addHealth(sim) {
  if (sim.health) return sim.health; const S = sim.S, st = {}, HALF = sim.LV.physics.body_w / 2;
  const t = { kind: 'health', material: 'flesh', state: st, box: () => null, hit: () => false,
    reset() { Object.assign(st, { hp: HEALTH.full, safe: 0, hurtT: 9, dir: 1, push: 0, due: 0, downs: 0, backT: 9 }); },
    step(dt) {
      st.safe = Math.max(0, st.safe - dt); st.hurtT += dt; st.backT += dt;
      if (S.events.some(e => e.type === 'respawn')) { if (!sim.LV.one) st.hp = HEALTH.full; st.safe = HEALTH.safeBack; st.push = 0; st.due = 0; }      // out of the water: as new; in a real level it does not heal him
      if (sim.LV.one && st.hp < HEALTH.full && st.hp > 0 && S.mode === 'play' && warm()) { st.hp = HEALTH.full; sim.ev('heal', { x: S.x, y: S.y }); }      // [one] a lantern makes him whole: when he lights it, comes back to it, or stands at it with nobody up around him
      if (S.mode === 'down') {
        S.vx = 0; S.act = null; pose('kneel', 'slam', 2);
        if (S.modeT >= HEALTH.down) { S.mode = 'play'; S.modeT = 0; sim.goCheckpoint(S.checkpoint); S.prevIn = 255; st.hp = HEALTH.full; st.safe = HEALTH.safeBack; st.backT = 0; sim.ev('heroback', { x: S.x, y: S.y }); }
        return;
      }
      if (S.mode !== 'play') { st.push = 0; return; }
      if (st.push > 0) {                                            // a small shove: only on firm ground, never while he strikes, never over an edge or into rock or water
        const d = Math.min(st.push, HEALTH.push * dt / HEALTH.pushT); st.push -= d; const nx = S.x + st.dir * d;
        let up = 0; const xi = Math.floor(nx + .5), yi = Math.floor(S.y); while (up < 4 && sim.blocked(xi, yi - up)) up++;
        if (S.ground && !S.act && S.kind < 3 && up < 4 && sim.support(nx + st.dir * HALF, S.y - 5, S.y + 5, S.t)) { S.x = nx; if (up) S.y = yi - up; } else st.push = 0;
      }
      if (st.due && S.ground) { st.due = 0; st.downs++; S.mode = 'down'; S.modeT = 0; S.vx = S.vy = 0; S.act = null; sim.ev('herodown', { x: S.x, y: S.y, dir: st.dir }); return; }
      if (st.hurtT < HEALTH.shown && !S.act && S.ground && Math.abs(S.vx) < 20) pose('hurt', null, 0);
    } };
  const warm = () => S.events.some(e => e.type === 'lantern' || e.type === 'checkpoint') || sim.LV.lanterns.some((l, i) => S.lit[i] && Math.abs(l.x - S.x) < 12 && S.y > l.y - 40 && S.y < l.y + 6) && !(sim.monsters && sim.monsters.all.some(t => !/asleep|broken|gone/.test(t.state.mode) && Math.abs(t.state.x - S.x) < 220))/*[two]*/ && !(sim.people && sim.people.busy && sim.people.busy(S.x, 220))/*[/two]*/;
  const pose = (name, or, f) => { const n = POSES[name] ? name : or; if (!n) return; if (POSES[name] && name === 'kneel') f = frameAt(POSES[n], S.modeT); S.state = n; S.frame = Math.min(f, POSES[n].hand.length - 1); const h = POSES[n].hand[S.frame]; S.hand.x = S.x + S.face * h[0]; S.hand.y = S.y + h[1]; S.hand.dir = h[2]; S.hand.behind = h[3]; };
  sim.hurtHero = h => {
    if (S.mode !== 'play' || st.safe > 0 || st.due || S.slam.at === 'dive') return false; const dir = h.dir < 0 ? -1 : 1;      // nothing stops him while he dives (0.1 s)
    if (HEALTH.on) st.hp = Math.max(0, st.hp - (h.power || 1)); st.safe = HEALTH.safe; st.hurtT = 0; st.dir = dir; st.push = HEALTH.push;
    sim.ev('herohurt', { x: h.x === undefined ? S.x - dir * 5 : h.x, y: h.y === undefined ? S.y - 16 : h.y, dir, power: h.power || 1, from: h.from, hp: st.hp }); if (HEALTH.on && st.hp <= 0) st.due = 1; return true;
  };
  t.reset(); sim.addTarget(t); return sim.health = t;
}

/* ---- monsters ---- */
function addMonsters(sim, level, ART) {
  const S = sim.S, LV = sim.LV, G = sim.GRID, W = LV.w, H = LV.h, HALF = LV.physics.body_w / 2, BH = LV.physics.body_h, clamp = (v, a, b) => v < a ? a : v > b ? b : v;
  const health = addHealth(sim), M = {}, all = [], arrows = [], loose = { b: [] };                                       // M: what the group shares
  const rnd = () => (M.rng = M.rng * 16807 % 2147483647) / 2147483647, rr = (a, b) => a + (b - a) * rnd();
  const dice = () => (M.dice = M.dice * 16807 % 2147483647) / 2147483647, br = (a, b) => a + (b - a) * dice();            // the bones have their own dice: the art may change, the fight stays the same
  ART = ART || null;
  const WORLD = LV.one && sim.world ? sim.world : null, rocky = x => LV.stone ? LV.stone.some(q => x > q[0] && x < q[1]) : x > 1540 && x < 2300;      // [one] things and skeletons share one world
  const DEEP = LV.water.filter(w => w.kind === 'deep'), SHALLOW = LV.water.filter(w => w.kind !== 'deep');
  const solid = (x, y) => { x |= 0; y |= 0; return x < 0 || x >= W ? 1 : y < 0 || y >= H ? 0 : G[y * W + x]; };
  const inDeep = (x, y) => { for (const w of DEEP) if (x > w.x0 && x < w.x1 && y > w.y) return w; return null; };

  /* ---- ground: rock and firm ledges only; moon stones, lily pads and logs do not count, so nobody is carried or dropped ---- */
  const under = { kind: 0, n: -1 };                                // what the last ground() found: 0 rock, 6 a thing, 7 a bridge
  function ground(x, y0, y1) { const g = rockAt(x, y0, y1); under.kind = 0; under.n = -1; if (!WORLD) return g; const q = WORLD.floor(x, Math.max(0, y0), g >= 0 ? g - 1 : y1); if (!q) return g; under.kind = q.kind; under.n = q.n; return q.y; }
  function rockAt(x, y0, y1) { const xi = Math.floor(x + .5); for (let y = Math.max(0, y0); y <= y1 && y < H; y++) for (let q = xi - HALF, r = y * W; q < xi + HALF; q++) if (q >= 0 && q < W && G[r + q]) return y; return -1; }
  function foot(x, y) { const xi = Math.floor(x + .5); for (let j = 0; j < (WORLD ? 9 : 5) && y + j < H; j++) for (let q = xi - 2; q <= xi + 2; q++) if (G[(y + j) * W + q]) return true; return !!WORLD && !!WORLD.floor(x, y, y + 4, 2); }      // not only the tip of a toe
  /* a step to the side; false (and no step) at an edge, a wall or water */
  function go(s, dx) {
    const nx = s.x + dx; if (Math.floor(nx + .5) === Math.floor(s.x + .5)) { s.x = nx; return true; }                // still on the same pixel: nothing new to look at
    const big = WORLD && WORLD.stops(Math.floor(nx + .5), s.y, Math.floor(s.x + .5)), on = WORLD && WORLD.floor(nx + (dx > 0 ? 3 : -3), s.y - (big ? AMONG.OVER : AMONG.CLIMB), s.y - STEP_UP - 1, 3), y = on ? on.y : ground(nx, s.y - STEP_UP, s.y + STEP_DOWN); if (WORLD && !on && (y < 0 || !foot(nx + (dx > 0 ? 2 : -2), y)) && (s.hunt || (s.on >= 0 && WORLD.P.b[s.on].r)) && down(s, nx, dx)) return true;
    if (y < 0 || (!on && !foot(nx + (dx > 0 ? 2 : -2), y)) || (WORLD ? wall(s, nx, y) : sim.blocked(Math.floor(nx + .5), y))) return false;
    for (const w of DEEP) if (nx > w.x0 - 8 && nx < w.x1 + 8 && y > w.y - 3) return false; for (const w of SHALLOW) if (nx > w.x0 && nx < w.x1 && y > w.y + 12) return false;
    if (WORLD) s.dy += s.y - y; s.x = nx; s.y = y; return true;
  }
  const wall = (s, x, y) => WORLD.rock(x, y) || WORLD.stops(Math.floor(x + .5), y, Math.floor(s.x + .5));
  /* in the last stand a swordsman does not wait on a slab, nor the last archer: he jumps down. Everyone climbs over a huge rock in his way */
  function down(s, nx, dx) { const g = ground(nx, s.y + 7, s.y + AMONG.JUMP_DOWN); if (g < 0 || inDeep(nx, g - 2) || wall(s, nx, s.y)) return false; s.x = nx; s.soft = 1; s.vx = Math.sign(dx) * 40; return true; }
  const settle = (x, y) => { for (let d = 0; d < 40; d++) for (const q of d ? [y + d, y - d] : [y]) { const g = ground(x, q, q); if (g >= 0 && ground(x, q - 1, q - 1) < 0 && !(WORLD ? WORLD.rock(x, g) : sim.blocked(Math.floor(x + .5), g))) return g; } return y; };
  /* [one] he lies down at home. What carried him there may be broken: then on the next firm ground */
  function lieDown(t) {
    t.reset(); const s = t.state; if (!WORLD || t.pool || ground(s.x, s.y - 4, s.y + 6) >= 0) return;
    for (let d = 0; d < 120; d += 4) for (const x of [s.x - d, s.x + d]) { const y = ground(x, s.y - 30, H - 1); if (y >= 0 && !inDeep(x, y - 2) && ground(x, y - 8, y - 1) < 0 && !WORLD.rock(x, y)) { s.x = x; s.y = y; return; } }
  }

  /* ---- what the hero could see on a narrow upright phone. Made from his own movement and not from the real camera: then a run is the same on every screen ---- */
  const seen = (x, more) => { const a = S.x - 72 + 30 * M.look; return x > a - more && x < a + 180 + more; };
  const fair = () => S.mode === 'play' && health.state.hp > 0;
  const say = (type, s, o) => sim.ev(type, Object.assign({ x: s.x, y: s.y, kind: s.kind, id: s.nr }, o));      // id: number of the arrow, so that its whistle can end

  function clear(x0, y0, x1, y1) { const n = Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)) / 3) || 1; for (let i = 0; i <= n; i++) if (solid(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) === 1) return false; return true; }
  const set = (s, mode) => { s.was = s.mode; s.mode = mode; s.t = 0; };
  function wake(s, late) { if (s.mode !== ASLEEP || s.late >= 0) return; s.late = late || 0; }
  function noise(x, y, far) { for (const t of all) { const s = t.state; if (s.mode === ASLEEP && Math.abs(s.x - x) < far && Math.abs(s.y - y) < 60 && !(WORLD && WORLD.between(s.x, S.x, s.y))) wake(s, rr(0, .25)); } }

  /* ---- one skeleton ---- */
  function add(kind, x, y, o) {
    const K = MONSTERS[kind], home = { x, y: settle(x, y) }, s = {}, n = all.length, second = WORLD && o && o.after || 0, first = { x: home.x, y: home.y };
    const t = { kind, material: 'bone', state: s, home, K, n: o ? o.g || o.n : 0, second,
      reset() { Object.assign(s, { kind, mode: ASLEEP, was: ASLEEP, t: 0, x: home.x, y: home.y, face: S.x < home.x ? -1 : 1, hp: K.hp, late: -1, p: 0, clicks: 0, cool: 0, waitT: 0, stuck: 0, turnT: 0, behind: 0, rise: K.rise, jolt: 9, care: false, stuckD: 0, v: 1, hitDone: 0, aimX: 0, aimY: 0, vx: 0, vf: 0, drop: 0, dy: 0, on: -1, onx: 0, sink: 0, soft: 0, shove: 0, heat: 0, char: 0, hunt: 0, poor: 0, chip: 0, cut: 0, cutId: 0, hint: 3 + (n * 37 % 50) / 10, hintT: 9, lostT: 0, jaw: 0, tight: 0, beat: 1 + (n * 37 % 50) / 160 }); if (second) { s.mode = GONE; s.due = 1; home.x = first.x; home.y = first.y; } },
      box() {
        if (s.mode === BROKEN || s.mode === GONE || s.sink) return null; const up = s.mode === ASLEEP ? 0 : s.mode === WAKING ? s.t / s.rise : 1, w = 11 - 4 * up;
        return { x0: s.x - w, x1: s.x + w, y0: s.y - 10 - 20 * up, y1: s.y };
      },
      hit(h) { return struck(t, h); }, step(dt) { live(t, dt); } };
    t.reset(); all.push(sim.addTarget(t)); return t;
  }
  /* [one] the second half of a fight: who is due now, and where the earth opens for him */
  const beaten = t => t.state.mode === BROKEN || t.state.mode === GONE || t.state.sink > 0, called = n => { for (const q of all) if (q.n === n && !q.second && !beaten(q)) return false; return true; };
  const joined = (a, b, y) => { for (let x = a; Math.abs(x - b) > 8; x += b > a ? 8 : -8) if (ground(x, y - 30, y + 30) < 0) return false; return true; };      // no water and no gap between his place and the other one
  function spot(t, rough) { const h = t.home; for (const d of [0, 28, -28, 56, -56, 84, -84, 112, -112, 140, -140]) { const x = h.x + d, y = ground(x, h.y - 30, h.y + 30); if (Math.abs(x - S.x) < WAITS.NEAR || y < 0 || ground(x, y - 6, y - 1) >= 0 || (rough ? !foot(x, y) : !foot(x - 8, y) || !foot(x + 8, y)) || inDeep(x, y - 2) || SHALLOW.some(w => x > w.x0 - 8 && x < w.x1 + 8) || Math.abs(y - h.y) > (d ? 12 : 30) || !joined(h.x, x, h.y) || WORLD.rock(x, y) || all.some(o => o !== t && !beaten(o) && Math.abs(o.state.x - x) < 26 && Math.abs(o.state.y - y) < 20)) continue; return [x, y]; } return null; }
  function callUp(dt) {
    M.call = Math.max(0, M.call - dt); if (S.events.some(e => e.type === 'break' && e.material === 'bone' || e.type === 'bonegone')) M.call = Math.max(M.call, WAITS.QUIET); if (M.call > 0 || !fair()) return;
    let up = 0; for (const q of all) if (!beaten(q) && q.state.mode !== ASLEEP && Math.abs(q.state.x - S.x) < 260) up++;
    for (const t of all) { const s = t.state; if (!t.second || !s.due || up >= WAITS.MOST || Math.abs(t.home.x - S.x) > WAITS.FAR || Math.abs(t.home.y - S.y) > 90 || !called(t.second)) continue; const p = spot(t, M.held > 1); if (!p) { M.held += dt; continue; } M.held = 0; s.due = 0; s.mode = ASLEEP; s.x = p[0]; s.y = p[1]; s.late = .05; M.call = WAITS.GAP; sim.ev('ambush', { x: s.x, y: s.y, kind: s.kind }); return; }
  }
  const coming = (a, b) => { const t = all.find(t => t.second && t.state.due && t.home.x > a && t.home.x < b && called(t.second)); return t ? t.home.x : 0; };      // for the automatic players: where somebody is still on his way
  function struck(t, h) {
    const s = t.state, K = t.K; if (h.from === 'monster' || s.mode === BROKEN || s.mode === GONE) return false;
    if (WORLD && h.from === 'thrown' && !h.burst) { const q = WORLD.P.b[h.self]; if (q && q.piece && !(q.hurled > 0) && q.m < HITS.HEAVY) return false; if (q && q.piece && q.m < AMONG.RUBBLE) { if (s.chip > 0) return false; s.chip = .7; } }      // small bits of broken things fly past him; only what the hero threw by hand is a blow, and a shower of it is one, not ten
    if (WORLD && spared(s, h)) return h.from === 'hero';
    if (/^slam/.test(h.move)) h = Object.assign({}, h, { move: Math.abs(s.x - S.slam.x) < HITS.CLOSE && Math.abs(s.y - S.slam.y) < 12 ? 'slam' : h.move, dir: s.x === S.x ? h.dir : s.x < S.x ? -1 : 1 });                // the slam throws everyone away from the hero, to both sides
    const n = blows(h);
    if (n < 2 && s.hp < 2 && s.mode === WAKING && s.rise < K.rise && s.t / s.rise < SKULL_ON) { s.jolt = 0; say('monhurt', s, { how: 'jolt', dir: h.dir, power: h.power }); return true; }
    if (s.hp <= n) { shatter(t, h); return true; }
    const whole = s.hp === K.hp, how = s.mode === ASLEEP ? 'heap' : s.mode === WAKING ? 'rising' : 'hit'; if (whole) shed(t, h); s.hp -= n; s.jolt = 0; s.jaw = 0;
    if (s.mode === ASLEEP) { s.late = -1; s.face = S.x < s.x ? -1 : 1; s.clicks = 0; s.rise = JOLTED; set(s, WAKING); say('wake', s); }
    else if (s.mode !== WAKING) { s.behind = h.dir === s.face ? 1 : 0; set(s, HURT); s.turnT = 0; s.shove = WORLD && AMONG.STRONG[h.move] ? 1 : 0; s.vx = h.dir * (KNOCK[h.move] || KNOCK.other) * 9.6 * (s.shove ? AMONG.PUSH : 1); }
    say('monhurt', s, { how, dir: h.dir, power: h.power, move: h.move }); return true;
  }
  /* what the same swing sent flying is no second hit for him, and the other way round: one press, one hit */
  function spared(s, h) {
    if (/^(swing|air)/.test(h.move)) { if (s.cutId === h.id) return true; s.cut = ONE_PRESS; return false; }
    if (h.from !== 'thrown' || h.burst) return false; if (s.cut > 0) return true; if (/^(swing|air)/.test(S.act || '')) s.cutId = S.actId; return false;
  }
  function blows(h) { if (h.burst) return HITS.heavy; if (HITS[h.move]) return HITS[h.move]; if (h.from !== 'thrown') return 1; const q = h.mass || (sim.world && sim.world.P && sim.world.P.b[h.self] || {}).m; return (q === undefined ? h.power >= 2.5 : q >= HITS.HEAVY) ? HITS.heavy : 1; }
  /* [one] his place in the world of things: he goes with what carries him, his weight rests on it, and when it is gone he falls. true: he is in the air or in the water and does nothing else */
  function carried(t, dt) {
    const s = t.state; if (s.chip > 0) s.chip -= dt; if (s.cut > 0) s.cut -= dt; if (s.dy) s.dy = Math.abs(s.dy) < 110 * dt ? 0 : s.dy - Math.sign(s.dy) * 110 * dt; if (s.sink) return sinks(t, dt);
    if (!(s.vf > 0)) {
      const g = ground(s.x, s.y - STEP_UP, s.y + 8); if (g >= 0) {
        if (g !== s.y) { s.dy += s.y - g; s.y = g; } if (!foot(s.x, g)) { const d = foot(s.x - 5, g) ? 1 : foot(s.x + 5, g) ? -1 : 0; if (d && !WORLD.rock(s.x + d, g)) s.x += d * 50 * dt; } if (!under.kind) { s.on = -1; return flames(t, dt); }
        if (under.kind === 6) { const b = WORLD.P.b[under.n]; if (s.on === b.n) { const dx = clamp(b.x - s.onx, -4, 4); if (dx && !WORLD.rock(s.x + dx, s.y)) s.x += dx; } s.on = b.n; s.onx = b.x; } WORLD.bear(under.kind, under.n, s.x, 90); return flames(t, dt);
      }
      s.on = -1; s.drop = 0; if (!/asleep|waking|hurt/.test(s.mode)) { set(s, IDLE); s.turnT = 0; }
    }
    s.vf = Math.min(560, s.vf + 1000 * dt); s.drop += s.vf * dt; if (s.vx) { const nx = s.x + s.vx * dt; if (nx < 10 || nx > W - 10 || WORLD.rock(nx, s.y)) s.vx = 0; else s.x = nx; s.vx *= 1 - 1.2 * dt; }
    const y = s.y + Math.floor(s.drop); if (y === s.y) return true; const g = ground(s.x, s.y + 1, y); s.drop -= Math.floor(s.drop); if (g < 0) { s.y = y; const w = inDeep(s.x, y - 3); if (w || y > H + 4) { s.sink = w ? w.y : H; s.vf = 0; say('bonewater', s, { y: s.sink, big: 1 }); sim.ev('bonegone', { x: s.x, y: s.sink, kind: s.kind, how: 'water' }); } return true; }
    if (!foot(s.x, g)) { const d = foot(s.x - 5, g) ? 1 : foot(s.x + 5, g) ? -1 : 0; if (d && !WORLD.rock(s.x + d, g)) { s.y = g; s.vf = Math.min(s.vf, AMONG.BREAKS); s.vx = d * 60; return true; } }      // only the tip of a toe caught the edge: he slips off
    const hard = s.vf > AMONG.BREAKS && !s.soft; s.y = g; s.vf = s.drop = s.soft = s.vx = 0; if (hard) { shatter(t, { id: 0, move: 'other', power: 2, dir: S.x < s.x ? 1 : -1 }); return true; } say('monland', s); if (s.mode === ASLEEP) wake(s, 0); else if (s.mode === IDLE) s.waitT = .25; return false;
  }
  function sinks(t, dt) { const s = t.state; s.drop += 62 * dt; const n = Math.floor(s.drop); s.y += n; s.drop -= n; if (s.y > s.sink + 34) set(s, GONE); return true; }
  /* fire turns bones black and is worth one blow, once */
  function flames(t, dt) { const s = t.state; if (s.char) return false; s.heat = WORLD.burns(s.x - 5, s.y - 22, s.x + 5, s.y) ? s.heat + dt : 0; if (s.heat > AMONG.FIRE) { s.char = 1; sim.ev('boneburn', { x: s.x, y: s.y }); struck(t, { id: 0, from: 'world', move: 'fire', power: 1, dir: s.face }); return s.mode === BROKEN; } return false; }
  /* the first blow: the bones that are missing from now on fly off, from where they were in this picture */
  function shed(t, h) {
    const s = t.state, f = FLY[h.move] || FLY.other, now = skelFrame(ART, s), list = ART && ART.lost && ART.lost[now[0]] && ART.lost[now[0]][now[1]], g = s.kind === 'bow' ? 'b_' : 's_', L = s.face < 0;
    for (const [k, ox, oy, a] of list ? list.map(([k, x, y, a]) => [ART.kinds[k], x, y, a * 16 / turns(g, ART.kinds[k])]) : [['hand', 7, -15, 0], ['hand', 3, -19, 2]]) {
      let x = s.x + ox * s.face; const y = s.y + Math.min(-1, oy); if (solid(x, y) === 1) x = s.x;
      bone(k, x, y, h.dir * f[0] * br(.35, .95) + ox * s.face * 3, -f[1] * br(.65, 1.15), (br(14, 30) * (dice() < .3 ? -1 : 1)) * h.dir * (L ? -1 : 1), 1, a, list ? g : '', L);
    }
  }
  /* he falls apart: every bone starts where it was */
  function shatter(t, h) {
    const s = t.state, K = t.K, f = FLY[h.move] || FLY.other, pw = .75 + .25 * Math.min(5, h.power), low = s.mode === ASLEEP ? .3 : s.mode === WAKING ? .3 + .7 * s.t / s.rise : 1;
    M.black = s.char; const now = skelFrame(ART, s), list = ART && ART.bones && ART.bones[now[0]] && ART.bones[now[0]][now[1]], set1 = s.kind === 'bow' ? 'b_' : 's_', L = s.face < 0;
    const parts = list ? list.map(([k, x, y, a]) => { const q = ART.kinds[k], N = turns(set1, q); return [q, x, y, a * 16 / N]; }) : SKELETON.concat([HELD[K.weapon]]).map(([k, x, y]) => [k, x, y * low, k === 'thigh' || k === 'shin' ? 4 : 0]);
    for (const [k, ox, oy, a] of parts) {
      const lift = /^skull/.test(k) ? 1.35 : oy > -10 ? .75 : 1, v = f[0] * pw * (1 - f[2] / 2 + f[2] * dice()), up = f[1] * pw * lift * (1 - f[2] / 2 + f[2] * dice());
      let x = s.x + ox * s.face, y = s.y + Math.min(-1, oy); if (solid(x, y) === 1) x = s.x;
      bone(k, x, y, h.dir * v + ox * s.face * FAN[0] + br(-28, 28), -up + (Math.min(-1, oy) + 14) * FAN[1], (/^skull/.test(k) ? h.dir * (16 + 5 * h.power) : br(-1, 1) * (14 + 9 * h.power) + h.dir * 8) * (L ? -1 : 1), /skull|ribs|pelvis|sword|bow/.test(k) ? 0 : 1, a, list ? set1 : '', L);
    }
    M.black = 0; M.combo = M.comboT > 0 ? M.combo + 1 : 1; M.comboT = COMBO; set(s, BROKEN); say('break', s, { n: M.combo, y: s.y - 14 * low, dir: h.dir, power: h.power, move: h.move, material: 'bone' }); noise(s.x, s.y, 120);
  }

  function live(t, dt) {
    const s = t.state, K = t.K, dx = S.x - s.x, ad = Math.abs(dx), dy = S.y - s.y; if (s.mode === GONE) return; s.t += dt; s.jolt += dt;
    if (WORLD) { if (s.mode !== BROKEN && (ad < 420 || s.mode !== ASLEEP) && carried(t, dt)) return; }
    else if (s.mode !== BROKEN && ad < 400 && (s.vf > 0 || ground(s.x, s.y, s.y) < 0)) return fall(t, dt);                   // the ground slam broke the platform under him
    if (s.mode === BROKEN) { if (s.t > 1) set(s, GONE); return; }
    if (s.mode === ASLEEP) {
      if (s.late >= 0) { s.late -= dt; if (s.late <= 0) { s.late = -1; s.face = dx < 0 ? -1 : 1; s.clicks = 0; s.rise = K.rise; set(s, WAKING); say('wake', s); } return; }
      if (ad > 400) return; if (s.late < 0 && ad < K.wakeX + Math.max(0, -S.vx * Math.sign(dx)) * K.rush && Math.abs(dy) < K.wakeY && fair() && !(WORLD && WORLD.between(s.x, S.x, s.y))) { let c = 0; for (const o of all) { const q = o.state; if (o !== t && Math.abs(q.x - s.x) < 150) c = Math.max(c, q.late >= 0 ? q.late + .2 : q.mode === WAKING ? .2 - q.t : 0); } wake(s, c > 0 ? c + rr(0, .08) : 0); }      // never two at the same moment
      s.hintT += dt; s.hint -= dt; if (s.hint <= 0) { s.hint = rr(4, 9); s.hintT = 0; if (ad < 220) say('rattle', s); } return;
    }
    if (s.mode === WAKING) { const u = s.t / s.rise; while (s.clicks < K.clicks.length && u >= K.clicks[s.clicks]) say('bone', s, { n: s.clicks++ }); if (u >= 1) { set(s, IDLE); s.cool = .3; s.waitT = .3; if (s.hp === K.hp) { s.jaw = .42; say('jaw', s); } } return; }

    // nobody near: he lies down at home, unseen
    if (ad > FORGET && !t.pool) { s.lostT += dt; if (s.lostT > 1 && Math.abs(S.x - t.home.x) > FORGET) lieDown(t); return; } s.lostT = 0;
    s.jaw = Math.max(0, s.jaw - dt); s.cool = Math.max(0, s.cool - dt); s.waitT = Math.max(0, s.waitT - dt); s.stuck = Math.max(0, s.stuck - dt); s.tight = Math.max(0, s.tight - dt);
    if (s.mode === HURT) { if (Math.abs(s.vx) > 4) { if (!go(s, s.vx * dt) && !(s.shove && over(s, s.vx * dt))) s.vx = 0; if (!(s.shove && !foot(s.x, s.y) && Math.abs(s.vx) < 60)) s.vx *= 1 - 9 * dt; } if (s.t >= K.stagger) { set(s, IDLE); s.waitT = 0; } return; }
    if (ad < K.room && Math.abs(dy) < 26 && (s.mode === TURN || s.mode === WIND || s.mode === REST)) go(s, (dx > 0 || (dx === 0 && s.face > 0) ? -1 : 1) * K.back * dt);      // never inside the hero: he makes way
    if (s.mode === TURN) { if (s.t >= K.turn / 2 && s.t - dt < K.turn / 2) s.face = -s.face; if (s.t >= K.turn) { set(s, IDLE); s.turnT = 0; } return; }
    if (s.mode === WIND) {
      if (K.attack === 'shot' && dx * s.face < -12 && s.t < K.wind - K.aimed) { set(s, IDLE); s.cool = .4; s.turnT = K.react; return; }      // the hero ran past him: he does not shoot into the empty wood, he turns
      if (K.attack === 'shot' && s.t < K.wind - K.aimed) { s.aimX = S.x; s.aimY = S.y - BH / 2; }                      // he aims at where the hero is, and holds still for the last moment
      if (K.attack === 'shot' && s.t >= K.wind - K.aimed && s.t - dt < K.wind - K.aimed) say('aim', s, { dir: s.face });      // the clear moment before the shot
      if (K.attack === 'shot' && s.t >= K.wind && (!seen(s.x, 8) || !fair())) { set(s, IDLE); s.cool = .5; return; }         // the hero ran out of his sight: no arrow from outside the picture
      if (s.t >= K.wind) { set(s, ACT); s.hitDone = 0; if (K.attack === 'shot') loosen(t); else say('monswing', s, { dir: s.face }); } return;
    }
    if (s.mode === ACT) {
      if (K.attack === 'cut') { if (ad > 17) go(s, s.face * K.step * dt / K.act); const [a, b, c, d] = K.box, f = s.face, x0 = s.x + (f > 0 ? a : -c), x1 = s.x + (f > 0 ? c : -a); if (!s.hitDone && s.t >= K.lands && x1 > S.x - HALF && x0 < S.x + HALF && !(WORLD && WORLD.between(s.x, S.x, s.y)) && s.y + b < S.y && s.y + d > S.y - BH) { s.hitDone = 1; sim.hurtHero({ power: K.damage, dir: f, from: 'sword', x: clamp((x0 + x1) / 2, S.x - 6, S.x + 6), y: clamp(s.y - 17, S.y - 24, S.y - 4) }); } }
      if (s.t >= K.act) set(s, REST); return;
    }
    if (s.mode === REST) { if (s.t >= K.rest) { set(s, IDLE); s.cool = rr(K.cool[0], K.cool[1]); } return; }

    // idle or walking: what does he want?
    const shot = K.attack === 'shot'; if (t.pool) s.hunt = !shot || mates() === 1 ? 1 : 0; if (s.poor > 0) s.poor -= dt * .2; const near = shot && (s.hunt || s.poor > 1), far = near ? 84 : K.far, stop = near ? 70 : K.stop;      // the last one of a wave comes to him, and an archer whose arrows always meet something else
    const care = s.care = fair() && ad < (t.pool ? 460 : s.care ? K.lose : K.sight) && Math.abs(dy) < (s.care ? 180 : 130), want = care ? dx : home2(t); let dir = want < 0 ? -1 : 1, aw = Math.abs(want);
    if (care && ad > 9 && dir !== s.face) { s.turnT += dt; if (s.turnT > K.react) { set(s, TURN); return; } } else if (!care && aw > 4 && dir !== s.face) { set(s, TURN); return; } else s.turnT = 0;
    if (care && dir === s.face && s.cool <= 0 && ad < K.from && (ad >= K.room || s.tight > 0) && Math.abs(dy) < K.high && M.turn[t.kind] <= 0 && ready(t, dx)) {
      M.turn[t.kind] = K.gap; set(s, WIND); s.aimX = S.x; s.aimY = S.y - BH / 2; say(K.attack === 'cut' ? 'monwind' : 'draw', s, { dir: s.face }); return;
    }
    let v = 0;
    if (!care) { if (aw > 4) v = dir * K.walk * .7; }
    else if (K.attack === 'shot' && !seen(s.x, s.mode === WALK && s.v > 0 ? -5 : 0) && ad > 36) v = dir * K.walk;                     // out of the picture he cannot shoot: he comes closer
    else if (K.near && ad < K.near + (s.mode === WALK && s.v < 0 ? K.attack === 'cut' ? 4 : 14 : 0) && (K.attack === 'cut' || seen(s.x, -12))) v = -dir * K.back;                                                 // an archer steps back, facing the hero
    else if (ad > (s.mode === WALK && s.v > 0 ? stop : far)) v = dir * K.walk;
    if (v && care && !t.pool && Math.abs(s.x + v * .1 - t.home.x) > K.leash && (s.x - t.home.x) * v > 0) v = 0;
    if (v && crowded(t, v)) { if (ad < K.room) s.tight = .5; v = 0; } if (v && s.stuck > 0 && v * s.stuckD > 0) v = 0;
    if (!v) { if (s.mode === WALK && s.t > .12) { set(s, IDLE); s.waitT = .2; } else if (s.mode === IDLE) apart(t, dt); return; }
    if (s.mode === IDLE && s.waitT > 0) return;
    if (!go(s, v * dt)) { s.stuck = .7; s.stuckD = v; if (ad < K.room) s.tight = 1; if (s.mode === WALK) { set(s, IDLE); s.waitT = .2; } return; }
    if (s.mode === IDLE) set(s, WALK); s.v = v * s.face < 0 ? -1 : 1;
    const was = Math.floor(s.p); s.p += Math.abs(v) * dt / (ART && ART.px && ART.px[skelPose(s)[0]] || 6); const now = Math.floor(s.p); if (now !== was && (now & 3) === 0 && ad < 260) say('monstep', s, { worn: s.hp < K.hp ? 1 : 0, n: now >> 2 & 1, surface: under.kind === 7 || s.on >= 0 ? 'wood' : rocky(s.x) ? 'stone' : solid(s.x, s.y + 1) === 2 ? 'wood' : 'moss' });
  }
  /* [one] a strong blow sends him over the edge */
  function over(s, dx) { const x = s.x + dx; if (x < 10 || x > W - 10 || wall(s, x, s.y)) return false; s.x = x; return true; }
  /* down with the broken platform: a short way he keeps his feet, from higher up he falls to pieces */
  function fall(t, dt) {
    const s = t.state; s.vf = Math.min(560, s.vf + 1000 * dt); s.drop += s.vf * dt; const y = s.y + Math.floor(s.drop); if (y === s.y) return; const g = ground(s.x, s.y + 1, y), w = inDeep(s.x, y); s.drop -= Math.floor(s.drop);
    if (w || y > H) { say('bonewater', s, { y: w ? w.y : H }); set(s, GONE); return; } if (g < 0) { s.y = y; return; }
    const hard = s.vf > 260; s.y = g; s.vf = s.drop = 0; if (hard) shatter(t, { id: 0, move: 'other', power: 2, dir: S.x < s.x ? 1 : -1 });
  }
  const mates = () => { let n = 0; for (const t of all) if (t.pool && t.state.mode !== BROKEN && t.state.mode !== GONE) n++; return n; };
  const home2 = t => { const d = t.home.x - t.state.x; return t.state.stuck > 0 ? 0 : d; };                              // the way back to where he lay; an edge in between: he waits there
  /* may he strike now? */
  function ready(t, dx) {
    const s = t.state, K = t.K; if (K.attack === 'cut') { for (const o of all) if (o !== t && o.K === K && (o.state.mode === WIND || o.state.mode === ACT)) return false; return true; }
    if (!seen(s.x, 0)) return false; const [ox, oy] = nock(s), x = s.x + s.face * ox, y = s.y + oy, [vx, vy] = aim(x, y, S.x, S.y - BH / 2), T = Math.abs(S.x - x) / ARROW.speed;
    return Math.abs(y + vy * T + ARROW.grav * T * T / 2 - S.y + BH / 2) < BH / 2 + 2 && clear(x, y, S.x, S.y - BH / 2) && clear(s.x, y, x, y);
  }
  /* somebody of his own kind is in the way: keep a body's width apart */
  function crowded(t, v) { const s = t.state, d = s.mode === WALK ? 21 : 28; for (const o of all) { const q = o.state; if (o === t || q.mode === ASLEEP || q.mode === BROKEN || q.mode === GONE || Math.abs(q.y - s.y) > (WORLD ? 12 : 24) || (t.pool && s.kind !== q.kind)) continue; const e = q.x - s.x; if (e * v > 0 && Math.abs(e) < d) return true; } return false; }
  function apart(t, dt) { const s = t.state, n = all.indexOf(t); for (let i = 0; i < all.length; i++) { const q = all[i].state; if (i === n || q.mode === ASLEEP || q.mode === BROKEN || q.mode === GONE || Math.abs(q.y - s.y) > 24) continue; const e = s.x - q.x; if (Math.abs(e) < 22 && (Math.abs(e) > .01 ? Math.abs(S.x - s.x) > Math.abs(S.x - q.x) || (Math.abs(S.x - s.x) === Math.abs(S.x - q.x) && n > i) : n > i)) { go(s, (e > .01 ? 1 : e < -.01 ? -1 : n & 1 ? 1 : -1) * 26 * dt); return; } } }

  /* ---- arrows ---- */
  function aim(x, y, tx, ty) { const d = tx < x ? -1 : 1, T = Math.max(.12, Math.abs(tx - x) / ARROW.speed); return [d * ARROW.speed, clamp((ty - y) / T - ARROW.grav * T / 2, -ARROW.steep * ARROW.speed, ARROW.steep * ARROW.speed)]; }
  const nock = s => ART && ART.at && ART.at['skel_b_loose' + tilt(s)] || ARROW.from[tilt(s)];      // the same numbers, for a run without the art
  function loosen(t) {
    const s = t.state, [ox, oy] = nock(s), x = s.x + s.face * ox, y = s.y + oy, tx = (s.aimX - x) * s.face > 4 ? s.aimX : x + s.face * 60, [vx, vy] = aim(x, y, tx, s.aimY);
    let a = null; for (const q of arrows) if (q.state.at === 'off') { a = q; break; } if (!a) for (const q of arrows) if (q.state.at === 'stuck' && (!a || q.state.t > a.state.t)) a = q; if (!a) return;
    Object.assign(a.state, { at: 'fly', x, y, vx, vy, t: 0, by: 'monster', power: t.K.damage, on: -1, ox: 0, oy: 0, id: 0, who: all.indexOf(t) }); say('loose', s, { x, y, dir: s.face, id: a.state.nr });
  }
  function addArrow() {
    const s = {}, nr = arrows.length + 1, t = { kind: 'arrow', material: 'wood', state: s, reset() { Object.assign(s, { nr, at: 'off', x: 0, y: 0, vx: 0, vy: 0, t: 0, by: 'monster', power: 1, on: -1, ox: 0, oy: 0, id: 0, who: 0 }); },
      box: () => s.at === 'fly' && s.by === 'monster' ? { x0: s.x - 7, x1: s.x + 7, y0: s.y - 3, y1: s.y + 3 } : null,
      hit(h) {
        if (h.from === 'monster') return false; const how = s.vx * h.dir < 0 ? ARROW.sword[h.move] || 'cut' : 'cut';
        if (how === 'cut') { snap(s, h.dir * 60, h.dir); say('arrowhit', s, { how, dir: h.dir, material: 'wood' }); return true; }
        const v = h.power >= 3 ? ARROW.backStrong : ARROW.back; let b = null, bd = 300; for (const o of all) { const q = o.state, e = (q.x - s.x) * h.dir; if (q.mode !== BROKEN && q.mode !== GONE && q.mode !== ASLEEP && e > 4 && e < bd && Math.abs(q.y - S.y) < 90) { bd = e; b = q; } }
        s.by = 'hero'; s.vx = h.dir * v; s.vy = b ? clamp((b.y - 16 - s.y) * v / bd - ARROW.grav * bd / v / 2, -v * .5, v * .5) : -25; s.t = 0; s.power = h.power; s.id = ++S.hitId; say('arrowhit', s, { how, dir: h.dir, material: 'metal' }); return true;
      },
      step(dt) { if (s.at !== 'off') fly(s, dt); } };
    t.reset(); arrows.push(sim.addTarget(t));
  }
  function snap(s, vx, dir) { for (const [k, o] of [['arrow_a', 1], ['arrow_b', -1]]) bone(k, s.x + Math.sign(s.vx) * o * 3, s.y, vx + br(-40, 40), -br(50, 120), br(14, 34) * (dir || 1), 2, s.vx < 0 ? 8 : 0); s.at = 'off'; }
  const stony = (x, y) => LV.stone ? rocky(x) : (x > 1540 && x < 2300) || (x > 3165 && x < 4090 && solid(x, y - 7) === 1);                     // cave walls and the cliffs of the gorge; earth and wood hold an arrow
  function fly(s, dt) {
    s.t += dt;
    if (s.at === 'stuck') { if (s.on >= 0) { const T = sim.targets[s.on].t, q = WORLD && T.body !== undefined && WORLD.P.b[T.body], b = q ? q.on && q.seq === s.seq ? q : null : T.box(); if (!b) { s.at = 'off'; bone('arrow_a', s.x, s.y, 0, 0, 6, 2, 0); return; } s.x = b.x0 + s.ox; s.y = b.y0 + s.oy; } if (s.t > ARROW.stuck + ARROW.fade) s.at = 'off'; return; }
    s.vy += ARROW.grav * dt; const d = s.vx < 0 ? -1 : 1, slope = s.vy / Math.abs(s.vx), n = Math.ceil(Math.abs(s.vx) * dt / 2) || 1;
    for (let i = 0; i < n; i++) {
      const y0 = s.y; s.x += s.vx * dt / n; s.y += s.vy * dt / n; const tx = s.x + d * ARROW.half, ty = s.y + slope * ARROW.half, w = inDeep(s.x, s.y);
      if (w) { s.at = 'off'; say('bonewater', s, { y: w.y }); return; } if (s.x < 4 || s.x > W - 4 || s.y > H || s.t > ARROW.life) { s.at = 'off'; return; }
      const shield = WORLD && s.by === 'monster' && shielded(s, d, tx, ty); if (shield) return;
      if (s.by === 'monster') {
        if (S.mode === 'play' && tx > S.x - HALF && s.x - d * 2 < S.x + HALF && s.y > S.y - BH + 1 && s.y < S.y - 1 && (d > 0 ? s.x - 6 < S.x + HALF : s.x + 6 > S.x - HALF)) { sim.hurtHero({ power: s.power, dir: d, from: 'arrow', x: S.x - d * 4, y: s.y }); say('arrowhit', s, { how: 'hero', dir: d, material: 'flesh' }); snap(s, -d * 30, -d); return; }
      } else for (const t of all) { const b = t.box(); if (b && tx > b.x0 && tx < b.x1 + 2 && s.y > b.y0 && s.y < b.y1) { const h = { id: s.id, from: 'hero', move: 'arrow', dir: d, power: s.power, pass: 0 }; if (t.hit(h)) { sim.ev('hit', { x: tx, y: s.y, dir: d, power: s.power, move: 'arrow', pass: 0, material: 'bone' }); if (s.power < 3) { snap(s, d * 50, d); return; } } } }
      const k = solid(tx, ty); if (k === 1 || (k === 2 && s.vy > 0 && ty > y0 + slope * ARROW.half && solid(tx, y0 + slope * ARROW.half - .01) !== 2 && Math.abs(slope) > .12)) {
        if (k === 1 && stony(tx, ty)) { say('arrowhit', s, { how: 'break', dir: d, material: 'stone' }); snap(s, -d * 45, -d); } else { s.at = 'stuck'; s.t = 0; s.on = -1; say('arrowhit', s, { how: 'stick', dir: d, material: k === 2 ? 'wood' : 'earth' }); } return;
      }
      if (i === 0) for (let j = 0; j < others.length; j++) {        // things of the living world: wood and straw hold an arrow, hard ones break it
        const q = sim.targets[others[j]].t, b = q.box(); if (!b || b === Infinity || b.x1 - b.x0 > 400 || tx < b.x0 || tx > b.x1 || ty < b.y0 || ty > b.y1) continue;
        const m = q.material || 'flesh', r = q.hit({ id: ++S.hitId, from: 'monster', move: 'arrow', power: .4, dir: d, pass: 0, x0: tx - 2, x1: tx + 2, y0: ty - 2, y1: ty + 2 }); if (!r) continue; const b2 = q.box(), by = all[s.who]; if (by && s.by === 'monster') by.state.poor = Math.min(2.4, by.state.poor + 1);
        if (/wood|cloth|flesh|soil/.test(m) && b2) { s.at = 'stuck'; s.t = 0; s.on = others[j]; s.seq = WORLD && q.body !== undefined ? WORLD.P.b[q.body].seq : 0; s.ox = s.x - b2.x0; s.oy = s.y - b2.y0; say('arrowhit', s, { how: 'stick', dir: d, material: m }); } else { say('arrowhit', s, { how: 'break', dir: d, material: m }); snap(s, -d * 45, -d); } return;
      }
    }
  }

  /* [one] what he carries is a shield: when an arrow comes near he holds it out to that side (grab.js), and the arrow meets it first */
  function shielded(s, d, tx, ty) {
    const b = sim.hands.held(); if (!b || S.mode !== 'play' || b.mode !== 3 || (b.r ? b.r < 9 : Math.max(b.hw, b.hh) < 12)) return false; const way = (S.x - s.x) * d; if (way > 0 && way < 78 && Math.abs(s.y - S.y + 16) < 40) sim.hands.guard(-d);
    if (!WORLD.Y.overRect(b, tx - 2, ty - 2, tx + 2, ty + 2)) return false; const n = others.find(i => sim.targets[i].t.body === b.n), m = b.mat; b.vx += d * 8; sim.ev('shield', { x: tx, y: ty, dir: -d, material: m, kind: b.kind });
    if (/wood|leaf/.test(m) && n !== undefined) { Object.assign(s, { at: 'stuck', t: 0, on: n, seq: b.seq, ox: s.x - b.x0, oy: s.y - b.y0 }); say('arrowhit', s, { how: 'stick', dir: d, material: m }); } else { say('arrowhit', s, { how: 'break', dir: d, material: m }); snap(s, -d * 45, -d); if (m === 'clay') WORLD.hurt(b, 1, d, 1, ++S.hitId); } return true;
  }

  /* ---- loose bones: points with a length, they bounce and roll on the collision map and come to rest. low: 0 = goes last when there are too many ---- */
  const SIN = Array.from({ length: 16 }, (_, i) => Math.round(Math.abs(Math.sin(i * Math.PI / 8)) * 100) / 100), wrap = (a, n) => ((Math.round(a) % n) + n) % n;
  const turns = (g, k) => { const f = ART && ART.sprites && (ART.sprites['skel_' + g + k] || ART.sprites['skel_' + k]); return f ? f.length : 16; }, of = (T, b) => T && (T['skel_' + b.g + b.k] || T[b.k]);
  const reach = (b, a) => { const q = ART && of(ART.half, b); if (q) return q[wrap(a * q.length / 16, q.length)]; const P = PIECE[b.k] || PIECE.hand; return P.r + Math.max(0, P.l - P.r) * SIN[wrap(a + (P.off || 0), 16)]; };
  /* the next way to lie, going on in the direction it turns */
  function lying(b) { const q = ART && of(ART.rest, b), N = q ? turns(b.g, b.k) : 0, P = PIECE[b.k] || PIECE.hand, w = b.va < 0 ? -1 : 1; if (!q) return P.lie ? Math.round((b.a + w) / P.lie) * P.lie : b.a; let best = b.a, d = 99; for (const r of q) { const e = (((r * 16 / N - b.a) * w) % 16 + 16) % 16, c = e > 15.6 ? 0 : e; if (c < d) { d = c; best = b.a + (e > 15.6 ? e - 16 : e) * w; } } return best; }
  function bone(k, x, y, vx, vy, va, low, a, g, l) {
    const B = loose.b; if (B.length >= BONES.max) { let i = 0; for (let q = 1; q < B.length; q++) if (B[q].t * (1 + B[q].low) > B[i].t * (1 + B[i].low)) i = q; B.splice(i, 1); }
    B.push({ k, g: g || '', l: l ? 1 : 0, x, y, vx, vy, a: a || 0, va, t: 0, c: M.black, still: 0, swept: 0, low, last: 0, n: 0, id: 0 });
  }
  function rollBones(dt) {
    const B = loose.b; for (let i = B.length - 1; i >= 0; i--) {
      const b = B[i], R = 2; b.t += dt; if (b.t > BONES.life + BONES.fade) { B.splice(i, 1); continue; } if (b.still) { if (b.ont && (WORLD.P.tick + i) % 10 === 0) { const h = reach(b, b.a); if (!WORLD.floor(b.x, Math.round(b.y + h) - 3, Math.round(b.y + h) + 3, 1)) b.still = b.ont = b.on = 0; } continue; }
      if (b.sink) { b.y += 14 * dt; if (b.t > b.sink + BONES.deep) B.splice(i, 1); continue; }
      b.vy = Math.min(560, b.vy + BONES.grav * dt); b.a += b.va * dt; const h = reach(b, b.a), nx = b.x + b.vx * dt, side = b.vx < 0 ? -R : R;
      if (solid(nx + side, b.y) === 1 || solid(nx + side, b.y - R) === 1) { if (Math.abs(b.vx) > 40) tick(b, Math.abs(b.vx)); b.vx *= -BONES.bounce; b.va *= -.6; } else b.x = nx;
      const ny = b.y + b.vy * dt; let down = false;
      if (b.vy >= 0) { const x = b.x; for (let q = Math.floor(b.y + h - 1); q <= Math.floor(ny + h) + (b.on ? 9 : 0); q++) { const g = solid(x, q); if (g && solid(x, q - 1) !== g && (g === 1 || q >= b.y + h - 1.01)) { b.y = q - h; down = true; break; } if (g === 1) { b.y = Math.min(b.y, q - h + (q > b.y ? 0 : -1)); down = true; break; } } }
      if (WORLD && b.vy >= 0 && !down) { const q = WORLD.floor(b.x, Math.floor(b.y + h) - 1, Math.floor(ny + h) + (b.on ? 4 : 0), 1); if (q) { b.y = q.y - h; down = true; b.ont = 1; } }
      if (b.vy < 0 && solid(b.x, ny - R) === 1) { b.vy *= -.3; b.y += 0; continue; }
      b.on = down && b.vy <= 75; if (!down) { b.y = ny; const w = inDeep(b.x, b.y - 2); if (w) { b.sink = b.t; if (b.low < 2 || b.k === 'arrow_a') say('bonewater', b, { y: w.y, kind: b.k }); } if (b.y > H + 20 || b.x < 2 || b.x > W - 3) B.splice(i, 1); continue; }
      const v = b.vy; if (v > 75) { tick(b, v); b.vy = -v * BONES.bounce; b.vx *= .72; b.va = b.va * .6 + b.vx * .06; } else {
        b.vy = 0; const roll = /^skull/.test(b.k), drag = roll ? 1.2 + b.t : 7; b.vx *= 1 - drag * dt; if (roll) { const sl = solid(b.x + 3, b.y + h - 1) === 1 ? -1 : solid(b.x - 3, b.y + h - 1) === 1 ? 1 : 0; b.vx += sl * 60 * dt; b.va = b.vx / 4 * 2.55 * (b.l ? -1 : 1); if (Math.abs(b.vx) < 9) b.vx *= 1 - 6 * dt; }
        const to = lying(b), e = to - b.a, slow = Math.abs(b.vx) < 30;
        if (!roll || slow) { if (Math.abs(e) < .35) { b.a = to; b.va = 0; } else b.va = (e < 0 ? -1 : 1) * Math.max(16, Math.abs(b.va)); }
        if (Math.abs(b.vx) < 4 && Math.abs(e) < .35) { b.still = 1; b.a = wrap(b.a, 16); b.y = Math.round(b.y + h - reach(b, b.a)); }
      }
    }
  }
  function tick(b, v) { if (b.t - b.last > .05 && b.n < 5 && M.clicks > 0) { b.last = b.t; b.n++; M.clicks--; sim.ev('bonehit', { x: b.x, y: b.y, kind: b.k, v: Math.min(1, v / 320), n: b.n }); } }
  const everywhere = { x0: -1e9, x1: 1e9, y0: -1e9, y1: 1e9 };
  const boneTarget = { kind: 'bones', material: 'bone', state: loose, reset() { loose.b = []; }, step(dt) { if (!WORLD) rollBones(dt); else if (S.tick & 1) rollBones(dt * 2); }, box: () => loose.b.length ? everywhere : null,
    hit(h) { const f = FLY[h.move] || FLY.other; for (const b of loose.b) if (b.still && b.id !== h.id && b.swept < 2 && b.x > h.x0 && b.x < h.x1 && b.y > h.y0 && b.y < h.y1 + 1) { b.id = h.id; b.still = b.on = 0; b.swept++; b.vx = h.dir * f[0] * br(.3, .8); b.vy = -f[1] * br(.3, .8); b.va = br(-22, 22); b.n = 0; b.t = Math.min(b.t, BONES.life - 2.5); } return false; } };      // lying bones are swept along twice at most, without the weight of a real hit

  /* ---- what the group shares; runs last, so it has heard everything of this step ---- */
  const LOUD = { slam: 150, hit: 120, break: 130, thump: 110, bladein: 0, smash: 140, crash: 140, impact: 110 };
  const boss = { kind: 'group', material: 'bone', state: M, box: () => null, hit: () => false,
    reset() { Object.assign(M, { rng: 90210, dice: 777, look: .6, turn: { sword: 0, bow: 0 }, clicks: 6, combo: 0, comboT: 0, black: 0, call: 0, held: 0 }); const a = level && level.start; if (a) { S.x = a.x; S.y = settle(a.x, a.y); S.foot = S.y; S.zone = a.zone || S.zone; if (a.lantern !== undefined) { S.checkpoint = a.lantern; S.lit[a.lantern] = 1; S.litAt[a.lantern] = -99; } for (const t of all) if (t.state) t.state.face = S.x < t.home.x ? -1 : 1; } },
    step(dt) {
      if (WORLD) callUp(dt); if (S.moveT > .15 || (!S.ground && Math.abs(S.vx) > 50)) M.look += (S.face - M.look) * 1.7 * dt; if (S.events.some(e => e.type === 'heroback' || e.type === 'respawn')) M.look = .6;
      for (const k in M.turn) M.turn[k] = Math.max(0, M.turn[k] - dt); M.clicks = Math.min(6, M.clicks + 30 * dt); M.comboT = Math.max(0, M.comboT - dt);
      if (S.events.some(e => e.type === 'heroback' || e.type === 'respawn')) for (const t of all) { const s = t.state; if (WORLD) { if (!t.pool && s.mode !== BROKEN && s.mode !== GONE && !s.sink && S.events.some(e => e.type === 'heroback')) lieDown(t); } else if (!/asleep|broken|gone/.test(s.mode) && Math.abs(S.x - s.x) > 260 && Math.abs(S.x - t.home.x) > 260) t.reset(); }      // while it was dark, those he cannot see have lain down again
      for (const e of S.events) { const far = e.type === 'land' ? (e.v > 300 ? 60 + e.v * .12 : 0) : LOUD[e.type]; if (far) noise(e.x, e.y, far); }
    } };

  for (const k in MONSTERS) { const n = 'skel_' + (k === 'bow' ? 'b' : 's') + '_rise', m = ART && ART.marks && ART.marks[n], N = ART && ART.sprites && ART.sprites[n]; MONSTERS[k].clicks = m && N ? ['feet', 'legs', 'hips', 'ribs', 'arms', 'skull', 'weapon'].filter(q => m[q] !== undefined).map(q => startOf(ART.ms && ART.ms[n], N.length, m[q])) : CLICKS; }
  const others = []; sim.targets.forEach((q, i) => { if (q.t !== health) others.push(i); });
  for (const [k, x, y, o] of (level && level.monsters) || []) add(k, x, y, o); for (let i = 0; i < ARROW.max; i++) addArrow(); sim.addTarget(boneTarget); sim.addTarget(boss); boss.reset();
  /* [one] the waves of the last stand (stand.js) take their skeletons from a store of bodies: rise() lays a heap at x, y that stands up at once */
  if (LV.arena) for (const [k, n] of [['sword', 8], ['bow', 5]]) for (let i = 0; i < n; i++) { const t = add(k, LV.arena.x0 + 20, LV.arena.y), r = t.reset; t.pool = 1; t.reset = () => { r(); if (!t.up) set(t.state, GONE); }; t.reset(); }
  const rise = (kind, x, y) => { for (const t of all) if (t.pool && t.kind === kind && t.state.mode === GONE) { t.home.x = x; t.home.y = settle(x, y); t.up = 1; t.reset(); t.up = 0; t.state.late = .05; return t; } return null; };
  return sim.monsters = { rise, coming, lieDown, all, arrows, bones: loose, shared: M, health: health.state, noise, settle, ground, go };
}
/* picture of a skeleton now: [name, how far 0..1, or a frame number if the third is true] */
const tilt = s => { const k = (s.aimY - s.y + 20) / Math.max(24, Math.abs(s.aimX - s.x)); return k < -.16 ? '_u' : k > .16 ? '_d' : ''; };
function skelPose(s) {
  const K = MONSTERS[s.kind], bow = s.kind === 'bow', p = (bow ? 'skel_b' : 'skel_s') + (s.hp < K.hp ? '2_' : '_'), cut = K.attack === 'cut';
  if (s.vf > 0 && !/asleep|waking|broken/.test(s.mode)) return [p + 'fall', s.t * 6 % 1, false];      // [one] in the air
  switch (s.mode) {
    case ASLEEP: return s.hintT < .7 ? [p + 'stir', s.hintT / .7, false] : [p + 'pile', 0, true];
    case WAKING: return [p + 'rise', s.t / s.rise, false];
    case WALK: return s.v > 0 ? [p + 'walk', Math.floor(s.p) % 8, true] : bow ? [p + 'back', Math.floor(s.p) % 8, true] : [p + 'walk', 7 - Math.floor(s.p) % 8, true];
    case TURN: return [p + 'turn', s.t / K.turn, false];
    case WIND: return [p + (cut ? 'wind' : 'draw' + tilt(s)), s.t / K.wind, false];
    case ACT: return [p + (cut ? 'swing' : 'loose' + tilt(s)), s.t / K.act, false];
    case REST: return [p + (cut ? 'rest' : 'nock'), s.t / K.rest, false];
    case HURT: return [p + (s.behind ? 'hurtf' : 'hurt'), s.t / K.stagger, false];
    default: return [p + 'idle', s.t / (1.1 * (s.beat || 1)) % 1, false];      // everyone breathes at his own pace
  }
}
/* the same as [name, frame]: ms gives the proportions of the frames */
const startOf = (ms, n, i) => { if (!ms || ms.length !== n) return i / n; let a = 0, b = 0; ms.forEach((m, q) => { b += m; if (q < i) a += m; }); return a / b; };
function skelFrame(ART, s) {
  const [name, u, whole] = skelPose(s), f = ART && ART.sprites && ART.sprites[name], n = f ? f.length : 1; if (whole) return [name, u % n]; const ms = ART && ART.ms && ART.ms[name];
  if (!ms || ms.length !== n) return [name, Math.min(n - 1, Math.floor(u * n))]; let all = 0; for (const m of ms) all += m; let q = Math.min(.9999, u) * all; for (let i = 0; i < n; i++) { q -= ms[i]; if (q < 0) return [name, i]; } return [name, n - 1];
}
if (typeof require !== 'undefined' && typeof frameAt === 'undefined') Object.assign(globalThis, require('./hero-sim.js'), { frameAt: (po, t) => { let q = t * 1000; for (let i = 0; i < po.ms.length; i++) { q -= po.ms[i]; if (q < 0) return i; } return po.ms.length - 1; } });
if (typeof module !== 'undefined') module.exports = { addMonsters, addHealth, skelPose, skelFrame, startOf, MONSTERS, HEALTH, ARROW, BONES, PIECE, FLY, HITS, KNOCK };
