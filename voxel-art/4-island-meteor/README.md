# Living Island: the meteor

A 60 second vertical film (1080x1920, 30 fps, 1800 frames). The voxel island No. 207 meets a meteor, bursts, drifts among the stars, and its own cubes slam back together into a new island. Everything is generated in code, no samples or outside assets.

- `island-meteor.mp4`: the film with sound, 1080x1920. `island-meteor-phone.mp4`: a lighter copy, 720x1280. `poster.png`: the best frame of the explosion.
- `cues.json`: the timing sheet shared by picture and sound. Both sides read their times from it.
- `events.json`: more moments for the sound (close passes, bursts, water, trees, sheep, hits with pan), measured from the film by `src/events.mjs`.
- `film.html`: the built film as one page. Open it in a browser with a graphics card to preview: space plays and stops, the arrow keys step a frame, shift + arrow a second, `?t=22` opens a moment.
- `src/`: the picture. `audio/`: the sound, with its own README, `mix.wav` and three stems.

## How it works
`window.renderFilm(t, { width, height, dpr, quality, samples, msaa })` draws the film at `t` seconds. It is a pure function of `t`: all motion is a closed formula or built once from a seeded generator, so frames can be drawn in any order by several processes.

| file | what it does |
|---|---|
| `timeline.js` | reads `cues.json`, the world clock (slow motion is one curve), light and sky per act |
| `camera.js` | one continuous camera, keys and smooth curves, kicks and shake |
| `island/` | the generator of the first piece, extended with a taller build, a crystal crown and group tags |
| `debris.js` | 31,583 cubes. Old side: rigid pieces (trees with their clod, rim slabs, mill parts, meteor splinters) that break again at the second blast. New side: one lump per hit time. Both cube clouds are halved along the same axes again and again, so each cube gets a slot near it and nothing is lost |
| `meteor.js` | the rock, its cracks and crystal heart, its path |
| `fx.js` | fire, smoke, dust and steam poured into a voxel grid, trail, clouds, sparks, embers, lights |
| `actors.js` | sheep and their bubbles, gulls, mill sails, where the sheep land |
| `shaders.js`, `post.js` | the island's cube shader in linear light, sky, sprites; bloom, shock wave, tone curve |
| `film.js` | puts it together, 4 to 16 sub-frames for motion blur, `window.filmEvents()` |

## Rebuild
    cd src && npm install
    node build.mjs                                   # ../film.html
    node events.mjs                                  # ../events.json
    node sheet.cjs out.png 6 270 19:20.6:0.1         # contact sheet of any moments

## Render
Three processes, resumable (existing frames are skipped, so run the same line again after a stop):

    cd src
    for i in 0 1 2; do node capture.mjs ../work/final --size 1080x1920 --part $i --parts 3 & done; wait
    (cd ../audio && python3 make_sound.py)           # only after a change: reads ../cues.json and ../events.json
    sh deliver.sh ../work/final                      # both films, picture and sound joined

Check the result:

    python3 flash_check.py ../island-meteor.mp4      # large flashes per second, sudden jumps, repeated frames
    python3 sync_check.py ../island-meteor.mp4       # each blow: when it is seen, when it is heard
    python3 ../audio/check_sound.py                  # loudness, phone band, onsets

`capture.mjs` also takes `--from` and `--to` (seconds) and `--quality` (0.5 halves the sub-frames). It needs Playwright with Chromium; set `PLAYWRIGHT` to its path if `require('playwright')` does not find it. `build.mjs` expects three.js in `../../vendor/node_modules`. The sound needs numpy, scipy and numba.
Measured on 4 cores with software WebGL, three processes at once: about 51 minutes for all 1800 frames at 1080x1920 (2.5 s per frame per process in the calm part, 8 to 10 s around the explosion, 6 s on average over the rest), 4.9 GB of PNG, and 6 to 8 minutes for `deliver.sh`. The sound takes about 40 seconds. `work/` can be deleted afterwards.
