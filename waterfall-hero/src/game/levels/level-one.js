/* Level one: from the pool to the moon gate. Built from pieces like levels/proving.js; the tables below are the level, makeLevelOne turns them into
   the ground, its collision map and the lists the game reads. x grows to the right, y is the line something stands on (or hangs from).
   Plan of the fights, rules of the last stand and what the code must be able to do: docs/level-one.md */

const ONE_W = 5280, ONE_H = 320;

/* ---- the ground, from left to right ----
   [from, to, height, kind, stones]   kind: top (moss), bed (under water); stones: letters of the ground_top pieces to take turns (default abcd)
   ['dn' | 'up', from, height at its start]  96 wide, 32 high;   ['DN' | 'UP', ...]  48 wide, 32 high */
const ONE_GROUND = [
  // 1 the pool
  [0, 224, 243, 'bed'], [224, 470, 236, 'top', 'agbh'], ['up', 470, 236], [566, 816, 204, 'top', 'hlgk'], [816, 864, 252, 'top'], [864, 882, 204, 'top'],
  // 2 the river
  [882, 990, 240, 'top', 'ag'], [990, 1100, 306, 'bed'], [1100, 1220, 240, 'top', 'ij'], [1220, 1320, 262, 'bed'], [1320, 1392, 244, 'top'], [1392, 1504, 306, 'bed'], [1504, 1586, 244, 'top', 'ng'], [1586, 1700, 306, 'bed'], [1700, 1748, 244, 'top'],
  // 3 the cavern
  [1748, 1832, 250, 'bed'], [1832, 2110, 250, 'top', 'bacg'], ['DN', 2110, 250], [2158, 2300, 282, 'top'], ['up', 2300, 282], [2396, 2690, 250, 'top', 'hdbc'],
  // 4 the pines
  [2690, 2712, 250, 'top', 'ij'], [2712, 2760, 298, 'top'], [2760, 2860, 250, 'top', 'ij'], [2860, 3330, 266, 'top', 'jaibcj'], ['up', 3330, 266], [3426, 3580, 234, 'top', 'ij'], ['up', 3580, 234],
  // 5 the great falls
  [3676, 3770, 202, 'top', 'kl'], [3770, 3874, 207, 'bed'], [3874, 3900, 202, 'top', 'l'], ['up', 3900, 202], [3996, 4062, 170, 'top'], ['DN', 4062, 170], ['DN', 4110, 202], [4158, 4310, 234, 'top', 'mn'], [4310, 4524, 308, 'bed'], [4524, 4640, 234, 'top', 'nh'],
  // 6 the lake of the moon
  [4640, 5010, 248, 'top', 'klgk'], [5010, 5100, 256, 'bed'], [5100, ONE_W, 244, 'top', 'kl']
];
/* drawn pieces that are ground themselves: [piece, x, y, width without the picture]. Solid where the picture has a standing line */
const ONE_SHAPES = [['op_bank_l', 57, 239, 93], ['op_bank_r', 127, 239, 97], ['rstone_c', 1045, 250, 28], ['rstone_c', 1470, 250, 28], ['rstone_b', 1440, 250, 36], ['rstone_c', 1668, 250, 28], ['rstone_b', 1636, 250, 36], ['gf_shelf_b', 4372, 226, 50], ['gf_shelf_b', 4462, 218, 50], ['dais', 5190, 244, 172]];
/* rock overhead: [from, to, under side] ; free blocks over a passage: [middle, standing line, width] ; one-way boughs and ledges: [piece, x, y, width, piece while there is no picture] */
const ONE_ROOF = [[1830, 2100, 150], [2100, 2310, 168], [2310, 2400, 106], [2400, 2690, 60]];
const ONE_BLOCKS = [[2480, 144, 96], [2576, 144, 96]];
const ONE_LEDGES = [['bough_c', 595, 176, 46, 'ledge48_a'], ['bough_a', 580, 148, 36, 'ledge24_a'], ['bough_b', 1184, 194, 30, 'ledge24_a'], ['bough_c', 1111, 164, 46, 'ledge48_a'], ['ledge48_a', 2366, 222, 48], ['ledge48_b', 2410, 184, 48],
  ['rung_r_b', 2999, 222, 24, 'ledge24_a'], ['bough_d', 2980, 178, 72, 'ledge72_a'], ['bough_a', 3125, 216, 36, 'ledge24_b'], ['bough_b', 3125, 151, 30, 'ledge24_a'], ['rung_r_b', 3394, 198, 24, 'ledge24_a'], ['bough_d', 3334, 150, 72, 'ledge72_b'], ['bough_c', 3384, 110, 46, 'ledge48_a'], ['gf_ledge_a', 3888, 142, 52, 'ledge48_b']];

/* water: what it looks like (pool) and what it does (deep: he is put back, skeletons are gone; shallow: he wades). [from, to, surface, bed, kind] */
const ONE_WATER = [[0, 224, 239, 246, 'shallow'], [990, 1100, 258, 306, 'deep'], [1220, 1320, 258, 266, 'shallow'], [1392, 1700, 258, 306, 'deep'], [1748, 1832, 246, 254, 'shallow'], [3770, 3874, 204, 211, 'shallow'], [4310, 4524, 264, 308, 'deep'], [5010, 5100, 252, 260, 'shallow']];
/* falling water: [from, to, top, water line, picture, foam, 1 = darker: bones stand in front of it] */
const ONE_FALLS = [[76, 121, 141, 239, 'op_fall', 'op_foot'], [1750, 1828, 58, 246, 'curtain'], [3786, 3858, 16, 204, 'gf_sheet_c', undefined, 1], [4314, 4344, 75, 264, 'gf_torrent', 'gf_spray'], [4402, 4432, 74, 264, 'gf_torrent', 'gf_spray'], [4491, 4521, 75, 264, 'gf_torrent', 'gf_spray']];

/* ---- who stands where ----
   n: number of the fight. on: what he lies on ('ground' or the thing that carries him: when it goes, he falls). in: behind something that must be opened first
   after: 9  a second half: not there at first, they push up out of the earth one by one when the last one of fight 9 has fallen (WAITS in monsters.js). g: a name for a part of a fight,
   so that it counts alone for that: nobody has to climb for those above */
