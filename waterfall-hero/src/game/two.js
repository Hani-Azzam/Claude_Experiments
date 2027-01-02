/* Level two, rules: plain data -> level, and the place where the teams plug in. Deterministic: 120 steps a second, no clock, no Math.random, no width of a screen. docs/level-two.md
     makePlace(base, P)    the level (LV) and its collision map (GRID) from plain data, for levels/level-two.js and levels/people-test.js
     addTwo(sim, PLAY)     calls addCity, addPeople, addThief, addShip in this order, or the stand-in of standins.js; gives sim.two */
const TWO_H = 320;

/* P: name, title [small, big], w, ground [[x, y] corners], water [[x0, x1, y]] gaps, platforms [[x0, x1, y, kind, material]] one-way, lamps [x or [x, y]], zones [[name, x0, x1]], spawn, goal x, things (kit of things.js), wood [[x0, x1]] where his steps sound of wood, ends: seconds from the win to the results, regrow */
function makePlace(base, P) {
  const W = P.w, H = TWO_H, GRID = new Uint8Array(W * H), g = P.ground;
  const line = x => { for (let i = 1; i < g.length; i++) if (x <= g[i][0]) { const [a, b] = [g[i - 1], g[i]]; return Math.round(a[1] + (b[1] - a[1]) * (x - a[0]) / Math.max(1, b[0] - a[0])); } return g[g.length - 1][1]; }, gap = x => (P.water || []).some(w => x >= w[0] && x < w[1]), groundAt = x => gap(x) ? H : line(x);
  const top = Int16Array.from({ length: W }, (_, x) => groundAt(x)); for (let x = 0; x < W; x++) for (let y = top[x]; y < H; y++) GRID[y * W + x] = 1;
  const oneway = P.platforms.map(([x0, x1, y, kind, material]) => { for (let x = x0; x < x1; x++) for (let j = 0; j < 4; j++) if (!GRID[(y + j) * W + x]) GRID[(y + j) * W + x] = 2; return { x: x0, y: Array(x1 - x0).fill(y), kind, material: material || (/awning|cloth/.test(kind) ? 'cloth' : /roof|architrave/.test(kind) ? 'stone' : 'wood'), thick: 4 }; });
  const LV = Object.assign({}, base, { name: P.name, title: P.title, world: 1, one: 1, two: 1, w: W, h: H, spawn: { x: P.spawn, y: line(P.spawn), facing: 1 }, goal: { x: P.goal || W - 40, y: line(W - 40), w: 28, gate: { x: -999, y: 0 } }, ends: P.ends || 5,
    zones: P.zones.map(([name, x0, x1], i) => ({ id: i + 1, name, x0, x1 })), oneway, top, stone: [[0, W]], wood: P.wood || [], lanterns: P.lamps.map((l, i) => { const x = l.length ? l[0] : l; return { id: 'L' + i, x, y: l.length ? l[1] : line(x), name: '', lit: !i }; }),
    water: (P.water || []).map(([x0, x1, y]) => ({ name: 'deep', x0, x1, y: y || 262, kind: 'deep' })), pools: [], falls: [], things: (P.things || []).slice(), regrow: P.regrow || { what: [], at: [] },
    /* nothing of the river level */
    solids: [], moonstones: [], lilies: [], logs: [], wind: [], ambient: [], petals: [], secrets: [], fireflies: [], terrain: [], deco: [], far: [], near: [], trees: [], signs: [], air: { leaf: [-9, -9], blossom: [1e9, 0, 0], drip: [-9, -9, 0, 0] }, path: 1e9, camera: [], nearby: null, looks: [[0, 2600], [W, 2600]], tone: () => 0, moonX: () => 0 });
  return { LV, GRID, groundAt, line };
}

