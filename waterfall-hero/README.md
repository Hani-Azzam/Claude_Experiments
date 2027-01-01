# The Champion at the Moonlit River

Ready to play, in the top folder: `hero-moves-v1.html` (the river level with the hero), `skeleton-fight-v1.html` (the skeletons), `proving-ground-v1.html` (everything that reacts). Level one, everything together, not released yet: `level-one.html` (`node build.cjs level1`, see "Level one" below). Built from `src/game` with `node build.cjs`, `node build.cjs monsters` and `node build.cjs playground`; git ignores those working copies. To release a change, copy the working copy to the top folder as the next version and never overwrite an older one.

`work/` is not stored in git: films, test pictures and one-off helper scripts mentioned below lived there. The lasting tests are in `src/game`.

An overpowered hero with a sword in the "Down the Moonlit River" level. Open `index.html`: one file, no network, for a phone held upright or sideways and for a computer. `src/game/build.cjs` writes it; git ignores it.

Pictures of the hero: `looks/hero-final.png`, of the ground slam and the two hits: `looks/slam.png`. Film of both: `work/slam/final.mp4` (38 s, with sound). Film: `work/hero/hero-film.mp4` (26 s, with sound).

## Controls

| | Phone | Keys | Gamepad |
|---|---|---|---|
| Run | two buttons under the left thumb | arrows or A / D | stick or cross |
| Jump (hold = higher) | corner button, right thumb | Space, Up, W, Z | A |
| Ground slam: jump, then press jump again in the air | the same button twice | the same, or Down, S | A twice, or stick or cross down |
| Sword: tap again or hold for three strikes, the third is the strongest; in the air one cut all round | sword button | J, X | X, right shoulder |
| Blade throw | button above the other two | K, C | B, Y |
| Pause, sound | top right | P or Esc, M | Start |

The thrown blade flies level, point first, never spins, leaves one side of the picture, comes back from the other side and lands in his hand. It goes through rock and hits on both passes. While it is away he cannot strike. One round takes about 0.7 s.

The straw dummies and loose stones are stand-ins for trying the moves (`test-targets.js`).

## Files

| | |
|---|---|
| `SHARED-PLAN.md` | rules for all teams: how a hit works, who owns which file, the hero's numbers |
| `MONSTERS.md`, `REACTIVE-WORLD.md` | the other two teams |
| `src/hero_art/` | his drawing: `rig.py` tools, `hero.py` the man, `moves.py` every pose, `make.py` writes the sheet |
| `assets/hero.png`, `hero.json` | the finished sheet, 52 colours, and its table |
| `src/game/hero-sim.js` | rules: running, jumping, `MOVES`, `SPECIALS`, `POSES`. No drawing, no sound |
| `src/game/hero-view.js` | drawing in the game: pictures, cape, swooshes `SWOOSH`, flying blade, sparks, freeze |
| `src/game/audio.js` | all sounds |
| `src/game/sim.js`, `view.js`, `render.js`, `main.js` | level rules, camera and scenery, picture buffer, page and buttons |
| `src/layout.py`, `world.py`, ... | the level, as explained in `../moonlit-river/README.md` |

## The ground slam
He rises a little, hangs for a blink, and dives with the sword ahead. What can break gives way and he goes on to the next ground; higher up is stronger. All numbers: `SLAM` in `hero-sim.js`, for the eye `SLAMFX` in `slam-view.js`, sounds `slam...` and `plat...` in `audio.js`.

- A press of jump less than 0.16 s before the ground while he runs (`LATE`; 0.21 s while he hops along, `HOPPING`; 0.11 s for a single jump from standing, `STILL`) never becomes a slam. What comes too late for a slam is the next jump, as ever (from 0.14 s before the ground).
- A press of jump in the first 0.22 s after he walked off an edge (`EDGE`) was a jump pressed too late and does nothing, as ever. Down has none of these limits.
- While he dives (0.1 s) no skeleton or arrow hurts him. Skeletons within 28 px of the place where he lands are hit by the blow itself and break, farther ones get the wave (`HITS.CLOSE` in `monsters.js`).
- **River level:** ledges, boughs, decks, bridges, moon stones, lily pads and logs break and stand again after 8 s, later if he stands in them (`GONE` and `PLATS` in `sim.js`). What is behind them in the painting: `assets/breaks.png`, made by `python3 src/breaks.py` (15 s). Run it again after `world.py` or a change of a platform in `layout.py`.
- **Reactive world:** `slamOn` in `things.js` says what gives way, `hop` how loose things jump from the wave. Mushrooms throw him up. Rocks hold until they are broken. Carried things come down with him (`slammed` in `grab.js`). In level one every platform made of things grows back after 8 s, like those of the river level, and glints show the place until then; in the Proving Ground only the wood in the pool (`regrow.js`).
- Events: `slamup`, `slamtop`, `slamdive`, `slam` (the blow: `power`, `drop`, `surface`, `r` reach of the wave, `armed`), `slamsplash`, `platbreak`, `platgrow`, `platback`.