const ONE_MONSTERS = [
  { n: 1, kind: 'sword', x: 440, y: 236, on: 'ground' },
  { n: 2, kind: 'sword', x: 690, y: 204, on: 'ground' }, { n: 2, kind: 'sword', x: 720, y: 204, on: 'ground' }, { n: 2, after: 2, kind: 'sword', x: 738, y: 204, on: 'ground' }, { n: 2, after: 2, kind: 'sword', x: 652, y: 204, on: 'ground' },
  { n: 3, kind: 'sword', x: 1026, y: 246, on: 'bridge' }, { n: 3, kind: 'sword', x: 1066, y: 246, on: 'bridge' }, { n: 3, after: 3, kind: 'sword', x: 1134, y: 240, on: 'ground' }, { n: 3, after: 3, kind: 'sword', x: 1180, y: 240, on: 'ground' }, { n: 3, after: 3, kind: 'bow', x: 1206, y: 240, on: 'ground' },
  { n: 4, kind: 'bow', x: 1356, y: 208, on: 'slab' }, { n: 4, after: 4, kind: 'sword', x: 1378, y: 244, on: 'ground' }, { n: 4, after: 4, kind: 'sword', x: 1334, y: 244, on: 'ground' },
  { n: 5, kind: 'sword', x: 1530, y: 244, on: 'ground' }, { n: 5, kind: 'sword', x: 1562, y: 244, on: 'ground' }, { n: 5, g: 'far stone', kind: 'bow', x: 1640, y: 250, on: 'ground' }, { n: 5, after: 5, kind: 'sword', x: 1572, y: 244, on: 'ground' }, { n: 5, after: 5, kind: 'sword', x: 1520, y: 244, on: 'ground' },
  { n: 6, kind: 'sword', x: 1984, y: 250, on: 'ground' }, { n: 6, kind: 'sword', x: 2016, y: 250, on: 'ground' }, { n: 6, kind: 'sword', x: 2048, y: 250, on: 'ground' }, { n: 6, after: 6, kind: 'sword', x: 2072, y: 250, on: 'ground' }, { n: 6, after: 6, kind: 'sword', x: 1950, y: 250, on: 'ground' },
  { n: 7, kind: 'sword', x: 2192, y: 282, on: 'ground' }, { n: 7, kind: 'sword', x: 2224, y: 282, on: 'ground' }, { n: 7, kind: 'bow', x: 2284, y: 282, on: 'ground' }, { n: 7, after: 7, kind: 'sword', x: 2276, y: 282, on: 'ground' }, { n: 7, after: 7, kind: 'sword', x: 2180, y: 282, on: 'ground' },
  { n: 8, kind: 'sword', x: 2504, y: 250, on: 'ground', in: 'wall' }, { n: 8, kind: 'sword', x: 2534, y: 250, on: 'ground', in: 'wall' }, { n: 8, kind: 'sword', x: 2564, y: 250, on: 'ground', in: 'wall' }, { n: 8, g: 'above', kind: 'bow', x: 2596, y: 144, on: 'ground' }, { n: 8, g: 'above', kind: 'sword', x: 2556, y: 144, on: 'ground' }, { n: 8, after: 8, kind: 'bow', x: 2636, y: 250, on: 'ground' }, { n: 8, after: 8, kind: 'sword', x: 2512, y: 250, on: 'ground' },
  { n: 9, kind: 'bow', x: 2904, y: 220, on: 'raft' }, { n: 9, kind: 'sword', x: 2968, y: 266, on: 'ground' }, { n: 9, after: 9, kind: 'sword', x: 2950, y: 266, on: 'ground' }, { n: 9, after: 9, kind: 'sword', x: 2880, y: 266, on: 'ground' },
  { n: 10, kind: 'sword', x: 3060, y: 174, on: 'beam' }, { n: 10, kind: 'bow', x: 3190, y: 174, on: 'beam' }, { n: 10, g: 'below', kind: 'sword', x: 3112, y: 266, on: 'ground' }, { n: 10, g: 'below', kind: 'sword', x: 3142, y: 266, on: 'ground' }, { n: 10, after: 'below', kind: 'sword', x: 3096, y: 266, on: 'ground' }, { n: 10, after: 'below', kind: 'bow', x: 3222, y: 266, on: 'ground' }, { n: 10, after: 'below', kind: 'sword', x: 3160, y: 266, on: 'ground' }, { n: 10, kind: 'bow', x: 3190, y: 220, on: 'raft' },
  { n: 11, kind: 'sword', x: 3498, y: 234, on: 'ground' }, { n: 11, kind: 'sword', x: 3528, y: 234, on: 'ground' }, { n: 11, kind: 'sword', x: 3558, y: 234, on: 'ground' }, { n: 11, after: 11, kind: 'bow', x: 3564, y: 234, on: 'ground' }, { n: 11, after: 11, kind: 'sword', x: 3516, y: 234, on: 'ground' }, { n: 11, after: 11, kind: 'sword', x: 3450, y: 234, on: 'ground' },
  { n: 12, kind: 'sword', x: 3748, y: 202, on: 'ground' }, { n: 12, kind: 'bow', x: 3782, y: 171, on: 'slab' }, { n: 12, kind: 'bow', x: 3862, y: 171, on: 'slab' }, { n: 12, kind: 'sword', x: 3822, y: 135, on: 'slab' }, { n: 12, after: 12, kind: 'sword', x: 3930, y: 191, on: 'ground' }, { n: 12, after: 12, kind: 'sword', x: 3962, y: 180, on: 'ground' },
  { n: 13, kind: 'sword', x: 4176, y: 234, on: 'ground' }, { n: 13, kind: 'sword', x: 4206, y: 234, on: 'ground' }, { n: 13, kind: 'sword', x: 4236, y: 234, on: 'ground' }, { n: 13, kind: 'bow', x: 4266, y: 234, on: 'ground' }, { n: 13, after: 13, kind: 'sword', x: 4236, y: 234, on: 'ground' }, { n: 13, after: 13, kind: 'bow', x: 4280, y: 234, on: 'ground' }, { n: 13, after: 13, kind: 'sword', x: 4184, y: 234, on: 'ground' },
  { n: 14, kind: 'bow', x: 4554, y: 198, on: 'slab' }, { n: 14, kind: 'sword', x: 4606, y: 234, on: 'ground' }, { n: 14, after: 14, kind: 'sword', x: 4622, y: 234, on: 'ground' }, { n: 14, after: 14, kind: 'sword', x: 4568, y: 234, on: 'ground' }
];

