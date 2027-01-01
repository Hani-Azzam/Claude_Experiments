# Monsters

Read SHARED-PLAN.md first. Monsters register with `sim.addTarget` and follow the same hit contract.

**The user's words:**
- "skeleton warrior with a sword (no clothes or armor). He start as a small pile of bones and player approaches, he rises from the bones."
- "another skeleton warrior but with bow and arrow. Shoots fairly slow."
- About the whole game: "You play as an OP hero, like Hercules, fight monsters to get to the end of levels."

## Skeleton warrior (sword)
- **Pile:** a small heap of bones with the skull on top and the sword stuck in or lying across it. It looks like scenery, with one quiet hint of life now and then.
- **Rises** when the hero comes near (about 90 px; also when something lands next to it): bones rattle, slide together and build him up from the feet, the skull goes on last, he picks up the sword. About one second, and every step can be read. Hitting him while he rises is allowed and scatters him.
- Bare bones only: no clothes, armour, helmet, shield, cape or belt. An old plain sword.
- Walks at the hero with a loose, clacking gait, about half the hero's speed. Attack: a clear wind-up of about 0.45 s, one swing, then a pause. Turns slowly. Does not walk off edges or into deep water.

## Skeleton archer
- Same bones, same pile and rise, with a bow and a few loose arrows in the heap. No quiver strap or clothing.
- Keeps some distance, steps back slowly when crowded, shoots fairly slowly: about one arrow every 2.8 s, with a long visible draw (about 0.9 s) and a creak. The arrow flies in a flat arc, slow enough to jump over or cut down.
- Arrows stick in ground, wood and dummies, break on stone and can be cut or knocked back by sword and blade.

## The hero is overpowered
- One ordinary swing breaks a skeleton apart; finisher, blade and thrown things send the bones flying far, in the direction of the hit, and can take several at once. Skull, ribs, arms, legs and weapon fly as separate pieces, bounce, roll and come to rest.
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

## As built (look): `src/game/monsters-view.js`
- **Heap:** the drawn heap two steps darker on its own colour ramps (sprite names + `~1`, `~2`), with moss and grass over it (pebbles on rock, leaves on planks). When he wakes, the growth is torn off, earth and dust fly and he comes out of the shade in 0.22 s. The skull snaps on with a small flash at the neck.
- **Breaking:** the world stops for 0.045 to 0.1 s (`BONE_STOP`) while his bones stand there white, then they burst open like a fan. Two or more within 0.6 s: half speed for 0.1 to 0.26 s (`GROUP_SLOW`). The film and the page do the same, because a stopped step is simply not played.
- **Hero hurt:** his own colours lit to the top of each ramp, then a soft blink while he is safe. Health is a heart and a number beside the petal counter (below it stands the name of the place); it slides in when a skeleton wakes or health is missing. Colours 380 to 383.
- Order: bones, skeletons (those who strike last), splinters, hero, swoosh and blade, arrows, grass and water of the level. Who rises right where the hero stands is drawn in front of him until they are apart.
- Arrows have a moonlit point and a light trail of up to 34 px: looked at in front of every archer's own background (`work/monsters/final/arrows.cjs`).

## As built (sound): `src/game/monsters-sound.js`
- All synthesised with the instruments of `audio.js`, which calls it in one line. Bones are a xylophone that takes its notes from the chord the night song is playing at that moment. A second and third skeleton in one go continue the run upwards.
- `room(name, most, seconds)` limits how many of one sort may sound at once. 12 broken skeletons with 200 landing bones: no clipping, 604 sound nodes in all.
- The whistle of an arrow moves between the ears along its flight and stops when the arrow (same id) meets something.

## Checks and film (in `src/game`)
- `node monsters-test.cjs` rules without drawing, half a minute. `monsters-game.cjs` runs the page without a browser.
- `node monsters-film.cjs out.mp4` a programmed good player, picture and sound from the real game, 320 x 180 enlarged 4 times; without a name it only prints what happens. Needs playwright and ffmpeg. If the player no longer wins after a change of numbers, adjust the waiting places in `player()`.
- `work/monsters/final`: `touch.cjs` is a small tool for real thumbs or keys on the finished page (mind: the browser's touchEnd names the finger that is LIFTED). `t3.cjs up,side,desk` edges, water, bridge, both ends, heaps struck early, RESET, turning the phone, losing all health; `t4.cjs up 0` plays the forest floor (`LAG=200` slower reactions); `cost.cjs` 12 awake, processor slowed 4 times; `poster.cjs` + `poster.py` make `looks/skeletons-final.png`.
- In `work/monsters`: `page.cjs` (phone upright and sideways), `join/frame.cjs` (sandboxed frame without storage or network), `join/loud.cjs` (loudness of every sound alone), `join/storm.cjs` (too much at once), `join/split.cjs` + `snr.py` (can each sound be heard above the music), `join/s.cjs` (sheets of consecutive frames).

## Open for the user to decide
Glowing eyes (blue sword, orange bow), arrows kept in his own ribs, health on or off and the heart, how hard the groups should be (who keeps running and striking is hardly ever shot at).
