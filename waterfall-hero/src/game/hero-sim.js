/* The hero's rules: running, jumping, sword, specials. Deterministic, 120 steps a second, no drawing and no sound.
   He never knows what he hits: he only puts out hit boxes (see SHARED-PLAN.md), sim.js offers them to the targets.
   hero-view.js reads S.state, S.frame, S.face, S.hand and S.blade from here and draws them. */
const DT = 1 / 120, LEFT = 1, RIGHT = 2, JUMP = 4, ATTACK = 8, SPECIAL = 16, DOWN = 64;

/* wind: wind-up, hit: the cut itself, chain: from here the next hit may start, end: back to rest (all seconds from the start of the move).
   From wind + hit on, running or jumping ends the follow-through. lunge: px a second forward while winding up and cutting.
   box: what the cut covers, x0 y0 x1 y1 from the feet, for a hero facing right. */
const MOVES = {
  swing1: { wind: .05, hit: .07, chain: .17, end: .30, lunge: 60, power: 1, box: [-14, -56, 41, -1], next: 'swing2' },
  swing2: { wind: .04, hit: .07, chain: .17, end: .30, lunge: 60, power: 1, box: [-10, -56, 41, -1], next: 'swing3' },
  swing3: { wind: .11, hit: .09, chain: .34, end: .46, lunge: 85, power: 3, box: [-16, -63, 51, 3], next: 'swing1' },
  air:    { wind: .03, hit: .10, chain: .20, end: .28, lunge: 0,  power: 2, box: [-36, -58, 38, 15], next: 'swing1' },
  throw:  { wind: .08, hit: .03, chain: .16, end: .32, lunge: 0,  power: 2 }
};
const COMBO_WAIT = .35, PRESS_KEPT = .18, HOLD_REPEATS = .22;      // after a swing the combo waits this long; a press counts this long; a held button repeats after this long

/* the flying blade: level, point first, like an arrow; x, y is the middle of the sword, GRIP behind it is where the hand takes it;
   it hits R before and behind, HIGH above and LOW below its middle (flat, but it still takes a stone lying on the ground).
   Speed follows the width of the view so that the whole round takes about 0.75 s upright and sideways. */
const BLADE = { R: 17, HIGH: 8, LOW: 12, HAND: 18, GRIP: 11, SPEED_PER_VIEW: 1.75, SLOWEST: 350, FASTEST: 680, GAP: .13, BEND: 10, GIVE_UP: 1.8, TAKEN_BEHIND: -7, TAKEN_IN_FRONT: 13 };

/* the ground slam: a second press of jump in the air (or Down). A small rise while the sword turns over, a blink at the top, then straight down through
   everything that can break, until something holds.
   LATE: whoever would land within this time meant his next jump, not a slam (a little more than the early press of the level, physics.buffer, so that one a bit too early does nothing, as ever). HOPPING: the same while he hops along, jump after jump.
   STILL: the same for a jump on the spot: nobody hurries to the next jump there, so "high up, then smash" has more time.
   EDGE: who walked off an edge and presses jump a bit too late wanted to jump: for this long it does nothing, as ever (Down does slam).
   RISE, HANG: seconds; UP: speed at the start of the rise (11 px high; who is still going up faster keeps his own speed). START, GAIN, FASTEST: the dive, px a second; an ordinary fall ends at 560.
   AIM, STEER: px a second to the side before and in the dive. FREE: from here jump or sword leave the kneeling, WALK: running does, END: he stands again by himself.
   POWER: from, to, one more for every so many pixels of fall. BOX: under him, from his feet. WAVE: seconds it runs, reach at the least, more for each power, height, strength close by and at its end as a share of the slam's */
const SLAM = { LATE: .16, HOPPING: .21, STILL: .11, EDGE: .22, WAIT: .16, RISE: .11, UP: 200, HANG: .07, START: 560, GAIN: 6000, FASTEST: 1040, AIM: 60, STEER: 22, FREE: .09, WALK: .2, END: .42,
  POWER: [3, 6, 50], BOX: [-10, -22, 10, 15], WAVE: { T: .12, R: 42, MORE: 17, HIGH: 17, NEAR: .62, FAR: .2 } };

/* every special is one entry here. input: its button. move: the entry of MOVES played by the hero, fired at the end of its wind-up.
   ready / fire / step / boxes / moved get the hero state S and the tools w of makeHero. */
