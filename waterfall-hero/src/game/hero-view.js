/* Draws the hero: which sprite for which state, his cape, the swoosh, the flying blade with its wake, sparks, freeze and kick.
   Rules are in hero-sim.js; nothing here changes them. His pictures are made by src/hero_art; their colours are numbers 256 and up. */
/* sprite name = 'hero_' + the state of hero-sim.js (or grab.js), then '_e' when his hand is empty and '_l' when he faces left (lit from the other side) */
/* the drawn swoosh: centre from the feet, outer radius, greatest thickness, from angle to angle (degrees, 0 = forward, 90 = up), colour ramp */
const SWOOSH = { swing1: [5, -21, 37, 15, 158, -40, 's1'], swing2: [4, -21, 38, 14, -58, 112, 's2'], swing3: [7, -21, 45, 22, 190, -30, 's3'], air: [1, -23, 38, 14, 165, -170, 's4'] };
const FREEZE = { swing1: .045, swing2: .045, swing3: .09, air: .05, blade: .03, slam: .03, slamwave: .012 }, KICK = { swing1: 2, swing2: 2, swing3: 4, air: 2, blade: 2, slam: .5, slamwave: .5 };
const SPARKS = { flesh: [226, 229, 24], stone: [10, 11, 12], wood: [30, 31, 32], leaf: [17, 18, 19], water: [88, 91, 95], crystal: [216, 217, 218], metal: [32, 24, 230], cloth: [25, 26, 230], rope: [30, 31, 26], clay: [29, 30, 31] };
/* the cape: a chain of points that hangs from his shoulders, blown by his own speed. HOLD: sixtieths of a second between two drawings */
const CAPE = { N: 7, LINK: 3.1, PULL: 400, DRAG: 11, W0: 3, W1: 5.6, HOLD: 3 };
const INK2 = 256;                                                  // his outline

/* unpacked picture and table of assets/hero.* -> sprites with their own sheet */
function addHero(SPR, img, J) {
  const px = new Uint16Array(img.px.length); for (let i = 0; i < px.length; i++) px[i] = img.px[i] === 255 ? 255 : 256 + img.px[i]; const sheet = { w: img.w, h: img.h, px };
  for (const n in J.sprites) SPR[n] = { ax: 0, ay: 0, frames: J.sprites[n], sheet, ms: 90 };
  return J;
}

