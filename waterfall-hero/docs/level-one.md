# Level one: design and rules

Built: `node build.cjs level1` in `src/game` writes `level-one.html`. Layout and data: `levels/level-one.js`. Last stand: `stand.js`. Automatic player: `levels/champion.js` (`level-one.html#demo` plays itself). Without a browser: `level-game.cjs`. Checks: `level-test.cjs`, `level-page-test.cjs`. Film: `level-film.cjs`. Pictures: `looks/level-one-plan.png` (plan), `looks/level-one-play.png` (played).

## Beat chart
Tension 0 to 5. Numbers are x. Upright the player sees 147 px ahead of a running hero, sideways 268. A swordsman rises at 90 px (121 when he runs), an archer at 126 (145). So upright every heap is seen at least 26 px (sword) or just (archer) before it moves, and its toy always lies before it.

| x | Ground | Beat | Tension | Toy (x) | Who |
|---|---|---|---|---|---|
| 0-330 | rock 231, pool 239, bank 236 | the picture everybody knows; petal in the falling water; small stones and jars beside the lantern 146 | 0 | stones 176, 206, jars 232-262 | |
| 330-470 | 236 | **1** one sleeper | 1 | stone in the ground 344 | sword 440 |
| 566-816 | up to 204 | **2** two in one line, then two more out of the earth on both sides of him; altar with jars behind them; boughs of the leaning tree above (176, 148) for a jump down on them | 2 | stones 592, 618 | sword 690 720 |
| 816-864 | 204, hollow 252 | rest. Soft earth: first place where only a slam or a hard blow opens something (hidden place 1, two petals) | 0 | soft 840 | |
| 882-1104 | 240, water 258 | **3** fisherman's bridge, his lamp at its head; lantern 906 | 3 | lamp 968, both posts, the boards themselves | sword 1026 1066 on the bridge |
| 1104-1220 | 240 | when the bridge is empty three rise on the other bank, among cut wood; boughs to a petal | 1 | logs 1150, stone 1196 | |
| 1220-1392 | 262 to 244 | **4** watchman on a slab at the edge of deep water | 2 | logs, stone, legs of the slab | bow 1356 on the slab; then sword 1378 1334 |
| 1392-1700 | stones 250 (62 wide), 244, 250 in deep water | **5** two on the long stone: a blow sends them into the river | 3 | stone 1450 on the first rock | sword 1530 1562, bow 1640 on the next stone; then sword 1572 1520 |
| 1700-1832 | 244 | he walks through the great curtain; lantern 1716 | 0, a reveal | | |
| 1832-2110 | 250, roof 150 | one crystal over two jars shows the trick, then **6** three sleepers under three crystals | 3 | crystals 1984 2018 2052 | sword 1984 2016 2048; then sword 2072 1950 |
| 2110-2396 | down to 282 | lantern 2086, view down on **7**, sleepers between ripe crystals | 4 | chain 2174-2268, one blow sets off all | sword 2192 2224, bow 2284; then sword 2276 2180 |
| 2396-2690 | 250, top 144 | **8** cracked wall: straight on through three who wait behind it, or over the top to an archer. Both ways meet at 2630. Hidden place 2 | 4 | stones 2408 and 2476 | sword 2504 2534 2564; then bow 2636, sword 2512; above sword 2556, bow 2596 |
| 2690-2860 | 250 | rest at the edge of the wood; lantern 2660; soft earth over a second hollow (hidden place, two petals) | 1 | soft 2736, log, pine 2812 | |
| 2860-3240 | 266 | **9** one tower, **10** two towers with a bridge between them, high road along beams and boughs, low road on the ground | 4, 5 | pine, posts, hanging lamp 3060, slam through beam and floor | bow 2904 floor, sword 2968; then sword 2950 2880; sword 3060 beam, bow 3190 beam, bow 3190 floor, sword 3112 3142; then sword 3096 3160, bow 3222 |
| 3240-3426 | 266 | the glade: mushroom up to the nest (hidden place 4, two petals); lantern 3258 | 0 | | |
| 3426-3580 | 234 | **11** three behind three pines | 3 | pines 3442-3474 fall on them | sword 3498 3528 3558; then bow 3564, sword 3516 3450 |
| 3580-3900 | up to 202 | **12** tower of slabs in the falling water; lantern 3686; hidden place 5 on top | 5 | huge stone 3724, stone 3690, the lowest legs | sword 3748, bow 3782 3862, sword 3822 on top; then two come down the slope, sword 3930 3962 |
| 3900-4062 | up to 170 | rest on the crest, the wide view, two boulders | 1 | | |
| 4062-4310 | down to 234 | **13** roll them down | 4 | boulders 4012 4047 | sword 4176 4206 4236, bow 4266; then sword 4236 4184, bow 4280 |
| 4310-4524 | pillars 226, 218 | he jumps through three falls while **14** shoots from the other side; lantern 4292 | 3 | stone 4472 | bow 4554 slab, sword 4606; then sword 4622 4568 |
| 4640-5010 | 248 | lantern 4664, then the last stand in the ring of five stones, five waves; each one won lights a moon | 5 | everything, and it comes back | 3, 5, 6, 6, 10 |
| 5010-5280 | water, 244, steps 220 | the gate opens, he walks up through the moonlight | 0 | | |

