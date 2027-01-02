/* Level two, the sounds of the city: cloth, stone, oil, water, birds. Called once by two-sound.js with the instruments of audio.js. */
function citySounds(Z) {
  const { on, sfx, blow, amb, osc, hiss, whoosh, sink, kal, bell, F, G, loop, white, brown, rnd } = Z, v = (a, b) => a + (b - a) * rnd();
  const thump = (t, f, g, d = .2) => sink(f * 2.4, f, t, d, g), crackle = (t, n, span, g) => { for (let i = 0; i < n; i++) hiss(t + span * rnd(), .03, g * v(.5, 1), 'bandpass', v(900, 3200), v(500, 1500), 1.6, sfx); };
  const note = (f0, f1, t, d, g, type = 'triangle') => { const o = osc(type, f0, t, d, g, sfx); if (o && o.frequency) o.frequency.exponentialRampToValueAtTime(f1, t + d); };
  Object.assign(on, {
    rip: t => hiss(t, .09, .12, 'bandpass', 2400, 1100, 1.1, sfx), clothfall: t => { whoosh(t, .34, .2, 300, 900, .8); thump(t + .28, 52, .12); }, washfall: t => whoosh(t, .4, .16, 500, 1700, .8),
    topple: (t, e) => { hiss(t, .5, .16, 'lowpass', 260, 90, .9, blow); if (e.kind === 'rack') crackle(t, 5, .3, .07); }, crash: t => { thump(t, 40, .34, .4); hiss(t, .4, .22, 'lowpass', 900, 160, .8, blow); for (let i = 0; i < 4; i++) thump(t + .08 + i * .09, v(60, 110), .1, .1); },
    citybreak: (t, e) => { const m = e.material, big = /kiln|gate|dove/.test(e.kind); thump(t, big ? 44 : 78, big ? .3 : .16); if (m === 'clay') { crackle(t, 9, .2, .13); [0, 1, 2].forEach(i => kal(v(86, 97), t + .03 + i * .05, .05, sfx)); } else if (m === 'wood') { hiss(t, .1, .2, 'bandpass', 900, 380, 1.3, blow); crackle(t + .03, 6, .22, .09); } else { hiss(t, .3, .2, 'lowpass', 1200, 240, .8, blow); crackle(t, 8, .34, .08); } },
    chips: (t, e) => e.material === 'stone' ? hiss(t, .06, .14, 'bandpass', 2600, 1400, 1.5, blow) : hiss(t, .07, .14, 'bandpass', 1000, 500, 1.4, blow), pour: (t, e) => { hiss(t, .5, .13, 'bandpass', e.k === 'oil' ? 520 : 1300, e.k === 'oil' ? 260 : 700, 1.2, sfx); }, oilfire: t => { whoosh(t, .5, .26, 180, 900, .7); hiss(t + .1, .7, .1, 'lowpass', 700, 200, .6, sfx); },
    sparks: t => { hiss(t, .1, .1, 'highpass', 3200, 5200, .8, sfx); thump(t, 90, .14, .1); }, dyesplash: (t, e) => { hiss(t, .18 + .2 * e.v, .1 + .16 * e.v, 'bandpass', 1100, 420, .9, blow); thump(t, 120, .06 + .1 * e.v, .14); }, flock: t => { for (let i = 0; i < 16; i++) hiss(t + i * .045 + .02 * rnd(), .04, .09 * (1 - i / 20), 'bandpass', v(700, 1500), v(400, 700), 1.6, sfx); },
    gateshut: t => { for (let i = 0; i < 6; i++) hiss(t + i * .03, .03, .1, 'bandpass', 2000, 900, 2, sfx); }, gatedown: t => { thump(t, 42, .36, .4); hiss(t, .2, .2, 'bandpass', 500, 200, 1, blow); kal(51, t, .08, sfx); }, gatecrack: t => { thump(t, 70, .26, .16); hiss(t, .09, .2, 'bandpass', 800, 320, 1.4, blow); }, gateopen: (t, e) => { if (e.how === 'up') { for (let i = 0; i < 8; i++) hiss(t + i * .07, .04, .1, 'bandpass', 900, 1700, 2, sfx); } },
    spring: (t, e) => { if (e.up) { note(150, 420, t, .2, .16); whoosh(t, .2, .1, 400, 1400, 1); } else hiss(t, .1, .07, 'lowpass', 600, 260, .8, sfx); }, carpet: t => whoosh(t, .36, .2, 260, 800, .8), tight: t => { note(190, 170, t, .3, .14, 'sawtooth'); hiss(t, .05, .1, 'bandpass', 1500, 800, 2, sfx); },
    bark: t => { for (const d of [0, .17]) { note(330, 170, t + d, .09, .2, 'sawtooth'); hiss(t + d, .07, .09, 'bandpass', 900, 500, 1.4, sfx); } }, cluck: t => { for (let i = 0; i < 4; i++) note(v(620, 760), v(420, 480), t + i * .075, .05, .07, 'square'); }
  });
  /* a fountain and a fire close by */
  const wg = G(0, amb), wf = F('bandpass', 1500, .7, wg), fg = G(0, amb), ff = F('lowpass', 620, .7, fg); loop(white, wf, .8); loop(brown, ff, 1.2);
  return { setAmb(a, t) { wg.gain.setTargetAtTime(.05 * (a.cityWater || 0), t, .3); fg.gain.setTargetAtTime(.16 * (a.cityFire || 0), t, .3); } };
}
if (typeof module !== 'undefined') module.exports = { citySounds };
