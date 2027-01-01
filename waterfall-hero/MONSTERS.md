# Monsters

Read SHARED-PLAN.md first. Monsters register with `sim.addTarget` and follow the same hit contract.

**The user's words:**
- "skeleton warrior with a sword (no clothes or armor). He start as a small pile of bones and player approaches, he rises from the bones."
- "another skeleton warrior but with bow and arrow. Shoots fairly slow."
- About the whole game: "You play as an OP hero, like Hercules, fight monsters to get to the end of levels."

**Decided by the user after playing:** "Keep the 10 health, the fights are perfect, but make the skeletons 2 hit to kill."
- Two hits to kill, each swing and each of the blade's two passes counts as one hit. This replaces every "one swing breaks him" below. Speed, timing, numbers and placement of the fights stay as they are.
- First hit: he is clearly damaged and staggers, but stays up and comes on. Second hit: he falls apart as before.
- A heap that is hit is jolted awake and rises with one hit already taken; it is not gone before it has risen.
- Only the ground slam on top of him or right beside him (28 px: a skeleton under the hero always steps aside) and a big thrown thing (medium rock or heavier) count as two hits. The slam's wave counts as one.
- A skeleton whose platform is broken falls with it. From higher than about 35 px the fall breaks him, whatever he has left.
- Where older text below speaks of one blow that breaks him, this section is right. How it was built: "As built (two hits)".

## Skeleton warrior (sword)
- **Pile:** a small heap of bones with the skull on top and the sword stuck in or lying across it. It looks like scenery, with one quiet hint of life now and then.
- **Rises** when the hero comes near (about 90 px; also when something lands next to it): bones rattle, slide together and build him up from the feet, the skull goes on last, he picks up the sword. About one second, and every step can be read. Hitting him while he rises is allowed: the first hit knocks bones off him and he goes on rising, the second scatters him.
- Bare bones only: no clothes, armour, helmet, shield, cape or belt. An old plain sword.
- Walks at the hero with a loose, clacking gait, about half the hero's speed. Attack: a clear wind-up of about 0.45 s, one swing, then a pause. Turns slowly. Does not walk off edges or into deep water.

## Skeleton archer
- Same bones, same pile and rise, with a bow and a few loose arrows in the heap. No quiver strap or clothing.
- Keeps some distance, steps back slowly when crowded, shoots fairly slowly: about one arrow every 2.8 s, with a long visible draw (about 0.9 s) and a creak. The arrow flies in a flat arc, slow enough to jump over or cut down.
- Arrows stick in ground, wood and dummies, break on stone and can be cut or knocked back by sword and blade.

## The hero is overpowered
- Two ordinary hits break a skeleton apart; finisher, blade and thrown things send the bones flying far, in the direction of the hit, and can take several at once. Skull, ribs, arms, legs and weapon fly as separate pieces, bounce, roll and come to rest.
- Skeletons never hold him in place. Being hit makes him flinch and pushes him a little.
- `sim.hurtHero({ power, dir, from })` is the only way a monster touches the hero. For now he has 10 health, a sword costs 1, an arrow 1, with 0.8 s of safety after a hit; at 0 he drops to one knee and is back at his last lantern with full health. All of it sits in one table and can be switched off: the user has not decided yet.

## Contract
- Files: `src/game/monsters.js` (rules, no drawing, deterministic), `src/game/monsters-view.js`, `src/game/levels/monster-test.js` (who stands where), `src/monsters_art/`, `assets/monsters.png`, `assets/monsters.json`.
- Colours: the picture buffer is 16-bit (made by the hero team). World 0 to 255, hero 256 to 319, monsters 320 to 383.
- A shared base for all monsters (asleep, waking, walking, attacking, hurt, broken) so that later ones need only their own numbers, attacks and art.
- Things thrown by the hero arrive as hits with `from: 'thrown'`. Loose bones may later become bodies of the reactive world: keep their data simple (x, y, vx, vy, angle step, kind).
- Skeletons at most 30 to 32 px tall, collision body 12 x 27, like the hero.