Each zone adds one idea: throw; what carries them can break; what hangs can fall; height and fire; weight and slopes; all of it.

Is it seen in time? Upright, running: first sight of a heap minus the moment it wakes = 147 - 121 = 26 px = 0.24 s for a swordsman, 147 - 145 = 2 px for an archer, and the rise itself takes 1.25 s in full view. Sideways 147 and 123 px. Walking up slowly gives 57 and 21 px upright. The toy is always passed or seen before the heap. Boulders (13): from the edge of the crest, x 4062, the first two heaps are seen upright, all four sideways. The last two come into the picture when they walk up.

## Ways on
High and low roads: 2366-2624 (over the wall), 2868-3226 (beams), 566-616 and 1100-1200 (boughs). Every gap of the way on is rock to rock, at most 42 px (he jumps 62). Nothing that can be broken is needed: see Checks. All 22 petals stay within reach of rock and boughs after everything is broken.

## The data
- `ONE_GROUND` ground from left to right, `ONE_SHAPES` drawn pieces that are ground themselves, `ONE_ROOF`, `ONE_BLOCKS`, `ONE_LEDGES` (one-way), `ONE_WATER`, `ONE_FALLS` (with picture), `ONE_THINGS` and `ONE_ARENA.supply` in the form of `LV.things`, `ONE_LANTERNS`, `ONE_PETALS`, `ONE_SECRETS` (with y0, y1 and what opens them), `ONE_ZONES`, `ONE_SOUND`, `ONE_CAMERA`, `ONE_SCENERY` (pictures of `assets/level1`).
- `ONE_MONSTERS`: `n` fight, `kind`, `x`, `y`, `on`: ground, slab, raft, beam or bridge. `in: 'wall'`: behind the cracked wall. `after: 9`: second half, rises when the last one of fight 9 has fallen; `g: 'below'`: a name for a part of a fight, so that `after: 'below'` waits for that part only (nobody has to climb for those above).
- New options of things: `crystals {ripe: 1}` already cracked, bursts at the first ring of a neighbour; `spike {loose: 1}` comes down at a shaking of 0.12 instead of 0.3, and when blade, air cut or a thrown thing meets it.
- `makeLevelOne(LEVEL, art)` gives `{ LV, GRID, monsters, arena }`. `art` = sprites of things.json and level1.json together: standing lines come from the pictures. Without level1 the level still works with the pieces of the kit.

## The last stand (`ONE_ARENA`, built in `stand.js`)
1. It begins when he passes `start`. He is never locked in.
2. Each wave rises one after the other (`gap`), at a place from `spots`, never closer than `apart`, as a rule not farther than `near` so that it is inside an upright picture. `ahead` and `behind` are seen from the way he faces. `high` = on the slabs while they stand, otherwise on the ground.
3. `most`: never more than this many up at a time: 4, 5, 5, 6, 7.
3b. Each wave won (`won`) lights the moon carved into one of the five standing stones (`stones`): new moon, crescents, half, and last the full moon, with a beam of light and a run of bells that climbs one step higher every time. That is also how he sees how many are still to come. After the fifth all of them shine for `shine` seconds, then the gate opens.
4. Before every wave, whatever is missing from `supply` comes back, only where he is not within 70 px and nothing lies in the way. Wanted for the eye: a little mist and a soft light, event `supply`.
5. If he goes down he is back at lantern 8, in the same wave; who has fallen in this wave stays fallen, the others rise again when he returns.
6. When the last one has fallen: event `gateopen`, `S.gate = 1`, the gate opens before his eyes, and the level ends when he stands before it on the steps.

## How it is built into the code
Everything hangs on `LV.one`; the other three pages do not run any of it. In the code the places are marked `[one]`.

