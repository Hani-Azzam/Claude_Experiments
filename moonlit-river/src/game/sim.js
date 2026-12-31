/* The rules of the level: deterministic, 120 steps a second, no drawing and no sound in here.
   Input is a bit mask per step: 1 = left, 2 = right, 4 = jump.  What happens is reported in S.events. */
const DT = 1 / 120, LEFT = 1, RIGHT = 2, JUMP = 4;

function makeSim(LV, GRID) {
  const W = LV.w, H = LV.h, P = LV.physics, HALF = P.body_w / 2, BH = P.body_h;
  const V0 = Math.sqrt(2 * P.g_up * P.jump_height);
  const cosr = a => Math.round(Math.cos(a) * 1e7) / 1e7;          // rounded, so every browser gets the same number
  const logX = (L, t) => L.xa + (L.xb - L.xa) * (.5 - .5 * cosr(2 * Math.PI * (t / L.period + L.phase)));
  const deep = LV.water.filter(w => w.kind === 'deep'), shallow = LV.water.filter(w => w.kind === 'shallow');
  const secretOf = p => LV.secrets.findIndex(s => p.x >= s.x0 && p.x <= s.x1 && !(p.x === 76) && (s.x0 < 3000 || p.y < 80));
  const PETALS = LV.petals.map(p => ({ x: p.x, y: p.y, secret: secretOf(p) }));
  const S = {};

  function reset() {
    Object.assign(S, {
      tick: 0, t: 0, runTicks: 0, mode: 'play', modeT: 0,
      x: LV.spawn.x, y: LV.spawn.y, vx: 0, vy: 0, face: 1, ground: true, kind: 1, standing: -1,
      coyote: 0, buffer: 0, jumping: false, cut: false, prevIn: 0, airT: 0, landV: 0, landT: 9, turnT: 9, jumpT: 9, stillT: 0, moveT: 0,
      wind: null, inWater: false, wet: 0, foot: LV.spawn.y,
      petals: PETALS.map(() => 0), petalCount: 0, secrets: LV.secrets.map(() => 0),
      lit: LV.lanterns.map(l => l.lit ? 1 : 0), litAt: LV.lanterns.map(l => l.lit ? -99 : 1e9), checkpoint: 0,
      lilies: LV.lilies.map(() => ({ load: 0, gone: 0 })), falls: 0, jumps: 0, zone: 1, events: []
    });
    return S;
  }
  const ev = (type, o) => S.events.push(Object.assign({ type, t: S.t, x: S.x, y: S.y }, o));

  function blocked(xi, y1) {                                      // is any body pixel inside rock?
    const x0 = xi - HALF, x1 = xi + HALF, y0 = Math.max(0, y1 - BH);
    if (x0 < 2 || x1 > W - 1) return true;
    for (let y = y0; y < Math.min(H, y1); y++) for (let x = x0, r = y * W; x < x1; x++) if (GRID[r + x] === 1) return true;
    return false;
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
    sup[0] = best; sup[1] = k; sup[2] = n; return k;
  }
  const surface = () => {
    if (S.inWater) return 'water';
    if (S.kind === 3) return 'crystal';
    if (S.kind === 4) return 'leaf';
    if (S.kind === 5) return 'wood';
    if (S.kind === 2) { const o = LV.oneway.find(o => S.x >= o.x - HALF && S.x <= o.x + o.y.length + HALF && Math.abs(o.y[Math.max(0, Math.min(o.y.length - 1, Math.round(S.x) - o.x))] - S.y) < 5); return o && /deck|bridge|hollow|nook|bough|branch/.test(o.kind) ? 'wood' : 'moss'; }
    return S.x > 2386 && S.x < 3150 ? 'moss' : S.x > 1640 && S.x < 2300 ? 'stone' : 'moss';
  };

  function land(v) {
    S.ground = true; S.vy = 0; S.landV = v; S.landT = 0; S.jumping = false; S.foot = S.y;
    ev('land', { v, surface: surface(), kind: S.kind, n: S.standing });
  }
  function move(input, scale) {
    const left = input & LEFT, right = input & RIGHT, dir = right && !left ? 1 : left && !right ? -1 : 0;
    const press = (input & JUMP) && !(S.prevIn & JUMP), hold = input & JUMP;
    S.buffer = press ? P.buffer : Math.max(0, S.buffer - DT);
    S.coyote = S.ground ? P.coyote : Math.max(0, S.coyote - DT);
    if (dir && dir !== S.face) { if (S.ground && Math.abs(S.vx) > 40) { S.turnT = 0; ev('turn', { surface: surface() }); } S.face = dir; }

    // run
    const goal = dir * P.run * (scale || 1), acc = S.ground ? (dir ? P.run_accel : P.stop) : P.air_accel;
    S.vx = S.vx < goal ? Math.min(goal, S.vx + acc * DT) : Math.max(goal, S.vx - acc * DT);

    // jump
    if (S.buffer > 0 && (S.ground || S.coyote > 0)) {
      S.buffer = 0; S.coyote = 0; const sf = surface();
      S.ground = false; S.vy = -V0; S.jumping = true; S.cut = false; S.jumpT = 0; S.airT = 0; S.jumps++; ev('jump', { surface: sf });
    }

    // air that lifts or water that presses
    let air = 0, lift = 0, wind = null;
    for (const w of LV.wind) if (S.x + HALF > w.x0 && S.x - HALF < w.x1 && S.y > w.y0 && S.y - BH < w.y1) { air = w.ay; lift = w.vmax || 0; wind = w; }
    if (wind !== S.wind) { if (wind) ev(wind.kind === 'fall' ? 'underfall' : 'updraft'); S.wind = wind; }
    if (wind && wind.kind === 'fall') S.wet = 1;

    if (S.ground && S.kind === 5) { const L = LV.logs[S.standing]; S.x += logX(L, S.t + DT) - logX(L, S.t); }

    // sideways
    const nx = S.x + S.vx * DT, xi = Math.floor(nx + .5), yi = Math.floor(S.y);
    if (blocked(xi, yi)) {
      let ok = false; const up = S.ground ? P.step_up : S.vy >= 0 ? 3 : 0;
      for (let s = 1; s <= up; s++) if (!blocked(xi, yi - s)) { S.y = yi - s; ok = true; break; }
      if (ok) S.x = nx; else S.vx = 0;
    } else S.x = nx;

    // up and down
    if (S.ground) {
      if (support(S.x, S.y - .01, S.y + P.snap_down, S.t + DT)) { S.y = sup[0]; S.kind = sup[1]; S.standing = sup[2]; S.foot = S.y; }
      else { S.ground = false; S.vy = 0; S.airT = 0; }
    }
    if (!S.ground) {
      S.airT += DT;
      if (S.jumping && !S.cut && !hold && S.vy < 0) { S.vy *= P.jump_cut; S.cut = true; }
      const g = (S.vy < 0 ? P.g_up : P.g_down) + air; let ny = S.y + S.vy * DT + .5 * g * DT * DT;
      S.vy = Math.min(P.fall_max, S.vy + g * DT);
      if (air < 0 && S.vy < -lift) S.vy = S.vy < -lift - 1 ? Math.min(-lift, S.vy + 2 * P.g_up * DT) : -lift;
      if (ny < S.y) {
        const x2 = Math.floor(S.x + .5), y2 = Math.floor(ny);
        if (y2 - BH < 0 || blocked(x2, y2)) {
          let slid = 0; for (const d of [1, -1, 2, -2, 3, -3]) if (y2 - BH >= 0 && !blocked(x2 + d, y2)) { slid = d; break; }   // slip round a corner
          if (slid) { S.x += slid; S.y = ny; } else { if (S.vy < -60) ev('bump'); S.vy = 0; }
        } else S.y = ny;
      } else if (support(S.x, S.y, ny, S.t + DT)) { const v = S.vy; S.y = sup[0]; S.kind = sup[1]; S.standing = sup[2]; land(v); }
      else S.y = ny;
    }
    S.stillT = S.ground && !dir && Math.abs(S.vx) < 1 ? S.stillT + DT : 0;
    S.moveT = S.ground && Math.abs(S.vx) > 20 ? S.moveT + DT : 0;
    S.prevIn = input;
  }

  function touchThings() {
    // water
    let inW = false;
    for (const w of shallow) if (S.x > w.x0 && S.x < w.x1 && S.y > w.y + 1) inW = true;
    if (inW !== S.inWater) { S.inWater = inW; if (inW) { S.wet = 1; ev('splash', { big: false }); } }
    for (const w of deep) if (S.x > w.x0 && S.x < w.x1 && S.y > w.y + 4) return drown(w.y);
    if (S.y > H - 2) return drown(H - 14);
    // petals
    for (let i = 0; i < PETALS.length; i++) if (!S.petals[i]) {
      const p = PETALS[i];
      if (Math.abs(p.x - S.x) < 9 && Math.abs(p.y - (S.y - 6.5)) < 11) {
        S.petals[i] = 1; S.petalCount++; ev('petal', { i, x: p.x, y: p.y, n: S.petalCount });
        if (p.secret >= 0 && !S.secrets[p.secret]) { S.secrets[p.secret] = 1; ev('secret', { i: p.secret, x: p.x, y: p.y }); }
      }
    }
    // lanterns
    for (let i = 0; i < LV.lanterns.length; i++) {
      const l = LV.lanterns[i];
      if (Math.abs(l.x - S.x) < 12 && S.y > l.y - 34 && S.y < l.y + 6) {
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
  const BESIDE = 22;                                               // the fox comes back beside the lantern, not in front of it
  function goCheckpoint(i) {
    const l = LV.lanterns[i]; S.checkpoint = i; S.x = l.x + BESIDE; S.vx = S.vy = 0; S.face = 1; S.ground = false; S.jumping = false; S.buffer = S.coyote = 0; S.wind = null; S.inWater = false; S.stillT = 0;
    S.y = l.y; for (let y = l.y - 6; y < l.y + 8; y++) if (support(S.x, y, y, S.t)) { S.y = y; S.kind = sup[1]; S.ground = true; break; }
    while (blocked(Math.floor(S.x + .5), S.y)) S.y--;
    S.foot = S.y; S.landT = 9;
  }

  const LOST = .85, BACK = 1.25;                                   // seconds: dark at LOST, playable again at BACK
  function step(input) {
    S.events.length = 0; S.modeT += DT; S.landT += DT; S.turnT += DT; S.jumpT += DT;
    if (S.mode === 'play') { move(input); touchThings(); S.runTicks++; }
    else if (S.mode === 'lost') {
      S.runTicks++;
      if (S.modeT >= LOST && S.modeT - DT < LOST) { goCheckpoint(S.checkpoint); S.wet = 1; ev('respawn'); }
      if (S.modeT >= BACK) { S.mode = 'play'; S.modeT = 0; S.prevIn = input; }
      LV.lilies.forEach((l, i) => { S.lilies[i].gone = 0; S.lilies[i].load = 0; });
    } else if (S.mode === 'end') {                                // the fox walks on by itself and watches the gate open
      const want = LV.goal.x - 34; move(S.x < want - 1 ? RIGHT : 0, .55); if (S.modeT > 1 && S.face < 0) S.face = 1;
      if (S.modeT >= 8 && S.modeT - DT < 8) ev('results');
    }
    S.tick++; S.t = S.tick * DT; return S;
  }
  const NUM = ['x', 'y', 'vx', 'vy', 'face', 'ground', 'kind', 'standing', 'coyote', 'buffer', 'jumping', 'cut', 'prevIn', 'airT', 'landV', 'landT', 'turnT', 'jumpT', 'stillT', 'moveT', 'inWater', 'wet', 'foot', 'tick', 't', 'runTicks', 'mode', 'modeT', 'petalCount', 'checkpoint', 'falls', 'jumps', 'zone', 'wind'];
  function save() { const o = {}; for (const k of NUM) o[k] = S[k]; for (const k of ['petals', 'secrets', 'lit', 'litAt']) o[k] = S[k].slice(); o.lilies = S.lilies.map(q => ({ load: q.load, gone: q.gone })); return o; }
  function load(o) { for (const k of NUM) S[k] = o[k]; for (const k of ['petals', 'secrets', 'lit', 'litAt']) S[k] = o[k].slice(); S.lilies = o.lilies.map(q => ({ load: q.load, gone: q.gone })); S.events.length = 0; }
  reset();
  return { S, LV, PETALS, GRID, step, reset, save, load, stoneOn, logX, surface, goCheckpoint, blocked, support, END_RESULTS: 8 };
}
/* demo recordings: "R12.J3..." = buttons for so many steps */
const unpackDemo = s => { const out = []; s.replace(/([a-h])(\d+)/g, (_, c, n) => { const v = c.charCodeAt(0) - 97; for (let i = 0; i < +n; i++) out.push(v); return ''; }); return out; };
if (typeof module !== 'undefined') module.exports = { makeSim, unpackDemo, DT, LEFT, RIGHT, JUMP };