const SPECIALS = [{
  name: 'blade', input: SPECIAL, move: 'throw',
  reset(S) { S.blade = { at: 'hand', x: 0, y: 0, was: 0, wasY: 0, dir: 1, t: 0, v: 0, id: 0, pass: 0 }; },
  ready: S => S.blade.at === 'hand',
  fire(S, w) {
    const v = w.view(), b = S.blade; Object.assign(b, { at: 'out', dir: S.face, x: S.x + S.face * 30, y: Math.round(S.y) - BLADE.HAND, t: 0, v: bladeSpeed(v), id: ++S.hitId, pass: 0 }); b.was = S.x; b.wasY = b.y;
    w.ev('throw', { x: b.x, y: b.y, dir: b.dir });
  },
  step(S, w) {
    const b = S.blade; if (b.at === 'hand') return; const v = w.view(), play = S.mode !== 'lost'; b.t += DT; b.was = b.x; b.wasY = b.y;
    const gone = () => (b.dir > 0 ? b.x - BLADE.R > v.x1 : b.x + BLADE.R < v.x0) || b.t > BLADE.GIVE_UP, away = () => { b.at = 'away'; b.t = 0; w.ev('bladeout', { x: b.x, y: b.y, dir: b.dir }); };
    const hx = S.x + b.dir * (S.face === b.dir ? BLADE.TAKEN_BEHIND : BLADE.TAKEN_IN_FRONT), hy = S.y - BLADE.HAND;
    if (b.at === 'out') { b.x += b.dir * b.v * DT; if (gone()) away(); }
    else if (b.at === 'away') {                                     // out of the picture; waits there while the hero is in the water
      if (b.t < BLADE.GAP || !play) return;
      b.at = 'back'; b.t = 0; b.v = bladeSpeed(v); b.x = b.was = b.dir > 0 ? v.x0 - BLADE.R : v.x1 + BLADE.R; b.y = b.wasY = Math.max(hy - BLADE.BEND, Math.min(hy + BLADE.BEND, b.y)); b.id = ++S.hitId; b.pass = 1;
      w.ev('bladein', { x: b.x, y: b.y, dir: b.dir });
    } else if (b.at === 'back') {
      b.x += b.dir * b.v * DT; if (!play) { if (gone()) away(); return; }
      const left = (hx - b.x) * b.dir, time = left / Math.max(120, b.v - S.vx * b.dir), most = b.v * .7 * DT;
      b.y += Math.max(-most, Math.min(most, (hy - b.y) * Math.min(1, DT * 1.6 / Math.max(.02, time))));      // a gentle bend towards the hand
      if (left < 9 || b.t > BLADE.GIVE_UP) { b.at = 'home'; b.t = 0; }
    } else {                                                        // the last few pixels: straight into the hand, wherever it is
      if (!play) { b.at = 'back'; return; }
      const dx = hx - b.x, dy = hy - b.y, d = Math.hypot(dx, dy), stp = Math.max(420, b.v) * DT * (1 + b.t * 4);
      if (d <= stp + 3) { b.x = hx; b.y = hy; b.at = 'hand'; S.catchT = 0; S.catchBack = S.face === b.dir; if (S.act === 'throw') S.act = null; w.ev('catch', { x: hx, y: hy, dir: b.dir, behind: S.catchBack }); }
      else { b.x += dx / d * stp; b.y += dy / d * stp; }
    }
  },
  boxes(S, out) { const b = S.blade; if (b.at === 'hand' || b.at === 'away') return; out.push({ id: b.id, from: 'hero', move: 'blade', x0: Math.min(b.x, b.was) - BLADE.R, x1: Math.max(b.x, b.was) + BLADE.R, y0: Math.min(b.y, b.wasY) - BLADE.HIGH, y1: Math.max(b.y, b.wasY) + BLADE.LOW, dir: b.dir, power: MOVES.throw.power, pass: b.pass }); },
  moved(S) { if (S.blade.at !== 'hand') { S.blade.at = 'away'; S.blade.t = 0; } }            // he was put back at a lantern: the blade comes in from the edge there
}, {
  name: 'slam', input: 0,                                           // no button of its own: see slamStart in makeHero
  reset(S) { S.slam = { at: '', t: 0, want: 0, hop: 0, calm: 0, sunk: 0, v: 0, top: 0, y0: 0, id: 0, wave: 0, power: 0, through: 0, wt: 9, x: 0, y: 0, r: 0, l: 0, rr: 0 }; },
  ready: () => false, fire() { },
  step(S) { const q = S.slam; q.t += DT; q.wt += DT; q.calm = Math.max(0, q.calm - DT);      // calm: a mushroom has just thrown him, and a press a bit late was meant for that
    if (S.mode !== 'play' && S.mode !== 'end') { if (q.at === 'dive') q.sunk = 1; q.at = ''; } },
  boxes(S, out) {
    const q = S.slam, [a, b, c, d] = SLAM.BOX, W = SLAM.WAVE; if (q.at === 'dive') out.push({ id: q.id, from: 'hero', move: 'slam', x0: S.x + a, x1: S.x + c, y0: S.y + b, y1: S.y + d, dir: S.face, power: q.power, pass: 0 });
    if (q.wave && q.wt < W.T) {                                     // two fronts run out from the place where he struck, and get weaker
      const r = q.r * Math.min(1, (q.wt + DT) / W.T), p = Math.round(q.power * (W.NEAR + (W.FAR - W.NEAR) * r / q.r) * 10) / 10;
      for (const [f, far] of [[-1, q.l], [1, q.rr]]) { const e = Math.min(r, far); if (e > 2) out.push({ id: q.wave, from: 'hero', move: 'slamwave', x0: f < 0 ? q.x - e : q.x + Math.max(0, r - 30), x1: f < 0 ? q.x - Math.max(0, r - 30) : q.x + e, y0: q.y - W.HIGH, y1: q.y + 4, dir: f, power: p, pass: 0 }); }
    }
  },
  moved(S) { S.slam.at = ''; S.slam.sunk = 0; S.slam.want = 0; S.slam.wave = 0; }
}];
const bladeSpeed = v => Math.max(BLADE.SLOWEST, Math.min(BLADE.FASTEST, (v.x1 - v.x0) * BLADE.SPEED_PER_VIEW));

