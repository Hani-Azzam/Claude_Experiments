/* Draws the monsters: skeletons, arrows, loose bones, the hero's flash when he is hurt, his health while it is not full.
   Rules are in monsters.js; nothing here changes them. Pictures: assets/monsters.* (colours 320 and up). Every name that is missing there is drawn as plain sticks. */
const MON0 = 320, HEART = 380;                                      // first colour; the last four are for the heart
const HEARTS = [[74, 16, 34], [176, 38, 56], [238, 84, 84], [255, 214, 196]], HEART_ART = ['.##...##.', '#32#.#22#', '#3222221#', '#2222221#', '.#22211#.', '..#211#..', '...#1#...', '....#....'];
/* feel: seconds the world holds its breath when a skeleton breaks, and how long it runs at half speed when several go at once (by how many) */
const BONE_STOP = { swing1: .06, swing2: .06, swing3: .1, air: .06, blade: .045, arrow: .05, slam: .1, slamwave: .06 }, HIT_STOP = { swing3: .09, slam: .09, blade: .05, jolt: .03 }, WHITE_HIT = .012, SHAKE_T = .2, GROUP_SLOW = [0, 0, .1, .2, .26], WHITE_T = .02;
const PLAIN = { colours: [[16, 14, 34], [92, 98, 128], [158, 166, 184], [226, 228, 214], [120, 138, 170], [206, 222, 240], [110, 74, 48], [214, 180, 120]], ramps: { bone: 1, iron: 4, wood: 6 } };

/* unpacked picture and table of assets/monsters.* -> sprites with their own sheet; both may be missing */
function addMonsterArt(SPR, img, J) {
  if (!img || !J) return null; const px = new Uint16Array(img.px.length); for (let i = 0; i < px.length; i++) px[i] = img.px[i] === 255 ? 255 : MON0 + img.px[i]; const sheet = { w: img.w, h: img.h, px };
  for (const n in J.sprites) SPR[n] = { ax: 0, ay: 0, frames: J.sprites[n], sheet, ms: 90 };
  // the heap lies in the shade: the same pictures one and two steps darker on their own ramps, names + '~1', '~2'
  const order = Object.values(J.ramps).concat(J.colours.length).sort((a, b) => a - b), low = i => { let a = 0; for (const q of order) if (q <= i) a = q; return a; };
  for (const k of [1, 2]) { const d = { w: img.w, h: img.h, px: px.map(v => v < MON0 || v === MON0 ? v : MON0 + Math.max(low(v - MON0), v - MON0 - k)) }; for (const n in J.sprites) if (/_(pile|stir|rise)(_l)?$/.test(n)) SPR[n + '~' + k] = { ax: 0, ay: 0, frames: J.sprites[n], sheet: d, ms: 90 }; }
  // [one] black from the fire: the same pictures, bones on the iron's dark ramp, names + '~c'
  const B = J.ramps.bone, I = MON0 + J.ramps.iron, c = { w: img.w, h: img.h, px: px.map(v => { const i = v - MON0; return v < MON0 || i < B || i > B + 11 ? v : [MON0, MON0, I, I, I + 1, I + 2][(i - B) % 6]; }) }; for (const n in J.sprites) SPR[n + '~c'] = { ax: 0, ay: 0, frames: J.sprites[n], sheet: c, ms: 90 };
  return J;
}

