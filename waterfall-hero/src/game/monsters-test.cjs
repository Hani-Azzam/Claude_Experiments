/* node monsters-test.cjs    the skeletons in every awkward case, without drawing. About a minute. */
const { rules, load } = require('./monsters-game.cjs'), fs = require('fs'), LEFT = 1, RIGHT = 2, JUMP = 4, ATTACK = 8, SPECIAL = 16;
let bad = 0; const ok = (n, c, x = '') => { if (!c) bad++; console.log(`  ${c ? 'ok  ' : 'FAIL'} ${n} ${x}`); };
let seed = 11; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, mash = i => i % 14 < 6 ? ATTACK : 0;
const world = (monsters, start) => rules({ monsters, start: Object.assign({ x: 2500, y: 280, lantern: 4, zone: 4 }, start) }), UP = m => !['asleep', 'waking', 'broken', 'gone'].includes(m);
const put = (g, x, y) => { const S = g.S; S.x = x; S.y = g.mon.settle(x, y); S.foot = S.y; S.vx = S.vy = 0; S.ground = true; S.kind = 1; };
const rouse = g => { for (const t of g.mon.all) { t.state.mode = 'idle'; t.state.t = 0; } };
/* what must always hold for everyone who stands; returns a list of complaints */
function watch(g) {
  const was = g.mon.all.map(t => ({ x: t.state.x, y: t.state.y, d: 0, turns: [] })), out = { water: 0, air: 0, rock: 0, jump: 0, shake: 0, far: 0 }, deep = g.LV.water.filter(w => w.kind === 'deep'); let n = 0;
  return { out, look() { n++; g.mon.all.forEach((t, i) => {
    const s = t.state, w = was[i]; if (s.mode === 'gone' || s.mode === 'broken') return; const d = s.x - w.x, lying = s.mode === 'asleep'; if (!lying && Math.abs(d) > 1.5) out.jump++;
    if (d) { const k = Math.sign(d); if (w.d && k !== w.d) { w.turns.push(n); w.turns = w.turns.filter(q => q > n - 120); if (w.turns.length > 6) { out.shake++; w.turns = []; if (process.env.V) console.log('   shakes', t.kind, s.mode, s.x.toFixed(1), 'hero', g.S.x.toFixed(1), 'others', g.mon.all.filter(o => o !== t && Math.abs(o.state.x - s.x) < 30).map(o => o.state.mode + o.state.x.toFixed(1)).join()); } } w.d = k; }
    if (d || s.y !== w.y) { if (deep.some(q => s.x + 6 > q.x0 && s.x - 6 < q.x1 && s.y > q.y)) out.water++; if (g.mon.ground(s.x, s.y, s.y) < 0) out.air++; if (g.sim.blocked(Math.floor(s.x + .5), s.y)) out.rock++; if (Math.abs(s.x - t.home.x) > t.K.leash + 40) out.far++; } w.x = s.x; w.y = s.y;
  }); } };
}
const clean = o => Object.values(o).every(v => !v);

console.log('ground'); {
  const g = rules(); let off = 0; for (const t of g.mon.all) if (g.sim.blocked(Math.floor(t.home.x + .5), t.home.y) || g.mon.ground(t.home.x, t.home.y, t.home.y) < 0) { off++; console.log('   bad home', t.kind, t.home); } ok(`all ${g.mon.all.length} lie on firm ground`, !off);
  // the hero is set down all round each of them, so each walks to both ends of where he can go
  const sum = { water: 0, air: 0, rock: 0, jump: 0, shake: 0, far: 0 }; let moved = 0; const w = watch(g); for (let round = 0; round < 10; round++) for (const t of g.mon.all) { const d = [-60, 60, -140, 140, -25, 200, -200, 90, -90, 5][round]; rouse(g); g.S.mode = 'play'; g.mon.health.hp = 10; g.S.x = Math.max(20, Math.min(4640, t.home.x + d)); g.S.y = t.home.y - 2; g.S.vy = 0; const x0 = t.state.x; for (let i = 0; i < 160; i++) { g.S.y = t.home.y - 2; g.S.x = Math.max(20, Math.min(4640, t.home.x + d)); g.S.mode = 'play'; g.mon.health.hp = 10; g.sim.step(0); w.look(); } moved += Math.abs(t.state.x - x0); }
  ok('never in water, in the air, in rock, jumping or shaking', clean(w.out) && moved > 500, JSON.stringify(w.out) + `, walked ${moved.toFixed(0)} px`);
}

