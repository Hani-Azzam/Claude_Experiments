# Level two: the thief of the Greek city

## What the user asked for (their words, do not change)
- "I want a team to begin work on a second level, set in an ancient greek city."
- "2 new foes: a thief with a dagger that hides in a cloak like a poor beggar, and reveals himself when a player approaches. Another criminal scammer who holds little fireball pots and throws at you."
- "This level starts with you watching a thief stealing coins from a bazar shopkeeper and starts running, you get up and chase him through the level. There is 2 ways this could end:
  1. You manage to catch him before the end of the level and win.
  2. You chase to end of the level, he gets on a big ship, you baord it too, then you get jumped by a bunch of theifs, they come in 3 waves. A new fat pirate enemy appears, takes 3 hits to take him down. After defeating the waves, you grab the theif and win."
- "Also to make it interesting, the first time you catch the thief, he pushes you off and run away. You only catch him for real the second time"
- "No boss for now"
- "at some point I want to take this project to the computer and build it into a real app"

## Still valid from before
Hero B unchanged (look, moves, 10 health, blade flies straight like an arrow, ground slam, no punches). No storyline beyond the short opening. Pretty much everything in the level reacts. What carries the hero grows back after about 8 seconds. Skeletons belong to level one; here only people.

## How we read it (open to the user's change)
- First catch anywhere: he shoves the hero off and runs on. Second catch before the harbour: win at once (ending 1). Otherwise he reaches the ship: three waves, then the hero grabs him (ending 2), even if he was never caught before.
- The chase can not be lost by being slow: he never gets so far ahead that he is gone for good. 0 health: back at the last lamp, the thief a little ahead.
- Foes are people: no blood. A beaten one is knocked down, drops what he stole and is out.
- Beggar thief and pot thrower: 2 hits, like the skeletons. Fat pirate: 3 hits.

## What the user decided after the first pictures (their words)
- City: "Definitely B, but I would to see more saturated options before committing to it, and I dont the sea to be visible until the end part of the level."
- Thief: "1 is better but his face is too goofy and i dont want him wearing a red skirt."
- Beggar: "1" (grey cloak, bright eyes).
- "Fire pot guy, use 1, but make him juggle like 2. And make his robe a dark blue or green."
- "Fat pirate, 1 is better, but his head and hat are weird, make his pants with stripes. Make his attack move to clap player when close, and throw barrels when at a distance." (no oar any more)
- "No need to press anything to catch him." = running into him is a catch.
- "If you win early you move, the level is complete." = no button to the ship after an early win.
- Gates: "Sure do gates" = the two gates stay.
- "And the ship bigger, I was thinking about twice the size of player screen so you dint see it sll at once while playing" = at least 840 px long (two sideways screens of 420).

## What the user decided after the second and third pictures (their words)
- City: "Actually I meant less saturated". Then: "B4 looks nice, but I think it would look even better if some elements were still saturated. Im no art expert though." = B4 "Old faded paint" (work/level2/round3) with a few elements in strong colour.
- "Thief: A, but you have to make his hat look better, and a bit desaturated. Maybe its animation can compensate." Corrected by the user right after: "Sorry I meant B for the thief" = the red cap of round2 (yellow shirt, long dark trousers, purse); his cap is redrawn so that it looks better, a bit less saturated, and lives by its movement.
- "Fire pot man: A" = dark blue robe, juggles three pots.
- "Fat pirate: A" = red scarf, black beard with gold rings, striped trousers, clap near, barrels far.

- Last looks, final: "V1 b1". City = V1 "A few bright things" (work/level2/round4/city, LOOK=V1, themes.py). Thief = b1, the old Greek cap with the gold band (work/level2/round4/thief: thief-b1.png, thief.json, cap.js for the live cloth, looks-thief.png). When he stands still the cap must not look like a gnome's hat: let it lie lower and softer on the head.

- After playing: "sometimes I hit enemies with regular attack and it seems like they die on first hit" = one press of the sword gives each enemy at most one hit; what the same swing sends flying does not count for him (both levels; `spared` in monsters.js and people.js). Small bits of broken things no longer hurt anybody unless the hero throws them by hand.
- "what if we made the shop roofs (idk what they're called) bouncy?" = all eleven awnings carry and throw him up by themselves, and a slam does not tear them. Then: "the awnings are too bouncy" = a small bounce that dies down (21 px), with jump held as high as a jump (63), after a slam about 100. Three strokes from below or fire still bring them down.

- "the hero shakes the ground he falls down from a jump everytime, I dont want that, its enough that he can shake the ground when i does a ground slam" = in every level only the slam shakes picture, ground and things; an ordinary landing makes a little dust and nothing else.

## Order of work
1. Looks (three looks of the city, two designs of each person) and the plan of the chase. **The user chooses before anything is built.**
2. People. 3. City that reacts. 4. Chase, ship and endings. 5. Join, play, judge, fix.

## Technical frame
Same engine as level one (`src/game`), world colours 0 to 255 of its own, hero 256 to 319, foes 320 to 383, 320 px high, everything made in code. Nothing may depend on a browser address, and saving, sound, touch and full screen should each stay in one place, so that the game can become an app later.