/* ---- the last stand ----  rules in words: docs/level-one.md */
const ONE_ARENA = {
  x0: 4640, x1: 5010, y: 248, start: 4716,                                                                       // it begins when he passes start; he may always walk away to the left and come back
  spots: [4706, 4752, 4800, 4846, 4892, 4940, 4984], high: [[4790, 212], [4880, 212]],                       // where heaps push up out of the earth; high: on the two slabs of the stone ring, only while they stand
  apart: 62, near: 150, gap: .35, rest: 2.2, shine: 2,                                                                       // never closer to him than apart, never farther than near (upright he sees 147 px ahead, 48 behind); one after the other; quiet after a wave; shine: so long all the moons shine before the gate opens
  /* five waves for the five standing stones: each one won lights a moon (stones below). most: never more than this many up at a time (4 where nothing is said) */
  waves: [
    { name: 'the sleepers', who: [['sword', 'ahead'], ['sword', 'ahead'], ['sword', 'ahead']] },
    { name: 'the ring', most: 5, who: [['bow', 'high'], ['bow', 'high'], ['sword', 'ahead'], ['sword', 'behind'], ['sword', 'ahead']] },
    { name: 'the march', most: 5, who: [['sword', 'ahead'], ['sword', 'behind'], ['sword', 'ahead'], ['sword', 'behind'], ['sword', 'ahead'], ['sword', 'ahead']] },
    { name: 'the archers', most: 6, who: [['bow', 'high'], ['bow', 'high'], ['sword', 'ahead'], ['bow', 'behind'], ['sword', 'ahead'], ['bow', 'ahead']] },
    { name: 'the host', most: 7, who: [['sword', 'ahead'], ['sword', 'behind'], ['sword', 'ahead'], ['bow', 'high'], ['sword', 'behind'], ['bow', 'high'], ['sword', 'ahead'], ['sword', 'behind'], ['bow', 'ahead'], ['sword', 'ahead']] }
  ],
  /* the moons on the standing stones, in the order in which they are lit: [piece, x of the stone, y]. New moon, crescents, half, and last the full moon; the numbers behind: the box in the picture of the stone that holds its moon */
  stones: [['menhir_e', 4836, 250, 11, 11, 21, 22], ['menhir_b', 4740, 250, 9, 28, 17, 39], ['menhir_d', 4990, 250, 9, 26, 17, 37], ['menhir_c', 4694, 250, 5, 17, 11, 27], ['menhir_a', 4918, 250, 7, 21, 17, 32]],
  /* before every wave whatever is missing from this list comes back, where he is not looking or at least 70 px from him */
  supply: [['rock', 4688, 248, { size: 20, loose: 1 }], ['rock', 4710, 248, { size: 20, loose: 1, v: 1 }], ['rock', 4740, 248, { size: 34, v: 0 }], ['platform', 4790, 248, { size: 48 }], ['platform', 4880, 248, { size: 48 }], ['jar', 4824, 248, { v: 0 }], ['jar', 4837, 248, { v: 1 }], ['jar', 4849, 248, { v: 2 }], ['log', 4934, 248], ['pine', 4968, 248]],
  gate: { x: 5190, y: 220 }                                                                           // opens by itself when the last one has fallen; the end begins when he stands before it
};

/* ---- what stands where: [what, x, y, options] as in levels/proving.js ---- */
const ONE_THINGS = [
  // 1 the pool: small stones and jars beside the lantern, one stone worth lifting in front of the first heap
  ['rock', 176, 226, { size: 12, v: 2 }], ['rock', 206, 230, { size: 12, v: 1 }], ['jar', 232, 236, { v: 2 }], ['jar', 246, 236, { v: 1 }], ['jar', 262, 236, { v: 0 }], ['rock', 344, 236, { size: 20, v: 0 }],
  // the old garden: two stones, two sleepers in one line, behind them an altar with offerings; then soft earth over a hollow
  ['rock', 592, 204, { size: 20, loose: 1, v: 1 }], ['rock', 618, 204, { size: 20, v: 2 }], ['platform', 768, 204, { size: 48 }], ['jar', 756, 168, { v: 1 }], ['jar', 776, 168, { v: 0 }], ['soft', 840, 204], ['glow', 828, 252],
  // 2 the fisherman's bridge: his lamp at its head, cut wood on the other bank
  ['lamp', 968, 240], ['jar', 938, 240, { v: 1 }], ['bpost', 986, 240], ['bpost', 1104, 240], ['bridge', 988, 239, { x1: 1102 }], ['log', 1150, 240], ['log', 1152, 232], ['round', 1122, 240], ['rock', 1196, 240, { size: 20, loose: 1 }], ['jar', 1210, 240, { v: 0 }],
  // the watchman's slab at the edge of deep water
  ['log', 1266, 262], ['platform', 1356, 244, { size: 48 }],
  // the long stone: one throw from the first stone reaches it
  ['rock', 1456, 250, { size: 20, loose: 1, v: 2 }], ['jar', 1670, 250, { v: 1 }],
  // 3 the cavern: a lamp to take along, one crystal over jars that shows the trick, then three over three sleepers
  ['lamp', 1838, 250], ['spike', 1906, 150, { loose: 1 }], ['jar', 1898, 250, { v: 1 }], ['jar', 1914, 250, { v: 2 }], ['rock', 1938, 250, { size: 20, loose: 1 }], ['spike', 1984, 150, { loose: 1 }], ['spike', 2018, 150, { loose: 1 }], ['spike', 2052, 150, { loose: 1 }], ['glow', 2098, 250],
  // the low gallery: a chain of ripe crystals, one blow sets all of them off
  ['crystals', 2174, 282, { v: 1, ripe: 1 }], ['crystals', 2208, 282, { v: 0, ripe: 1 }], ['crystals', 2242, 282, { v: 1, ripe: 1 }], ['crystals', 2268, 282, { v: 1, ripe: 1 }],
  // the cracked wall: straight on, or over the top
  ['rock', 2408, 250, { size: 20, v: 1 }], ['wall', 2450, 250], ['jar', 2482, 250, { v: 1 }], ['glow', 2608, 250], ['jar', 2500, 144, { v: 0 }], ['jar', 2514, 144, { v: 1 }], ['rock', 2476, 144, { size: 20, loose: 1 }],
  // 4 the hunters' wood
  ['soft', 2736, 250], ['glow', 2722, 298], ['jar', 2752, 298, { v: 2 }], ['log', 2786, 250], ['pine', 2812, 250], ['rock', 2840, 250, { size: 12 }],
  ['log', 2906, 266], ['frame', 2904, 266], ['raft', 2904, 185, { len: 35 }],
  ['frame', 3060, 266], ['lantern', 3060, 185, { len: 30 }], ['frame', 3190, 266], ['raft', 3190, 185, { len: 35 }], ['bridge', 3095, 173, { x1: 3155 }], ['rock', 3010, 266, { size: 20, v: 0 }], ['pine', 3236, 266],
  ['shroom', 3296, 266], ['pine', 3442, 234], ['pine', 3458, 234], ['pine', 3474, 234], ['rock', 3574, 234, { size: 20, loose: 1, v: 1 }],
  // 5 the shrine in the falling water, and the crest with its boulders
  ['rock', 3724, 202, { size: 34, v: 0 }], ['rock', 3690, 202, { size: 20, loose: 1 }], ['platform', 3796, 207, { size: 48 }], ['platform', 3848, 207, { size: 48 }], ['platform', 3822, 171, { size: 28 }],
  ['rock', 4012, 170, { size: 34, loose: 1, v: 0, tough: 3.6 }], ['rock', 4047, 170, { size: 34, loose: 1, v: 1, tough: 3.6 }],
  ['rock', 4472, 218, { size: 20, loose: 1 }], ['platform', 4554, 234, { size: 48 }], ['rock', 4632, 234, { size: 20, loose: 1, v: 2 }]
];