console.log('every move of the hero breaks them'); {
  const M = { swing1: [20, i => i < 4 ? ATTACK : 0], swing2: [20, mash, 2], swing3: [20, mash, 3], air: [22, i => i < 40 ? JUMP : i > 50 && i < 56 ? ATTACK : 0], 'blade going': [90, i => i < 4 ? SPECIAL : 0], 'blade coming back': [-90, i => i < 4 ? SPECIAL : 0] };
  let tried = 0, broke = 0; for (const kind of ['sword', 'bow']) for (const mode of ['asleep', 'waking', 'idle', 'winding']) for (const [n, [dx, f, nth]] of Object.entries(M)) {
    const g = world([[kind, 2500 + dx, 280]]), s = g.mon.all[0].state; g.sim.view = { x0: 2420, x1: 2620 }; const hold = nth ? nth - 1 : 0; let by = '', swings = 0; tried++;
    for (let i = 0; i < 260 && !by; i++) { if (swings < hold || (hold && g.S.act && g.S.actT < .12 && swings === hold && s.mode === 'gone')) s.mode = 'gone'; else if (s.mode === 'gone') { s.mode = mode; s.t = 0; s.hp = 1; s.x = g.S.x + 22; } else if (i === 0) { s.mode = mode; s.t = mode === 'waking' ? .3 : 0; } g.sim.step(f(i)); for (const e of g.S.events) { if (e.type === 'swing') swings++; if (e.type === 'break' && e.material === 'bone') by = e.move; } }
    const want = n.startsWith('blade') ? 'blade' : n; if (by !== want) ok(`${kind} ${mode} by ${n}`, false, 'got ' + by); else broke++;
  } ok('sword and bow; lying, rising, standing, striking; swing1, 2, 3, air, blade on both passes', broke === tried, `${broke} of ${tried}`);
  const g = world([['sword', 2520, 280], ['sword', 2530, 280], ['bow', 2537, 280]]); rouse(g); let n = 0; for (let i = 0; i < 20; i++) { g.sim.step(i < 4 ? ATTACK : 0); n += g.S.events.filter(e => e.type === 'break').length; } ok('one swing takes several at once', n === 3, n); let far = 0, rest = 0; for (let i = 1; i < 480; i++) { g.sim.step(0); if (!rest && g.mon.bones.b.every(b => b.still)) rest = i / 120; } for (const b of g.mon.bones.b) far = Math.max(far, b.x - 2530); ok('bones come to rest on the ground', g.mon.bones.b.every(b => b.still && g.GRID[Math.floor(b.y) * 4800 + Math.floor(b.x)] !== 1), g.mon.bones.b.filter(b => !b.still || g.GRID[Math.floor(b.y) * 4800 + Math.floor(b.x)] === 1).map(b => JSON.stringify([b.k, b.still, b.x, b.y, b.vx, b.vy, b.va, b.a])).join(' ') + ` ${g.mon.bones.b.length} bones, all still after ${rest.toFixed(1)} s, up to ${far.toFixed(0)} px away`); for (let i = 0; i < 1000; i++) g.sim.step(0); ok('and are gone after a while', !g.mon.bones.b.length);
}