## Test page
`node build.cjs monsters` makes `monsters.html`: the river level starting on the long flat forest floor, where one swordsman, then one archer, then both, then groups wait, with more along the whole level. A RESET button and key R bring everything back.

## As built (rules)
- All numbers sit in the tables at the top of `src/game/monsters.js`: `HEALTH` (`on: false` switches it off), `MONSTERS` (one line per kind), `ARROW`, `BONES`, `FLY` and `FAN` (how bones fly for each move), `COMBO`.
- A new monster is one line in `MONSTERS` plus art; a new way to attack is one branch beside `cut` and `shot`.
- Rise 1.25 s. Sword: wind-up 0.45 s, hurts from 0.045 s into the cut (`lands`, when the blade is down in front of him), reach 30 px. Bow: 0.9 s of drawing, holds still for the last 0.12 s (event `aim`), an arrow every 2.7 to 2.9 s.
- **Waking:** swordsman 90 px, archer 126 px; a running hero is heard from 121 and 145 px, so the rise happens in front of him and not behind his back. In a group one rises after the other, at least 0.2 s apart. Lay heaps at least 28 px apart.
- **Room:** no skeleton stays inside the hero (`room`): he steps back first, and strikes from 15 px on or when he has no way back. An archer whose hero ran past him lowers the bow and turns.
- When the hero comes back at a lantern, everyone farther than 260 px is a heap again. Broken ones stay broken until RESET.
- Events for eye and ear: `wake`, `bone` (n 0 to 6), `jaw`, `rattle`, `monstep`, `monwind`, `monswing`, `draw`, `aim`, `loose` and `arrowhit` (id = number of the arrow), `break` (n = how many fell within 0.6 s), `bonehit`, `bonewater`, `herohurt`, `herodown`, `heroback`.

## As built (two hits)
- **Rules** in `monsters.js`: `hp: 2` and `stagger: .45` in `MONSTERS`; `HITS` (what counts as two: `slam`, also for everyone within `CLOSE` 28 px of the place where the hero lands, a thrown body of 700 or more, a medium rock weighs 754 and a small one 271), `KNOCK` (pixels he is pushed by each move: 8 by a swing, 13 by the finisher), `JOLTED` (0.65 s for a struck heap to stand up), `SKULL_ON`. Power no longer matters for how many hits he takes, only for how far bones fly.
- **First hit:** `shed` throws off the missing bones, he is pushed by `go` (so never over an edge, into water or rock), reels for 0.45 s (`hurt` from the front, `hurtf` from behind), then goes on as before. An attack he was in is lost; his next one comes about 1 s after the hit. All other times are the same as before.
- **Struck heap:** rises at once in 0.65 s, already damaged. Until the skull is on (0.44 s) more swings only jolt it; the finisher of a combo then breaks him. A slam or a medium rock breaks a heap at once. Whoever rises by himself and is hit twice in that time is scattered as before.
- **Blade:** each pass counts one. Who stands in front of the hero is passed on the way out, who stands behind him on the way back. So a throw from the spot damages everyone once and breaks nobody; a hero who runs on through the row after the throw has the blade come back through those he passed, and they break (measured at 195 and 400 px width: the nearest two of three).
- **Whole again:** only by lying down again (far away, or after the hero went down): then he is a full heap with two hits.
- **Event** `monhurt` { how: `hit`, `rising`, `heap`, `jolt`; move, dir, power }. `monstep` has `worn: 1` when damaged. A damaged one has no jaw and no longer chatters (no event `jaw`).
- **Pictures:** `src/monsters_art/broken.py` makes `skel_s2_*`, `skel_b2_*` from the poses in `moves.py` and `rise.py`: same frames, times and hands. The swordsman loses forearm and hand of the free arm, jaw and three ribs; the archer a foot, jaw, two ribs and the light of one eye. Both have a split skull that hangs, a half ribcage and a limp. New bones by hand in `bones.py`: `skull2`, `ribs2`, `rib`. `lost` in `monsters.json` names the bones that fly off for every picture of the whole skeleton.
- **Eye and ear:** `struck` in `monsters-view.js`: world held 0.065 s (`HIT_STOP`) while he stands there white, splinters, bone dust; afterwards he crumbles a little all the time. Sound `monhurt`: one dry crack without a note, then clicks that fall. The run up the chord belongs only to the last hit.
- **How the fights changed** (programmed players, seconds and hits taken, before -> now): running and mashing 0.5 to 2.1 s -> 0.7 to 2.5 s, never hurt in both; tapping twice a second 0.6 to 2.0 s -> 1.0 to 3.6 s, hurt once by the six on both sides (before never); reacting 0.3 s late 0.7 to 3.4 s -> 1.0 to 4.7 s, hurt once by the six (before never).

