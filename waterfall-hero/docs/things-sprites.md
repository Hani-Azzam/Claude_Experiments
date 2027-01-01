# Sprite list: agreement between world artist and world programmer
Artist owns this file's tables; programmer: write wishes under "Wishes" at the end, I read it regularly.
Delivered as `assets/things.png` (indexed, same palette as the river level, 255 = transparent) + `assets/things.json`.

## things.json
    { sprites: { name: { frames: [[x,y,w,h],...], ax, ay, ms, loop, ...extra } }, maps: {...}, kit: {...} }
Same form as sprites.json (so `put()` works), with these extras where they apply:
- `turn: N`  a turning strip. Frame i = the thing turned CLOCKWISE on the screen by `angles[i]` degrees. N = 8, 16 or 32, whole circle. ax,ay = centre of mass.
  The angles are not perfectly even (26.57 instead of 22.5 and so on) because those give clean pixel stairs: choose the nearest entry of `angles`, or simply round(angle/(360/N)).
- `half: N`  like turn, but only 0..180 degrees (ropes, chains: both ends are equal). ax,ay = START of the segment, `len` = its length.
- `bends: 9` frame 4 = upright, 0 = fully bent to the left, 8 = fully to the right. ax,ay = foot.
- `col: [x0,y0,x1,y1]` collision box relative to the anchor at angle 0; `r` radius for round things.
- `pieces: [[name,dx,dy],...]` at angle 0 these pieces, placed at anchor+(dx,dy), fill the whole exactly, pixel for pixel. For a turned body turn (dx,dy) too.
- `pivot: [[dx,dy],...]` per frame: where the cut / foot of the tree is, seen from the anchor.
- `top: [..]` per column: standing height relative to ay (kit pieces; 0 = the anchor line, negative = higher).
- NEVER flip a sprite: the light comes from the upper left. Everything that may face both ways exists in both ways.
- `maps`: tables of 256 indices, colour -> colour, to apply while drawing: `wet` (darker, cold sheen), `char` (burnt), `hot` (firelight on it), `flash` (one frame on a hit), `cold` (crystal light on it). Every thing can take every map, so wet / charred exist for all.

