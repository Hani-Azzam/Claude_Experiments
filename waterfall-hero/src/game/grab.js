/* The hero's hands: pick up, carry, throw, set down, smash with it (input bit 32). He can lift everything that is marked grab; weight only
   changes how long he strains, how far it flies and how hard it hits. State is S.grab; the thing itself is a body with mode 3 meanwhile.
   at: free, pull (out of the ground, off its ropes), lift, carry, hurl, set, bash. */
const GRAB = 32;
const HANDS = {
  LOOSE: .07, LOOSE_W: .22, ROOT: .17, ROOT_W: .28, LIFT: .09, LIFT_W: .08,      // seconds; the part with _W is multiplied by the weight 0..1
  HOLD: .22,                                                                    // GRAB held this long = set down, shorter = throw
  HURL: .07, HURL_END: .26, SPEED: 510, SPEED_W: 200, UP: 46,                     // flat and hard: 510 px a second for a jar, 310 for the biggest rock
  SET: .13, SET_W: .08, BASH: .07, BASH_HIT: .06, BASH_END: .36, SLOW: .2,
  FRONT: 21, BACK: 15, ABOVE: 20, BLADE_WAITS: 1
};
/* where the under side of the thing rests, for each frame of his poses (from the feet, facing right; the poses are in hero-sim.js) */
const HOLD = {
  lift: [[9, -12], [7, -24], [1, -33]], carry_idle: [[0, -34], [0, -34], [0, -35], [0, -34]], carry_run: [[1, -34], [1, -33], [1, -34], [1, -36], [1, -34], [1, -33], [1, -34], [1, -36]],
  carry_jump: [[0, -37]], carry_fall: [[0, -37]], carry_slam_up: [[0, -37], [-1, -39]], carry_slam_dive: [[10, -16], [10, -16]], carry_slam_hit: [[13, -8], [13, -8], [4, -14]], hurl: [[-7, -34], [12, -27], [12, -16]], set_down: [[6, -27], [9, -8], [7, -10]], bash: [[-4, -36], [10, -28], [13, -8], [4, -14]]
};
const LONG = { trunk: 1, pulled: 1, burnt: 1, post: 1, log: 1, logend: 1, stick: 1, board: 0 };      // swung like a club, held at one end

