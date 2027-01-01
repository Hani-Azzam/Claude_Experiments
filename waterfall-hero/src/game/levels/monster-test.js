/* The monster test page: the river level, but he starts on the long flat forest floor and skeletons lie along the whole way.
   setup(LV) changes the level before makeSim; the rest goes to addMonsters. y need not be exact: the nearest ground is taken. */
const MONSTER_TEST = {
  start: { x: 2424, y: 280, lantern: 4, zone: 4 },
  /* his lantern stands at the left end of the forest floor here, so he comes back close by */
  setup(LV) { const l = LV.lanterns[4]; l.x = 2402; l.y = 280; l.lit = true; LV.spawn.x = 2424; LV.spawn.y = 280; return LV; },
  monsters: [
    // the winds at x 2646 to 2692 and 3036 to 3080 lift the hero: nobody lies where he would have to stand in them to fight
    // 1 a swordsman alone   2 an archer alone   3 one of each   4 three swordsmen   5 a mixed group
    // at least 28 px between two heaps: each rise can be read
    ['sword', 2586, 280],
    ['bow', 2718, 280],
    ['sword', 2800, 280], ['bow', 2848, 280],
    ['sword', 2906, 280], ['sword', 2935, 280], ['sword', 2970, 280],
    ['sword', 3020, 280], ['bow', 3094, 280], ['bow', 3126, 280],
    // up on the bridges and ledges over the forest floor, and on to the falls
    ['bow', 2602, 176], ['sword', 2770, 166], ['sword', 2980, 168], ['bow', 3132, 168], ['sword', 3202, 171], ['sword', 3262, 174],
    // the great falls and the lake of the moon
    ['bow', 3350, 161], ['sword', 3562, 157], ['bow', 3742, 110], ['sword', 3980, 166], ['bow', 4070, 190], ['sword', 4140, 217], ['sword', 4214, 245], ['bow', 4420, 259], ['sword', 4612, 252], ['sword', 4640, 251], ['bow', 4664, 251],
    // back to the left: cavern, river stones, pool
    ['bow', 2290, 168], ['sword', 2268, 168], ['sword', 2160, 207], ['bow', 2070, 208], ['sword', 1880, 216], ['bow', 1752, 269], ['sword', 1724, 269], ['sword', 1600, 245], ['bow', 1630, 240],
    ['sword', 1180, 256], ['bow', 1206, 256], ['sword', 900, 243], ['sword', 590, 212], ['bow', 560, 212], ['sword', 400, 214], ['sword', 240, 238], ['bow', 300, 222]
  ]
};
if (typeof module !== 'undefined') module.exports = { MONSTER_TEST };
