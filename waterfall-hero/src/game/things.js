/* The catalogue of the living world and how each thing answers: one entry per thing, the rules belong to the material (bodies.js).
   makeWorld puts the things of a level into the simulation: every one of them is a target as described in SHARED-PLAN.md.
   Sizes may be overridden by the artwork (things.json: col, r, pieces), so picture and body always agree. */
const KINDS = {
  /* box [w, h] or ball r | hp: sword strength it takes (1 light, 3 heavy counts 9) | brk: speed at which a hard collision breaks it (0 never)
     run: what happens when he runs into it: climb (he steps onto it), shove (it gives way), push (heavy, it holds him back a little) | solid: he cannot walk through
     sp: sprites, one is chosen by v | ghost: nothing collides with it, it only answers hits | grab: can be lifted | state: sprite endings as it cracks */
  slab48: { box: [48, 10], mat: 'stone', hp: 7, brk: 330, run: 'climb', grab: 1, stand: 1, state: ['', '_chip', '_crack'] },
  slab28: { box: [28, 10], mat: 'stone', hp: 6, brk: 330, run: 'climb', grab: 1, stand: 1, state: ['', '_chip', '_crack'] },
  half:   { box: [24, 10], mat: 'stone', hp: 5, brk: 350, run: 'climb', grab: 1, stand: 1, piece: 1 },
  post:   { box: [7, 26], mat: 'stone', hp: 5, brk: 320, run: 'shove', grab: 1, stand: 1, state: ['', '', '_crack'] },
  rock12: { r: 6, mat: 'stone', hp: 6, brk: 470, run: 'shove', grab: 1, stand: 1, rooted: -1, sp: ['rock12_a', 'rock12_b', 'rock12_c'] },
  rock20: { r: 10, mat: 'stone', hp: 9, brk: 420, run: 'shove', grab: 1, stand: 1, rooted: -3, sp: ['rock20_a', 'rock20_b', 'rock20_c'], state: ['', '', '_crack'] },
  rock34: { r: 17, mat: 'stone', hp: 18, brk: 400, run: 'push', solid: 1, grab: 1, stand: 1, rooted: -5, sp: ['rock34_a', 'rock34_b'], state: ['', '', '_crack'] },
  lump:   { r: 8, mat: 'stone', hp: 5, brk: 430, run: 'shove', grab: 1, stand: 1, piece: 1 },
  chunk:  { r: 4, mat: 'stone', hp: 3, brk: 480, run: 'kick', grab: 1, piece: 1 },
  raft44: { box: [44, 7], mat: 'wood', hp: 6, brk: 430, run: 'climb', grab: 1, stand: 1, state: ['', '', '_crack'] },
  board:  { box: [22, 7], mat: 'wood', hp: 4, brk: 430, run: 'climb', grab: 1, stand: 1, piece: 1 },
  plank:  { box: [10, 3], mat: 'wood', hp: 2, brk: 480, run: 'kick', grab: 1, piece: 1, sp: ['bplank_a', 'bplank_b', 'bplank_c'] },
  log:    { box: [44, 8], mat: 'wood', hp: 5, brk: 560, run: 'climb', grab: 1, stand: 1 },
  logend: { box: [22, 8], mat: 'wood', hp: 4, brk: 560, run: 'climb', grab: 1, stand: 1, piece: 1 },
  round:  { r: 4.5, mat: 'wood', hp: 3, brk: 540, run: 'shove', grab: 1, piece: 1, sp: ['log_round_a', 'log_round_b'] },
  stick:  { box: [14, 3], mat: 'wood', hp: 1, brk: 560, run: 'kick', grab: 1, piece: 1, sp: ['branch_a', 'branch_b', 'branch_c'] },
  trunk:  { box: [8, 54], mid: [0, -6], mat: 'wood', mass: 380, hp: 5, brk: 620, run: 'climb', grab: 1, stand: 1, sp: ['pine_fell'] },
  pulled: { box: [9, 60], mid: [0, -4], mat: 'wood', mass: 430, hp: 6, brk: 620, run: 'climb', grab: 1, stand: 1, sp: ['pine_pulled'] },
  burnt:  { box: [6, 42], mid: [0, -1], mat: 'wood', mass: 160, hp: 2, brk: 260, run: 'climb', grab: 1, stand: 1, sp: ['pine_burnt'] },
  roots:  { r: 8, mat: 'wood', hp: 4, brk: 560, run: 'shove', grab: 1, piece: 1, sp: ['rootball'] },
  pine:   { box: [8, 60], foot: 1, mat: 'wood', hp: 5, ghost: 1, fixed: 1, grab: 1, hitbox: [-12, -60, 12, 0], state: ['', '_cut1', '_cut2'] },
  stump:  { box: [10, 7], foot: 1, mat: 'wood', hp: 6, ghost: 1, fixed: 1, grab: 1 },
  shroom: { box: [32, 26], foot: 1, mat: 'leaf', hp: 6, ghost: 1, fixed: 1, grab: 1, stand: 1, bouncy: 1, hitbox: [-17, -28, 17, 0] },
  cap:    { box: [32, 10], mat: 'leaf', mass: 150, hp: 5, brk: 0, run: 'climb', grab: 1, stand: 1, bouncy: 1, sp: ['shroom_cap'] },
  cluster:{ box: [22, 24], size: [[30, 31], [20, 19]], foot: 1, mat: 'crystal', hp: 4, ghost: 1, fixed: 1, grab: 1, sp: ['crystal_floor', 'crystal_floor2'], state: ['', '', '_crack'] },
  spike:  { box: [16, 33], top: 1, mat: 'crystal', hp: 4, brk: 130, ghost: 1, fixed: 1, grab: 1, sp: ['crystal_hang'], state: ['', '', '_crack'] },
  glow:   { box: [7, 17], mat: 'crystal', hp: 3, brk: 330, run: 'shove', grab: 1, lamp: 'cool', sp: ['crystal_lamp'] },
  shard:  { r: 3, mat: 'crystal', hp: 1, brk: 420, run: 'kick', grab: 0, piece: 1, sp: ['shard_a', 'shard_b', 'shard_c', 'shard_d'] },
  lamp:   { box: [11, 14], mat: 'metal', hp: 4, brk: 190, run: 'shove', grab: 1, lamp: 'warm', oil: 1, sp: ['lamp_hang', 'lamp_head'] },
  lamppost:{ box: [4, 18], foot: 1, mat: 'metal', hp: 99, ghost: 1, fixed: 1, grab: 0, sp: ['lamp_post'] },
  jar:    { box: [11, 17], mat: 'clay', hp: 2, brk: 165, run: 'shove', grab: 1, stand: 1, sp: ['jar_tall'], state: ['', '_crack', '_crack'] },
  pot:    { r: 6.5, mat: 'clay', hp: 2, brk: 165, run: 'shove', grab: 1, stand: 1, sp: ['jar_round'], state: ['', '_crack', '_crack'] },
  cup:    { r: 4.5, mat: 'clay', hp: 1, brk: 150, run: 'shove', grab: 1, sp: ['jar_small'], state: ['', '_crack', '_crack'] },
  wall:   { box: [36, 72], foot: 1, mat: 'stone', hp: 14, brk: 190, solid: 1, fixed: 1, grab: 0, stand: 1, state: ['', '_crack1', '_crack2'] },
  soft:   { box: [48, 22], top: 1, mat: 'soil', hp: 12, brk: 240, solid: 1, fixed: 1, grab: 0, stand: 1, state: ['', '_crack1', '_crack2'] },
  /* the scenery plays along: back: stands behind him, so the hand takes it only when nothing else is there */
  boulder:{ box: [20, 10], size: [[14, 8], [22, 11], [32, 16], [44, 20], [10, 7], [52, 25]], foot: 1, mat: 'stone', hp: 12, brk: 0, ghost: 1, fixed: 1, grab: 1, back: 1, gives: [12, 20, 34, 34, 12, 34], sp: ['boulder_a', 'boulder_b', 'boulder_c', 'boulder_d', 'boulder_e', 'boulder_f'] },
  mark:   { box: [15, 22], foot: 1, mat: 'stone', hp: 9, brk: 0, ghost: 1, fixed: 1, grab: 0 },
  frame:  { box: [7, 88], foot: 1, mat: 'wood', hp: 20, brk: 0, ghost: 1, fixed: 1, grab: 0, sp: ['hang_beam_post'] },
  beam:   { box: [72, 9], top: 1, mat: 'wood', hp: 20, brk: 0, ghost: 1, fixed: 1, grab: 0, stand: 1, sp: ['hang_beam'] },
  bpost:  { box: [6, 29], foot: 1, mat: 'wood', hp: 20, brk: 0, ghost: 1, fixed: 1, grab: 0, sp: ['bpost'] }
};
/* what falls out of what when things.json does not say: sprite -> [sprite, dx, dy] ; sizes of those pieces */
const PARTS = {
  slab48: [['slab48_a', -12, 0], ['slab48_b', 12, 0]], slab48_a: [['slab48_a1', -8, 0], ['slab48_a2', 0, 0], ['slab48_a3', 8, 0]], slab48_b: [['slab48_b1', -8, 0], ['slab48_b2', 0, 0], ['slab48_b3', 8, 0]],
  slab28: [['slab28_a', -7, 0], ['slab28_b', 7, 0]], slab28_a: [['slab28_a1', -3, 0], ['slab28_a2', 4, 0]], slab28_b: [['slab28_b1', -3, 0], ['slab28_b2', 4, 0]], post: [['post_a', 0, -6], ['post_b', 0, 7]],
  raft44: [['raft44_a', -11, 0], ['raft44_b', 11, 0]], log: [['log_a', -11, 0], ['log_b', 11, 0]], log_a: [['log_round_a', -5, 0], ['log_round_b', 5, 0]], log_b: [['log_round_b', -5, 0], ['log_round_a', 5, 0]],
  raft44_a: [['bplank_l', -7, 0], ['bplank_r', 0, 0], ['bplank_l', 7, 0]], raft44_b: [['bplank_r', -7, 0], ['bplank_l', 0, 0], ['bplank_r', 7, 0]], lamp_hang: [['lamp_hang_p0', 0, -4], ['lamp_hang_p1', -3, 3], ['lamp_hang_p2', 3, 3]], lamp_head: [['lamp_head_p0', 0, -3], ['lamp_head_p1', -3, 3], ['lamp_head_p2', 3, 3]],
  crystal_floor: [['crystal_floor_p0', -8, 4], ['crystal_floor_p1', 7, 5], ['crystal_floor_p2', -3, -4]], crystal_floor2: [['crystal_floor2_p0', -5, 3], ['crystal_floor2_p1', 5, 3]], crystal_hang: [['crystal_hang_p0', -7, -6], ['crystal_hang_p1', 7, -6], ['crystal_hang_p2', 0, 6], ['shard_a', 3, 0], ['shard_c', -3, 0]],
  wall: [], soft: []
};
for (let y = 0; y < 5; y++) for (let x = 0; x < 3; x++) PARTS.wall.push([`wall_p${y * 3 + x}`, -12 + x * 12, 29 - y * 14]);
for (let i = 0; i < 8; i++) PARTS.soft.push([`soft_p${i}`, -18 + (i % 4) * 12, i < 4 ? -5 : 5]);
for (const v of 'abc') { PARTS['rock12_' + v] = [[-3, 1], [3, -1], [1, 3]].map((p, i) => [`rock12_${v}_p${i}`, ...p]); PARTS['rock20_' + v] = [[-5, -3], [5, -4], [-4, 5], [4, 5]].map((p, i) => [`rock20_${v}_p${i}`, ...p]); PARTS['rock34_' + v] = [[-8, -6], [8, -7], [-7, 8], [8, 7], [0, -1], [0, 12]].map((p, i) => [`rock34_${v}_p${i}`, ...p]); }
Object.assign(PARTS, { boulder_a: PARTS.rock12_a, boulder_e: PARTS.rock12_b, boulder_b: PARTS.rock20_a, boulder_c: PARTS.rock34_a, boulder_d: [...PARTS.rock34_a.slice(0, 4).map(([n, x, y]) => [n, x - 7, y * .6]), ...PARTS.rock20_b.map(([n, x, y]) => [n, x + 14, y * .6])], boulder_f: [...PARTS.rock34_b.slice(0, 5).map(([n, x, y]) => [n, x - 10, y * .7]), ...PARTS.rock34_a.slice(0, 4).map(([n, x, y]) => [n, x + 14, y * .7])] });
for (const [n, c] of [['jar_tall', 4], ['jar_round', 4], ['jar_small', 3]]) PARTS[n] = Array.from({ length: c }, (_, i) => [`${n}_p${i}`, (i % 2 ? 3 : -3), (i >> 1) * 5 - 3]);
const PART_SIZE = [[/^slab48_[ab]$/, 24, 10], [/^slab28_[ab]$/, 14, 10], [/^slab48_[ab]\d/, 8, 10], [/^slab28_[ab]\d/, 7, 10], [/^post_/, 8, 13], [/^raft44_[ab]/, 22, 7], [/^log_[ab]/, 22, 8], [/^log_round/, 9, 9, 4.5], [/^bplank_[lr]/, 6, 3], [/^rock34.*_p[0-3]/, 15, 15, 7.5], [/^rock34/, 9, 9, 4.5], [/^rock20/, 9, 9, 4.5], [/^rock12/, 6, 6, 3], [/^jar_small/, 5, 4, 2.5], [/^jar/, 6, 5, 3], [/^wall_p/, 12, 14, 6.5], [/^soft_p/, 11, 10, 5.5], [/^lamp/, 6, 5, 3], [/^crystal_.*_p/, 9, 12, 4.5], [/^shard/, 6, 6, 3], [/^branch/, 14, 3]];
/* which rules a piece follows, by its name and size */
const PART_KIND = (n, size) => /^slab\d+_[ab]$|^post_/.test(n) ? 'half' : /^raft44/.test(n) ? 'board' : /^bplank/.test(n) ? 'plank' : /^log_round/.test(n) ? 'round' : /^log_[ab]/.test(n) ? 'logend' : /^branch/.test(n) ? 'stick' : /^crystal|^shard/.test(n) ? 'shard' : size >= 12 ? 'lump' : 'chunk';
const HERO_W = 120, LIGHT = 1, damageOf = p => p >= 3 ? p * 3 : p, PIECES_MAX = 72, PIECES_ONE = 54;

