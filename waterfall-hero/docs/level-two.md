# Level two: borders between the teams

What is wanted: `LEVEL-TWO.md` (law). Rules and numbers: `work/level2/round2/chase/plan.md`. This file: how the parts fit together. It belongs to the join team.

    cd src/game
    node build.cjs level2 [out.html]     level-two.html    node build.cjs people [out.html]    people.html, test page for the foes
    SKIP=city,ship node build.cjs level2 out.html          stand-ins for these, although their files are there
    node level-two-test.cjs [folder]     the joints, both pages by touch and keys, under a minute

**Build into your own folder** (`work/level2/build/<team>/x.html`): three teams build at the same time. Only join builds the two pages in the root. Both are git-ignored.
A missing file is no error: a grey stand-in (`standins.js`, `standins-view.js`) does its part. So put your file in, build, look.

## Level one stays the same to the last byte
Level two hangs on `LV.two`. In the shared files everything for it stands between `/*[two]*/ new /*[/two]*/` or `/*[two]*/ new /*[else]*/ old /*[/two]*/` (the second form only in `main.js`). `build-two.cjs` cuts the new part out for the four older pages. `LV.one` is on here too: it means "a real level of things" (lamps heal, the lamp is where he comes back, platforms return).
The node tools of level one read these files with the marks in them, so the first form must be good code as it stands and never split a name.
After every change in a shared file: build all four older pages and compare with `work/level2/build/join/before.sha256`.
Need a change in a shared file? Write it into `work/level2/build/requests-<team>.md` and use a stand-in until it is there.

## Files
| Team | Code in `src/game` | Pictures in `assets` |
|---|---|---|
| People | `people.js` `people-view.js` `people-sound.js` `people-test.cjs` `levels/people-test.js` | `people.png` + `.json`, `thief.png` + `.json` (thief, cloth of his cap, purse, shopkeeper) |
| City | `city.js` `city-view.js` `city-sound.js` `city-test.cjs` | `city.png` + `.json`, layers `city-*.png`, `palette-two.json` |
| Chase and ship | `levels/level-two.js` `thief.js` `thief-view.js` `ship.js` `ship-view.js` `ship-sound.js` `levels/two-player.js` `chase-test.cjs` `players.cjs` | `ship.png` + `.json`, layers `ship-*.png` |
| Join | `platform.js` `two.js` `two-view.js` `two-sound.js` `standins*.js` `build-two.cjs` `level-two-game.cjs` `level-two-test.cjs` and all files of level one | |

`levels/level-two.js`, `levels/people-test.js` and `assets/palette-two.json` have a first filling from join; from now on they belong to the team named here. All other files of a team do not exist yet.
All code becomes **one** closure: every name at the top of a file is seen by all. Only the functions named below and constants with the name of your part (`CITY_...`, `THIEF_...`) at the top. In the last line `if (typeof module !== 'undefined') module.exports = ...` (the build cuts it out). No comment or text may contain a closing script tag.

## Rules: what each team gives
`addTwo(sim, PLAY)` in `two.js` calls, in this order: `addCity(sim, PLAY)`, `addPeople(sim, PLAY)`, `addThief(sim, PLAY)`, `addShip(sim, PLAY)`; the results are `sim.city`, `sim.people`, `sim.thief`, `sim.ship`. The people page calls only `addPeople`. After that come `addRegrow` and `sim.reset()`, so everything starts in `reset()`.
`PLAY` = what the level file gives: `{ LV, GRID, groundAt(x), line(x), data, people: [...], city: [...], test }`. `data` is the plain table `TWO` (places, only there). `line(x)` = height of the ground also over a gap, `groundAt(x)` = 320 over a gap.

**Everything that lives is a target:** `sim.addTarget({ kind, material, state, reset(), step(dt), box(), hit(h) })`
- `state` is plain data (numbers, strings, lists). Save and load copy it, so nothing that matters may live outside. All targets are made at the start; who comes later waits with mode `away`.
- `box()` gives `{x0, x1, y0, y1}` or null (cannot be hit). `hit(h)` gives true if it counts. `h`: `id, move` (swing1 swing2 swing3 air blade slam slamwave bash thrown ...), `dir, power, from, x0..y1`. One blow reaches a target once.
- Steps run in the order in which targets were added: city, people, thief, ship. `sim.S.events` holds the events of this step, so whoever comes later sees what the earlier ones reported in the same step.
- Time is `dt` = 1/120. No clock, no `Math.random`: own dice with the seed in `state`. Nothing may read the camera, the width of the picture or `view`.

