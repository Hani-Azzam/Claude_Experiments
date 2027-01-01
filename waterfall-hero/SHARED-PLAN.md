# Shared plan for all teams

**Vision (the user's words):** You play as an OP hero, like Hercules, fight monsters to get to the end of levels. There is no storyline. You have a sword and it can do special attacks. Pretty much everything in the level reacts to player actions.

Built on the "Down the Moonlit River" level. This folder is a copy of it; `moonlit-river/` and `moonlit-river-v1.html` stay untouched.

## Hero
- A human man of flesh and blood (the user: "I want the hero to be human"): skin, face and hair visible. Not the fox, not a statue or creature. Body (the part that collides) 12 wide x 27 tall: the level has at least 28 px of headroom everywhere. Drawn about 30 px tall, feet at `S.y`, in frames up to 96 x 64 so swings and capes have room.
- Overpowered: nothing in normal play should feel like a struggle to move, jump or hit.
- Basic move: sword swings with a visible, audible swoosh.
- Special 1, blade throw (the user's words): "he throws the blade and it flys straight until it exists the screen then it comes back from the other side of the screen". The blade leaves one edge, re-enters from the OPPOSITE edge still travelling the same way, and reaches his hand from behind. It hits everything in its path on both passes and goes through rock. The user: "the sword doesnt spin, it flys straight like an arrow". So it never spins: level, point first, on both passes.
- While the blade is away he cannot hit. The user decided: "No punches".
- Ground slam (the user's words): "Add a ground slam attack to the hero. They can jump high then smash downward, if there is a platform, it breaks."
  - No new button, the user likes the buttons as they are: a second press of JUMP while in the air (also Down or S on a keyboard, down on the gamepad). He rises a little, hangs for a blink with the sword raised point down in both hands, then dives straight down, much faster than falling, and lands on one knee with the sword driven into the ground.
  - A press of jump shortly before landing stays what it is now, an early press for the next jump, and never becomes a slam. The same for a jump pressed a bit too late at an edge: it does nothing.
  - Hit contract: `move: 'slam'`, one box under him while he dives, one on impact (`slamwave`: low and wide, both ways, weaker with distance). Higher fall, stronger hit.
  - Every platform he comes down on breaks and he crashes on through to the next ground. Solid ground only cracks. Nothing hurts him during the dive itself (0.1 s).
- The user decided: he keeps 10 health.
- More specials will come. The code keeps them in one list, one entry each.

- Look: **B, the champion of the games** (`looks/look-b.png`), chosen by the user: "B looks best, but his idle pose looks weird. Make him better overall." Final art: `src/hero_art/` (`hero.py` the man, `moves.py` every pose, `python3 make.py poses` writes `assets/hero.png`, `hero.json` and his lines of `POSES`, 20 s). Final picture: `looks/hero-final.png` (`b2.png` and `b2.gif` are an earlier state with another stance). How to change him or add a move: `README.md`.
- Colours: the picture buffer is 16-bit; the hero's own colours are numbers 256 and up (`hero.json` `ramps`), never changed by zone palettes, a little warmer near a lit lantern. The world keeps 0 to 255. Code that compares colours of the finished picture must allow for numbers above 255.
- Sprite names: `hero_` + state, `_e` empty-handed, `_l` facing left (drawn again with the moonlight on the right side; still mirrored when put). His sword is part of the pictures; the cape is not: it is a small chain of points in `hero-view.js`, so it follows every move.
- Carrying poses: `pull lift carry_idle carry_run carry_jump carry_fall hurl set_down bash`. For monsters: `hurt` (1 picture) and `kneel` (3 pictures). `hold` in `moves.py` and `HOLD` in `grab.js` are the same numbers: change both together.
- Foreground never hides him for long: falling water parts round him, leaves thin out after 0.2 s (`before` and `after` in `hero-view.js`).

## Rules of the simulation
`src/game/sim.js` is deterministic, 120 steps a second, no drawing or sound. Input bits: 1 left, 2 right, 4 jump, 8 attack, 16 special, 32 grab, 64 down.

## How a hit works (the contract between teams)
The hero never knows what he hits. Each step the simulation gathers active hit boxes:

    { id, from: 'hero', move: 'swing1' | 'swing2' | 'swing3' | 'air' | 'blade' | 'slam' | 'slamwave', x0, y0, x1, y1, dir: -1 | 1, power: number, pass: 0 | 1 }

and offers each to everything registered with `sim.addTarget(target)`:

    { material, box() -> {x0,y0,x1,y1} or null, hit(h) -> true if it reacted, step(dt), state, reset() }

- `id` is new for every swing and for each of the blade's two passes: a target reacts at most once per id.
- A target that reacts makes the event `{ type: 'hit', x, y, dir, power, move, material }`. Sparks, sounds, shake and the short freeze follow from that event.
- `material` is one of the list below. `state` holds plain data only (it is copied when a run is saved). `reset()` is called when the game starts again.
- A target that falls to pieces calls `sim.ev('break', { x, y, dir, material })`: pieces fly and it sounds.
- Targets live in the simulation, `view.js` draws them. `test-targets.js` is a small complete example and can be deleted.
- Materials: flesh, stone, wood, leaf, water, crystal, metal, cloth, clay, rope.
- Monsters and the reactive world register targets in exactly this way.
- `sim.view = { x0, x1 }` is the visible part of the world. It is set from the camera before each step, and the blade uses it. Nothing that depends on it may move the hero: then a recorded run (buttons only) ends the same on every screen width.
- The short freeze after a hit is not in the simulation: `view.advance()` simply does not step it for a moment. Presses made during the freeze are kept.

## Who owns what
| Team | Files |
|---|---|
| Hero | `hero-sim.js` (moves, specials table `SPECIALS`, poses and hand positions `POSES`), `hero-view.js` (state to sprite, cape, swoosh, blade, sparks), hero sprites, hero sounds |
| Monsters | see `MONSTERS.md`; files `monsters.js`, `monsters-view.js`, `levels/monster-test.js` |
| Level one (all together) | see `docs/level-one.md`; files `levels/level-one.js`, `levels/champion.js`, `stand.js`, places marked `[one]` |
| Reactive world | see `REACTIVE-WORLD.md`; files `bodies.js`, `things.js`, `grab.js`, `things-view.js`, `levels/` |
| Feel and sound | not started |

## Style
True pixel art on one grid, indexed colours, moon light from the upper left, no rotated or scaled sprites. The user chooses every look before final art is drawn.

## The hero's numbers
| | |
|---|---|
| Run / jump | 110 px a second / 60 px high, 0.56 s in the air, 62 px far: twice his height, but no farther than before, so every gap of the level still fits |
| Swings | swing1, swing2 power 1, swing3 power 3, air power 2; next hit after 0.17 s, 0.17 s, 0.34 s; running or jumping ends the follow-through |
| Reach | the hit box is as large as the drawn swoosh: 41 px in front of his feet and 56 px high (finisher 51 and 63 px), 10 to 16 px behind him; air swing 36 to 38 px on both sides, 58 px up, 15 px below his feet |
| Blade | power 2 on each pass, 34 x 20 px, always level, one round in 0.7 to 0.8 s upright and sideways |
| Ground slam | 12 px up, 0.19 s to the dive, 1040 px a second down (a fall: 560); strength 3 to 6, one more for every 50 px; the wave reaches 42 to 93 px and has 0.62 to 0.2 of the strength; jump or sword free him 0.09 s after the blow, running after 0.2 s |
| Keys | arrows or A/D run; Space, Up, W or Z jump; the same again in the air, or Down or S: ground slam; J or X attack; K or C special; P or Esc pause; M sound |
| Gamepad | A jump, X or right shoulder attack, B or Y special, Start pause |

## Checks (in `src/game`)
`node moves.cjs` sword and blade in every awkward case, 10 s. `node slam-river.cjs` the ground slam from every platform, 30 s. `node hops.cjs` every jump over water, 1 min. `node plan.cjs` new automatic run, 1 min (needed after every change of movement or level). `node build.cjs`, then `node test.cjs [folder]` in a real browser, 4 min. `python3 checker.py` in `src` proves that the level can be finished from everywhere, 2.5 min.