/* plants: box of a tuft, seconds it burns, and whether a blade cuts it */
const PLANTS = { grass: { h: 9, w: 9, burn: 1.3 }, reed: { h: 20, w: 7, burn: 1.7 }, flower: { h: 12, w: 7, burn: 1 }, fern: { h: 12, w: 14, burn: 1.5 }, smallshroom: { h: 10, w: 10, burn: 1.1 }, pebbles: { h: 4, w: 14, burn: 0 } };
/* young trees of the backdrop, near enough for the sword: height and half width; they bend, shed needles, burn and can be felled */
const TREES = { bgpine_a: [26, 7], bgpine_b: [34, 9], bgpine_c: [46, 11], bgpine_d: [58, 13], bgpine_e: [40, 12], bgpine_f: [74, 16] }, TREE_HP = 26;      // three of his strongest blows: trees do not fall by accident
const plantOf = k => PLANTS[k.replace(/_.*/, '')];

function makeWorld(ctx) {
  const { S, LV, GRID, sim, ev, ART, addTarget } = ctx, W = LV.w, H = LV.h, HALF = LV.physics.body_w / 2, BH = LV.physics.body_h, STEP = 1 / 120;
  const BODIES = LV.one ? 420 : MAX_BODIES, ROPES = LV.one ? 64 : MAX_ROPES, Y = makeBodies(GRID, W, H, BODIES, ROPES), { P } = Y, T = {}, clamp = (v, a, b) => v < a ? a : v > b ? b : v, sgn = v => v < 0 ? -1 : 1, num = v => Math.round(v * 10) / 10;
  const art = n => (ART && ART[n]) || null, say = (type, o) => { if (T.mute) return; ev(type, o); };

  /* ---- making things ---- */
  const BOXY = /^slab\d+_[ab]$|^post_|^raft44_|^log_[ab]|^bplank/;      // these keep their shape as boxes, other pieces are balls of the same weight
  function sizeOf(n) { const a = art(n); if (a && a.col && (BOXY.test(n) || !a.r)) return { w: a.col[2] - a.col[0], h: a.col[3] - a.col[1], box: a.col }; if (a && a.r) return { r: Math.max(2.5, a.r) }; for (const [re, w, h, r] of PART_SIZE) if (re.test(n)) return r ? { r } : { w, h }; return { r: 3 }; }
  function spawn(kind, x, y, o = {}) {
    const k = KINDS[kind], v = (o.v || 0) % (k.sp ? k.sp.length : 1), sp = o.sp || (k.sp ? k.sp[v] : kind), b = { kind, sp, v, mat: k.mat, x, y, hp: k.hp, mode: k.fixed ? 2 : 1, ghost: k.ghost || 0, piece: k.piece ? 1 : 0, mass: k.mass || 0, r: 0 };
    const size = k.size && k.size[v]; if (size) { b.hw = size[0] / 2; b.hh = size[1] / 2; } else if (o.w || k.box) { b.hw = (o.w || k.box[0]) / 2; b.hh = (o.h || k.box[1]) / 2; } if (o.r || k.r) b.r = o.r || k.r; if (o.w && !o.r) b.r = 0; const a = art(sp);
    if (a && !o.w && !o.r && !k.foot && !k.top) { if (k.r && a.r) b.r = a.r; else if (k.box && a.col && kind !== 'trunk' && kind !== 'pulled' && kind !== 'burnt') { b.hw = (a.col[2] - a.col[0]) / 2; b.hh = (a.col[3] - a.col[1]) / 2; if (!k.r) { b.ax = (a.col[2] + a.col[0]) / 2; b.ay = (a.col[3] + a.col[1]) / 2; } } }
    if (k.mid) { b.ax = k.mid[0]; b.ay = k.mid[1]; } if (o.box) { b.r = 0; b.hw = (o.box[2] - o.box[0]) / 2; b.hh = (o.box[3] - o.box[1]) / 2; b.ax = (o.box[2] + o.box[0]) / 2; b.ay = (o.box[3] + o.box[1]) / 2; }      // ax, ay: middle of the body seen from the picture's anchor
    if (k.foot) b.y = y - b.hh; if (k.top) b.y = y + b.hh;                // x, y of a level entry: where it stands, or hangs from; otherwise the centre
    Object.assign(b, o); delete b.w; delete b.h; delete b.box; if (o.stands) b.y = y - (b.r || b.hh); delete b.stands; const q = Y.add(b); if (q) q.born = P.tick; return q;
  }
  function plant(k, x, y) { const q = plantOf(k); T.plants.push({ k, x, y, w: q.w, h: q.h, b: 0, v: 0, cut: 0, heat: 0, fire: 0, char: 0 }); }
  /* entries of a level: [what, x, y, options]; y is the line it stands on or hangs from */
  const MAKE = {
    rock(x, y, o) { const k = 'rock' + o.size, b = spawn(k, x, y, { v: o.v || 0 }), a = art(b.sp); if (o.loose) { b.y = y - b.r; } else { b.y = y + (a && a.rooted !== undefined ? a.rooted : KINDS[k].rooted); b.mode = 2; b.ghost = 1; b.deep = o.size; b.base = y; } if (o.tough) b.tough = o.tough; Y.edges(b); return b; },
    platform(x, y, o) { const long = o.size !== 28, h = KINDS.post.box[1], d = long ? 18 : 9; const a = spawn('post', x - d, y, { stands: 1 }), c = spawn('post', x + d, y, { stands: 1 }), s = spawn(long ? 'slab48' : 'slab28', x, y - h - 5); for (const q of [a, c, s]) { q.zz = 1; q.onBody = 1; } return s; },
    slab(x, y, o) { return spawn(o.size === 28 ? 'slab28' : 'slab48', x, y, { stands: 1 }); },
    raft0(x, y) { return spawn('raft44', x, y, { stands: 1 }); },
    /* hangs from y (the beam) by ropes of length len */
    raft(x, y, o) { const len = o.len || 40, b = spawn('raft44', x, y + len + 4); for (const d of [-18, 18]) { const l = Y.link(b, d, -3.5, x + d, y, len), q = Y.strand(x + d, y, x + d, y + len, 6); Y.addRope(Object.assign(q, { kind: 'rope', A: { t: 1, x: x + d, y }, B: { t: 2, b: b.n, x: d, y: -3.5 }, link: l })); } return b; },
    lantern(x, y, o) { const len = o.len || 24, b = spawn('lamp', x, y + len + 7), l = Y.link(b, 0, -7, x, y, len), q = Y.strand(x, y, x, y + len, 5); Y.addRope(Object.assign(q, { kind: 'chain', A: { t: 1, x, y }, B: { t: 2, b: b.n, x: 0, y: -7 }, link: l })); b.burning = 1; return b; },
    lamp(x, y) { const a = art('lamp_post'), h = a && a.head ? a.head : [0, -24], p = spawn('lamppost', x, y), b = spawn('lamp', x + h[0], y + h[1], { v: 1, mode: 2, ghost: 1, mount: p.n }); b.burning = 1; return b; },
    pine: (x, y) => spawn('pine', x, y), log: (x, y) => spawn('log', x, y, { stands: 1 }), round: (x, y, o) => spawn('round', x, y, { v: o.v || 0, stands: 1, piece: 0 }), shroom: (x, y) => spawn('shroom', x, y),
    crystals: (x, y, o) => spawn('cluster', x, y, { v: o.v || 0, base: y, crack: o.ripe ? .62 : 0, state: o.ripe ? 2 : 0 }), spike: (x, y, o) => spawn('spike', x, y, { lean: o.loose ? 1 : 0 }), glow: (x, y) => spawn('glow', x, y, { stands: 1 }), jar: (x, y, o) => spawn(['jar', 'pot', 'cup'][o.v || 0], x, y, { stands: 1 }), wall: (x, y) => spawn('wall', x, y), soft: (x, y) => spawn('soft', x, y),
    bridge(x, y, o) { const x1 = o.x1, d = x1 - x, n = Math.round(d / 10), X = [], Yy = []; for (let i = 0; i <= n; i++) { X.push(x + d * i / n); Yy.push(y + 9 * 4 * (i / n) * (1 - i / n)); } const planks = []; for (let i = 0; i < n; i++) planks.push({ on: i > 0 && i < n - 1 ? 1 : 0, hp: 3, v: i % 3 }); if (!o.gap) { planks[0].on = planks[n - 1].on = 1; } Y.addRope({ kind: 'bridge', X, Y: Yy, len: d / n * .955, stiff: .3, it: 3, A: { t: 1, x, y }, B: { t: 1, x: x1, y }, planks }); },
    boulder: (x, y, o) => spawn('boulder', x, y, { v: o.v }), mark: (x, y, o) => spawn('mark', x, y, { sp: 'marker_' + o.n }), bpost: (x, y) => spawn('bpost', x, y),
    frame(x, y) { const b = spawn('beam', x, y - 92); for (const d of [-32, 32]) spawn('frame', x + d, y).beam = b.n; return b; },
    vine(x, y, o) { const q = Y.strand(x, y, x + (o.lean || 0), y + (o.len || 40), 6); Y.addRope(Object.assign(q, { kind: 'vine', v: o.v || 0, A: { t: 1, x, y } })); },
    plant: (x, y, o) => plant(o.k, x, y), critter(x, y, o) { T.critters.push({ k: o.k, x, y, hx: x, hy: y, st: 0, t: T.critters.length * .37, vx: 0, vy: 0, f: o.f || 1 }); }
  };
  /* entry i of the level: everything that belongs to it remembers it, so that it can be made again */
  function make(i) { const [what, x, y, o] = LV.things[i], from = P.seq; MAKE[what](x, y, o || {}); for (const b of P.b) if (b.on && b.seq > from) b.of = i; for (const r of P.ropes) if (r.on && r.of === undefined) r.of = i; }
  /* [one] everything that belongs between x0 and x1 stands again, whole and in its place; what lies about there is gone. He has just come back at a lantern and it is dark */
  function again(x0, x1) {
    const here = x => x >= x0 && x < x1, mine = q => q.of >= 0 ? here(LV.things[q.of][1]) : here(q.x !== undefined ? q.x : q.X[0]); for (const b of P.b) if (b.on && b.mode !== 3 && mine(b)) Y.remove(b); for (const r of P.ropes) if (r.on && mine(r)) r.on = 0;
    for (const k of ['plants', 'holes', 'dents', 'scars', 'flames']) T[k] = T[k].filter(q => !here(q.x)); T.critters = T.critters.filter(q => !here(q.hx)); T.rings.length = T.bursts.length = 0; for (const q of T.trees) if (here(q.x)) Object.assign(q, { b: 0, v: 0, hp: TREE_HP, heat: 0, fire: 0, char: 0, gone: 0 });
    LV.things.forEach((q, i) => { if (here(q[1])) make(i); }); shelfAt = -1;
  }
  function reset() {
    Y.clear(); Object.assign(T, { plants: [], flames: [], bursts: [], rings: [], critters: [], dents: [], holes: [], load: 0, safeX: LV.spawn.x, safeY: LV.spawn.y, safeT: 0, climb: -1, climbY: 0, rideX: 0, rideN: -1, noise: 0, noiseX: 0, mute: 0, hitN: 0, fireT: 0, wasPool: -1, skim: 0, cutT: 0, clank: 0, bladeIn: 0, scars: [], trees: (LV.trees || []).map(([n, x, y]) => ({ n, x, y, h: TREES[n][0], w: TREES[n][1], b: 0, v: 0, hp: TREE_HP, heat: 0, fire: 0, char: 0, gone: 0, noId: 0, near: 0 })) });
    for (const w of LV.pools || LV.water) Y.addPool(w); for (const f of LV.falls || []) Y.addFall(f);
    LV.things.forEach((q, i) => make(i)); shelfAt = -1;
    T.mute = 1; for (let i = 0; i < 30; i++) Y.step(); T.mute = 0; for (const b of P.b) if (b.on && b.mode === 1 && Math.abs(b.vx) + Math.abs(b.vy) < 20 && b.touch) { b.zz = 1; b.vx = b.vy = b.va = 0; } P.tick = 0;
  }

  /* ---- breaking ---- */
  function stateOf(b) { return b.crack > .6 ? 2 : b.crack > .2 ? 1 : 0; }
  function hurt(b, part, dir, power, id) {
    if (!b.on || b.mode === 3 && !id) return false; b.crack += part; b.noId = id || b.noId; if (b.crack >= 1) { smash(b, dir, power, id); return true; }
    const s = stateOf(b); if (s !== b.state) { b.state = s; say('crack', { x: b.x, y: b.y, dir, power, material: b.mat, kind: b.kind, n: b.n }); } return false;
  }
  function smash(b, dir, power, id) {
    if (!b.on) return; const k = KINDS[b.kind], sp = b.sp, held = b.mode === 3, rooted = b.mode === 2; if (b.kind === 'pine') return fell(b, dir);
    if (b.kind === 'cluster' || b.kind === 'spike') { T.rings.push({ x: b.x, y: b.y, r: 4, n: ++T.hitN, p: 2.2 }); if (b.kind === 'cluster' && LV.one) T.bursts.push({ id: ++S.hitId, x: b.x, y: b.y, dir: dir || 1 }); say('shatter', { x: b.x, y: b.y, dir, power, material: 'crystal', kind: b.kind, n: b.n }); }
    say('smash', { x: b.x, y: b.y, dir, power, material: b.mat, kind: b.kind, sp, a: b.a, w: b.r ? b.r * 2 : b.hw * 2, h: b.r ? b.r * 2 : b.hh * 2, vx: b.vx, vy: b.vy, n: b.n, re: b.re });
    let parts = (art(sp) && art(sp).pieces) || PARTS[sp] || []; const c = cosD(b.a), s = sinD(b.a), out = [];
    if (b.kind === 'trunk' || b.kind === 'pulled') { parts = []; const L = spawn('log', b.x + s * -2, b.y, { a: b.a + Math.PI / 2, w: 44, h: 8, char: b.char, piece: 0 }); if (L) out.push(L); for (let i = 0; i < 3; i++) { const q = spawn('stick', b.x + s * (6 + i * 9), b.y - c * (6 + i * 9), { v: i, a: Y.rr(-1, 1), char: b.char }); if (q) out.push(q); } if (b.kind === 'pulled') { const q = spawn('roots', b.x - s * 28, b.y + c * 28); if (q) out.push(q); } }
    if (b.kind === 'burnt') parts = [['branch_a', 0, -10], ['branch_b', 0, 0], ['branch_c', 0, 10]]; if (b.kind === 'shroom') parts = [];
    if (b.kind === 'lump') parts = [['rock12_a_p0', -3, 1], ['rock12_a_p1', 3, -1], ['rock12_a_p2', 1, 3]];
    if (b.kind === 'shroom') { const q = spawn('cap', b.x, b.y - 12), st = spawn('stick', b.x, b.y + 4, { sp: 'shroom_stem', w: 7, h: 12, mat: 'leaf' }); if (q) out.push(q); if (st) out.push(st); T.holes.push({ sp: 'shroom_stub', x: b.x, y: b.y1, k: 0 }); }
    if (b.kind === 'cluster' && !b.lampless) { const q = spawn('glow', b.x, b.y - 4, { a: dir * .5 }); if (q) out.push(q); }
    const old = { x: b.x, y: b.y, vx: b.vx, vy: b.vy, va: b.va, burn: b.burn, char: b.char, mat: b.mat }; if ((b.kind === 'cluster' || b.kind === 'spike') && rooted) T.holes.push({ sp: sp + '_stub', x: b.x, y: b.kind === 'spike' ? b.y0 : b.y1, k: 0 }); Y.remove(b); if (b.oil) b.oil = 0; if (k.oil && b.burning) spill(old.x, old.y + 4, old.vx);
    if (!(b.kind === 'chunk' || b.kind === 'shard' || b.kind === 'plank' || b.kind === 'stick' || b.kind === 'round')) for (const [n, dx, dy] of parts) { const z = sizeOf(n), big = z.r ? z.r * 2 : z.w, kind = PART_KIND(n, big), q = spawn(kind, old.x + dx * c - dy * s, old.y + dx * s + dy * c, Object.assign({ sp: n, a: b.a, mat: KINDS[kind].mat === 'wood' || KINDS[kind].mat === 'crystal' ? KINDS[kind].mat : old.mat, char: old.char, piece: 1 }, z.r ? { r: z.r } : z.box ? { w: z.w, h: z.h, box: z.box } : { w: z.w, h: z.h })); if (q) { if (q.ax || q.ay) { q.x += q.ax * c - q.ay * s; q.y += q.ax * s + q.ay * c; } out.push(q); } }
    if (b.kind === 'frame' || b.kind === 'beam' || b.kind === 'bpost') for (const [dx, dy, a] of b.kind === 'beam' ? [[-14, 0, 0], [23, 0, 0]] : b.kind === 'frame' ? [[0, 22, 1.571], [0, -22, 1.571]] : [[0, 3, 1.571]]) { const half = b.kind === 'bpost' || dx > 20, q = spawn(half ? 'logend' : 'log', old.x + dx, old.y + dy, { a, char: old.char, piece: 0, sp: half ? 'log_b' : 'log' }); if (q) out.push(q); }
    const f = (26 + 26 * Math.min(4, power || 1)) * (/^slab|^rock34/.test(b.kind) ? .7 : 1); for (const q of out) { const dx = q.x - old.x, dy = q.y - old.y, l = Math.sqrt(dx * dx + dy * dy) || 1; q.vx = old.vx * .7 - old.va * dy * .6 + (dir || 0) * f * Y.rr(.5, 1.3) + dx / l * f * .8; q.vy = old.vy * .6 + old.va * dx * .6 + dy / l * f * .5 - Y.rr(10, 50 + f * .5); q.va = Y.rr(-5, 5) + (dir || 0) * 2; q.noId = id || 0; q.from = b.of >= 0 ? b.of : b.from; q.re = b.re; q.old = b.old; if (old.burn > 0 && MATERIALS[q.mat].burns) q.burn = .5; if (b.kind === 'wall' && LV.one && dir) { q.vx += dir * Y.rr(40, 260); q.hurled = .8; } Y.edges(q); }      // [one] a wall that is beaten in bursts on those behind it
    if (b.kind === 'wall' || b.kind === 'soft') shock(old.x, old.y, .5); if (b.kind === 'frame' && P.b[b.beam].on && P.b[b.beam].kind === 'beam') smash(P.b[b.beam], dir, 1, id); if (b.kind === 'beam' || b.kind === 'bpost') untie(b); return out;
  }
  /* what was tied to it comes loose: ropes of a beam, one end of a bridge */
  function untie(b) { for (const r of P.ropes) if (r.on) for (const e of [r.A, r.B]) if (e.t === 1 && e.x > b.x0 - 5 && e.x < b.x1 + 5 && e.y > b.y0 - 6 && e.y < b.y1 + 8) { e.t = 0; Y.stir(r); say('cutrope', { x: e.x, y: e.y, kind: r.kind, dir: 0 }); if (r.link >= 0 && P.links[r.link].on) { P.links[r.link].on = 0; const q = P.b[P.links[r.link].b]; if (q && q.on) { q.zz = 0; q.rest = 0; } } } }
  /* a pine loses its foothold: a stump stays, the tree turns over in the direction of the hit */
  function fell(b, dir) { const y = b.y1, char = b.char, burn = b.burn; Y.remove(b); const st = spawn('stump', b.x, y, { char }); st.noId = b.noId; const q = spawn(char ? 'burnt' : 'trunk', b.x, y - 6 - (char ? 21 : 27), { char, burn, a: (dir || 1) * .1, va: (dir || 1) * 1.3, vx: (dir || 1) * 14, noId: b.noId }); if (q) { q.pass = 'f' + q.seq; } say('felled', { x: b.x, y: y - 20, dir: dir || 1, material: 'wood' }); return q; }

  /* ---- a hit from the sword, the blade or a thrown thing ---- */
  function bat(b, h) { const k = Math.min(1.25, Math.sqrt(330 / b.m)), v = (130 + 95 * Math.min(h.power, 4)) * k; if (b.vx * h.dir < v) b.vx = h.dir * v; b.vy = Math.min(b.vy, 0) * .3 - (46 + 42 * h.power) * k; b.va += h.dir * (b.r ? v / b.r * .6 : 3.5 * k); b.fly = h.power >= 2 ? .22 : 0; b.hurled = h.from === 'hero' ? 1.2 : b.hurled; b.hx = -999; b.tid = 0; b.mine = .25; Y.wake(b); Y.wakeNear(b); }
  /* [one] an arrow: what stands behind him, hangs in a frame or is only a plant lets it pass; clay breaks, light things jump, everything else only trembles */
  function arrowHit(b, h) {
    const k = KINDS[b.kind]; if (b.mode === 3 || k.back || (b.ghost && !b.deep && b.kind !== 'pine' && b.kind !== 'spike') || (b.piece && b.m < 90)) return false; const thin = b.kind === 'pine'; if (thin ? !(h.x1 > b.x - 4 && h.x0 < b.x + 4 && h.y1 > b.y0 + 10 && h.y0 < b.y1) : !Y.overRect(b, h.x0, h.y0, h.x1, h.y1)) return false;
    if (thin) b.bendv += h.dir * 8; else if (k.mat === 'crystal') ring(b, 1); else if (b.mode === 1 && b.m < 400) { Y.wake(b); b.vx += h.dir * 2e4 / Math.max(150, b.m); b.vy -= 20; } else b.wob = 1; if (k.mat === 'clay') hurt(b, 1, h.dir, 1, h.id); return true;
  }
  function hit(b, h) {
    if (h.move === 'arrow' && h.from === 'monster' && LV.one) return arrowHit(b, h); const k = KINDS[b.kind]; if (b.noId === h.id || b.mode === 3 || h.self === b.n) return false; if (h.burst || h.from === 'thrown' && LV.one && k.back || h.from === 'thrown' && (!b.ghost || h.power < .8)) return false;
    if (k.hitbox ? !(h.x0 < b.x + k.hitbox[2] && h.x1 > b.x + k.hitbox[0] && h.y0 < b.y1 && h.y1 > b.y1 + k.hitbox[1]) : !Y.overRect(b, h.x0, h.y0, h.x1, h.y1)) return false;
    if (h.move === 'slam' && k.bouncy) return false;                  // it throws him up instead: see slamOn
    const wave = h.move === 'slamwave'; b.noId = h.id; const flying = h.from === 'thrown' ? P.b[h.self] : null; if (flying && b.mode === 2 && !b.deep && Math.abs(flying.hx - b.x) < b.hw + 16) return false;      // what stood beside him when he threw is not in the way
    let d = damageOf(h.power) / b.hp; if (wave) d = Math.min(.6, h.power * .55 / b.hp); if (flying) { d *= .6; glance(b, flying, h); } noise(b.x, 1); if (b.beam >= 0 || b.kind === 'mark' || b.kind === 'bpost' || b.kind === 'beam' || b.kind === 'boulder') { b.wob = 1; if (b.kind !== 'boulder' && b.kind !== 'mark') for (const r of P.ropes) if (r.on && r.x1 > b.x - 50 && r.x0 < b.x + 50 && r.y0 < b.y1) Y.shake(r, r.x0, r.y0 + 8, h.dir * 40 * h.power, 0, 40); } if (b.mount >= 0 && h.power < 2) { b.wob = 1; b.wobv = h.dir * 8; return true; }
    if (b.kind === 'pine') { b.bendv += h.dir * (14 + 9 * h.power); say('needles', { x: b.x, y: b.y - 10, n: h.power, dir: h.dir });  hurt(b, d, h.dir, h.power, h.id); return true; }
    if (b.kind === 'shroom' && flying && h.power < 3.6) d = 0; if (b.kind === 'shroom' || b.kind === 'cap') { b.dipv += 60 + 40 * h.power; b.wob = h.dir; say('boing', { x: b.x, y: b.y, v: .5 }); }
    if (k.mat === 'crystal') ring(b, h.power); if (b.kind === 'spike' && b.lean && b.mode === 2 && !wave && (h.move === 'blade' || h.move === 'air' || flying)) { b.drop = b.drop || .06; b.wob = 1; return true; }      // [one] a loose one comes down in one piece
    if (b.mount >= 0) { free(b, h.dir); }
    const slam = h.move === 'slam'; if (slam && b.deep) { b.wob = 1; if (b.crack + d >= 1) uproot(b, h.dir, 1); }
    else if (b.deep && !wave && h.power >= (flying ? 1.7 + b.deep / 20 : 3)) uproot(b, h.dir, 1);           // a heavy blow knocks a rooted rock out of the ground
    else if (b.deep) { b.wob = 1; }
    if (wave && b.mode === 1 && !linked(b)) hop(b, h); else if (slam) Y.wake(b); else if (b.mode === 1) { if (linked(b)) { b.vx += h.dir * (60 + 45 * h.power); b.vy -= 20 * h.power; Y.wake(b); } else bat(b, h); }
    hurt(b, d, h.dir, h.power, h.id); return true;
  }
  /* the wave of a slam runs along the ground: loose things jump, little ones high, big ones hardly */
  function hop(b, h) { const k = Math.min(1.3, Math.sqrt(300 / b.m)) * h.power / 2.4; Y.wake(b); Y.wakeNear(b); if (!(b.touch || b.zz)) return; b.vy = Math.min(b.vy, -(70 + 130 * k)); b.vx += h.dir * (14 + 60 * k); b.va += h.dir * (b.r ? 4 : 1.6) * k; b.bonk = .15; }
  /* ---- he comes down on it in a ground slam: 0 it holds him, 1 it gives way, 2 it throws him up. Platforms of every kind break; rocks break when the blow is strong enough ---- */
  function slamOn(kind, n, x, y, q) {
    if (kind === 7) { const r = P.ropes[n]; let did = 0; for (let i = 0; i < r.X.length - 1; i++) if (r.planks[i] && r.planks[i].on && Math.max(r.X[i], r.X[i + 1]) > x - 7 && Math.min(r.X[i], r.X[i + 1]) < x + 7) { knockPlank(r, i, (r.X[i] + r.X[i + 1]) / 2 < x ? -1 : 1, 3); did++; } if (!did) return 0; r.noId = q.id; Y.shake(r, x, r.y1, 0, 260, 90); return 1; }      // and a wave runs along the ropes
    const b = P.b[n], k = b && KINDS[b.kind]; if (!b || !b.on) return 1; if (k.bouncy) return 2; const dir = b.x < x ? -1 : 1, away = () => { b.mine = .35; if (b.mode === 1) { Y.wake(b); b.vx += dir * 90; b.vy = Math.max(b.vy, 120); } return 1; };
    if (b.piece) return away();
    if (b.noId !== q.id) { b.noId = q.id; if (hurt(b, damageOf(q.power) / b.hp, 0, q.power, q.id)) return 1; } if (/^rock/.test(b.kind)) return 0; smash(b, 0, q.power, q.id); return 1;      // the first blow was the box under him, see hit
  }
  /* a platform under him that would break, for the first hint */
  function breakable(x, y, far) {
    for (const b of P.b) if (b && b.on && b.mode !== 3 && KINDS[b.kind].stand && !KINDS[b.kind].bouncy && !b.piece && !b.r && x > b.x0 && x < b.x1 && b.y0 > y + 4 && b.y0 < y + far && b.y1 < 300 && Y.sdf(b.x, b.y1 + 5) > 3) return true;
    for (const r of P.ropes) if (r.on && r.planks && x > r.x0 && x < r.x1) { const q = Y.deck(r, x); if (q && q.y > y + 4 && q.y < y + far) return true; } return false;
  }
  /* something flies into a thing that stands fast: it springs back, or goes on more slowly when it is strong enough to clear its way */
  function glance(b, q, h) {
    if (b.deep) return; const k = KINDS[b.kind], v = Math.abs(q.vx), through = damageOf(h.power) * .6 / b.hp + b.crack >= 1 || b.mount >= 0, K = KINDS[q.kind]; if (b.kind === 'shroom') { q.vx *= h.power < 3.6 ? -.75 : .6; q.vy = -Math.max(130, Math.abs(q.vy) * .8); q.fly = 0; return; }
    if (through) { q.vx *= .62; q.vy -= 20; } else { q.vx *= -.28; q.vy = Math.min(q.vy, 0) * .5 - 50; q.va = -q.va * .5 - h.dir * 2; q.hurled = Math.min(q.hurled, .4); } q.fly = 0;
    const f = K.brk ? v * MATERIALS[k.mat].hard * 1.5 / K.brk * (through ? .6 : 1) : 0; if (f >= 1) smash(q, through ? h.dir : -h.dir, Math.min(3, f), 0); else if (f > .55) hurt(q, (f - .45) * .7, h.dir, 2, 0);
  }
  const linked = b => P.links.some(q => q.on && q.b === b.n);
  /* takes a thing off its rope, post, rock or root, so that it is a free body */
  function free(b, dir) { for (const r of P.ropes) if (r.on && r.link >= 0 && P.links[r.link].on && P.links[r.link].b === b.n) { const i = r.X.length - 2; say('cutrope', { x: r.X[i], y: r.Y[i], kind: r.kind }); Y.cutRope(r, i); } if (b.mount >= 0) { b.mount = -1; say('knock', { x: b.x, y: b.y, material: 'metal', dir }); } b.mode = 1; b.ghost = 0; b.zz = 0; b.rest = 0; if (b.kind === 'spike') b.upright = 1; Y.edges(b); return b; }
  function uproot(b, dir, hard) { T.holes.push({ sp: 'hole' + b.deep, x: b.x, y: b.base, k: 1, d: b.deep }); b.y = Math.min(b.y, b.base - b.r + 1); b.deep = 0; b.mode = 1; b.ghost = 0; b.rest = 0; b.zz = 0; Y.edges(b); Y.wakeNear(b); say('pulled', { x: b.x, y: b.base, dir, hard: hard || 0, kind: b.kind, material: 'soil', size: b.r * 2, n: b.n }); return b; }
  function ring(b, p) { b.ring = 1; b.ringV = num(Math.min(1, .3 + p * .2)); if (b.quiet > 0) return; b.quiet = .08; say('ring', { x: b.x, y: b.y, n: b.n % 11, v: b.ringV, kind: b.kind }); }

  /* ---- collisions, as told by bodies.js ---- */
  const queue = [];
  Y.on.impact = (a, b, v, px, py, nx, ny, rope, seg) => { queue.push({ a, b, v, px, py, rope, seg, ha: a.hurled, hb: b ? b.hurled : 0 }); };
  function impacts() {
    for (const q of queue) {
      const { a, b, v } = q; if (!a.on || (b && !b.on)) continue; const m = Math.min(b && b.mode === 1 ? Math.min(a.m, b.m) : a.m, 2500);
      if (v > 80 && !(a.quiet > 0)) { a.quiet = .1; say('thud', { x: q.px, y: q.py, v: num(v), m: Math.round(m), material: a.mat, on: q.rope ? 'wood' : b ? b.mat : 'moss', kind: a.kind, n: a.n }); noise(q.px, v * m / 60000); }
      for (const [A, B, hurl] of [[a, b, q.hb], [b, a, q.ha]]) {
        if (!A || !A.on || (A.mode === 2 && A.ghost)) continue; const k = KINDS[A.kind]; if (!k.brk) { if (k.bouncy) A.dipv += v * .4; continue; } const hard = B ? MATERIALS[B.mat].hard : q.rope ? .4 : 1, mB = B ? Math.min(B.m, 1e5) : 1e9;
        const f = v * hard * Math.sqrt(mB / (A.m + mB)) * (hurl > 0 ? 1.8 : 1) / (A.char ? k.brk * .6 : k.brk * A.tough); if (A.born + 12 > P.tick) continue; if (k.mat === 'crystal' && v > 60) ring(A, v / 120); if (k.bouncy) A.dipv += v * .4;
        if (f >= 1) smash(A, sgn(A.vx), Math.min(4, 1 + f), 0); else if (f > .55) hurt(A, (f - .45) * .7, sgn(A.vx), 2, 0);
      }
      if (q.rope && v * Math.sqrt(a.m / 400) > 380 && q.rope.planks && q.rope.planks[q.seg].on && q.rope.on) knockPlank(q.rope, q.seg, sgn(a.vx), 2);
      const force = m * v / 900000; if (force > .22) shock(q.px, q.py, Math.min(1, force), 1);
    } queue.length = 0;
  }
  Y.on.splash = (b, p, y, v, how) => { if (how === 'skip') { b.tid = 0; say('skip', { x: b.x, y, v: num(v), n: b.skips }); } else { say('plunge', { x: b.x, y, v: num(v), m: Math.round(b.m), material: b.mat }); noise(b.x, .5); } if (b.burn > 0) quench(b); if (b.burning && how !== 'skip') { b.burning = 0; say('quench', { x: b.x, y }); } };

  /* ---- shaking: a hard landing, a slam, a heavy thing coming down. s 0..1 ---- */
  function noise(x, s) { if (s > T.noise) { T.noise = Math.min(1, s); T.noiseX = x; } }
  /* still: nothing shakes or hops, only soft earth feels it (the option on the pause page for the third stroke) */
  /* still 1: nothing shakes or hops, only soft earth feels it (third stroke). 2: crystals, earth and plants answer, but loose things do not hop and the picture stays still (slam). Options on the pause page */
  function shock(x, y, s, soft, still) {
    s = Math.min(1, s); const R = 60 + 130 * s; noise(x, s); if (still === true) { for (const b of P.b) if (b.on && b.kind === 'soft' && Math.abs(b.x - x) < b.hw + 8 && Math.abs(b.y0 - y) < 8) hurt(b, .2 + .35 * s, 0, 2, 0); return; } if (!soft && s > .25) { say('shock', { x, y, v: num(s), calm: still ? 1 : 0 }); if (s > .55 && sdfGround(x, y)) { const d = T.dents.find(d => Math.abs(d.x - x) < 14 && Math.abs(d.y - y) < 6); if (d) d.l = Math.min(3, d.l + 1); else { T.dents.push({ x: Math.round(x), y: Math.round(y), l: s > .9 ? 2 : 0 }); if (T.dents.length > 12) T.dents.shift(); } } }
    if (s > .3) for (let i = 0; i < 3; i++) { const X = clamp(Math.round(x + Y.rr(-1, 1) * 45), 4, W - 4); for (let j = Math.round(y) - 30; j > Math.max(8, y - 135); j--) if (GRID[j * W + X] === 1) { say('grit', { x: X, y: j + 1, x0: X - 7, x1: X + 7, v: num(s), material: 'stone' }); break; } }      // dust trickles from the roof
    for (const q of T.trees) { const d = Math.abs(q.x - x); if (!q.gone && d < R && Math.abs(q.y - y) < 60) q.v += sgn(q.x - x) * 26 * s * (1 - d / R); }
    for (const b of P.b) {
      if (!b.on || b.mode === 3) continue; const dx = b.x - x, dy = b.y - y, d = Math.sqrt(dx * dx + dy * dy); if (d > R) continue; const k = s * (1 - d / R);
      if (b.kind === 'soft' && Math.abs(dx) < b.hw + 8 && Math.abs(b.y0 - y) < 8 && s > .2) { b.dipv += 60 * s; hurt(b, .2 + .35 * s, 0, 2, 0); continue; }
      if (b.kind === 'spike' && b.mode === 2 && k > .12) { if (k > (b.lean ? .12 : .3)) { if (!b.drop) b.drop = .25 + .25 * Y.rnd(); } else ring(b, 1); b.wob = 1; continue; }
      if (b.kind === 'pine' || b.kind === 'shroom') { b.bendv += sgn(dx) * 30 * k; if (k > .3 && b.kind === 'pine') say('needles', { x: b.x, y: b.y - 12, n: 1, dir: 0 }); continue; } if (b.kind === 'cluster') { if (k > .15) ring(b, k * 2); continue; } if (b.deep || b.kind === 'wall' || b.mount >= 0 || b.kind === 'stump' || b.mode === 2) { if (k > .2) { b.wob = 1; if (b.kind !== 'mark' && b.kind !== 'boulder') say('grit', { x: b.x, y: b.deep ? b.base - 2 : b.y0 + 4, x0: b.x0, x1: b.x1, v: num(k), material: b.mat }); if (b.kind === 'wall') hurt(b, .1 * k, 0, 1, 0); } continue; }
      if (still !== 2 && b.mode === 1 && (b.touch || b.zz || linked(b))) { const up = 250 * k * Math.min(1.3, Math.sqrt(420 / b.m)); if (up > 9) { Y.wake(b); b.vy -= up; b.vx += sgn(dx) * up * .35; b.va += Y.rr(-1, 1) * up * .02; } }
    }
    for (const r of P.ropes) if (r.on && r.x1 > x - R && r.x0 < x + R && Math.abs((r.y0 + r.y1) / 2 - y) < R) Y.shake(r, x, r.y1, 0, 160 * s, R);
    for (const p of P.pools) if (x > p.x0 - R && x < p.x1 + R) Y.wave(p, clamp(x, p.x0 + 10, p.x1 - 10), 12, -60 * s); for (const q of T.plants) { const d = Math.abs(q.x - x); if (d < R && Math.abs(q.y - y) < 40) q.v += sgn(q.x - x) * 60 * s * (1 - d / R); }
  }
  const sdfGround = (x, y) => { const X = Math.floor(x), q = Math.round(y); for (let j = q - 2; j < q + 3; j++) if (j > 0 && j < H && GRID[j * W + X] === 1) return true; return false; };

  /* ---- fire ---- */
  function spill(x, y, vx) { say('spill', { x, y }); for (let i = -2; i < 3; i++) T.flames.push({ x: x + i * 7, y: y - 4, vx: vx * .3 + i * 26, vy: -40 - 20 * (i & 1), t: 0, life: 3.5 + Y.rnd() * 1.5, on: 0 }); if (T.flames.length > 40) T.flames.splice(0, T.flames.length - 40); }
  function quench(b) { b.burn = 0; b.heat = 0; say('quench', { x: b.x, y: b.y0 !== undefined ? b.y0 : b.y }); }
  function ignite(q, x, y) { say('ignite', { x, y }); return q; }
  const fires = [];
  function fire() {
    const wet = (x, y) => { const p = Y.poolAt(x); if (p && y > Y.surf(p, x) + 1) return true; for (const f of P.falls) if (x > f.x0 && x < f.x1 && y > f.y0 && y < f.y1) { const i = Math.min(f.cy.length - 1, (x - f.x0) / 2 | 0); if (y < f.cy[i] || y > f.ct[i]) return true; } return false; };
    for (let i = T.flames.length - 1; i >= 0; i--) { const f = T.flames[i]; f.t += STEP; if (!f.on) { f.vy += 700 * STEP; const nx = f.x + f.vx * STEP, ny = f.y + f.vy * STEP; if (Y.sdf(nx, f.y - 2) < 1) f.vx = 0; else f.x = nx; let y = ny; for (let q = Math.floor(f.y); q <= ny; q++) if (q >= 0 && q < H && GRID[q * W + clamp(Math.floor(f.x), 0, W - 1)]) { y = q; f.on = 1; break; } if (!f.on) for (const b of P.b) if (b.on && b.mode !== 3 && !b.ghost) { const t = Y.topOver(b, f.x - 1, f.x + 1); if (t !== null && t >= f.y - 1 && t <= ny + 1) { y = t; f.on = 2; f.vx = b.vx; break; } } if (!f.on) for (const r of P.ropes) if (r.on && r.planks && f.x > r.x0 && f.x < r.x1) { const q = Y.deck(r, f.x); if (q && q.y >= f.y - 2 && q.y <= ny + 2) { y = q.y; f.on = 2; f.vx = 0; break; } } f.y = y; } else if (f.on === 2) { f.on = 0; f.vy = 0; } if (f.t > f.life || f.y > H) T.flames.splice(i, 1); else if (wet(f.x, f.y)) { say('quench', { x: f.x, y: f.y }); T.flames.splice(i, 1); } }
    T.fireT++; const look = T.fireT % 6 === 0; if (look) fires.length = 0;
    if (look) for (const f of T.flames) fires.push([f.x - 7, f.y - 10, f.x + 7, f.y + 3]);
    for (const b of P.b) {
      if (!b.on) continue; if (b.burn > 0) { b.burn += STEP; const life = MATERIALS[b.mat].burns * (b.kind === 'pine' ? .8 : b.kind === 'plank' || b.kind === 'stick' ? .5 : 1); if (look) fires.push([b.x0 - 4, b.y0 - 9, b.x1 + 4, b.y1 + 3]); if (b.sunk > .25 || b.wetness > 7.6 || wet(b.x, b.y)) { quench(b); continue; } if (b.burn > life) burnt(b); }
      else if (look && MATERIALS[b.mat].burns && !b.char && b.heat > 0) b.heat = Math.max(0, b.heat - .01);
      if (b.burning && look && b.mode !== 2 && (b.touch || b.mode === 3)) fires.push([b.x0 - 1, b.y0 + 2, b.x1 + 1, b.y1 + 1]); if (b.burning && (b.sunk > .3 || b.wetness > 7.6)) { b.burning = 0; b.heat = 0; say('quench', { x: b.x, y: b.y }); }
    }
    for (const q of T.plants) if (q.fire > 0) { q.fire += STEP; if (look) fires.push([q.x - 7, q.y - q.h - 4, q.x + 7, q.y + 2]); if (q.fire > plantOf(q.k).burn) { q.fire = 0; q.char = 1; q.cut = 0; } else if (wet(q.x, q.y - 3)) { q.fire = 0; q.char = 1; say('quench', { x: q.x, y: q.y }); } }
    for (const q of T.trees) if (q.fire > 0) { q.fire += STEP; if (look) fires.push([q.x - 7, q.y - q.h * Math.min(1, q.fire / 2), q.x + 7, q.y + 2]); if (q.fire > 5) { q.fire = 0; q.char = 1; say('charred', { x: q.x, y: q.y - 10, kind: 'tree' }); } }
    for (const r of P.ropes) if (r.on && r.kind !== 'chain') for (let i = 0; i < r.fire.length; i++) if (r.fire[i] > 0) { r.fire[i] += STEP; r.still = 0; const x = (r.X[i] + r.X[i + 1]) / 2, y = (r.Y[i] + r.Y[i + 1]) / 2; if (look) fires.push([Math.min(r.X[i], r.X[i + 1]) - 4, Math.min(r.Y[i], r.Y[i + 1]) - 9, Math.max(r.X[i], r.X[i + 1]) + 4, Math.max(r.Y[i], r.Y[i + 1]) + 3]); if (wet(x, y)) { r.fire[i] = 0; r.heat[i] = 0; say('quench', { x, y }); } else if (r.fire[i] > (r.planks ? 3.2 : 1.6)) { r.fire[i] = 0; r.char[i] = 1; if (r.planks && r.planks[i].on) { r.planks[i].on = 0; say('crumble', { x, y, material: 'wood' }); } say('cutrope', { x, y, kind: r.kind, burnt: 1 }); Y.cutRope(r, i); break; } }
    if (!look || !fires.length) return; const near = (x0, y0, x1, y1) => { for (const f of fires) if (f[0] < x1 && f[2] > x0 && f[1] < y1 && f[3] > y0) return true; return false; }, dt = 6 * STEP;
    for (const b of P.b) if (b.on && !b.burn && !b.char && b.wetness <= 0) { const m = MATERIALS[b.mat]; if (b.kind === 'lamp' && !b.burning && near(b.x0, b.y0, b.x1, b.y1) && (b.heat += dt / .4) >= 1) { b.burning = 1; b.heat = 0; ignite(b, b.x, b.y); } if (!m.burns) continue; if (near(b.x0, b.y0, b.x1, b.y1)) { b.heat += dt / m.catches; if (b.heat >= 1) { b.burn = STEP; b.zz = 0; ignite(b, b.x, b.y); } } }
    for (const q of T.trees) if (!q.fire && !q.char && !q.gone && near(q.x - 4, q.y - q.h * .6, q.x + 4, q.y)) { q.heat += dt / 1.1; if (q.heat >= 1) { q.fire = STEP; ignite(q, q.x, q.y); } }
    for (const q of T.plants) if (!q.fire && !q.char && plantOf(q.k).burn && near(q.x - 3, q.y - (q.cut ? 3 : q.h), q.x + 3, q.y)) { q.heat += dt / .16; if (q.heat >= 1) { q.fire = STEP; ignite(q, q.x, q.y); } }
    for (const r of P.ropes) if (r.on && r.kind !== 'chain') for (let i = 0; i < r.fire.length; i++) if (!r.fire[i] && !r.char[i]) { const x = (r.X[i] + r.X[i + 1]) / 2, y = (r.Y[i] + r.Y[i + 1]) / 2; if (near(x - 2, y - 2, x + 2, y + 2)) { r.heat[i] += dt / (r.planks ? .55 : .2); if (r.heat[i] >= 1) { r.fire[i] = STEP; ignite(r, x, y); } } }
  }
  function burnt(b) {
    b.burn = 0; b.char = 1; if (b.kind === 'pine') { fell(b, sgn(b.bend || 1)); return; } if (b.kind === 'plank' || b.kind === 'stick' || b.kind === 'board' || b.kind === 'round' || b.mat === 'leaf') { say('crumble', { x: b.x, y: b.y, material: b.mat, char: 1 }); Y.remove(b); return; }
    b.hp *= .5; b.state = 0; say('charred', { x: b.x, y: b.y, kind: b.kind }); if (/^(raft44|log|logend|frame|beam|bpost)$/.test(b.kind)) smash(b, 0, 1, 0);
  }

  /* ---- ropes, bridges, vines as targets ---- */
  function knockPlank(r, i, dir, power) { const p = r.planks[i]; p.on = 0; const x = (r.X[i] + r.X[i + 1]) / 2, y = (r.Y[i] + r.Y[i + 1]) / 2, q = spawn('plank', x, y - 3, { v: p.v, sp: KINDS.plank.sp[p.v], vx: dir * (40 + 50 * power), vy: -60 - 40 * power, va: dir * 9, char: r.char[i] ? 1 : 0, from: r.of === undefined ? -1 : r.of }); if (r.fire[i] && q) q.burn = .5; say('plank', { x, y, dir, power, material: 'wood', re: r.re || p.re }); return q; }
  function hitRope(r, h) {
    if (h.move === 'arrow' && h.from === 'monster' && LV.one) { if (!r.planks) return false; const q = Y.deck(r, (h.x0 + h.x1) / 2); if (!q || h.y1 < q.y || h.y0 > q.y + 5) return false; Y.shake(r, h.x0, h.y0, h.dir * 20, 0, 20); return true; }
    if (r.noId === h.id || h.x1 < r.x0 || h.x0 > r.x1 || h.y1 < r.y0 || h.y0 > r.y1) return false; let best = -1, bd = 1e9; const cx = clamp(h.dir > 0 ? h.x0 + 20 : h.x1 - 20, h.x0, h.x1), cy = (h.y0 + h.y1) / 2;
    for (let i = 0; i < r.X.length - 1; i++) { const x = (r.X[i] + r.X[i + 1]) / 2, y = (r.Y[i] + r.Y[i + 1]) / 2; if (x < h.x0 || x > h.x1 || y < h.y0 || y > h.y1) continue; const d = Math.abs(x - cx) + Math.abs(y - cy); if (d < bd) { bd = d; best = i; } } if (best < 0) return false;
    r.noId = h.id; const i = best, x = (r.X[i] + r.X[i + 1]) / 2, y = (r.Y[i] + r.Y[i + 1]) / 2; Y.shake(r, x, y, h.dir * (90 + 50 * h.power), r.planks ? 90 * h.power : -20, 40); if (h.from === 'thrown' && h.power < 2.5) return false;
    if (r.planks) {
      let did = 0; for (let k = 0; k < r.planks.length; k++) { const p = r.planks[k], X = (r.X[k] + r.X[k + 1]) / 2, Yy = (r.Y[k] + r.Y[k + 1]) / 2; if (X < h.x0 || X > h.x1 || Yy < h.y0 || Yy > h.y1) continue; if (p.on) { p.hp -= k === i || h.power >= 3 ? damageOf(h.power) : 0; if (p.hp <= 0) { knockPlank(r, k, h.dir, h.power); did = 1; } } }
      if ((i === 0 || i === r.X.length - 2) && h.from === 'hero' && !r.planks[i].on) { say('cutrope', { x, y, kind: 'bridge' }); Y.cutRope(r, i); } else if (!did) say('creak', { x, y, v: .6 }); return true;
    }
    if (r.kind === 'chain' && h.power < 3) { say('knock', { x, y, material: 'metal', dir: h.dir }); return true; } say('cutrope', { x, y, kind: r.kind, dir: h.dir }); const two = Y.cutRope(r, i); for (const q of two) q.noId = h.id; return true;
  }
  function hitPlants(h) {                                              // grass is no armour: it is cut without stopping the blade (no hit event)
    const real = (h.from === 'hero' && h.move !== 'slamwave') || h.power > 1.2 && h.from !== 'hero'; for (const q of T.plants) { if (q.x < h.x0 - 3 || q.x > h.x1 + 3 || q.y - q.h > h.y1 || q.y < h.y0) continue; q.v += h.dir * (12 + 8 * h.power); if (real && !q.cut && !q.char && h.y1 > q.y - q.h * .7) { q.cut = 1; if (q.fire) q.fire = 0; say('cut', { x: q.x, y: q.y - q.h * .6, dir: h.dir, kind: q.k, n: 1 }); } }
  }
  function hitTrees(h) {
    const real = h.from === 'hero' || h.power > 1.2; let n = 0; for (const q of T.trees) { if (q.gone || q.noId === h.id || q.x + q.w * .6 < h.x0 || q.x - q.w * .6 > h.x1 || q.y - q.h > h.y1 || q.y < h.y0) continue; q.noId = h.id; q.v += h.dir * (12 + 7 * h.power); noise(q.x, .5); if (n++ < 2) say('needles', { x: q.x, y: Math.max(q.y - q.h * .55, h.y0), n: q.char ? .3 : h.power, dir: h.dir, kind: 'tree' });
      if (!real || h.from === 'thrown' || h.move === 'slamwave') continue; q.hp -= h.move === 'slam' ? 9 : damageOf(h.power); if (q.hp <= 0) { q.gone = 1; q.fire = 0; if (q.h > 38) { const st = spawn('stump', q.x, q.y, { char: q.char }); if (st) st.noId = h.id; const t = spawn(q.char ? 'burnt' : 'trunk', q.x, q.y - 33, { char: q.char, a: h.dir * .1, va: h.dir * 1.3, vx: h.dir * 14, noId: h.id }); if (t) t.pass = 'f' + t.seq; } else for (let i = 0; i < 2; i++) { const t = spawn('stick', q.x, q.y - 8 - i * 7, { v: i, a: Y.rr(-1, 1), vx: h.dir * Y.rr(40, 140), vy: -Y.rr(30, 110), char: q.char, noId: h.id }); if (!t) break; } say('felled', { x: q.x, y: q.y - 20, dir: h.dir, material: 'wood' }); } }
  }
  /* steel on the rock of the level itself: sparks, a chip, a scar that stays */
  function hitRock(h) {
    const scar = (x, y, p) => { say('clank', { x, y, dir: h.dir, power: p, material: 'stone' }); noise(x, .5); T.scars.push({ x: Math.round(x), y: Math.round(y), d: h.dir, p: p >= 3 ? 1 : 0 }); if (T.scars.length > 24) T.scars.shift(); };
    if (h.move === 'blade') { const x = Math.round(h.dir > 0 ? h.x1 : h.x0), y = Math.round((h.y0 + h.y1) / 2), q = x > 1 && x < W - 1 && y > 0 && y < H && GRID[y * W + x] === 1 ? 1 : 0; if (q !== T.bladeIn && T.clank !== h.id) { T.bladeIn = q; if (x > 6 && x < W - 6) scar(x, y, 1); } return; }
    if (T.clank === h.id || h.move === 'bash' || h.move.startsWith('slam')) return; const d = h.dir; for (let i = HALF; i < (h.move === 'swing3' ? 46 : 36); i++) { const x = Math.round(S.x + d * i); if (x < 1 || x >= W - 1) return; for (let y = Math.round(S.y) - 30; y < S.y - 11; y += 5) if (y > 0 && GRID[y * W + x] === 1) { T.clank = h.id; return scar(x, y, h.power); } }
  }
  function hitWater(h) {
    for (const p of P.pools) if (h.x1 > p.x0 && h.x0 < p.x1) { const x = clamp((h.x0 + h.x1) / 2, p.x0, p.x1), y = Y.surf(p, x); if (h.y1 > y - 6 && h.y0 < y + 14) { const fly = h.move === 'blade'; Y.wave(p, x, fly ? 5 : 14, fly ? -46 : -14 * h.power); if (fly ? (T.skim = (T.skim + 1) % 4) === 0 : T.sliced !== h.id) say('skim', { x, y, dir: h.dir, power: h.power, move: h.move }); T.sliced = h.id; } }
    for (const f of P.falls) if (h.x1 > f.x0 && h.x0 < f.x1 && h.y1 > f.y0 && h.y0 < f.y1 && h.from === 'hero') { const y0 = Math.max(h.y0, f.y0 + 2); if (Y.part(f, h.x0, h.x1, y0, h.y1) && T.parted !== h.id) { T.parted = h.id; say('part', { x: clamp((h.x0 + h.x1) / 2, f.x0, f.x1), y: clamp(h.y0 + 18, f.y0, f.y1), dir: h.dir, power: h.power }); } }
  }

  /* ---- everything is a target ---- */
  for (let i = 0; i < BODIES; i++) { const n = i, B = () => P.b[n], R = { x0: 0, y0: 0, x1: 0, y1: 0 }; addTarget({ state: {}, body: n, get material() { const b = B(); return b ? b.mat : 'stone'; }, step() { }, box() { const b = B(); if (!b || !b.on || b.mode === 3) return null; const q = KINDS[b.kind].hitbox; if (q) { R.x0 = b.x + q[0]; R.x1 = b.x + q[2]; R.y0 = b.y1 + q[1]; R.y1 = b.y1; return R; } return b; }, hit: h => hit(B(), h) }); }
  for (let i = 0; i < ROPES; i++) { const n = i; addTarget({ state: {}, get material() { const r = P.ropes[n]; return r && r.planks ? 'wood' : r && r.kind === 'chain' ? 'metal' : r && r.kind === 'vine' ? 'leaf' : 'rope'; }, step() { }, box() { const r = P.ropes[n]; return r && r.on && r.x1 !== undefined ? r : null; }, hit: h => hitRope(P.ropes[n], h) }); }
  const all = { x0: 0, y0: -300, x1: W, y1: H }; addTarget({ state: {}, material: 'leaf', step() { }, box: () => all, hit(h) { hitPlants(h); hitTrees(h); if (h.from === 'hero') { hitWater(h); hitRock(h); } return false; } });

  /* ---- the hero among the things ---- */
  const rock = (x, y) => { const xi = Math.floor(x + .5), x0 = xi - HALF, x1 = xi + HALF, y1 = Math.floor(y); if (x0 < 2 || x1 > W - 1) return true; for (let j = Math.max(0, y1 - BH); j < Math.min(H, y1); j++) for (let i = x0; i < x1; i++) if (GRID[j * W + i] === 1) return true; return false; };
  const standable = b => b.on && b.mode !== 3 && KINDS[b.kind].stand && !(b.piece && (b.r || b.hh) < 4 && (b.r || b.hw) < 5) && (!b.ghost || b.kind === 'shroom' || b.kind === 'beam' || b.deep) && !(b.mine > 0);
  const topOf = (b, x) => { const t = Y.topOver(b, x - HALF + 1, x + HALF - 1); return t === null ? null : t + b.dip; };
  let sup = { y: 0, kind: 0, n: -1 };
  function support(x, a, e, best) {                                     // rows a..e, as in sim.js; only better (higher) than best
    sup.kind = 0; const see = (y, kind, n) => { if (y >= a && y <= e && y < best) { best = y; sup.y = y; sup.kind = kind; sup.n = n; } };
    if (T.climb >= 0) see(Math.round(T.climbY), 6, T.climb);
    for (const b of P.b) { if (!b || !standable(b) || x + HALF <= b.x0 || x - HALF >= b.x1 || b.y0 > e + 2 || b.y1 < a - 6) continue; const t = topOf(b, x); if (t === null) continue; let y = Math.round(t); if (y < a && b.mode === 1 && !b.zz && b.vy < -20 && y > a - 5) y = a; see(y, 6, b.n); }
    for (const r of P.ropes) if (r.on && r.planks && x > r.x0 - 4 && x < r.x1 + 4) { let y = 1e9; for (const d of [-4, 0, 4]) { const q = Y.deck(r, x + d); if (q && q.y < y) y = q.y; } if (y < 1e8) { y = Math.round(y); if (y < a && y > a - 4) y = a; see(y, 7, r.n); } }
    return sup.kind ? sup : null;
  }
  const hard = b => b.on && b.mode !== 3 && KINDS[b.kind].solid && !b.ghost;
  function blocked(xi, y1) { for (const b of P.b) if (b && hard(b) && !b.inside && Y.overRect(b, xi - HALF, y1 - BH, xi + HALF, y1, b.mode === 2 ? .4 : 3)) return true; return false; }
  const surface = () => { if (S.kind === 7) return 'wood'; const b = P.b[S.standing]; return b ? MATERIALS[b.mat].sound === 'clay' || MATERIALS[b.mat].sound === 'metal' ? 'stone' : MATERIALS[b.mat].sound : 'moss'; };

  /* ---- [one] the same things under the feet of others: skeletons and loose bones. What moves fast, is small, round and loose, or throws things up carries nobody ---- */
  const shelf = []; let shelfAt = -1; const fl = { y: 0, kind: 0, n: -1 };
  const carries = b => { const k = KINDS[b.kind]; if (!b.on || b.mode === 3 || !k.stand || k.bouncy || (b.piece && (b.r || b.hh) < 4) || (b.ghost && b.kind !== 'beam' && !b.deep) || (b.r && b.mode === 1 && !(b.zz && b.r > 15))) return false; return b.mode !== 1 || b.zz || (Math.abs(b.vx) < 70 && Math.abs(b.vy) < 90) || linked(b); };
  /* the highest row between a and e that carries something at x: { y, kind: 6 a thing, 7 a bridge, n } or null */
  function floor(x, a, e, half = HALF - 1) {
    if (shelfAt !== P.tick) { shelfAt = P.tick; shelf.length = 0; for (const b of P.b) if (carries(b)) shelf.push(b); } let best = 1e9; fl.kind = 0;
    for (const b of shelf) { if (!b.on || b.mode === 3 || x + half <= b.x0 || x - half >= b.x1 || b.y0 > e + 1 || b.y1 < a) continue; const t = Y.topOver(b, x - half, x + half); if (t === null) continue; const y = Math.round(t + b.dip); if (y >= a && y <= e && y < best) { best = fl.y = y; fl.kind = 6; fl.n = b.n; } }
    for (const r of P.ropes) if (r.on && r.planks && x > r.x0 - 4 && x < r.x1 + 4 && r.y0 < e + 2 && r.y1 > a - 2) { let y = 1e9; for (const d of half > 2 ? [-4, 0, 4] : [0]) { const q = Y.deck(r, x + d); if (q && q.y < y) y = q.y; } y = Math.round(y); if (y >= a && y <= e && y < best) { best = fl.y = y; fl.kind = 7; fl.n = r.n; } }
    return fl.kind ? fl : null;
  }
  /* something hard in the way from one place to the next. Who is already inside it may leave */
  const stops = (xi, y1, was) => { for (const b of P.b) if (b && hard(b) && b.x1 > xi - 20 && b.x0 < xi + 20 && Y.overRect(b, xi - HALF, y1 - BH, xi + HALF, y1 - 2, 2) && !Y.overRect(b, was - HALF, y1 - BH, was + HALF, y1 - 2, 2)) return true; return false; };
  /* his weight on it */
  function bear(kind, n, x, m) { if (kind === 7) { const r = P.ropes[n], q = r && r.on && Y.deck(r, x); if (q) Y.press(r, q.i, q.f, 8); } else { const b = P.b[n]; if (b && b.on && b.mode === 1 && !b.zz) { b.vy += m * BODY_G * STEP / b.m * .5; b.va += (clamp(x, b.x0, b.x1) - b.x) * m * BODY_G * STEP * .3 / b.i; } } }
  const burns = (x0, y0, x1, y1) => { for (const f of fires) if (f[0] < x1 && f[2] > x0 && f[1] < y1 && f[3] > y0) return true; return false; };
  const between = (xa, xb, y) => { for (const b of P.b) if (b && b.on && b.kind === 'wall' && b.x > Math.min(xa, xb) && b.x < Math.max(xa, xb) && b.y0 < y && b.y1 > y - 20) return true; return false; };

  /* before he moves: carry him along, let him step onto low things, shove what is in the way */
  function pre(input) {
    for (const b of P.b) if (b && hard(b)) b.inside = Y.overRect(b, S.x - HALF, S.y - BH, S.x + HALF, S.y, b.mode === 2 ? .8 : 3.5) ? 1 : 0;
    if (S.mode !== 'play') return; const left = input & 1, right = input & 2, dir = right && !left ? 1 : left && !right ? -1 : 0; T.climb = -1;
    if (S.ground && S.kind === 6) { const b = P.b[S.standing]; if (b && b.on && standable(b)) { if (T.rideN === b.n) { const dx = clamp(b.x - T.rideX, -6, 6); if (dx && !rock(S.x + dx, S.y)) S.x += dx; } const t = topOf(b, S.x); if (t !== null) { const y = Math.round(t); if (y !== S.y && Math.abs(y - S.y) < 9 && !(y < S.y && rock(S.x, y))) S.y = y; } } }
    if (S.ground && S.kind === 7) { const r = P.ropes[S.standing], q = r && r.on && Y.deck(r, S.x); if (q) { const y = Math.round(q.y); if (Math.abs(y - S.y) < 9 && !rock(S.x, y)) S.y = y; } }
    const f = dir || 0; if (!f && Math.abs(S.vx) < 5) return; const vx = S.vx;
    for (const b of P.b) {
      if (!b || !b.on || b.mode === 3 || (b.ghost && !b.deep && b.kind !== 'stump') || b.mine > 0 || (S.ground && S.kind === 6 && S.standing === b.n) || b.x0 > S.x + 26 || b.x1 < S.x - 26) continue; const k = KINDS[b.kind], run = b.deep || b.kind === 'stump' ? 'climb' : k.run; if (!run) continue;
      if (run === 'climb' || (run === 'shove' && b.zz && !b.r && b.hh > 9 && false)) { if (!S.ground || !k.stand || b.vx * b.vx + b.vy * b.vy > 3600) continue; const t = Y.topOver(b, S.x + f * 2 - HALF + 1, S.x + f * 2 + HALF - 1); if (t === null) continue; const up = S.y - t; if (up > 2.5 && up < 15 && b.y1 > S.y - 12 && !rock(S.x, S.y - 3) && !(S.kind === 6 && S.standing === b.n)) { T.climb = b.n; T.climbY = Math.max(t, S.y - 2.6); S.y = Math.round(T.climbY); } continue; }
      if (!Y.overRect(b, f > 0 ? S.x + HALF - 3 : S.x - HALF - 2, S.y - BH + 2, f > 0 ? S.x + HALF + 2 : S.x - HALF + 3, S.y - 1)) { if (!(run === 'kick' && Y.overRect(b, S.x - HALF, S.y - 8, S.x + HALF, S.y))) continue; }
      if (Math.abs(vx) < 12 || b.mode !== 1) continue; const d = sgn(vx), ahead = (b.x - S.x) * d > -3; if (!ahead) continue;
      if (run === 'kick') { if (b.vx * d < 40 && Math.abs(vx) > 60) { b.vx = d * (Math.abs(vx) * Y.rr(.7, 1.35)); b.vy -= Y.rr(20, 80); b.va += d * Y.rr(4, 10); Y.wake(b); say('kick', { x: b.x, y: b.y, material: b.mat, v: .4 }); } continue; }
      const goal = d * Math.min(Math.abs(vx) * 1.04, run === 'push' ? 52 : 200), acc = (run === 'push' ? 420 : 1500) * STEP; if (b.vx * d < Math.abs(goal)) { if (b.zz) say('scrape', { x: b.x, y: b.y1, material: b.mat, m: Math.round(b.m) }); Y.wake(b); const dv = Math.min(acc, Math.abs(goal) - b.vx * d) * d; b.vx += dv; if (b.r) b.va += dv / b.r; else if (b.kind === 'jar' || b.kind === 'post' || b.kind === 'lamp' || b.kind === 'glow') b.va += dv * .035; }
      if (run === 'push') { const cap = Math.abs(b.vx) + 8; if (Math.abs(S.vx) > cap) S.vx = d * cap; }
    }
  }
  /* things that fall on him glance off: he is never squeezed and never harmed */
  function touchHero() {
    const x0 = S.x - HALF, x1 = S.x + HALF, y0 = S.y - BH;
    for (const b of P.b) {
      if (!b.on || b.mode !== 1 || b.zz || b.mine > 0 || b.bonk > 0 || (S.kind === 6 && S.ground && S.standing === b.n) || b.m < 60 || b.x1 < x0 || b.x0 > x1 || b.y1 < y0 || b.y0 > S.y) continue; if (!Y.overRect(b, x0, y0 - 1, x1, S.y - 4)) continue;
      const fall = b.vy - Math.min(0, S.vy); if (b.y1 < y0 + 14 && fall > 90 && !linked(b)) { const v = b.vy; b.vy = -Math.abs(b.vy) * .32 - 30; b.vx += sgn(b.x - S.x || 1) * (50 + v * .15); b.va += sgn(b.x - S.x) * 2; b.bonk = .35; say('bonk', { x: b.x, y: y0, v: num(v), m: Math.round(b.m), material: b.mat }); const k = KINDS[b.kind]; if (k.brk && v * .9 > k.brk) smash(b, sgn(b.x - S.x), 2, 0); else if (k.brk && v * .9 > k.brk * .6) hurt(b, .4, 1, 1, 0); }
      else if (!linked(b) && b.y < S.y - 8 && (KINDS[b.kind].solid || b.y1 < y0 + 9)) { b.vx += sgn(b.x - S.x || 1) * 500 * STEP; }
    }
    const bn = T.bump || 0; if (bn > 0) T.bump = bn - STEP;
  }
  /* his weight, his landings and his steps */
  function weight() {
    const on6 = S.ground && S.kind === 6, b = on6 ? P.b[S.standing] : null; let land = 0, slam = 0; for (const e of S.events) if (e.type === 'land') { land = e.v; slam = e.slam ? 1 : 0; }
    for (const e of S.events) if (e.type === 'slam') { shock(e.x, e.y, Math.min(1, .5 + .17 * (e.power - 3)), 1, T.joltSlam === false ? 2 : 0); noise(e.x, 1); } else if (e.type === 'slamsplash') { const p = Y.poolAt(S.x); if (p) { Y.wave(p, S.x, 16, 250); noise(S.x, 1); say('plunge', { x: S.x, y: e.y, v: 640, m: 700, material: 'flesh' }); } }
    if (b && b.on) {
      const t = topOf(b, S.x), load = HERO_W + (S.grab && S.grab.b >= 0 ? Math.min(160, P.b[S.grab.b].m * .15) : 0); if (b.mode === 1 && !b.zz) { let px = S.x; if (b.r && Math.abs(px - b.x) < 5) px = b.x; if (!b.r && Math.abs(px - b.x) < 3) px = b.x; b.vy += load * BODY_G * STEP / b.m * (b.sunk > 0 ? 1 : .6); b.va += (clamp(px, b.x0, b.x1) - b.x) * load * BODY_G * STEP * .6 / b.i; } else if (b.zz && Math.abs(S.x - T.load) > 3) { Y.wake(b); T.load = S.x; }
      if (b.r && b.r < 12 && b.mode === 1 && b.sunk <= 0) { b.vx *= .965; b.va *= .965; }      // under his weight a small ball does not run away with him
      if (land > 90) { b.dipv += land * .16; if (b.mode === 1) { Y.push(b, 0, HERO_W * land * .5, S.x, t || b.y); } if (land > 250) say('grit', { x: S.x, y: b.y1, x0: b.x0, x1: b.x1, v: num(land), material: b.mat }); if (land > 470 && /^slab|^half|^raft|^board/.test(b.kind)) hurt(b, (land - 430) / 200, 0, 2, 0); if (!b.on) return; }      // from high up he goes right through it
      if (KINDS[b.kind].bouncy && land > 60) { const high = S.prevIn & 4; b.dipv += land * .5 + 60; S.ground = false; S.vy = -(slam ? 610 : high ? 540 : clamp(land * .9, 330, 430)); S.jumping = false; S.airT = 0; S.jumpT = 0; S.slam.calm = .16; say('boing', { x: S.x, y: S.y, v: 1, hero: 1 }); }
    }
    if (S.ground && S.kind === 7) { const r = P.ropes[S.standing]; const q = r && r.on && Y.deck(r, S.x); if (q) { Y.press(r, q.i, q.f, 9 + (land > 60 ? Math.min(230, land * .5) : 0)); if (land > 420) { say('creak', { x: S.x, y: S.y, v: 1 }); } } }
    if (land) { const s = clamp((land - 430) / 130, 0, 1); if (slam && s > 0) shock(S.x, S.y, .12 + .88 * s, 0, T.joltSlam === false ? 2 : 0);      /* only the slam shakes the ground, a landing after a jump does not */ if (land > 200) noise(S.x, .35); } for (const e of S.events) if (e.type === 'swing') noise(S.x + S.face * 20, e.move === 'swing3' ? .5 : .34); else if (e.type === 'throw') noise(S.x + S.face * 30, .5);
    if (S.act === 'swing3' && S.ground && S.actT >= .165 && S.actT - STEP < .165) shock(S.x + S.face * 34, S.y, .5, 0, T.jolt === false); T.rideN = b && b.on ? b.n : -1; if (b) T.rideX = b.x;
    // water under his feet, and the falls he stands in
    const p = Y.poolAt(S.x), deep = p && S.y > Y.surf(p, S.x) + 1 && S.y < p.bed + 9; if (deep && T.wasPool < 0) { Y.wave(p, S.x, 9, Math.max(40, Math.abs(S.vy) * .5)); } if (deep && Math.abs(S.vx) > 30) Y.wave(p, S.x + sgn(S.vx) * 8, 5, -7); T.wasPool = deep ? 1 : -1;
    for (const f of P.falls) if (S.x + HALF > f.x0 && S.x - HALF < f.x1 && S.y > f.y0 && S.y - BH < f.y1) { Y.part(f, S.x - HALF, S.x + HALF, S.y - BH - 2, S.y); S.wet = 1; }
    // a place to come back to after a fall into deep water
    if (S.ground && S.kind <= 2 && S.mode === 'play' && !S.inWater) { T.safeT += STEP; if (T.safeT > .15 && !LV.water.some(w => w.kind === 'deep' && S.x > w.x0 - 12 && S.x < w.x1 + 12) && !P.b.some(b => b.on && b.kind === 'soft' && S.x > b.x0 - 8 && S.x < b.x1 + 8)) { T.safeX = S.x; T.safeY = S.y; } } else T.safeT = 0;
  }
  function putBack() { S.x = T.safeX; S.y = T.safeY; S.vx = S.vy = 0; S.kind = 1; S.ground = true; for (let i = 0; i < 40 && rock(S.x, S.y); i++) S.y--; S.foot = S.y; S.landT = 9; }

  /* ---- small things each step ---- */
  function little() {
    let pieces = 0, oldest = null;
    for (const b of P.b) {
      if (!b.on) continue; b.age += STEP; if (b.quiet > 0) b.quiet -= STEP; if (b.mine > 0) b.mine -= STEP; if (b.bonk > 0) b.bonk -= STEP; if (b.hurled > 0) b.hurled -= STEP; if (b.ring > 0) b.ring = Math.max(0, b.ring - STEP * .9); if (b.wob) b.wob = Math.abs(b.wob) < .03 ? 0 : b.wob * .97;
      if (b.dip || b.dipv) { b.dipv += (-b.dip * 520 - b.dipv * 20) * STEP; b.dip = clamp(b.dip + b.dipv * STEP, -2, KINDS[b.kind].bouncy ? 9 : 3); if (Math.abs(b.dip) < .05 && Math.abs(b.dipv) < .5) b.dip = b.dipv = 0; }
      if (b.bend || b.bendv) { b.bendv += (-b.bend * 70 - b.bendv * 2.6) * STEP; b.bend = clamp(b.bend + b.bendv * STEP, -4, 4); if (Math.abs(b.bend) < .02 && Math.abs(b.bendv) < .05) b.bend = b.bendv = 0; }
      if (b.drop > 0) { b.drop -= STEP; b.wob = 1; if (b.drop <= 0) { b.drop = 0; T.holes.push({ sp: 'crystal_hang_stub', x: b.x, y: b.y0, k: 0 }); free(b, 0); b.lampless = 1; say('snap', { x: b.x, y: b.y0, material: 'crystal' }); } }
      if (b.mode === 1 && b.r && (b.kind === 'pot' || b.kind === 'cup') && b.touch && !b.zz && Math.abs(b.vx) < 70) b.va += (-sinD(b.a) * 90 - b.va * 3) * STEP;
      if (b.pass && b.age > .25) b.pass = 0; if (b.mode === 1 && !b.piece && b.y > H + 20) Y.remove(b);
      for (const f of P.falls) if (b.mode !== 2 && b.x1 > f.x0 && b.x0 < f.x1 && b.y1 > f.y0 && b.y0 < f.y1 && !(b.x1 - b.x0 < 7)) { const c = Y.part(f, b.x0, b.x1, b.y0, b.y1); b.wetness = 8; if (c) say('part', { x: b.x, y: b.y0, dir: 0, power: 0 }); if (b.mode === 1 && !b.zz) b.vy += 240 * STEP; }
      if (S.mode === 'play' && b.mode === 2 && (b.mount >= 0 || b.kind === 'cluster' || b.kind === 'stump') && Math.abs(S.x - b.x) < 9 && S.y > b.y0 && S.y - BH < b.y1 && Math.abs(S.vx) > 30 && b.brushed !== S.face) { b.brushed = S.face; b.bendv += sgn(S.vx) * 7; if (b.kind === 'cluster') ring(b, .5); else say('rustle', { x: b.x, y: b.y, kind: b.kind }); }
      if (b.kind === 'wall' && S.mode === 'play' && (S.prevIn & 3) && Math.abs(S.vx) < 2 && S.ground && Math.abs(S.x - b.x) < b.hw + 9) { b.lean = (b.lean || 0) + STEP; if (b.lean > .3) { b.lean = 0; b.wob = .6; say('grit', { x: b.x, y: b.y0 + 6, x0: b.x0, x1: b.x1, v: .2, material: 'stone' }); } }
      if (b.kind === 'pine' && S.mode === 'play' && Math.abs(S.x - b.x) < 9 && S.y > b.y0 && Math.abs(S.vx) > 50 && b.brushed !== S.face) { b.brushed = S.face; b.bendv += sgn(S.vx) * 7; say('rustle', { x: b.x, y: b.y }); } else if (b.brushed && Math.abs(S.x - b.x) > 16) b.brushed = 0;
      if (b.kind === 'shroom' || b.kind === 'cap') for (const q of P.b) if (q.on && q.mode === 1 && !q.zz && q !== b && q.vy > 60 && q.x > b.x0 && q.x < b.x1 && q.y1 > b.y0 - 2 && q.y1 < b.y0 + 12 && !(q.bonk > 0)) { q.vy = -q.vy * .9 - 40; q.bonk = .08; b.dipv += 120; say('boing', { x: q.x, y: b.y0, v: .7 }); }
      if (b.piece) { pieces++; if (b.zz && !(b.die > 0) && (!oldest || b.seq < oldest.seq)) oldest = b; } if (b.die > 0) { b.die -= STEP; if (b.die <= 0) { say('crumble', { x: b.x, y: b.y, material: b.mat }); Y.remove(b); } }
    }
    if (pieces > (LV.one ? PIECES_ONE : PIECES_MAX) && oldest) oldest.die = .6;
    for (let i = T.rings.length - 1; i >= 0; i--) { const w = T.rings[i], r0 = w.r; w.r += 260 * STEP; for (const b of P.b) if (b.on && MATERIALS[b.mat] === MATERIALS.crystal && b.mode !== 3 && (b.kind === 'cluster' || b.kind === 'spike' || b.kind === 'glow')) { const d = Math.sqrt((b.x - w.x) ** 2 + (b.y - w.y) ** 2); if (d >= r0 && d < w.r) { ring(b, 2 * (1 - w.r / 150)); if (w.r < 74) hurt(b, w.p / b.hp * (1 - w.r / 200), sgn(b.x - w.x), 1.5, 0); } } if (w.r > 140) T.rings.splice(i, 1); }
    for (const q of T.trees) { if (q.gone) continue; if (S.mode === 'play' && Math.abs(q.x - S.x) < 7 && Math.abs(q.y - S.y) < 24 && Math.abs(S.vx) > 50) { if (!q.near) { q.near = 1; q.v += sgn(S.vx) * 5; say('rustle', { x: q.x, y: q.y - q.h * .4 }); } } else if (q.near && Math.abs(q.x - S.x) > 16) q.near = 0; if (q.b || q.v) { q.v += (-q.b * 60 - q.v * 2.4) * STEP; q.b = clamp(q.b + q.v * STEP, -6, 6); if (Math.abs(q.b) < .03 && Math.abs(q.v) < .1) q.b = q.v = 0; } }
    const odd = P.tick & 1; for (const q of T.plants) {
      if (S.mode === 'play' && Math.abs(q.x - S.x) < 9 && q.y > S.y - 20 && q.y - q.h < S.y) { const v = S.vx; if (Math.abs(v) > 15) q.v += (clamp(v / 26, -4, 4) - q.b) * .32 * 14 * STEP * 8; else q.v += (sgn(q.x - S.x) * 1.5 - q.b) * 30 * STEP; }
      if (q.b || q.v) { q.v += (-q.b * 120 - q.v * 7) * STEP; q.b = clamp(q.b + q.v * STEP, -4, 4); if (Math.abs(q.b) < .03 && Math.abs(q.v) < .1) q.b = q.v = 0; }
    }
    if (odd) for (const b of P.b) if (b.on && b.mode === 1 && !b.zz && b.vx * b.vx > 300) for (const q of T.plants) if (q.x > b.x0 - 3 && q.x < b.x1 + 3 && q.y > b.y0 && q.y - q.h < b.y1) q.v += clamp(b.vx * .03, -5, 5);
    for (const r of P.ropes) if (r.on && r.kind !== 'bridge' && S.mode === 'play' && S.x > r.x0 - 6 && S.x < r.x1 + 6 && S.y > r.y0 && S.y - BH < r.y1 && Math.abs(S.vx) > 20) Y.shake(r, S.x, clamp(S.y - 14, r.y0, r.y1), S.vx * .05, 0, 22);
    for (let i = T.holes.length - 1; i >= 0 && T.holes.length > 60; i--) T.holes.splice(0, 1); animals();
  }
  function animals() {
    const loud = T.noise; T.noise = Math.max(0, T.noise - STEP * 3);
    for (const c of T.critters) {
      c.t += STEP; const d = Math.abs(S.x - c.x), near = S.mode === 'play' && d < 34 && Math.abs(S.y - c.y) < 50 && (Math.abs(S.vx) > 30 || !S.ground || d < 14), heard = loud > .3 && Math.abs(T.noiseX - c.x) < 40 + 130 * loud, away = S.x < c.x ? 1 : -1;
      if (c.k === 'moth') { const a = c.t * 2.1; if (near || heard) c.st = 1; c.st = Math.max(0, c.st - STEP * .4); c.x = c.hx + (11 + 26 * c.st) * sinD(a); c.y = c.hy + (6 + 14 * c.st) * sinD(a * 1.9 + 1) - 20 * c.st; continue; }
      if (c.st === 0) { if (near || heard) { c.st = 1; c.t = 0; c.f = heard && !near ? (T.noiseX < c.x ? 1 : -1) : away; c.vx = c.f * (c.k === 'frog' ? Y.rr(60, 95) : Y.rr(50, 90)); c.vy = c.k === 'frog' ? -Y.rr(150, 200) : -Y.rr(60, 110); say('flee', { x: c.x, y: c.y, kind: c.k }); } }
      else if (c.st === 1 && c.k === 'frog') { c.vy += 620 * STEP; const nx = clamp(c.x + c.vx * STEP, 10, W - 10), ny = c.y + c.vy * STEP; if (Y.sdf(nx, c.y - 4) < 2) c.vx = 0; else c.x = nx; let y = ny, l = 0; for (let q = Math.floor(c.y); q <= ny; q++) if (q > 0 && q < H && GRID[q * W + Math.floor(c.x)]) { y = q; l = 1; break; } c.y = y; const p = Y.poolAt(c.x); if (p && c.y > Y.surf(p, c.x) + 3) { Y.wave(p, c.x, 5, 50); say('plunge', { x: c.x, y: p.y, v: 60, m: 20, material: 'flesh' }); c.st = 3; c.t = 0; } else if (l && c.vy > 0) { c.hx = c.x; c.hy = c.y; c.st = 2; c.t = 0; } if (c.y > H) { c.st = 3; c.t = 0; } }
      else if (c.st === 1) { c.vy = Math.max(-95, c.vy - 50 * STEP); c.x += c.vx * STEP; c.y += c.vy * STEP; if (c.y < -40 || c.t > 5) { c.st = 3; c.t = 0; } }
      else if (c.st === 2 && c.t > .35) { c.st = 0; c.t = 0; }
      else if (c.st === 3 && c.t > 9 && Math.abs(S.x - c.hx) > 170) { c.st = 0; c.t = 0; c.x = c.hx; c.y = c.hy; if (Y.poolAt(c.x) && c.k === 'frog') { const q = LV.things.find(t => t[0] === 'critter' && t[3].k === 'frog'); if (q) { c.x = c.hx = q[1]; c.y = c.hy = q[2]; } } }
    }
  }
  /* fast or heavy moving things hit what they fly into, by the same contract */
  function boxes(out) {
    for (const q of T.bursts) out.push({ id: q.id, from: 'thrown', move: 'thrown', self: -1, burst: 1, mass: 1, x0: q.x - 26, x1: q.x + 26, y0: q.y - 24, y1: q.y + 14, dir: q.dir, power: 1, pass: 0 }); T.bursts.length = 0;      // [one] splinters of a crystal that bursts beside a skeleton
    for (const b of P.b) { if (!b.on || b.mode !== 1 || b.zz || b.m < 50) continue; const v2 = b.vx * b.vx + b.vy * b.vy; if (v2 < 110 * 110) { b.tid = 0; continue; } if (v2 < 150 * 150 && !b.tid) continue; if (!b.tid) b.tid = ++S.hitId; const v = Math.sqrt(v2); out.push({ id: b.tid, from: 'thrown', move: 'thrown', self: b.n, x0: b.x0, y0: b.y0, x1: b.x1, y1: b.y1, dir: sgn(b.vx), power: clamp(num(v / 260 * Math.sqrt(b.m / 400) * (b.hurled > 0 ? 1.5 : 1)), .5, 5), pass: 0 }); }
  }
  function step() { weight(); Y.step(); impacts(); fire(); little(); touchHero(); }
  const api = { Y, P, T, KINDS, reset, pre, step, boxes, support, blocked, surface, putBack, spawn, smash, hurt, hit, free, uproot, fell, ring, shock, slamOn, breakable, make, again, floor, stops, bear, burns, between, linked, rock, standable, topOf, damageOf, noise, sizeOf, MAKE, say, art, TREES,
    save: () => ({ y: Y.save(), t: JSON.parse(JSON.stringify(T)) }), load(o) { shelfAt = -1; Y.load(o.y); for (const k in T) delete T[k]; Object.assign(T, JSON.parse(JSON.stringify(o.t))); } };
  return api;
}
if (typeof module !== 'undefined') module.exports = { makeWorld, TREES, KINDS, PARTS, PART_SIZE, PART_KIND, PLANTS, plantOf };