## Change a pose

Edit `moves.py`: each picture is `(milliseconds, pose)`. The words of a pose: `hip`, `ch` (chest), `hd` (head) moved by pixels; `tw` turn of the chest; `N`, `F` near and far hand seen from their shoulder; `nb`, `fb` which way the elbow points (1 or -1); `n`, `f` the feet (x, height, 0 flat, 1 toes, -1 heel); `sw` direction of the sword in degrees (0 forward, 90 up); `sl`, `nl`, `fl` what lies in front; `face`, `hair`. Then

    cd src/hero_art && python3 make.py poses     # 20 s: sheet, table and the lines of POSES in hero-sim.js
    cd ../game && node build.cjs

In the run the standing foot must go back exactly `PX['run']` pixels a picture, or the feet slide.

## Add a strike

1. `MOVES` in `hero-sim.js`: `wind`, `hit`, `chain`, `end` in seconds, `lunge`, `power`, `box` (what it covers, from his feet), `next`. Set `next` of another strike to its name so that it follows in the chain.
2. A pose with the same name in `moves.py`: pictures up to `wind`, then the ones inside `hit`, then the follow-through.
3. `SWOOSH`, `FREEZE` and `KICK` in `hero-view.js`. The swoosh should cover the same place as `box`. The game keeps the sword picture in step with the swoosh.
4. A sound in `audio.js` (look for `swing3`).

## Add a special

One entry in `SPECIALS` in `hero-sim.js`; `blade` is the example.

1. `input`: its button, a free bit (1 left, 2 right, 4 jump, 8 attack, 16 blade, 32 grab are taken). Add it to the keys and buttons in `main.js`.
2. `move`: the entry of `MOVES` he plays; `fire` is called at the end of its wind-up.
3. `reset`, `ready`, `step`, `boxes` (hit boxes of this moment), `moved` (he was put back at a lantern). Keep its state in one plain object in `S` and add that to `save` and `load` in `sim.js`. Nothing that depends on the width of the picture may move the hero.
4. Pose, drawing and sound as above.

`act()` in `hero-sim.js` still names `'throw'` when it fires a special: change that line with the next special that has its own button (the slam has none).

## Checks (in `src/game`)

    node moves.cjs              # sword and blade in every awkward case, 30 minutes of random play; 1 min
    node build.cjs && node test.cjs [folder]   # real browser, 12 window shapes, locked-down frame; 4 min
    node slam-river.cjs [spots.json]   # slam from every platform, random players, skeletons; 30 s
    node slam-film.cjs out.mp4  # film of the slam and the two-hit fights, and a strip of pictures; 1 min, after building all three pages
    node hops.cjs               # every jump over water; 1 min
    node plan.cjs               # new automatic run, after a change of movement or level
    cd .. && python3 checker.py [spots.json] # the level can be finished from everywhere, also from where he lands after a slam; 2 min

In `work/hero/last`: `cs.py` every drawn pose enlarged, `strip.cjs` pictures of the running game round the hero, `touch.cjs` the throw with real touches and keys, `film.cjs` the film, `final.py` the picture.

## The Proving Ground (`playground.html`)
A level to try out everything that reacts: twelve stations, no enemies, nothing to win, nothing that can trap him. Pictures: `looks/stations.png` (phone upright, then sideways). Film: `work/world/tour.mp4`.

**Play.** Left thumb runs. Right thumb: jump, sword, blade throw and the hand. A bright line goes round the thing the hand would take, and the hand button lights up. Tap it: he lifts the thing. Tap again: he throws it. Hold it until the ring closes: he sets it down. Sword while he carries: he smashes with it. The round arrow at the top (or R) rebuilds everything at once.

| | Phone | Keys | Gamepad |
|---|---|---|---|
| Run | two buttons, left thumb | arrows, A / D | stick, cross |
| Jump, hold = higher | corner button | Space, Up, W, Z | A |
| Sword; with full hands: smash | sword button | J, X | X, right shoulder |
| Blade throw | button above | K, C | B |
| Hand: tap lifts, tap throws, hold sets down | hand button | L, F | Y, left shoulder |
| Rebuild all, pause, sound | top right | R, P or Esc, M | Start pauses |