function makeGrab({ S, LV, sim, world, ev }) {
  const { Y, P } = world, HALF = LV.physics.body_w / 2, BH = LV.physics.body_h, STEP = 1 / 120, clamp = (v, a, b) => v < a ? a : v > b ? b : v, ease = u => u < 0 ? 0 : u > 1 ? 1 : u * u * (3 - 2 * u);
  const weightOf = b => clamp(Math.sqrt(b.m / 2200), .08, 1), held = () => S.grab.b >= 0 ? P.b[S.grab.b] : null;
  function reset() { S.grab = { at: 'free', t: 0, b: -1, w: 0, dur: 0, cand: -1, press: 0, down: 0, prev: 0, lock: 0, want: 0, sx: 0, sy: 0, sa: 0, ox: 0, oy: -40, a: 0, id: 0, hitting: 0, from: '', tx: 0, ty: 0, ta: 0, lx: 0, ly: 0, look: 0, done: 0, guard: 0, gdir: 1, show: '', showT: 0, queue: 0, queueT: 0 }; }
  reset();

  /* ---- which thing: in front first, then beside, then above, then what he stands on ---- */
  const can = b => b && b.on && b.mode !== 3 && world.KINDS[b.kind].grab && !(b.die > 0) && !(b.kind === 'cluster' && b.lampless) && (b.r || Math.max(b.hw, b.hh)) >= 2.9;
  function choose() {
    const f = S.face, under = S.ground && S.kind === 6 ? S.standing : -1, zones = [f > 0 ? [S.x + 2, S.y - 27, S.x + HANDS.FRONT, S.y + 2] : [S.x - HANDS.FRONT, S.y - 27, S.x - 2, S.y + 2], [S.x - HANDS.BACK, S.y - 26, S.x + HANDS.BACK, S.y + 2], [S.x - 9, S.y - BH - HANDS.ABOVE, S.x + 9, S.y - BH + 5]], names = ['front', 'beside', 'above'];
    let best = -1, bs = 1e9, from = '';
    for (const b of P.b) { if (!can(b) || (b.n === under && !(b.r && (b.x - S.x) * f > 5)) || b.x1 < S.x - 60 || b.x0 > S.x + 60) continue; for (let z = 0; z < 3; z++) { const q = zones[z]; let y1 = b.y1; if (b.ghost && !b.deep) y1 = Math.max(b.y1, b.y0); if (!Y.overRect(b, q[0], q[1], q[2], Math.max(q[3], q[1] + 1), 0)) continue; if (!z && (b.x - S.x) * f < -3) continue; const near = b.x0 > S.x ? b.x0 - S.x : b.x1 < S.x ? S.x - b.x1 : 0, s = z * 100 + near + Math.abs(b.y - (S.y - 13)) * .25 + (b.piece && b.m < 120 ? 9 : 0) + (b.kind === 'pine' ? 7 : 0) + (world.KINDS[b.kind].back ? 150 : 0); if (s < bs) { bs = s; best = b.n; from = names[z]; } break; } }
    if ((best < 0 || world.KINDS[P.b[best].kind].back) && under >= 0 && can(P.b[under])) { best = under; from = 'under'; } S.grab.from = from; return best;
  }

  /* ---- taking hold ---- */
  function begin(b) {
    const G = S.grab, w = weightOf(b), fixed = b.mode === 2 || world.linked(b); S.act = null; S.catchT = 9; G.b = b.n; G.w = w; G.t = 0; G.down = 0; G.queueT = 0; G.sx = b.x - S.x; G.sy = b.y - S.y; G.sa = b.a; S.slam.at = ''; if (b.x !== S.x && G.from !== 'under' && Math.abs(b.x - S.x) > 4) S.face = b.x > S.x ? 1 : -1;
    G.at = fixed ? 'pull' : 'lift'; G.dur = fixed ? HANDS.ROOT + HANDS.ROOT_W * w : HANDS.LOOSE + HANDS.LOOSE_W * w + HANDS.LIFT; if (fixed) ev('strain', { x: b.x, y: b.base || b.y1, w, kind: b.kind, from: G.from, n: b.n }); else seize(b);
  }
  function seize(b) {                                                    // from now on it is in his hands
    const G = S.grab; if (G.from === 'under') { S.ground = false; S.vy = -250; S.jumping = false; S.airT = 0; S.kind = 1; S.standing = -1; }      // he tears it from under his own feet, hops, and lands with it
    Y.wake(b); Y.wakeNear(b); b.mode = 3; b.ghost = 0; b.zz = 0; b.vx = b.vy = b.va = 0; b.upright = 0; b.deep = 0; b.drop = 0; b.die = 0; b.sunk = 0; G.a = b.a; G.ox = b.x - S.x; G.oy = b.y - S.y; G.lx = b.x; G.ly = b.y; ev('lift', { x: b.x, y: b.y, w: G.w, material: b.mat, kind: b.kind, from: G.from, n: b.n });
  }
  function pulled() {                                                    // it gives way: what comes out, and what stays behind
    const G = S.grab; let b = held(); const dir = S.face;
    if (b.deep) world.uproot(b, dir, 0);
    else if (b.kind === 'pine') { const y = b.y1, x = b.x, char = b.char, burn = b.burn; Y.remove(b); world.T.holes.push({ sp: 'hole_pine', x, y, k: 1 }); ev('pulled', { x, y, dir, kind: 'pine', material: 'soil', size: 30 }); b = world.spawn(char ? 'burnt' : 'pulled', x, y - 28, { char, burn }); }
    else if (b.kind === 'shroom') { const y = b.y1, x = b.x; Y.remove(b); world.T.holes.push({ sp: 'shroom_stub', x, y, k: 0 }); ev('pulled', { x, y, dir, kind: 'shroom', material: 'leaf', size: 14 }); const of = b.of; b = world.spawn('cap', x, y - 18); if (b) b.from = of; }
    else if (b.kind === 'boulder') {                                     // he tears the heart out of the outcrop, the rest crumbles
      const x = b.x, y = b.y1, size = world.KINDS.boulder.gives[b.v], wide = b.hw > 20; Y.remove(b); world.T.holes.push({ sp: 'hole' + size, x, y, k: 1, d: size }); ev('pulled', { x, y, dir, kind: 'boulder', material: 'soil', size: size + 4 }); b = world.spawn('rock' + size, x, y - size * .4); if (wide) for (const d of [-1, 1]) { const q = world.spawn(d * dir > 0 ? 'lump' : 'chunk', x + d * 17, y - 8, { sp: d * dir > 0 ? 'rock34_a_p0' : 'rock34_a_p4' }); if (q) { q.vx = d * 60; q.vy = -70; q.va = d * 5; } }
    }
    else if (b.kind === 'cluster') { b.lampless = 1; world.ring(b, 3); ev('snap', { x: b.x, y: b.y, material: 'crystal' }); const c = b; b = world.spawn('glow', c.x, c.y - 4); world.hurt(c, .55, dir, 1, 0); }
    else if (b.kind === 'stump') { const y = b.y1, x = b.x, char = b.char; Y.remove(b); world.T.holes.push({ sp: 'hole20', x, y, k: 1, d: 20 }); ev('pulled', { x, y, dir, kind: 'stump', material: 'soil', size: 16 }); b = world.spawn('roots', x, y - 8, { char }); }
    else { if (b.kind === 'spike') { world.T.holes.push({ sp: 'crystal_hang_stub', x: b.x, y: b.y0, k: 0 }); b.lampless = 1; ev('snap', { x: b.x, y: b.y0, material: 'crystal' }); } world.free(b, dir); b.upright = 0; }
    if (!b) return release(); G.b = b.n; G.sx = b.x - S.x; G.sy = b.y - S.y; G.sa = b.a; G.w = weightOf(b); G.at = 'lift'; G.t = 0; G.dur = HANDS.LIFT + HANDS.LIFT_W * G.w; seize(b);
  }
  function release(vx = 0, vy = 0, va = 0) { const G = S.grab, b = held(); if (b && b.on && b.mode === 3) { b.mode = 1; b.vx = vx; b.vy = vy; b.va = va; b.rest = 0; b.touch = 0; b.zz = 0; b.tid = 0; Y.edges(b); } G.b = -1; G.at = 'free'; G.t = 0; G.cand = -1; return b; }

  /* ---- each step, before he moves: what the buttons mean while his hands are full ---- */
  function filter(input) {
    const G = S.grab, press = input & ~G.prev; G.prev = input; let out = input & ~GRAB; G.lock &= input; if (G.want > 0) G.want -= STEP;
    if (S.mode !== 'play') { if (G.at !== 'free') release(S.vx * .3, 0); G.press = 0; G.cand = -1; return out; }
    if (G.at !== 'free' && G.at !== 'after' && (!held() || !held().on)) { G.b = -1; G.at = 'free'; G.t = 0; }
    if (press & GRAB) G.press = .14; else if (G.press > 0) G.press -= STEP;
    if (G.at === 'free') {
      if (--G.look <= 0 || (press & GRAB)) { G.look = 5; G.cand = choose(); } const busy = S.act && MOVES[S.act] && S.actT < MOVES[S.act].wind + MOVES[S.act].hit;
      if (G.press > 0 && !busy && !(S.slam.at && !(S.slam.at === 'hit' && S.slam.t > SLAM.FREE))) { if (G.cand >= 0 && can(P.b[G.cand])) { G.press = 0; begin(P.b[G.cand]); } else if (press & GRAB) { ev('nothing', {}); } }
    }
    if (G.at === 'free') { if (G.want > 0 && S.blade.at === 'hand') { out |= SPECIAL; G.want = 0; } return out & ~G.lock; }
    if (G.at === 'after') { if (press & (ATTACK | SPECIAL)) { G.at = 'free'; G.t = 0; } return out & ~G.lock; }      // the throw is out: the sword may follow at once
    if (press & SPECIAL) G.want = HANDS.BLADE_WAITS; G.lock |= input & (ATTACK | SPECIAL); out &= ~(ATTACK | SPECIAL); G.t += STEP;
    if (G.at !== 'carry') { if (press & (GRAB | ATTACK) && G.t > STEP * 1.5) { G.queue = press & (GRAB | ATTACK); G.queueT = .3; } else if (G.queueT > 0) G.queueT -= STEP; }      // pressed a little early: it still counts
    if (G.at === 'pull') { out &= ~(LEFT | RIGHT | JUMP); if (G.t >= G.dur) pulled(); }
    else if (G.at === 'lift' || G.at === 'hurl' || G.at === 'set' || G.at === 'bash') { out &= ~DOWN; if (!S.ground) out &= ~JUMP | (S.prevIn & JUMP); }      // both hands busy: no slam now
    if (G.at === 'lift') { if (G.t >= G.dur) { G.at = 'carry'; G.t = 0; G.press = 0; G.down = 0; } }
    else if (G.at === 'carry' && S.slam.at) { G.down = 0; G.queueT = 0; }      // he slams with what he holds: see place
    else if (G.at === 'carry') {
      const early = G.queueT > 0 ? G.queue : 0; G.queueT = 0; if (early & GRAB && !(input & GRAB)) { G.down = 0; G.at = 'hurl'; G.t = 0; } else if ((press | early) & GRAB) G.down = STEP; else if (G.down > 0) { if (input & GRAB) { G.down += STEP; if (G.down > HANDS.HOLD) { G.down = 0; if (spot()) { G.at = 'set'; G.t = 0; G.dur = HANDS.SET + HANDS.SET_W * G.w; } else ev('noroom', {}); } } else { G.down = 0; G.at = 'hurl'; G.t = 0; } }
      if (G.at === 'carry' && (press | early) & ATTACK) { G.at = 'bash'; G.t = 0; G.id = ++S.hitId; G.hitting = 0; G.done = 0; G.down = 0; }
    } else if (G.at === 'hurl') { if (G.t >= HANDS.HURL) hurl(); }
    else if (G.at === 'set') { if (G.t >= G.dur) { const b = held(); b.x = G.tx; b.y = G.ty; b.a = G.ta; release(); b.mine = 0; b.quiet = .2; ev('setdown', { x: b.x, y: b.y1, material: b.mat, kind: b.kind, w: G.w, n: b.n }); } }
    else if (G.at === 'bash') { G.hitting = G.t >= HANDS.BASH && G.t < HANDS.BASH + HANDS.BASH_HIT ? 1 : 0; if (!G.done && G.t >= HANDS.BASH + HANDS.BASH_HIT) bashed(); if (G.at === 'bash' && G.t >= HANDS.BASH_END) { G.at = 'carry'; G.t = 0; } }
    return out;
  }
  const scale = () => S.grab.b >= 0 && S.grab.at !== 'pull' ? 1 - HANDS.SLOW * S.grab.w : 1;
  function hurl() {
    const G = S.grab, f = S.face, b = held(), v = HANDS.SPEED - HANDS.SPEED_W * G.w, w = G.w, r = b.r || Math.min(b.hw, b.hh), long = b.r ? b.r : Math.abs(cosD(b.a)) * b.hw + Math.abs(sinD(b.a)) * b.hh;
    for (const [x, y] of [[S.x + f * (8 + long * .5), S.y - 20 - r * .6], [S.x + f * 6, S.y - 22 - r], [b.x, b.y]]) if (Y.depthAt(b, x, y, b.a) < 1.5) { b.x = x; b.y = y; break; }
    release(f * v + S.vx * .35, -HANDS.UP + Math.min(0, S.vy) * .15, b.r ? f * 9 : /jar|glow|lamp|plank|stick/.test(b.kind) ? f * 7 : 0); b.fly = .3; b.hurled = 2.5; b.mine = .3; b.skips = 0; b.noId = 0; b.hx = b.x; b.tid = ++S.hitId; G.lock |= G.prev & GRAB; ev('hurl', { x: b.x, y: b.y, dir: f, w, v, material: b.mat, kind: b.kind, n: b.n }); G.at = 'after'; G.t = HANDS.HURL;
  }
  function bashed() {
    const G = S.grab, b = held(), x = clamp(b.x, S.x - 50, S.x + 50); G.done = 1; if (S.ground) world.shock(x, S.y, .3 + .45 * G.w); ev('bash', { x, y: S.ground ? S.y : b.y, dir: S.face, w: G.w, material: b.mat, kind: b.kind, ground: S.ground }); const tough = /trunk|pulled/.test(b.kind) ? .22 : b.mat === 'clay' ? 1 : b.kind === 'lamp' ? .6 : Math.min(.6, 3.4 / b.hp);
    b.vx = S.face * 90; b.vy = -40; if (world.hurt(b, tough, S.face, 3, G.id)) { G.b = -1; G.at = 'free'; G.t = 0; } else { b.vx = b.vy = 0; }
  }

  /* the ground slam with full hands: the thing comes down in front of him and takes the blow */
  function slammed() {
    const G = S.grab, b = held(); ev('bash', { x: clamp(b.x, S.x - 50, S.x + 50), y: S.y, dir: S.face, w: G.w, material: b.mat, kind: b.kind, ground: true, slam: 1 }); const tough = /trunk|pulled/.test(b.kind) ? .35 : b.mat === 'clay' || b.kind === 'lamp' ? 1 : Math.min(1, 5.4 / b.hp);
    if (world.hurt(b, tough, S.face, 3, S.slam.id)) { G.b = -1; G.at = 'free'; G.t = 0; }
  }

  /* ---- where it is ---- */
  const upright = b => b.r ? null : LONG[b.kind] && b.hh > b.hw ? Math.PI / 2 * S.face : 0, span = (b, a) => b.r ? [b.r, b.r] : [Math.abs(cosD(a)) * b.hw + Math.abs(sinD(a)) * b.hh, Math.abs(sinD(a)) * b.hw + Math.abs(cosD(a)) * b.hh];
  const near = (from, to) => { let d = to - from; d -= Math.PI * 2 * Math.round(d / (Math.PI * 2)); return d; };
  /* overhead; under a low roof first pushed back, then lower and lower in front of his chest. null: it does not fit in here at all */
  function overhead(b, a) {
    const po = HOLD[S.state], h = (po && po[S.frame]) || [1, -34], [sw, sh] = span(b, a), f = S.face;
    for (let low = 0; low < 30; low += low ? 5 : 3) for (let k = 0; k < 5; k++) for (const s of k ? [-1, 1] : [1]) { const x = S.x + f * h[0] + s * f * k * sw * .22, y = S.y + (S.state === 'bash' || S.state === 'hurl' || S.state === 'set_down' ? -34 : h[1]) + low - sh; if (Y.depthAt(b, x, y, a) < 1.6) return [x - S.x, y - S.y]; if (!k && !low && Y.sdf(S.x, S.y - 34 - sh) > sh + sw + 2) return [x - S.x, y - S.y]; } return null;
  }
  function spot() {                                                     // where it comes to stand when he puts it down: in front, else behind
    const G = S.grab, b = held(), a = b.kind === 'post' ? 0 : LONG[b.kind] && b.hh > b.hw ? Math.PI / 2 * S.face : b.r ? b.a : 0, [sw, sh] = span(b, a);
    const free = (x, y) => { if (Y.depthAt(b, x, y, a) > .4) return false; for (const o of P.b) { if (!o.on || o === b || o.mode === 3 || (o.ghost && !o.deep) || (o.piece && o.m < 150)) continue; if (Y.overRect(o, x - sw + .5, y - sh + .5, x + sw - .5, y + sh - .3)) return false; } for (const r of P.ropes) if (r.on && r.planks) { const q = Y.deck(r, x); if (q && y + sh > q.y + .5 && y < q.y + 4) return false; } return true; };
    for (const f of [S.face, -S.face]) { const x = S.x + f * (HALF + sw + 2); for (const top of [-34 - sh, -20 - sh, -10 - sh, -1 - sh]) { let y = S.y + top; if (!free(x, y)) continue; const most = S.y + 8; while (y + sh < most && free(x, y + 1)) y++; G.tx = x; G.ty = y; G.ta = a; return true; } } return false;
  }
  /* his hands decide the pose: written over the one hero-sim.js has chosen, with a clock of its own */
  function show() {
    const G = S.grab; G.guard = Math.max(0, G.guard - STEP); const name = pose(Math.abs(S.vx)); if (!name) { G.show = ''; return; } const po = POSES[name]; if (G.show !== name) { G.show = name; G.showT = 0; } else if (!(name === 'set_down' && G.at === 'carry')) G.showT += STEP;
    if (po.px) { if (S.state !== 'run') S.runP += Math.abs(S.vx) * STEP / po.px; S.frame = Math.floor(S.runP) % po.hand.length; } else S.frame = frameAt(po, G.showT); S.state = name; S.stateT = G.showT; const h = po.hand[S.frame]; S.hand.x = S.x + S.face * h[0]; S.hand.y = S.y + h[1]; S.hand.dir = h[2]; S.hand.behind = h[3];
  }
  function place() {                                                    // after the hero has moved and his pose is known
    if (S.mode === 'play') show(); const G = S.grab; if (G.at === 'carry' && held() && S.events.some(e => e.type === 'slam')) { slammed(); if (G.at !== 'carry') return; } if (G.at === 'after') { G.t += STEP; if (G.t > HANDS.HURL_END) { G.at = 'free'; G.t = 0; } return; } const b = held(); if (!b || G.at === 'free' || G.at === 'pull') { if (b && G.at === 'pull') { b.strain = Math.min(1, G.t / G.dur); b.wob = 1; } return; }
    const a = upright(b) === null ? b.a : upright(b), rest = overhead(b, a), f = S.face;
    if (!rest) { if (G.at === 'lift' || G.at === 'carry' || G.at === 'bash') { b.x = G.lx; b.y = G.ly; const fast = Math.abs(S.vx) > 70; release(-S.face * 20, 0); b.mine = .25; ev('slip', { x: b.x, y: b.y, material: b.mat, kind: b.kind }); if (fast) world.hurt(b, .3, S.face, 2, 0); return; } }
    let ox = rest ? rest[0] : G.ox, oy = rest ? rest[1] : G.oy, ta = a, snap = 4.5;
    if (G.at === 'lift') { const u = ease(G.t / G.dur); ox = G.sx + (ox - G.sx) * u; oy = G.sy + (oy - G.sy) * u - 5 * Math.sin(u * Math.PI); ta = G.sa + near(G.sa, a) * u; snap = 99; }
    else if (G.at === 'hurl') { const u = G.t / HANDS.HURL; ox -= f * 6 * u; oy -= u; }
    else if (G.at === 'set') { const u = ease(G.t / G.dur), x0 = ox, y0 = oy; ox = x0 + (G.tx - S.x - x0) * u; oy = y0 + (G.ty - S.y - y0) * (u * .5 + u * u * .5); ta = a + near(a, G.ta) * u; snap = 99; }
    else if (G.at === 'bash') {
      const [sw, sh] = span(b, a), u = clamp((G.t - HANDS.BASH) / HANDS.BASH_HIT, 0, 1), back = clamp(1 - (G.t - HANDS.BASH - HANDS.BASH_HIT) / .05, 0, 1); snap = 30;
      if (G.t < HANDS.BASH) { const k = ease(G.t / HANDS.BASH); if (LONG[b.kind]) { const L = Math.max(b.hw, b.hh), up = b.hh > b.hw ? 0 : -Math.PI / 2 * f; ta = a + near(a, up) * k; ox += (f * -2 - ox) * k; oy += (-24 - L * .8 - oy) * k; } else { ox -= f * 5 * k; oy -= 4 * k; } }
      else if (G.t < HANDS.BASH + HANDS.BASH_HIT + .1) { if (LONG[b.kind]) { const L = Math.max(b.hw, b.hh), th = Math.PI / 2 - u * Math.PI * .54, up = b.hh > b.hw ? 0 : -Math.PI / 2 * f; ox = f * 5 + f * cosD(th) * L * .85; oy = -16 - sinD(th) * L * .85; ta = up + f * (Math.PI / 2 - th); } else { const q = Math.sin(u * Math.PI / 2); ox += (f * (HALF + sw * .8) - ox) * u; oy += (-sh - oy) * (1 - Math.sqrt(Math.max(0, 1 - u * u))) + (-sh - oy) * 0; if (u >= 1) oy = -sh; ta = a + (b.r ? 0 : f * .18 * (1 - u) * q); } if (Y.depthAt(b, S.x + ox, S.y + oy, ta) > 9) { const q = overhead(b, a); if (q) { ox = q[0] + f * 4; oy = q[1] + 10; ta = a; } } }
    }
    else if (G.at === 'carry' && G.guard > 0) { const q = G.gdir, t2 = b.r ? a : (b.hw > b.hh ? Math.PI / 2 * q : 0), [sw, sh] = span(b, t2), x = q * (HALF + sw + 2), y = Math.min(-sh - 1, -17); snap = 7; if (Y.depthAt(b, S.x + x, S.y + y, t2) < 3) { ox = x; oy = y; ta = t2; } }      // he holds it out against an arrow
    else if (G.at === 'carry' && (S.slam.at === 'dive' || (S.slam.at === 'hit' && S.slam.t < .22))) { const [sw, sh] = span(b, a); snap = 14; if (Y.depthAt(b, S.x + f * (HALF + sw * .6), S.y - sh, a) < 4) { ox = f * (HALF + sw * .6); oy = -sh; } }
    const dx = ox - G.ox, dy = oy - G.oy, d = Math.sqrt(dx * dx + dy * dy); if (d > snap) { G.ox += dx / d * snap; G.oy += dy / d * snap; } else { G.ox = ox; G.oy = oy; } const q = near(G.a, ta), t = G.at === 'carry' ? .16 : 3; G.a += clamp(q, -t, t); if (b.r) { b.a += S.vx * STEP * .004; G.a = b.a; } b.a = G.a;
    b.x = S.x + G.ox; b.y = S.y + G.oy; Y.edges(b); if (G.at !== 'bash' && Y.depthAt(b, b.x, b.y, b.a) < 2) { G.lx = b.x; G.ly = b.y; } b.vx = S.vx; b.vy = S.ground ? 0 : S.vy; b.strain = 0;
  }
  function boxes(out) { const G = S.grab, b = held(); if (b && G.at === 'carry' && S.slam.at === 'dive') out.push({ id: S.slam.id, from: 'hero', move: 'slam', self: b.n, x0: Math.min(b.x0, S.x - 10), x1: Math.max(b.x1, S.x + 10), y0: S.y - 24, y1: Math.max(S.y, b.y1) + 13, dir: S.face, power: S.slam.power, pass: 0 }); if (G.at !== 'bash' || !G.hitting || !b) return; const f = S.face, far = Math.max(26, (b.x - S.x) * f + (b.x1 - b.x0) / 2); out.push({ id: G.id, from: 'hero', move: 'bash', self: b.n, x0: f > 0 ? S.x - 4 : S.x - far, x1: f > 0 ? S.x + far : S.x + 4, y0: Math.min(b.y0, S.y - 40), y1: S.y + 3, dir: f, power: Math.round((3 + 1.6 * G.w) * 10) / 10, pass: 0 }); }
  function pose(sp) {
    const G = S.grab, sl = S.slam.at; if (G.at === 'carry' && sl) return sl === 'dive' ? 'carry_slam_dive' : sl === 'hit' ? 'carry_slam_hit' : 'carry_slam_up'; switch (G.at) { case 'pull': return G.from === 'above' ? 'carry_idle' : 'pull'; case 'lift': return G.from === 'above' ? 'carry_idle' : 'lift'; case 'hurl': case 'after': return 'hurl'; case 'set': { const b = held(); return b && G.ty + (b.r || Math.min(b.hw, b.hh)) < S.y - 17 ? 'carry_idle' : 'set_down'; } case 'bash': return 'bash'; case 'carry': if (G.guard > 0 && S.ground && sp <= 10) return 'set_down'; return !S.ground ? (S.vy < 30 ? 'carry_jump' : 'carry_fall') : sp > 10 ? 'carry_run' : 'carry_idle'; } return null;
  }
  const guard = dir => { const G = S.grab; if (G.at === 'carry' && !S.slam.at) { G.guard = .3; G.gdir = dir; if (S.ground && Math.abs(S.vx) < 10) S.face = dir; } };
  return { guard, reset, filter, scale, place, boxes, pose, choose, can, held, release, weightOf };
}
if (typeof module !== 'undefined') module.exports = { makeGrab, GRAB, HANDS };
