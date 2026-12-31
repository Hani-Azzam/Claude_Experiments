# Sound of the island film

    python3 make_sound.py        # about 30 s: mix.wav, ambience.wav, effects.wav, music.wav (48 kHz, 24 bit, 60.000 s)
    python3 check_sound.py       # loudness per second, phone band, onsets against the cues, mono loss, clicks

Needs numpy, scipy, numba. Everything is synthesised, no samples. The same input gives the same files, bit for bit. All times come from `../cues.json` (moments inside an act are read out of its text) and from `../events.json`, which the picture writes about itself: path and side of the meteor, bubbles closing and popping, every sheep hop, the things that sail past the lens in slow motion, the side of each hit, the waterfall, trees, cottage and crystal. Without `events.json` it falls back to times of its own.

Before the last limiter the bass (below 170 Hz) is held down on its own, so that the booms do not push away the middle. That middle is what a phone speaker plays; `check_sound.py` prints how loud each act is in that band.

## Moving levels
- `python3 make_sound.py --set music=-2 impacts=+1.5 calm=-1` changes any fader in `LEVELS` (single sounds and the three groups) or `ACTS` (whole acts). To keep a change, edit those tables at the top of the file.
- The three stems already carry the master gain and limiter and add up to the mix exactly. Turning a stem up by more than about 0.9 dB can go over the -1.5 dB peak limit, so prefer `--set`, which runs the limiter again.
- `--solo birds,sheep --out x.wav` writes single sounds, without loudness matching.
- The mix is always matched to -15.8 LUFS and a -2.4 dB true peak (`TARGET_LUFS`, `CEILING`), so lowering one loud sound lifts the rest a little.

## Layers
| act | ambience | effects | music |
|---|---|---|---|
| calm | wind, stream of ringing bubbles, waterfall, six kinds of bird song, gulls, mill creak and sails | two sheep | seven-note motif in D (mallet and nylon string), broken chords, pad |
| omen | birds stop at 9.0, wings, slow creak | glint, bowed-glass shimmer, one asking sheep, rumble, jumping pebbles | motif freezes, D minor with a flat second |
| fall | wind | cloud tear, meteor (roar, howl, crackle) with Doppler and widening, from the side where it is seen, three soap bubbles closing, riser, both slowed almost to a stop, one heartbeat | dark pad |
| impact | none | contact crack, held breath, blast (pressure wave, body, sub with overtones, ripping rock and timber, fire), debris, steam, crystal; slow motion plays all of it slower and muffled, with heartbeats and a faint ringing, and each thing that passes the lens has its own slow whoosh (leaves, timber, a slow baa in a bubble); second blast | none |
| aftermath | thin wind, embers | debris ticks, three core pulses, each followed by a rush of cubes changing sides | lonely minor fragment, hollow fifths |
| reform | none | pull of the core, rolling gravel and grinding, a whoosh into each hit, 12 hits in six materials, the last slam | chord and tuned drum per hit; the gap between hits is cut into equal notes, so the pulse locks to the hits and speeds up |
| rebirth | grass, water, birds, wind | cooling hiss and ticks, the crystal rising, whirling leaves, a wooden pop as each tree is complete, the cottage, bubbles popping, sheep landing and bleating | motif in full with harmony, rests on D major at 58.0 to 58.5 |

The water comes in two steps: the spring breaks out at its cue, the fall starts when it goes over the edge in the picture.

Around each hit everything else ducks, and before the last slam it holds its breath. Two reverbs for the open air (near reflections, long dark sky with far echoes) and one hall for the music, all built from shaped noise.
