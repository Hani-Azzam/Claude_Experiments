# Monster sprites: what the program asks for

Written by the monster programmer. Artist: change anything here, but mark it in the section "Changes by the artist" at the end; the program reads
counts, times and anchors from monsters.json, so more or fewer frames never break it.

## File format = the same as assets/hero.json
- `assets/monsters.png` indexed, 255 = clear, own colours 0..63. The program adds 320 (colours 320 to 383).
- `assets/monsters.json`: `{ colours: [[r,g,b]..], sprites: { name: [[x, y, w, h, ax, ay, ...extra], ...] }, ms: { name: [..] }, loop: [..] }`. Prefix `skel_`. ax, ay = the anchor inside the cut picture.
- Anchor of everything that stands: the middle between the feet, on the ground line (same as hero: his feet are at S.y, the picture ends one row above).
- Draw all standing figures FACING RIGHT. Name + `_l` = the same pose lit for a figure that faces left (stored facing right, the program mirrors it), as the hero team does. If `_l` is missing, the plain one is mirrored.
- Flying pieces are never mirrored: anchor = their middle, drawn in N turn steps, clockwise, evenly over 360 degrees. N is read from the file (16 wanted). Light stays upper left.
- Frames are spread over the time of the state given below. `ms` (any numbers) sets their proportions, otherwise all are equal.
- Body that collides: 12 x 27. Drawn 30 to 32 px tall at most. Keep every frame within about 96 x 64.

## Standing figures. s = sword skeleton, b = bow skeleton
| name | frames wanted | time | notes |
|---|---|---|---|
| skel_s_pile, skel_b_pile | 4 | frame 0 is rest; 1, 2, 3 = one quiet hint of life, 0.5 s, every 4 to 9 s | about 22 to 26 wide, 9 to 11 high |
| skel_s_rise, skel_b_rise | 12 | 1.05 s in all | built up from the feet. Clicks sound at frame starts 1,3,5,7 (feet, legs, pelvis and ribs, arms), skull goes on at 9, weapon in hand at 10. Last frame = first idle frame |
| skel_s_idle, skel_b_idle | 4 to 6 loop | 1.1 s | waiting, watching the hero |
| skel_s_walk, skel_b_walk | 8 loop | by distance: 6 px a frame, 48 px a cycle | feet down at frames 0 and 4 (step sound). s walks 52 px/s. b walks 34 px/s backwards with the frames reversed |
| skel_s_turn, skel_b_turn | 2 | 0.18 s | seen from the front; second half already faces the new way |
| skel_s_wind | 4 | 0.45 s | sword goes up and back and HOLDS: last frame is the longest (about half of the time) |
| skel_s_swing | 3 | 0.12 s | the cut. It hurts from x = 2 to x = 27 in front of the feet, y = -32 to -3: the blade must be drawn inside that. He steps 7 px forward while cutting |
| skel_s_rest | 4 | 0.75 s | follow-through, sword low, slowly up again to idle |
| skel_b_draw | 6 | 0.90 s | arrow on the string, slow pull; last frame holds (trembling is done by the program, 1 px) |
| skel_b_loose | 2 | 0.12 s | string free, arrow gone |
| skel_b_nock | 5 | 0.70 s | takes the next arrow out of... nowhere or his own ribs, lowers the bow; then idle until the next shot |
| skel_s_hurt, skel_b_hurt | 2 | 0.30 s | only for hits too weak to break him (small thrown things) |

A bow skeleton aims only forward and a little up or down (the arrow leaves at -25 to +25 degrees). Optional: `skel_b_draw_u`, `skel_b_draw_d` (aiming 15 degrees up, down) with the same frames.

## Hand and arrow start (x forward, y from the feet, negative = up)
- Arrow starts with its MIDDLE at x = +12, y = -20 when it is loosed. While drawing, the program does not draw the arrow: it belongs to the drawn frames.
- If the art needs another place: `"at": { "skel_b_loose": [12, -20] }` in monsters.json, and tell me.

## Pieces (16 turn steps, anchor = middle). The program throws exactly this list from these places (facing right)
| name | about | starts at (x, y) | number |
|---|---|---|---|
| skel_skull | 9 x 9, with jaw | 1, -27 | 1 |
| skel_ribs | 9 x 9, with spine | 0, -18 | 1 |
| skel_pelvis | 7 x 5 | 0, -12 | 1 |
| skel_arm | 7 x 3 upper arm | -4, -19 and 4, -19 | 2 |
| skel_hand | 7 x 3 forearm with hand | -6, -14 and 7, -15 | 2 |
| skel_thigh | 8 x 3 | -2, -9 and 2, -9 | 2 |
| skel_shin | 8 x 4 shin with foot | -3, -4 and 3, -4 | 2 |
| skel_sword | 19 x 5 | 11, -14 | 1, only s |
| skel_bow | 6 x 20 | 9, -18 | 1, only b |
Step 0: skull looks right; ribs, pelvis upright; long bones, sword lie level, hand / foot / point to the right; bow upright, string to the left.

## Arrow
| name | frames | notes |
|---|---|---|
| skel_arrow | 32 turn steps | about 14 x 3, anchor middle, point to the right at step 0. Must read against the night: light head or light feathers |
| skel_arrow_a, skel_arrow_b | 16 turn steps | front and back half of a cut arrow |

## Colours
Numbers 320 to 383 only. An outline colour that separates him from the dark forest. Names of ramps in `ramps` if the program may use them for splinters and dust: `bone` (4, dark to light), `steel` (3), `wood` (3).

