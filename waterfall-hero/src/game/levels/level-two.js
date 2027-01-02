/* Level two: all places as plain data. From now on this file belongs to the team chase and ship; everybody else only reads it. First filling: work/level2/round2/chase/code/street.js.
   320 px high, x from left to right, pixels and seconds. What the lists mean: docs/level-two.md */
const TWO = {
  w: 7670, name: 'The Thief of the Greek City', title: ['The Thief of the', 'Greek City'], spawn: 72, ends: 5,
  zones: [['The Bazaar', 0, 1400], ['The Colonnade', 1400, 2650], ['Stairs and Roofs', 2650, 4150], ['The Workshops', 4150, 5450], ['The Harbour Lanes', 5450, 6800], ['The Ship', 6800, 7670]],
  /* corners of the ground; between them steps of one pixel. Where there is water it has a hole */
  ground: [[0, 244], [1400, 244], [1424, 226], [2660, 226], [2860, 130], [2930, 130], [2932, 262], [3960, 262], [4030, 200], [4150, 200], [4230, 244], [5450, 244], [5470, 250], [6704, 250], [6855, 218], [6950, 218], [6978, 244], [7516, 244], [7552, 214], [7670, 214]],
  water: [[5820, 5862, 262], [6090, 6130, 262]],      // basins of the dyers
  sea: 6488,                                       // nothing of sea, masts or open horizon is painted to the left of it
  ship: 6704, wood: [[6704, 7670]],                // from here on he walks on planks
  /* one-way: [x0, x1, y, kind]. A slam breaks them, they stand again after 8 seconds (LV.oneway, sim.js) */
  platforms: [
    [300, 372, 196, 'awning'], [610, 690, 196, 'awning'], [704, 784, 190, 'awning'], [968, 1050, 196, 'awning'], [1064, 1140, 190, 'awning'], [1530, 1580, 180, 'scaffold'], [1600, 1960, 140, 'architrave'], [2300, 2350, 178, 'scaffold'], [2364, 2570, 138, 'architrave'],
    [2966, 3130, 130, 'roof'], [3170, 3300, 130, 'roof'], [3342, 3540, 118, 'roof'], [3580, 3800, 126, 'roof'], [3840, 4010, 136, 'roof'], [3306, 3336, 208, 'crates'], [3304, 3338, 166, 'crates'], [3806, 3834, 208, 'crates'], [3804, 3836, 170, 'crates'], [4016, 4070, 170, 'crates'],
    [4360, 4430, 196, 'shelf'], [4446, 4620, 150, 'loft'], [4960, 5030, 196, 'shelf'], [5046, 5200, 150, 'loft'], [5620, 5690, 200, 'crates'], [5930, 6010, 198, 'crates'], [6330, 6420, 200, 'crates'],
    [7194, 7252, 218, 'cargo'], [7204, 7236, 194, 'cargo'], [7299, 7334, 223, 'barrels'], [7308, 7325, 202, 'barrels'], [7378, 7510, 178, 'house roof'], [7124, 7176, 166, 'mast basket'],
    /* more awnings, at the end so that the numbers of the others stay */
    [98, 180, 185, 'awning'], [478, 566, 174, 'awning'], [2304, 2362, 176, 'awning'], [4236, 4302, 184, 'awning'], [5940, 6006, 182, 'awning'], [5756, 5802, 188, 'awning']],
  lamps: [60, 700, 1440, 2250, 2880, 3760, 4260, 4880, 5490, 6150, 6866, 7116, 7380],
  /* who stands where: b false beggar with a dagger, r a real beggar, p man with the fire pots; lo: in the alley below the roofs */
  foes: [['b', 770], ['r', 1150], ['b', 1185], ['b', 1225], ['r', 1500], ['b', 1830], ['b', 1862], ['p', 2210], ['b', 2340], ['b', 2960, 'lo'], ['b', 3160], ['b', 3240, 'lo'], ['p', 3440], ['b', 3520, 'lo'], ['r', 3620, 'lo'], ['b', 3700], ['p', 3780], ['p', 4540], ['b', 4690], ['b', 4722], ['p', 4940], ['b', 5640], ['p', 5990], ['r', 6225], ['b', 6255], ['b', 6285], ['r', 6315], ['p', 6400], ['b', 6590]],
  /* things to throw, from the kit of things.js until the city has its own */
  jars: [180, 500, 820, 1230, 1540, 2080, 2540, 2900, 3180, 3420, 3700, 4220, 4560, 4860, 5240, 5560, 5740, 6030, 6300, 6520],
  /* the city's own things, [kind, x, y, options] as in LV.things: the kinds come from city.js */
  city: [],
  /* the thief. at: px ahead when the hero may move; shop: the coin stall of the opening, keeper: who stands behind it, grab: from here he reaches over the counter */
  thief: {
    at: 126, shop: [108, 172], keeper: 140, grab: 180, hide: 6270, plank: 6772,
    gates: [2610, 5390],                           // here a gate shuts behind him and his gang comes out of the doors
    /* what he does while he waits for the hero: [x, what]. It counts for the stretch around it */
    waits: [[540, 'pant'], [930, 'count'], [1350, 'nose'], [1990, 'pant'], [2420, 'mock'], [2780, 'sit'], [3250, 'count'], [3500, 'mock'], [3960, 'laugh'], [4330, 'count'], [4840, 'laugh'], [5290, 'nose'], [5780, 'pant'], [6060, 'mock'], [6660, 'nose']],
    /* what he does against the hero: [x, kind]. stall and shelf fall over (a low heap in the way), a jar is thrown, an awning comes down */
    tricks: [[400, 'stall'], [600, 'jar'], [960, 'awning'], [1120, 'stall'], [1480, 'jar'], [1700, 'stall'], [2130, 'jar'], [2360, 'awning'], [3120, 'jar'], [3400, 'stall'], [3640, 'jar'], [4050, 'stall'], [4420, 'shelf'], [4650, 'jar'], [4980, 'shelf'], [5180, 'jar'], [5600, 'stall'], [5900, 'jar'], [6010, 'awning'], [6420, 'stall'], [6560, 'jar']],
    /* what the hero can turn against him: [x, kind, seconds he loses, blow it needs (1 any, 3 third stroke, slam or something thrown)]. He must be 5 to 95 px behind it */
    toys: [[470, 'rope', .8, 1], [860, 'melons', .8, 1], [1290, 'carpet', .9, 1], [1640, 'column', 1.1, 3], [1900, 'column', 1.1, 3], [2290, 'waterjar', .8, 1], [3070, 'line', .8, 1], [3460, 'pigeons', .8, 1], [3880, 'line', .8, 1], [4290, 'oil', 1.1, 1], [4760, 'oil', 1.1, 1], [5090, 'rack', .9, 1], [5700, 'net', 1.1, 1], [6200, 'rope', .9, 1], [6470, 'barrels', 1.1, 1]],
    /* his own bad luck, always at the same place, so that it can be learned: [x, seconds, what] */
    stumbles: [[900, .45, 'hens'], [1780, .45, 'dog'], [2560, .45, 'porter'], [3620, .5, 'tile'], [4700, .5, 'pot'], [5960, .5, 'wet']]
  },
  /* who comes out of the doors at the two gates, one after the other, 55 px before the gate and more to the left */
  gangs: [['b', 'b', 'p', 'b'], ['b', 'b', 'p', 'b', 'b']],
  /* the ship. heaps: cargo he tips over behind him, 28 px wide, 66 high; begin: here the next wave starts; perch: where he sits; door: of the deck house; nets: cargo that hangs from the yard: struck, it falls on those below; knots: ropes of the sail: struck, the loose sail sweeps over the deck */
  deck: { x0: 6846, x1: 7610, rail: 6838, heaps: [7085, 7351], wide: 28, high: 66, begin: [6866, 7122, 7384], perch: [7099, 7365, 7592], door: 7444, mast: 7150, knots: [6990, 7340], nets: [7040, 7270],
    /* who comes, where he waits ('<': over the rail behind the hero), most: how many may be there at once */
    waves: [
      { most: 4, who: [['b', 6936], ['b', 6985], ['b', 7010], ['b', '<'], ['b', 7036], ['b', 7066], ['b', '<'], ['b', 7056]] },
      { most: 5, who: [['b', 7156], ['b', 7184], ['p', 7332], ['b', 7212], ['b', '<'], ['b', 7246], ['b', 7278], ['p', 7312], ['b', '<'], ['b', 7322]] },
      { most: 5, who: [['b', 7412], ['b', 7436], ['p', 7588], ['b', '<'], ['b', 7500], ['f', 'door'], ['b', 7562], ['b', 7586], ['p', 7594], ['b', '<'], ['b', 7600]] }] }      // before them the first fat pirate breaks out of the door
};
const TWO_WHO = { b: 'beggar', r: 'poor', p: 'potman', f: 'pirate' };
function makeLevelTwo(base) {
  const L = makePlace(base, Object.assign({}, TWO, { things: TWO.jars.map((x, i) => ['jar', x, 0, { v: i % 2 }]) })), roof = x => TWO.platforms.find(p => p[3] === 'roof' && x >= p[0] && x < p[1]), on = (x, lo) => { const r = lo !== 'lo' && roof(x); return r ? r[2] : L.line(x); };
  for (const t of L.LV.things) t[2] = on(t[1]);
  /* gangs, crews and the first pirate wait out of the world (away) until the thief or the ship calls them */
  const far = (k, x, g) => ({ kind: TWO_WHO[k], x, y: on(x), g, away: 1 }), D = TWO.deck;
  return Object.assign(L, { data: TWO, city: TWO.city, people: [...TWO.foes.map(([k, x, lo]) => ({ kind: TWO_WHO[k], x, y: on(x, lo), g: 'street' })),
    ...TWO.gangs.flatMap((q, i) => q.map((k, j) => far(k, TWO.thief.gates[i] - 55 - j * 34, 'gate' + i))), far('f', D.door, 'door'), ...D.waves.flatMap((w, i) => w.who.map(([k, x]) => far(k, typeof x === 'number' ? x : D.door, 'wave' + (i + 1))))] });
}
if (typeof module !== 'undefined') module.exports = { TWO, makeLevelTwo };
