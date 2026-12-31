# Campfire Fox

Hand-modelled, frame-by-frame voxel animation, rendered with a small path tracer. 100 poses, 12.5 per second, 8.0 s loop.
Everything is made by the Python in `src/` (numpy, numba, scipy, Pillow, ffmpeg). No external services.

| file | what |
|---|---|
| `src/scene.py` | palette, voxel brushes, the static diorama |
| `src/action.py` | key poses, fox puppet, fire, marshmallow, smoke: `frame(t)` returns an 80 x 80 x 72 grid for pose `t` |
| `src/tracer.py` | path tracer: grid DDA, sampled light from every flame voxel, soft moon, sky, 2 bounces, plane-aware denoiser |
| `src/render.py` | camera, light levels, glow, tone mapping, command line |
| `src/export.py` | mp4, gif, poster and MagicaVoxel `.vox` |

Story by pose number: 0 toasting, 20 catches fire, 24 startle, 37 big breath, 42 puff, 47 looks at the charcoal,
61 first bite, 65 second bite, 67 chewing, 71 reaches into the bag, 83 skewers a fresh one, 94 back over the fire.

## Re-render

    cd src
    python3 render.py 0:100 ../frames --spp 10      # about 23 min on 2 threads
    python3 export.py media ../frames               # mp4, gif, poster (POSTER=pose picks another still)
    python3 export.py vox                           # fox.vox, scene.vox

Quick looks: `python3 render.py 20:40 sheet.png --size 256 --spp 2 --sheet 5` makes a contact sheet;
`--zoom WIDTH,X,Y,Z` frames a part of the grid. `NUMBA_NUM_THREADS` sets the thread count (default 2).
Change story timing in `pose()` in `action.py`; every key is `(pose number, value)`.
