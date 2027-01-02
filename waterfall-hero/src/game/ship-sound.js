/* The ship, the chase and the sea, sound: made from oscillators and noise. shipSounds(Z) is called once by two-sound.js with the instruments of audio.js. What sounds all the time: waves, wood that creaks, oars */
function shipSounds(Z) {
  const { ctx, on, sfx, blow, amb, pan, osc, hiss, whoosh, sink, steel, bell, bits, loop, F, white, rnd, chordAt } = Z;
  const side = (e, v = 1) => { if (!e || e.pan === undefined) return blow; const g = ctx.createGain(); g.gain.value = v * Math.max(.08, 1 - 1.7 * (e.far || 0)); g.connect(pan(e.pan, blow)); return g; };
  const creak = (t, v, p, f = 150) => { const o = osc('sawtooth', f, t, .5, v * .12, p, .08); o.frequency.linearRampToValueAtTime(f * 1.35, t + .2); o.frequency.linearRampToValueAtTime(f * .9, t + .45); hiss(t, .4, v * .03, 'bandpass', 700, 1100, 6, p, .1); };
  const crash = (t, v, p) => { bits.wood && bits.wood(t, v, .7, p); sink(120, 38, t, .3, .26 * v, p); hiss(t, .22, .2 * v, 'bandpass', 900, 300, .7, p, .002); for (let i = 0; i < 5; i++) { const q = t + .05 + i * .06 + rnd() * .03; osc('triangle', 150 + rnd() * 160, q, .1, .1 * v, p, .002); hiss(q, .03, .08 * v, 'bandpass', 1300, 600, 1.2, p, .001); } };
  const rope = (t, v, p) => { osc('triangle', 210, t, .25, .12 * v, p, .001).frequency.exponentialRampToValueAtTime(90, t + .2); hiss(t, .05, .14 * v, 'highpass', 2600, 1800, .8, p, .001); whoosh(t + .03, .3, .12 * v, 400, 1700, .9, p); };
  const horn = (t, m, d, v) => { for (const k of [1, 1.5, 2]) { const o = osc('sawtooth', 110 * 2 ** (m / 12) * k, t, d, v / k, sfx, .06); o.detune.value = k * 4; } };
  Object.assign(on, {
    coin: (t, e) => { const p = side(e, .7), f = 2100 * (1 + .12 * ((e.n || 0) % 5)); osc('sine', f, t, .18, .05, p, .001); osc('sine', f * 1.5, t + .04, .2, .04, p, .001); },
    trick: (t, e) => whoosh(t, .2, .1, 400, 1500, .9, side(e, .8)), jarthrow: (t, e) => whoosh(t, .22, .14, 500, 2000, 1, side(e)), jarhit: (t, e) => { bits.stone(t, .8, 1.5, blow); osc('sine', 620, t, .2, .1, blow, .001).frequency.exponentialRampToValueAtTime(300, t + .16); },
    tangle: (t, e) => hiss(t, .5, .14, 'bandpass', 700, 2200, .7, blow, .04), flybreak: (t, e) => e.kind === 'jar' ? bits.stone(t, .6, 1.5, side(e, .9)) : hiss(t, .2, .1, 'bandpass', 900, 2400, .8, side(e), .01), pilebreak: (t, e) => crash(t, .6, side(e)),
    leap: (t, e) => whoosh(t, .2, .09, 500, 1700, .9, side(e)), thiefland: (t, e) => { sink(120, 50, t, .1, .1, side(e)); }, dodge: (t, e) => { const p = side(e, .8); whoosh(t, .16, .08, 800, 2400, 1, p); },
    whistle: (t, e) => { const p = side(e, 1.1); for (const [d, a, b] of [[0, 1500, 2500], [.22, 1700, 2900]]) { const o = osc('sine', a, t + d, .2, .07, p, .01); o.frequency.exponentialRampToValueAtTime(b, t + d + .12); } },
    shipaway: t => { crash(t + .35, .7, blow); hiss(t + .5, .7, .2, 'bandpass', 900, 2200, .6, blow, .05); creak(t + .3, 1, blow, 110); },
    wave: (t, e) => { horn(t, [0, 2, 5][e.n - 1], .5, .05); horn(t + .42, [7, 9, 12][e.n - 1], .9, .055); }, waveover: t => [0, 1, 2].forEach(i => bell(chordAt(t)[1 + i], t + .1 * i, .05, 1.5, sfx)),
    heaptip: (t, e) => { creak(t, 1.2, side(e, 1.1), 130); crash(t + .36, 1, side(e, 1.1)); }, heapcrack: (t, e) => { sink(140, 50, t, .14, .2, side(e)); hiss(t, .06, .16, 'bandpass', 1200, 500, 1, side(e), .001); }, heapfall: (t, e) => crash(t, e.burst ? 1.4 : 1.1, side(e, 1.15)),
    netcut: (t, e) => rope(t, 1, side(e)), netfall: (t, e) => { crash(t, 1.2, side(e, 1.1)); for (let i = 0; i < 6; i++) osc('sine', 2200 + rnd() * 1200, t + .08 + i * .05, .14, .04, side(e), .001); },
    overboard: (t, e) => hiss(t + .05, .3, .05, 'bandpass', 900, 1900, .6, side(e, .7), .02),
    sailloose: (t, e) => rope(t, 1.1, side(e)), sweep: (t, e) => { whoosh(t - .05, .5, .3, 180, 900, .6, side(e, 1.2)); hiss(t, .5, .16, 'bandpass', 500, 1500, .6, side(e), .1); }, sailback: (t, e) => creak(t, .6, side(e, .6), 170),
    doorthump: (t, e) => { sink(70, 30, t, .4, .5, side(e, 1.3)); hiss(t, .1, .1, 'lowpass', 300, 120, .8, side(e), .002); creak(t + .06, .5, side(e), 90); }, doorburst: (t, e) => { crash(t, 1.5, side(e, 1.2)); crash(t + .12, .8, side(e)); steel(330, t + .03, .05, .6, side(e)); }
  });
  /* the sea: two slow waves of noise, as loud as she is near; wood creaks now and then */
  const gains = [], hush = F('bandpass', 480, .5); let next = 0, was = 0; { const s = ctx.createBufferSource(); s.buffer = white; s.loop = true; const g = ctx.createGain(), l = ctx.createOscillator(), d = ctx.createGain(); g.gain.value = 0; l.frequency.value = .16; d.gain.value = .35; const m = ctx.createGain(); m.gain.value = .65; l.connect(d); d.connect(m.gain); s.connect(hush); hush.connect(m); m.connect(g); g.connect(amb); s.start(); l.start(); gains.push(g); }
  return { setAmb(a, t) { const v = a.sea || 0; gains[0].gain.setTargetAtTime(v * .16, t, .6); if (v > .7 && t > next) { if (next) creak(t + .05, .25 + rnd() * .2, amb, 90 + rnd() * 80); next = t + 3.5 + rnd() * 5; } } };
}
if (typeof module !== 'undefined') module.exports = { shipSounds };