Any of the four results may also have:
| Function | For |
|---|---|
| `input(buttons)` -> buttons | hold the hero (opening, shoved, dazed): give back 0. 1 left, 2 right, 4 jump, 8 attack, 16 special, 32 grab, 64 down |
| `ending()` -> buttons | what the hero does by himself once the level is won. The first team that gives something wins |
| `wish()` -> `{ at, keep, look, k }` | camera. `at`: his place in the picture, 0 to 1 (.5 in fights); `keep`: this x must be in the picture too (the pirate with the barrel); `look`, `k`: middle of the picture goes to x, wholly at k = 1 (opening) |
| `rows()` -> `[[label, value], ...]` | lines of the results |
| `drive()` -> 0 to 1 | how hot it is, for the music |

`sim.two` (join): `finish('early' or 'ship')` the level is won: mode `end`, `S.end`, event `levelend`, results after `LV.ends` (5) seconds. `wall(id, [x0, y0, x1, y1])` a wall stands, `wall(id, null)` it is gone; gives false while the hero stands in it, then ask again; knows save, load and RESET. `walls()` all that stand. `put(x, y)` for tests.

### sim.people
`{ all, group(g), come(person, x, y), busy(x, r) }`. An entry of `PLAY.people`: `{ kind, x, y, g, away }`; `kind`: `beggar` (false one with the dagger), `poor` (real beggar), `potman`, `pirate`; `g`: name of a group (a wave, a gate); `away: 1`: not there until `come`.
A person is a target with `kind`, `g`, `onOut` (set by chase: `onOut(person, h)` when he is beaten) and `state { mode, x, y, face, hp, post, t }`. Also there: `come(p, x, y, { sit | hop | door })`, `roll(pirate, dir)`, `keep()` (x of a pirate who is awake near, for the camera), `shots()` (what flies, rolls, burns), `state.lo hi wake out plop`. Modes everybody may rely on: `away`, `sit`, `rise`, `down`, `gone`; all others mean awake and fighting. `state.post`: where he stands until he wakes; chase may change it, also `state.lo`, `state.hi` (he never leaves this stretch).
Hits on the hero only through `sim.hurtHero({ power, dir, from, x, y })` -> true if it hurt. `sim.health.state.hp`. To walk on ground, steps and things: `sim.monsters.go(state, dx)` -> false at an edge or wall (`state` needs `x, y, dy, on: -1`); `sim.monsters.ground(x, y0, y1)`.
### sim.city
`{ toys, gates, trick(kind, x), shut(i), open(i) }`. `toys`: what can fall or trip, `{ kind, x, x0, x1, state }`; `gates`: `{ x, shut, hp }`, blows and cracks are the city's. `trick`: the thief pulls something over there, true if it was there. Each gives true if it happened.
Things that roll, fly, break and can be carried: teach the world a kind, as in `things.js`: `KINDS.melon = {...}; sim.world.MAKE.melon = (x, y, o) => sim.world.spawn('melon', x, y, { stands: 1 })`, then a place `['melon', x, y, {}]` in `TWO.city` (chase team) or `PLAY.city.push(...)`. They join `LV.things` and make save, RESET and lifting work by themselves. Size and picture: `sprites` of `city.json` (`r` or `col` as in `things.json`).
One-way platforms are `LV.oneway` (from `TWO.platforms`); broken by a slam, back after 8 s: `S.gone[i]` > 0 = away. City and ship draw them, and their pieces at `platbreak`. Other things that carry and come back: `LV.regrow`.
### sim.thief, sim.ship
`sim.thief.state { mode, x, y, face, v, caught }`. `sim.ship.state { wave, at }`. Everything else is up to the chase team. `sim.thief.again = 1`: the next start begins with the chase, without the theft (set when the results are shown). Programmed player: `makeRunner(sim, { skill: 'beginner' | 'average' | 'good' | 'expert', seed })`. How often he is caught early: `TRIP2` in `CHASE`, thief.js.