function makeMonstersView(sim, R, SPR, V, fx, ART) {
  const S = sim.S, M = sim.monsters, { px, anim, rr, hero, snap, emit } = fx, J = ART || PLAIN, own = ART && ART.ramps.bone !== undefined ? ART.ramps.bone : 1, BONE = MON0 + own, wood = MON0 + (J.ramps.wood || 1);
  J.colours.forEach(([r, g, b], i) => { R.pal32[MON0 + i] = (0xff000000 | b << 16 | g << 8 | r) >>> 0; }); HEARTS.forEach(([r, g, b], i) => { R.pal32[HEART + i] = (0xff000000 | b << 16 | g << 8 | r) >>> 0; });
  if (!ART) PLAIN.colours.forEach((c, i) => { R.pal32[MON0 + i] = (0xff000000 | c[2] << 16 | c[1] << 8 | c[0]) >>> 0; });
  if (typeof SPARKS !== 'undefined') SPARKS.bone = [BONE + 1, BONE + 2, BONE + 3];
  const fore = new Set(), st = { hud: 0, up: 0, pop: 9, flash: 0, slow: 0, chips: [], glints: [] }, near = (x, m = 50) => x > V.camx - m && x < V.camx + R.vw + m, MOSS = [214, 30, 10, 18, 11], ROCK = [10, 214, 9, 11], PLANK = [30, 31, 214, 29];
  const puff = (x, y, n, c, v, g = 420) => { for (let i = 0; i < n; i++) px(x + rr(-5, 5), y - rr(0, 3), rr(-v, v), -rr(v * .3, v), c[i % c.length], rr(.2, .5), g); };
  const dust = (x, y, o) => anim(SPR.skel_dust ? 'skel_dust' : 'dust', x, y, o), solid = (x, y) => sim.GRID[(y | 0) * sim.LV.w + (x | 0)], LV = sim.LV, things = LV.one ? sim.world : null, earth = s => { if (things) { const q = things.floor(s.x, Math.round(s.y) - 2, Math.round(s.y) + 3); if (q) return q.kind === 7 || things.P.b[q.n].mat === 'wood' ? PLANK : ROCK; } return solid(s.x, s.y + 1) === 2 ? PLANK : (LV.stone ? LV.stone.some(q => s.x > q[0] && s.x < q[1]) : s.x > 1540 && s.x < 2300) ? ROCK : MOSS; }, hash = (a, b) => { const q = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return q - Math.floor(q); };
  /* clods of earth: thrown up and out, two pixels wide at first */
  const clods = (s, n, v) => { const c = earth(s); for (let i = 0; i < n; i++) V.parts.push({ k: 'chunk', x: s.x + rr(-12, 12), y: s.y - rr(0, 4), vx: rr(-v, v) * .8, vy: -rr(v * .5, v * 1.7), g: 520, c: c[i % c.length], s: i % 3 ? 1 : 2, t: 0, life: rr(.3, .6) }); };
  const splinters = (e, n) => { if (ART && SPR.skel_chip) for (let i = 0; i < n; i++) st.chips.push({ x: e.x + rr(-5, 5), y: e.y + rr(-9, 9), vx: (e.dir || 0) * rr(20, 90 + 45 * e.power) + rr(-70, 70), vy: -rr(50, 220), k: Math.floor(rr(0, 4)), a: rr(0, 4), va: rr(-26, 26), t: 0, life: rr(.5, 1) }); };
  const star = (x, y, r, life) => V.parts.push({ k: 'star', x, y, r, t: 0, life, over: 1 });

  function onEvent(e) {
    if (e.type === 'herohurt') { st.flash = .17; st.pop = 0; st.hud = 3; V.stop = Math.max(V.stop, .055); hero.kick(e.dir * 3, 1); for (let i = 0; i < 8; i++) px(e.x, e.y, e.dir * rr(20, 120), -rr(10, 90), [HEART + 2, HEART + 3, 24][i % 3], rr(.15, .35), 380, { over: 1 }); return; }
    if (e.type === 'herodown') { hero.kick(0, 3); dust(e.x - 7, e.y); dust(e.x + 9, e.y, { t: -.05 }); return; } if (e.type === 'heroback') { snap(); st.pop = 0; for (let i = 0; i < 10; i++) px(e.x + rr(-9, 9), e.y - rr(0, 26), rr(-6, 6), -rr(14, 44), 196 + i % 6, rr(.5, 1.1), 0, { over: 1 }); return; }
    if (e.type === 'heal') { st.pop = 0; st.hud = 3; for (let i = 0; i < 16; i++) px(e.x + rr(-10, 10), e.y - rr(0, 30), rr(-8, 8), -rr(16, 54), i % 3 ? 196 + i % 6 : HEART + 2, rr(.5, 1.2), 0, { over: 1 }); return; }
    if (!near(e.x)) return;
    if (e.type === 'rattle') { const c = earth(e); for (let i = 0; i < 3; i++) px(e.x + rr(-9, 9), e.y - rr(4, 9), rr(-8, 8), -rr(0, 12), c[i], rr(.3, .5), 160); }
    if (e.type === 'wake') { st.hud = Math.max(st.hud, 3); clods(e, 30, 92); for (let i = -2; i < 3; i++) dust(e.x + i * 7, e.y, { t: -.03 * Math.abs(i) }); tear(e); }
    if (e.type === 'bone') {                                        // feet, legs, hips, ribs, arms, skull, weapon: each leaves a little earth behind; the skull is the big one
      if (e.n < 5) { clods(e, 9 - e.n, 62); puff(e.x, e.y - 3 - e.n * 5, 2, [BONE + 2, BONE + 4], 30); if (e.n === 1 || e.n === 3) { dust(e.x + (e.n === 1 ? -10 : 10), e.y); dust(e.x + (e.n === 1 ? 4 : -5), e.y, { t: -.05 }); } }
      if (e.n === 5) { const q = M.all.find(t => t.state.mode === 'waking' && t.state.x === e.x && t.state.y === e.y), now = q && skelFrame(ART, q.state), b = now && ART && (ART.bones[now[0]][now[1]] || []).find(b => ART.kinds[b[0]].startsWith('skull')), f = q ? q.state.face : 1, hx = e.x + f * (b ? b[1] - 1 : 4), hy = e.y + (b ? b[2] + 6 : -20); star(hx, hy, 5, .06); hero.kick(0, 1); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; px(hx + Math.cos(a) * 8, hy + Math.sin(a) * 8, Math.cos(a) * 90, Math.sin(a) * 90, i & 1 ? 230 : 24, .14, 0, { over: 1 }); } puff(e.x, e.y - 17, 5, MOSS, 30); }
      if (e.n === 6) { const c = e.kind === 'bow' ? [wood + 2, wood + 3] : [MON0 + (J.ramps.iron || 4) + 3, 230]; for (let i = 0; i < 5; i++) px(e.x - 8 + i * 4, e.y - 4, rr(-20, 20), -rr(30, 70), c[i & 1], rr(.12, .3), 300); }
    }
    if (e.type === 'monstep' && near(e.x, 0)) px(e.x, e.y - 1, rr(-14, 14), -rr(8, 20), earth(e)[0], .2, 200);
    if (e.type === 'monswing') dust(e.x + e.dir * 20, e.y, { t: -.07 });
    if (e.type === 'aim') st.glints.push({ of: M.all.findIndex(t => t.state.x === e.x && t.state.y === e.y && t.state.mode === 'winding'), t: 0 });
    if (e.type === 'loose') { whistle(e, e.dir * ARROW.speed); for (let i = 0; i < 4; i++) px(e.x - e.dir * 6, e.y, -e.dir * rr(5, 40), rr(-24, 24), 26, rr(.08, .2), 0, { over: 1 }); }
    if (e.type === 'arrowhit' && e.how === 'back') whistle(e, e.dir * ARROW.back);
    if (e.type === 'arrowhit' && e.how !== 'hero') { const c = e.how === 'stick' && e.material === 'earth' ? earth(e) : [wood + 1, wood + 2]; if (e.how === 'back') star(e.x, e.y, 7, .09); for (let i = 0; i < 7; i++) px(e.x, e.y, (e.how === 'back' ? 1 : -1) * e.dir * rr(10, 90), -rr(5, 70), e.how === 'back' ? 230 : c[i % c.length], rr(.12, .3), 360, { over: 1 }); }
    if (e.type === 'bonegone') { for (const d of [-9, 0, 9]) anim(d ? 'splash_small' : 'splash', e.x + d, e.y + 3, { over: 1, t: -Math.abs(d) * .006 }); for (const d of [-14, 14]) anim('ripple', e.x + d, e.y + 5); for (let i = 0; i < 22; i++) px(e.x + rr(-7, 7), e.y, rr(-60, 60), -rr(50, 190), i % 4 ? 88 + i % 12 : 24, rr(.35, .8), 420, { over: 1 }); hero.kick(0, 2); return; }
    if (e.type === 'boneburn') { for (let i = 0; i < 16; i++) px(e.x + rr(-7, 7), e.y - rr(0, 26), rr(-22, 22), -rr(20, 80), 196 + i % 6, rr(.3, .8), -20, { over: 1 }); return; }
    if (e.type === 'monland') { dust(e.x - 6, e.y); dust(e.x + 7, e.y, { t: -.05 }); return; }
    if (e.type === 'shield') { star(e.x, e.y, 6, .08); hero.kick(-e.dir * 2, 0); V.stop = Math.max(V.stop, .03); return; }
    if (e.type === 'bonewater') { if (e.big) return; anim('splash_small', e.x, e.y + 1, { over: 1 }); anim('ripple', e.x, e.y + 3); }
    if (e.type === 'bonehit' && e.v > .3) { px(e.x, e.y + 2, rr(-20, 20), -rr(10, 30), earth(e)[0], .2, 260); if (/^skull/.test(e.kind) && e.v > .45) dust(e.x, e.y + 4); }
    if (e.type === 'break' && e.material === 'bone') broke(e); if (e.type === 'monhurt') struck(e);
  }
  /* the first blow: he stands there white for a blink, splinters, the torn place smokes; a heap jumps out of its grass */
  function struck(e) {
    const jolt = e.how === 'jolt', low = e.how === 'heap' || jolt, y = e.y - (low ? 6 : 19); V.stop = Math.max(V.stop, HIT_STOP[jolt ? 'jolt' : e.move] || .065); splinters({ x: e.x, y, dir: e.dir, power: 1 }, jolt ? 3 : 8);
    for (let i = 0; i < (jolt ? 4 : 9); i++) px(e.x + e.dir * rr(-2, 6), y + rr(-7, 7), e.dir * rr(40, 190), rr(-60, 20), i & 1 ? 230 : BONE + 4, rr(.1, .26), 120, { over: 1 }); if (low) clods(e, 8, 70); else dust(e.x + e.dir * 9, e.y, { t: -.05 });
    if (!jolt) { star(e.x + e.dir * 2, y, 9, .07); hero.kick(e.dir * 3, 1); puff(e.x, y, 7, [BONE + 2, BONE + 3, BONE + 1], 34, 60); }
  }
  /* one skeleton gone: the world stops for a blink while his bones stand there white, then they burst. Several at once: a slow moment */
  function broke(e) {
    const big = e.power >= 3, g = Math.min(e.n, GROUP_SLOW.length - 1); for (let i = V.parts.length - 1; i >= 0 && V.parts.length - i < 40; i--) if (V.parts[i].k === 'chunk' && V.parts[i].t === 0 && V.parts[i].c > BONE && V.parts[i].c < BONE + 6) V.parts.splice(i, 1);      // real splinters instead of plain cubes
    V.stop = Math.max(V.stop, BONE_STOP[e.move] || .05); st.slow = Math.max(st.slow, GROUP_SLOW[g]); splinters(e, 7 + e.power * 3); const y = Math.round(e.y + 14); for (let i = 0; i < 2 + (big ? 4 : 0); i++) dust(e.x + e.dir * (i * 13 - 4), y, { t: -.045 * i - .04 }); clods({ x: e.x, y }, big ? 14 : 5, big ? 105 : 60);
    for (let i = 0; i < 4 + e.power * 3; i++) px(e.x + e.dir * rr(0, 12), e.y + rr(-12, 12), e.dir * rr(150, 260 + 60 * e.power), rr(-36, 14), i & 1 ? 230 : BONE + 4, rr(.08, .2), 0, { over: 1 }); if ((big && e.n === 1) || e.n === 3) { star(e.x, e.y, 14, .1); hero.kick(e.dir * 5, 3); }
  }
  function whistle(e, v) { const mid = V.camx + R.vw / 2, k = .9 / (R.vw / 2), at = q => Math.max(-.9, Math.min(.9, q)); emit('whistle', { id: e.id, pan: at((e.x - mid) * k), to: at((e.x + v - mid) * k), v: Math.abs(v) / ARROW.speed }); }      // where the ear hears it now and a second from now
  function tick() {
    st.flash = Math.max(0, st.flash - DT); st.pop += DT; if (M.health.hp < HEALTH.full) st.hud = 3; else st.hud = Math.max(0, st.hud - DT); st.up = Math.max(0, Math.min(1, st.up + (st.hud > 0 ? 5 : -2.5) * DT));
    if (st.slow > 0) { st.slow -= DT; V.stop = Math.max(V.stop, DT * .9); }                                            // every second beat is skipped: half speed
    for (let i = st.chips.length - 1; i >= 0; i--) { const c = st.chips[i]; c.t += DT; c.vy += 620 * DT; c.x += c.vx * DT; c.y += c.vy * DT; c.a += c.va * DT; if (solid(c.x, c.y) && c.vy > 0) { c.vy *= -.4; c.vx *= .5; c.va *= .4; c.y -= 1; } if (c.t > c.life) st.chips.splice(i, 1); } if (st.chips.length > 90) st.chips.splice(0, st.chips.length - 90);
    for (const t of M.all) { const s = t.state; if (s.hp < t.K.hp && s.mode !== 'broken' && s.mode !== 'gone' && near(s.x, 0) && rr(0, 1) < DT * 2.2) px(s.x + s.face * rr(0, 5), s.y - rr(14, 21), rr(-5, 5), 0, BONE + 2 + Math.floor(rr(0, 3)), rr(.3, .5), 300); }      // a damaged one crumbles
    for (let i = st.glints.length - 1; i >= 0; i--) if ((st.glints[i].t += DT) > ARROW.glint) st.glints.splice(i, 1);
  }
  function reset() { fore.clear(); st.hud = st.up = st.flash = st.slow = 0; st.pop = 9; st.chips.length = st.glints.length = 0; }

  /* ---- what has grown over a heap: blades of grass and moss, pebbles on rock, old leaves on planks. Torn off when he rises ---- */
  const grown = (x, y) => { const on = earth({ x, y }), out = []; for (let i = -14; i <= 14; i++) { const q = hash(i, x), h = on === PLANK ? (q < .16 ? 2 : 0) : q < .62 ? 1 + Math.floor(q * (on === ROCK ? 5 : 10)) % (on === ROCK ? 3 : 7) : 0; if (h && solid(x + i, y) && !solid(x + i, y - 1)) out.push([i, h, hash(x, i) < .5 ? 0 : 1, hash(i, i + x) < .3 ? 1 : 0]); } return [on, out]; };
  const veil = new Map(), veg = on => on === PLANK ? [17, 30, 18] : [17, 18, 19];
  function overgrown(s, x, y) {
    const fb = R.fb, at = Math.round(s.x) * 400 + Math.round(s.y), old = veil.get(s), [, [on, blades]] = old && old[0] === at ? old : veil.set(s, [at, grown(Math.round(s.x), Math.round(s.y))]).get(s), C = veg(on), xs = Math.round(s.x), sway = Math.sin(V.t * 1.3 + s.x) > .6 ? 1 : 0;
    for (let j = -12; j < 0; j++) for (let i = -14; i < 15; i++) { const X = x + i, Y = y + j; if (X < 0 || Y < 0 || X >= R.vw || Y >= R.vh) continue; const q = Y * R.vw + X; if (fb[q] > MON0 && hash(xs + i >> 1, j) + hash(xs + i, j) * .5 < .36 - j * -.004) fb[q] = hash(i, j + xs) < .7 ? C[0] : C[1]; }
    for (const [i, h, c, b] of blades) for (let j = 0; j < h; j++) R.dot(x + i + (b && j > 2 ? 1 : 0) + (sway && j > 3 ? 1 : 0), y - 1 - j, j === h - 1 && h > 3 ? C[2] : C[c]);
  }
  function tear(e) { const [on, blades] = grown(Math.round(e.x), Math.round(e.y)), C = veg(on); for (const [i, h, c] of blades) px(e.x + i, e.y - h, i * rr(1, 5) + rr(-20, 20), -rr(40, 120), C[c], rr(.35, .75), 330); }

  /* ---- plain sticks ---- */
  function line(x0, y0, x1, y1, c) { const n = Math.max(1, Math.round(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)))); for (let i = 0; i <= n; i++) R.dot(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, c); }
  const drawn = (x, y, w, h, paint) => { for (const [a, b, o] of [[-1, 0, 1], [1, 0, 1], [0, -1, 1], [0, 1, 1], [0, 0, 0]]) paint(x + a, y + b, c => o ? MON0 : c); };
  function head(x, y, f, c) { for (let j = -4; j < 4; j++) for (let i = -3; i < 4; i++) if (Math.abs(i) + Math.abs(j) < 6 && (j < 2 || Math.abs(i) < 3)) R.dot(x + i, y + j, c(MON0 + (i + j < 0 ? 3 : 2))); for (const i of [0, 2]) { R.dot(x + f * i, y - 1, MON0); R.dot(x + f * i, y, MON0); } }
  function sticks(s, x, y) {
    const f = s.face, [n, u] = skelPose(s), bow = s.kind === 'bow', at = n.replace('2_', '_').slice(7), low = at === 'pile' || at === 'stir' ? 0 : at === 'rise' ? u : 1, w = at === 'walk' || at === 'back' ? Math.sin(s.p * Math.PI / 4) * 5 : 2;
    drawn(x, y, 0, 0, (X, Y, c) => {
      const L = (a, b, d, e, k) => line(X + f * a, Y + b, X + f * d, Y + e, c(MON0 + k)); if (!low) { L(-11, -2, 8, -3, 2); L(-8, -5, 10, -1, 3); L(-9, -1, 0, -6, 1); L(-2, -1, 9, -6, 2); L(-12, -4, bow ? 2 : 12, -7, bow ? 6 : 5); head(X, Y - 7 - (at === 'stir' && u < .5 ? 1 : 0), f, c); return; }
      const h = v => v * low - 1, q = at === 'wind' ? u : 0, sw = at === 'swing' ? [2.4 - 3.4 * u] : at === 'wind' ? [.5 + 1.9 * Math.min(1, u * 1.6)] : at === 'rest' ? [-1 + 1.5 * u] : [.5];
      L(0, h(-11), w, h(-5), 2); L(w, h(-5), w - 1, 0, 3); L(w - 1, 0, w + 2, 0, 3); L(0, h(-11), -w, h(-5), 1); L(-w, h(-5), -w - 2, 0, 2); L(-2, h(-11), 2, h(-11), 3); L(0, h(-11), 0, h(-22), 2); for (const r of [-15, -17, -19]) L(-3, h(r), 4, h(r), 3);
      if (low > .6) { const a = sw[0], hx = bow ? 9 : 5 + 4 * Math.cos(a), hy = bow ? -18 : -17 - 5 * Math.sin(a); L(3, -21, hx, hy, 2); if (bow) { for (let i = -9; i < 10; i++) { const X2 = X + f * (9 + Math.round(3 - i * i / 27)); R.dot(X2, Y - 18 + i, c(MON0 + 6)); R.dot(X2 - f, Y - 18 + i, c(MON0 + 6)); } const pull = at.startsWith('draw') ? Math.min(1, u * 1.3) * 9 : 0; L(9, -27, 9 - pull, -18, 7); L(9, -9, 9 - pull, -18, 7); L(-3, -20, 8 - pull, -18, 2); if (pull) L(9 - pull, -18, 17, -18, 7); } else { L(hx, hy, hx + 17 * Math.cos(a), hy - 17 * Math.sin(a), 5); L(hx, hy + 1, hx + 15 * Math.cos(a), hy + 1 - 15 * Math.sin(a), 4); L(-3, -20, -5, -13, 1); } }
      if (low > .85) head(X + f, Y - 26, f, c);
    });
  }
  function stick(b, x, y) { const a = Math.round(b.a) * Math.PI / 8 * (b.l ? -1 : 1), l = { sword: 9, bow: 9, skull: 0, ribs: 0, pelvis: 2, arrow_a: 3, arrow_b: 3 }[b.k], n = l === undefined ? 3 : l, k = b.k === 'sword' ? 5 : /bow|arrow/.test(b.k) ? 7 : 3; drawn(x, y, 0, 0, (X, Y, c) => { if (b.k === 'skull') head(X, Y, 1, c); else if (b.k === 'ribs') for (const r of [-3, -1, 1]) line(X - 3, Y + r, X + 3, Y + r, c(MON0 + 3)); else line(X - n * Math.cos(a), Y - n * Math.sin(a), X + n * Math.cos(a), Y + n * Math.sin(a), c(MON0 + k)); }); }

  /* ---- with the real pictures ---- */
  const sided = (n, left) => left && SPR[n + '_l'] ? n + '_l' : n;
  function skeleton(s) {
    const x = Math.floor(s.x + .5) - V.camx, y = Math.round(s.y + (s.dy || 0)) - V.camy, [n, i] = skelFrame(ART, s), cut = s.sink ? { cut: Math.round(s.sink) - V.camy + 2 } : null, shake = s.mode === 'winding' && s.kind === 'bow' && s.t > .62 ? Math.floor(s.t * 30) & 1 : s.mode === 'waking' && s.jolt < SHAKE_T ? (Math.floor(s.jolt * 40) & 1 ? 2 : -2) * (s.jolt < .1 ? 1 : .5) : 0, lying = s.mode === 'asleep', left = s.face < 0;
    if (!ART || !SPR[n]) sticks(s, x + shake, y); else { const shade = lying ? 2 : s.mode === 'waking' ? Math.max(0, 2 - Math.floor(s.t / .11)) : 0, m = sided(n, left); R.put(s.char ? m + '~c' : shade ? m + '~' + shade : m, x + shake * s.face, y, i, left, s.jolt < WHITE_HIT ? { col: 230 } : cut); }      // he comes out of the shade as he rises
    if (lying) overgrown(s, x, y);
    if (s.jaw > 0 && s.mode === 'idle' && ART && ART.bones[n] && Math.floor(s.jaw * 15) & 1) chatter(s, n, i, x, y);
    if (s.mode === 'attacking' && s.kind === 'sword' && SPR.skel_s_swoosh) R.put('skel_s_swoosh', x, y, Math.min(SPR.skel_s_swoosh.frames.length - 1, i), left);
  }
  /* his jaw rattles: the jaw bone of this picture once more, two pixels lower */
  function chatter(s, n, i, x, y) { const g = s.kind === 'bow' ? 'skel_b_jaw' : 'skel_s_jaw'; for (const [k, a, b, step] of ART.bones[n][i] || []) if (ART.kinds[k] === 'jaw') R.put(sided(g, s.face < 0), x + a * s.face, y + b + 2, step, s.face < 0); }
  function bones() {
    for (const b of M.bones.b) {
      if (!near(b.x, 14)) continue; const x = Math.round(b.x) - V.camx, y = Math.round(b.y) - V.camy, fade = b.t > BONES.life ? 1 - (b.t - BONES.life) / BONES.fade : b.sink ? 1 - (b.t - b.sink) / BONES.deep : 1, n0 = ART && (SPR['skel_' + b.g + b.k] ? 'skel_' + b.g + b.k : SPR['skel_' + b.k] ? 'skel_' + b.k : ''), n = n0 && sided(n0, b.l);
      if (!n) { if (fade > .5 || Math.floor(b.t * 20) & 1) stick(b, x, y); continue; } const N = SPR[n].frames.length; R.put(b.c ? n + '~c' : n, x, y, ((Math.round(b.a * N / 16) % N) + N) % N, !!b.l, b.t < WHITE_T && !b.still && b.k.slice(0, 5) !== 'arrow' ? { col: 230 } : fade < 1 ? { fade } : null);
    }
  }
  function arrow(s) {
    if (!near(s.x, 20)) return; const d = s.vx < 0 ? -1 : 1, x = Math.round(s.x) - V.camx, y = Math.round(s.y) - V.camy, k = s.vy / Math.abs(s.vx), fade = s.at === 'stuck' && s.t > ARROW.stuck ? 1 - (s.t - ARROW.stuck) / ARROW.fade : 1, o = fade < 1 ? { fade } : null;
    if (s.at === 'stuck' && SPR.skel_arrow_stuck) { const n = k > .22 && SPR.skel_arrow_stuck_dn ? 'skel_arrow_stuck_dn' : 'skel_arrow_stuck'; return R.put(n, x + d * ARROW.half, y + k * ARROW.half, Math.min(SPR[n].frames.length - 1, Math.floor(s.t / .06)), d < 0, o); }
    if (s.at === 'fly') for (let i = 9, far = Math.min(34, 7 + s.t * Math.abs(s.vx)); i < far; i++) if (s.by === 'hero' || i < 17 || i % 3) R.dot(x - d * i, y - k * i, s.by === 'hero' || i < 13 ? 230 : i < 24 ? 24 : 26);      // a light trail, so that he is seen against forest, rock and falling water
    if (ART && SPR.skel_arrow) { const N = SPR.skel_arrow.frames.length; R.put('skel_arrow', x, y, ((Math.round(Math.atan2(s.vy, s.vx) / Math.PI / 2 * N) % N) + N) % N, false, o); if (s.at === 'fly') for (const [i, c] of [[7, 230], [6, 230], [5, 24], [-6, 230]]) R.dot(x + d * i, y + k * i, c); return; }      // moonlight on the point
    drawn(x, y, 0, 0, (X, Y, c) => { line(X - d * 7, Y - k * 7, X + d * 5, Y + k * 5, c(wood + 1)); line(X + d * 5, Y + k * 5, X + d * 7, Y + k * 7, c(MON0 + 5)); R.dot(X - d * 7, Y - 1, c(230)); R.dot(X - d * 6, Y - 1, c(230)); });
  }
  /* behind the hero: bones on the ground, then skeletons, those who strike last */
  /* who rises where the hero stands is drawn in front of him, until they are apart: nothing of the rise is hidden */
  function behind() { bones(); for (const t of M.all) { const s = t.state, d = Math.abs(s.x - S.x), up = s.mode === 'waking' || (fore.has(t) && !/asleep|broken|gone/.test(s.mode)); if (up && d < (fore.has(t) ? 26 : 20)) fore.add(t); else fore.delete(t); }
    for (const p of [0, 1]) for (const t of M.all) { if (fore.has(t)) continue; const s = t.state, up = s.mode === 'winding' || s.mode === 'attacking' ? 1 : 0; if (up === p && s.mode !== 'broken' && s.mode !== 'gone' && near(s.x)) skeleton(s); } for (const c of st.chips) R.put('skel_chip', c.x - V.camx, c.y - V.camy, c.k * 4 + (Math.floor(c.a) & 3), false, c.t > c.life - .2 ? { fade: (c.life - c.t) / .2 } : null); }
  /* over the hero: arrows, the glint on a point that is about to fly, and his flash when he is hurt: his own colours, lit to the top of each ramp and falling back */
  const SOFT = [], TOPS = (() => { const hj = fx.hero1 && fx.hero1.ramps, T = []; if (!hj) return T; const o = Object.values(hj).concat(fx.hero1.colours.length).sort((a, b) => a - b); for (let i = 1; i < fx.hero1.colours.length; i++) { const k = o.findIndex(q => q > i), a = o[k - 1], top = (o[k] || fx.hero1.colours.length) - 1, steel = i >= hj.s1; T[i] = steel ? i : Math.min(top, i + (i === a ? 2 : 3)); SOFT[i] = steel ? i : Math.min(top, i + 1); } return T; })();
  function front() {
    for (const t of fore) if (near(t.state.x)) skeleton(t.state); for (const t of M.arrows) if (t.state.at !== 'off') arrow(t.state);
    for (const g of st.glints) { const t = M.all[g.of], s = t && t.state; if (!s || s.mode !== 'winding') continue; const a = ART && ART.at && ART.at[skelPose(s)[0].replace('draw', 'loose')] || [19, -20], x = Math.round(s.x) + s.face * (a[0] - 5) - V.camx, y = Math.round(s.y) + a[1] - V.camy, u = g.t / ARROW.glint, r = Math.round(6 * Math.sin(Math.min(1, u * 1.15) * Math.PI)); for (let i = 0; i <= r; i++) for (const [p, q] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) R.dot(x + p * i, y + q * i, i < r * .6 ? 230 : 24); }
    const safe = M.health.safe > 0 && st.flash <= 0 && M.health.hp > 0 && M.health.hurtT < HEALTH.safe && S.mode === 'play' ? Math.floor(M.health.hurtT / .07) % 3 === 0 : 0; if (st.flash <= 0 && !safe) return;
    const x = Math.floor(S.x + .5) - V.camx, y = Math.round(S.y) - V.camy, fb = R.fb, n = st.flash > .09 ? 2 : 1;
    for (let j = Math.max(0, y - 46); j < Math.min(R.vh, y + 1); j++) for (let i = Math.max(0, x - 34); i < Math.min(R.vw, x + 34); i++) { const q = j * R.vw + i, v = fb[q]; if (v < 256 || v >= MON0) continue; if (v === 256) { if (n > 1) fb[q] = 256 + 2; continue; } let w = v - 256; if (safe) w = SOFT[w] || w; else for (let k = 0; k < n; k++) w = TOPS[w] || w; fb[q] = 256 + w; }
  }
  /* his health, in the manner of the petal counter and right beside it (below it stands the name of the place): only while there is danger or something is missing */
  function over() {
    if (S.mode === 'down' || M.health.backT < .5) { const big = Math.hypot(R.vw, R.vh) * .75, m = S.mode === 'down' ? 1 - (S.modeT - HEALTH.down + .45) / .45 : M.health.backT / .5; if (m < 1) R.iris(Math.round(S.x) - V.camx, Math.round(S.y) - V.camy - 14, Math.max(-18, big * m * m - 18)); }
    if (!HEALTH.on || st.up <= 0 || S.mode === 'end') return; const hp = M.health.hp, pop = st.pop < .5, u = st.up * st.up * (3 - 2 * st.up), beat = hp > 0 && hp <= 3 && V.t % .8 < .12 ? 1 : 0, x = V.safe.l + 5 + (S.petals.length ? 27 + textW(S.petalCount + '/' + S.petals.length) : 0), y = V.safe.t + 4 - Math.round((1 - u) * 22), dy = (pop ? -Math.round(3 * Math.sin(st.pop / .5 * Math.PI)) : 0) - beat, X = x + 2 + (pop && st.pop < .24 ? (Math.floor(st.pop / .04) & 1 ? 1 : -1) : 0);
    HEART_ART.forEach((row, j) => [...row].forEach((c, i) => { if (c !== '.') R.dot(X + i, y + 2 + dy + j, c === '#' ? (pop && st.pop < .1 ? HEART + 3 : HEART) : pop && st.pop < .1 ? 230 : HEART + (hp ? +c : 0)); })); const n = String(hp); R.text(n, x + 15, y + 3, pop ? HEART + 2 : hp <= 3 ? HEART + 2 : CREAM); R.text('/' + HEALTH.full, x + 17 + textW(n), y + 3, 26);
  }
  /* [one] in the dark: two points where a heap lies, before it rises. They open when he comes near and blink now and then; who stands shines by himself */
  function eyes(camx, camy) {
    for (const t of M.all) { const s = t.state; if (s.mode !== 'asleep' || !near(s.x, 0) || R.darkAt(s.x) < .5) continue; const d = Math.abs(S.x - s.x), open = d < 215 ? Math.min(1, (215 - d) / 40) : 0; if (!open || (V.t * .7 + s.x * .013) % 1 > .93) continue;
      const [n, i] = skelFrame(ART, s), b = ART && ART.bones[n] && (ART.bones[n][i] || []).find(q => /^skull/.test(ART.kinds[q[0]])), x = Math.round(s.x + (b ? b[1] * s.face : 0)) - camx, y = Math.round(s.y + (b ? b[2] : -7)) - camy, c = MON0 + (s.kind === 'bow' ? J.ramps.eyea : J.ramps.eyes) + (open < 1 ? 0 : 0); if (x < 2 || x > R.vw - 3) continue;
      for (const q of [-1, 2]) { R.dot(x + q * s.face, y, open < 1 ? c + 512 : c); if (open === 1) { R.dot(x + q * s.face, y - 1, c + 512); } } }
  }
  return { eyes, onEvent, tick, reset, behind, front, over, st };
}
if (typeof module !== 'undefined') module.exports = { makeMonstersView, addMonsterArt };
