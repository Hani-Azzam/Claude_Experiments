/* The running thief, rules. Deterministic, 120 steps a second, own dice, no clock, no width of a picture. Places: TWO.thief in levels/level-two.js. Pictures: thief-view.js.
   He runs along a prepared line over street, roofs and ship, so he never gets stuck, whatever the hero has broken. Running into him is a catch: first catch = he shoves the hero off, second catch = won.
   state.mode: open (the theft), run, trip (fallen), wait (far ahead: he stops and plays his jokes), climb, perch (on top of a gate or a heap of cargo), hide (among the beggars), plank (end of the gangway, out of breath),
   ship (ship.js tells him where to go: goal, high), end (nowhere left to go), held (lifted up: won). state.act: what he does while he stands. y = line - h, h: height over his line. */
const CHASE = {
  BASE: [108, 98], BASE2: [111, 105],              // his running speed: fresh, tired (the hero runs 110). BASE2 after the first catch
  SPRINT: 126, SCARE: 80, BREATH: [1.5, .5], BREATH2: [4, 2.4], REFILL: .6, TIRED: 98,      // the hero is nearer than SCARE: he sprints as long as his breath lasts (seconds), then pants
  TIRES: 2200, TIRES2: 5200,                       // he tires: pixels from the end of the bazaar (or from the first catch) until the second value of every pair holds
  FAR: 142, TROT: 82, STOP: 166, GO: [148, 60], GO2: [148, 90],      // too far ahead: he trots, farther still: he stops and mocks; he runs again when the hero is this near
  FRESH: 1300, FRESH_MIN: 64, FRESH_V: 136,        // the bazaar is his home ground: here he never runs out of breath and a hit is only a stumble
  LOOK1: [.9, 1.8, .35, .6], LOOK2: [.6, 1.1, .6, 1.0],      // looks ahead from..to seconds, looks back from..to seconds; while he looks back he jumps over blade and jar
  TRIP: { blade: .37, swing: .6, slamwave: .37, slam: .9, jar: .7, toy: .7 }, TRIP2: [.215, .39], TOUGH: 1.2, WARY: 3.5,      // seconds he loses; TRIP2: times this after the first catch, at x 4300 and from x 6400 on (he gets careless near the harbour). The numbers for how often he is caught in the city (about 1 in 6): higher = more often. Then he sees everything for WARY seconds; after the first catch nothing fells him again for TOUGH seconds
  HIDE: [118, 79, .3],                             // once, in the harbour: the hero is farther behind than this: he sits down among the beggars, jumps up when the hero is this near and needs so many seconds for it
  TOUCH: 15, HIGH: 26, SHOVE: .85, LEAD: 1.9, LEADV: 138,      // a catch: this near. Then the hero sits for SHOVE, the thief runs LEAD seconds at LEADV
  GATE: { HP: 14, CRACKS: 6, HIGH: 70, BACK: 9 },  // the gate breaks after so many points of blows; at CRACKS he jumps down and runs; he sits BACK px left of its place
  TRICK: [40, 190], RUN: 138,                      // he plays a trick when the hero is that far behind; on the ship he runs this fast
  OPEN: { GRAB: 2.2, SHOUT: 2.9, OFF: 3.7, UP: 4.7, GO: 6.0, V: 150 }, COINS: 100      // the opening in seconds; coins in the purse
};
function addThief(sim, PLAY) {
  const S = sim.S, LV = sim.LV, W = LV.w, D = PLAY.data, P = D.thief, C = Object.assign({}, CHASE, P.tune), s = {}, two = () => sim.two, ev = sim.ev, clamp = (v, a, b) => v < a ? a : v > b ? b : v;
  const dice = () => { let r = s.rng; r ^= r << 13; r >>>= 0; r ^= r >>> 17; r ^= r << 5; s.rng = r >>>= 0; return r / 4294967296; }, pick = (a, b) => a + (b - a) * dice(), one = list => list[Math.floor(dice() * list.length)];

  /* ---- his way, prepared once: roofs where there are roofs, over gaps a jump ---- */
  const roofs = D.platforms.filter(p => p[3] === 'roof'), roofAt = x => roofs.find(r => x >= r[0] && x < r[1]), R0 = roofs.length ? roofs[0][0] - 34 : 1e9, R1 = roofs.length ? roofs[roofs.length - 1][1] : -1;
  const LINE = new Int16Array(W), FIRM = new Uint8Array(W).fill(1);
  for (let x = 0; x < W; x++) { const r = roofAt(x); LINE[x] = r ? r[2] : x > R0 && x < R1 || LV.water.some(w => x >= w.x0 - 10 && x < w.x1 + 6) ? -1 : PLAY.line(x); if (x > R0 + 3 && x < R1) FIRM[x] = roofs.some(r => x > r[0] + 6 && x < r[1] - 10) ? 1 : 0; }
  for (let x = 1; x < W; x++) if (LINE[x] < 0) { let e = x; while (LINE[e] < 0) e++; for (let i = x; i < e; i++) { const u = (i - x + 1) / (e - x + 1); LINE[i] = Math.round(LINE[x - 1] + (LINE[e] - LINE[x - 1]) * u - 34 * 4 * u * (1 - u)); FIRM[i] = 0; } x = e; }
  const at = x => clamp(Math.round(x), 0, W - 1), lineAt = x => LINE[at(x)], firm = () => FIRM[at(s.x)] && s.h < 4, gap = () => s.x - S.x;
  const hops = [...(D.jars || []), ...D.foes.filter(f => f[0] === 'r').map(f => f[1]), ...P.tricks.filter(t => t[1] === 'stall').map(t => t[0] - 50)];      // what he leaps over while he runs

  /* ---- what he pulls over: a low heap in the way, a thrown jar, a cloth that comes down. Only where the city has nothing of its own for it ---- */
  const low = P.tricks.filter(t => t[1] === 'stall' || t[1] === 'shelf').map(([x, kind]) => {
    const q = { kind: 'pile', what: kind, material: 'wood', x0: x - (kind === 'stall' ? 34 : 46), x1: x - 8, tall: kind === 'stall' ? 24 : 20, state: { on: 0, t: 0 }, reset() { q.state.on = 0; q.state.t = 0; } }, y = () => lineAt(x - 20), id = 'pile' + x;
    q.at = x; q.y = y(); q.box = () => q.state.on === 2 ? { x0: q.x0, x1: q.x1, y0: q.y - q.tall, y1: q.y } : null;
    q.hit = () => { q.state.on = 3; q.state.t = 0; two().wall(id, null); ev('pilebreak', { x: (q.x0 + q.x1) / 2, y: q.y - 10, kind }); return true; };
    q.step = dt => { const o = q.state; if (!o.on) return; o.t += dt; if (o.on === 1 && o.t > .3 && two().wall(id, [q.x0, q.y - q.tall, q.x1, q.y])) o.on = 2; };
    return sim.addTarget(q);
  });
  const fly = ['jar', 'jar', 'awning'].map(kind => {
    const q = { kind: 'thrown' + kind, what: kind, material: kind === 'jar' ? 'clay' : 'cloth', state: {}, reset() { Object.assign(q.state, { on: 0, x: 0, y: 0, vx: 0, vy: 0, t: 0 }); } }, o = q.state;
    q.box = () => o.on ? kind === 'jar' ? { x0: o.x - 6, x1: o.x + 6, y0: o.y - 6, y1: o.y + 6 } : { x0: o.x - 22, x1: o.x + 22, y0: o.y - 16, y1: o.y + 16 } : null;
    q.hit = () => { o.on = 0; ev('flybreak', { x: o.x, y: o.y, kind }); return true; };
    q.step = dt => {
      if (!o.on) return; o.t += dt; o.x += o.vx * dt; o.vy += (kind === 'jar' ? 90 : 60) * dt; o.y += o.vy * dt; const near = Math.abs(o.x - S.x) < (kind === 'jar' ? 10 : 22) && Math.abs(o.y - S.y + 13) < (kind === 'jar' ? 20 : 24);
      if (near && S.mode === 'play') { o.on = 0; if (kind === 'jar') { s.hold = Math.max(s.hold, .3); s.look = 1; s.lookT = 1; ev('jarhit', { x: o.x, y: o.y }); } else { s.slow = .7; ev('tangle', { x: o.x, y: o.y }); } jeer(); }
      else if (o.y > PLAY.line(at(o.x)) - 3 || o.t > 3) { o.on = 0; ev('flybreak', { x: o.x, y: o.y, kind, floor: 1 }); }
    }; return sim.addTarget(q);
  });
  /* what the hero can turn against him, as plain poles: only until the city has built the real things */
  const own = () => !(sim.city && sim.city.toys && sim.city.toys.length), poles = P.toys.map(([x, kind, lose, need]) => {
    const y = lineAt(x), q = { kind: 'pole', what: kind, x, y, material: 'rope', state: { on: 1, t: 9 }, reset() { q.state.on = 1; q.state.t = 9; }, step(dt) { q.state.t += dt; } };
    q.box = () => q.state.on && own() ? { x0: x - 6, x1: x + 6, y0: y - 50, y1: y } : null;
    q.hit = h => { if (need > 1 && !(h.power >= 2 && h.move !== 'blade')) return false; const d = s.x - x, there = d > 5 && d < 95; q.state.t = 0; if (h.move === 'blade' && !there) return true; q.state.on = 0; ev('toy', { kind, x, y, x0: x + 5, x1: x + 95, own: 1 }); if (there) toy(lose); return true; };
    return sim.addTarget(q);
  });
  const gates = P.gates.map((x, i) => { const q = { kind: 'gate', material: 'wood', x, state: { hp: 0, t: 0 }, reset() { q.state.hp = 0; q.state.t = 9; }, step(dt) { q.state.t += dt; }, box: () => q.state.hp > 0 && two().walls()['gate' + i] ? { x0: x - 14, x1: x - 4, y0: PLAY.line(x) - 70, y1: PLAY.line(x) } : null, hit(h) { q.state.hp -= h.power; q.state.t = 0; ev('gatecrack', { i, x: x - 9, y: S.y - 20, hp: q.state.hp }); if (q.state.hp <= 0) openGate(i); return true; } }; return sim.addTarget(q); });      // simple gates, as long as the city has none
  const theirs = i => sim.city && sim.city.gates && sim.city.gates[i], gateHp = i => { const g = theirs(i); return g ? g.shut || g.state && g.state.shut ? g.hp !== undefined ? g.hp : g.state ? g.state.hp : 0 : 0 : gates[i].state.hp; };
  function shutGate(i) { if (!theirs(i)) { const x = P.gates[i], y = PLAY.line(x); if (!two().wall('gate' + i, [x - 14, y - 70, x - 4, y])) return false; gates[i].state.hp = C.GATE.HP; gates[i].state.t = 0; ev('gateshut', { i, x, y }); return true; } return sim.city.shut(i) !== false; }
  function openGate(i) { if (theirs(i)) { if (gateHp(i) > 0) sim.city.open(i); } else if (two().walls()['gate' + i]) { two().wall('gate' + i, null); gates[i].state.hp = 0; gates[i].state.t = 0; ev('gateopen', { i, x: P.gates[i], y: PLAY.line(P.gates[i]) }); } }

  /* ---- coins: he loses some all the time, more when he falls. Whoever runs over them has them back ---- */
  function spill(n, v = 60) { for (let i = 0; i < n && s.purse > 15; i++) { s.purse--; s.coins.push([s.x + pick(-4, 4), s.y - 16, pick(-v, v) - 10, -pick(60, 150), 0]); } while (s.coins.length > 36) s.coins.shift(); }
  function coins(dt) {
    for (let i = s.coins.length - 1; i >= 0; i--) { const c = s.coins[i]; c[4] += dt; const x = at(c[0]), roof = roofAt(x), floor = roof && c[1] <= roof[2] + 2 ? roof[2] : PLAY.groundAt(x);
      if (c[3] !== 0 || c[1] < floor - 2) { c[0] += c[2] * dt; c[3] += 620 * dt; c[1] += c[3] * dt; if (c[1] >= floor - 2 && c[3] > 0) { c[1] = floor - 2; c[3] = c[3] > 90 ? -c[3] * .45 : 0; c[2] *= .5; } }
      if (c[1] > 300 || c[0] < S.x - 420) s.coins.splice(i, 1); else if (c[4] > .45 && S.mode === 'play' && Math.abs(c[0] - S.x) < 12 && c[1] > S.y - 30 && c[1] < S.y + 6) { s.coins.splice(i, 1); s.gold++; ev('coin', { x: c[0], y: c[1], n: s.gold }); } }
  }

  /* ---- what can happen to him ---- */
  function trip(how, lose) {
    if (!firm() || (s.mode !== 'run' && s.mode !== 'hide') || s.lead > 0) return false; const fresh = s.x < C.FRESH; if (fresh && gap() < 90) { dodge(); return false; } if (s.caught && S.t - s.fell < C.TOUGH) { dodge(); return false; }      // in the bazaar only from afar; after the first catch not twice in a row
    s.mode = 'trip'; s.t = s.long = fresh ? .32 : (lose ? lose * C.TRIP.toy : C.TRIP[how] || .6) * (s.caught ? C.TRIP2[0] + (C.TRIP2[1] - C.TRIP2[0]) * clamp((s.x - 4300) / 2100, 0, 1) : 1); s.v = 0; s.up = 0; s.trips++; if (how !== 'blade') s.fell = S.t; spill(s.caught ? 2 : 4, 90); ev('thieftrip', { x: s.x, y: s.y, how, long: s.long }); return true;
  }
  const toy = lose => trip('toy', lose), sees = () => s.mode !== 'hide' && (s.look || s.wary > 0 || /perch|wait|open|plank|end/.test(s.mode));
  function dodge() { if (s.h < 2) { s.vh = -165; s.h = .1; } s.scare = .5; if (S.t - s.dodged > .6) { s.dodged = S.t; ev('dodge', { x: s.x, y: s.y }); } }
  function jeer() { s.laugh = 1.3; if (gap() > 40) ev('thieflaugh', { x: s.x, y: s.y }); }
  const body = sim.addTarget({ kind: 'thief', material: 'cloth', state: s, reset, step,
    box: () => S.mode !== 'play' || /open|plank|ship|end|held/.test(s.mode) ? null : { x0: s.x - 7, x1: s.x + 7, y0: s.y - 27, y1: s.y },
    hit(h) {
      if (h.move === 'blade' || h.move === 'thrown') { if (h.pass || sees()) { if (!h.pass) dodge(); return true; } trip(h.move === 'blade' ? 'blade' : 'jar'); return true; }
      if (s.mode === 'perch') return false; trip(h.move === 'slam' || h.move === 'slamwave' ? h.move : h.move === 'bash' ? 'jar' : 'swing'); return true;
    } });
  function reset() {
    Object.assign(s, { rng: 20127, mode: 'open', clock: 0, x: P.grab + 92, y: lineAt(P.grab), h: 0, vh: 0, v: 0, face: -1, t: 0, long: 0, act: 'walk', actT: 0, breath: C.BREATH[0], pant: 0, look: 0, lookT: 1, wary: 0, lead: 0, slow: 0, caught: 0, from: 0, up: 0, hid: 0, gate: -1, done: [], hold: 0, slowT: 0, pose: '', poseT: 0, laugh: 0, scare: 0, trips: 0, purse: C.COINS, gold: 0, lastC: 300, coins: [], goal: 0, high: 0, hx: S.x, key: 1, tired: 0, held: 0, stumble: 0, puff: -9, step: 0, first: 0, fell: -9, dodged: -9 });
    if (sim.thief && sim.thief.again) { s.clock = C.OPEN.GO - .6; s.x = S.x + P.at; s.purse -= 6; s.face = 1; }      // "Play again": straight to the chase
  }
  const DONE = k => s.done.includes(k) ? false : (s.done.push(k), true);

  /* ---- the opening: the hero rests by the lamp, the thief strolls up to the coin stall, looks left and right, grabs the purse and is off ---- */
  function opening(dt) {
    const O = C.OPEN, was = s.clock, t = s.clock += dt, now = a => was < a && t >= a; s.v = 0;
    if (t < 1.25) { s.v = -72; s.act = 'walk'; s.face = -1; s.x = Math.max(P.grab, s.x + s.v * dt); if (s.x <= P.grab) { s.v = 0; s.act = 'idle'; } }
    else if (t < O.GRAB - .35) { s.act = 'idle'; s.face = t < 1.55 ? 1 : -1; } else if (t < O.GRAB) s.act = 'steal'; else if (t < O.OFF) { s.act = 'grab'; if (now(O.GRAB)) ev('steal', { x: s.x - 10, y: s.y }); }
    if (now(O.SHOUT)) ev('keepershout', { x: P.keeper, y: s.y });
    if (t >= O.OFF) { const end = S.x + P.at; s.act = s.x < end ? 'run' : 'mock'; s.face = s.x < end ? 1 : -1; if (now(O.OFF)) spill(6, 50); if (s.x < end) { s.v = O.V; s.x = Math.min(end, s.x + O.V * dt); } else if (!s.up) { s.up = 1; ev('mock', { x: s.x, y: s.y }); } }
    if (now(O.UP)) { S.backT = 0; ev('heroup'); }
    if (t < O.UP) pose('kneel', 2); if (t >= O.GO) start();
  }
  function start() { s.mode = 'wait'; s.first = 1; s.act = 'mock'; s.actT = 1.2; s.up = 0; s.t = 0; s.hx = S.x; if (s.x !== S.x + P.at) s.x = S.x + P.at; ev('chase', { x: s.x, y: s.y }); }
  /* the hero's picture while somebody else moves him */
  function pose(name, f) { const q = POSES[name]; if (!q) return; f = Math.min(f, q.hand.length - 1); S.state = name; S.frame = f; const h = q.hand[f]; S.hand.x = S.x + S.face * h[0]; S.hand.y = S.y + h[1]; S.hand.dir = h[2]; S.hand.behind = h[3]; }

  /* ---- what he does while he stands: by the place at first, later by his mood ---- */
  const JOKES = ['mock', 'laugh', 'count', 'nose', 'sit'];
  function play(dt, first) {
    s.actT -= dt; s.face = gap() > 0 ? -1 : 1; if (s.laugh > 0 && s.act !== 'laugh') { s.act = 'laugh'; s.actT = s.laugh; }
    if (first) { let b = null; for (const q of P.waits) if (!b || Math.abs(q[0] - s.x) < Math.abs(b[0] - s.x)) b = q; s.act = s.pant ? 'pant' : b ? b[1] : 'mock'; s.actT = pick(1.4, 2.4); if (s.act === 'mock' || s.act === 'nose') ev('mock', { x: s.x, y: s.y }); }
    else if (s.actT <= 0) { s.act = one(JOKES.filter(q => q !== s.act && (q !== 'sit' || s.mode === 'perch'))); s.actT = pick(1.1, 2.3); if (/mock|nose|laugh/.test(s.act)) ev(s.act === 'laugh' ? 'thieflaugh' : 'mock', { x: s.x, y: s.y }); }
  }

  /* ---- one step of the chase ---- */
  function step(dt) {
    s.laugh = Math.max(0, s.laugh - dt); s.scare = Math.max(0, s.scare - dt); s.poseT += dt; coins(dt);
    if (S.mode === 'end') return ending(dt);
    if (s.mode === 'open') { if (Math.abs(S.x - s.hx) < 60) return opening(dt); placed(); }      // somebody looks at another place while the theft is still on
    const E = S.events, was = (n) => E.some(e => e.type === n);
    if (was('heroback')) back(); else if (Math.abs(S.x - s.hx) > 60 && !was('respawn') && S.mode === 'play') placed(); s.hx = S.x;
    if (E.length) for (const e of E) { if (e.type === 'herohurt' || e.type === 'respawn') jeer(); else if (e.type === 'persondown' && s.mode === 'perch') { s.act = 'gasp'; s.actT = .8; } else if (e.type === 'toy' && !e.own && s.x > e.x0 && s.x < e.x1) { let b = P.toys[0]; for (const q of P.toys) if (Math.abs(q[0] - e.x) < Math.abs(b[0] - e.x)) b = q; toy(b[2] * (e.strong ? 1.2 : 1)); } }
    if (s.hold > 0) s.hold -= dt; if (s.slow > 0) s.slow -= dt; if (s.pose) shoved();
    if (S.mode !== 'play' && S.mode !== 'down') { s.look = 1; }
    run(dt); fall(dt); if (S.mode === 'play') touch();
  }
  function fall(dt) { if (s.mode === 'perch') { s.y = lineAt(s.x) - s.h; return; } if (s.h > 0 || s.vh < 0) { s.vh += 900 * dt; s.h -= s.vh * dt; if (s.h <= 0) { s.h = 0; if (s.vh > 200) ev('thiefland', { x: s.x, y: s.y }); s.vh = 0; } } s.y = lineAt(s.x) - s.h; }
  function run(dt) {
    const g = gap(), u = clamp(s.caught ? (s.x - s.from) / C.TIRES2 : (s.x - C.FRESH) / C.TIRES, 0, 1), mix = a => a[0] + (a[1] - a[0]) * u, big = s.caught ? mix(C.BREATH2) : mix(C.BREATH); s.t -= dt; s.wary = Math.max(0, s.wary - dt); s.lead = Math.max(0, s.lead - dt); s.tired = u;
    s.lookT -= dt; if (s.lookT <= 0) { const L = s.caught ? C.LOOK2 : C.LOOK1; s.look = s.look ? 0 : 1; s.lookT = s.look ? pick(L[2], L[3]) : pick(L[0], L[1]); }
    let v = 0; const M = s.mode;
    if (M === 'shove') { s.v = 0; return; }
    if (M === 'trip') { if (s.t <= 0) { s.mode = 'run'; s.wary = C.WARY; } }
    else if (M === 'hide') { if (g < C.HIDE[1] && !s.up) { s.up = C.HIDE[2]; ev('found', { x: s.x, y: s.y }); } if (s.up) { s.up -= dt; if (s.up <= 0) { s.up = 0; s.mode = 'run'; s.v = 60; s.breath = big; } } }
    else if (M === 'climb') { s.v = 0; s.vh = 0; s.h = Math.min(s.high, s.h + 230 * dt); if (s.h >= s.high) { s.mode = 'perch'; s.act = 'mock'; s.actT = 1; ev('mock', { x: s.x, y: s.y }); } }
    else if (M === 'perch') { play(dt); if (s.gate >= 0) { const left = gang().length; if (gateHp(s.gate) <= C.GATE.CRACKS || left < 2 && s.t < -1.2 || g < 8 && S.y < s.y + 20) leave(); } }
    else if (M === 'wait') { play(dt); if (s.first) { if (Math.abs(S.vx) > 30 || g < 110) { s.first = 0; s.mode = 'run'; ev('run', { x: s.x, y: s.y }); } } else if (g < mix(s.caught ? C.GO2 : C.GO) && (g > 0 || s.t < -.3)) { s.mode = 'run'; s.up = 0; ev('run', { x: s.x, y: s.y }); } }
    else if (M === 'plank') { s.face = -1; s.act = s.t > -1.6 ? 'pant' : s.act; if (s.t < -1.6) play(dt); }
    else if (M === 'ship') return aboard(dt); else if (M === 'end') { s.act = 'cower'; s.face = -1; }
    else {
      if (s.lead > 0) v = C.LEADV; else if (s.x < C.FRESH && g < C.FRESH_MIN + 30) v = g < C.FRESH_MIN ? C.FRESH_V : C.SPRINT;
      else if (g < C.SCARE && !s.pant) { v = C.SPRINT; s.breath -= dt; if (s.breath <= 0) { s.pant = 1; s.breath = 0; if (S.t - s.puff > 2.5) { s.puff = S.t; ev('thiefpant', { x: s.x, y: s.y }); } } }
      else if (g < C.SCARE) v = C.TIRED; else if (g > C.FAR) v = C.TROT; else v = mix(s.caught ? C.BASE2 : C.BASE);
      if (s.breath < big && !(g < C.SCARE && !s.pant)) { s.breath = Math.min(big, s.breath + C.REFILL * dt); if (s.pant && s.breath > big * .6) s.pant = 0; }
      for (const q of P.stumbles) if (Math.abs(s.x - q[0]) < 2 && g < C.FAR && DONE('s' + q[0])) { s.stumble = q[1]; ev('stumble', { x: s.x, y: s.y, what: q[2] }); }
      if (s.stumble > 0) { s.stumble -= dt; if (s.x > C.FRESH) v *= .4; }
      for (const x of hops) if (s.h === 0 && x - s.x > 10 && x - s.x < 12 && firm()) { s.vh = -150; s.h = .1; }
      if (g < -20 && g > -48 && S.ground && Math.abs(S.y - s.y) < 20 && s.h === 0) { s.vh = -300; s.h = .1; s.wary = 1; ev('dodge', { x: s.x, y: s.y }); }      // the hero stands in his way: over him
      if (g > C.STOP && firm()) { s.mode = 'wait'; s.t = 0; v = 0; play(0, 1); }
      if (s.caught && !s.hid && s.x > P.hide && s.x < P.hide + 60 && g > C.HIDE[0]) { s.hid = 1; s.mode = 'hide'; s.act = 'hide'; s.v = v = 0; s.up = 0; ev('hide', { x: s.x, y: s.y }); }
      for (const q of P.tricks) if (s.x > q[0] && s.x < q[0] + 6 && DONE('t' + q[0]) && g > C.TRICK[0] && g < C.TRICK[1]) trick(q[1], q[0]);
      P.gates.forEach((x, i) => { if (s.x > x && s.x < x + 8 && S.x < x - 26 && DONE('g' + i)) gate(i); });
      if (s.x > s.lastC) { s.lastC = s.x + 130; if (g > 30) spill(1, 20); }
      if (s.x >= P.plank - 30 && s.mode === 'run') { if (s.caught) { s.mode = 'ship'; s.goal = D.deck.perch[0]; s.high = D.deck.high; } else if (s.x >= P.plank) { s.mode = 'plank'; s.t = 0; v = s.v = 0; } }
      s.face = 1;
    }
    if (s.gate >= 0 && s.mode !== 'perch' && s.mode !== 'climb' && (gateHp(s.gate) <= 0 || g > 105 && !gang().length)) { openGate(s.gate); s.gate = -1; }
    if (s.mode !== 'perch' && s.mode !== 'climb') { s.v += clamp(v - s.v, -900 * dt, 700 * dt); s.x = Math.min(W - 20, s.x + s.v * dt); steps(); }
  }
  const steps = () => { const k = Math.floor(s.x / 26); if (k !== s.step) { s.step = k; if (s.h === 0) ev('thiefrun', { x: s.x, y: s.y }); } };
  /* ---- the gates: he pulls the rope, sits on top and watches his gang ---- */
  const gang = () => sim.people.group('gate' + s.gate).filter(p => !/down|gone/.test(p.state.mode));
  function gate(i) {
    if (!shutGate(i)) return; s.gate = i; s.mode = 'climb'; s.high = C.GATE.HIGH; s.x = P.gates[i] - C.GATE.BACK; s.h = 8; s.v = 0; s.t = 0; s.look = 1;
    sim.people.group('gate' + i).forEach((p, j) => { let x = P.gates[i] - 55 - j * 34; if (Math.abs(x - S.x) < 30) x = S.x - 46 - j * 8; sim.people.come(p, x, PLAY.line(at(x)), { late: j * .35 }); }); ev('whistle', { x: s.x, y: s.y });
  }
  function leave() { s.mode = 'run'; s.v = C.BASE[0]; s.lead = .9; s.vh = -90; s.x = Math.max(s.x, P.gates[Math.max(0, s.gate)] + 2); s.face = 1; ev('leap', { x: s.x, y: s.y }); }
  function trick(kind, x) {
    ev('trick', { kind, x, y: lineAt(x) }); s.look = 1; s.lookT = Math.max(s.lookT, .5);
    if (kind === 'jar') { const q = fly.find(q => q.what === 'jar' && !q.state.on); if (q) Object.assign(q.state, { on: 1, x: s.x - 6, y: s.y - 22, vx: -165, vy: -38, t: 0 }); s.pose = ''; ev('jarthrow', { x: s.x, y: s.y }); return; }
    if (sim.city && sim.city.trick && sim.city.trick(kind, x)) return;
    if (kind === 'awning') { const q = fly[2]; if (!q.state.on) Object.assign(q.state, { on: 1, x: x - 26, y: lineAt(x) - 52, vx: 0, vy: 4, t: 0 }); return; }
    const q = low.find(q => q.at === x); if (q && !q.state.on) { q.state.on = 1; q.state.t = 0; }
  }
  /* ---- on the ship: to the place ship.js has given him, and up on the cargo ---- */
  function aboard(dt) {
    s.look = 0; const d = s.goal - s.x; if (Math.abs(d) > 3) { if (s.h > 20 && s.vh === 0) { s.vh = -110; ev('leap', { x: s.x, y: s.y }); } s.v = C.RUN * Math.sign(d); s.x += s.v * dt; s.face = Math.sign(d); s.act = 'run'; steps(); return; }
    s.v = 0; s.x = s.goal; if (s.high > 0) { s.mode = 'climb'; s.h = Math.max(s.h, 1); } else { s.mode = 'end'; s.act = 'cower'; }
  }
  function go(x, high) { s.goal = x; s.high = high || 0; if (s.mode !== 'ship') { s.mode = 'ship'; s.vh = s.h > 20 ? -110 : 0; if (s.vh) ev('leap', { x: s.x, y: s.y }); } }

  /* ---- the catch ---- */
  function touch() {
    const g = gap(), near = Math.abs(g) < C.TOUCH && Math.abs(s.y - S.y) < C.HIGH; if (!near) return;
    if (s.mode === 'perch' || s.mode === 'climb') { if (s.gate < 0 && Math.abs(s.y - S.y) < 12 && s.hold <= 0) { s.hold = .5; s.act = 'shove'; s.actT = .4; S.vx = -270; S.vy = -130; S.ground = false; ev('shoved', { x: S.x, y: S.y, dir: -1, small: 1 }); jeer(); } return; }      // up there he only pushes him down
    if (/ship|held|open|shove/.test(s.mode) || s.lead > 0 || !firm() || s.gate >= 0 && gateHp(s.gate) > 0 && S.x < P.gates[s.gate]) return;
    if (s.mode === 'end') { if (sim.ship && sim.ship.state.at === 'last' && sim.ship.state.t > sim.ship.SHIP.LAST) win('ship'); return; }
    s.caught++; ev('caught', { n: s.caught, x: (s.x + S.x) / 2, y: s.y, how: s.mode === 'trip' ? 'fallen' : 'run' }); if (s.caught > 1) return win('early');
    const d = g < 0 ? -1 : 1; S.face = d; s.face = -d; s.from = s.x; s.mode = 'shove'; s.hold = C.SHOVE; s.pose = 'shove'; s.poseT = 0; S.vx = 0; S.act = null; s.v = 0; s.x = S.x + d * 13; s.t = 0; s.stumble = 0;
  }
  /* first the grip, then the push: the hero sits down, half the coins roll */
  function shoved() {
    const t = s.poseT, d = S.face; if (S.mode !== 'play') { s.pose = ''; if (s.mode === 'shove') off(); return; }
    if (t < .2) { pose('pull', 2); s.v = 0; } else if (t < .4) { if (s.mode === 'shove') { ev('shoved', { x: S.x, y: S.y, dir: -d }); S.vx = -d * 210; spill(8, 130); off(); } pose('hurt', 0); } else if (t < C.SHOVE - .2) pose('kneel', 1); else if (t >= C.SHOVE - .2) { s.pose = ''; S.backT = .2; }
  }
  function off() { s.mode = 'run'; s.face = 1; s.lead = C.LEAD; s.breath = C.BREATH2[0]; s.pant = 0; s.v = C.LEADV; s.wary = C.WARY; if (s.x >= P.plank - 30) { s.mode = 'ship'; s.goal = D.deck.perch[0]; s.high = D.deck.high; } }
  function win(how) { s.mode = 'held'; s.held = 0; s.v = 0; s.h = 0; S.vx = 0; S.act = null; S.face = gap() < 0 ? -1 : 1; if (!two().finish(how)) return; s.gold += s.purse; s.purse = 0; }
  /* won: he lifts him over his head and shakes the coins out of him */
  function ending(dt) {
    if (s.mode !== 'held') return; const t = s.held += dt; if (S.ground) { S.vx = 0; if (t < .25) pose('pull', 2); else if (t < .5) pose('lift', t < .33 ? 0 : t < .42 ? 1 : 2); else pose('carry_idle', Math.floor(t * 5) % 4); } s.act = 'held'; s.face = -S.face; const u = clamp((t - .25) / .25, 0, 1); s.x = S.x + S.face * (13 - 15 * u); s.h = 0; s.y = S.y - 28 * u;
  }

  /* 0 health: he waits a little ahead of the lamp. An open gate stays open */
  function back() { if (/ship|perch|climb|end/.test(s.mode) && s.gate < 0) { jeer(); return; } if (s.gate >= 0) { openGate(s.gate); s.gate = -1; } s.x = clamp(s.x, S.x + 165, S.x + 210); while (!FIRM[at(s.x)]) s.x++; s.h = s.vh = 0; s.first = 0; s.mode = s.x > P.plank ? s.caught ? 'ship' : 'plank' : 'wait'; if (s.x > P.plank) s.x = P.plank; s.t = 0; s.act = 'nose'; s.actT = 2; jeer(); }
  /* somebody has put the hero somewhere else (a test, a look at a place) */
  function placed() { if (s.gate >= 0) { openGate(s.gate); s.gate = -1; } s.h = s.vh = s.v = s.first = 0; if (S.x > D.deck.x0 - 8) { s.caught = s.caught || 1; s.mode = 'ship'; s.x = Math.min(S.x + 60, D.deck.perch[2]); return; } s.x = Math.min(S.x + P.at, P.plank); while (!FIRM[at(s.x)]) s.x++; s.mode = s.x >= P.plank ? 'plank' : 'run'; s.t = 0; }

  reset();
  return {
    state: s, CHASE: C, LINE, FIRM, piles: low, flying: fly, poles, gates, own, go, gang, sees, lineAt, gateHp,
    near: (x0, x1) => s.x > x0 && s.x < x1 && /run|trip|hide/.test(s.mode),
    input(i) {
      if (s.mode === 'open') { if (i && !s.key && s.clock > .3 && s.clock < C.OPEN.GO - .7 && S.mode === 'play') { if (s.clock < C.OPEN.GRAB) ev('steal', { x: P.grab, y: s.y }); s.clock = C.OPEN.GO - .6; s.x = S.x + P.at; s.y = lineAt(s.x); s.face = -1; S.backT = 0; } s.key = i; return 0; }
      if (s.hold > 0) return 0; if (s.slow > 0) { s.slowT ^= 1; if (s.slowT) i &= ~(LEFT | RIGHT); } return i;
    },
    ending: () => 0,
    wish() {
      if (S.mode === 'end') return { at: .5 }; if (s.mode === 'open') return { at: .16, keep: s.clock > C.OPEN.OFF ? s.x : P.grab + 14 };
      const g = gap(); return /ship|perch|climb|end/.test(s.mode) && s.gate < 0 || g < -30 ? undefined : { keep: S.x + Math.min(Math.max(g, 0), 138) };
    },
    rows: () => [['Caught', S.end === 'early' ? 'in the city' : 'on his ship'], ['Coins saved', `${s.gold} of ${C.COINS}`]],
    drive: () => S.mode !== 'play' || s.mode === 'open' ? 0 : Math.abs(gap()) < 90 ? .6 : .35
  };
}
if (typeof module !== 'undefined') module.exports = { addThief, CHASE };