/* what comes back when it is broken (regrow.js): everything that carries him, but not the two slabs of the last stand, which have their own rule (stand.js).
   ways: stepping stones over deep water, the tunnel behind the cracked wall and the landing places of the gorge: something huge that he brought there crumbles after a while */
const ONE_REGROW = { what: ['platform', 'bridge', 'bpost', 'frame', 'raft', 'shroom'], not: ONE_ARENA.supply.map(q => [q[0], q[1]]), ways: [[1028, 1062, 180, 262], [1418, 1488, 180, 262], [1614, 1686, 180, 262], [2468, 2624, 178, 252], [4343, 4401, 150, 240], [4433, 4491, 150, 230]] };

/* lanterns: where he comes back. The first one burns already */
const ONE_LANTERNS = [[146, 233, 'the pool'], [906, 240, 'the bridge'], [1716, 244, 'the great curtain'], [2086, 250, 'the crystal gallery'], [2660, 250, 'the forest gate'], [3258, 266, 'the glade'], [3686, 202, 'the shrine'], [4292, 234, 'the gorge'], [4664, 248, 'the lake shore']];
/* petals: 22, six of them on the way, the others for who looks around */
const ONE_PETALS = [[99, 226], [768, 138], [834, 240], [850, 240], [1111, 140], [1356, 178], [1605, 206], [1776, 224], [2232, 226], [2520, 238], [2550, 238], [2528, 112], [2730, 286], [2744, 286], [2900, 148], [3125, 138], [3334, 136], [3384, 96], [3822, 104], [4329, 196], [4507, 192], [5055, 222]];
const ONE_SECRETS = [{ name: 'the hollow under the garden', x0: 816, x1: 864, y0: 206, y1: 252, by: 'soft' }, { name: 'the tunnel behind the cracked wall', x0: 2468, x1: 2624, y0: 178, y1: 250, by: 'wall' }, { name: 'the hollow under the wood', x0: 2712, x1: 2760, y0: 252, y1: 298, by: 'soft' }, { name: 'the nest above the glade', x0: 3298, x1: 3410, y0: 60, y1: 150, by: 'shroom' }, { name: 'the top of the shrine', x0: 3790, x1: 3854, y0: 60, y1: 134, by: '' }];
const ONE_ZONES = [['The Pool', 0, 882], ['The River', 882, 1748], ['The Cavern', 1748, 2690], ['The Pines', 2690, 3580], ['The Great Falls', 3580, 4640], ['The Lake of the Moon', 4640, ONE_W]];
/* what one hears: falls [x, y, width, strength]; the others [from, to, how far it fades, strength] */
const ONE_SOUND = { falls: [[98, 226, 1, .75], [1789, 240, 2, 1], [3822, 200, 2, .9], [4329, 264, 1.5, .7], [4417, 264, 1.5, .7], [4506, 264, 1.5, .7]], river: [[-400, 1740, 120, .9], [4200, 4560, 100, .5], [4980, 5400, 120, .6]], cave: [[1840, 2670, 90, 1]], wind: [[2700, 3560, 120, 1], [3900, 4640, 80, .5]], night: [[-500, 1740, 100, 1], [2720, 3620, 100, .9], [4560, 5600, 100, 1]] };
/* light that falls into the cavern by itself: [x, y, how far, strength] */
const ONE_GLOWS = [[1789, 190, 120, .9], [1880, 236, 74, .7], [2234, 250, 115, .6], [2432, 214, 72, .62], [2528, 122, 84, .6], [2548, 226, 90, .55], [1932, 88, 50, .7], [2058, 62, 46, .6], [2196, 98, 54, .7], [2292, 44, 44, .6], [2372, 62, 46, .6]];
/* hints for the camera, between x0 and x1. up: look this many px higher (sideways only, where the picture is low); ahead: this many px farther in the direction he goes (upright only) */
const ONE_CAMERA = [{ x0: 2330, x1: 2440, up: 24 }, { x0: 2850, x1: 3240, up: 26 }, { x0: 3270, x1: 3410, up: 20 }, { x0: 3690, x1: 3860, up: 20 }, { x0: 3980, x1: 4100, up: -14, ahead: 24 }, { x0: 4680, x1: 5000, up: 10, middle: 1 }];

/* ---- scenery drawn for this level (assets/level1): only to look at. far: behind everything, in this order; over: on the rock; near: in front of him.
   [piece, x, y] with the piece's own anchor; [[pieces in turn], x, y, to, step] lays a row */