console.log('what the ear and the eye need'); {
  const tell = (list, f, n) => { const g = world(list), out = []; for (let i = 0; i < n; i++) { g.sim.step(f(i, g)); for (const e of g.S.events) out.push(Object.assign({ at: i / 120 }, e)); } return out; };
  for (const kind of ['sword', 'bow']) { const L = tell([[kind, 2580, 280]], () => 0, 520), t = L.filter(e => e.type === 'bone'), w = L.find(e => e.type === 'wake'), jaw = L.find(e => e.type === 'jaw'); ok(kind + ': soil, seven bones in order, then the jaw', w && t.length === 7 && t.every((e, i) => e.n === i && e.at > w.at && (!i || e.at > t[i - 1].at)) && jaw && jaw.at > t[6].at, 'at ' + t.map(e => (e.at - w.at).toFixed(2)).join(' ') + ', jaw ' + (jaw.at - w.at).toFixed(2)); }
  { const L = tell([['bow', 2585, 280]], () => 0, 1600), a = L.filter(e => e.type === 'aim'), l = L.filter(e => e.type === 'loose'); ok('a clear moment before every arrow', l.length > 2 && l.every(q => a.some(e => q.at - e.at > .1 && q.at - e.at < .14)), `${a.length} aimed, ${l.length} loosed`); const h = L.filter(e => e.type === 'arrowhit'); ok('every arrow that flies also ends, with its own number', l.length > 2 && l.every(q => q.id > 0 && (h.some(e => e.id === q.id && e.at > q.at) || q.at > 12)), l.map(e => e.id).join(' ')); }
  { const g = world([['sword', 2540, 280], ['sword', 2560, 280], ['bow', 2580, 280]]); rouse(g); g.sim.view = { x0: 2420, x1: 2740 }; const n = []; for (let i = 0; i < 90; i++) { g.sim.step(i < 4 ? SPECIAL : 0); for (const e of g.S.events) if (e.type === 'break') n.push(e.n); } ok('one throw through three counts 1, 2, 3', n.join() === '1,2,3', n.join()); for (let i = 0; i < 90; i++) g.sim.step(0); ok('and the count is over afterwards', g.mon.shared.comboT === 0); }
}

console.log('a hero who runs straight on'); {
  for (const kind of ['sword', 'bow']) { const g = world([[kind, 2640, 280]], { x: 2440 }), s = g.mon.all[0].state; let skull = null; for (let i = 0; i < 400 && skull === null; i++) { g.sim.step(RIGHT); if (g.S.events.some(e => e.type === 'bone' && e.n === 5)) skull = s.x - g.S.x; } ok(kind + ': the skull is on before he is there', skull > 10, `${skull === null ? '-' : skull.toFixed(0)} px ahead of him`); }
  { const g = world([['sword', 2600, 280], ['sword', 2630, 280], ['bow', 2660, 280]], { x: 2440 }), at = []; for (let i = 0; i < 400; i++) { g.sim.step(i < 170 ? RIGHT : 0); for (const e of g.S.events) if (e.type === 'wake') at.push(i / 120); } ok('a group rises one after the other', at.length === 3 && at[1] - at[0] > .15 && at[2] - at[1] > .15, at.map(t => t.toFixed(2)).join(' ')); }
  { const g = world([['sword', 2500, 280]], { x: 2500 }), s = g.mon.all[0].state; rouse(g); let inside = 0; for (let i = 0; i < 2400; i++) { g.sim.step(0); if (i > 60 && Math.abs(s.x - g.S.x) < 10) inside++; } ok('he does not stay inside the hero', inside < 40, `${inside} of 2340 steps nearer than 10 px`); }
}

