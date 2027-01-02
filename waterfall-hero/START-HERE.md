# Start here

This folder is the whole game: code, art, tests, plans. It was made in Claude Code in the cloud. This page is for going on with it on your own computer. Everything is on the branch **`pixel-games`**.

## Just play
Double-click a page in the top folder of the repository; it opens in the browser and needs no internet.

| Page | What |
|---|---|
| `level-one-v2.html` | Level one, The Champion at the Moonlit River |
| `level-two-v1.html` | Level two, The Thief of the Greek City (first version) |
| `street-fight-v1.html` | Practice: beggar with a dagger, fire pot man, fat pirate |
| `skeleton-fight-v3.html`, `hero-moves-v3.html`, `proving-ground-v3.html` | Practice: skeletons, hero, everything that breaks |

Keys: arrows or A/D run, Space jumps (again in the air = ground slam), J sword, K throw the blade, L lift and throw, P pause, M sound.

## Change something
Needed: [Node.js](https://nodejs.org) 22 or newer, nothing else.

    cd waterfall-hero/src/game
    node build.cjs level1        # writes waterfall-hero/level-one.html
    node build.cjs level2        # level-two.html
    node build.cjs people        # people.html, the practice page for level two
    node build.cjs               # index.html (hero)
    node build.cjs monsters      # monsters.html
    node build.cjs playground    # playground.html

- Tests without a browser need only Node: `node level-test.cjs toys`, `node city-test.cjs`, `node people-test.cjs`, `node world-test.cjs quick`, `node monsters-test.cjs`. Run `world-test` alone: it also checks the speed.
- Tests with a browser (`level-two-test.cjs`, `level-page-test.cjs`, `test.cjs`) also need Playwright: in `src/game` run `npm install --no-save playwright` and `npx playwright install chromium`. Films also need ffmpeg.
- Art is painted by Python scripts in `src/*_art` (Python 3 with `pip install numpy pillow`). Only needed to change pictures.

## For Claude: where we are
Read `CLAUDE.md` in the top folder first, then `LEVEL-TWO.md`, `docs/level-two.md`, `docs/level-one.md`. The user's words in the plans are law.

**How the user likes to work**
- Plain, simple English. Short answers. No technical words without explaining them.
- They choose looks: show pictures (2 to 3 choices, a recommendation) before building new art or characters. They test on a phone and then say what feels wrong.
- Money: say what a paid service would do and cost, and wait for a yes. Everything in the game so far is made in code and costs nothing.
- No videos in the repository. Never overwrite a released page; use the next version number.
- Small teams for small fixes; the user noticed when a small fix took three hours.

**Decided**
- Hero: young human champion with laurel wreath, white tunic, blue cape; overpowered; 10 health. No punches. The thrown blade flies straight like an arrow, never spins, leaves one side of the screen and comes back from the other.
- Skeletons, beggar and fire pot man: 2 hits. Fat pirate: 3. One press of the sword gives each enemy at most one hit (`spared` in `monsters.js` and `people.js`). A slam right on them or something heavy counts as two.
- What carries the hero comes back about 8 seconds after it is broken; nothing may block the way.
- Level two: early win (second catch in the city) in about 1 of 6 tries: `TRIP2` in `thief.js`. No sea before the harbour. Ship longer than two screens.
- Awnings are a little bouncy, not too much: `UP` in `city.js`.
- An ordinary landing never shakes the ground.
- No storyline, no boss for now.

**Open**
1. Pause page, three switches to try out: third strike, sword throw, ground slam shakes (`SHAKES` in `main.js`, `T.jolt`, `T.joltThrow`, `T.joltSlam`). The user will say which stay on, and whether players keep the switches.
2. Music for level two: it still plays the night song of level one. Idea told to the user: fast and sunny in the city (plucked strings, hand drums, flute), faster when he is near the thief, wild and drum-heavy on the ship, growing with each wave.
3. Questions never answered: is the last stand of level one hard enough, are the second groups too much, does the cavern look bright enough, is the chase exciting, are the fights of level two too easy, is the ship long enough?
4. Nobody has listened to the new sounds; they were only measured.
5. Speed on a real phone is not measured; the last wave of level one is the heaviest place.
6. Level three: ideas talked about are the Labyrinth with a Minotaur who hunts the hero and smashes walls for him (the user had the same idea), Medusa's garden, the giant's kitchen. Nothing decided.
7. A real app for phones. The pages are single files with touch controls and no internet, so they can be wrapped (for example with Capacitor). `src/game/platform.js` holds everything of level two that touches the machine (sound, touch, full screen, pause when the app sleeps); level one still does this in `main.js`. Android can be built on any computer, an iPhone app needs a Mac.

**Good to know**
- `work/` is not in git: drafts, test pictures and films stayed in the cloud. Notes that mention `work/...` talk about those. The chosen pictures are in `looks/level-two-*.png`, the plan of the chase is `docs/level-two-chase-plan.md` (written before the awnings and the final numbers; the code is right where they differ).
- The rules run at 120 steps a second and must give the same result every time: no clock and no `Math.random` in rules.
- Code between `[two]` marks belongs only to level two; `build-two.cjs` explains it.