const ONE_SCENERY = {
  far: [
    ['op_massif', 150, 239], ['op_cliff', 98, 239], ['op_trunk', 2, 262], ['cloudpine', 640, 206], ['shrine_wall_a', 764, 206],
    [['farbank_a', 'farbank_b', 'farbank_c'], 890, 259, 1700, 96], ['arch_far_a', 1420, 259], ['far_isle', 1606, 259], ['willow', 1160, 242],
    ['cave_face', 1712, 0], ['hall_a', 2016, 252], ['column_a', 1910, 252], ['column_c', 2122, 262], ['heart_far', 2234, 284], ['column_b', 2352, 268], ['hall_b', 2566, 252], ['column_b', 2694, 254], ['beam_a', 1856, 130],
    [['gf_far_b', 'gf_far_a'], 3430, 266, 3600, 192], [['midtrunk_a', 'midtrunk_c', 'midtrunk_b', 'midtrunk_d'], 2706, 262, 3600, 58], [['haze_a', 'haze_b'], 2840, 30, 3500, 310], [['canopy_back_a', 'canopy_back_b'], 2690, 0, 3560, 200], [['under_a', 'under_b'], 2690, 252, 2860, 96], [['under_b', 'under_a'], 2860, 268, 3330, 96],
    ['giant_a', 2756, 252], ['giant_b', 2984, 268], ['giant_hollow', 3125, 268], ['giant_c', 3362, 260], ['giant_a', 3528, 236], [['canopy_a', 'canopy_b', 'canopy_c'], 2686, 0, 3560, 178],
    /* the great falls: one wall of water from the wood to the lake, in the shade so that bones stand out in front of it. What he walks through is in ONE_FALLS */
    [['wet_a', 'wet_b'], 3592, 78, 4620, 96], [['wet_b', 'wet_a'], 3592, 206, 4620, 96], [['wet_a', 'wet_b'], 4310, 302, 4524, 96],
    ['gf_sheet_b~dim', 3600, 72], ['gf_sheet_a~dim', 3690, 70], ['gf_sheet_a~dim', 3878, 72], ['gf_sheet_b~dim', 3994, 70], ['gf_sheet_c~dim', 4090, 74], ['gf_sheet_a~dim', 4174, 71], ['gf_sheet_b~dim', 4340, 72], ['gf_sheet_a~dim', 4428, 70], ['gf_sheet_b~dim', 4534, 73],
    ['gf_rib_b', 3594, 76], ['gf_rib_c', 3688, 72], ['gf_rib_b', 3986, 76], ['gf_rib_a', 4085, 78], ['gf_rib_c', 4165, 74], ['gf_rib_a', 4282, 76], ['gf_rib_c', 4300, 92], ['gf_rib_c', 4376, 84], ['gf_rib_c', 4464, 80], ['gf_rib_a', 4529, 76], ['gf_rib_c', 4622, 78],
    ['gf_ledge_b', 3738, 112], ['gf_ledge_b', 4128, 126], ['gf_ledge_c', 4226, 134], ['gf_ledge_a', 4578, 122],
    [['wet_a', 'wet_b'], 3774, 20, 3870, 96], [['wet_b', 'wet_a'], 3774, 148, 3870, 96], ['gf_rib_a', 3780, 18], ['gf_rib_b', 3864, 18], ['shrine_arch', 3716, 204], ['cloudpine_s', 4030, 172],
    [['lake_a', 'lake_b'], 4620, 227, ONE_W, 192], ['headland_l', 4636, 227], ['headland_r', ONE_W - 2, 227], ['lakeisle_a', 4752, 227], ['lakeisle_d', 4944, 227], ['lakeisle_c', 5064, 227],
    ['menhir_c', 4694, 250], ['menhir_b', 4740, 250], ['menhir_e', 4836, 250], ['menhir_a', 4918, 250], ['menhir_d', 4990, 250], ['blossom', 5248, 246], ['menhir_b', 5118, 246], ['shrine_wall_b', 5190, 246]
  ],
  over: [['skyhole', 1850, 92], ['geode_a', 1932, 92], ['geode_c', 2058, 66], ['geode_b', 2196, 102], ['geode_c', 2292, 48], ['geode_a', 2372, 66], ['canopy_b', 2664, 0], ['geode_a', 1972, 292], ['geode_b', 2432, 286], ['geode_c', 2590, 288], ['strata_a', 640, 262], ['strata_b', 2780, 288], ['strata_c', 4014, 224], ['strata_d', 4100, 268], ['strata_a', 3710, 252], ['strata_b', 4220, 286]],
  near: [['op_stones', 74, 252], ['op_glitter', 54, 239], ['op_gold', 142, 239], ['bank_r', 226, 276], ['bank_r', 223, 304], ['pads_a', 1010, 267], ['pads_b', 1082, 271], ['pads_c', 1292, 266], ['pads_a', 1410, 267], ['pads_c', 1484, 272], ['pads_b', 1606, 268], ['pads_a', 1682, 270], [['gf_mist_a', 'gf_mist_b'], 4310, 320, 4524, 192], ['pads_b', 5030, 262], ['petals_b', 5074, 258], ['petals_a', 5020, 268],
    /* stones and banks that soften the edges of the pools (pieces of the kit) */
    ...[[1220, 1320, 258], [1750, 1832, 246], [3770, 3874, 204], [5010, 5100, 252]].flatMap(([a, b, y]) => [['bank_l', a, y + 17], ['bank_r', b, y + 17], ['bank_l', a + 4, y + 60], ['bank_r', b - 4, y + 60], ['pool_stone_b', (a + b >> 1) - 6, y + 52], ['pool_stone_a', (a + b >> 1) + 16, y + 72], ['pool_stone_c', (a + b >> 1) - 20, y + 84]]),
    ['bank_l', 3770, 300], ['bank_r', 3874, 300], ['bank_l', 3764, 330], ['bank_r', 3880, 330], ['bank_l', 4310, 290], ['bank_r', 4524, 290], ['bank_l', 4306, 322], ['bank_r', 4528, 322],
    ...[[990, 1100, 258], [1392, 1504, 258], [1586, 1700, 258]].flatMap(([a, b, y]) => [['bank_l', a, y + 26], ['bank_r', b, y + 24]])]
};