console.log('arrows'); {
  const shoot = (dx, f, n = 700, dy = 280) => { const g = world([['bow', 2500 + dx, 280]]), r = { g, hurt: 0, how: [], draw: [], loose: [], v: [] }; rouse(g); for (let i = 0; i < n; i++) { g.sim.step(f(i, g)); for (const e of g.S.events) { if (e.type === 'herohurt') r.hurt++; if (e.type === 'arrowhit') r.how.push(e.how); if (e.type === 'draw') r.draw.push(i / 120); if (e.type === 'loose') r.loose.push(i / 120); } } return r; };
  { const r = shoot(110, () => 0, 1400), a = r.loose.slice(1).map((t, i) => t - r.loose[i]); ok('fairly slow', a.every(t => t > 2.5 && t < 3.3), 'seconds between arrows ' + a.map(t => t.toFixed(2)).join(' ')); ok('each arrow after 0.9 s of drawing', r.loose.every((t, i) => Math.abs(t - r.draw[i] - .9) < .02)); ok('hits a hero who stands still', r.hurt === r.how.length && r.hurt > 2, r.hurt + ' of ' + r.loose.length); }
  { const near = g => g.mon.arrows.find(a => a.state.at === 'fly' && a.state.by === 'monster' && Math.abs(a.state.x - g.S.x) < 52); let press = 0; const r = shoot(110, (i, g) => { if (near(g)) press = 30; return press-- > 0 ? JUMP : 0; }, 1400); ok('can be jumped over', !r.hurt && r.loose.length > 2, `${r.hurt} hits of ${r.loose.length}`); }
  { let press = 0; const r = shoot(110, (i, g) => { const a = g.mon.arrows.find(a => a.state.at === 'fly' && a.state.by === 'monster' && Math.abs(a.state.x - g.S.x) < 46); if (a && press <= 0) press = 12; return press-- > 6 ? ATTACK : 0; }, 700); ok('a swing knocks it back and that breaks the archer', r.how.includes('back') && r.g.mon.all[0].state.mode === 'gone' && !r.hurt, r.how.join()); }
  { const r = shoot(110, (i, g) => g.S.blade.at === 'hand' && g.mon.arrows.some(a => a.state.at === 'fly') ? SPECIAL : 0, 420); ok('the blade cuts it', r.how.includes('cut'), r.how.join()); }
  { const r = shoot(110, i => i > 100 && i < 190 ? LEFT : 0, 420); const g = world([['bow', 2610, 280]]); rouse(g); let stick = 0; for (let i = 0; i < 700; i++) { if (i > 110) { g.S.x = 2480; g.S.y = 200; g.S.vy = 0; g.S.ground = false; } g.sim.step(0); stick += g.S.events.filter(e => e.type === 'arrowhit' && e.how === 'stick').length; } ok('sticks in the forest floor or a trunk when it misses', stick > 0, `${stick} stuck`); }
}

console.log('fights'); {
  const GROUPS = { 'one sword': [['sword', 2580, 280]], 'one bow': [['bow', 2585, 280]], 'one of each': [['sword', 2580, 280], ['bow', 2620, 280]], 'three swords': [['sword', 2570, 280], ['sword', 2595, 280], ['sword', 2620, 280]], 'two swords, two bows': [['sword', 2575, 280], ['bow', 2600, 280], ['sword', 2625, 280], ['bow', 2650, 280]], 'six on both sides': [['sword', 2430, 280], ['bow', 2410, 280], ['sword', 2570, 280], ['sword', 2590, 280], ['bow', 2620, 280], ['sword', 2640, 280]] };
  const run = (list, f, secs) => { const g = world(list, { x: 2500 }); const r = { hurt: 0, blind: 0, both: 0, down: 0, t: 0, g }, wound = new Map(); let last = -9; for (let i = 0; i < secs * 120; i++) { g.sim.step(f(i, g)); g.mon.all.forEach((t, n) => { if (t.state.mode === 'winding') wound.set(n, i); }); const at = g.mon.all.filter(t => t.kind === 'sword' && (t.state.mode === 'winding' || t.state.mode === 'attacking')).length; if (at > 1) r.both++; for (const e of g.S.events) { if (e.type === 'herohurt') { r.hurt++; if (i - last < 95) r.fast = 1; last = i; if (e.from === 'sword' && ![...wound.values()].some(q => i - q < 16)) r.blind++; } if (e.type === 'herodown') { r.down++; r.at = r.at || i / 120; } } r.t = i / 120; if (g.mon.all.every(t => t.state.mode === 'gone')) break; } return r; };
  for (const [n, list] of Object.entries(GROUPS)) {
    const fight = run(list, (i, g) => { const q = g.mon.all.filter(t => !['gone', 'broken'].includes(t.state.mode)).sort((a, b) => Math.abs(a.state.x - g.S.x) - Math.abs(b.state.x - g.S.x))[0]; return mash(i) | (q ? q.state.x > g.S.x ? RIGHT : LEFT : 0); }, 40), simple = run(list, i => mash(i) | RIGHT * (i < 900 ? 1 : 0) | (i >= 900 ? LEFT : 0), 40), idle = run(list, () => 0, 45);
    ok(n, fight.t < 30 && !fight.down && !simple.down && !idle.blind && !idle.both && !idle.fast && !fight.blind, `running and mashing: ${fight.t.toFixed(1)} s, hurt ${fight.hurt}; standing still: hurt ${idle.hurt} times in 45 s${idle.down ? `, down after ${idle.at.toFixed(0)} s` : ''}`);
    if (!idle.hurt) ok('   he who stands still is hurt at all', false);
  }
  { const g = world([['sword', 2530, 280]]); g.M.HEALTH.on = false; rouse(g); let d = 0; for (let i = 0; i < 5000; i++) { g.sim.step(0); d += g.S.events.filter(e => e.type === 'herodown').length; } ok('health switched off: never down', !d && g.mon.health.hp === 10); g.M.HEALTH.on = true; }
  { const g = world([['sword', 2530, 280], ['sword', 2470, 280], ['bow', 2590, 280]]); rouse(g); let down = 0, back = 0; for (let i = 0; i < 6000 && !back; i++) { g.sim.step(0); for (const e of g.S.events) { if (e.type === 'herodown') down = i; if (e.type === 'heroback') back = i; } } ok('down at 0, back at his lantern with full health', down && back && Math.abs(g.S.x - g.LV.lanterns[4].x - 22) < 3 && g.mon.health.hp === 10 && g.S.mode === 'play', `down for ${((back - down) / 120).toFixed(2)} s`); }
}