/* one line per pose: ms per frame (px: pixels run per frame), and for each frame the sword hand from the feet, facing right:
   [x, y, direction of the sword, 1 = sword behind the body].  Directions: 0 forward, 4 up, 8 back, 12 down, in sixteenths of a turn. */
const POSES = {
  idle: { ms: [460, 150, 430, 150, 380, 110, 440, 150, 460, 150, 430, 150, 120, 70, 80, 60, 60, 60, 300], loop: 1, hand: [[-12, -20, 5, 1], [-12, -20, 5, 1], [-12, -21, 5, 1], [-12, -20, 5, 1], [-12, -20, 5, 1], [-12, -20, 5, 1], [-12, -21, 5, 1], [-12, -20, 5, 1], [-12, -20, 5, 1], [-12, -20, 5, 1], [-12, -21, 5, 1], [-12, -20, 5, 1], [-13, -19, 6, 1], [-12, -20, 6, 1], [-12, -22, 5, 1], [-12, -21, 5, 1], [-12, -21, 5, 1], [-12, -21, 5, 1], [-12, -21, 5, 1]] },
  run: { px: 8, loop: 1, hand: [[-12, -16, 9, 1], [-12, -14, 9, 1], [-11, -16, 9, 1], [-10, -18, 9, 1], [-9, -15, 9, 1], [-10, -14, 9, 1], [-11, -16, 9, 1], [-12, -18, 9, 1]] },
  turn: { ms: [70], hand: [[-16, -15, 9, 1]] },
  jump: { ms: [50, 90], hand: [[-13, -18, 10, 1], [-14, -19, 10, 1]] },
  apex: { ms: [90], hand: [[-15, -24, 8, 1]] },
  fall: { ms: [90, 90], loop: 1, hand: [[-14, -30, 7, 1], [-14, -31, 7, 1]] },
  land: { ms: [60, 70], hand: [[-13, -12, 9, 1], [-15, -15, 9, 1]] },
  slam: { ms: [90, 90, 90], hand: [[-13, -17, 6, 1], [-13, -17, 6, 1], [-14, -15, 7, 1]] },
  swing1: { ms: [50, 28, 20, 22, 70, 110], hits: [1, 2, 3], hand: [[-21, -26, 7, 1], [3, -30, 3, 1], [14, -21, 1, 0], [15, -13, 15, 0], [14, -11, 15, 0], [5, -13, 15, 0]] },
  swing2: { ms: [40, 23, 23, 24, 80, 110], hits: [1, 2, 3], hand: [[-17, -13, 9, 1], [12, -14, 15, 0], [14, -24, 2, 0], [5, -33, 3, 1], [-1, -35, 5, 1], [-10, -26, 5, 1]] },
  swing3: { ms: [60, 50, 40, 25, 25, 140, 120], hits: [2, 3, 4], hand: [[-9, -35, 5, 1], [-18, -33, 8, 1], [3, -34, 5, 1], [17, -20, 1, 0], [19, -11, 15, 0], [19, -11, 15, 0], [6, -13, 15, 0]] },
  air: { ms: [30, 25, 25, 25, 25, 150], hits: [1, 2, 3, 4], hand: [[-17, -29, 7, 1], [1, -34, 3, 1], [10, -21, 15, 0], [-6, -14, 11, 0], [-15, -20, 9, 1], [-16, -23, 8, 1]] },
  throw: { ms: [45, 35, 50, 190], hits: [2], hand: [[-20, -18, 0, 0], [-26, -18, 0, 0], [20, -18, 0, 0], [18, -11, 0, 0]] },
  throw_air: { ms: [45, 35, 50, 190], hits: [2], hand: [[-17, -22, 0, 0], [-22, -22, 0, 0], [15, -22, 0, 0], [12, -16, 0, 0]] },
  catch: { ms: [50, 55, 55, 70], hand: [[-18, -18, 0, 0], [8, -18, 1, 0], [3, -31, 3, 1], [-10, -24, 5, 1]] },
  catch_front: { ms: [50, 55, 55, 70], hand: [[-3, -18, 8, 1], [-23, -18, 7, 1], [-15, -24, 7, 1], [-11, -21, 6, 1]] },
  victory: { ms: [120, 120, 420, 420], hand: [[1, -15, 0, 0], [0, -33, 3, 1], [-6, -34, 4, 1], [-6, -35, 4, 1]] },
  look: { ms: [300, 500], loop: 1, hand: [[-8, -13, 15, 0], [-8, -13, 15, 0]] },
  catch_run: { px: 8, loop: 1, hand: [[8, -18, 1, 0], [8, -16, 1, 0], [8, -18, 1, 0], [8, -20, 1, 0], [8, -18, 1, 0], [8, -16, 1, 0], [8, -18, 1, 0], [8, -20, 1, 0]] },
  catch_air: { ms: [50, 55, 55, 70], hand: [[-16, -20, 0, 0], [7, -21, 1, 0], [2, -34, 3, 1], [-10, -26, 5, 1]] },
  catch_front_air: { ms: [50, 55, 55, 70], hand: [[-1, -21, 8, 1], [-20, -21, 7, 1], [-12, -27, 7, 1], [-11, -23, 6, 1]] },
  back: { ms: [200, 110, 90, 90, 160], hand: [[-13, -9, 9, 1], [-14, -13, 9, 1], [-15, -16, 9, 1], [-16, -17, 9, 1], [-11, -21, 5, 1]] },
  pull: { ms: [120, 90, 90], hand: [[4, -4, 0, 0], [3, -6, 0, 0], [3, -7, 0, 0]] },
  lift: { ms: [60, 60, 70], hand: [[5, -11, 0, 0], [4, -22, 0, 0], [-7, -31, 0, 0]] },
  carry_idle: { ms: [420, 160, 400, 160], loop: 1, hand: [[-8, -32, 0, 0], [-8, -32, 0, 0], [-8, -33, 0, 0], [-8, -32, 0, 0]] },
  carry_run: { px: 8, loop: 1, hand: [[-8, -32, 0, 0], [-8, -31, 0, 0], [-8, -32, 0, 0], [-8, -34, 0, 0], [-8, -32, 0, 0], [-8, -31, 0, 0], [-8, -32, 0, 0], [-8, -34, 0, 0]] },
  carry_jump: { ms: [90], hand: [[-8, -34, 0, 0]] },
  carry_fall: { ms: [90], hand: [[-8, -34, 0, 0]] },
  hurl: { ms: [60, 50, 150], hand: [[-15, -32, 0, 0], [10, -24, 0, 0], [8, -14, 0, 0]] },
  set_down: { ms: [70, 80, 90], hand: [[4, -24, 0, 0], [6, -6, 0, 0], [2, -10, 0, 0]] },
  bash: { ms: [70, 45, 130, 110], hand: [[-12, -34, 0, 0], [2, -26, 0, 0], [10, -6, 0, 0], [0, -12, 0, 0]] },
  reach: { ms: [70, 200], hand: [[-16, -16, 0, 0], [-20, -18, 0, 0]] },
  reach_front: { ms: [70, 200], hand: [[-1, -16, 0, 0], [-1, -18, 0, 0]] },
  stop: { ms: [60, 60], hand: [[-19, -15, 9, 1], [-16, -19, 7, 1]] },
  ready: { ms: [50, 50], hand: [[5, -19, 2, 0], [-10, -24, 4, 1]] },
  hurt: { ms: [120], hand: [[-20, -16, 9, 1]] },
  kneel: { ms: [120, 260, 400], hand: [[-17, -14, 9, 1], [2, -13, 14, 0], [2, -13, 14, 0]] },
  slam_up: { ms: [40, 35, 35], hand: [[-1, -33, 3, 1], [7, -29, 1, 0], [8, -30, 13, 0]] },
  slam_top: { ms: [35, 35], hand: [[8, -32, 12, 0], [7, -33, 12, 0]] },
  slam_dive: { ms: [40, 40], loop: 1, hand: [[8, -20, 12, 0], [8, -20, 12, 0]] },
  slam_hit: { ms: [50, 90, 110, 60], hand: [[9, -9, 12, 0], [9, -10, 12, 0], [9, -11, 12, 0], [9, -14, 12, 0]] },
  slam_out: { ms: [60, 50], hand: [[9, -18, 12, 0], [5, -19, 2, 0]] },
  carry_slam_up: { ms: [60, 90], hand: [[-8, -34, 0, 0], [-10, -36, 0, 0]] },
  carry_slam_dive: { ms: [40, 40], loop: 1, hand: [[4, -16, 0, 0], [4, -16, 0, 0]] },
  carry_slam_hit: { ms: [60, 160, 100], hand: [[10, -6, 0, 0], [10, -6, 0, 0], [0, -12, 0, 0]] }
};
const CATCH_SHOWN = .23, BACK_SHOWN = .65;                          // seconds: the flourish after a catch; getting up at a lantern
const SLAM_OUT = .31;                                               // from here he pulls the sword out of the ground
const LAND_HARD = 480;                                              // faster than any jump on level ground (463): he came from higher up

