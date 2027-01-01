# Scenery of level one

`python3 make.py` (8 s) paints every piece and writes `assets/level1.png` + `level1.json`, same form as `things.json`. Palette and turning colour ranges are those of the river level, nothing added.

| File | |
|---|---|
| `tools.py` | canvas, cutting, registering; uses the brushes of `paint.py`, `world.py`, `things_core.py`, `things_kit.py` |
| `zone1.py` .. `zone6.py`, `common.py` | the pieces; each `piece(name, picture, ax, ay, ...)` |
| `make.py` | packs and checks the colours |
| `look.py out.png zone names..` | pieces enlarged in the colours of a zone |
| `mock.py`, `scenes.py [1..6]` | complete pictures from the finished sheets in the order the game draws them: `work/level/mock-zoneN.png` and `scenes.json` (every place) |
| `view-patch.cjs <things-view.js>` | the additions the game needs, see below. Stops with a message when a place in the code has changed |

`zone1.py` runs the program of the original picture (`../../../pixel-art/src/p2_falls.py`) step by step and keeps the pixels of each step, so cliff, fall, foam and glitter are the very ones everybody knows. Keep that folder.

## Into the game (done for level one; `things-view.js` already has the additions)
1. `build.cjs`: pack `level1` like `things`, and `LEVELART = level1.json`.
2. `main.js`, before `paintWorld`: `addThings(SPRITES, pic('level1'), LEVELART)`.
3. `node view-patch.cjs ../game/things-view.js`:
   - `LV.falls: { x0, x1, y0, y1, art: 'op_fall', foot: 'op_foot', dim: 1 }`: the fall has a picture of its own, still parts around sword and hero, ground stands in front of it. `foot: ''` = no foam.
   - `LV.pools: { ..., through: 1 }`: water is seen wherever no ground is painted, also under and in front of a bank (op_bank, rstone, foot_*).
   - a name with `~dim` (`'gf_sheet_a~dim'` in LV.far) is stamped in the shade. Falling water he does not walk through belongs in LV.far, or it parts behind every fight.
   - the mask of the ground no longer has holes where ground and backdrop share a colour.
4. Far layers are made for 4800 px: a longer level needs the camera scaled for them.

## Rules of the look
- Backdrop: `FARTHER` in `zone6.py` and the MID, FAR colours. No bright edge, no bright moss.
- What looks breakable must be a thing. `heart_far` is dull for that reason; `crystal_great` is the one to burst.
- Behind fights: dark rock, haze, shade or `~dim` water, 50 px above the ground. Bones need at least 3 : 1 against the mean of what is behind them.
- Never flip a piece.