function makeLevelOne(base, art) {
  const W = ONE_W, H = ONE_H, top = new Int16Array(W).fill(H), GRID = new Uint8Array(W * H), terrain = [], deco = [], far = [], near = [], things = [], trees = [], oneway = [], back = [], abc = 'abcd';
  const clampX = x => Math.max(0, Math.min(W - 1, x)), mix = (a, i) => a[((i * 7 + (i >> 2)) % a.length + a.length) % a.length];
  let sd = 77; const rnd = () => (sd = sd * 16807 % 2147483647) / 2147483647;
  const T = (what, x, y, o) => things.push([what, x, y, Object.assign({}, o)]);

  /* ---- ground: pieces and collision ---- */
  let k = 0; const at = (x, y) => { for (let j = y; j < H; j++) GRID[j * W + x] = 1; };
  for (const r of ONE_GROUND) {
    if (typeof r[0] === 'string') {
      const up = /up/i.test(r[0]), w = /[a-z]/.test(r[0]) ? 96 : 48, n = w === 96 ? `slope_${up ? 'up' : 'dn'}_${r[1] & 1 ? 'b' : 'a'}` : `steep_${up ? 'up' : 'dn'}`, t = art && art[n] && art[n].top;
      for (let i = 0; i < w; i++) top[r[1] + i] = r[2] + (t ? t[i] : Math.round((up ? -32 : 32) * i / w));
      back.push([r[2] - (up ? 32 : 0), () => { terrain.push([n, r[1], r[2], r[1], r[1] + w]); for (let y = r[2] + 56; y < H; y += 64) terrain.push(['ground_fill_b', r[1], y, r[1], r[1] + w]); }]); continue;
    }
    const [x0, x1, y, kind, mine] = r, own = [...(mine || '')].filter(c => art && art['ground_top_' + c]); back.push([y, () => {
      for (let x = x0; x < x1; x += 96) {
        const e = Math.min(x1, x + 96), v = abc[k++ % 4], m = own.length && kind === 'top' ? own[(x - x0) / 96 % own.length] : v, t = kind === 'top' ? art && art['ground_top_' + m] && art['ground_top_' + m].top : art && art['ground_top_' + v] && art['ground_top_' + v].top;
        if (kind === 'bed') { if (x < 224 && art && art.op_bank_l) { for (let i = x; i < e; i++) top[i] = y; continue; } for (let q = y; q < H; q += 64) terrain.push(['ground_deep_' + v, x, q, x, e]); terrain.push(['pool_bed_' + abc[k % 3], x, y, x, e]); for (let i = x; i < e; i++) top[i] = y; continue; }
        terrain.push(['ground_top_' + m, x, y, x, e]); for (let q = y + 56, d = 0; q < H; q += 64, d++) terrain.push([(d ? 'ground_deep_' : 'ground_fill_') + abc[(k + d) % 4], x, q, x, e]);
        for (let i = x; i < e; i++) top[i] = y + (t && x1 - x0 > 60 ? t[i - x] : 0);
      }
    }]);
  }
  back.sort((a, b) => a[0] - b[0]); for (const b of back) b[1]();
  const shapes = []; for (const [n, x, y, w] of ONE_SHAPES) { const a = art && art[n], t = a && a.top, x0 = a ? x + (a.col ? a.col[0] : -a.ax) : n === 'op_bank_l' ? 0 : n === 'op_bank_r' ? x : x - w / 2, i0 = t ? t.findIndex(q => q !== null) : 0; for (let i = 0; i < w; i++) if (x0 + i >= 0) top[x0 + i] = y + (t && t[i0 + i] !== null && t[i0 + i] !== undefined ? t[i0 + i] : 0); shapes.push([n, x, y, 0, W]); if (!a) for (let q = y; q < H; q += 64) shapes.push([q === y ? 'ground_top_a' : 'ground_deep_a', x0, q, x0, x0 + w]); }
  for (const t of terrain.slice()) if (/^ground_top/.test(t[0]) && t[1] > 60 && t[1] < W - 60 && Math.abs(top[t[1] - 3] - top[t[1] + 3]) < 5) { terrain.push(['face_hi_' + abc[(t[1] / 7 | 0) % 4], t[1], t[2] + 34, 0, W]); if (t[2] + 74 < H) terrain.push(['face_lo_' + abc[(t[1] / 5 | 0) % 4], t[1], t[2] + 74, 0, W]); }
  for (let x = 0; x < W; x++) at(x, Math.max(0, top[x]));
  const ends = []; const free = x => !ONE_SHAPES.some(([n, X, , w]) => Math.abs(x - (n === 'op_bank_l' ? X - w / 2 : n === 'op_bank_r' ? X + w / 2 : X)) < w / 2 + 3); for (let i = 1; i < W; i++) { const d = free(i) ? top[i] - top[i - 1] : 0; if (d > 7) ends.push([`ground_end_r_${'abc'[i % 3]}`, i - 1, top[i - 1]]); else if (d < -7) ends.push([`ground_end_l_${'abc'[i % 3]}`, i, top[i]]); }
  for (const e of ends) { let n = terrain.findIndex(t => t[2] > e[2] + 7 && /top|slope|steep|bed/.test(t[0])); if (n < 0) n = terrain.length; terrain.splice(n, 0, [...e, 0, W]); }
  /* stones that stand in water: the water is drawn over their feet, so for the eye the ground there is the bed */
  const seen = top.slice(); for (const [n, x, , w] of ONE_SHAPES) if (/stone|shelf/.test(n) && art && art[n]) for (let i = x - w / 2; i < x + w / 2; i++) seen[i] = 306; if (art && art.op_bank_l) seen.fill(306, 0, 224);
  terrain.push(...shapes); const solid = (x0, y0, x1, y1) => { for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) GRID[y * W + x] = 1; };

  /* ---- rock overhead, free blocks, ledges ---- */
  for (const [x0, x1, y] of ONE_ROOF) { solid(x0, 0, x1, y); for (let x = x0, i = x0; x < x1; x += 96, i++) { for (let q = y - 90, j = 0; q > -64; q -= 64, j++) terrain.push(['ground_deep_' + mix(abc, i + j), x, q, x0, x1]); terrain.push(['cave_roof_' + mix(abc, i), x, y, x0, x1]); } }
  for (const [x, y, w] of ONE_BLOCKS) { solid(x - w / 2, y, x + w / 2, y + 34); terrain.push(['lintel' + w, x, y, 0, W]); }
  for (const [n, x, y, w, plain] of ONE_LEDGES) { const a = art && art[n], c = a && a.col || [-w / 2, 0, w / 2, 4]; terrain.push([a || !plain ? n : plain, x, y, 0, W]); oneway.push({ x: x + c[0], y: Array(c[2] - c[0]).fill(y), kind: /bough|rung/.test(n) ? 'bough' : 'shelf', thick: 4, at: terrain[terrain.length - 1] }); for (let i = x + c[0]; i < x + c[2]; i++) for (let j = 0; j < 4; j++) if (!GRID[(y + j) * W + i]) GRID[(y + j) * W + i] = 2; }      // a ground slam breaks them, they grow back: PLATS in sim.js

  for (const t of ONE_THINGS) T(...t); for (const t of ONE_ARENA.supply) T(...t);
  dress({ W, H, top, GRID, T, F: (n, x, y, x0 = 0, x1 = W, y1 = H) => far.push([n, x, y, x0, x1, y1]), D: (n, x, y) => deco.push([n, x, y]), N: (...a) => near.push(a), trees, rnd, mix, abc, drawn: n => !!(art && art[n]) });

  /* the rule of deep water holds only between the rocks that stand in it: on a rock he is safe */
  const water = []; for (const [x0, x1, y, , kind] of ONE_WATER) { let from = -1; for (let x = x0; x <= x1; x++) { const wet = x < x1 && (kind !== 'deep' || top[x] > y); if (wet && from < 0) from = x; if (!wet && from >= 0) { water.push({ name: kind, x0: from, x1: x, y, kind }); from = -1; } } }
  const pools = ONE_WATER.map(([x0, x1, y, bed, kind], i) => Object.assign({ x0, x1, y, bed, kind }, !i && art && art.op_bank_l ? { through: 1 } : {})), scale = base.w / W;
  const LV = Object.assign({}, base, { name: 'The Champion at the Moonlit River', world: 1, one: 1, w: W, h: H, spawn: { x: 30, y: 232, facing: 1 }, goal: { x: ONE_ARENA.gate.x, y: ONE_ARENA.gate.y, w: 28, gate: { x: ONE_ARENA.gate.x, y: ONE_ARENA.gate.y } },
    regrow: ONE_REGROW, zones: ONE_ZONES.map(([name, x0, x1], i) => ({ id: i + 1, name, x0, x1 })), solids: [], oneway, stone: [[1804, 2690]], dark: [[1800, 1900, 2625, 2725]], path: 4640, signs: [{ x0: 806, x1: 874, y: 206, what: 'slam' }, { x0: 2702, x1: 2770, y: 252, what: 'slam' }], foes: ONE_MONSTERS.length + ONE_ARENA.waves.reduce((a, w) => a + w.who.length, 0), glows: ONE_GLOWS, air: { leaf: [2700, 3600], blossom: [4900, 5150, 5280], drip: [1820, 2680, 1804, 2690] }, moonstones: [], lilies: [], logs: [], wind: [], ambient: [],
    petals: ONE_PETALS.map(([x, y]) => ({ x, y })), secrets: ONE_SECRETS, lanterns: ONE_LANTERNS.map(([x, y, name], i) => ({ id: 'L' + i, x, y, name, lit: !i })),
    fireflies: [[190, 200], [330, 206], [520, 190], [1130, 214], [1240, 226], [1560, 214], [2730, 220], [2860, 214], [3010, 226], [3270, 226], [3470, 196], [3720, 170], [4240, 206], [4700, 214], [4900, 210], [5140, 214]].map(([x, y], i) => ({ x, y, r: 14 + i % 3 * 3 })),
    water, pools, falls: ONE_FALLS.map(([x0, x1, y0, y1, a, foot, dim]) => Object.assign({ x0, x1, y0, y1, art: a }, foot ? { foot } : {}, dim ? { dim } : {})), terrain, deco, far, near, things, trees, top: seen, camera: ONE_CAMERA, sound: ONE_SOUND, arena: ONE_ARENA, scale,
    moon: Object.assign({}, base.moon, { keys: base.moon.keys.map(k => Object.assign({}, k, { y_sideways: k.y_sideways < 32 ? Math.max(k.r + 4, k.y_sideways - 10) : k.y_sideways })) }),      // sideways a little higher than in the river level, so that it does not sink to a sliver behind the peaks
    moonFade: [2000, 2790, 2900], tone: cx => cx, moonX: cx => cx * scale, back: (camx, vw) => camx * (base.w - vw) / (W - vw),                  // backgrounds and moon of the river level, stretched over this one
    looks: [[0, 0], [560, 420], [900, 760], [1700, 1400], [1760, 1660], [1900, 1900], [2560, 2100], [2700, 2470], [3460, 3010], [3640, 3230], [4300, 3960], [4620, 4230], [5280, 4800]],
    nearby: [[0, 250, 1350], [1100, 2890, 3850], [2060, 1440, 2080], [2700, 4980, 5740], [3460, 250, 1350], [4560, 2890, 3850], [5520, 250, 1350]] });
  return { LV, GRID, monsters: ONE_MONSTERS.map(m => [m.kind, m.x, m.y, m]), arena: ONE_ARENA };
}