## As built (look): `src/game/monsters-view.js`
- **Heap:** the drawn heap two steps darker on its own colour ramps (sprite names + `~1`, `~2`), with moss and grass over it (pebbles on rock, leaves on planks). When he wakes, the growth is torn off, earth and dust fly and he comes out of the shade in 0.22 s. The skull snaps on with a small flash at the neck.
- **Breaking (the second hit):** the world stops for 0.045 to 0.1 s (`BONE_STOP`) while his bones stand there white, then they burst open like a fan. Two or more within 0.6 s: half speed for 0.1 to 0.26 s (`GROUP_SLOW`). The film and the page do the same, because a stopped step is simply not played.
- **Hero hurt:** his own colours lit to the top of each ramp, then a soft blink while he is safe. Health is a heart and a number beside the petal counter (below it stands the name of the place); it slides in when a skeleton wakes or health is missing. Colours 380 to 383.
- Order: bones, skeletons (those who strike last), splinters, hero, swoosh and blade, arrows, grass and water of the level. Who rises right where the hero stands is drawn in front of him until they are apart.
- Arrows have a moonlit point and a light trail of up to 34 px: looked at in front of every archer's own background (`work/monsters/final/arrows.cjs`).

## As built (sound): `src/game/monsters-sound.js`
- All synthesised with the instruments of `audio.js`, which calls it in one line. Bones are a xylophone that takes its notes from the chord the night song is playing at that moment. A second and third skeleton in one go continue the run upwards.
- `room(name, most, seconds)` limits how many of one sort may sound at once. 12 broken skeletons with 200 landing bones: no clipping, 604 sound nodes in all.
- The whistle of an arrow moves between the ears along its flight and stops when the arrow (same id) meets something.

## In a world of things (level one)
Skeletons stand, walk and fall on slabs, logs, bridges and hanging floors, burn, sink, are pushed over edges, and arrows meet what stands between. Numbers: `AMONG` in `monsters.js`; all rules: `docs/level-one.md`. On the monster test page none of this runs. Second halves of fights (`after` in the list of the level, `WAITS`): more push up out of the earth when the first have fallen.

## Checks and film (in `src/game`)
- `node monsters-test.cjs` rules without drawing, half a minute. `monsters-game.cjs` runs the page without a browser.
- `node monsters-film.cjs out.mp4` a programmed good player, picture and sound from the real game, 320 x 180 enlarged 4 times; without a name it only prints what happens. Needs playwright and ffmpeg. If the player no longer wins after a change of numbers, adjust the waiting places in `player()`.
- `work/monsters/final`: `touch.cjs` is a small tool for real thumbs or keys on the finished page (mind: the browser's touchEnd names the finger that is LIFTED). `t3.cjs up,side,desk` edges, water, bridge, both ends, heaps struck early, RESET, turning the phone, losing all health; `t4.cjs up 0` plays the forest floor (`LAG=200` slower reactions); `cost.cjs` 12 awake, processor slowed 4 times; `poster.cjs` + `poster.py` make `looks/skeletons-final.png`.
- In `work/monsters`: `page.cjs` (phone upright and sideways), `join/frame.cjs` (sandboxed frame without storage or network), `join/loud.cjs` (loudness of every sound alone), `join/storm.cjs` (too much at once), `join/split.cjs` + `snr.py` (can each sound be heard above the music), `join/s.cjs` (sheets of consecutive frames).

## Open for the user to decide
Glowing eyes (blue sword, orange bow), arrows kept in his own ribs, health on or off and the heart, how hard the groups should be (who keeps running and striking is hardly ever shot at).
