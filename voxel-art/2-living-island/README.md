# Living Island

A floating voxel island that builds itself, lives one day and folds back into its seed. Nothing is hand placed: a seed number gives the outline, terraces, water course, trees, building, sheep paths and colours.

- `index.html`: the live piece, one self-contained file (three.js r170 inlined, no network requests). Drag to turn, pinch or wheel to zoom, tap the ground for a ripple, press **New island** for another one.
- `island.mp4`, `island.gif`, `poster.png`: seed 207, one 16 second cycle with one full orbit, loops without a seam.
- `island.vox`: the finished island of seed 207 for MagicaVoxel (z up, sheep and sails snapped to the grid).
- `src/`: `generate.js` (rules), `palettes.js` (five moods, day and night light), `world.js` (packing, everything that depends on time), `shaders.js`, `main.js` (renderer, input), `worker.js` (next island off the main thread).

## Rebuild
    cd src && npm install
    node build.mjs                      # ../index.html
    node test.mjs 400                   # robustness sweep over seeds, sheep collisions included
    node live-test.mjs /tmp             # touch, scroll, reduced motion, context loss, no WebGL
    node capture.mjs /tmp/frames 207    # 480 frames, resumable. Add "0 2" and "1 2" for two processes
    sh encode.sh /tmp/frames            # mp4 and gif
    node poster.mjs && node build.mjs   # ../poster.png and the embedded still
    node vox.mjs 207                    # ../island.vox

`capture`, `shot` and `live-test` need Playwright with Chromium (set `PLAYWRIGHT` for capture and poster, or edit the path). `build.mjs` expects three.js in `../../vendor/node_modules`.

## Hooks
`window.renderAt(seconds, seed, {width, height, dpr, daz, el, zoom, next})` draws one exact instant. `next` is the seed that follows, so the sky can blend towards it. Open with `?capture` to stop the live loop. `window.islandStats()` returns draw calls, instances and the clock.

The first seed is `BEST` in `main.js`; after it every visit draws its own series of islands. Trees, meadow and sheep are laid out for the camera path (`orbit` in `generate.js`), so change them together. When the page is inside a frame or longer than the screen, vertical swipes scroll it and only horizontal swipes turn the island.