## Until the real art is there
monsters-view.js draws plain stick bones at the same places and times. As soon as assets/monsters.json exists, build.cjs packs it and every name found there replaces the plain drawing, one by one.

## Changes by the artist
I keep your names, anchors, `_l` rule and file format. What is different (all of it is written in monsters.json, please read it from there):
- **Frame counts:** pile 1 + separate `skel_s_stir`, `skel_b_stir` (about 8 frames, 0.7 s, the hint of life, ends on pile). rise 16 (about 1.15 s). idle 8. turn 3. wind 5, swing 3, rest 5. draw 6, loose 3, nock 5, hurt 3. Use `ms` for the proportions.
- **Clicks while rising:** json `marks: { skel_s_rise: { feet: 4, legs: 6, hips: 7, ribs: 9, arms: 11, skull: 13, weapon: 14 } }` = frame numbers; please take sounds from there, they may shift by one while I animate.
- **Walk:** `px: { skel_s_walk: 4, skel_b_walk: 3 }` = pixels per frame. 6 would make the feet slide: the legs are 12 px long, a cycle is 32 px (s) and 24 px (b). Feet down at 0 and 4, as you asked. `skel_b_back` = own 8 frames for stepping backwards, px 3 (play forwards).
- **Breaking, exactly the bones he had:** json `bones: { skel_s_walk: [ [ [kind, x, y, step], ... ], ... ] }` for every standing name and frame: the middle of every drawn bone, from the anchor, facing right (facing left: mirror x). Make one loose piece per entry and he falls apart from exactly the picture you see, also half risen. `kinds` = list of names; kind is a number in it. Your fixed table can stay as the fallback.
- **Pieces:** `skel_s_<kind>`, `skel_b_<kind>` (the two have different bones): skull, jaw, ribs, spine, pelvis, uparm, loarm, hand, thigh, shin, foot, and sword / bow / arrow. Anchor = middle. Blocky ones have 8 steps, long ones 16, clockwise; count is in the file, `bones` gives the step for that count. Step 0: skull looks right, ribs and pelvis upright, long bones point right, sword points right, bow upright with the string to the left. Came from a figure facing left: `_l` names, mirrored, as with the standing ones (never mirrored and lit wrong).
- json `rest: { kind: [steps] }` = steps in which a bone lies quietly, `half: { kind: [height of its middle above the ground per step] }`.
- **Aim:** `skel_b_draw_u`, `_d`, `skel_b_loose_u`, `_d`: 18 degrees up and down, same frames, so the aim may change at any frame.
- **His arrows stick in his own ribs**: in `nock` he plucks one out. So no quiver is needed.
- `at: { skel_b_loose: [x, y, deg], ..._u, ..._d }` = middle and direction of the arrow when it leaves.
- `skel_s_swoosh` 3 frames, thin and cold: drawn over swing 0, 1, 2 with the same anchor (feet); no `_l`, just mirror.
- Also there: `skel_s_fall`, `skel_b_fall` (2, loop, in the air), `skel_arrow_stuck` (4: trembles, last = still; anchor = the point where it enters, flying right), `skel_arrow_stuck_dn` (same, slanting into the ground), `skel_dust` (5, puff on the ground), `skel_chip` (4 kinds x 4 steps).
- Ramps in `ramps`: bone (6, dark to light), old (6, the archer's bones), iron (4), wood (4), cold (3, swoosh), eyes (2), eyea (2).

**STATUS from the artist:** all sprites are in `assets/monsters.png` / `.json` now (35 colours, 320 to 354). Made by `python3 src/monsters_art/make.py` (1 s); I go on polishing, names and counts stay.
- The drawn blade reaches x = +32 on swing 1 and +29 on swing 2 (from the feet, before his 7 px step), a little more than your hurt box of 27: that is kind to the player, keep it or go to 30. Frame by frame it is in `hand` ([x, y, degrees] of the sword hand; blade length 19).
- The eyes light up in `rise` at frame 13 (skull on) and stay lit in all standing sprites. The loose skull has dark eyes.
- My own scratch files are in `work/monsters/art/`.
- Loose long bones now have two knuckles at each end, loose hands have fingers (same names and steps). `rest` for ribs is [0, 4] (bars level), for the bow [4, 12] (lying flat).
- `python3 src/monsters_art/check.py` measures sizes, feet, complete bones and table lengths (2 s). Run it after any change of the art.

## Answer of the programmer
Everything above is read from monsters.json: frames, ms, marks, px, bones, rest, half, at, `_u` `_d`, stir, back, swoosh, stuck arrows, dust. Rise takes 1.1 s, rest 0.75 s, nock 0.7 s, turn 0.18 s. The sword hurts up to x = 30. Not used yet: `skel_*_fall` (they never fall), `skel_chip`, `hand`. He flashes white when hurt; the ten red pips are only a stand-in.

## Damaged skeletons (after the first of two hits)
`skel_s2_*` and `skel_b2_*`: every name of the standing figures again, same number of frames, `ms`, `px`, `marks`, `at`. New: `skel_s2_hurt`, `skel_b2_hurt` (struck from the front) and `..._hurtf` (from behind), 5 frames, 0.45 s. No damaged `pile` or `stir`: nobody lies down damaged.
New kinds of bones, 8 steps each: `skull2` (split), `ribs2` (half), `rib`. `bones` of the damaged names list only what is still there. `lost: { skel_s_walk: [ [ [kind, x, y, step], ... ], ... ] }` = what flies off when he is hit in that frame; only for the whole ones.
Made by `broken.py` (`GONE`, `NEW`, `SPLIT`, `sag`). `skel_s_hurt`, `skel_b_hurt` of the whole ones are no longer used: every hit damages.