function addTwo(sim, PLAY) {
  const S = sim.S, LV = sim.LV, G = sim.GRID, W = LV.w, MODS = [], walls = { on: {} }, held = {};
  /* walls that come and go (gates, heaps of cargo): a target like everything else, so that save, load and RESET know them */
  const put = (k, q) => { const c = []; for (let y = Math.max(0, q[1]); y < Math.min(LV.h, q[3]); y++) for (let x = Math.max(0, q[0]); x < Math.min(W, q[2]); x++) { const i = y * W + x; c.push(i, G[i]); G[i] = 1; } held[k] = { key: q.join(), c }; }, take = k => { const c = held[k].c; for (let i = 0; i < c.length; i += 2) G[c[i]] = c[i + 1]; delete held[k]; };
  const sync = () => { for (const k in held) if (!walls.on[k] || walls.on[k].join() !== held[k].key) take(k); for (const k in walls.on) if (!held[k]) put(k, walls.on[k]); };
  sim.addTarget({ kind: 'walls', material: 'stone', state: walls, box: () => null, hit: () => false, reset() { walls.on = {}; sync(); }, step: sync });
  const first = (n, ...a) => { for (const m of MODS) if (m[n]) { const v = m[n](...a); if (v !== undefined && v !== null) return v; } return undefined; };
  const two = sim.two = {
    PLAY, MODS,
    /* the buttons, before the hero gets them: who wants to hold him fast gives back 0 */
    input(i) { for (const m of MODS) if (m.input) i = m.input(i); return i; },
    /* the buttons while the level is over (S.mode 'end'): the hero plays his part by himself */
    ending: () => first('ending') || 0,
    /* the level is won. how: 'early' or 'ship'; S.end keeps it */
    finish(how) { if (S.mode !== 'play') return false; S.mode = 'end'; S.modeT = 0; S.end = how; sim.ev('levelend', { how }); return true; },
    /* what the camera is asked for, and lines for the results [[label, value], ...], and how hot it is (0 to 1, for the music) */
    wish: () => first('wish'), rows: () => MODS.reduce((a, m) => m.rows ? a.concat(m.rows()) : a, []), drive: () => MODS.reduce((a, m) => Math.max(a, m.drive ? m.drive() : 0), 0),
    /* a wall from x0, y0 to x1, y1 (not included) stands or is gone. Not into the hero: then it gives false and has to be asked again */
    wall(id, box) { if (!box) { delete walls.on[id]; sync(); return true; } if (S.x + 7 > box[0] && S.x - 7 < box[2] && S.y > box[1] && S.y - 27 < box[3]) return false; walls.on[id] = box.slice(); sync(); return true; },
    walls: () => walls.on,
    /* stands him at x, on the ground or at y. For tests and for looking at a place */
    put(x, y) { if (x && x.length) [x, y] = x; x = Math.max(12, Math.min(W - 12, x)); if (y === undefined) { y = 0; while (y < LV.h && G[y * W + Math.round(x)] !== 1) y++; } Object.assign(S, { x, y: y >= LV.h ? 200 : y, vx: 0, vy: 0, ground: false, kind: 1, standing: -1, mode: 'play', modeT: 0 }); let n = 0; for (let i = 0; i < LV.lanterns.length; i++) if (LV.lanterns[i].x <= x) n = i; S.checkpoint = n; return S; }
  };
  const use = f => { const m = f ? f(sim, PLAY) : null; if (m) MODS.push(m); return m; }, level = !PLAY.test;
  if (level) sim.city = use(typeof addCity !== 'undefined' ? addCity : standCity);
  LV.things.push(...(PLAY.city || []).filter(q => sim.world.MAKE[q[0]]));      // the things of the city have taught the world their kinds by now
  sim.people = use(typeof addPeople !== 'undefined' ? addPeople : standPeople);
  if (level) { sim.thief = use(typeof addThief !== 'undefined' ? addThief : standThief); sim.ship = use(typeof addShip !== 'undefined' ? addShip : standShip); }
  return two;
}
if (typeof module !== 'undefined') module.exports = { makePlace, addTwo };