/* ---- plants, far woods and rocks: only to look at, or small things that bend and can be cut ---- */
function dress({ W, H, top, GRID, T, F, D, N, trees, rnd, mix, abc, drawn }) {
  const busy = [...ONE_THINGS, ...ONE_ARENA.supply].filter(t => !/spike|raft|lantern|frame|bridge/.test(t[0])).map(t => [t[1], t[2]]), flat = x => x > 4 && x < W - 5 && Math.abs(top[x + 4] - top[x]) < 5 && Math.abs(top[x - 4] - top[x]) < 5;
  const grass = (x0, x1, gap, kinds) => { for (let x = x0; x < x1; x += gap * (.7 + .6 * rnd())) { const X = Math.round(x); if (flat(X) && !busy.some(b => Math.abs(b[0] - X) < 7 && Math.abs(b[1] - top[X]) < 4)) T('plant', X, top[X], { k: 'grass_' + kinds[Math.floor(rnd() * kinds.length)] }); } };
  for (const [x0, x1, gap, kinds] of [[4, 54, 12, 'abcdef'], [136, 466, 17, 'abcdef'], [480, 560, 24, 'acf'], [570, 812, 16, 'abcdef'], [886, 984, 16, 'abcdef'], [1106, 1216, 15, 'bcde'], [1324, 1388, 15, 'acf'], [1430, 1462, 12, 'acf'], [1508, 1584, 17, 'acf'], [1704, 1746, 13, 'acf'],
    [2694, 2708, 9, 'bbd'], [2764, 2856, 13, 'bbdde'], [2866, 3326, 15, 'bcde'], [3340, 3420, 22, 'acf'], [3430, 3576, 13, 'bbdde'], [3680, 3766, 17, 'acf'], [3998, 4060, 16, 'acf'], [4162, 4306, 17, 'acf'], [4352, 4394, 11, 'acf'], [4441, 4484, 11, 'acf'], [4528, 4636, 16, 'abcdef'], [4644, 5006, 16, 'abcdef'], [5106, 5150, 12, 'bcde'], [5230, 5276, 12, 'bcde']]) grass(x0, x1, gap, kinds);
  for (const [n, x] of [['reed_a', 172], ['reed_b', 178], ['reed_c', 186], ['fern_a', 284], ['flower_a', 306], ['flower_b', 314], ['flower_c', 400], ['fern_b', 576], ['flower_a', 640], ['flower_b', 648], ['flower_c', 800], ['reed_a', 980], ['reed_c', 1108], ['reed_b', 1214], ['reed_a', 1324], ['reed_b', 1386], ['reed_c', 1458], ['reed_a', 1508], ['reed_b', 1582], ['reed_c', 1704], ['fern_a', 2724], ['fern_b', 2792], ['fern_a', 2870], ['fern_b', 3160], ['flower_a', 3276], ['flower_b', 3282], ['flower_c', 3318], ['fern_a', 3434], ['fern_b', 3540], ['flower_a', 4180], ['fern_a', 4532], ['reed_a', 5002], ['reed_b', 5106], ['reed_c', 5112], ['flower_a', 5150],
    ['smallshroom_a', 1870], ['smallshroom_b', 1960], ['smallshroom_c', 2070], ['smallshroom_a', 2290], ['smallshroom_b', 2590], ['smallshroom_c', 2760], ['smallshroom_a', 3000], ['smallshroom_b', 3250], ['pebbles_a', 170], ['pebbles_b', 380], ['pebbles_c', 700], ['pebbles_d', 1130], ['pebbles_a', 1890], ['pebbles_b', 2030], ['pebbles_c', 2400], ['pebbles_d', 3704], ['pebbles_a', 4200], ['pebbles_b', 4680], ['pebbles_c', 4854]]) if (flat(x)) T('plant', x, top[x], { k: n });
  for (const [v, x] of [['f', 300], ['a', 420], ['b', 664], ['c', 920], ['d', 1126], ['b', 1572], ['c', 2744], ['d', 2950], ['b', 3270], ['c', 3566], ['f', 4220], ['b', 4590], ['c', 4700], ['d', 4900]]) T('boulder', x, top[x], { v: 'abcdef'.indexOf(v) });
  for (const [n, x, y, f] of [['frog', 128, 236, 1], ['bird', 420, 236, -1], ['bird', 764, 158, 1], ['moth', 190, 192, 1], ['moth', 960, 210, 1], ['frog', 1112, 240, 1], ['frog', 1326, 244, -1], ['frog', 1456, 250, -1], ['moth', 1830, 216, 1], ['bird', 2784, 250, 1], ['bird', 2976, 178, -1], ['moth', 3050, 222, 1], ['frog', 3318, 266, 1], ['bird', 3340, 150, 1], ['bird', 3540, 234, -1], ['bird', 4040, 170, 1], ['bird', 4560, 234, -1], ['frog', 5000, 248, 1], ['moth', 4640, 212, 1], ['bird', 5150, 244, -1]]) T('critter', x, y, { k: n, f });
  /* the drawn scenery; while it is missing, rows of pines and cliffs of the kit stand in */
  const pictures = drawn('op_cliff'), lay = (list, put) => { for (const q of list) if (!Array.isArray(q[0])) put(...q); else for (let x = q[1], i = 0; x < q[3]; x += q[4], i++) put(q[0][i % q[0].length], x, q[2], q[1], q[4] === 96 || q[4] === 192 ? q[3] : W); };
  /* far rows of pines, cliffs, and young trees that bend and can be felled */
  const row = (x0, x1, gap, kinds) => { for (let x = x0, i = x0; x < x1; i++) { const X = Math.round(x); if (flat(X)) F('farpine_' + mix(kinds, i), X, top[X] + 2); x += gap * (.6 + .8 * rnd()); } };
  const cliff = (x0, x1, y, bottom, pines = '') => {
    for (let x = x0, i = x0; x < x1; x += 96, i++) for (let q = y + 86, j = 0; q < bottom; q += 64, j++) F('cliff_fill_' + mix(abc, i + j), x, q, x0, x1, bottom);
    for (let x = x0, i = x0; x < x1; x += 96, i++) F('cliff_top_' + mix(abc, i), x, y, x0, x1, bottom); for (let x = x0 + 96; x < x1 - 8; x += 96) for (let q = y + 50; q < bottom - 12; q += 52) F('cliff_patch_' + mix(abc, x + q), x + q % 9 - 4, q, x0, x1, bottom);
    F('cliff_end_l', x0, y, 0, W, bottom); F('cliff_end_r', x1 - 1, y, 0, W, bottom); [...pines].forEach((c, i) => F('bgpine_' + c, Math.round(x0 + 12 + (x1 - x0 - 24) * (i + .5) / pines.length + (i % 2 ? 4 : -3)), y + 5 + i % 3));
  };
  for (let x = 1804, i = 0; x < 2690; x += 96, i++) for (let y = 0, j = 0; y < 316; y += 64, j++) F('cave_back_' + mix(abc, i + j * 3), x, y, 1804, 2690); for (let x = 1850; x < 2680; x += 92) for (const y of [90, 150, 214]) F('cave_patch_' + 'abc'[(x + y) % 3], x, y + x % 17);
  row(330, 466, 24, 'cabe'); row(570, 812, 22, 'bade'); row(890, 984, 20, 'abce'); row(1106, 1216, 18, 'acbe'); if (!pictures) { row(2694, 3330, 12, 'fdcebd'); row(3430, 3576, 13, 'dcef'); } row(4164, 4306, 20, 'cbde'); row(4500, 4598, 20, 'bcde');
  if (!pictures) { cliff(40, 330, 148, 262, 'bdcaebd'); cliff(560, 640, 164, 208, 'b'); cliff(1706, 1806, -20, 262); cliff(3776, 3886, 26, 214, 'bd'); cliff(4306, 4520, 52, 314, 'bdcae'); }
if (pictures) { lay(ONE_SCENERY.far, F); lay(ONE_SCENERY.over, D); lay(ONE_SCENERY.near, N); }
  F('cave_back_c', 770, 206, 817, 863, 256); F('cave_back_c', 2666, 252, 2713, 2759, 302);
  for (const [n, x, y] of [['a', 1862, 150], ['c', 1940, 150], ['b', 2080, 150], ['d', 2130, 168], ['a', 2200, 168], ['c', 2256, 168], ['b', 2340, 106], ['d', 2440, 60], ['a', 2560, 60], ['c', 2640, 60]]) D('stalactite_' + n, x, y);
  if (pictures) for (const [n, x, y] of [['a', 61, 140], ['a', 72, 143], ['a', 121, 136], ['b', 132, 131], ['a', 144, 129], ['e', 155, 122], ['b', 164, 119], ['e', 199, 100], ['b', 212, 100], ['c', 226, 95], ['b', 240, 97], ['a', 252, 93], ['a', 284, 123], ['a', 297, 132], ['a', 322, 168], ['a', 3779, 20], ['b', 3594, 80], ['a', 3690, 76], ['b', 3987, 80], ['a', 4084, 82], ['b', 4166, 78], ['a', 4296, 92], ['a', 4378, 88], ['b', 4465, 84], ['a', 4530, 80], ['b', 4622, 82], ['e', 4610, 84]]) trees.push(['bgpine_' + n, x, y]);
  for (const [n, x] of [['e', 340], ['c', 408], ['a', 580], ['d', 800], ['b', 924], ['c', 1136], ['e', 1210], ['d', 2698], ['f', 2784], ['c', 2850], ['d', 3000], ['e', 3126], ['f', 3254], ['d', 3436], ['e', 3570], ['c', 3684], ['a', 4170], ['d', 4282], ['b', 4534], ['e', 4626], ['c', 4588], ['b', 5150]]) trees.push(['bgpine_' + n, x, top[x] + 1]);
}
if (typeof module !== 'undefined') module.exports = { makeLevelOne, ONE_GROUND, ONE_MONSTERS, ONE_ARENA, ONE_THINGS, ONE_LANTERNS, ONE_PETALS, ONE_SECRETS, ONE_WATER, ONE_FALLS, ONE_CAMERA };
