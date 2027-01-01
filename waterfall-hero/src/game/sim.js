/* The rules of the level: deterministic, 120 steps a second, no drawing and no sound in here. The hero himself is in hero-sim.js.
   Input is a bit mask per step: 1 = left, 2 = right, 4 = jump, 8 = attack, 16 = special.  What happens is reported in S.events. */
if (typeof require !== 'undefined' && typeof makeHero === 'undefined') Object.assign(globalThis, require('./hero-sim.js'));

function makeSim(LV, GRID, ART) {                                 // [world] marks what the reactive world (things.js, grab.js) needs; without LV.world none of it runs
  const W = LV.w, H = LV.h, P = LV.physics, HALF = P.body_w / 2, BH = P.body_h;
  const cosr = a => Math.round(Math.cos(a) * 1e7) / 1e7;          // rounded, so every browser gets the same number
  const logX = (L, t) => L.xa + (L.xb - L.xa) * (.5 - .5 * cosr(2 * Math.PI * (t / L.period + L.phase)));
  const deep = LV.water.filter(w => w.kind === 'deep'), shallow = LV.water.filter(w => w.kind === 'shallow');
  const secretOf = p => LV.secrets.findIndex(s => p.x >= s.x0 && p.x <= s.x1 && !(p.x === 76) && (s.x0 < 3000 || p.y < 80));
  const PETALS = LV.petals.map(p => ({ x: p.x, y: p.y, secret: secretOf(p) }));
  const S = {};

  function reset() {
    Object.assign(S, {
      tick: 0, t: 0, runTicks: 0, mode: 'play', modeT: 0,
      x: LV.spawn.x, y: LV.spawn.y, vx: 0, vy: 0, kind: 1, standing: -1,
      wind: null, inWater: false, wet: 0, foot: LV.spawn.y,
      petals: PETALS.map(() => 0), petalCount: 0, secrets: LV.secrets.map(() => 0),
      lit: LV.lanterns.map(l => l.lit ? 1 : 0), litAt: LV.lanterns.map(l => l.lit ? -99 : 1e9), checkpoint: 0,
      lilies: LV.lilies.map(() => ({ load: 0, gone: 0 })), falls: 0, zone: 1, events: []
    });
    hero.reset(); for (const q of targets) { q.seen = []; if (q.t.reset) q.t.reset(); }
    if (sim.world) { sim.world.reset(); sim.hands.reset(); }       // [world]
    return S;
  }
  const ev = (type, o) => S.events.push(Object.assign({ type, t: S.t, x: S.x, y: S.y }, o));

  function blocked(xi, y1) {                                      // is any body pixel inside rock?
    const x0 = xi - HALF, x1 = xi + HALF, y0 = Math.max(0, y1 - BH);
    if (x0 < 2 || x1 > W - 1) return true;
    for (let y = y0; y < Math.min(H, y1); y++) for (let x = x0, r = y * W; x < x1; x++) if (GRID[r + x] === 1) return true;
    return !!sim.world && sim.world.blocked(xi, y1);               // [world]
  }
  function stoneOn(i, t) {
    const s = LV.moonstones[i];
    if (s.phase === null) return !!S.lit[+s.lantern.slice(1)] && t - S.litAt[+s.lantern.slice(1)] > .5;
    return ((t / s.period + s.phase) % 1) * s.period < s.on;
  }
  /* highest row the feet can stand on between yOld and yNew -> [row, kind, index]   kinds: 1 rock 2 ledge 3 moon stone 4 lily 5 log */
  const sup = [0, 0, 0];
  function support(x, yOld, yNew, t) {
    const xi = Math.floor(x + .5), a = Math.ceil(yOld - 1e-6), b = Math.floor(yNew);
    let best = 9999, k = 0, n = -1;
    scan: for (let y = Math.max(a, 0); y <= Math.min(b, H - 1); y++)
      for (let q = xi - HALF; q < xi + HALF; q++) if (q >= 0 && q < W && GRID[y * W + q]) { best = y; k = GRID[y * W + q]; break scan; }
    LV.moonstones.forEach((s, i) => { if (s.y >= a && s.y <= b && s.y < best && xi + HALF > s.x && xi - HALF < s.x + s.w && stoneOn(i, t)) { best = s.y; k = 3; n = i; } });
    LV.lilies.forEach((s, i) => { if (s.y >= a && s.y <= b && s.y < best && xi + HALF > s.x && xi - HALF < s.x + s.w && !S.lilies[i].gone) { best = s.y; k = 4; n = i; } });
    LV.logs.forEach((s, i) => { if (s.y >= a && s.y <= b && s.y < best) { const lx = logX(s, t); if (x + HALF > lx && x - HALF < lx + s.w) { best = s.y; k = 5; n = i; } } });
    if (sim.world) { const q = sim.world.support(x, a, b, best); if (q) { best = q.y; k = q.kind; n = q.n; } }      // [world] kinds: 6 a thing, 7 a rope bridge
    sup[0] = best; sup[1] = k; sup[2] = n; return k;
  }
  const surface = () => {
    if (S.inWater) return 'water';
    if (S.kind > 5) return sim.world.surface();                    // [world]
    if (S.kind === 3) return 'crystal';
    if (S.kind === 4) return 'leaf';
    if (S.kind === 5) return 'wood';
    if (S.kind === 2) { const o = LV.oneway.find(o => S.x >= o.x - HALF && S.x <= o.x + o.y.length + HALF && Math.abs(o.y[Math.max(0, Math.min(o.y.length - 1, Math.round(S.x) - o.x))] - S.y) < 5); return o && /deck|bridge|hollow|nook|bough|branch/.test(o.kind) ? 'wood' : 'moss'; }
    return S.x > 2386 && S.x < 3150 ? 'moss' : S.x > 1640 && S.x < 2300 ? 'stone' : 'moss';
  };

  /* ---- hits: everything that can be hit is registered here and offered each active box, at most one reaction per id ---- */
  const targets = [], boxes = [], sim = { view: null };
  function addTarget(t) { targets.push({ t, seen: [] }); return t; }
  function hits() {
    boxes.length = 0; hero.boxes(boxes); if (sim.world) { sim.hands.boxes(boxes); sim.world.boxes(boxes); }      // [world]
    for (const q of targets) {
      q.t.step(DT); if (!boxes.length) continue; const b = q.t.box(); if (!b) continue;
      for (const h of boxes) if (h.x0 < b.x1 && h.x1 > b.x0 && h.y0 < b.y1 && h.y1 > b.y0 && !q.seen.includes(h.id) && q.t.hit(h)) {
        q.seen.push(h.id); if (q.seen.length > 8) q.seen.shift();
        ev('hit', { x: (Math.max(h.x0, b.x0) + Math.min(h.x1, b.x1)) / 2, y: (Math.max(h.y0, b.y0) + Math.min(h.y1, b.y1)) / 2, dir: h.dir, power: h.power, move: h.move, pass: h.pass, material: q.t.material || 'flesh' });
      }
    }
  }
  const view = () => sim.view || { x0: Math.max(0, Math.min(W - 320, S.x - 130)), x1: Math.max(320, Math.min(W, S.x + 190)) };      // without a camera (planner, checks): a window around him
  const hero = makeHero({ S, P, LV, blocked, support, sup, surface, logX, ev, view });

  function touchThings() {
    // water
    let inW = false;
    for (const w of shallow) if (S.x > w.x0 && S.x < w.x1 && S.y > w.y + 1) inW = true;
    if (inW !== S.inWater) { S.inWater = inW; if (inW) { S.wet = 1; ev('splash', { big: false }); } }
    for (const w of deep) if (S.x > w.x0 && S.x < w.x1 && S.y > w.y + 4 && !(S.ground && S.kind > 5)) return drown(w.y);      // [world] afloat on a log
    if (S.y > H - 2) return drown(H - 14);
    // petals
    for (let i = 0; i < PETALS.length; i++) if (!S.petals[i]) {
      const p = PETALS[i];
      if (Math.abs(p.x - S.x) < HALF + 4 && p.y > S.y - BH - 5 && p.y < S.y + 5) {
        S.petals[i] = 1; S.petalCount++; ev('petal', { i, x: p.x, y: p.y, n: S.petalCount });
        if (p.secret >= 0 && !S.secrets[p.secret]) { S.secrets[p.secret] = 1; ev('secret', { i: p.secret, x: p.x, y: p.y }); }
      }
    }
    // lanterns
    for (let i = 0; i < LV.lanterns.length; i++) {
      const l = LV.lanterns[i];
      if (Math.abs(l.x - S.x) < 12 && S.y > l.y - P.jump_height - 6 && S.y < l.y + 6) {
        if (!S.lit[i]) { S.lit[i] = 1; S.litAt[i] = S.t; S.checkpoint = i; ev('lantern', { i, x: l.x, y: l.y }); }
        else if (S.checkpoint !== i && S.ground) { S.checkpoint = i; ev('checkpoint', { i, x: l.x, y: l.y }); }
      }
    }
    // lily pads
    LV.lilies.forEach((l, i) => {
      const q = S.lilies[i];
      if (q.gone > 0) { q.gone -= DT; if (q.gone <= 0) { q.gone = 0; q.load = 0; ev('lilyback', { i, x: l.x + l.w / 2, y: l.y }); } }
      else if (S.ground && S.kind === 4 && S.standing === i) { q.load += DT; if (q.load >= l.sink_after) { q.gone = l.back_after; ev('lilysink', { i, x: l.x + l.w / 2, y: l.y }); } }
      else q.load = Math.max(0, q.load - DT * .5);
    });
    const z = LV.zones.find(z => S.x < z.x1) || LV.zones[5];
    if (z.id > S.zone) { S.zone = z.id; ev('zone', { id: z.id }); }
    if (S.x > LV.goal.x - 52 && S.ground && S.mode === 'play') { S.mode = 'end'; S.modeT = 0; ev('gate'); }
  }
  function drown(wy) { S.mode = 'lost'; S.modeT = 0; S.falls++; S.vx = S.vy = 0; S.wet = 1; ev('splash', { big: true, y: wy }); ev('lost'); }
  const BESIDE = 22;                                               // the hero comes back beside the lantern, not in front of it
  function goCheckpoint(i) {
    if (sim.world) { hero.placed(); S.jumping = false; S.buffer = S.coyote = 0; S.inWater = false; return sim.world.putBack(); }      // [world]
    const l = LV.lanterns[i]; S.checkpoint = i; S.x = l.x + BESIDE; S.vx = S.vy = 0; hero.placed(); S.face = 1; S.ground = false; S.jumping = false; S.buffer = S.coyote = 0; S.wind = null; S.inWater = false; S.stillT = 0;
    S.y = l.y; for (let y = l.y - 6; y < l.y + 8; y++) if (support(S.x, y, y, S.t)) { S.y = y; S.kind = sup[1]; S.ground = true; break; }
    while (blocked(Math.floor(S.x + .5), S.y)) S.y--;
    S.foot = S.y; S.landT = 9;
  }

  const LOST = .85, BACK = 1.25;                                   // seconds: dark at LOST, playable again at BACK
  function step(input) {
    S.events.length = 0; S.modeT += DT; if (sim.world) { input = sim.hands.filter(input); sim.world.pre(input); }      // [world]
    if (S.mode === 'play') { hero.move(input, sim.hands && sim.hands.scale()); touchThings(); S.runTicks++; }
    else if (S.mode === 'lost') {
      S.runTicks++;
      if (S.modeT >= LOST && S.modeT - DT < LOST) { goCheckpoint(S.checkpoint); S.wet = 1; ev('respawn'); }
      if (S.modeT >= BACK) { S.mode = 'play'; S.modeT = 0; S.prevIn = input; }
      LV.lilies.forEach((l, i) => { S.lilies[i].gone = 0; S.lilies[i].load = 0; });
    } else if (S.mode === 'end') {                                // the hero walks on by itself and watches the gate open
      const want = LV.goal.x - 34; hero.move(S.x < want - 1 ? RIGHT : 0, .5); if (S.modeT > 1 && S.face < 0) S.face = 1;
      if (S.modeT >= 8 && S.modeT - DT < 8) ev('results');
    }
    if (sim.world) sim.world.step(); hero.after(); if (sim.world) sim.hands.place(); hits();      // [world]
    S.tick++; S.t = S.tick * DT; return S;
  }
  const NUM = ['x', 'y', 'vx', 'vy', 'kind', 'standing', 'inWater', 'wet', 'foot', 'tick', 't', 'runTicks', 'mode', 'modeT', 'petalCount', 'checkpoint', 'falls', 'zone', 'wind'].concat(hero.KEYS), copy = o => JSON.parse(JSON.stringify(o));
  function save() { const o = {}; for (const k of NUM) o[k] = S[k]; for (const k of ['petals', 'secrets', 'lit', 'litAt']) o[k] = S[k].slice(); o.lilies = S.lilies.map(q => ({ load: q.load, gone: q.gone })); o.blade = Object.assign({}, S.blade); o.targets = targets.map(q => ({ seen: q.seen.slice(), state: copy(q.t.state) })); if (sim.world) { o.world = sim.world.save(); o.hands = copy(S.grab); } return o; }
  function load(o) { for (const k of NUM) S[k] = o[k]; for (const k of ['petals', 'secrets', 'lit', 'litAt']) S[k] = o[k].slice(); S.lilies = o.lilies.map(q => ({ load: q.load, gone: q.gone })); S.blade = Object.assign({}, o.blade); o.targets.forEach((q, i) => { targets[i].seen = q.seen.slice(); Object.assign(targets[i].t.state, copy(q.state)); }); S.events.length = 0; if (sim.world) { sim.world.load(o.world); S.grab = copy(o.hands); } }
  if (LV.world) { sim.world = makeWorld({ S, LV, GRID, sim, ev, ART, addTarget }); sim.hands = makeGrab({ S, LV, sim, world: sim.world, ev }); }      // [world]
  reset();
  return Object.assign(sim, { S, LV, PETALS, GRID, step, reset, save, load, stoneOn, logX, surface, goCheckpoint, blocked, support, addTarget, targets, boxes, ev, END_RESULTS: 8 });
}
/* demo recordings: a letter for the buttons (a = 0 ... z = 25, A = 26 ... F = 31) and for how many steps */
const packDemo = a => { let out = ''; for (let i = 0; i < a.length;) { let j = i; while (j < a.length && a[j] === a[i]) j++; out += String.fromCharCode(a[i] < 26 ? 97 + a[i] : 39 + a[i]) + (j - i); i = j; } return out; };
const unpackDemo = s => { const out = []; s.replace(/([a-zA-F])(\d+)/g, (_, c, n) => { const q = c.charCodeAt(0), v = q > 96 ? q - 97 : q - 39; for (let i = 0; i < +n; i++) out.push(v); return ''; }); return out; };
if (typeof module !== 'undefined') module.exports = { makeSim, unpackDemo, packDemo, DT, LEFT, RIGHT, JUMP, ATTACK, SPECIAL };
