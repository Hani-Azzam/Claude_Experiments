/* Simple grey stand-ins for the rules of a team whose file is not there yet: city.js, people.js, thief.js, ship.js. Same functions, same events, same states as in docs/level-two.md.
   Nothing here is meant to stay: as soon as addPeople exists, standPeople is never called. */
function standCity(sim) { const no = () => false; return { stand: 1, toys: [], gates: [], trick: no, shut: no, open: no }; }

function standPeople(sim, PLAY) {
  const S = sim.S, all = [], walk = sim.monsters.go, HP = { beggar: 2, potman: 2, pirate: 3, poor: 1 }, see = { beggar: 96, potman: 150, pirate: 170 };
  for (const q of PLAY.people || []) {
    const s = {}, K = q.kind, big = K === 'pirate', p = { kind: K, g: q.g || '', state: s, material: 'flesh', onOut: null,
      reset() { Object.assign(s, { mode: q.away ? 'away' : 'sit', x: q.x, y: q.y, post: q.x, face: -1, hp: HP[K], t: 0, safe: 0, dy: 0, on: -1 }); },
      box: () => K === 'poor' || /away|down|gone/.test(s.mode) || s.safe > 0 ? null : { x0: s.x - (big ? 11 : 6), x1: s.x + (big ? 11 : 6), y0: s.y - 27, y1: s.y },
      hit(h) { s.hp--; s.mode = 'reel'; s.t = 0; s.safe = big ? .8 : .1; s.back = (h.dir || 1) * (big ? 90 : 60); sim.ev('personhurt', { x: s.x, y: s.y, kind: K, hp: s.hp, dir: h.dir }); if (s.hp <= 0) { s.mode = 'down'; sim.ev('persondown', { x: s.x, y: s.y, kind: K, dir: h.dir }); if (p.onOut) p.onOut(p, h); } return true; },
      step(dt) {
        s.t += dt; s.safe = Math.max(0, s.safe - dt); const dx = S.x - s.x, ad = Math.abs(dx), near = Math.abs(S.y - s.y) < 40;
        if (/away|gone/.test(s.mode) || K === 'poor') return; if (s.mode === 'down') { if (s.t > 2.5) s.mode = 'gone'; return; }
        if (s.mode === 'sit') { if (near && ad < see[K]) { s.mode = 'rise'; s.t = 0; sim.ev('personrise', { x: s.x, y: s.y, kind: K }); } return; }
        if (s.mode === 'rise') { if (s.t > .55) s.mode = 'walk'; return; }
        if (s.mode === 'reel') { walk(s, s.back * dt * Math.max(0, 1 - s.t * 2.5)); if (s.t > .45) { s.mode = 'walk'; s.t = 0; } return; }
        s.face = dx < 0 ? -1 : 1; if (s.mode === 'wind') { if (s.t > .5) { s.mode = 'hit'; s.t = 0; if (ad < 34 && near) sim.hurtHero({ power: big ? 2 : 1, dir: s.face, from: 'dagger' }); } return; }
        if (s.mode === 'hit') { if (s.t > 1) s.mode = 'walk'; return; } if (ad < 28 && near) { s.mode = 'wind'; s.t = 0; } else if (ad < 260) walk(s, s.face * (big ? 46 : 70) * dt);
      } };
    p.reset(); sim.addTarget(p); all.push(p);
  }
  return { stand: 1, all, group: g => all.filter(p => p.g === g), come(p, x, y) { Object.assign(p.state, { x, y, mode: 'rise', t: 0, hp: HP[p.kind] }); return p; }, busy: (x, r) => all.some(p => /rise|walk|wind|hit|reel/.test(p.state.mode) && Math.abs(p.state.x - x) < r), drive: () => all.some(p => /rise|walk|wind|hit|reel/.test(p.state.mode) && Math.abs(p.state.x - S.x) < 260) ? .4 : 0 };
}

/* runs ahead, waits for the hero, is caught twice by running into him. At the end of the ship he can go no farther */
function standThief(sim, PLAY) {
  const S = sim.S, D = PLAY.data, s = {}, END = D.deck ? D.deck.perch[2] : D.w - 60, roof = x => D.platforms.find(p => p[3] === 'roof' && x >= p[0] && x < p[1]), wayAt = x => { const r = roof(x); return r ? r[2] : x > 2930 && x < 4010 ? 130 : PLAY.line(x); };
  const t = { kind: 'thief', material: 'flesh', state: s, box: () => null, hit: () => false, reset() { Object.assign(s, { mode: 'run', x: S.x + D.thief.at, y: 244, v: 0, face: 1, caught: 0, t: 0, hold: 0 }); },
    step(dt) {
      s.t += dt; s.hold = Math.max(0, s.hold - dt); if (S.mode !== 'play') return; const gap = s.x - S.x;
      if (s.mode === 'run') s.v = gap > 190 ? 0 : gap > 150 ? 82 : 104; else if (s.mode === 'off') { s.v = 138; if (s.t > 1.9) s.mode = 'run'; }
      if (S.events.some(e => e.type === 'heroback' || e.type === 'respawn')) s.x = Math.max(s.x, S.x + 120);
      s.x = Math.min(END, s.x + s.v * dt); s.y = wayAt(Math.round(s.x)); s.face = s.v ? 1 : -1;
      if (s.mode === 'run' && S.ground && Math.abs(gap) < 15 && Math.abs(S.y - s.y) < 26) {
        s.caught++; sim.ev('caught', { n: s.caught, x: s.x, y: s.y }); if (s.x >= END - 1) sim.two.finish('ship'); else if (s.caught > 1) sim.two.finish('early'); else { s.mode = 'off'; s.t = 0; s.hold = .85; sim.ev('shoved', { x: S.x, y: S.y, dir: -1 }); }
      }
    } };
  t.reset(); sim.addTarget(t); return { stand: 1, state: s, input: i => s.hold > 0 ? 0 : i, ending: () => 0, rows: () => [['Caught', S.end === 'early' ? 'in the city' : 'on the ship']] };
}
function standShip() { return { stand: 1 }; }

/* the automatic player: runs to the right, jumps what is in his way, strikes who is near. levels/two-player.js with makeTwoPlayer(sim, part) takes his place */
function makeRunner(sim, part) {
  if (typeof makeTwoPlayer !== 'undefined') return makeTwoPlayer(sim, part); const S = sim.S; let n = 0, jump = 0, last = S.x, still = 0;
  return { next() { n++; if (Math.abs(S.x - last) > .3) { still = 0; last = S.x; } else still++; let i = sim.thief && S.x > sim.LV.w - 200 && sim.thief.state.x < S.x - 8 ? LEFT : RIGHT; const X = Math.round(S.x), hole = S.ground && sim.LV.water.some(w => w.x0 > X && w.x0 - X < 16), foe = sim.people.all.some(p => p.box() && Math.abs(p.state.x + 0 - S.x) < 34 && Math.abs(p.state.y - S.y) < 30 && p.state.mode !== 'sit'); if (jump > 0) { jump--; i |= JUMP; } else if (S.ground && (hole || still > 20)) { jump = 30; still = 0; i |= JUMP; } if (foe && n % 30 < 5) i |= ATTACK; return i; }, get length() { return S.mode === 'end' ? 0 : 1e9; } };
}
if (typeof module !== 'undefined') module.exports = { standCity, standPeople, standThief, standShip, makeRunner };