console.log('the same again'); {
  const keys = Array.from({ length: 14400 }, (_, i) => i % 9 ? -1 : (rnd() < .6 ? RIGHT : rnd() < .5 ? LEFT : 0) | (rnd() < .35 ? JUMP : 0) | (rnd() < .3 ? ATTACK : 0) | (rnd() < .1 ? SPECIAL : 0)); for (let i = 1; i < keys.length; i++) if (keys[i] < 0) keys[i] = keys[i - 1];
  const all = g => JSON.stringify(g.sim.save()), a = rules(), b = rules(); for (const k of keys) { a.sim.step(k); b.sim.step(k); } ok('same input, same result', all(a) === all(b));
  const c = rules(); let snap; for (let i = 0; i < 9000; i++) { c.sim.step(keys[i]); if (i === 5000) snap = JSON.parse(JSON.stringify(c.sim.save())); } const end = all(c); c.sim.load(snap); for (let i = 5001; i < 9000; i++) c.sim.step(keys[i]); ok('saved in the middle and played on: same result', all(c) === end); const d = rules(); d.sim.reset(); const first = all(d); for (let i = 0; i < 3000; i++) d.sim.step(keys[i]); d.sim.reset(); ok('RESET puts everything back', all(d) === first);
  const e = rules({}, null); for (const k of keys) e.sim.step(k); const pose = g => g.mon.all.map(t => t.state.mode + t.state.x.toFixed(2)).join(); ok('the art changes nothing in the fight', Math.abs(e.S.x - a.S.x) < .01 && pose(e) === pose(a));
}

console.log('a hero who hops far above'); {
  const g = world([['bow', 2560, 280]]), s = g.mon.all[0].state; rouse(g); let turns = 0, d = 0, x = s.x; for (let i = 0; i < 1200; i++) { g.S.x = 2700; g.S.y = 150 + 22 * Math.sin(i / 11); g.S.vy = 0; g.S.ground = false; g.sim.step(0); const k = Math.sign(s.x - x); if (k && d && k !== d) turns++; if (k) d = k; x = s.x; } ok('does not make him walk to and fro', turns < 4, `${turns} times in 10 s`);
}

console.log('random play'); {
  const sum = {}; let steps = 0, stuck = 0, errors = 0, falls = 0, downs = 0, broken = 0, hero = 0, minutes = 0;
  for (let run = 0; run < 8; run++) { const g = rules(), S = g.S, w = watch(g); put(g, [2424, 2424, 3230, 4200, 660, 1560, 160, 2260][run], [280, 280, 172, 245, 234, 244, 236, 168][run]); let k = 0, x0 = 0; for (let i = 0; i < 9000; i++) { if (i % 9 === 0) k = (rnd() < .58 ? RIGHT : rnd() < .6 ? LEFT : 0) | (rnd() < .4 ? JUMP : 0) | (rnd() < .2 ? ATTACK : 0) | (rnd() < .06 ? SPECIAL : 0); try { g.sim.step(k); } catch (e) { errors++; console.log(e); break; } w.look(); steps++; if (S.mode === 'play' && g.sim.blocked(Math.floor(S.x + .5), Math.floor(S.y))) hero++; for (const e of S.events) { if (e.type === 'break') broken++; if (e.type === 'herodown') downs++; if (e.type === 'lost') falls++; } if (!(g.mon.bones.b.length <= g.M.BONES.max)) errors++; if (S.mode === 'end') break; } for (const k in w.out) sum[k] = (sum[k] || 0) + w.out[k]; }
  ok(`${(steps / 7200).toFixed(0)} minutes without a fault`, !errors && clean(sum) && !hero, JSON.stringify(sum) + `, hero in rock ${hero}, ${broken} broken, hero down ${downs}, in the river ${falls}`);
}