## Events: `sim.ev(type, { x, y, ... })`
| From | Events |
|---|---|
| Chase | `caught {n}` `shoved {dir}` `mock` `steal` `keepershout` `heroup` `chase` `run` `thiefrun` `thieflaugh` `thieftrip {how, long}` `thiefpant` `thiefland` `dodge` `stumble {what}` `hide` `found` `leap` `whistle` `trick {kind}` `jarthrow` `jarhit` `tangle` `flybreak` `pilebreak` `coin {n}` |
| Ship | `shipaway` `wave {n}` `waveover {n}` `heaptip` `heapshut` `heapcrack` `heapfall {i, burst}` `doorthump` `doorburst` `door` `netcut` `netfall` `sailloose` `sweep` `sailback` `overboard {x}` (a thing falls into the sea) `lastone` `unstuck` |
| People | `personrise {kind}` `personhurt {kind, hp, dir}` `persondown {kind, dir}` `potup` `pot` `potfire` `clapwarn` `clap` `barrelup` `barrel` `barrelback` `barrelburst` |
| City | `toy {kind, x0, x1, strong}` something fell or trips (chase looks whether he is there) `gateshut {i}` `gateopen {i}` `gatecrack {i, hp}` `citybreak {kind, material}` `crash` `topple` `chips` `rip` `clothfall` `washfall` `pour {k}` `oilfire` `dyesplash {c, v}` `flock` `spring` `gatedown` `tight` `carpet` `sparks` `bark` `cluck` |
| Join | `levelend {how}` `results` |
| Was there before | `herohurt` `herodown` `heroback` (at the lamp again) `respawn` (out of the water) `lantern` `checkpoint` `heal` `platbreak` `platgrow` `platback` `smash` `hit` `jump` `land` `slam` |

New names are free, as long as no other team, `things.js`, `grab.js`, `hero-view.js` or `audio.js` has them (`hurl`, `bonk` and `thump` belong to the hero: that is why the thief has `jarthrow`, `jarhit` and the ship `doorthump`). With `x` a sound comes from its side and gets softer outside the picture.
`gateopen` also shakes the picture and plays the great bells of level one: say so if your gate should not, or set `on.gateopen` in `citySounds`.

## Picture: what each team gives
`makeCityView`, `makeShipView`, `makePeopleView`, `makeThiefView`, all `(sim, R, SPR, V, fx, A)` -> an object with any of these. `two-view.js` calls them in this order, and for each of them city, ship, people, thief:

`sky` `far` `back` | things of the kit | `behind` | **hero** | `front` | `near` (may cover him for a moment; then he thins it out) | `below(camx, camy, y0, y1)` rows under the world on tall screens | `over` signs, never covered
- all get `(camx, camy)`; screen x = x - camx. Houses, ground, platforms, lamps, hull: `back`. People, thief: `behind`. Pots, barrels, clap: `front`. Columns close to the eye, rail of the ship: `near`. `sky` must fill every pixel.
- also `onEvent(e)`, `tick()` (120 a second), `reset()`, `ambience()` -> more keys for the sound, `shades(pal, t)` change colours of the moment.
- `R`: `put(name, x, y, frame, flip, { fade, cut, col })`, `layer(L, camx, camy)`, `behind(...)`, `rect`, `dot`, `text`, `light`, `fb`, `vw`, `vh` (see `render.js`). `V`: `camx, camy, t, parts, stop` (seconds the world holds its breath). `fx`: `px, anim, rr, emit, hero, slam, things, say`. Lamps: `LV.lanterns[i]`, `S.lit[i]`.
- **The sea:** nothing of it left of x 6488 (`TWO.sea`).

