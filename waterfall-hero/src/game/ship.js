/* The ship, rules: three waves from bow to stern, the heaps of cargo as gates, the first pirate's entrance, what hangs and swings, the last grab. Places: TWO.deck in levels/level-two.js. Pictures: ship-view.js.
   state.at: '' (nobody on board), fight, walk (wave beaten: on to the next part), boom (the door of the deck house bends), last (all beaten: the thief has nowhere to go). state.wave: -1, then 0 to 2.
   heaps[i]: 0 stands at the side, 1 tips over, 2 in the way, 3 gone */
const SHIP = { BORED: 2.2, CALM: 1.5, HEAL: 3, BOOM: 2.3, HEAP: 24, TIP: .45, GROW: 8, NET: { x: 24, low: 62, high: 100 }, SWEEP: .5, LAST: 1.7, ROLL: .5, DULL: 6 };      // seconds, px. BORED: after so long without a fight all wake up; CALM: between two newcomers; GROW: net and sail hang there again; LAST: so long the thief stands there with shaking knees before he can be grabbed
function addShip(sim, PLAY) {
  const S = sim.S, LV = sim.LV, D = PLAY.data.deck, N = D.waves.length, s = {}, ev = sim.ev, P = () => sim.people, clamp = (v, a, b) => v < a ? a : v > b ? b : v, deck = x => PLAY.line(Math.round(x));
  const dice = () => { let r = s.rng; r ^= r << 13; r >>>= 0; r ^= r >>> 17; r ^= r << 5; s.rng = r >>>= 0; return r / 4294967296; }, pick = (a, b) => a + (b - a) * dice();
  const out = p => /away|down|gone/.test(p.state.mode), asleep = p => p.state.mode === 'sit', crew = () => P().all.filter(p => /^wave|^door/.test(p.g)), up = () => crew().filter(p => !out(p)), lamps = LV.lanterns.map((l, i) => i).filter(i => LV.lanterns[i].x > D.x0);
  const main = sim.addTarget({ kind: 'ship', material: 'wood', state: s, box: () => null, hit: () => false, reset, step });
  function reset() { Object.assign(s, { rng: 77013, at: '', wave: -1, n: 0, calm: 0, idle: 0, t: 0, boom: 0, rock: 0, rockV: 0, away: 0, thrower: -1, throwT: 0, hx: S.x, beaten: 0, door: 0, dull: 0 }); }

  /* ---- the heaps of cargo, like the gates: 66 px high. He tips them over behind him; they fall when the wave is beaten, or break after 24 points of blows (the plan said 14; then the strokes of an ordinary fight broke them nearly always) ---- */
  const heaps = D.heaps.map((x, i) => {
    const o = { on: 0, t: 0, hp: 0, hit: 9 }, y = deck(x), q = { kind: 'heap', material: 'wood', x, y, state: o, reset() { Object.assign(o, { on: 0, t: 0, hp: SHIP.HEAP, hit: 9 }); },
      box: () => o.on === 2 ? { x0: x, x1: x + D.wide, y0: y - D.high, y1: y } : null,
      hit(h) { o.hp = Math.max(s.at === 'boom' ? 1 : 0, o.hp - h.power); o.hit = 0; ev('heapcrack', { i, x: x + D.wide / 2, y: S.y - 20, hp: o.hp }); if (o.hp <= 0) fall(i); return true; },
      step(dt) { o.t += dt; o.hit += dt; if (o.on === 1 && o.t > SHIP.TIP && sim.two.wall('heap' + i, [x, y - D.high, x + D.wide, y])) { o.on = 2; ev('heapshut', { i, x, y }); } } };
    return sim.addTarget(q);
  });
  function tip(i) { const o = heaps[i].state; if (!o.on) { o.on = 1; o.t = 0; ev('heaptip', { i, x: D.heaps[i], y: heaps[i].y }); } }
  function fall(i, burst) { const o = heaps[i].state; if (o.on === 3) return; o.on = 3; o.t = 0; sim.two.wall('heap' + i, null); ev('heapfall', { i, x: D.heaps[i] + D.wide / 2, y: heaps[i].y, burst: burst ? 1 : 0 }); }

  /* ---- what hangs over the deck: nets full of cargo, and the two ropes that hold the sail ---- */
  const strike = (x0, x1, y0, y1, h) => { let n = 0; for (const p of up()) { const b = p.box(); if (b && b.x1 > x0 && b.x0 < x1 && b.y1 > y0 && b.y0 < y1 && p.hit(Object.assign({ id: 0, from: 'ship', x0, x1, y0, y1, pass: 0 }, h))) n++; } return n; };
  const nets = D.nets.map((x, i) => {
    const o = {}, y = deck(x), q = { kind: 'net', material: 'rope', x, y, state: o, reset() { Object.assign(o, { on: 1, t: 9, a: 0, v: 0, drop: 0 }); },      // on: 1 hangs, 2 falls, 0 gone; a, v: how it swings
      box: () => o.on === 1 ? { x0: x + o.a - 20, x1: x + o.a + 20, y0: y - SHIP.NET.high, y1: y - SHIP.NET.low } : null,
      hit(h) { if (h.move === 'blade' && !up().some(p => Math.abs(p.state.x - x) < 40)) { o.v += h.dir * 60; return true; } o.on = 2; o.t = 0; o.drop = 0; o.v = 0; ev('netcut', { x, y: y - SHIP.NET.high }); return true; },
      step(dt) { o.t += dt; if (o.on === 1) { o.v += (-o.a * 9 - o.v * .5) * dt; o.a += o.v * dt; } else if (o.on === 2) { o.v += 900 * dt; o.drop += o.v * dt; if (o.drop >= SHIP.NET.low) { o.on = 0; o.t = 0; o.v = 0; ev('netfall', { x, y }); strike(x - SHIP.NET.x, x + SHIP.NET.x, y - 40, y + 4, { move: 'thrown', dir: S.x < x ? 1 : -1, power: 3 }); } } else if (o.t > SHIP.GROW) { o.on = 1; o.a = 30; o.v = o.drop = 0; o.t = 0; } } };
    return sim.addTarget(q);
  });
  const knots = D.knots.map((x, i) => {
    const o = {}, y = deck(x), q = { kind: 'knot', material: 'rope', x, y, state: o, reset() { Object.assign(o, { on: 1, t: 9 }); }, box: () => o.on ? { x0: x - 5, x1: x + 5, y0: y - 36, y1: y - 2 } : null,
      hit(h) { if (h.move === 'blade') return true; o.on = 0; o.t = 0; ev('sailloose', { i, x, y: y - 30 }); return true; },
      step(dt) { const was = o.t; o.t += dt; if (!o.on) { if (was < SHIP.SWEEP && o.t >= SHIP.SWEEP) { const a = i ? D.mast + 20 : D.knots[0] - 60, b = i ? D.knots[1] + 60 : D.mast - 20; ev('sweep', { i, x: (a + b) / 2, y: y - 30, x0: a, x1: b }); strike(a, b, y - 60, y, { move: 'sail', dir: i ? 1 : -1, power: 1 }); } if (o.t > SHIP.GROW) { o.on = 1; o.t = 0; ev('sailback', { i, x, y }); } } } };
    return sim.addTarget(q);
  });

  /* ---- who comes ---- */
  const overboard = p => { const o = p.state; o.out = clamp(o.x + (dice() < .5 ? -1 : 1) * pick(12, 30), D.x0 + 6, D.x1 - 6); o.plop = 1; };      // who is beaten crawls to the rail and drops into the sea: thirty people would cover the deck
  function aboard(p, where) {
    const back = where === '<', last = s.wave < N - 1 ? D.heaps[s.wave] : 0, shut = last && heaps[s.wave].state.on < 3; let x = back ? clamp(S.x - pick(80, 110), D.x0 + 10, D.x1 - 10) : where === 'door' ? D.door : where;
    if (!back && where !== 'door' && Math.abs(x - S.x) < 60) x = S.x + pick(70, 100); if (shut) x = Math.min(x, last - 16); x = Math.min(x, D.x1 - 12); if (back && Math.abs(x - S.x) < 46) x = S.x + 60;
    P().come(p, x, deck(x), back ? { hop: 1 } : where === 'door' ? { door: 1 } : { sit: 1 }); Object.assign(p.state, { post: x, lo: D.x0 + 4, hi: shut ? last - 8 : D.x1 - 4, wake: 0 }); if (where === 'door') { s.door = 1; ev('door', { x: D.door, y: deck(D.door) }); } return p;
  }
  function begin(n) {
    s.wave = n; s.at = 'fight'; s.n = 0; s.calm = .2; s.idle = s.dull = 0; S.checkpoint = lamps[n]; if (!S.lit[lamps[n]]) { S.lit[lamps[n]] = 1; S.litAt[lamps[n]] = S.t; ev('lantern', { i: lamps[n], x: LV.lanterns[lamps[n]].x, y: LV.lanterns[lamps[n]].y }); } ev('wave', { n: n + 1, x: S.x, y: S.y });
    if (n < N - 1) tip(n); if (sim.thief.go) sim.thief.go(D.perch[n], n < N - 1 ? D.high : 40); if (n === N - 1 && P().group('door').some(p => p.state.mode === 'away')) entrance(0);
  }
  function over() {
    const h = sim.health.state; s.beaten = s.wave + 1; ev('waveover', { n: s.wave + 1, x: S.x, y: S.y }); if (h.hp < HEALTH.full) { h.hp = Math.min(HEALTH.full, h.hp + SHIP.HEAL); ev('heal', { x: S.x, y: S.y }); } s.t = 0;
    if (s.wave === 0) { fall(0); s.at = 'walk'; sim.thief.go && sim.thief.go(D.perch[1], D.high); tip(1); } else if (s.wave < N - 1) { s.at = 'boom'; s.boom = 0; sim.thief.go && sim.thief.go(D.perch[2], 40); } else { s.at = 'last'; s.t = 0; sim.thief.go && sim.thief.go(Math.abs(S.x - D.perch[2]) < 34 ? D.perch[2] - 44 : D.perch[2], 0); ev('lastone', { x: D.perch[2], y: deck(D.perch[2]) }); }
  }
  /* silence, thumping, the door bursts, and his first barrel breaks the second heap from behind: nobody is hurt, everybody has seen what he throws */
  function entrance(dt) {
    const was = s.boom; s.boom += dt; for (const a of [.45, 1, 1.5]) if (was < a && s.boom >= a) ev('doorthump', { x: D.door, y: deck(D.door), n: a });
    const B = SHIP.BOOM - .9, p = P().group('door')[0]; if (!dt || was < B && s.boom >= B) { s.door = 1; ev('doorburst', { x: D.door, y: deck(D.door) - 16 }); if (p && p.state.mode === 'away') { P().come(p, D.door, deck(D.door), { door: 1 }); Object.assign(p.state, { post: D.door, lo: D.heaps[1] - 220, hi: D.x1 - 4 }); } }
    if (dt && was < B + SHIP.ROLL && s.boom >= B + SHIP.ROLL && p && P().roll && S.x < D.heaps[1]) { p.state.face = -1; P().roll(p, -1); }
    if (dt && (s.boom >= SHIP.BOOM + .3 || s.boom > B + SHIP.ROLL && S.events.some(e => e.type === 'barrelburst' && Math.abs(e.x - D.heaps[1] - D.wide) < 24))) { fall(1, 1); s.at = 'walk'; s.boom = 0; }
  }

  function step(dt) {
    s.t += dt; s.rockV += (-s.rock * 46 - s.rockV * 3.2) * dt; s.rock += s.rockV * dt; s.throwT = Math.max(0, s.throwT - dt);      // she rocks like a spring
    const jumped = Math.abs(S.x - s.hx) > 60 && !S.events.some(e => e.type === 'heroback' || e.type === 'respawn'); s.hx = S.x;
    for (const e of S.events) { if (e.x > D.x0 - 20 && ((e.type === 'slam' && sim.world.T.joltSlam !== false) || e.type === 'netfall' || e.type === 'heapfall')) s.rockV += e.type === 'slam' ? 9 * (e.power || 3) : 26; if (e.type === 'barrelup') { let b = -1; P().all.forEach((p, i) => { if (p.kind === 'pirate' && !out(p) && (b < 0 || Math.abs(p.state.x - e.x) < Math.abs(P().all[b].state.x - e.x))) b = i; }); s.thrower = b; s.throwT = 2.6; } if (e.type === 'barrel') s.throwT = Math.min(s.throwT, .6) || .6; }
    if (S.mode === 'end' || S.mode === 'lost') return;
    if (jumped && S.x > D.x0) { const n = D.begin.filter(x => x <= S.x).length - 1; for (let i = 0; i < Math.min(n, N - 1); i++) fall(i); if (!s.away) cast(); if (n > s.wave && (n > 0 || s.at !== 'fight')) { for (const p of up()) p.state.mode = 'gone'; s.wave = n - 1; s.beaten = n; s.at = 'walk'; } }
    if (!s.away) { if (S.x > D.begin[0] && S.ground) cast(); return; }
    if (S.t - s.away > .5) for (const b of sim.world.P.b) if (b.on && b.mode !== 3 && (b.x < D.rail - 2 && b.x > D.rail - 420 || b.x > D.x1 + 8)) { if (b.x > D.rail - 140) ev('overboard', { x: b.x, y: b.y }); sim.world.Y.remove(b); }      // the gangway and the quay are gone, and behind her stern there is only the sea: nothing may lie there in the air
    if (s.at === 'boom') return entrance(dt);
    if (s.at === 'last') return;
    if (s.at === '' || s.at === 'walk') { const n = s.wave + 1; if (S.x > D.begin[n] && (!n || heaps[n - 1].state.on === 3)) begin(n); return; }
    /* a wave. Never two fat pirates at once; a new one comes at the earliest 1.5 s after the one before */
    const W = D.waves[s.wave], team = P().group('wave' + (s.wave + 1)), on = up(); for (const p of on) { const o = p.state; if (o.x < D.x0 + 2 || o.x > D.x1 - 2) { o.x = clamp(o.x, D.x0 + 3, D.x1 - 3); o.y = Math.min(o.y, deck(o.x)); } } s.calm -= dt; s.idle = on.some(p => !asleep(p)) ? 0 : s.idle + dt; if (s.idle > SHIP.BORED) for (const p of on) if (asleep(p)) p.state.wake = 1; s.dull = S.events.some(e => /^(personhurt|persondown|herohurt|clap|pot|barrel)$/.test(e.type)) ? 0 : s.dull + dt;
    if (s.dull > SHIP.DULL) { s.dull = 0; for (const p of on) { const x = clamp(S.x + (S.x > D.x1 - 120 ? -80 : 80), D.x0 + 12, D.x1 - 12), hp = p.state.hp; P().come(p, x, deck(x), { hop: 1 }); p.state.hp = hp; ev('unstuck', { x, y: deck(x), kind: p.kind }); } }      // nobody has done anything for a long time: somebody is stuck somewhere. He comes to the hero
    for (const p of on) if (asleep(p) && Math.abs(p.state.x - S.x) < 150) p.state.wake = 1;
    if (s.n < team.length) { const [k, x] = W.who[s.n], wait = k === 'f' && (on.some(p => p.kind === 'pirate') || Math.abs(S.x - D.door) < 60 && on.length && s.calm > -5); if (!wait && on.length < W.most && s.calm <= 0 && S.mode === 'play') { aboard(team[s.n++], x); s.calm = SHIP.CALM * (on.length ? 1 : .5); } } else if (!on.length) over();
  }
  /* he is on board: the gangway falls into the water, the ropes are off, there is no way back */
  function cast() { s.away = .001 + S.t; sim.two.wall('rail', [D.rail - 10, 60, D.rail, 250]); sim.two.wall('stern', [D.x1 + 6, 60, D.x1 + 16, 214]); ev('shipaway', { x: D.x0 - 20, y: 218 }); if (!S.lit[lamps[0]]) S.checkpoint = lamps[0]; }

  for (const p of crew()) p.onOut = overboard;
  reset();
  return {
    state: s, SHIP, heaps, nets, knots, up,
    /* the hero stands in the middle during the fights; who lifts a barrel must be in the picture too; the entrance of the pirate is shown */
    wish() {
      if (S.mode === 'end' || !s.away) return undefined; if (s.at === 'boom' && S.x < D.heaps[1]) { const u = s.boom, e = v => { v = clamp(v, 0, 1); return v * v * (3 - 2 * v); }; return { at: .5, look: D.heaps[1] + 48, k: e(u / .5) * e((SHIP.BOOM + .25 - u) / .25) }; }
      const t = s.throwT > 0 && P().all[s.thrower], w = { at: s.at === 'fight' ? .5 : .4 }; const k = P().keep ? P().keep() : undefined; if (k !== undefined && k !== null) w.keep = k; else if (t && !out(t) && Math.abs(t.state.x - S.x) < 175) w.keep = t.state.x; else if (s.at === 'last') w.keep = clamp(D.perch[2], S.x - 130, S.x + 130); return w;
    },
    rows: () => s.beaten ? [['Waves beaten', `${s.beaten} of ${N}`]] : [], drive: () => S.mode !== 'play' ? 0 : s.at === 'fight' ? .6 + .2 * s.wave : s.at === 'boom' ? .2 : s.at ? .35 : 0
  };
}
if (typeof module !== 'undefined') module.exports = { addShip, SHIP };