console.log('with the real camera'); {
  for (const [vw, vh] of [[195, 320], [400, 185]]) { const g = load(vw, vh), S = g.S, V = g.view.V; g.view.start(); let shots = 0, hidden = 0, drawHidden = 0, worst = 0, flight = [], k = 0, t = 0; const born = new Map();
    for (let i = 0; i < 120 * 150; i++) { if (i % 12 === 0) k = rnd() < .5 ? RIGHT : rnd() < .5 ? LEFT : 0; if (i % 2400 === 0) { S.x = 2424 + (i / 2400 | 0) * 90; S.y = 279; g.view.snap(); } g.mon.health.hp = 10; while (!g.view.advance(() => k, e => { const out = e.x < V.camx ? V.camx - e.x : e.x > V.camx + vw ? e.x - V.camx - vw : 0; if (e.type === 'draw') { if (out > 6) { drawHidden++; if (process.env.V) console.log('   drawn outside', vw, out.toFixed(0), (e.x - S.x).toFixed(0), 'face', S.face, (i % 2400)); } } if (e.type === 'loose') { shots++; flight.push(Math.abs(e.x - S.x) / 190); if (out > 6) { hidden++; worst = Math.max(worst, out); if (process.env.V) console.log('   loosed outside', vw, out.toFixed(0), (e.x - S.x).toFixed(0), S.face, i % 2400); } } })); }
    ok(`${vw} wide: no bow is drawn outside the picture`, shots > 15 && drawHidden <= shots * .03, `${shots} arrows, drawn outside ${drawHidden}, loosed outside after he ran on ${hidden} (at most ${worst.toFixed(0)} px), flight ${Math.min(...flight).toFixed(2)} to ${Math.max(...flight).toFixed(2)} s`); }
}

console.log('time'); {
  // loaded as ordinary modules: inside vm every global name costs extra time, which a page does not pay
  const { makeSim } = require('./sim.js'), { addMonsters } = require('./monsters.js'), { MONSTER_TEST } = require('./levels/monster-test.js'), A = __dirname + '/../../assets/', GRID = require('./png.cjs').read(A + 'collision.png').px;
  const make = (monsters, x, y = 280) => { const sim = makeSim(MONSTER_TEST.setup(JSON.parse(fs.readFileSync(A + 'level.json'))), GRID), mon = addMonsters(sim, { monsters, start: { x, y, lantern: 4, zone: 4 } }, null); sim.reset(); return { sim, mon }; };
  const list = Array.from({ length: 20 }, (_, i) => [i % 3 ? 'sword' : 'bow', 2420 + i * 34, 280]), time = (g, n) => { for (let i = 0; i < 3000; i++) { g.mon.health.hp = 10; g.sim.step(i % 200 < 100 ? RIGHT : LEFT); } const t = process.hrtime.bigint(); for (let i = 0; i < n; i++) { g.mon.health.hp = 10; g.sim.step(i % 200 < 100 ? RIGHT : LEFT); } return Number(process.hrtime.bigint() - t) / n / 1000; };
  const none = time(make([], 2700), 20000), g = make(list, 2700); rouse(g); const all = time(g, 20000), far = time(make(list, 200, 238), 20000); ok('20 skeletons awake', all - none < 60, `${(all - none).toFixed(1)} microseconds a step (the rest of the rules ${none.toFixed(1)}), far away ${(far - none).toFixed(1)}`);
}
console.log(bad ? `${bad} FAILED` : 'ALL PASSED'); process.exit(bad ? 1 : 0);