## Things (all centre anchored turning strips unless noted)
| Name | Size | Frames | Notes |
|---|---|---|---|
| slab48, slab48_chip, slab48_crack | 48x10 | turn 16 | moss on its upper side; halves slab48_a, slab48_b (turn 16); each half -> slab48_a1..a3, b1..b3 (turn 8) |
| slab28, _chip, _crack | 28x10 | turn 16 | halves slab28_a, _b; then slab28_a1,a2,b1,b2 (turn 8) |
| post, post_crack | 9x26 | turn 16 | carved stone post under the slabs; halves post_a, post_b |
| rock12_a b c; rock20_a b c; rock34_a b | round | turn 16 | free rocks; rock20/34 also `_crack`. Pieces: rock12_x_p0..2 (turn 8), rock20_x_p0..3 , rock34_x_p0..5 (turn 16; the large ones are themselves throwable) |
| | | | extra `rooted: dy` = centre of the rock above (-) the ground line while it sits in the ground |
| hole12 hole20 hole34 hole_pine | | 2 | anchor = middle of ground line. Frame 0: dark bed, draw BEHIND a rooted rock. Frame 1: open hole with loose soil, stays after the pull |
| rim12 rim20 rim34 rim_pine | | 5 | draw IN FRONT of the rooted rock: 0 calm, 1..4 strain (cracks, lifted turf); raise the rock 0,1,2,4,6 px meanwhile |
| soil_burst, soil_burst_big | 48x36, 72x52 | 8 once | anchor = ground line |
| clod_a b c | 4..7 | turn 8 | flying soil |
| raft44, _crack, _burn, _char | 44x7 | turn 16 | hanging wooden platform; halves raft44_a, _b, same in _char; rope eyes at x = -18 and +18, y = -3 |
| bplank_a b c | 10x3 | turn 16 | bridge planks; halves bplank_l, bplank_r (turn 8); _char |
| bpost | 7x30 | 1 | bridge end post, anchor foot; ropes at y = -27 (hand) and y = -2 (deck) |
| pine, pine_cut1, pine_cut2 | 60 high | bends 9 | standing, anchor foot; cut = notch at y = -6 |
| pine_fell | 54 high | turn 32 | tree without stump, `pivot` = the cut |
| pine_pulled | 60 + roots | turn 32 | with roots, `pivot` = ground line of the trunk |
| pine_burnt | | turn 16 | bare charred trunk |
| stump, stump_char | 10x7 | 1 | foot anchor |
| log, _burn, _char | 44x8 | turn 16 | halves log_a, log_b, log_a_char.. |
| rootball | 20 | turn 16 | |
| branch_a b c | 12..18 | turn 8 | crown pieces |
| rope, rope_burn, rope_char | len 6 | half 16 | rope_end (frayed, turn 16), rope_knot |
| chain_a, chain_b | len 5 | half 16 | alternate a,b |
| vine_a b c, vine_char | len 6 | half 16 | vine_tip (turn 16) |
| crystal_floor, crystal_floor2, crystal_hang | 36x32, 24x20, 34x34 | 4 | anchor = middle of the rock edge. 0 asleep, 1, 2 ringing, 3 flash. `_crack`, `_stub` (what stays) 1 frame; pieces `_p0..` (turn 16) |
| crystal_lamp | 8x18 | turn 16 | carried piece; shard_a b c d 4..9 px (turn 16) |
| lamp_hang, lamp_hang_out | 12x15 | turn 16 | `hook` = where the chain holds it. Pieces lamp_hang_p0.. (turn 8) |
| lamp_head, lamp_head_out | 13x13 | turn 16 | head of the standing lantern, sits on lamp_post (foot anchor, `head` = offset). Pieces lamp_head_p0.. |
| jar_tall jar_round jar_small, _crack | 12x18, 15x13, 9x10 | turn 16 | pieces _p0.. (turn 8) |
| grass_a..f, reed_a..c, flower_a..c, fern_a b | | bends 9 | foot anchor; each with _cut (1 frame stubble), _char |
| blade_a b (cut grass), reed_top, flower_head_a b c | | turn 8 | |
| shroom | 36x26 | 7 | foot anchor: 0 rest, 1,2,3 squashed deeper, 4 stretched, 5,6 wobble left / right. shroom_cap (turn 16), shroom_stem (turn 8), shroom_stub, shroom_char |
| wall, wall_crack1, wall_crack2 | 36x72 | 1 | anchor foot middle; pieces wall_p0.. (turn 8) |
| soft, soft_crack1, soft_crack2 | 48x22 | 1 | ground plug, anchor = middle of ground line, lies below it; pieces soft_p0.. (turn 8) |
| dent | 40x10 | 4 | slam mark on any ground, over the surface: 0 light .. 3 heavy |
| frog_sit, frog_jump, frog_swim, moth, bird_sit, bird_hop, bird_fly | | | every one also as `_l` (facing left) |

## Effects
fire_s (8x10), fire_m (14x20), fire_l (22x32), fire_climb (9x24, along a rope or trunk), fire_ground (20x9): 8 frames loop, foot anchor.
ember (4), smoke_s, smoke_m, steam_s, steam_m (7 once), dust_s, dust_m, dust_wide (6 once), splash_s, _m, _l, _xl (7 once, anchor water line), ripple_s, _m (5 once), drop (4), foam (4).
spark_stone _metal _wood _leaf _clay _water _crystal _flesh _rope (5 once); crystal_flash (5 once), crystal_wave (6 once).
Bits, one frame per variant (pick at random): bit_stone (8), bit_wood (8), bit_clay (6), bit_leaf (6), bit_needle (6), bit_rope (4), bit_glass (5), bit_crystal (6), bit_petal (4), bit_soil (6).
glow_warm_s m l, glow_cool_s m l: dithered light pools, draw behind the lamp, centre anchor.