### Pictures
`<name>.png`: 8-bit, one number per pixel, **255 = clear**, numbers 0 to n of its own table. `<name>.json`: `{ "colours": [[r, g, b], ...], "sprites": { "thief_b_run": { "ax": 12, "ay": 38, "ms": 60, "loop": 1, "frames": [[x, y, w, h], ...] } } }`; a frame may have its own anchor: `[x, y, w, h, ax, ay]`. Anchor = the pixel on the person's place, feet on the ground line. More keys are free, all of it is in `A.two.sheets.<name>`. Names of sprites must differ over all teams, the build checks it.
`city-*.png`, `ship-*.png`: whole layers, no json: `A.layers['city-street']`, as large as you need (the street is 7670 x 320). The page carries them, so keep an eye on the size the build prints.

### Colours
| In the picture | Whose | Table |
|---|---|---|
| 0-255 | letters, dust, sparks, water drops, kit of `things.js` | `palette.json`; `kit` in `palette-two.json` gives single numbers another look by day |
| 256-319 | hero | `hero.json`, never touched |
| 320-379 | foes, at most 60 | `people.json` |
| 380-383 | the heart | |
| 384-511 | thief, cloth, purse, shopkeeper, at most 128 | `thief.json` |
| 512-766 | city, at most 255 | `palette-two.json` `colours` |
| 768-1022 | ship, sea, at most 255 | `ship.json` |

This is wider than in the plan: the city does not have to share its 256 numbers with the kit and the ship. In your png you always count from 0; the page adds the rest. In code: `512 + A.two.palette.names.TER[0] + 5`.
`palette-two.json`: `names` first number and length of each ramp, `accents` the strong colours by name, `kit`, `colours`. **One table, swapped as a whole;** no colour anywhere in code. To try one in the running page: `game.view.two.colours('city', [[r, g, b], ...])`, same for `people`, `thief`, `ship`. The thief's new cap only needs a new `thief.png` and `.json` with the same names; movement of the cloth belongs into the json too.

## Sound
`citySounds(Z)`, `peopleSounds(Z)`, `shipSounds(Z)`, called once by `two-sound.js`: `Z.on.clap = (t, e) => ...` with the instruments of `audio.js` (`osc hiss whoosh sink steel kal bell felt pan drum bits steps chordAt`, outputs `sfx blow amb music`). May give back `{ setAmb(a, t) }` for what always sounds; `a.x` middle of the picture, `a.zone`, `a.drive`, and what your painter added in `ambience()`. Thief and shopkeeper: people team. First plain sounds for `caught shoved personhurt persondown personrise levelend` are there.

## The machine
Only `platform.js` knows it: `save load startSound touch sharp safeEdges fullScreen onSleep onShape pads options`. Start options are an object, never an address: `window.gameStart = { at: 6500, mute: true, demo: true }` before the page runs. Nobody uses storage of his own.

## Look at it
In the page, or in Playwright (`NODE_PATH=/opt/node22/lib/node_modules`):

    await page.addInitScript(() => { window.gameStart = { at: 6500, mute: true }; });
    game.at(6500) or game.at([3200, 120])    stands there at once          game.demo()    plays itself
    game.step(120, 2)    stops the clock and plays 120 steps with "right"  game.free()    clock again
    game.sim, game.view, game.state(), game.view.two

Without a browser, much faster:

    const G = require('./level-two-game.cjs');
    const g = G.rules('level2');  g.sim.two.put(2600); for (let i = 0; i < 600; i++) g.sim.step(2);      // only rules; 'people' for the other page
    const p = G.load('people', 195, 320, 332); p.put(600); p.step(60, 2); p.png('/tmp/x.png', 2);         // with pictures: 195 x 320 upright, 420 x 192 sideways

## Known
- The flying blade turns round near the edge of the picture, as in level one, so how far it flies depends on the width of the screen. The plan's `SPARE` rule (thief) is the answer to that.
- people.html carries five city layers as its background (build-two.cjs), no other part of the city.
- The sail is painted in four parts into a second cloth and shown when it is whole (ship-view.js, `cloth`); rows of different moments tear it into a comb.
- The title "The Thief of the Greek City" is a working title. Music is still the night song.
- `R.light` and the glow of flames do not brighten colours of city and ship (numbers over 255): paint your own light.
- Lamps of the roofs stand on the ground of the alley (3760); `TWO.lamps` takes `[x, y]` as well.
