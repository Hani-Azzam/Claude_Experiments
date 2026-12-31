# Ice dragon in flight (voxel loop)

An AI-made 3D model turned into real voxels: the mesh is skinned to a hand-built skeleton, deformed for every frame, and voxelised afresh onto one fixed grid, so cubes never rotate or slide.

| File | What |
|---|---|
| `ice-dragon.mp4` | 720x720, 30 fps, 6.4 s, seamless loop |
| `ice-dragon.gif` | 440 px version, 15 fps |
| `poster.png` | still |
| `dragon.vox` | dragon alone, wings spread (MagicaVoxel) |
| `dragon-flap.vox` | 12 frames, one full wing beat (MagicaVoxel animation) |

Loop: three beats, a banked glide with one burst of frost breath, one recovery beat, back to the start.

## Source (`src/`)

- `palette.py` all colours: 21 on the dragon, 4 for the frost breath (plus 8 for the scenery in `scenery.py`)
- `model.py` mesh to rest model: straighten spine, keep the good +X half, skin weights, palette painting, added horns, brow, teeth and claws
- `rig.py` skeleton, skinning, per-frame voxeliser, wing clean-up, hand-stamped eyes, mouth line and nostrils
- `motion.py` the performance and the camera
- `breath.py` frost breath, ice trails, motes
- `scenery.py` cloud sea and peaks, periodic along the flight axis
- `look_dev.py` sun, sky, fog
- `tracer.py`, `render.py` voxel renderer (numba, CPU)
- `final.py` render all frames, `encode.sh` video and gif, `poster.py` the still, `export_vox.py` the .vox files, `verify.py` checks

Rebuild: `python3 src/model.py && python3 src/final.py && sh src/encode.sh && python3 src/poster.py && python3 src/export_vox.py`
(about 20 to 25 minutes on 2 threads; every step is seeded, so a rebuild gives the same dragon). `raw/` holds the original model and picture and is never changed.
`src/verify.py` compares finished frames, so it needs `work/frames` from a completed `final.py` run. Show the mp4 first; the gif is a fallback with fewer colours.
