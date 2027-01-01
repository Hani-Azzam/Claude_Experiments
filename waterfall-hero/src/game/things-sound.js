/* How the living world sounds. Everything is made here from oscillators and noise: no recordings. The names are the events of things.js and grab.js.
   A blow has three parts, as in nature: the thump of the weight, the voice of the material, and the crumbs afterwards. Weight w runs from 0 (a jar) to
   1 (the biggest rock): heavy is lower, longer and rougher. Crystals sing notes of the chord that the tune is playing at that moment.
   A limit keeps heaps of falling stones clear: each kind of sound has its own shortest gap, and together they share a purse of loudness. */
const VOICES = { PURSE: 11, REFILL: 26, GAP: { clank: .05, thud: .035, ring: .05, crumble: .07, scrape: .2, hit: .02, smash: .03, crack: .05, grit: .12, needles: .08, rustle: .1, cut: .05, kick: .05, knock: .06, ignite: .09, quench: .1, flee: .09, skim: .07, part: .1, boing: .05, bonk: .06, tramp: .1, plunge: .04, skip: .05, creak: .15, plank: .03, charred: .1 } };
const weightSound = m => Math.max(0, Math.min(1, Math.sqrt((m || 200) / 2200)));

function makeThingsSound(Z) {
  const { ctx, rnd, osc, hiss, whoosh, sink, steel, kal, bell, pan, G, F, loop, white, brown, buf, bits, blow, chordAt, hz, hall } = Z, world = G(.8, blow), r = (a, b) => a + (b - a) * rnd(), last = {}; let purse = VOICES.PURSE, at = 0;

  /* ---- voices ---- */
  /* a struck body: a few tones that do not fit together, each dying at its own speed */
  const TONES = { stone: [1, 1.47, 2.13, 2.9], wood: [1, 2.57, 4.2], clay: [1, 1.83, 2.71, 3.9], metal: [1, 1.51, 2.76, 4.1] };
  function struck(kind, t, f, v, d, p) { TONES[kind].forEach((k, i) => osc(kind === 'wood' ? 'triangle' : 'sine', f * k * r(.985, 1.015), t, d / (1 + i * .7), v / (1 + i * .8), p, .001)); }
  const clack = (t, v, f, d, p, q = 2.2) => hiss(t, d, v, 'bandpass', f, f * .55, q, p, .001);
  const crumbs = (t, n, span, v, f0, f1, p) => { for (let i = 0; i < n; i++) { const u = Math.pow((i + rnd()) / n, 1.5); hiss(t + u * span, .012 + .02 * rnd(), v * (1 - u * .8) * r(.5, 1), 'bandpass', r(f0, f1), f0, 4, p, .001); } };
  /* the weight itself. A phone plays nothing below about 200 Hz, so the deep tone is only a third of it: the rest is its octaves and the burst of air and earth */
  const thump = (t, w, v, p) => { const f = 150 - 66 * w, d = .1 + .2 * w; sink(f, f * .42, t, d, v * .55, p); osc('triangle', f * 2.9, t, d * .8, v * .5, p, .002).frequency.exponentialRampToValueAtTime(f * 1.25, t + d * .7); osc('triangle', f * 4.6, t, d * .4, v * .22, p, .001).frequency.exponentialRampToValueAtTime(f * 2, t + d * .4); hiss(t, .05 + .2 * w, v * 1.5, 'bandpass', 620 - 260 * w, 210, .7, p, .002); };
  const quake = (t, d, v, p) => { sink(70, 34, t, d, v * .5, p); hiss(t, d * 1.5, v * 1.5, 'bandpass', 420, 150, .6, p, .02); hiss(t + .03, d * 1.7, v * .6, 'lowpass', 900, 240, .6, p, .04); };
  const VOICE = {
    stone: (t, w, v, p) => { struck('stone', t, 760 - 420 * w, .1 * v, .05 + .06 * w, p); clack(t, .3 * v, 2400 - 1300 * w, .03 + .04 * w, p, 1.5); },
    soil: (t, w, v, p) => { hiss(t, .09 + .08 * w, .2 * v, 'lowpass', 620 - 300 * w, 160, .7, p); crumbs(t + .03, 4, .16, .05 * v, 500, 1300, p); },
    wood: (t, w, v, p) => { struck('wood', t, 330 - 190 * w, .12 * v, .07 + .08 * w, p); clack(t, .1 * v, 1500 - 600 * w, .022, p, 1.4); },
    clay: (t, w, v, p) => { struck('clay', t, r(760, 980) - 300 * w, .06 * v, .07, p); clack(t, .09 * v, 2600, .015, p); },
    metal: (t, w, v, p) => { struck('metal', t, r(820, 960), .045 * v, .38, p); clack(t, .1 * v, 4200, .02, p); },
    crystal: (t, w, v, p) => note(t, Math.floor(r(0, 5)), .05 * v, p), leaf: (t, w, v, p) => hiss(t, .12, .09 * v, 'bandpass', 2600, 1300, .8, p), rope: (t, w, v, p) => hiss(t, .05, .1 * v, 'bandpass', 900, 500, 1, p), flesh: () => {}
  };
  const voice = m => VOICE[m] || (m === 'moss' ? VOICE.soil : VOICE.stone);
  /* crystal: the n-th tone of the chord of this moment, one or two octaves up */
  function note(t, n, v, p, d = 1.5) { const c = chordAt(t), m = c[1 + n % 4] + 12 * (1 + (n >> 2) % 2) + 12; bell(m, t, v, d, p); osc('sine', hz(m) * 1.004, t, d * .7, v * .4, p, .002); }
  /* many small breaks in a row, faster and faster or slower and slower */
  const splinter = (t, n, span, v, p, f = 1900, bend = 1) => { for (let i = 0; i < n; i++) { const u = Math.pow((i + .6 * rnd()) / n, bend), q = t + u * span; clack(q, v * r(.5, 1.1), f * r(.6, 1.5), .012 + .012 * rnd(), p, 1.6); osc('triangle', r(150, 420), q, .03, v * .4, p, .001); } };
  /* wood or rope under load: a note that sticks and slips */
  function creak(t, d, v, f, p) { const o = ctx.createOscillator(), b = F('bandpass', f * 9, 5), g = ctx.createGain(); o.type = 'sawtooth'; const n = Math.round(d * 26); for (let i = 0; i <= n; i++) o.frequency.setValueAtTime(f * r(.82, 1.2) * (1 + .5 * i / n), t + d * i / n); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + d * .25); g.gain.linearRampToValueAtTime(0, t + d); o.connect(b); b.connect(g); g.connect(p); o.start(t); o.stop(t + d + .02); }
  /* earth and stone moaning under a pull */
  function groan(t, d, w, v, p) { const o = ctx.createOscillator(), o2 = ctx.createOscillator(), b = F('lowpass', 260, 2), g = ctx.createGain(), f = 96 - 34 * w; o.type = 'sawtooth'; o2.type = 'triangle'; for (const [q, k] of [[o, 1], [o2, 1.52]]) { q.frequency.setValueAtTime(f * k * .8, t); q.frequency.linearRampToValueAtTime(f * k * 1.5, t + d); q.connect(b); } b.frequency.setValueAtTime(300, t); b.frequency.linearRampToValueAtTime(1100, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + d * .8); g.gain.linearRampToValueAtTime(0, t + d + .04); b.connect(g); g.connect(p); for (const q of [o, o2]) { q.start(t); q.stop(t + d + .06); } }
  const bubble = (t, v, f, p) => osc('sine', f, t, .1, v, p, .003).frequency.exponentialRampToValueAtTime(f * 2.1, t + .08);

  /* ---- what the shared 'hit' of the sword lacks ---- */
  bits.clay = (t, v, k, p) => VOICE.clay(t, .1, v * 1.5, p); bits.rope = (t, v, k, p) => { hiss(t, .05, .12 * v, 'bandpass', 1300 * k, 600, 1.2, p); osc('triangle', 210 * k, t, .09, .05 * v, p, .001); }; bits.soil = (t, v, k, p) => VOICE.soil(t, .4, v, p);

  /* ---- events ---- */
  const on = {
    thud(t, e, p) { const w = weightSound(e.m), q = Math.min(1, e.v / 420), v = Math.min(1.3, (.16 + 1.1 * q * q) * (.5 + .8 * w)); if (v < .06) return; thump(t, w, .2 * v * (.35 + w), p); voice(e.material)(t, w, v, p); if (e.on && e.on !== e.material) voice(e.on)(t + .004, w, v * .55, p); if (w > .5 && q > .5) { crumbs(t + .06, 7, .5, .05 * v, 500, 1900, p); quake(t + .02, .4, .16 * v, p); } },
    crack(t, e, p) { const wood = e.material === 'wood'; if (e.material === 'crystal') { note(t, 3, .03, p, .5); hiss(t, .05, .1, 'highpass', 5200, 3800, .7, p, .001); return; } splinter(t, wood ? 6 : 4, wood ? .12 : .08, .14, p, wood ? 1500 : 2500, .8); if (e.material === 'clay') VOICE.clay(t, 0, .7, p); },
    smash(t, e, p) {
      const size = Math.max(e.w || 10, e.h || 10), w = Math.min(1, size / 48), m = e.material; thump(t, w, .12 + .16 * w, p);
      if (m === 'clay') { for (let i = 0; i < 7; i++) struck('clay', t + .004 + i * .018 + rnd() * .02, r(900, 2300), .045 * (1 - i * .09), .05, p); hiss(t, .07, .2, 'highpass', 2600, 1600, .7, p, .001); crumbs(t + .05, 6, .28, .07, 1800, 4200, p); return; }
      if (m === 'crystal') { hiss(t, .05, .12, 'highpass', 5600, 3600, .7, p, .001); return; }
      if (m === 'metal') { struck('metal', t, 540, .09, .6, p); hiss(t, .06, .18, 'highpass', 3600, 2400, .7, p, .001); crumbs(t + .04, 5, .3, .06, 2600, 5200, p); return; }
      if (m === 'wood') { splinter(t, 7 + Math.round(6 * w), .1 + .14 * w, .3, p, 1700 - 500 * w, .7); struck('wood', t, 210 - 90 * w, .15, .12, p); return; }
      if (m === 'leaf') { hiss(t, .2, .2, 'lowpass', 1100, 300, .7, p); sink(190, 70, t, .12, .1, p); return; }
      clack(t, .3, 1900 - 1000 * w, .07 + .06 * w, p, 1.1); hiss(t, .2 + .3 * w, .2, 'bandpass', 900 - 400 * w, 220, .7, p, .002); struck('stone', t, 330 - 170 * w, .08, .12, p); crumbs(t + .05, 7 + Math.round(11 * w), .35 + .6 * w, .17, 420, 2100 - 700 * w, p); if (w > .5) quake(t + .01, .4, .2 * w, p);
    },
    strain(t, e, p) { const d = .17 + .28 * (e.w || .3); if (/raft|lamp|spike|glow/.test(e.kind || '')) { creak(t, d, .16, 52, p); return; } groan(t, d, e.w || .3, .11 + .1 * (e.w || 0), p); splinter(t + d * .3, 7, d * .8, .07, p, 700, .55); crumbs(t, 9, d * 1.1, .07, 300, 1100, p); },
    pulled(t, e, p) { const s = Math.min(1, (e.size || 12) / 34), o = osc('sine', 74, t, .1 + .05 * s, .3, p, .002); o.frequency.exponentialRampToValueAtTime(260 - 90 * s, t + .07); hiss(t, .1, .28, 'lowpass', 900, 200, .8, p, .001); thump(t + .035, s, .16 + .12 * s, p); crumbs(t + .12, 8 + Math.round(12 * s), .5 + .5 * s, .2, 260, 1000, p); hiss(t + .02, .35 + .3 * s, .09, 'lowpass', 420, 120, .7, p, .03); },
    lift(t, e, p) { const w = e.w || 0; whoosh(t, .2 + .14 * w, .12 + .06 * w, 260 - 90 * w, 1200 - 500 * w, .9, p); voice(e.material)(t, w, .35, p); },
    hurl(t, e, p) { const w = e.w || 0, flat = /slab|half|raft|board|trunk|pulled|log/.test(e.kind || ''); whoosh(t, .26 + .2 * w, .26 + .12 * w, 420 - 240 * w, 2300 - 1500 * w, .9, p); whoosh(t + .02, .36 + .24 * w, .16, 150, 560 - 180 * w, .8, p); sink(150 - 50 * w, 50, t, .12 + .1 * w, .1 + .08 * w, p); if (flat) for (let i = 0; i < 4; i++) whoosh(t + .07 + i * .075, .07, .11 - i * .018, 300, 950, 1.3, p); },      // a flat thing flutters in the air
    setdown(t, e, p) { const w = e.w || 0; thump(t, w, .08 + .12 * w, p); voice(e.material)(t, w, .5, p); VOICE.soil(t + .01, w, .4, p); crumbs(t + .09, 3, .2, .035, 600, 1500, p); },
    bash(t, e, p) { const w = e.w || 0; thump(t, .35 + .65 * w, .26 + .12 * w, p); voice(e.material)(t, w, 1.25, p); VOICE.soil(t, w, .9, p); crumbs(t + .06, 8, .4 + .3 * w, .08, 300, 1500, p); if (w > .4) quake(t, .55, .3 * w, p); },
    shock(t, e, p) { const v = e.v || .5; quake(t, .3 + .35 * v, .34 * v, p); crumbs(t + .12, 6, .5, .04 * v, 500, 1600, p); },
    bonk(t, e, p) { voice(e.material)(t, .25, .9, p); osc('sine', 410, t, .09, .07, p, .001).frequency.exponentialRampToValueAtTime(250, t + .08); }, slip: (t, e, p) => on.bonk(t, e, p),
    clank(t, e, p) { const k = Math.min(1, e.power / 3); struck('metal', t, r(1250, 1500) - 300 * k, .05 + .02 * k, .16 + .1 * k, p); clack(t, .2 + .12 * k, 2600 - 900 * k, .03 + .03 * k, p, 1.5); VOICE.stone(t + .003, .25 + .5 * k, .5 + .4 * k, p); crumbs(t + .05, 4 + Math.round(5 * k), .3, .06 + .04 * k, 900, 2600, p); if (k > .9) thump(t, .5, .14, p); },
    nothing: (t, e, p) => whoosh(t, .12, .05, 500, 1300, 1, p), noroom: (t, e, p) => { for (const q of [0, .09]) osc('triangle', 150, t + q, .07, .09, p, .002); },
    grit: (t, e, p) => crumbs(t, 7, .35, .05, 1400, 3600, p), crumble: (t, e, p) => crumbs(t, 5, .22, .05, e.material === 'crystal' ? 3800 : 900, e.material === 'crystal' ? 7000 : 2200, p), charred: (t, e, p) => { splinter(t, 6, .3, .06, p, 2600, .8); hiss(t, .5, .06, 'bandpass', 1800, 700, .7, p, .03); },
    kick: (t, e, p) => voice(e.material)(t, .05, .25, p), knock: (t, e, p) => voice(e.material)(t, .2, .8, p), tramp: (t, e, p) => { thump(t, e.w, .1 * e.w, p); VOICE.soil(t, e.w, .3 * e.w, p); },
    scrape: (t, e, p) => hiss(t, .12, .035 + .05 * weightSound(e.m), 'bandpass', 620, 380, 2, p, .02),
    creak: (t, e, p) => creak(t, .28, .2 * (e.v || .6), 58, p), plank(t, e, p) { splinter(t, 4, .05, .18, p, 1700, .8); struck('wood', t, 300, .12, .09, p); },
    cutrope(t, e, p) { if (e.kind === 'chain') { for (let i = 0; i < 5; i++) struck('metal', t + i * .03 + rnd() * .02, r(1300, 2100), .035, .12, p); return; } if (e.kind === 'vine') { hiss(t, .08, .11, 'bandpass', 2400, 1200, 1, p); return; } hiss(t, .03, .24, 'highpass', 2500, 1500, .7, p, .001); osc('triangle', 330, t, .22, .13, p, .001).frequency.exponentialRampToValueAtTime(84, t + .16); osc('sine', 660, t, .12, .04, p, .001).frequency.exponentialRampToValueAtTime(170, t + .1); },
    felled(t, e, p) { splinter(t, 13, .5, .19, p, 1300, 1.7); creak(t, .55, .2, 44, p); whoosh(t + .2, .6, .12, 500, 2400, .6, p); },
    needles: (t, e, p) => { for (let i = 0; i < 3; i++) hiss(t + i * .05, .12, .035 + .012 * (e.n || 1), 'bandpass', r(3000, 4600), 2200, .8, p, .02); }, rustle: (t, e, p) => hiss(t, .18, .05, 'bandpass', r(2600, 3800), 1900, .8, p, .04), cut: (t, e, p) => hiss(t, .05, .075, 'bandpass', r(3600, 5200), 2600, 1.2, p, .002),
    ring: (t, e, p) => { const v = .02 + .035 * (e.v || .5); note(t, e.n || 0, v, p, 1 + (e.v || .5)); if ((e.v || 0) > .7) note(t + .07, (e.n || 0) + 2, v * .6, p, 1.6); },
    snap: (t, e, p) => { hiss(t, .03, .2, 'highpass', 4200, 3000, .7, p, .001); note(t, 5, .05, p, .7); },
    shatter(t, e, p) { hiss(t, .09, .22, 'highpass', 4800, 3000, .7, p, .001); hiss(t + .02, .5, .07, 'highpass', 6800, 5200, .7, p, .01); for (let i = 0; i < 9; i++) note(t + i * .038 + rnd() * .02, (i * 3 + 1) % 8, .05 - i * .004, p, 1.1 + .1 * i); sink(150, 60, t, .14, .12, p); },
    boing(t, e, p) { const v = .5 + .5 * (e.v || .5), c = chordAt(t), f = hz(c[1]); const o = osc('sine', f * .6, t, .34, .2 * v, p, .006); o.frequency.exponentialRampToValueAtTime(f * 1.5, t + .07); o.frequency.exponentialRampToValueAtTime(f, t + .22); osc('triangle', f * 2, t + .03, .16, .04 * v, p, .004); hiss(t, .06, .1 * v, 'lowpass', 600, 260, .7, p); },
    plunge(t, e, p) {
      const w = weightSound(e.m), f = Math.min(1, (e.v || 60) * Math.sqrt(Math.max(e.m || 30, 30) / 250) / 560); hiss(t, .12 + .4 * f, .08 + .26 * f, 'bandpass', 1500 - 800 * f, 2200 - 900 * f, .6, p, .003); if (f > .2) { const o = osc('sine', 230 - 110 * w, t + .02, .2 + .2 * f, .24 * f, p, .008); o.frequency.exponentialRampToValueAtTime(52, t + .16); hiss(t, .35 * f + .1, .2 * f, 'lowpass', 420, 110, .7, p); }
      for (let i = 0; i < 3 + 7 * f; i++) bubble(t + .1 + rnd() * (.15 + .6 * f), .02 + .03 * rnd(), r(280, 760), p); if (f > .3) { bubble(t + .2 + .08 * f, .12 * f, 150, p); hiss(t + .3, .7, .05 * f, 'highpass', 3000, 2000, .6, p, .1); }      // the hole closes, then the drops come down
    },
    skip: (t, e, p) => { clack(t, .16, 2400, .03, p, 1.2); bubble(t + .01, .07, 520 + 90 * (e.n || 0), p); hiss(t, .14, .08, 'bandpass', 1500, 2400, .8, p); }, skim: (t, e, p) => { const b = e.move === 'blade'; hiss(t, b ? .1 : .22, b ? .07 : .13, 'bandpass', 1300, 2900, .8, p, .01); if (!b) for (let i = 0; i < 3; i++) bubble(t + .06 + i * .05, .025, r(400, 800), p); },
    part: (t, e, p) => { const k = e.power ? 1 : .4; hiss(t, .3, .2 * k, 'bandpass', 2400, 480, .7, p, .02); hiss(t + .26, .3, .12 * k, 'bandpass', 600, 1900, .7, p, .08); },
    quench: (t, e, p) => { hiss(t, .75, .15, 'highpass', 5200, 2200, .7, p, .012); hiss(t, .3, .07, 'bandpass', 1300, 700, .8, p, .02); }, ignite: (t, e, p) => { hiss(t, .24, .15, 'lowpass', 240, 1000, .7, p, .05); splinter(t + .05, 4, .2, .05, p, 2600); },
    spill: (t, e, p) => { for (let i = 0; i < 6; i++) struck('clay', t + i * .02, r(1700, 3600), .03, .05, p); hiss(t + .02, .5, .42, 'bandpass', 380, 1500, .6, p, .06); hiss(t + .02, .4, .2, 'lowpass', 180, 700, .7, p, .07); sink(110, 46, t + .03, .3, .16, p); splinter(t + .2, 7, .5, .05, p, 2800); },
    flee: (t, e, p) => { if (e.kind === 'bird') { for (let i = 0; i < 6; i++) hiss(t + i * .055, .035, .045, 'bandpass', 1500, 900, 1, p, .006); for (const [d, a, b] of [[.03, 2900, 3700], [.12, 3300, 2700]]) osc('sine', a, t + d, .05, .022, p, .005).frequency.exponentialRampToValueAtTime(b, t + d + .05); } else if (e.kind === 'frog') for (let i = 0; i < 6; i++) hiss(t + i * .022, .018, .05, 'bandpass', 640, 540, 9, p); },
    rebuilt: (t, e, p) => { const c = chordAt(t); for (let i = 0; i < 8; i++) kal(c[1 + i % 4] + 12 * (1 + (i >> 2)), t + i * .055, .05, p); hiss(t, .5, .06, 'bandpass', 500, 2600, .8, p, .2); }
  };
  const COST = { clank: 1.2, thud: 1, kick: .4, crumble: .5, cut: .4, ring: 1, smash: 2.4, shatter: 3, pulled: 2.4, plunge: 2, bash: 3, shock: 1.6, grit: .5, scrape: .3 };
  const TRIM = { quench: .6, cutrope: .7, grit: 4, creak: 1.6, flee: 1.8, crack: 1.3, crumble: 1.6, needles: 1.2, hurl: .85, spill: .9, cut: 1.3, rustle: 1.4, lift: 1.4, ignite: 1.5 }, trim = (n, e) => (TRIM[n] || 1) * (n === 'smash' ? e.material === 'clay' ? .62 : e.material === 'wood' ? .85 : 1 : n === 'pulled' ? .55 + .45 * Math.min(1, (e.size || 12) / 34) : n === 'thud' && e.m < 300 ? 1.7 : 1);
  function play(n, e, t) {
    const fn = on[n]; if (!fn) return false; if (e.far > .5) return true; purse = Math.min(VOICES.PURSE, purse + Math.max(0, t - at) * VOICES.REFILL); at = Math.max(at, t); if (t - (last[n] || -9) < (VOICES.GAP[n] || .02)) return true; const c = COST[n] || 1; if (purse < c) return true; purse -= c; last[n] = t;
    const v = (1 - 1.5 * (e.far || 0)) * trim(n, e), to = pan(e.pan || 0, G(Math.max(.05, v), world)); fn(t, e, to); return true;
  }

  /* ---- what goes on all the time: rolling, sliding, burning. Only the loudness and the colour change ---- */
  const side = () => ctx.createStereoPanner ? ctx.createStereoPanner() : G(1), rollP = side(), slideP = side(), fireP = side(); for (const q of [rollP, slideP, fireP]) q.connect(world);
  const bumps = buf(3, d => { let e = 0, k = 0; for (let i = 0; i < d.length; i++) { if (--k < 0) { k = ctx.sampleRate * (.025 + .09 * rnd()); e = .35 + .65 * rnd(); } e *= .9994; d[i] = (rnd() * 2 - 1) * e; } }), ticks = buf(4, d => { let e = 0; for (let i = 0; i < d.length; i++) { if (rnd() < 14 / ctx.sampleRate) e = .3 + .7 * rnd() ** 3; e *= .9965; d[i] = (rnd() * 2 - 1) * e; } });
  const rollG = G(0, rollP), rollF = F('lowpass', 300, .9, rollG), slideG = G(0, slideP), slideF = F('bandpass', 700, 1.5, slideG), fireG = G(0, fireP), roarF = F('lowpass', 330, .7, G(.9, fireG)), tickF = F('bandpass', 2300, .8, G(1.1, fireG)); const rollS = loop(bumps, rollF, 1), slideS = loop(bumps, slideF, 1.8); loop(brown, roarF, .9); loop(ticks, tickF, 1);
  function setWorld(h, t) {
    const s = (p, v, k = .05) => p.setTargetAtTime(v, t, k); s(rollG.gain, h.roll * .62); s(rollF.frequency, 900 - 420 * h.rollW); s(rollS.playbackRate, .55 + .9 * h.roll); s(slideG.gain, h.scrape * .3); s(slideS.playbackRate, 1 + 1.2 * h.scrape); s(slideF.frequency, 420 + 700 * h.scrape); s(fireG.gain, h.fire * .34, .15); for (const [q, v] of [[rollP, h.rp], [slideP, h.sp], [fireP, h.fp]]) if (q.pan) s(q.pan, v || 0, .1);
  }
  return { play, setWorld, names: Object.keys(on) };
}
if (typeof module !== 'undefined') module.exports = { makeThingsSound, VOICES };