function makeHeroView(sim, R, SPR, V, fx, J) {
  const S = sim.S, { px, anim, rr, emit } = fx, clamp = (v, a, b) => v < a ? a : v > b ? b : v, ramp = n => 256 + J.ramps[n], LOOPS = new Set(J.loop);
  const st = { arcs: [], flashes: [], lastStep: -1, cape: null, shown: null, hold: 0, t: 0, covered: 0, share: 0 };
  const off = k => !!sim.world && sim.world.T[k] === false, tossed = x => { if (!off('joltThrow')) kick(x, 0); };      // options on the pause page
  function kick(x, y) { if ((S.blade.at !== 'hand' && off('joltThrow')) || ((S.slam.wt < .45 || S.slam.at === 'dive' || S.slam.at === 'hit') && off('joltSlam'))) return;      // also what the flying blade or the slam breaks
    V.kx = Math.abs(x) > Math.abs(V.kx) ? x : V.kx; V.ky = Math.abs(y) > Math.abs(V.ky) ? y : V.ky; }
  const chips = (x, y, n, dir, c, v) => { for (let i = 0; i < n; i++) px(x + rr(-3, 3), y + rr(-5, 5), dir * rr(v * .2, v) + rr(-30, 30), -rr(10, v * .8), c[Math.floor(rr(0, c.length))], rr(.25, .55), 520, { over: 1 }); };
  const held = () => S.blade.at === 'hand';
  /* sprite and frame for this moment */
  function look() {
    let n = 'hero_' + S.state, i = S.frame; const arc = S.act === S.state && st.arcs.find(a => a.m === S.act); if (arc) i = frameAt(POSES[S.act], Math.max(S.actT, MOVES[arc.m].wind + arc.t));      // the sword is always where its swoosh is
    if (!SPR[n]) n = 'hero_idle'; if (!held() && SPR[n + '_e']) { const k = S.state + '_e', ms = J.ms[k]; n += '_e'; if (ms.length !== POSES[S.state].hand.length) i = frameAt({ ms, loop: LOOPS.has(k) }, S.stateT); }
    return [S.face < 0 ? n + '_l' : n, i];
  }

  function onEvent(e) {
    if (e.type === 'swing') st.arcs.push({ m: e.move, f: e.dir, t: 0 });
    if (e.type === 'throw') { for (let i = 0; i < 9; i++) px(e.x - e.dir * rr(4, 20), e.y + rr(-3, 3), e.dir * rr(40, 260), rr(-16, 16), ramp('s1') + (i & 1), rr(.1, .24), 0, { over: 1 }); tossed(-e.dir * 2); }
    if (e.type === 'bladeout' || e.type === 'bladein') { const right = (e.type === 'bladeout') === (e.dir > 0); st.flashes.push({ right, y: e.y, t: 0 }); if (e.type === 'bladein') tossed(e.dir); }
    if (e.type === 'catch') { st.flashes.push({ x: e.x - e.dir * BLADE.GRIP, y: e.y, t: 0 }); for (let i = 0; i < 9; i++) px(e.x, e.y, e.dir * rr(30, 190), rr(-60, 40), i & 1 ? ramp('s3') + 1 : ramp('s1') + 1, rr(.15, .32), 200, { over: 1 }); tossed(e.dir * 2); }
    if (e.type === 'hit') {
      const c = SPARKS[e.material] || SPARKS.flesh; V.stop = Math.max(V.stop, FREEZE[e.move] || .04); for (const a of st.arcs) if (a.m === e.move) a.t = Math.max(a.t, MOVES[a.m].hit * .45); if (!(off('joltThrow') && e.move === 'blade') && !(off('joltSlam') && /^slam/.test(e.move))) kick(e.dir * (KICK[e.move] || 2), e.move === 'swing3' && !off('jolt') ? 2 : 0);
      if (e.move !== 'slamwave') V.parts.push({ k: 'star', x: e.x, y: e.y, r: 5 + e.power * 2, t: 0, life: .09, over: 1 }); chips(e.x, e.y, 5 + e.power * 3, e.dir, c, 90 + e.power * 35);
    }
    if (e.type === 'break') { const c = SPARKS[e.material] || SPARKS.stone; for (let i = 0; i < 16; i++) V.parts.push({ k: 'chunk', x: e.x + rr(-5, 5), y: e.y + rr(-7, 4), vx: (e.dir || 0) * rr(10, 120) + rr(-50, 50), vy: -rr(40, 170), g: 560, c: c[i % 3], s: i % 3 ? 2 : 3, t: 0, life: rr(.5, .9), over: 1 }); }
    if (e.type === 'land' && e.v > 250 && e.surface !== 'water' && !e.slam) {   // dust grows with the speed of the fall; the picture does not shake, only the slam does that
      const k = clamp((e.v - 250) / 300, 0, 1), c = e.surface === 'crystal' ? [216, 217] : e.surface === 'wood' ? [30, 31] : [17, 18, 10];
      for (let i = 0; i < 4 + k * 12; i++) { const d = i & 1 ? 1 : -1; px(S.x + d * rr(4, 9), S.y - 1, d * rr(30, 60 + 110 * k), -rr(8, 30 + 60 * k), c[i % c.length], rr(.2, .45), 380); } anim('dust', S.x - 7, S.y + 1); anim('dust', S.x + 7, S.y + 1); if (e.v > 480) { anim('dust', S.x - 16, S.y + 1, { t: -.05 }); anim('dust', S.x + 16, S.y + 1, { t: -.05 }); }
    }
    if (e.type === 'respawn') st.cape = null;
  }
  function tick() {
    st.t += DT; st.covered = clamp(st.covered + (st.share > .3 ? DT : -DT * 2), 0, .5); for (let i = st.arcs.length - 1; i >= 0; i--) { st.arcs[i].t += DT; if (st.arcs[i].t > MOVES[st.arcs[i].m].hit + .11) st.arcs.splice(i, 1); }
    for (let i = st.flashes.length - 1; i >= 0; i--) if ((st.flashes[i].t += DT) > .13) st.flashes.splice(i, 1);
    if (S.act === 'swing3' && S.actT >= .165 && S.actT - DT < .165 && S.ground) { const x = S.x + S.face * 38; anim('dust', x, S.y + 1); chips(x, S.y - 2, 8, S.face, sim.surface() === 'wood' ? SPARKS.wood : [17, 18, 10, 11], 90); if (!off('jolt')) kick(0, 2); emit('thump', { surface: sim.surface() }); }
    if (POSES[S.state].px) { const f = S.frame; if ((f === 1 || f === 5) && f !== st.lastStep) { emit('step', { surface: sim.surface(), n: S.standing, a: f - 1 }); if (sim.surface() === 'water') anim('splash_small', S.x + S.face * 5, S.y - 3, { over: 1 }); } st.lastStep = f; }
    capeStep();
  }

  /* ---- the cape ---- */
  function root() { const [n, i] = look(), s = SPR[n].frames, f = s[Math.min(s.length - 1, i)]; return [Math.floor(S.x + .5) + S.face * Math.round(f[8] * .6 + f[6] * .4 - .5), Math.round(S.y) + f[7]]; }
  function capeStep() {
    const [rx, ry] = root(), f = S.face, N = CAPE.N; let c = st.cape; if (!c || Math.hypot(c[0].x - rx, c[0].y - ry) > 60) { c = st.cape = Array.from({ length: N }, (_, i) => ({ x: rx - f * i * .5, y: ry + i * CAPE.LINK, ox: rx - f * i * .5, oy: ry + i * CAPE.LINK })); st.hold = 0; }
    const keep = 1 - CAPE.DRAG * DT, sp = Math.hypot(S.vx, S.ground ? 0 : S.vy); c[0].x = rx; c[0].y = ry;
    for (let i = 1; i < N; i++) {
      const p = c[i], vx = (p.x - p.ox) * keep, vy = (p.y - p.oy) * keep; p.ox = p.x; p.oy = p.y; const u = i / (N - 1), wave = Math.sin(st.t * (sp > 40 ? 15 : 2.1) - i * .95);
      p.x += vx + (-f * (105 + 45 * Math.sin(st.t * .9)) + wave * (sp > 40 && S.ground === false ? 150 : 26) * u) * DT * DT; p.y += vy + (CAPE.PULL + (sp > 40 ? wave * 330 * u : 0)) * DT * DT;
    }
    for (let k = 0; k < 5; k++) for (let i = 1; i < N; i++) { const a = c[i - 1], b = c[i], dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1, q = (d - CAPE.LINK) / d; if (i === 1) { b.x -= dx * q; b.y -= dy * q; } else { a.x += dx * q * .5; a.y += dy * q * .5; b.x -= dx * q * .5; b.y -= dy * q * .5; } }
    for (let i = 1; i < N; i++) { const p = c[i], front = (p.x - rx) * f - 1; if (front > 0) p.x -= f * front * .25; if (S.ground && p.y > S.y - 2) p.y = S.y - 2; if (S.vy < 150 && p.y < ry - 1) p.y += (ry - 1 - p.y) * .16; }
    if (--st.hold <= 0) { st.hold = CAPE.HOLD * 2; st.shown = weave(c, f); }
  }
  /* the cloth between the points, drawn once per hold into a small picture whose middle is the first point */
  const CW = 56, buf = new Uint16Array(CW * CW);
  function weave(c, f) {
    const B = ramp('blu'), gold = ramp('gold') + 1, N = CAPE.N, out = new Uint16Array(CW * CW).fill(255), H = CW >> 1, q = c.map(p => [p.x - c[0].x, p.y - c[0].y]);
    for (let y = -H + 1; y < H - 1; y++) for (let x = -H + 1; x < H - 1; x++) {
      let best = 1e9, s = 0, side = 0, over = 0; for (let i = 0; i < N - 1; i++) { const [ax, ay] = q[i], dx = q[i + 1][0] - ax, dy = q[i + 1][1] - ay, L = dx * dx + dy * dy || 1, t = ((x - ax) * dx + (y - ay) * dy) / L, u = clamp(t, 0, 1), ex = x - ax - dx * u, ey = y - ay - dy * u, d = ex * ex + ey * ey; if (d < best) { best = d; s = (i + u) / (N - 1); side = (dx * (y - ay) - dy * (x - ax)) > 0 ? 1 : -1; over = i === N - 2 && t > 1 ? (t - 1) * Math.sqrt(L) : 0; } }
      if (over > .6) continue; const d = Math.sqrt(best), w = CAPE.W0 + (CAPE.W1 - CAPE.W0) * Math.min(1, s * 1.35); if (d > w) continue;
      const a = side * d / w, end = 1 - .13 * (1 - Math.abs(a)) * (1 - Math.abs(a)); if (s > end) continue; const fold = Math.sin(a * 4.4 + s * 3.2 - st.t * 3), lit = a;      // a: -1 the front edge .. 1 the back edge of a hanging cape; the hem runs out in two points
      let k = fold > .35 ? 2 : fold > -.55 ? 1 : 0; if (lit > .62) k = Math.min(3, k + 1); if (lit < -.7) k = Math.max(0, k - 1);
      out[(y + H) * CW + x + H] = s > end - .075 ? (k > 1 ? gold + 1 : gold) : B + k;
    }
    const o = out.slice(); for (let i = CW; i < o.length - CW; i++) if (o[i] === 255 && (o[i - 1] !== 255 || o[i + 1] !== 255 || o[i - CW] !== 255 || o[i + CW] !== 255)) out[i] = INK2; return out;
  }
  function cape(x, y, cut) {
    const c = st.shown, H = CW >> 1, fb = R.fb; if (!c) return; const x0 = Math.round(x) - H, y0 = Math.round(y) - H;
    for (let j = Math.max(0, -y0); j < CW && y0 + j < Math.min(R.vh, cut === undefined ? 1e9 : cut); j++) for (let i = Math.max(0, -x0); i < CW && x0 + i < R.vw; i++) { const v = c[j * CW + i]; if (v !== 255) fb[(y0 + j) * R.vw + x0 + i] = v; }
  }

  /* ---- the crescent of a cut: fat in front, thin behind, in clean bands ---- */
  function crescent(cx, cy, r1, fat, a0, a1, head, tail, f, C) {
    const span = a1 - a0, x0 = Math.max(0, Math.floor(cx - r1)), x1 = Math.min(R.vw - 1, Math.ceil(cx + r1)), y0 = Math.max(0, Math.floor(cy - r1)), y1 = Math.min(R.vh - 1, Math.ceil(cy + r1)), fb = R.fb, turn = Math.abs(360 / span);
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      const dx = (x - cx) * f, dy = cy - y, d2 = dx * dx + dy * dy; if (d2 > r1 * r1 || d2 < (r1 - fat) * (r1 - fat)) continue;
      const a = Math.atan2(dy, dx) * 57.29578; let u = ((a - a0) / span) % turn; if (u < 0) u += turn; if (u > head || u < tail) continue;
      const q = (u - tail) / Math.max(.05, head - tail), d = r1 - Math.sqrt(d2), nose = Math.min(1, (1 - q) / .09), thick = fat * Math.pow(q, .75) * Math.sqrt(nose) * (1 - .6 * tail); if (d > thick) continue;
      const k = d / Math.max(1, thick); if (k > .55 && q < .5 && Math.floor(r1 - d) % 3 === 0) continue;      // the old end frays into streaks
      fb[y * R.vw + x] = d < 1.3 && q > .2 ? C : k < .34 ? (q > .45 ? C : C + 1) : k < .62 ? C + 1 : k < .84 ? C + 2 : C + 3;
    }
  }
  function swooshes(camx, camy) {
    for (const a of st.arcs) { const [cx, cy, r1, fat, a0, a1, c] = SWOOSH[a.m], m = MOVES[a.m], u = clamp(a.t / m.hit, 0, 1), C = ramp(c), x = Math.floor(S.x + .5) - camx + a.f * cx, y = Math.round(S.y) - camy + cy, head = 1 - (1 - u) * (1 - u), tail = clamp((a.t - m.hit * .5) / (m.hit * .5 + .11), 0, 1); crescent(x, y, r1, fat, a0, a1, head, tail, a.f, C); }
    for (const q of st.flashes) flash(q, camx, camy);
  }

  /* ---- the flying blade: level, point first, with a sharp line and a fine wake ---- */
  function hline(x0, x1, y, c, gaps) { if (y < 0 || y >= R.vh) return; if (x0 > x1) [x0, x1] = [x1, x0]; for (let x = Math.max(0, x0); x <= Math.min(R.vw - 1, x1); x++) if (!gaps || B8[((y * 3) & 7) * 8 + (((x + gaps) >> 2) & 7)] < .62) R.fb[y * R.vw + x] = c; }
  function blade(camx, camy) {
    const b = S.blade; if (b.at === 'hand' || b.at === 'away') return; const x = Math.round(b.x - camx), y = Math.round(b.y - camy), f = b.dir, C = ramp('s1'), age = b.at === 'home' ? 1 : b.t, len = Math.min(b.v * .2, b.at === 'out' ? Math.max(0, age * b.v) : 200), roll = Math.floor(st.t * 60) * 7, t = x - f * 16;
    const line = (dy, from, to, c, g) => to > from && hline(t - f * Math.round(from), t - f * Math.round(to), y + dy, c, g);
    line(-4, 2, len * .45, C + 2, roll); line(4, 6, len * .6, C + 3, roll + 9); line(-2, 0, len * .5, C + 2, roll + 3); line(2, 0, len * .62, C + 2, roll + 17); line(-1, 0, len * .55, C + 1); line(1, 0, len * .4, C + 2); line(0, 0, len * .8, C); line(0, len * .8, len, C + 1, roll + 5);
    R.put('hero_blade', x, y, 0, f < 0); const tip = x + f * 17;      // and the air parting at the point
    for (const s of [-1, 1]) { R.dot(tip + f, y + s, C + 1); R.dot(tip - f, y + s * 2, C + 1); R.dot(tip - f * 3, y + s * 3, C + 1); R.dot(tip - f * 4, y + s * 3, C + 2); R.dot(tip - f * 6, y + s * 4, C + 2); R.dot(tip - f * 7, y + s * 4, C + 2); } R.dot(tip, y, C); R.dot(tip + f, y, C); R.dot(tip + f * 2, y, C);
  }
  /* light where the blade cuts through the edge of the picture, and a smaller star where he takes it */
  function flash(q, camx, camy) {
    const C = ramp('s1'), edge = q.x === undefined, x = edge ? (q.right ? R.vw - 1 : 0) : Math.round(q.x - camx), y = Math.round(q.y - camy), u = q.t / .13, big = (edge ? 1 : .55) * (1 - u * u), n = Math.round(20 * big), m = Math.round((edge ? 34 : 15) * big);
    for (let i = 0; i <= n; i++) for (let w = -Math.floor((1 - i / (n + 1)) * 3 * big); w <= (1 - i / (n + 1)) * 3 * big; w++) for (const s of [-1, 1]) R.dot(x + w, y + s * i, i < n * .5 ? C : Math.abs(w) ? C + 2 : C + 1);
    for (let i = 0; i <= m; i++) { const h = Math.floor((1 - i / (m + 1)) * (edge ? 4 : 2) * big); for (let w = -h; w <= h; w++) for (const s of [-1, 1]) R.dot(x + s * i, y + w, i < m * .45 && Math.abs(w) < h ? C : Math.abs(w) === h && h ? C + 2 : C + 1); }
    for (let i = 2; i < n * .7; i++) for (const a of [-1, 1]) for (const s of [-1, 1]) R.dot(x + a * i, y + s * i, i < n * .35 ? C + 1 : C + 2);
  }

  function draw(camx, camy, cut) {
    const x = Math.floor(S.x + .5) - camx, y = Math.round(S.y) - camy, [n, i] = look(), [rx, ry] = root(); cape(rx - camx, ry - camy, cut); R.put(n, x, y, i, S.face < 0, cut === undefined ? null : { cut });
  }
  /* the foreground never hides him for long: falling water parts round him at once, leaves and stones thin out after a moment.
     before() remembers his pixels, after() puts them back where something was painted over them */
  let mask = null, mx0 = 0, my0 = 0, mw = 0, mh = 0;
  function before(camx, camy) {
    const x = Math.floor(S.x + .5) - camx, y = Math.round(S.y) - camy, fb = R.fb; mx0 = clamp(x - 50, 0, R.vw); my0 = clamp(y - 62, 0, R.vh); mw = clamp(x + 50, 0, R.vw) - mx0; mh = clamp(y + 2, 0, R.vh) - my0;
    if (!mask || mask.length < 100 * 64) mask = new Uint16Array(100 * 64); for (let j = 0; j < mh; j++) for (let i = 0; i < mw; i++) mask[j * 100 + i] = fb[(my0 + j) * R.vw + mx0 + i];
  }
  function after() {
    const fb = R.fb; let all = 0, hid = 0, show = clamp((st.covered - .2) / .25, 0, .8);
    for (let j = 0; j < mh; j++) for (let i = 0; i < mw; i++) { const v = mask[j * 100 + i]; if (v < 256/*[two]*/ || sim.LV.two && v > 319/*[/two]*/) continue; all++; const q = (my0 + j) * R.vw + mx0 + i, w = fb[q]; if (w === v) continue; hid++; const wx = mx0 + i + V.camx, wy = my0 + j + V.camy, water = w >= 40 && w < 208; if (water ? (wx * 7 + (Math.floor((wy - st.t * 150) / 9) * 5)) % 11 : B8[(wy & 7) * 8 + (wx & 7)] < show) fb[q] = v; }
    st.share = all ? hid / all : 0;
  }
  /* what the ear needs: where the blade is, and how near; f: 0 on the way out .. 1 close to his hand again */
  function hum() { const b = S.blade; if (b.at === 'hand' || b.at === 'away' || !V.started) return { v: 0, pan: 0, f: 0 }; const mid = V.camx + R.vw / 2, d = (b.x - mid) / (R.vw / 2), near = clamp(1 - Math.abs(b.x - S.x) / (R.vw * .6), 0, 1); return { v: clamp(1.25 - Math.abs(d) * .5, .25, 1), pan: clamp(d, -1, 1) * .9, f: b.at === 'out' ? 0 : near }; }
  function reset() { st.arcs.length = st.flashes.length = 0; st.cape = st.shown = null; V.stop = V.kx = V.ky = 0; }
  return { onEvent, tick, draw, blade, swooshes, hum, reset, kick, before, after, st };
}
if (typeof module !== 'undefined') module.exports = { makeHeroView, addHero };
