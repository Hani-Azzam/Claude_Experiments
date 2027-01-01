# Level one: everything together

**The user's words:** "Yes, combine them into one real level." "You play as an OP hero, like Hercules, fight monsters to get to the end of levels. There is no storyline." "Pretty much everything in the level reacts to player actions." "Were going to build on the waterfall level to make a game." After playing: "the fights are perfect", "Keep the 10 health", skeletons take 2 hits, ground slam breaks platforms.

Read SHARED-PLAN.md, REACTIVE-WORLD.md, MONSTERS.md first.

## What it is
A real level from start to finish, left to right, in the world of the moonlit river, built from the reactive kit instead of one painting. About 4800 to 5600 x 320 px, 4 to 6 minutes for a new player. It opens on the waterfall picture everybody knows: pool, moon, lantern, the hero where the fox sat. It must be as beautiful as `moonlit-river-v1.html` and as alive as the Proving Ground.

## The rule for every fight
The sword is always enough, and the world always offers something better. Each fight shows one clear toy a player wants to try:

| Zone | Mood | Toy | Who |
|---|---|---|---|
| 1 The pool | calm, learn by doing | loose rocks, jars, a first heap beside a stone he can lift | 1, then 2 swordsmen |
| 2 The river | bridges and water | rope bridge to cut, burn or slam with skeletons on it; logs; knock them into the water | swordsmen on the bridge, an archer on a slab on posts |
| 3 The cavern | dark, lit by crystals and his lamp | hanging crystals shaken down on a group; cracked wall as a short cut; chain of bursting crystals | groups that rise in the dark, eyes first |
| 4 The pines | height and wood | archers on wooden platforms: chop the post, burn it, throw a tree, slam down through two floors | archers above, swordsmen below |
| 5 The great falls | wide and grand | stacked slabs in front of falling water, huge rocks to roll down a slope into a group | mixed groups |
| 6 The lake of the moon | the last stand | everything from before, a good supply of throwables | waves of both kinds, the gate opens when the last one is broken |

Quiet stretches between fights. High and low routes that meet again. A few hidden places that only open by breaking something.

## Rules
- 10 health, lanterns are checkpoints and heal him fully. At 0 he is back at the last lantern; the skeletons he has beaten stay beaten, the world near it stands again where it is needed.
- Nothing he breaks may make the level impossible. Every gap needed for the way on can be crossed without any movable thing, or the thing comes back.
- Nobody and nothing blocks the way for ever: no locked fights before the last one.
- Moon petals stay as an optional collectible (about 20, most of them off the easy path).
- End: the gate opens, short victory, results (time, skeletons broken, things smashed, petals), play again. A clear title at the start. No story text.
- No new kinds of monsters or moves and no boss: the user has not asked for them.

## Monsters and world together
- Skeletons stand, walk, rise and fall on everything that is solid: slabs, logs, bridges, platforms, set-down things. When it breaks or is pulled away they fall, and a high fall hurts them.
- Thrown, rolling and falling things hit them by weight (small: one hit, medium and heavier: two). Fire burns bones black and costs one hit. Deep water takes them. A bridge cut under them drops them.
- Arrows stick in wood, break on stone, go out of their way for nobody: they hit whatever stands between, and a carried slab is a shield.
- Skeletons never harm each other on purpose.

## Files
`src/game/levels/level-one.js` (layout), `src/level_art/` and `assets/level1.*` (extra scenery pieces), `level-one.html` built by `node build.cjs level1`, released later in the top folder as the next free version.