**The stations, from left to right.**
1. *Hands.* Pull small stones out of the ground, lift, throw and smash clay jars. The cliff behind him gives sparks and keeps a scar.
2. *Slabs.* Stand on the stone platforms; break them with the sword, a thrown blade, a thrown rock, a smash, or by coming down from high up; knock a post away and the slab slides off. Lift a slab, even the one he stands on, throw it, or set it down as a new platform; slabs can be stacked into stairs.
3. *Rocks.* Three sizes sit in the ground. Pull them out, throw them, bat them with the sword, roll them down the slope into the jars.
4. *Hanging wood.* Swing on it, cut one rope or both, tear it down, chop the frame itself: then everything comes down. The beam on top can be stood on.
5. *Pines.* Chop them down, or pull one out with its roots and use it as a club.
6. *Rope bridge.* It sags and sways, boards can be knocked out, ropes and posts can be cut, fire eats it.
7. *Pool and waterfall.* Throw things in, skim flat ones, ride a log (the two logs and the raft come back after 8 s, so that he can always cross), part the falling water with the sword or whatever he carries. It puts out fire and lanterns.
8. *Crystals.* They ring, crack, burst and set off their neighbours; a hard blow on the ground shakes the hanging ones down; break one off as a lamp.
9. *Fire.* Carry or throw the lantern: grass, logs, trees, ropes and the frame burn and fall. A flame lights a dead lantern again.
10. *Mushrooms.* They throw him and everything else into the air; they can be torn off too.
11. *Cracked wall and soft ground.* Both break open.
12. *All together.*

The scenery plays along everywhere: the mossy boulders behind him can be torn out or smashed, the carved stones broken, the young trees bend, lose needles, burn and fall after about three strongest blows, small mushrooms and pebbles scatter.

`playground.html#demo` plays itself: a tour through all stations (`levels/tour.js`). In the console `game.demo('fire')` shows one station: hand slab rock hang pine bridge water crystal leaf fire wall all.

| File in `src/game` | What |
|---|---|
| `levels/proving.js` | the level: ground, things, and the scenery of each station. `looks` borrows the colours of parts of the river level, `near` stands in front of the hero, `nearby` is the dark foreground, `trees` are the young trees that bend |
| `levels/tour.js` | the demonstration run, a list of steps in plain words (`go take throw lay smash combo blade ...`) |
| `bodies.js`, `things.js`, `grab.js` | rules: bodies, catalogue (`KINDS`), hands |
| `regrow.js` | rules: platforms made of things that grow back (`LV.regrow`); see `docs/level-one.md` |
| `things-view.js` | draws the things, water and light; what flies, shakes and flashes at each event; the line around the thing in reach; the picture hints |
| `things-fx.js` | dust, splinters, water drops, growing cracks, speed lines, the short stop at a blow and its limits (`FX`) |
| `things-sound.js` | all sounds of the world, one entry per event, with limits (`VOICES`) |

Build and check, in `src/game`:

    node build.cjs playground            # writes playground.html
    node world-test.cjs [quick]          # rules: every thing against every action, random players (1 min, quick 10 s)
    node tour-test.cjs                   # the tour in three window shapes (20 s)
    node world-page-test.cjs [folder]    # real browser: touch, keys, speed, closed frame (2 min)
    node tour-film.cjs out.mp4           # the tour as a film with sound (3 min)

**To change how something feels.** Every blow is one line in `onEvent` of `things-view.js`: `stop` (seconds the world holds), `hero.kick` (pixels the picture jumps, along the blow), `rumble`, and what flies (`dust burst spray puff splash`). Its sound is the entry with the same name in `things-sound.js`. A phone plays almost nothing below 200 Hz: give deep sounds something between 250 and 900 Hz as well. Throwing speed and the time for lifting are in `HANDS` in `grab.js`.

**To add a thing.** One entry in `KINDS` of `things.js` (size, material, strength, whether it can be lifted), its broken pieces in `PARTS`, a line in `MAKE`, then `T('name', x, y)` in the level. `back: 1` marks scenery behind him: the hand takes it only when nothing else is in reach.

## Level one (`level-one.html`)
The first real level: six places from the pool to the moon gate, 100 skeletons, everything from the Proving Ground, nine lanterns, 22 petals, five hidden places, a last stand in five waves that light the five moon stones, results. Map of the whole way: `looks/level-one-map.png`. Film: `work/level/level-one.mp4` (not in git). Controls as in the Proving Ground, without the rebuild button. Whatever carries him grows back 8 s after it was broken; toys stay broken. Design, rules, where what is in the code, and checks: `docs/level-one.md`. Scenery: `src/level_art/README.md`.

`level-one.html#demo` plays itself. In the console: `game.goto(5)` puts him at lantern 5 (0 to 8), `game.demo('stand')` shows one place.

**To change it.** All of the level is in the tables at the top of `levels/level-one.js`: ground, water, things, skeletons, lanterns, petals, scenery. Afterwards `node level-test.cjs feet way toys regrow`. Numbers of the last stand: `ONE_ARENA`. Who rises only when the others have fallen: `after` in `ONE_MONSTERS`. Who stands where and how things and skeletons meet: `AMONG` in `monsters.js`.
