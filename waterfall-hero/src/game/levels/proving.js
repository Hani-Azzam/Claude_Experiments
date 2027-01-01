/* "The Proving Ground": a level for trying out everything that reacts. Built from pieces (assets/things.json): LV.terrain is the list of pieces
   in the order they are stamped, LV.things what stands where, LV.deco what is only looked at. makeProving gives the level and its collision map.
   x grows to the right; y is the line he stands on. One station after the other, each with its little carved stone. */
function makeProving(base, art) {
  const W = 3072, H = 320, G = 236, py = G + 6, ROOF = 62, top = new Int16Array(W).fill(H), GRID = new Uint8Array(W * H), terrain = [], deco = [], far = [], things = [], back = [], trees = [];
  const T = (what, x, y, o) => things.push([what, x, y, o || {}]), D = (n, x, y) => n.slice(0, 7) === 'marker_' ? T('mark', x, y, { n: n.slice(7) }) : n === 'bpost' ? T('bpost', x, y) : n === 'hang_beam' ? T('frame', x, y + 92) : n === 'hang_beam_post' ? 0 : deco.push([n, x, y]);      // whatever can be reached with the sword is a thing, not a picture

  /* ---- the ground: [from, to, height] level, or 'dn' / 'up' (96 wide, 32 high), 'DN' / 'UP' (48 wide, 32 high) ---- */
  const runs = [[0, 30, 130], [30, 592, G], ['dn', 592, G], [688, 832, G + 32], ['up', 832, G + 32], [928, 1318, G], [1318, 1364, G + 36], [1364, 1436, G], [1436, 1532, G + 44], [1532, 1652, G],
    [1652, 1716, G + 18], [1716, 1764, 310], [1764, 1792, G + 2], [1792, 1838, 310], [1838, 1930, G + 18], [1930, 2642, G], [2642, 2690, G + 48], [2690, 3042, G], [3042, W, 130]];
  const humps = new Set([400, 1150, 2400]), flat = [];
  for (const r of runs) if (typeof r[0] === 'number') flat.push(r); else { const up = /up/i.test(r[0]), w = /[a-z]/.test(r[0]) ? 96 : 48, n = w === 96 ? `slope_${up ? 'up' : 'dn'}_${r[1] % 2 ? 'b' : 'a'}` : `steep_${up ? 'up' : 'dn'}`, t = art && art[n] && art[n].top; for (let i = 0; i < w; i++) top[r[1] + i] = r[2] + (t ? t[i] : Math.round((up ? -32 : 32) * i / w)); back.push([r[2] - (up ? 32 : 0), () => { terrain.push([n, r[1], r[2], r[1], r[1] + w]); for (let y = r[2] + 56; y < H; y += 64) terrain.push(['ground_fill_b', r[1], y, r[1], r[1] + w]); }]); }
  let k = 0; const abc = 'abcd'; for (const [x0, x1, y] of flat) back.push([y, () => {
    for (let x = x0; x < x1; x += 96) { const v = humps.has(Math.floor(x / 96) * 96) ? 'e' : abc[k++ % 4], t = art && art['ground_top_' + v] && art['ground_top_' + v].top, e = Math.min(x1, x + 96); if (y > G + 9 && x0 >= 1652 && x1 <= 1930) { for (let q = y; q < H; q += 64) terrain.push(['ground_deep_' + abc[k % 4], x, q, x, e]); terrain.push(['pool_bed_' + abc[k % 3], x, y, x, e]); for (let i = x; i < e; i++) top[i] = y; continue; }      // under water: no moss
      terrain.push(['ground_top_' + v, x, y, x, e]); for (let q = y + 56, d = 0; q < H; q += 64, d++) terrain.push([(d ? 'ground_deep_' : 'ground_fill_') + abc[(k + d) % 4], x, q, x, e]); for (let i = x; i < e; i++) top[i] = y + (t ? t[i - x] : 0); }
  }]);
  back.sort((a, b) => a[0] - b[0]); for (const b of back) { const was = terrain.length; b[1](); b.push(was); }
  // patches of whole stones over the joints of the pieces
  for (const t of terrain.slice()) if (/^ground_top/.test(t[0]) && t[1] > 100 && t[1] < W - 60 && Math.abs(top[t[1] - 3] - top[t[1] + 3]) < 5) { terrain.push(['face_hi_' + abc[(t[1] / 7 | 0) % 4], t[1], t[2] + 34, 0, W]); if (t[2] + 74 < H) terrain.push(['face_lo_' + abc[(t[1] / 5 | 0) % 4], t[1], t[2] + 74, 0, W]); }
  for (let x = 0; x < W; x++) for (let y = Math.max(0, top[x]); y < H; y++) GRID[y * W + x] = 1;
  // the sides of every step: stamped with the higher ground, so the lower ground covers their feet
  const ends = []; for (let i = 1; i < W; i++) { const d = top[i] - top[i - 1]; if (d > 7) ends.push([`ground_end_r_${'abc'[i % 3]}`, i - 1, top[i - 1]]); else if (d < -7) ends.push([`ground_end_l_${'abc'[i % 3]}`, i, top[i]]); }
  for (const e of ends) { let at = terrain.findIndex(t => t[2] > e[2] + 7 && /top|slope|steep/.test(t[0])); if (at < 0) at = terrain.length; terrain.splice(at, 0, [...e, 0, W]); }
  const solid = (x0, y0, x1, y1) => { for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) GRID[y * W + x] = 1; };
  const oneway = [], ledge = (n, x, y) => { const w = +n.slice(5, 7); terrain.push([n, x, y, 0, W]); oneway.push({ x: x - w / 2, y: Array(w).fill(y), kind: 'shelf', thick: 4, piece: n }); for (let i = x - w / 2; i < x + w / 2; i++) for (let j = 0; j < 4; j++) if (!GRID[(y + j) * W + i]) GRID[(y + j) * W + i] = 2; };

  /* ---- 1 his hands: jars and small stones ---- */
  D('marker_hand', 62, G); T('rock', 128, G, { size: 12 }); T('rock', 150, G, { size: 12, v: 1, loose: 1 }); T('jar', 176, G, { v: 2 }); T('jar', 192, G, { v: 1 }); T('jar', 210, G, { v: 0 });
  /* ---- 2 slabs on posts ---- */
  D('marker_slab', 236, G); T('platform', 276, G, { size: 48 }); T('platform', 334, G, { size: 28 }); T('rock', 372, G, { size: 20, loose: 1, v: 1 }); T('platform', 424, G, { size: 48 });
  /* ---- 3 rocks in the ground, and a slope to send them down ---- */
  D('marker_rock', 462, G); T('rock', 480, G, { size: 12, v: 2 }); T('rock', 506, G, { size: 20, v: 0 }); T('rock', 534, G, { size: 20, v: 2 }); T('rock', 570, G, { size: 34, v: 0 });
  for (let i = 0; i < 4; i++) T('jar', 742 + i * 15, G + 32, { v: i & 1 ? 1 : 0 }); T('jar', 720, G + 32, { v: 2 }); T('rock', 806, G + 32, { size: 20, v: 1, loose: 1 }); T('slab', 776, G + 14, { size: 28 });
  /* ---- 4 hanging wood ---- */
  D('marker_hang', 946, G); D('hang_beam_post', 968, G); D('hang_beam_post', 1032, G); D('hang_beam', 1000, G - 92); T('raft', 1000, G - 81, { len: 50 }); D('hang_beam_post', 1078, G); D('hang_beam_post', 1142, G); D('hang_beam', 1110, G - 92); T('raft', 1110, G - 81, { len: 22 }); T('round', 1060, G, {}); T('round', 1050, G, { v: 1 });
  /* ---- 5 pines ---- */
  D('marker_pine', 1166, G); T('pine', 1198, G); T('pine', 1244, G); T('log', 1222, G - 1); T('pine', 1296, G); T('log', 1390, G);
  /* ---- 6 the rope bridge ---- */
  D('marker_bridge', 1412, G); D('bpost', 1432, G); D('bpost', 1536, G); T('bridge', 1434, G - 1, { x1: 1534 }); T('rock', 1482, G + 44, { size: 20, v: 1, loose: 1 }); T('jar', 1500, G + 44, { v: 1 }); T('rock', 1560, G, { size: 34, v: 1, loose: 1 });
  /* ---- 7 pool and fall ---- */
  D('marker_water', 1612, G); T('log', 1690, G + 10); T('raft0', 1740, G + 9.5); T('slab', 1612 + 24, G, { size: 28 }); T('log', 1818, G + 10); T('rock', 1950, G, { size: 12, v: 0, loose: 1 });
  /* ---- 8 crystals under a roof ---- */
  const R0 = 2016, R1 = 2208, RY = G - 96; solid(R0 + 4, ROOF, R1 - 4, RY); for (let x = R0, i = 0; x < R1; x += 96, i++) { back.push([0]); terrain.push(['cave_roof_' + abc[i % 4], x, RY, 0, W]); } terrain.push(['cliff_end_l', R0, RY - 48, 0, W, G - 2], ['cliff_end_r', R1 - 1, RY - 48, 0, W, G - 2]); far.push(['cave_back_a', 2624, G, 2642, 2690], ['cave_back_b', 2624, G + 64, 2642, 2690]);
  D('marker_crystal', 1996, G); T('crystals', 2044, G, { v: 1 }); T('spike', 2074, RY); T('crystals', 2096, G, { v: 0 }); T('spike', 2122, RY); T('crystals', 2146, G, { v: 1 }); T('spike', 2156, RY); T('glow', 2024, G); T('crystals', 2194, G, { v: 1 }); T('vine', R0 + 34, RY, { len: 50, v: 0 }); T('vine', R1 - 34, RY, { len: 42, v: 1 });
  /* ---- 9 fire ---- */
  D('marker_fire', 2234, G); T('lamp', 2262, G); D('hang_beam_post', 2312, G); D('hang_beam_post', 2376, G); D('hang_beam', 2344, G - 92); T('lantern', 2344, G - 81, { len: 30 }); T('log', 2344, G); T('log', 2346, G - 8); T('slab', 2410, G, { size: 28 });
  /* ---- 10 leaf and mushroom ---- */
  D('marker_leaf', 2438, G); T('shroom', 2476, G); T('shroom', 2544, G); T('rock', 2512, G, { size: 12, loose: 1, v: 2 });
  /* ---- 11 cracked wall, soft ground ---- */
  D('marker_wall', 2574, G); solid(2592, G - 106, 2640, G - 72); terrain.push(['lintel48', 2616, G - 106, 0, W]); T('wall', 2616, G); T('soft', 2666, G); T('crystals', 2666, G + 48, { v: 1 }); D('strand_d', 2604, G - 72); D('strand_d', 2630, G - 72);
  /* ---- 12 all together ---- */
  T('platform', 2740, G, { size: 48 }); T('jar', 2728, G - 36, { v: 1 }); T('jar', 2750, G - 36, { v: 0 }); T('rock', 2786, G, { size: 34, v: 0 }); T('pine', 2826, G); D('hang_beam_post', 2858, G); D('hang_beam_post', 2922, G); D('hang_beam', 2890, G - 92); T('raft', 2890, G - 81, { len: 40 }); T('lantern', 2890, G - 81, { len: 16 }); T('platform', 2954, G, { size: 28 }); T('platform', 2990, G, { size: 28 }); T('slab', 2972, G - 36, { size: 48 }); T('jar', 2966, G - 46, { v: 1 }); T('shroom', 3022, G); ledge('ledge48_a', 3016, G - 76); T('glow', 3010, G - 76);

  /* ---- plants: runs of grass and the rest, where no thing stands in the way ---- */
  let sd = 77; const rnd = () => (sd = sd * 16807 % 2147483647) / 2147483647, grass = (x0, x1, gap, kinds = 'abcdef') => { for (let x = x0; x < x1; x += gap * (.7 + .6 * rnd())) { const X = Math.round(x), y = top[X]; if (y < H && Math.abs(top[X + 3] - y) < 5 && Math.abs(top[X - 3] - y) < 5) T('plant', X, y, { k: 'grass_' + kinds[Math.floor(rnd() * kinds.length)] }); } };
  grass(36, 120, 15); grass(232, 250, 9); grass(304, 318, 8); grass(380, 400, 10); grass(450, 470, 9); grass(600, 680, 22, 'acf'); grass(690, 714, 10); grass(840, 920, 22, 'acf'); grass(1060, 1082, 9); grass(1150, 1310, 17); grass(1540, 1556, 7); grass(1584, 1604, 9); grass(1934, 1946, 6); grass(1962, 2010, 12);
  grass(2240, 2425, 9, 'bbdde'); grass(2450, 2566, 12); grass(2700, 2722, 9); grass(2760, 2776, 8); grass(2806, 2936, 10, 'bcde');
  for (const [k, x] of [['reed_a', 1642], ['reed_b', 1650], ['reed_c', 1660], ['reed_a', 1706], ['reed_b', 1916], ['reed_c', 1926], ['reed_a', 1936], ['fern_a', 222], ['fern_b', 446], ['fern_a', 1176], ['fern_b', 1268], ['fern_a', 1972], ['flower_a', 100], ['flower_b', 402], ['flower_c', 936], ['flower_a', 1280], ['flower_a', 2456], ['flower_b', 2462], ['flower_c', 2496], ['flower_a', 2504], ['fern_a', 2528], ['flower_b', 2560], ['fern_b', 2568], ['reed_c', 2502], ['flower_c', 2712], ['fern_a', 2812], ['flower_a', 2936]]) T('plant', x, top[x], { k });
  for (const [k, x, y] of [['bird', 352, G], ['bird', 940, G], ['bird', 1020, G - 92], ['bird', 1374, G], ['frog', 1600, G], ['frog', 1664, G + 18], ['frog', 1940, G], ['moth', 2290, G - 40], ['moth', 2354, G - 50], ['moth', 140, G - 44], ['bird', 2520, G], ['bird', 2550, G], ['frog', 2486, G], ['bird', 2910, G - 92], ['moth', 2860, G - 46]]) T('critter', x, y, { k, f: x % 20 ? 1 : -1 });

  /* ---- only to look at: [sprite, x, y, x0, x1, y1], stamped into the world behind everything, from far to near. Every station has its own backdrop:
     a dark row of far pines, then cliffs with trees on them, then the near trees and boulders ---- */
  const F = (n, x, y, x0 = 0, x1 = W, y1 = H) => far.push([n, x, y, x0, x1, y1]), mix = (a, i) => a[((i * 7 + (i >> 2)) % a.length + a.length) % a.length];
  const cliff = (x0, x1, y, bottom, trees = '') => {                  // a block of dark rock with moss on top; trees: letters of pines along its edge
    for (let x = x0, i = x0; x < x1; x += 96, i++) for (let yy = y + 86, j = 0; yy < bottom; yy += 64, j++) F('cliff_fill_' + mix(abc, i + j), x, yy, x0, x1, bottom);
    for (let x = x0, i = x0; x < x1; x += 96, i++) F('cliff_top_' + mix(abc, i), x, y, x0, x1, bottom); for (let x = x0 + 96; x < x1 - 8; x += 96) for (let yy = y + 50; yy < bottom - 12; yy += 52) F('cliff_patch_' + mix(abc, x + yy), x + (yy % 9) - 4, yy, x0, x1, bottom);
    F('cliff_end_l', x0, y, 0, W, bottom); F('cliff_end_r', x1 - 1, y, 0, W, bottom); [...trees].forEach((c, i) => F('bgpine_' + c, Math.round(x0 + 12 + (x1 - x0 - 24) * (i + .5) / trees.length + (i % 2 ? 4 : -3)), y + 5 + i % 3));
  };
  const row = (x0, x1, gap, kinds, lift = 0) => { for (let x = x0, i = x0; x < x1; i++) { const X = Math.round(x), y = top[X]; if (y < H && Math.abs(top[Math.min(W - 1, X + 5)] - y) < 6 && Math.abs(top[Math.max(0, X - 5)] - y) < 6) F('farpine_' + mix(kinds, i), X, y + 2 - lift); x += gap * (.6 + .8 * rnd()); } };
  row(34, 240, 19, 'cabe'); row(300, 470, 24, 'bade'); row(606, 690, 20, 'abce'); row(840, 930, 17, 'acbe'); row(1046, 1320, 14, 'fdcebd'); row(1366, 1434, 13, 'dcef'); row(1534, 1650, 15, 'cedbf'); row(2222, 2420, 21, 'cbde'); row(2430, 2580, 16, 'dfceb'); row(2692, 3040, 20, 'bcdea');
  cliff(-20, 86, 104, G + 4, 'bd'); cliff(338, 448, 142, G + 4, 'cab'); cliff(690, 838, 150, G + 38, 'bdcae'); cliff(880, 950, 176, G + 4, 'ba'); cliff(1382, 1428, 172, G + 4, 'c'); cliff(1812, 2020, 84, 290, 'cebad'); cliff(2392, 2482, 146, G + 4, 'bca'); cliff(2572, 2706, 92, G + 60, 'dbace'); cliff(2744, 2850, 150, G + 4, 'acb'); cliff(2990, W + 20, 88, G + 4, 'bdc');
  F('cave_back_c', 2580, G - 74, 2593, 2639, G); F('cave_back_a', 2580, G - 12, 2593, 2639, G);      // dark behind the wall that can be broken
  for (const [x, n, y] of [[46, 'e', G], [216, 'c', G], [254, 'a', G], [312, 'd', G], [456, 'b', G], [630, 'f', 252], [676, 'c', 266], [852, 'c', 262], [912, 'd', 242], [962, 'b', G], [1070, 'e', G], [1158, 'f', G], [1222, 'd', G], [1278, 'e', G], [1310, 'c', G], [1404, 'e', G], [1584, 'd', G], [1610, 'b', G], [1966, 'e', G], [2250, 'c', G], [2300, 'b', G], [2418, 'd', G], [2452, 'f', G], [2512, 'b', G], [2536, 'e', G], [2720, 'c', G], [2804, 'f', G], [2852, 'b', G], [2938, 'd', G], [2960, 'b', G]]) trees.push(['bgpine_' + n, x, y + 1]);      // these bend and can be felled
  for (const [n, x, y] of [['boulder_f', 112, G], ['boulder_a', 158, G], ['boulder_d', 314, G], ['boulder_b', 404, G], ['boulder_b', 556, G], ['boulder_c', 790, G + 32], ['boulder_f', 724, G + 32], ['boulder_d', 1068, G], ['boulder_a', 1126, G], ['boulder_f', 1592, G], ['boulder_c', 1966, G], ['boulder_d', 2424, G], ['boulder_b', 2560, G], ['boulder_f', 2768, G], ['boulder_c', 2944, G], ['boulder_d', 1340, G + 36], ['boulder_c', 1462, G + 44], ['boulder_b', 1518, G + 44],
    ['pebbles_a', 84, G], ['pebbles_b', 392, G], ['pebbles_c', 1046, G], ['pebbles_d', 1346, G + 36], ['pebbles_a', 1460, G + 44], ['pebbles_b', 2220, G], ['pebbles_c', 2706, G], ['pebbles_d', 520, G], ['pebbles_b', 1570, G], ['pebbles_a', 2078, G], ['pebbles_c', 2172, G], ['pebbles_d', 2780, G], ['smallshroom_a', 1260, G], ['smallshroom_b', 2536, G], ['smallshroom_c', 2092, G], ['smallshroom_a', 2130, G], ['smallshroom_b', 2064, G], ['smallshroom_c', 2176, G], ['smallshroom_a', 1176, G], ['smallshroom_c', 322, G], ['smallshroom_b', 1524, G + 44]]) if (n[0] === 'b') T('boulder', x, y, { v: 'abcdef'.indexOf(n[8]) }); else T('plant', x, y, { k: n });
  for (let x = R0, i = 0; x < R1; x += 96, i++) for (let y = RY - 2, j = 0; y < G; y += 64, j++) F('cave_back_' + abc[(i + j) % 4], x, y); for (const y of [180, 214]) F('cave_patch_a', R0 + 96, y); F('cave_patch_c', R0 + 40, 196); F('cave_patch_b', R0 + 150, 190);
  cliff(R0, R1, ROOF, RY - 20, 'bdaecb'); for (const [n, x] of [['a', 2032], ['c', 2056], ['b', 2100], ['d', 2140], ['a', 2184], ['c', 2112], ['a', 2172]]) D('stalactite_' + n, x, RY);
  D('strand_c', 2050, RY + 2); D('strand_e', 2180, RY + 2); D('strand_b', 2664, G + 2 - 2); D('rootdeco_a', 548, G); D('rootdeco_b', 1262, G); D('rootdeco_a', 2530, G); D('rootdeco_b', 2990, G);
  // in front of everything: stones and banks at the near side of the pool
  const near = [['bank_l', 1650, py + 17], ['bank_r', 1932, py + 17], ['bank_l', 1654, py + 60], ['bank_r', 1928, py + 58], ['pool_stone_b', 1702, py + 34], ['pool_stone_a', 1765, py + 15], ['pool_stone_c', 1789, py + 11], ['pool_stone_c', 1834, py + 30], ['pool_stone_a', 1858, py + 42], ['pool_stone_b', 1778, py + 56], ['pool_stone_a', 1688, py + 62], ['pool_stone_b', 1906, py + 64]];

  const LV = Object.assign({}, base, { name: 'The Proving Ground', world: 1, w: W, h: H, spawn: { x: 92, y: G, facing: 1 }, goal: { x: 1e6, y: 0, w: 0, gate: { x: 1e6, y: 0 } }, zones: [{ id: 1, name: 'The Proving Ground', x0: 0, x1: 1e6 }],
    solids: [], oneway, moonstones: [], lilies: [], logs: [], wind: [], petals: [], secrets: [], ambient: [], fireflies: [{ x: 120, y: 206, r: 16 }, { x: 470, y: 200, r: 14 }, { x: 760, y: 230, r: 18 }, { x: 1180, y: 190, r: 16 }, { x: 1270, y: 176, r: 20 }, { x: 1420, y: 206, r: 14 }, { x: 1630, y: 214, r: 16 }, { x: 2480, y: 190, r: 18 }, { x: 2556, y: 204, r: 14 }, { x: 2840, y: 180, r: 18 }],
    lanterns: [{ id: 'L0', x: -999, y: G, name: '', lit: true }], water: [{ name: 'shallow', x0: 1652, x1: 1716, y: py, kind: 'shallow' }, { name: 'deep', x0: 1716, x1: 1764, y: py, kind: 'deep' }, { name: 'deep', x0: 1792, x1: 1838, y: py, kind: 'deep' }, { name: 'shallow', x0: 1838, x1: 1930, y: py, kind: 'shallow' }], pools: [{ x0: 1652, x1: 1930, y: py, bed: 300, kind: 'pool' }],
    falls: [{ x0: 1866, x1: 1914, y0: 108, y1: py }], regrow: { at: [['log', 1690], ['raft0', 1740], ['log', 1818]] }, terrain, deco, far, things, trees, top, near, tone: cx => cx, moonX: cx => cx,
    looks: [[0, 420], [300, 420], [620, 760], [960, 900], [1140, 2560], [1560, 2560], [1690, 420], [1950, 420], [2050, 2000], [2180, 2000], [2290, 3230], [2560, 3500], [2720, 4230], [3072, 4700]],      // where the colours of which part of the river level are used (x there)
    moon: { keys: [{ cx: 0, r: 14, sx: .22, y_upright: 62, y_sideways: 24 }, { cx: 1000, r: 15, sx: .5, y_upright: 56, y_sideways: 23 }, { cx: 2000, r: 16, sx: .7, y_upright: 54, y_sideways: 24 }, { cx: 2500, r: 20, sx: .34, y_upright: 56, y_sideways: 28 }, { cx: 3072, r: 24, sx: .5, y_upright: 56, y_sideways: 32 }] },
    /* the dark foreground: [x, from, to] cut out of the river level's */
    nearby: [[0, 250, 1350], [1100, 2890, 3850], [2060, 1440, 2080], [2700, 4980, 5740], [3460, 250, 500]], water_x: 1790 });
  return { LV, GRID };
}
if (typeof module !== 'undefined') module.exports = { makeProving };