function makeHero(w) {
  const { S, P, LV, blocked, support, sup, surface, ev, through } = w, HALF = P.body_w / 2, BH = P.body_h, V0 = Math.sqrt(2 * P.g_up * P.jump_height);
  function reset() {
    Object.assign(S, { face: 1, ground: true, coyote: 0, buffer: 0, jumping: false, cut: false, prevIn: 0, airT: 0, landV: 0, landT: 9, turnT: 9, jumpT: 9, backT: 9, doneT: 9, doneOf: '', stopT: 9, stillT: 0, moveT: 0, jumps: 0,
      act: null, actT: 0, actId: 0, hitId: 0, next: 'swing1', comboT: 0, atkBuf: 0, atkHeld: 0, spBuf: 0, special: -1, fired: false, catchT: 9, catchBack: true, state: 'idle', stateT: 0, frame: 0, runP: 0, topY: 0, hand: { x: 0, y: 0, dir: 14, behind: 0 } });
    for (const q of SPECIALS) q.reset(S);
  }
  const armed = () => S.blade.at === 'hand';
  function begin(name, dir) {
    const m = MOVES[name]; if (dir) S.face = dir; S.act = name; S.actT = 0; S.actId = ++S.hitId; S.fired = false; S.next = m.next || 'swing1'; S.comboT = m.end + COMBO_WAIT; S.atkBuf = 0; S.slam.at = '';
  }
  /* ---- the ground slam ---- */
  /* would he land within SLAM.LATE, going on as he does or letting go? */
  function soon(dir) {
    const late = S.slam.hop ? SLAM.HOPPING : dir || S.landT < S.airT + .12 ? SLAM.LATE : SLAM.STILL;
    for (const d of dir ? [dir, 0] : [0]) {
      let x = S.x, y = S.y, vx = S.vx, vy = S.vy; for (let t = 0; t < late; t += DT) {
        const goal = d * P.run; vx = vx < goal ? Math.min(goal, vx + P.air_accel * DT) : Math.max(goal, vx - P.air_accel * DT);
        if (!blocked(Math.floor(x + vx * DT + .5), Math.floor(y))) x += vx * DT; else if (vy >= 0 && !blocked(Math.floor(x + vx * DT + .5), Math.floor(y) - P.air_step)) return true;
        const g = vy < 0 ? P.g_up : P.g_down, ny = y + vy * DT + .5 * g * DT * DT; vy = Math.min(P.fall_max, vy + g * DT); if (ny >= y && support(x, Math.floor(y), ny, S.t + t)) return true; y = ny;
      }
    } return false;
  }
  function slamStart() {
    const q = S.slam; Object.assign(q, { at: 'rise', t: 0, want: 0, v: Math.max(SLAM.UP, -S.vy), top: S.y, y0: S.topY, id: ++S.hitId, wave: 0, power: SLAM.POWER[0], through: 0, sunk: 0 });
    S.act = null; S.comboT = S.atkBuf = S.spBuf = S.buffer = S.coyote = 0; S.jumping = false; S.catchT = 9; ev('slamup', { dir: S.face, armed: armed() });
  }
  const diving = () => S.slam.at === 'rise' || S.slam.at === 'hang' || S.slam.at === 'dive', stuck = () => S.slam.at === 'hit' && S.slam.t < SLAM.FREE;
  const force = y => { const [a, b, per] = SLAM.POWER; return Math.round(Math.min(b, a + Math.max(0, y - S.slam.y0) / per) * 10) / 10; };
  /* down to ny: what can break gives way, the first thing that holds ends it */
  function crash(ny) {
    const q = S.slam; q.power = force(ny);
    for (let i = 0; i < 12; i++) {
      if (!support(S.x, Math.floor(S.y), ny, S.t + DT)) { S.y = ny; return; }
      const y = sup[0], kind = sup[1], n = sup[2], how = i < 11 ? through(kind, n, S.x, y, q) : 0; S.y = y;      // how: 0 it holds, 1 it gives way, 2 it throws him up again
      if (how === 1) { q.through++; continue; }
      S.kind = kind; S.standing = n; if (how === 2) { q.at = ''; const v = S.vy; land(v, 1); return; }
      return struck();
    }
  }
  function struck() {
    const q = S.slam, W = SLAM.WAVE, R = W.R + W.MORE * (q.power - SLAM.POWER[0]); S.ground = true; S.vy = S.vx = 0; S.landV = 0; S.landT = 9; S.foot = S.y; S.topY = S.y; q.at = 'hit'; q.t = 0;
    Object.assign(q, { wave: ++S.hitId, wt: 0, x: S.x, y: S.y, r: R }); const far = f => { let r = 0; for (; r < R; r += 4) { const x = Math.floor(S.x + f * (r + 4) + .5); if (blocked(x, Math.floor(S.y) - 12)) break; } return Math.min(R, r + 8); }; q.l = far(-1); q.rr = far(1);      // rock stops the wave
    ev('slam', { x: S.x, y: S.y, dir: S.face, power: q.power, drop: Math.round(S.y - q.y0), surface: surface(), kind: S.kind, n: S.standing, r: Math.round(R), through: q.through, armed: armed() });
  }

  /* start, chain and end the sword moves */
  function act(input, dir) {
    const atk = input & ATTACK, pr = input & ~S.prevIn; S.atkBuf = pr & ATTACK ? PRESS_KEPT : Math.max(0, S.atkBuf - DT); S.atkHeld = atk ? S.atkHeld + DT : 0;
    S.comboT = Math.max(0, S.comboT - DT); S.catchT += DT; let m = S.act && MOVES[S.act];
    if (diving() || stuck()) return; SPECIALS.forEach((q, i) => { if (pr & q.input) { S.spBuf = PRESS_KEPT; S.special = i; } }); if (!pr) S.spBuf = Math.max(0, S.spBuf - DT);
    if (S.act) {
      S.actT += DT; const cut = m.wind + m.hit;
      if (S.actT >= m.wind && !S.fired) { S.fired = true; if (S.act === 'throw') SPECIALS[S.special].fire(S, w); else ev('swing', { move: S.act, dir: S.face }); }
      if (S.actT >= m.end || (S.actT >= cut + .05 && dir && S.ground && S.act !== 'air') || (S.act === 'air' && S.ground && S.actT >= cut)) { S.doneT = 0; S.doneOf = S.act; S.act = null; m = null; }
    }
    if (S.mode !== 'play') return; const free = !S.act || S.actT >= m.chain;
    if (S.spBuf > 0 && SPECIALS[S.special].ready(S) && (!S.act || S.actT >= m.wind + m.hit)) { S.spBuf = 0; begin(SPECIALS[S.special].move, dir); S.comboT = 0; }
    else if (free && armed() && (S.atkBuf > 0 || S.atkHeld > HOLD_REPEATS)) begin(!S.ground ? 'air' : S.comboT > 0 ? S.next : 'swing1', dir);
  }
  function land(v, slam) {
    S.ground = true; S.vy = 0; S.landV = v; S.landT = 0; S.jumping = false; S.foot = S.y;
    ev('land', Object.assign({ v, surface: surface(), kind: S.kind, n: S.standing }, slam ? { slam } : null));
  }
  function move(input, scale) {
    const left = input & LEFT, right = input & RIGHT, dir = right && !left ? 1 : left && !right ? -1 : 0;
    const press = (input & JUMP) && !(S.prevIn & JUMP), hold = input & JUMP;
    act(input, dir); const m = S.act && MOVES[S.act], busy = m && S.actT < m.wind + m.hit;
    const q = S.slam, held = stuck(); if (S.ground) S.topY = S.y; else if (S.vy < 0) S.topY = S.y;
    S.buffer = press ? P.buffer : held ? S.buffer : Math.max(0, S.buffer - DT);
    S.coyote = S.ground ? P.coyote : Math.max(0, S.coyote - DT);
    // a second press in the air, unless the ground is near: then it was an early press for the next jump. A cut that is under way is finished first
    const down = input & DOWN && !(S.prevIn & DOWN); q.want = Math.max(0, q.want - DT); if (S.ground) q.want = 0;
    else if (S.mode === 'play' && !diving() && (down || (press && S.coyote <= 0 && q.calm <= 0 && (S.jumping || S.airT > SLAM.EDGE) && !soon(dir)))) q.want = SLAM.WAIT;
    if (q.want > 0 && !busy) slamStart();
    if (q.at === 'rise' && q.t >= SLAM.RISE) { q.at = 'hang'; q.t = 0; S.vy = 0; q.y0 = Math.min(q.y0, S.y); ev('slamtop', { dir: S.face, armed: armed() }); }
    if (q.at === 'hang' && q.t >= SLAM.HANG) { q.at = 'dive'; q.t = 0; q.top = S.y; S.vy = SLAM.START; ev('slamdive', { dir: S.face }); }
    if (q.at === 'hit' && (!S.ground || q.t >= SLAM.END || (q.t >= SLAM.WALK && dir))) { if (S.ground && !dir) { S.doneT = 0; S.doneOf = 'swing3'; } q.at = ''; }
    const air0 = diving();
    if (dir && dir !== S.face && !(busy && S.actT >= m.wind) && q.at !== 'dive' && q.at !== 'hit') { if (S.ground && Math.abs(S.vx) > 40) { S.turnT = 0; ev('turn', { surface: surface() }); } S.face = dir; }

    // run; a swing on the ground steps forward and keeps most of the speed of a run
    let goal = dir * P.run * (scale || 1), acc = S.ground ? (dir ? P.run_accel : P.stop) : P.air_accel;
    if (busy && S.ground) { const on = dir === S.face ? P.run * .7 : 0; goal = S.face * (dir === -S.face ? 0 : Math.max(m.lunge, on)); acc = 2400; }
    if (air0) { goal = dir * (q.at === 'dive' ? SLAM.STEER : SLAM.AIM); acc = 1500; } else if (q.at === 'hit') { goal = 0; acc = 4000; }
    S.vx = S.vx < goal ? Math.min(goal, S.vx + acc * DT) : Math.max(goal, S.vx - acc * DT);

    // jump
    if (S.buffer > 0 && !held && !air0 && (S.ground || S.coyote > 0)) {
      S.buffer = 0; q.at = ''; S.coyote = 0; const sf = surface(); if (!busy) S.act = null;
      q.hop = S.landT < .12 && dir ? 1 : 0; S.ground = false; S.vy = -V0; S.jumping = true; S.cut = false; S.jumpT = 0; S.airT = 0; S.jumps++; ev('jump', { surface: sf });
    }

    // air that lifts or water that presses
    let air = 0, lift = 0, wind = null;
    for (const q of LV.wind) if (S.x + HALF > q.x0 && S.x - HALF < q.x1 && S.y > q.y0 && S.y - BH < q.y1) { air = q.ay; lift = q.vmax || 0; wind = q; }
    if (wind !== S.wind) { if (wind) ev(wind.kind === 'fall' ? 'underfall' : 'updraft'); S.wind = wind; }
    if (wind && wind.kind === 'fall') S.wet = 1;

    if (S.ground && S.kind === 5) { const L = LV.logs[S.standing]; S.x += w.logX(L, S.t + DT) - w.logX(L, S.t); }

    // sideways
    const nx = S.x + S.vx * DT, xi = Math.floor(nx + .5), yi = Math.floor(S.y);
    if (S.ground && S.vx && (!dir || busy) && !support(nx, S.y - P.step_up, S.y + P.snap_down, S.t + DT)) S.vx = 0;      // stopping or swinging never carries him over an edge
    else if (blocked(xi, yi)) {
      let ok = false; const up = S.ground ? P.step_up : S.vy >= 0 && !air0 ? P.air_step : 0;
      for (let s = 1; s <= up; s++) if (!blocked(xi, yi - s)) { S.y = yi - s; ok = true; break; }
      if (ok) S.x = nx; else S.vx = 0;
    } else S.x = nx;

    // up and down
    if (S.ground) {
      const on = support(S.x, S.y - 3, S.y + P.snap_down, S.t + DT) && (sup[0] >= S.y || !blocked(Math.floor(S.x + .5), sup[0]));      // a ledge may rise a little under his feet
      if (on || support(S.x, S.y - .01, S.y + P.snap_down, S.t + DT)) { S.y = sup[0]; S.kind = sup[1]; S.standing = sup[2]; S.foot = S.y; }
      else { S.ground = false; S.vy = 0; S.airT = 0; }
    }
    if (!S.ground) {
      S.airT += DT;
      if (S.jumping && !S.cut && !hold && S.vy < 0) { S.vy *= P.jump_cut; S.cut = true; }
      if (air0) { air = 0; S.vy = q.at === 'rise' ? -q.v * (1 - q.t / SLAM.RISE) : q.at === 'hang' ? 0 : Math.min(SLAM.FASTEST, S.vy + SLAM.GAIN * DT); }
      const g = air0 ? 0 : (S.vy < 0 ? P.g_up : P.g_down) + air; let ny = S.y + S.vy * DT + .5 * g * DT * DT;
      if (!air0) S.vy = Math.min(P.fall_max, S.vy + g * DT);
      if (air < 0 && S.vy < -lift) S.vy = S.vy < -lift - 1 ? Math.min(-lift, S.vy + 2 * P.g_up * DT) : -lift;
      if (ny < S.y) {
        const x2 = Math.floor(S.x + .5), y2 = Math.floor(ny);
        if (blocked(x2, y2)) {
          let slid = 0; for (const d of [1, -1, 2, -2, 3, -3, 4, -4]) if (!blocked(x2 + d, y2)) { slid = d; break; }   // slip round a corner
          if (slid) { S.x += slid; S.y = ny; } else { if (S.vy < -60) ev('bump'); S.vy = 0; }
        } else S.y = ny;
      } else if (q.at === 'dive') crash(ny); else if (q.at === 'hang' || q.at === 'rise') S.y = ny;
      else if (support(S.x, Math.floor(S.y), ny, S.t + DT)) { const v = S.vy; S.y = sup[0]; S.kind = sup[1]; S.standing = sup[2]; land(v); }
      else S.y = ny;
    }
    S.stillT = S.ground && !dir && !S.act && Math.abs(S.vx) < 1 ? S.stillT + DT : 0;
    S.moveT = S.ground && Math.abs(S.vx) > 20 ? S.moveT + DT : 0;
    S.prevIn = input;
  }
  /* specials fly on in every mode; then the pose for the drawing */
  function after() {
    for (const q of SPECIALS) q.step(S, w); S.landT += DT; S.turnT += DT; S.jumpT += DT; S.backT += DT; S.doneT += DT;
    const sp = Math.abs(S.vx); S.stopT = S.ground && sp > 60 ? 0 : S.stopT + DT; const name = pick(sp), po = POSES[name], was = S.state; if (name !== S.state) { S.state = name; S.stateT = 0; if (po.px && !POSES[was].px) S.runP = 1; } else S.stateT += DT;
    if (S.act && (name === S.act || name === 'throw_air')) S.stateT = S.actT; if (name.startsWith('slam_')) S.stateT = S.slam.t - (name === 'slam_out' ? SLAM_OUT : 0);
    if (name.startsWith('catch')) S.stateT = S.catchT; if (name === 'back') S.stateT = S.backT;
    if (po.px) { S.runP += sp * DT / po.px; S.frame = Math.floor(S.runP) % po.hand.length; } else S.frame = frameAt(po, S.stateT);
    const h = po.hand[S.frame]; S.hand.x = S.x + S.face * h[0]; S.hand.y = S.y + h[1]; S.hand.dir = h[2]; S.hand.behind = h[3];
  }
  function pick(sp) {
    const s = S.slam.at; if (s) return s === 'rise' ? 'slam_up' : s === 'hang' ? 'slam_top' : s === 'dive' ? 'slam_dive' : S.slam.t < SLAM_OUT ? 'slam_hit' : 'slam_out'; if (S.slam.sunk && S.mode === 'lost') return 'slam_dive';
    if (S.act) return S.act === 'throw' && !S.ground ? 'throw_air' : S.act;
    if (S.catchT < CATCH_SHOWN) { if (S.ground && sp > 20) { if (S.catchT < .16) return 'catch_run'; } else return (S.catchBack ? 'catch' : 'catch_front') + (S.ground ? '' : '_air'); }
    if (S.backT < BACK_SHOWN && S.ground && sp < 5) return 'back';
    if (!S.ground) return S.vy < -110 || S.jumpT < .05 ? 'jump' : S.vy < 130 ? 'apex' : 'fall';
    if (S.mode === 'end' && sp < 2 && S.modeT > 2.4 && S.modeT < 7) return 'victory';
    if (S.mode === 'end' && sp < 2 && (S.modeT > 7 || S.modeT > .4)) return 'look';
    if (S.landV > LAND_HARD && S.landT < (sp > 20 ? .09 : .26)) return 'slam';
    if (S.landV > 250 && S.landT < (sp > 20 ? .04 : .13)) return 'land';
    if (S.turnT < .07) return 'turn';
    if (sp > 10) return 'run';
    const b = S.blade.at; if (b === 'back' || b === 'home') return S.face === S.blade.dir ? 'reach' : 'reach_front';      // the hand is there before the blade
    if (b === 'hand' && S.doneT < .1 && (S.doneOf === 'swing1' || S.doneOf === 'swing3')) return 'ready';                // the blade goes back to its place in two steps
    return S.stopT < .22 ? 'stop' : 'idle';
  }
  function boxes(out) {
    const m = S.act && MOVES[S.act]; if (m && m.box && S.actT >= m.wind && S.actT < m.wind + m.hit) { const [a, b, c, d] = m.box, f = S.face; out.push({ id: S.actId, from: 'hero', move: S.act, x0: S.x + (f > 0 ? a : -c), x1: S.x + (f > 0 ? c : -a), y0: S.y + b, y1: S.y + d, dir: f, power: m.power, pass: 0 }); }
    for (const q of SPECIALS) q.boxes(S, out);
  }
  function placed() { S.act = null; S.atkBuf = S.spBuf = S.comboT = 0; S.catchT = 9; S.backT = 0; for (const q of SPECIALS) q.moved(S); }       // put somewhere else: back at a lantern
  const KEYS = ['face', 'ground', 'coyote', 'buffer', 'jumping', 'cut', 'prevIn', 'airT', 'landV', 'landT', 'turnT', 'jumpT', 'backT', 'doneT', 'doneOf', 'stopT', 'stillT', 'moveT', 'jumps', 'act', 'actT', 'actId', 'hitId', 'next', 'comboT', 'atkBuf', 'atkHeld', 'spBuf', 'special', 'fired', 'catchT', 'catchBack', 'state', 'stateT', 'frame', 'runP', 'topY'];
  return { reset, move, after, boxes, placed, KEYS };
}
function frameAt(po, t) { const all = po.total || (po.total = po.ms.reduce((a, b) => a + b, 0)); let q = t * 1000; if (po.loop) q %= all; for (let i = 0; i < po.ms.length; i++) { q -= po.ms[i]; if (q < 0) return i; } return po.ms.length - 1; }
if (typeof module !== 'undefined') module.exports = { makeHero, MOVES, SPECIALS, BLADE, SLAM, POSES, DT, LEFT, RIGHT, JUMP, ATTACK, SPECIAL, DOWN };