| What | Where |
|---|---|
| Skeletons among things: what carries them, falling, sinking, fire, edges, climbing, shield | `monsters.js`: `AMONG`, `carried`, `sinks`, `flames`, `over`, `down`, `shielded`. `things.js`: `floor`, `stops`, `bear`, `burns`, `arrowHit` |
| Falls: from about 35 px up the fall breaks him, whatever he has left (MONSTERS.md), lower he keeps his feet. Deep water takes him at once | `AMONG.BREAKS` |
| Second halves of the fights: after 0.7 s of quiet they push up out of the earth one by one, 38 to 250 px from him, never more than four up around him; the place moves up to 140 px when he, a log or a wall is in the way. Who runs on is not held up | `WAITS`, `callUp`, `spot` in `monsters.js`; event `ambush` |
| A strong blow (third strike, smash, thrown thing, slam wave) pushes 2.2 times as far and over an edge | `AMONG.PUSH`, `STRONG` |
| Weight: medium rock and heavier, a falling crystal, a bursting crystal beside him: two hits. Small stone: one. A shower of rubble: one in 0.7 s | `blows`, `AMONG.RUBBLE` |
| Arrows: pine, log and boards hold them, stone breaks them, clay breaks; frames and scenery behind him let them pass. What he carries (9 px and more) is held out against them | `arrowHit`; `guard` in `grab.js` |
| An archer whose arrows meet something else twice comes closer; the last one of a wave always comes; swordsmen of the last stand jump down from slabs and climb over a huge rock | `poor`, `hunt` |
| Who waits behind the cracked wall does not wake before it is open | `between` |
| 0 health: back at the lantern, everything from there to the next lantern stands again, everybody who still stood is a heap at home (or on the next firm ground). Deep water: back close by, no healing, also when he stands on something that has sunk more than 12 px | `goCheckpoint` in `sim.js`, `again` in `things.js`, `lieDown` in `monsters.js` |
| A lantern heals when he lights it, comes back to it, or stands at it with nobody up within 220 px | `warm` in `monsters.js` |
| Boughs and ledges break under a slam and grow back after 8 s, like in the river level ("if there is a platform, it breaks"). The way on never needs them | `LV.oneway` in `level-one.js` |
| Darkness of the cavern: every colour once more in half and in deep dark, laid over the finished picture where no light falls; eyes, flames, petals and glints shine | `LV.dark`, `ONE_GLOWS`; `shade` in `render.js`, `lamps` in `view.js`, `eyes` in `monsters-view.js` |
| Camera: hints `up`, `ahead`, `middle`; it looks at the gate while it opens (3.3 s, he stands still) | `ONE_CAMERA`; `WATCH` in `sim.js` |
| Moon: sideways a little higher, and it fades when rock or a mountain leaves only a sliver of it | `moonFade`, `clearMoon` in `view.js` |
| Sign for the slam over the soft ground, for the hand at the first stone. The signs of the hand are shown for 6 to 9 s in all and never in a fight | `LV.signs`; `slam-view.js`, `things-view.js` |
| Music: own sound in the cavern; the drive of a fight is laid over the song on its own beat and grows with the number of skeletons and the waves | `heard` in `view.js`; `beat` in `audio.js` |
| Results: time, skeletons, things smashed, petals, hidden places | `S.bones`, `S.smashed` |
| Speed: what the world in front hides is not painted behind it; empty air costs nothing | `pieces`, `behind` in `render.js`. Who changes a layer calls `R.changed` |

Options of things: `crystals {ripe: 1}` already cracked; `spike {loose: 1}` falls at a light shaking; `rock {tough: 3.6}` the boulders on the crest survive the way down.

## Checks (in `src/game`)
    node level-test.cjs [way feet sword toys world slam back champ crash stand play]   # rules, all together 9 min
    node level-page-test.cjs [folder]                                                # real browser, six window shapes, 4 min
    node level-film.cjs out.mp4                                                      # the automatic player with sound, 3 min

- **way**: everything broken, also boughs and ledges: 1416 places, from each of them there is a way to the gate. With boughs: 1666, and all 22 petals within a jump.
- **sword**: all 14 fights with their second halves won with sword and jump alone, never down. **toys**: 17 toys, each breaks at least what it promises.
- **back**: down at 25 places with everything around smashed: back at the lantern, beaten ones stay beaten, things stand again, no heap in the air; saved and loaded: the same to the last digit.
- **crash**: 24 players of 50 s who smash, lift and throw at random, then a plain runner arrives every time.

## How long it takes (measured with programs, never with a person)
| Who | Time | Skeletons | Hit |
|---|---|---|---|
| program without reaction time, sword only | 106 s | 95 to 97 | 0 to 1 time |
| automatic player with all toys (`#demo`) | 126 to 132 s | 96 to 97 | 2 to 3 times |
| real touches, sees 0.3 s late, runs on and presses anything | 101 s | 81 | 0 |
| real touches or keys, 0.24 s late, sword or toys | 141 to 177 s | 95 to 97 | 0 to 2 times |
| the same, stands still for 6 s in every fight | 257 to 274 s | 96 to 98 | 37 to 47 times, never down |

A new player stops, looks, tries things and misses jumps: 4 to 5 minutes is an estimate, not a measurement. Who already plays well is through in two and a half.

## Speed
Processor slowed 4 times, everything within 200 px thrown about, this machine otherwise quiet: 10 to 15 ms of work a picture, 14 to 18 in the last wave with six or seven up, single pictures up to 70. The same test on the same code gave up to 23 (last wave 29) when the machine itself was slow. 60 pictures a second need less than 16.7. What was done for it: things asleep far from everything that moves are skipped (`bodies.js`), loose bones are moved 60 times a second, at most 54 broken pieces (`PIECES_ONE`), small noises get rarer when a picture takes more than 10 ms (`SMALL` in `main.js`).

## Known to be weak
- Who keeps striking is hardly ever in danger, as on the monster page. Whether the last stand is hard enough, only a person can say.
- The two on the wall (2556, 2596) are passed by everyone who takes the low road, and second halves do not come for who runs past: 100 of 100 needs a look round.
- Arrows pass through other skeletons. An arrow in a thing that turns keeps its place, not its angle.
- Skeletons walk through posts, frames and standing jars like the hero does; only walls and huge rocks stop them.
