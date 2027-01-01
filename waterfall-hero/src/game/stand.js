/* The last stand: waves of skeletons at the lake, the gate opens when the last one has fallen. Rules only, deterministic; all numbers are in LV.arena
   (levels/level-one.js, ONE_ARENA). addStand(sim, LV.arena) after addMonsters. Needs sim.monsters.rise(kind, x, y): a new heap that starts to rise at once.
   It is a target like everything else, so RESET, save and load work by themselves. S.gate, S.gateT tell sim.js and view.js that the gate stands open.
   Events: wavestart { n, of, name }, waveend { n }, supply { what, x, y }, gateopen { x, y }. */
function addStand(sim, A) {
  const S = sim.S, LV = sim.LV, mon = sim.monsters, world = sim.world, st = {}, alive = () => mon.all.filter(t => t.pool && !/broken|gone/.test(t.state.mode)).length;
  const seenThere = x => Math.abs(x - S.x) < 70;
  /* a thing counts as gone when nothing of its kind and size lies within 34 px of its place */
  const KIND = { rock: o => 'rock' + o.size, platform: o => o.size === 28 ? 'slab28' : 'slab48', jar: o => ['jar', 'pot', 'cup'][o.v || 0], log: () => 'log', pine: () => 'pine' };
  const there = (what, x, o) => { const k = KIND[what](o || {}); return world.P.b.some(b => b && b.on && b.mode !== 3 && b.kind === k && Math.abs(b.x - x) < 34); };
  const clear = (what, x, y, o) => { const w = what === 'platform' ? 26 : o && o.size ? o.size / 2 + 2 : 10, h = what === 'platform' ? 38 : 24; return !seenThere(x) && !world.P.b.some(b => b && b.on && !b.piece && b.mode === 1 && b.x1 > x - w && b.x0 < x + w && b.y1 > y - h && b.y0 < y); };
  const entry = q => LV.things.findIndex(t => t[0] === q[0] && t[1] === q[1] && t[2] === q[2]);                 // the same thing in the list of the level, so that it is made and cleared away like all others
  function refill() { for (const q of A.supply) { const [what, x, y, o] = q; if (!there(what, x, o) && clear(what, x, y, o)) { world.make(entry(q)); sim.ev('supply', { what, x, y }); } } }
  /* a place for the next one: in the picture, not under his feet, not where somebody lies already */
  function place(where) {
    const used = mon.all.filter(t => t.pool && !/broken|gone/.test(t.state.mode)).map(t => t.state.x), ok = x => Math.abs(x - S.x) >= A.apart && !used.some(u => Math.abs(u - x) < 30);
    if (where === 'high') { const q = A.high.filter(([x, y]) => ok(x) && Math.abs(x - S.x) < 230 && sim.support(x, y - 6, y + 6, S.t) === 6); if (q.length) return q.sort((a, b) => Math.abs(a[0] - S.x) - Math.abs(b[0] - S.x))[0]; where = 'ahead'; }
    const f = S.face * (where === 'behind' ? -1 : 1), list = A.spots.filter(ok), cost = x => Math.max(0, Math.abs(x - S.x) - (where === 'behind' ? A.apart + 20 : A.near)) + ((x - S.x) * f < 0 ? 90 : 0) + Math.abs(x - S.x) * .1; if (!list.length) return null;
    return [list.sort((a, b) => cost(a) - cost(b))[0], A.y];
  }
  const t = { kind: 'stand', material: 'stone', state: st, box: () => null, hit: () => false,
    reset() { Object.assign(st, { at: 'quiet', wave: -1, n: 0, t: 0, away: 0, won: 0 }); S.gate = 0; S.gateT = 0; },
    step(dt) {
      st.t += dt; if (S.events.some(e => e.type === 'heroback') && /rising|fight/.test(st.at)) { for (const q of mon.all) if (q.pool && !/broken|gone/.test(q.state.mode)) { q.state.mode = 'gone'; st.n--; } st.n = Math.max(0, st.n); st.at = 'again'; st.t = 0; refill(); return; }      // those who still stood lie down; the fallen stay fallen
      if (S.mode !== 'play') return;
      if (st.at === 'quiet' && S.x > A.start) { st.wave = 0; begin(); }
      else if (st.at === 'again' && S.x > A.start) { st.at = 'rising'; st.t = 0; }
      else if (st.at === 'rising' || st.at === 'fight') {
        const w = A.waves[st.wave]; if (st.n < w.who.length && st.t > A.gap && alive() < (w.most || 4)) { const [kind, where] = w.who[st.n], p = place(where); if (p && mon.rise(kind, p[0], p[1])) { st.n++; st.t = 0; } }
        if (st.n >= w.who.length && !alive()) { st.won = st.wave + 1; sim.ev('waveend', { n: st.wave, of: A.waves.length }); st.at = 'rest'; st.t = 0; refill(); if (st.wave === A.waves.length - 1) st.at = 'won'; }
      } else if (st.at === 'won') { if (st.t > A.shine) { st.at = 'done'; S.gate = 1; S.gateT = S.t; sim.ev('gateopen', { x: A.gate.x, y: A.gate.y }); }      // first all the moons shine, then the gate opens
      } else if (st.at === 'rest' && st.t > A.rest && S.x > A.x0 - 40) { st.wave++; begin(); }
    } };
  function begin() { st.at = 'rising'; st.n = 0; st.t = 0; refill(); sim.ev('wavestart', { n: st.wave, of: A.waves.length, name: A.waves[st.wave].name }); }
  t.reset(); sim.addTarget(t); return sim.stand = Object.assign(st, {});
}
if (typeof module !== 'undefined') module.exports = { addStand };
