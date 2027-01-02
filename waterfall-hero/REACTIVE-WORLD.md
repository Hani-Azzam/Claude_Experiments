# Reactive world: what reacts, and how

**The user's words:** "Pretty much everything in the level reacts to player actions." "I want the reactive elements to be reactive in many ways, like a platform can be smashed by player, or picked up and thrown. Rocks can be pulled from the ground and thrown." "Make a separate level so I can test it properly."

Read SHARED-PLAN.md first. Everything here registers with `sim.addTarget` and follows the same hit contract.

## Principle
No one-trick objects. Every object is a body with a MATERIAL, a WEIGHT and a state, and the rules belong to the material. So combinations nobody planned also work: a burning log thrown into water goes out, steams and floats.

Each object should answer at least four of these: light swing, heavy swing, flying blade (both passes), the shock of a ground slam nearby (an ordinary landing shakes nothing, the user decided), his weight on it, being lifted, being thrown, being hit by something thrown, water, fire.

## The hero's new action: GRAB (input bit 32)
He is overpowered: he can lift everything that is marked movable. Weight changes only how long he strains, how far it flies and how hard it hits.
- Beside, under or on top of a movable thing: GRAB lifts it over his head. Rooted things (rocks in the ground, trees) are first pulled out: short strain, cracks, flying soil, a pop, and a hole stays behind.
- Carrying: he runs and jumps almost as usual. GRAB tapped: throws it forward, flat and hard. GRAB held: sets it down gently in front of him, and it works again as what it was (a slab set down is a platform again). ATTACK: smashes with the thing in his hands. The blade throw waits until his hands are free.
- No separate button for anything else. The button lights up only when there is something to grab.

## Catalogue for the test level
| Thing | Material | What it does |
|---|---|---|
| Stone slab platform on two posts (48 x 10), also a short one (28 x 10) | stone | stand on it; dips and drops grit under a slam; light swings chip it; a heavy swing, slam or thrown rock breaks it into two halves, those into rubble; lift, throw, set down as a platform anywhere; knock a post away and it tilts and falls |
| Hanging wooden platform on two ropes (44 x 7) | wood, rope | swings with his weight and with hits; cutting one rope leaves it dangling, cutting both drops it; lift, throw; burns; floats |
| Rocks in the ground: small (12), medium (20), huge (34) | stone | pull out, throw, bat away with the sword; roll down slopes, bounce, crush, knock others; break into smaller rocks that can be thrown again |
| Young pine (about 60 tall) and its log | wood, leaf | sways when he passes or swings, drops needles; felled by heavy or repeated cuts and falls in the direction of the hit, can lie as a bridge; pulled out with roots and used as a club or thrown; the log rolls and floats |
| Rope bridge (about 90 wide) | wood, rope | planks sink under his weight and bounce; a wave runs along it after a slam; planks can be knocked out; cut ropes make it hang down like a ladder of planks |
| Pool with a waterfall | water | real waves, splash by weight and speed, things float or sink by material; the blade skims and cuts the surface; the falling water parts around a swing and around anything set under it |
| Crystals: cluster and hanging | crystal | ring in tune when touched, flash, crack, shatter into shards that fly and set off their neighbours; hanging ones fall when the ground shakes; a broken-off piece can be carried as a lamp and thrown |
| Lantern on a chain, standing lantern | metal, fire | swings; falls and spills fire; carried as a light; fire climbs ropes, grass and dry wood, water puts it out |
| Grass, reeds, vines, flowers, big mushroom | leaf | bend as he passes, are cut by blades, blown by swings and landings, burn; the mushroom squashes and bounces him and thrown things |
| Clay jars | clay | wobble, roll, smash, can be carried, thrown and batted |
| Cracked rock wall and soft ground | stone | breaks open in chunks and lets him through; a slam leaves cracks and a dent |
| Scenery: mossy boulders, carved stones, wooden frames, bridge posts, young trees, small mushrooms, pebbles, the rock of the level | stone, wood, leaf | boulders are torn out or smashed; frames and posts are chopped or burnt and what hangs on them falls; trees bend, shed needles, burn and can be felled; steel on rock gives sparks and a scar |
| Frogs, moths, birds | flesh | startled by noise and shaking, flee; never harmed |

## The test level: "The Proving Ground"
One screen-sized station after another from left to right, about 2400 to 3000 x 320 px, in the same moonlit world and style as the river level. Each station introduces one kind of thing with plenty to break, then the last part puts everything together. No enemies, no goal pressure. Nothing may trap the hero, whatever he breaks or stacks. A RESET button (and key R) rebuilds everything at once; falling in deep water puts him back close by.
Built from separate pieces, not one painted picture, so real levels can be made from the same kit.

## The ground slam
Stone slabs, hanging wood, bridge boards, beams, logs, the stone shelf and soft ground give way and he goes on to the next ground. Small rocks burst, a huge one holds a jump and bursts from high up. Mushrooms throw him up. The wave makes loose things hop, breaks jars close by, shakes hanging crystals down and runs along ropes and water; rooted rocks and trees only tremble. Rules: `slamOn`, `hop` and `hit` in `things.js`.

## With monsters (level one)
`floor`, `stops`, `bear`, `burns` and `again` in `things.js` are what others than the hero need: ground under their feet, hard things in the way, their weight, fire, and making a stretch of the level whole again. Every thing remembers its line in the level (`of`).

## Files
| File | What |
|---|---|
| `src/game/bodies.js` | bodies, materials, weights, contacts, breaking, water, fire: no drawing, deterministic |
| `src/game/things.js` | the catalogue: one entry per thing |
| `src/game/grab.js` | the hero's grab, carry, throw, set down, bash |
| `src/game/things-view.js` | drawing, pieces, light, what happens to the eye at each event, hints |
| `src/game/things-fx.js` | dust, splinters, drops, growing cracks, rumble, short stop |
| `src/game/things-sound.js` | sounds, by material and weight |
| `src/game/levels/tour.js` | the demonstration run, for tests and film |
| `src/game/levels/proving.js` | the test level's layout |
| `assets/things.png`, `things.json` | sprites; `src/things_art.py` makes them |
| `playground.html` | built by `node build.cjs playground` |