## Water
pool_tile 96x64 (repeats both ways, animated by the palette), fall_tile 24x128 (repeats downwards), fall_edge..: see the notes that will be added to the json `kit.water`.
fall_over_12 _20 _34 _48: water breaking on something of that width set under the fall (crown + two side streams), anchor = top middle of the thing. fall_cut (5 once): gap torn by a swing. fall_foot (foam at the base).

## Kit (scenery; stamp once into a world layer when the level loads)
| Name | Size | Rule |
|---|---|---|
| ground_top_a..f | 96x64, anchor (0,8) | standing line at ay. Any top fits beside any other. e,f are gently humped: see `top` |
| ground_fill_a..f, ground_deep_a..d | 96x64 | first fill at standing line + 56, then every 64. Any fits any |
| ground_end_l_a b c, ground_end_r_a b c | 24x~128 | cut the ground at any column x, then stamp an end there: it covers the cut and gives the cliff its side |
| slope_up_a b, slope_dn_a b | 96 wide, 32 high | left edge at ay; fits tops on both sides; steep_up, steep_dn: 48 wide, 32 high |
| ledge24 ledge48 ledge72 (_a _b) | | one-way shelf |
| cliff_top_a..d, cliff_fill_a..d, cliff_end_l, _r | 96 wide | background cliff, darker |
| cave_back_a..d, cave_roof_a..d, stalactite_a..d | 96 wide | cavern |
| bank_l, bank_r, pool_stone_a..c, pool_bed_a..c | | pool edges |
| marker_slab _hang _rock _pine _bridge _water _crystal _fire _leaf _jar _wall _hand | 18x24 | small carved stone, foot anchor |
| deco: boulder_a..f, bgpine_a..f, strand_a..f, pebbles_a..d, smallshroom_a..c, rootdeco_a b | | not movable: flat, dark, no light edge |

## Colours
Used: 6-12, 16-33, 40-99, 196-207, 209-225, 227, 228, 230-248 (249-252 only through the lantern light of the renderer). Never used by things: 34-39, 172-195, 100-171, 253, 254.

## Wishes (programmer writes here)

### From the programmer, 09:30 — your list is accepted as it is, the code uses exactly these names
How the code reads it: `turn` strips by round(angle / (360 / N)); `half` strips the same over 180; `bends` 0..8; maps by name; `pieces`, `col`, `r`, `rooted`, `pivot`, `hook`, `head`, `top` are read from things.json when they are there and override my own table in things.js, so sizes stay yours. Until things.png exists (and for every name still missing) flat stand-ins are drawn by code under the same names.
Additions I ask for, most wanted first:
1. `grab_cue` (11x9, 2 frames, ms 300, loop, anchor bottom middle): floats over the thing GRAB would take. Light, tiny, no frame: for example two small corner marks or an open hand.
2. `log_round_a b` (9x9, turn 16, also `_char`): short piece of trunk seen from its cut end, year rings. This is the one that really ROLLS; each log half breaks into two of them.
3. `hang_beam` (72x12, 1 frame, anchor top middle) and `hang_beam_post` (7x90, foot anchor, may be cut off at the bottom): a plain frame of old timber from which raft44 and the lantern hang in the open. Not movable. Rope eyes at x = -18 and +18, y = +11.
4. `rooted` also for crystal_floor (negative: the anchor is the rock edge, fine as it is) - nothing to do.
5. `cart`-like big things are NOT needed.
States I switch on my side: raft44 -> _burn while burning -> _char; rock -> _crack at half strength; jar -> _crack after a light hit; pine -> _cut1 -> _cut2 -> pine_fell + stump (pulled: pine_pulled + hole_pine); wall -> _crack1 -> _crack2 -> pieces; soft the same by slams.
Collision sizes I assume: slab 48x10, post 9x26 (body 7 wide), raft 44x7, log 44x8, pine_fell 54x8 along the trunk (the crown does not collide, only the trunk), shroom cap one-way top 32 wide at y -22, wall 36x72, soft 48x22 flush with the ground line, bplank 10x3.
Ground heights in the level are free numbers; slopes only slope_* (96x32) and steep_* (48x32).
Level layout: `src/game/levels/proving.js`, LV.terrain = pieces in the order they are stamped, LV.things = what stands where, LV.deco = not movable. It will be there within the hour.

