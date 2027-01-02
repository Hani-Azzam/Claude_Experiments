/* A programmed player for level two: presses the real buttons and only knows what a person sees, with a delay (lag), and makes mistakes. For the demo, the film and the odds (chase-test.cjs). First version: work/level2/round2/chase/code/players.js
     makeTwoPlayer(sim, { skill, seed }) -> { next() gives the buttons, length }     skill: a name of TWO_SKILL or a table like it */
const TWO_SKILL = {
  /* lag: seconds until he reacts; slip: how often he misjudges a jump; miss: how often he does not react at all; stand: how often he stops to fight to the end instead of passing; pause: seconds he stands and looks, every `every` seconds;
     blade: seconds between two throws at the thief; reads: how often he waits for the moment the thief looks ahead; toy: how often he uses a thing of the street; mash: seconds between blows; aim: how often he answers the pirate well */
  beginner: { lag: .42, slip: .16, miss: .4, stand: .75, pause: [.5, 1.6], every: 9, blade: 7, reads: .1, toy: .12, mash: .34, aim: .5 },
  average: { lag: .3, slip: .07, miss: .18, stand: .35, pause: [.3, .9], every: 22, blade: 4, reads: .4, toy: .35, mash: .25, aim: .75 },
  good: { lag: .2, slip: .02, miss: .05, stand: .08, pause: [.2, .4], every: 60, blade: 2.2, reads: .8, toy: .7, mash: .19, aim: .92 },
  expert: { lag: .15, slip: .01, miss: .02, stand: .05, pause: [.2, .3], every: 90, blade: 1.8, reads: .93, toy: .95, mash: .17, aim: .95 }      // has played it many times
};
function makeTwoPlayer(sim, part, skill, seed) {
  if (part && part.skill) ({ skill, seed } = part);
  const K = typeof skill === 'object' ? skill : TWO_SKILL[skill] || TWO_SKILL.average, S = sim.S, LV = sim.LV, D = sim.two.PLAY.data, th = sim.thief && sim.thief.state, ship = sim.ship && sim.ship.state, all = sim.people.all; let n = ((seed || 3) * 104729 + 77) >>> 0 || 1;
  const R = () => { n ^= n << 13; n >>>= 0; n ^= n >>> 17; n ^= n << 5; n >>>= 0; return n / 4294967296; }, pick = (a, b) => a + (b - a) * R(), known = new Map(), know = (key, make) => { if (!known.has(key)) known.set(key, make()); return known.get(key); };
  const seen = key => { const k = know(key, () => ({ t: S.t + K.lag * pick(.8, 1.3), care: R() > K.miss, r: R(), r2: R(), use: R() < K.toy })); return S.t >= k.t ? k : null; };
  let jump = 0, atk = 0, sp = 0, down = 0, dive = 0, nextAtk = 0, nextBlade = pick(1.5, 3), pauseT = 0, nextPause = pick(.4, 1) * K.every, still = 0, lastX = S.x, free = 0, turn = 0; const wait = pick(.1, .4) + K.lag;
  const gaps = LV.water.map(w => [w.x0, 0]); for (const r of D ? D.platforms.filter(p => p[3] === 'roof') : []) gaps.push([r[1], 1, r[2]]); if (D && gaps.length > 2) gaps.push([2931, 1, 130]);
  const shots = () => sim.people.shots ? sim.people.shots() : [], out = p => /away|down|gone/.test(p.state.mode), quiet = p => out(p) || p.kind === 'poor' || /sit|hidden/.test(p.state.mode);
  function next() {
    if (S.mode === 'end') return 0; if (th && th.mode === 'open') return free = 0; free += DT; if (free < wait) return 0; let go = RIGHT; const gap = th ? th.x - S.x : 999, fight = ship && ship.at === 'fight'; nextAtk -= DT; nextBlade -= DT; nextPause -= DT;
    const strike = () => { if (nextAtk <= 0) { atk = .06; nextAtk = K.mash * pick(.85, 1.3); } }, leap = (h = .25) => { if (S.ground && jump <= 0) jump = h; };
    if (nextPause <= 0 && S.ground) { pauseT = pick(...K.pause); nextPause = K.every * pick(.6, 1.4); } if (pauseT > 0) { pauseT -= DT; go = 0; }
    for (const g of gaps) { const d = g[0] - S.x; if (d > -4 && d < 40 && (!g[1] || Math.abs(S.y - g[2]) < 12)) { const k = know('g' + g[0] + '/' + S.falls, () => ({ slip: R() < K.slip, at: pick(4, 12) })); if (go && !k.slip && d < k.at + 4) leap(.3); else if (k.slip && d < -2) k.slip = false; } }
    // what stands in his way: walls, low heaps, steps
    const walls = Object.values(sim.two.walls()); for (const b of walls) { const d = b[0] - S.x; if (d > -2 && d < 60 && Math.abs(S.y - b[3]) < 34 && b[3] - b[1] < 140) { const k = seen('b' + b[0]); if (k && k.care) { if (b[3] - b[1] > 40 || k.r < .6) { if (d < 44) strike(); } else if (d < 34) leap(.28); } else if (k && d < 10) strike(); } }
    still = go && Math.abs(S.x - lastX) < .2 ? still + DT : 0; lastX = S.x; if (still > .35 + K.lag) { if (walls.some(b => b[0] - S.x < 50 && b[2] > S.x)) strike(); else leap(.3); if (still > 2.5) { turn = .5; still = 0; } }
    if (sim.thief) for (const [i, q] of sim.thief.flying.entries()) if (q.state.on && q.state.x - S.x > -5 && q.state.x - S.x < 110) { const k = seen('j' + i + '/' + Math.round(q.state.t * 0 + th.trips * 0 + S.jumps * 0) + th.done.length); if (k && k.care && q.state.x - S.x < 52) strike(); }
    // pots, fire, barrels
    for (const q of shots()) { const d = q.x - S.x, a = Math.abs(d); if (q.back) continue; const k = seen('p' + q.id); if (!k || !k.care) continue;
      if (q.what === 'pot') { if (a < 42 && S.y - q.y < 60) strike(); } else if (q.what === 'fire') { if (d > 0 && d < 34 && go) leap(.2); }
      else if (q.what === 'barrel') { const z = -d * Math.sign(q.vx || 1), close = (Math.abs(q.vx) + 110) * .16 + 12; if (z > -4 && z < 130) { if (k.r < .5) { if (z < 44 && z > 6) strike(); } else if (z < close + (k.r2 < K.slip ? 24 : 0)) leap(.3); } } }
    // people
    let foe = null, fd = 1e9; for (const p of all) if (!quiet(p) && Math.abs(p.state.y - S.y) < 34) { const d = Math.abs(p.state.x - S.x); if (d < fd) { fd = d; foe = p; } }
    if (foe) { const q = foe.state, k = seen('f' + all.indexOf(foe)), dx = q.x - S.x, side = dx > 0 ? RIGHT : LEFT; if (k) {
      const stay = (ship && ship.away && foe.kind !== 'pirate') || (/^gate/.test(foe.g) ? k.r2 : k.r) < K.stand; if (stay && fd < 200) { go = fd > 30 ? side : (S.face > 0) === (dx > 0) ? 0 : side; if (fd < 46) strike(); } else if (dx > -12 && dx < 46 && k.care) strike();
      if (foe.kind === 'pirate') {                                          // he goes up to him; if he sees the open arms in time he strikes (1), jumps over him (2) or steps back (3)
        const open = /open/.test(q.mode); if (!open) k.plan = 0; else if (!k.plan) k.plan = R() < K.miss || R() > K.aim ? 1 : q.angry ? 2 + (R() < .5) : R() < .5 ? 1 : 2 + (R() < .5);
        if (q.safe > .1 && q.hp > 1) go = fd > 60 ? side : 0; else go = fd > 30 ? side : (S.face > 0) === (dx > 0) ? 0 : side; if (fd < 46) strike(); if (open && q.t > K.lag * .9) { if (k.plan === 2) { atk = 0; if (q.t > Math.max(K.lag, .36)) leap(.3); } if (k.plan === 3) { go = side === RIGHT ? LEFT : RIGHT; atk = 0; } }
      }
    } } else if (fight) { let p = null, pd = 1e9; for (const f of all) if (/^wave|^door/.test(f.g) && !out(f) && Math.abs(f.state.x - S.x) < pd) { pd = Math.abs(f.state.x - S.x); p = f; } go = p ? pd < 8 ? 0 : p.state.x > S.x ? RIGHT : LEFT : 0; if (p && p.state.mode === 'sit' && pd < 44) strike(); }
    // he stands on something and all of them are below: down onto them (ground slam)
    if (fight && !foe) { const g = sim.two.PLAY.line(Math.round(S.x)); if (S.ground && S.y < g - 24 && R() < DT / .5) { leap(.2); dive = 1; } if (!S.ground && dive && S.vy > -60) { down = 1; dive = 0; } }
    // the thief
    if (th && /run|trip|wait|hide|perch/.test(th.mode) && !(foe && fd < 60)) {
      if (gap > 0 && gap < 44 && th.mode !== 'perch' && Math.abs(th.y - S.y) < 30) strike();
      if (nextBlade <= 0 && gap > 40 && gap < 185 && Math.abs(th.y - S.y) < 14 && S.ground && S.blade.at === 'hand') { const good = !th.look && th.wary <= 0 && th.mode === 'run'; if (good || R() > Math.pow(K.reads, DT * 4)) { sp = .06; nextBlade = K.blade * pick(.7, 1.4); } }
      for (const [x] of D.thief.toys) { const d = x - S.x; if (d > 0 && d < 44) { const k = seen('t' + x), z = th.x - x; if (k && k.use && z > 5 && z < 95) strike(); } }
    }
    if (ship && ship.at === 'last') go = Math.abs(gap) < 4 ? 0 : gap > 0 ? RIGHT : LEFT; if (turn > 0) { turn -= DT; go = LEFT; if (S.ground) leap(.2); }
    if (atk > 0) { go |= ATTACK; atk -= DT; } if (sp > 0) { go |= SPECIAL; sp -= DT; } if (down) { go |= 64; down = 0; } if (jump > 0) { go |= JUMP; jump -= DT; } return go;
  }
  return { next, get length() { return S.mode === 'end' ? 0 : 1e9; } };
}
if (typeof module !== 'undefined') module.exports = { makeTwoPlayer, TWO_SKILL };
