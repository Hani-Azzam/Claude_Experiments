# Down the Moonlit River

A side-scrolling level grown out of the pixel art loop "Moonlit falls". Open `../moonlit-river-v1.html`: one file, no network, for a phone held upright or sideways and for a computer.

**Play.** Left thumb runs, right thumb jumps (hold for a higher jump). Keys: arrows or A/D, Space to jump, P or Esc to pause, M for sound. Light the lanterns, gather 40 moon petals, find 4 hidden places, reach the gate at the lake of the moon. Falling into deep water brings the fox back to its last lantern; nothing is lost.

## Files
- `../moonlit-river-v1.html` the finished game
- `level-map.png` the whole level, 4800 x 320 (`level-map-2x.png` twice as large)
- `poster.png` title picture
- `assets/` indexed pictures, palette and level data, made by `src/*.py`
- `src/` art and level; `src/game/` the game itself

## Changing the level
Everything the fox can touch is in `src/layout.py`; x grows to the right, y is the line the feet stand on (smaller = higher).

| Call | Makes |
|---|---|
| `B(x0,x1,y,kind=...)` | solid rock or ground |
| `L(x0,x1,y,kind)` / `bridge(...)` | ledge you can jump up through / rope bridge |
| `M(x0,x1,y,phase=...)` | moonlit stone: period 3 s, solid for 2.2 s; `lantern='L3'` wakes it with that lantern |
| `lily(x,y)`, `log(xa,xb,y)` | lily pad (sinks 1.3 s after landing), drifting log |
| `P((x,y),...)`, `LN(x,y,name)` | moon petals, lantern (also the checkpoint) |
| `wind.append(...)`, `water+=...` | updrafts and pressing water; deep and shallow water |

Plants, crystals and other scenery near a moved stone are placed in `src/world.py` (one function per zone).

Handy measures: a full running jump over level ground carries the fox 61 px and lifts it 38 px. Leave gaps of 14 to 28 px, and let the right end of the next platform be at least 63 px beyond the edge you jump from, or a long jump flies over it.

After a change, in `src`:

    python3 world.py            # paints the world (layers.py paints sky, hills, foreground, near bank)
    python3 build.py data       # writes assets/ (needed after every layout.py change)
    python3 build.py map        # level-map.png
    mkdir -p ../work; python3 checker.py    # proves: goal reachable, no traps, all petals reachable (2 to 5 minutes)

and in `src/game`:

    node hops.cjs               # tries every jump over deep water from every take-off point
    node plan.cjs               # new automatic run into demo.json (4 to 10 minutes)
    node build.cjs              # writes ../../index.html, a working copy that git ignores
    node test.cjs [folder]      # browser test in 12 window shapes, needs playwright
    node capture.cjs out.mp4 320 180 6 [from] [to]    # film: width, height, scale, seconds; CRF=30 sets the size, KEEP_SOUND=1 reuses the sound
    node poster.cjs             # poster.png
    node stills.cjs out.png 195 422 2 4 -1 6 16 30    # contact sheet at given seconds (-1 = title)

To release a change, copy the working `index.html` to the top folder as the next version (`moonlit-river-v2.html`). Never overwrite an older version.

`src/orig.py` takes the first screen from `../pixel-art/src/p2_falls.py`, so keep that folder.

The Python part needs numpy, scipy, Pillow and numba; the films need ffmpeg.

## Inside the game (`src/game`)
- `sim.js` rules and physics, 120 steps a second; the same input always gives the same run
- `view.js` camera, fox poses, small animals, particles, lettering, ending
- `render.js` indexed framebuffer, turning palette, lantern light
- `audio.js` all sound and the 16-bar tune, which gains a voice with every lantern
- `main.js` page, window shapes, touch, keys, clock, test hooks; `font.js` letters; `page.html` the empty page

Water, mist, aurora, stars and flames move only because ranges of the 256-colour palette turn (`assets/palette.json`). Index 255 is transparent. Layers from back to front: sky, moon, far, hills, mid, world, sprites, front, fg, and on tall upright screens bank.

## Hooks
`game.demo()` automatic run (also `moonlit-river-v1.html#demo`), `game.step(n, buttons)` stops the clock and plays n steps (1 left, 2 right, 4 jump), `game.free()` lets it run again, `game.goto(i)` lantern 0 to 7, `game.state()`, `game.layout`, `game.perf`, `game.renderAudio(lead, tail)`.