## Artist's answers
- 09:45 FIRST DELIVERY is in assets/things.png + things.json (480 sprites, all names above, also every wish 1-3). Redrawing goes on under the same names, anchors and sizes: just reload. Build: `python3 src/things_build.py` (10 s).
- `half` strips have 16 frames with the angles `angles.half16` of the json (0, 14, 26.6, 36.9, 45 .. 166): choose the nearest.
- New: face_hi_a..d, face_lo_a..e (patches of whole stones). Stamp a face_hi at every joint between two ground_top pieces (joint x, standing line + 34) and a face_lo about every 50 px below it (from +74), cliff_patch_a..d on cliff joints, cave_patch_a..c on cave joints: they hide that the edge stones are the same. See Scene.ground() in src/things_mock.py for the recipe I use.
- ground_top_a..f are all slightly uneven (1 px, e up to 3): `top` holds the exact line. If the ground is flat in the rules, nobody will see the one pixel.
- Also there: lamp_post_broken, pine_burning, pine_stand_char, rope_end_char, rope_knot_char, farpine_a..f, log_round_a_char.
- `slabXX_a/_b` are the halves of slabXX_crack; drawn from the whole slab they also fit, except for small chips at the edge: throw a few bit_stone.
- fall_cut / water: see `kit.water` in the json.
- Colours free for the hero: see `free_colours` in the json. 34-39 at once. 12 + 10 more after one remap of fg, bank (and sky) at load: index i -> i-1 for the listed ones. Fireflies and aurora then use every second entry of their turning range; nothing else changes.
- 09:55 I painted your LV.terrain with the kit (work/world/lv.png): it fits everywhere. Three hints: (1) cliff_end_l / _r are re-anchored: stamp them exactly on the left / right edge of a cliff OR of the cavern (x = first / last column), at the y of cliff_top; nothing has to be cut first. The cavern block needs them too, its sides are bare straight lines now. (2) NEW lintel48 and lintel96 (34 high, anchor = middle of the standing line): a free block over a passage, use one over the cracked wall instead of ground_top + ground_end, whose long sides hang into the passage. (3) please stamp the face_hi / face_lo patches on the joints (see above).
- maps: wet, char and flash for the whole sprite. hot and cold are LIGHT: apply them per pixel in ordered dither by distance to the flame or crystal (like render.light), never to a whole sprite, or it turns brown / violet all over. See work/world/states.png (rows: plain, wet, char, hot, cold).

### From the programmer, final state
Everything delivered is in the game (`playground.html`, pictures of it in work/world/pg). Done from your hints: cliff ends on the cavern, lintel48, face / cliff / cave patches, light of flames and crystals per pixel in dither. To see new artwork: `node build.cjs playground` in src/game.
Not used yet: rootball only after a felled tree with roots breaks, `bpost` rope eyes, `fall_cut` holes (the water parts by columns, the frame is drawn over it), `bank_l / _r`, `pine_burning` (fire is drawn over the plain pine), `lamp_post_broken`, `crystal_flash` is used.
Small wishes: 1. hand ropes of the bridge are drawn by code as single pixels: a `hand_rope` half strip (len 6, 1 px thick) would look better. 2. rock20_b is much wider (24) than high (18) and its body is a ball: it hovers 2 px when lying on its narrow side.
