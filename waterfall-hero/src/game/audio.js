/* All sound is made here from oscillators and noise. The same code plays live and renders the film's sound offline.
   The tune is a 16-bar night song in E minor / G; each lit lantern adds one voice to it. */
const BEAT = 60 / 76, BAR = BEAT * 4, hz = m => 440 * Math.pow(2, (m - 69) / 12);
const CHORDS = [[40, 59, 62, 66, 67], [36, 55, 59, 64, 67], [35, 55, 59, 62, 69], [38, 57, 62, 66, 71], [40, 59, 62, 67, 71], [45, 55, 60, 64, 71], [36, 55, 59, 64, 71], [38, 57, 62, 67, 69],
  [43, 59, 62, 67, 69], [42, 57, 62, 66, 69], [40, 59, 62, 67, 71], [36, 55, 62, 64, 71], [45, 57, 60, 64, 67], [43, 55, 59, 64, 71], [36, 55, 59, 64, 69], [38, 57, 62, 66, 69]];
const TUNE = [[[0, 1.5, 71], [1.5, .5, 74], [2, 2, 76]], [[0, 1, 74], [1, 1, 71], [2, 2, 67]], [[0, 1.5, 69], [1.5, .5, 71], [2, 1, 74], [3, 1, 71]], [[0, 3, 69]], [[0, 1.5, 71], [1.5, .5, 74], [2, 1, 76], [3, 1, 79]], [[0, 1.5, 76], [1.5, .5, 74], [2, 2, 71]], [[0, 1, 67], [1, 1, 69], [2, 1, 71], [3, 1, 74]], [[0, 3.4, 69]],
  [[0, 1.5, 79], [1.5, .5, 78], [2, 2, 74]], [[0, 1, 81], [1, .5, 79], [1.5, .5, 78], [2, 2, 74]], [[0, 1.5, 76], [1.5, .5, 79], [2, 2, 83]], [[0, 1, 81], [1, 1, 79], [2, 2, 76]], [[0, 1, 74], [1, 1, 76], [2, 1, 79], [3, 1, 76]], [[0, 1.5, 74], [1.5, .5, 71], [2, 2, 67]], [[0, 1, 69], [1, 1, 71], [2, 1, 74], [3, 1, 76]], [[0, 3.4, 74]]];
const SCALE = [67, 69, 71, 74, 76, 79, 81, 83, 86, 88, 91];

function makeSound(ctx) {
  let sd = 11; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, sr = ctx.sampleRate;
  const G = (v, to) => { const g = ctx.createGain(); g.gain.value = v; if (to) g.connect(to); return g; };
  const F = (type, f, q, to) => { const b = ctx.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q || .7; if (to) b.connect(to); return b; };
  const buf = (sec, fn, ch = 1) => { const b = ctx.createBuffer(ch, Math.floor(sec * sr), sr); for (let c = 0; c < ch; c++) fn(b.getChannelData(c), c); return b; };
  const master = G(1), comp = ctx.createDynamicsCompressor(); comp.threshold.value = -16; comp.ratio.value = 3.5; comp.attack.value = .006; comp.release.value = .2; comp.knee.value = 10; const out = G(.84, ctx.destination); const guard = ctx.createDynamicsCompressor(); guard.threshold.value = -5; guard.ratio.value = 20; guard.attack.value = .001; guard.release.value = .06; guard.knee.value = 2; master.connect(comp); comp.connect(guard); guard.connect(out);
  const white = buf(2, d => { for (let i = 0; i < d.length; i++) d[i] = rnd() * 2 - 1; });
  const brown = buf(5, d => { let v = 0; for (let i = 0; i < d.length; i++) { v = v * .985 + (rnd() * 2 - 1) * .12; d[i] = v; } const n = sr >> 1; for (let i = 0; i < n; i++) { const k = i / n; d[i] = d[i] * k + d[d.length - n + i] * (1 - k); } });
  const hallIR = buf(2.6, (d, c) => { let l = 0; for (let i = 0; i < d.length; i++) { const t = i / d.length; l += ((rnd() * 2 - 1) - l) * (.55 - .4 * t); d[i] = l * Math.pow(1 - t, 3.2) * (i < sr * .012 ? i / (sr * .012) : 1); } }, 2);
  const hall = ctx.createConvolver(); hall.buffer = hallIR; hall.connect(G(.9, master)); const music = G(1, master), sfx = G(1, master), amb = G(1, master), sendM = G(.32, hall), sendS = G(.16, hall); music.connect(sendM); sfx.connect(sendS);
  const echo = ctx.createDelay(1), fb = G(.44), echoIn = G(0), lp = F('lowpass', 1900, .5); echo.delayTime.value = .27; sfx.connect(echoIn); echoIn.connect(echo); echo.connect(lp); lp.connect(fb); fb.connect(echo); lp.connect(G(.7, master)); lp.connect(G(.25, hall));
  let lastHit = -1, lastRub = -1; const blow = G(1.8, sfx);                                           // the hero's own sounds sit above the water and the tune
  const loop = (b, to, rate = 1) => { const s = ctx.createBufferSource(); s.buffer = b; s.loop = true; s.playbackRate.value = rate; s.connect(to); s.start(0, rnd()); return s; };
  const pan = (v, to) => { if (!ctx.createStereoPanner) return to; const p = ctx.createStereoPanner(); p.pan.value = v; p.connect(to); return p; };

  // ---- the night itself: always sounding, only its loudness changes -----------------------------------------
  const fallPan = ctx.createStereoPanner ? ctx.createStereoPanner() : G(1); fallPan.connect(amb);
  const fallG = G(0, fallPan), hissF = F('lowpass', 1400, .4, fallG), fallLow = G(0, fallPan), lowF = F('lowpass', 210, .8, fallLow); loop(white, hissF, .93); loop(brown, lowF, 1.1);
  const rivG = G(0, amb), rivF = F('bandpass', 560, .8, rivG), rivF2 = F('bandpass', 1500, 2.2, G(.5, rivG)); loop(brown, rivF, 1.6); loop(white, rivF2, .7);
  const lfo = (f, depth, param) => { const o = ctx.createOscillator(); o.frequency.value = f; o.connect(G(depth, param)); o.start(); }; lfo(.31, 150, rivF.frequency); lfo(.83, 330, rivF2.frequency); lfo(1.7, 120, rivF2.frequency);
  const windG = G(0, amb), windF = F('bandpass', 420, 1.6, windG), windF2 = F('bandpass', 900, 3, G(.4, windG)); loop(brown, windF, 1); loop(white, windF2, .5); lfo(.11, 190, windF.frequency); lfo(.073, 360, windF2.frequency); lfo(.17, .012, windG.gain);
  const cricket = buf(6, (d, c) => { for (const [f, rate, start, len, a, p] of [[4350, 31, .3, .5, .5, 0], [4350, 31, 1.6, .5, .42, 0], [4350, 31, 3.0, .5, .5, 0], [4350, 31, 4.5, .5, .4, 0], [4820, 37, .9, .35, .3, 1], [4820, 37, 2.4, .35, .34, 1], [4820, 37, 3.9, .35, .3, 1], [3900, 26, 2.0, .7, .2, .5], [3900, 26, 5.0, .7, .2, .5]]) { const amp = a * (c ? .3 + .7 * p : 1 - .7 * p), n0 = Math.floor(start * sr); for (let i = 0; i < len * sr; i++) { const t = i / sr, e = Math.sin(Math.PI * t / len), pu = Math.max(0, Math.sin(2 * Math.PI * rate * t)); d[n0 + i] += Math.sin(2 * Math.PI * f * t) * e * pu * pu * amp; } } }, 2);
  const nightG = G(0, amb); loop(cricket, nightG); const cricketEcho = G(.3, hall); nightG.connect(cricketEcho);
  const caveG = G(0, amb), caveH = F('highpass', 110, .7, caveG), caveF = F('lowpass', 360, .6, caveH); loop(brown, caveF, .8);      // soft air, high enough for a phone
  function setAmb(a, t) {
    const s = (p, v, k = .25) => p.setTargetAtTime(v, t, k), f = Math.min(1.5, a.fall);
    s(fallG.gain, .046 * Math.pow(f, .8) * (1 + .5 * a.press)); s(fallLow.gain, .105 * Math.pow(f, 1.1)); s(hissF.frequency, 700 + 2600 * Math.min(1, f) + 1800 * a.press); if (fallPan.pan) s(fallPan.pan, a.pan * .8);
    s(rivG.gain, .13 * a.river); s(windG.gain, .1 * a.wind + .32 * a.lift, a.lift ? .15 : .5); s(nightG.gain, .016 * a.night * (1 - .5 * Math.min(1, f)), .6); s(caveG.gain, .075 * a.cave, .5); s(echoIn.gain, .5 * a.cave, .3); s(sendM.gain, .3 + .25 * a.cave, .5);
  }

  // ---- the flying blade: level and steady, so no hum and no beat. Thin singing steel and a hiss of air, panned with it; the note rises as it comes back --------------
  const bladePan = ctx.createStereoPanner ? ctx.createStereoPanner() : G(1), bladeG = G(0, bladePan), airF = F('bandpass', 3100, 2.6, G(.62, bladeG)), singG = G(.085, bladeG), SING = [[1174.7, 1], [1180.5, .6], [1767, .55], [2640, .3]], sing = []; bladePan.connect(blow); loop(white, airF, .9);
  for (const [f, v] of SING) { const o = ctx.createOscillator(); o.type = 'sine'; o.frequency.value = f; o.connect(G(v, singG)); o.start(); sing.push(o); }
  function setBlade(b, t) { bladeG.gain.setTargetAtTime(.22 * b.v, t, b.v ? .018 : .07); if (!b.v) return; if (bladePan.pan) bladePan.pan.setTargetAtTime(b.pan, t, .02); const k = .95 + .17 * (b.f || 0); sing.forEach((o, i) => o.frequency.setTargetAtTime(SING[i][0] * k, t, .03)); airF.frequency.setTargetAtTime(2400 + 1500 * (b.f || 0), t, .03); }

  // ---- instruments -------------------------------------------------------------------------------------------
  function osc(type, f, t, dur, v, to, a = .005, detune = 0) { const o = ctx.createOscillator(), g = ctx.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); o.detune.value = detune; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.setTargetAtTime(0, t + a, dur / 4); o.connect(g); g.connect(to); o.start(t); o.stop(t + a + dur * 1.6); return o; }
  function hiss(t, dur, v, type, f0, f1, q, to = sfx, a = .003) { const s = ctx.createBufferSource(), b = F(type, f0, q), g = ctx.createGain(); s.buffer = white; s.loop = true; b.frequency.setValueAtTime(f0, t); b.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + dur); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.setTargetAtTime(0, t + a, dur / 3.5); s.connect(b); b.connect(g); g.connect(to); s.start(t, rnd() * 1.5); s.stop(t + a + dur * 1.7); }
  /* air cut by a blade: noise through a band that rises to a peak and falls again */
  function whoosh(t, dur, v, low, peak, q, to = blow) { const s = ctx.createBufferSource(), b = F('bandpass', low, q), g = ctx.createGain(); s.buffer = white; s.loop = true; b.frequency.setValueAtTime(low, t); b.frequency.exponentialRampToValueAtTime(peak, t + dur * .42); b.frequency.exponentialRampToValueAtTime(low * .8, t + dur); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + dur * .36); g.gain.setTargetAtTime(0, t + dur * .42, dur * .17); s.connect(b); b.connect(g); g.connect(to); s.start(t, rnd() * 1.5); s.stop(t + dur * 1.5); }
  const sink = (f0, f1, t, dur, v, to = blow) => osc('sine', f0, t, dur, v, to, .002).frequency.exponentialRampToValueAtTime(f1, t + dur * .7);      // a falling thump
  const steel = (f, t, v, d, to = blow) => { osc('sine', f, t, d, v, to, .001); osc('sine', f * 1.503, t, d * .7, v * .5, to, .001); osc('sine', f * 2.76, t, d * .45, v * .4, to, .001); osc('sine', f * 5.4, t, d * .2, v * .25, to, .001); };
  const felt = (m, t, d, v, to = music) => { osc('triangle', hz(m), t, 1.1 + d * .8, v, to, .012); osc('sine', hz(m), t, 1.6 + d, v * .8, to, .008); osc('sine', hz(m + 12), t, .5, v * .22, to, .004); hiss(t, .03, v * .25, 'lowpass', 900, 500, .5, to); };
  const kal = (m, t, v, to = music) => { osc('sine', hz(m), t, .9, v, to, .003); osc('sine', hz(m) * 2.76, t, .12, v * .28, to, .002); osc('triangle', hz(m), t, .3, v * .3, to, .002); };
  const bell = (m, t, v, d = 2.2, to = music) => { osc('sine', hz(m), t, d, v, to, .004); osc('sine', hz(m) * 2.005, t, d * .6, v * .4, to, .003); osc('sine', hz(m) * 3.01, t, d * .3, v * .2, to, .002); osc('sine', hz(m) * 5.4, t, .15, v * .12, to, .002); };
  function pad(ms, t, dur, v, cut = 750, type = 'sawtooth') { const f = F('lowpass', cut, .4), g = ctx.createGain(); f.frequency.setValueAtTime(cut * .7, t); f.frequency.linearRampToValueAtTime(cut, t + dur * .5); f.frequency.linearRampToValueAtTime(cut * .7, t + dur); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + dur * .3); g.gain.setValueAtTime(v, t + dur * .75); g.gain.linearRampToValueAtTime(0, t + dur * 1.25); f.connect(g); g.connect(music); for (const m of ms) for (const d of [-7, 6]) { const o = ctx.createOscillator(); o.type = type; o.frequency.value = hz(m); o.detune.value = d; o.connect(f); o.start(t); o.stop(t + dur * 1.27); } }
  function flute(m, t, d, v) { const g = ctx.createGain(), o = ctx.createOscillator(), o2 = ctx.createOscillator(), vib = ctx.createOscillator(), vg = ctx.createGain(), dur = d * BEAT; o.type = 'triangle'; o2.type = 'sine'; o.frequency.setValueAtTime(hz(m) * .985, t); o.frequency.linearRampToValueAtTime(hz(m), t + .07); o2.frequency.value = hz(m) * 2; vib.frequency.value = 4.9; vg.gain.setValueAtTime(0, t); vg.gain.linearRampToValueAtTime(hz(m) * .006, t + Math.min(.5, dur)); vib.connect(vg); vg.connect(o.frequency); const h = G(.12, g); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .09); g.gain.setTargetAtTime(v * .75, t + .1, .3); g.gain.setTargetAtTime(0, t + dur * .92, .09); o.connect(g); o2.connect(h); g.connect(music); for (const x of [o, o2, vib]) { x.start(t); x.stop(t + dur + .6); } hiss(t, dur * .9, v * .1, 'bandpass', hz(m) * 2, hz(m) * 2, 3, music, .05); }
  const drum = (t, v) => { const o = osc('sine', 92, t, .5, v, music, .004); o.frequency.exponentialRampToValueAtTime(44, t + .16); hiss(t, .05, v * .16, 'lowpass', 500, 200, .5, music); };

  /* one bar of the song; n = number of lit lanterns */
  function bar(i, t, n, mood) {
    const c = CHORDS[i % 16], tune = TUNE[i % 16], up = c.slice(1);
    if (mood === 3) {                                               // [one] in the cavern: a low breath, single drops of the tune like water on stone, no drum of its own
      pad([c[1] - 12, c[2] - 12], t, BAR, .034, 420); osc('sine', hz(c[0]), t, 3.4, .11, music, .3); osc('triangle', hz(c[0] + 12), t, 2, .022, music, .2); tune.forEach(([b, d, m], k) => { if (k % 2 === 0) bell(m + 12, t + b * BEAT, .034, 2.8); else kal(m, t + b * BEAT, .022); }); if (n > 3) for (const [b, q] of [[1.5, 2], [3.5, 3]]) bell(up[q] + 24, t + b * BEAT, .012, 2.2); return;
    }
    pad([c[1], c[2], c[3]], t, BAR, .021 + (n > 3 ? .004 : 0), 640 + n * 45);
    for (const [b, d, m] of tune) if (n < 5) felt(m, t + b * BEAT + rnd() * .008, d, .075); else { flute(m, t + b * BEAT, d, .06); if (n >= 8) bell(m + 12, t + b * BEAT, .016, 1.4); }
    if (n >= 5) { felt(c[2], t, 1, .034); felt(c[3], t + .03, 1, .034); felt(c[4], t + 2 * BEAT, 1, .028); }
    if (n >= 2) { const p = [0, 2, 1, 3, 2, 3, 1, 2]; for (let k = 0; k < 8; k++) if (k || n > 2) kal(up[p[(k + (i & 1) * 2) % 8]] + (k % 4 === 3 ? 12 : 0), t + k * BEAT / 2 + (k & 1 ? .02 : 0), k & 1 ? .026 : .036); }
    if (n >= 3) { osc('sine', hz(c[0]), t, 2.2, .13, music, .02); osc('triangle', hz(c[0] + 12), t, 1, .03, music, .01); osc('sine', hz(c[0]), t + 2.5 * BEAT, 1, .085, music, .02); }
    if (n >= 4) for (const [b, q] of [[1.5, 3], [3.5, 2]]) bell(up[q] + 24, t + b * BEAT, .014, 1.8);
    if (n >= 6) { drum(t, .17); drum(t + 1.5 * BEAT, .08); drum(t + 2.5 * BEAT, .11); for (let k = 0; k < 8; k++) hiss(t + k * BEAT / 2, .05, k & 1 ? .011 : .006, 'highpass', 6500, 5200, .5, music, .012); }
    if (n >= 7) pad([up[2] + 12, up[3] + 12], t, BAR, .011, 1500);
    if (n >= 8) pad([c[1] + 12, c[3] + 12], t, BAR, .02, 900, 'triangle');
  }
  function finale(t) {                                             // the gate opens: C, D, Em, then home to G
    [[36, 55, 64, 71], [38, 57, 66, 74], [40, 59, 67, 76], [43, 59, 67, 74]].forEach((c, i) => { const q = t + i * BEAT * 3, last = i === 3, L = last ? BEAT * 7 : BEAT * 3; pad(c.slice(1), q, L, .04, 1100); pad([c[2] + 12, c[3] + 12], q, L, .02, 1600, 'triangle'); osc('sine', hz(c[0]), q, 3, .15, music, .02); drum(q, .2); for (let k = 0; k < (last ? 14 : 6); k++) kal(c[1 + k % 3] + 12 * Math.floor(k / 3 % 3), q + k * BEAT / 2, .04); flute([76, 78, 79, 83][i], q, last ? 6 : 2.8, .062); bell([88, 90, 91, 95][i], q, .024, 3); });
    return t + BEAT * 16;
  }
  // the bar clock, shared by the live player and the film
  const M = { next: 0, i: 0, end: 0 };
  function musicUntil(limit, litAt, feel) {
    while (M.next < limit) { bar(M.i, M.next, M.end ? 2 : litAt(M.next), feel && !M.end ? feel(M.next).mood : 0); M.next += BAR; M.i++; }
    if (feel && !M.end) for (let n = 16; n >= 0; n--) { const t = M.next - n * BEAT / 2; if (t > (M.beat || 0) + .01 && t < limit) { M.beat = t; const d = feel(t).drive || 0; if (d > .1) beat((16 - n) % 8, t, d); } }
  }
  /* [one] the drive of a fight, laid over the song on its own beat: d 0..1. First a pulse in the bass, then drums, then strings that run in sixteenths and a low horn for the last stand */
  function beat(k, t, d) {
    const c = chordAt(t + .01), lo = c[0] + 12; osc('triangle', hz(lo + (k === 3 || k === 6 ? 12 : 0)), t, .2, .05 + .07 * d, music, .004); osc('sawtooth', hz(lo), t, .12, .012 + .018 * d, music, .004); hiss(t, .03, .012 + .016 * d, 'highpass', 6200, 4800, .6, music, .001);
    if (k === 0 || k === 3 || k === 6) drum(t, .14 + .2 * d); if (k === 2 || k === 6) { hiss(t, .1, .03 + .06 * d, 'bandpass', 1700, 900, .9, music, .001); osc('triangle', 196, t, .07, .05 * d, music, .001); }
    if (d > .4) for (let q = 0; q < 2; q++) { const m = c[1 + (k * 2 + q) % 4] + 12 * ((k * 2 + q) % 3 === 0 ? 1 : 0); osc('sawtooth', hz(m), t + q * BEAT / 4, .1, .014 * d, strings, .006); osc('triangle', hz(m), t + q * BEAT / 4, .12, .02 * d, music, .006); } if (d > .4 && k === 7) { drum(t + BEAT / 4, .1 + .1 * d); drum(t, .09); }
    if (d > .62 && (k === 0 || k === 4)) { const m = c[k ? 2 : 1] - 12; for (const e of [-6, 5]) osc('sawtooth', hz(m), t, 1, .05 * d, horn, .05, e); }
  }
  const strings = F('lowpass', 2300, .6, music), horn = F('lowpass', 620, .8, music);
  function musicStart(t) { M.next = t; M.i = 0; M.end = 0; M.beat = 0; }
  const chordAt = t => { const k = Math.floor((t - M.next) / BAR); return CHORDS[(((M.i + k) % 16) + 16) % 16]; };

  // ---- things that happen ------------------------------------------------------------------------------------
  const steps = { moss: t => hiss(t, .05, .05, 'lowpass', 900 + rnd() * 300, 400, .6), stone: t => { hiss(t, .03, .045, 'bandpass', 1700 + rnd() * 500, 1100, 1.4); hiss(t, .05, .03, 'lowpass', 420, 200, .6); }, wood: t => { osc('triangle', 150 + rnd() * 34, t, .07, .055, sfx, .002); hiss(t, .025, .03, 'bandpass', 900, 600, 1); }, leaf: t => hiss(t, .06, .04, 'lowpass', 600, 300, .7), crystal: (t, e) => kal(SCALE[((e.n || 0) * 2 + (e.a > 2 ? 1 : 0)) % 8] + 12, t, .028, sfx), water: t => { hiss(t, .1, .05, 'bandpass', 900 + rnd() * 500, 1700, 1); osc('sine', 500 + rnd() * 300, t, .05, .02, sfx, .003).frequency.exponentialRampToValueAtTime(1100, t + .06); } };
  const plip = (t, v, f = 700) => { const o = osc('sine', f, t, .09, v, sfx, .002); o.frequency.exponentialRampToValueAtTime(f * 1.9, t + .06); };
  const bits = {                                                     // what each material adds to a blow
    flesh: (t, v, r, p) => { hiss(t, .1, .13 * v, 'lowpass', 900 * r, 240, .8, p); hiss(t + .01, .05, .06 * v, 'bandpass', 1500, 700, 1, p); }, cloth: (t, v, r, p) => hiss(t, .12, .12 * v, 'bandpass', 1100 * r, 480, .7, p),
    stone: (t, v, r, p) => { hiss(t, .06, .16 * v, 'bandpass', 2100 * r, 900, 1.6, p); osc('square', 430 * r, t, .03, .025 * v, p, .001); hiss(t + .03, .12, .05 * v, 'bandpass', 3000 * r, 1700, 2, p); },
    wood: (t, v, r, p) => { osc('triangle', 235 * r, t, .09, .13 * v, p, .001).frequency.exponentialRampToValueAtTime(120 * r, t + .07); osc('triangle', 640 * r, t, .035, .05 * v, p, .001); hiss(t, .03, .08 * v, 'bandpass', 1300 * r, 800, 1.5, p); },
    leaf: (t, v, r, p) => hiss(t, .16, .11 * v, 'bandpass', 3200 * r, 1500, .8, p), water: (t, v, r, p) => { hiss(t, .2, .13 * v, 'bandpass', 900 * r, 2000, .7, p); plip(t + .05, .04 * v, 520 * r); },
    crystal: (t, v, r, p) => { const q = Math.floor(rnd() * 5); kal(SCALE[q + 3] + 12, t, .06 * v, p); kal(SCALE[q + 5] + 12, t + .03, .035 * v, p); hiss(t, .04, .07 * v, 'highpass', 5000, 3500, .7, p); }, metal: (t, v, r, p) => { steel(690 * r, t, .07 * v, .8, p); hiss(t, .03, .1 * v, 'bandpass', 3600, 2200, 1.5, p); }
  };
  const on = {
    step: (t, e) => (steps[e.surface] || steps.moss)(t, e),
    jump: (t, e) => { const o = osc('sine', 150, t, .13, .06, sfx, .006); o.frequency.exponentialRampToValueAtTime(290, t + .11); whoosh(t, .2, .05, 400, 1500, .8); hiss(t, .05, .05, 'lowpass', 600, 250, .7); if (e.surface === 'crystal') kal(83, t, .03, sfx); if (e.surface === 'water') plip(t, .05); },
    land: (t, e) => { const v = Math.min(1.25, (e.v || 0) / 460); hiss(t, .07, .03 + .11 * v * v, 'lowpass', 520, 160, .7); sink(120 - 25 * v, 42, t, .1 + .09 * v, .015 + .09 * v * v); if (v > 1.03) { hiss(t + .02, .3, .07, 'lowpass', 300, 90, .7); sink(70, 32, t, .34, .16); } (steps[e.surface] || steps.moss)(t, e); },
    swing: (t, e) => { const r = .9 + rnd() * .2, k = { swing1: [.19, .17, 620, 2300], swing2: [.18, .165, 760, 2900], swing3: [.3, .27, 330, 1500], air: [.25, .18, 560, 2500] }[e.move] || [.19, .17, 620, 2300]; whoosh(t, k[0] * r, k[1], k[2] * r, k[3] * r, 1.1); whoosh(t + .012, k[0] * 1.1, k[1] * .5, k[2] * .45, k[3] * .36, .8); if (e.move === 'swing3') { sink(150, 48, t, .24, .08); whoosh(t + .05, .24, .1, 900, 3600, 2); } if (e.move === 'air') whoosh(t + .08, .16, .1, 700, 2900 * r, 1.4); steel(2350 * r, t, .005, .25); },
    thump: (t, e) => { sink(105, 36, t, .26, .2); hiss(t, .14, .12, 'lowpass', 900, 180, .7); (steps[e.surface] || steps.moss)(t, e); },
    throw: (t, e) => { whoosh(t, .17, .2, 900, 5200, 1.3); hiss(t, .035, .1, 'highpass', 2600, 1800, .7, blow, .001); sink(190, 80, t, .09, .08); steel(2349, t + .01, .03, .6); },      // a clean release: it leaves like an arrow
    bladeout: (t, e) => { const p = pan((e.dir || 1) * .85, blow); steel(3520, t, .014, .35, p); hiss(t, .09, .05, 'highpass', 5200, 2600, .7, p); },
    bladein: (t, e) => { const p = pan(-(e.dir || 1) * .85, blow); steel(3136, t, .016, .3, p); whoosh(t, .2, .13, 1400, 5400, 1.5, p); },
    catch: (t, e) => { const p = pan((e.pan || 0), blow); hiss(t, .025, .15, 'bandpass', 2600, 1500, 1.2, p, .001); sink(180, 66, t, .09, .15, p); steel(1174.7, t, .055, 1.1, p); steel(1760, t + .02, .034, 1.3, p); steel(2349, t + .055, .018, 1.1, p); },      // his palm closes on the grip, and the steel rings
    hit: (t, e) => { const w = e.power || 1, p = pan(e.pan || 0, blow), v = (.8 + .22 * w) * (t - lastHit < .04 ? .45 : .9), r = .92 + rnd() * .16; sink(165 * r, 50, t, .09 + .05 * w, .1 * v, p); hiss(t, .022, .16 * v, 'highpass', 1700, 900, .6, p, .001); (bits[e.material] || bits.flesh)(t, v, r, p); lastHit = t; },
    break: (t, e) => { const p = pan(e.pan || 0, blow); sink(120, 38, t, .3, .16, p); for (let i = 0; i < 7; i++) (bits[e.material] || bits.stone)(t + .01 + i * .035 + rnd() * .03, .5 - i * .05, .8 + rnd() * .6, p); },
    /* the ground slam: a short breath in, the steel sings at the top, a rush that falls, and the blow. A phone plays nothing below 200 Hz, so the deep tones have their octaves with them */
    slamup: (t, e) => { hiss(t, .1, .17, 'bandpass', 620, 2100, 1.3, blow, .07); whoosh(t + .02, .16, .12, 500, 1900, 1); },
    slamtop: (t, e) => { if (e.armed) { steel(1568, t, .05, .5); steel(2349, t + .02, .026, .6); } hiss(t, .03, .06, 'highpass', 4200, 3000, .7, blow, .001); },
    slamdive: (t, e) => { const o = osc('triangle', 980, t, .24, .05, blow, .02); o.frequency.exponentialRampToValueAtTime(210, t + .2); hiss(t, .22, .15, 'bandpass', 3600, 620, 1.1, blow, .03); hiss(t, .2, .07, 'lowpass', 1400, 300, .7, blow, .05); },
    slam: (t, e) => {
      const k = Math.max(0, Math.min(1, ((e.power || 3) - 3) / 3)), v = .8 + .35 * k, L = .32 + .3 * k; sink(138 - 20 * k, 32, t, L * 1.3, .28 * v); sink(235, 62, t, .24 + .1 * k, .26 * v);
      osc('triangle', 420 - 60 * k, t, .26 + .12 * k, .3 * v, blow, .002).frequency.exponentialRampToValueAtTime(104, t + .2); osc('triangle', 690, t, .12, .15 * v, blow, .001).frequency.exponentialRampToValueAtTime(190, t + .1);
      hiss(t, .03, .34 * v, 'highpass', 1500, 800, .6, blow, .001); hiss(t, .2 + .16 * k, .5 * v, 'bandpass', 760, 230, .6, blow, .002); hiss(t, .16 + .2 * k, (.34 + .16 * k) * v, 'bandpass', 1500, 480, .7, blow, .002); osc('square', 470 - 70 * k, t, .16 + .1 * k, (.09 + .05 * k) * v, blow, .002).frequency.exponentialRampToValueAtTime(240, t + .14);      // the body of it, for small speakers
      hiss(t + .02, L * 1.6, .3 * v, 'lowpass', 620, 130, .6, blow, .02);
      if (e.armed) { steel(523, t + .008, .045 * v, .9); steel(1174, t + .008, .022, .5); } if (e.surface === 'water') { hiss(t, .5, .26, 'bandpass', 800, 1900, .7, blow, .01); for (let i = 0; i < 6; i++) plip(t + .08 + rnd() * .4, .035, 380 + rnd() * 500); }
      const m = e.surface === 'wood' ? 'wood' : 'stone', n = 7 + Math.round(9 * k); bits[m](t, 1, .7, blow); for (let i = 0; i < n; i++) { const u = (i + rnd()) / n, q = t + .09 + u * u * (.55 + .5 * k); hiss(q, .016 + .03 * rnd(), (.13 - .09 * u) * v, 'bandpass', 420 + rnd() * 1500, 380, 2.6, blow, .001); if (i % 3 === 0) osc('triangle', 210 + rnd() * 260, q, .035, .045 * v, blow, .001); }      // rubble comes down
    },
    platbreak: (t, e) => { const p = pan(e.pan || 0, blow), m = e.kind === 'veil' ? 'water' : e.material; sink(200, 58, t, .17, .22, p); osc('triangle', 380, t, .12, .15, p, .001).frequency.exponentialRampToValueAtTime(130, t + .1); hiss(t, .1, .22, 'bandpass', 1200, 420, .8, p, .001); for (let i = 0; i < 8; i++) (bits[m] || bits.stone)(t + i * .022 + rnd() * .025, (.95 - i * .09) * (m === 'crystal' ? .6 : 1), .75 + rnd() * .6, p); if (m === 'leaf') for (let i = 0; i < 4; i++) bits.wood(t + i * .03, .6, .8 + rnd() * .5, p); },
    rubble: (t, e) => { if (t - lastRub < .06) return; lastRub = t; (bits[e.material] || bits.stone)(t, .28 * (e.v || .5), .7 + rnd() * .6, pan(e.pan || 0, sfx)); },
    platgrow: (t, e) => { const p = pan(e.pan || 0, sfx); if (e.material === 'crystal') [0, 2, 4].forEach((q, i) => kal(SCALE[q + 2] + 12, t + i * .12, .018, p)); else for (let i = 0; i < 5; i++) hiss(t + i * .11, .1, .022, 'bandpass', e.material === 'wood' ? 900 : 2600, 1500, 1, p, .03); },
    platback: (t, e) => { const p = pan(e.pan || 0, sfx); if (e.material === 'wood') osc('triangle', 190, t, .08, .035, p, .002); else kal(SCALE[5], t, .02, p); },
    slamsplash: (t, e) => { const v = .8 + .1 * (e.power || 3); sink(190, 44, t, .4, .28 * v); osc('triangle', 300, t, .2, .18 * v, blow, .002).frequency.exponentialRampToValueAtTime(90, t + .18); hiss(t, .55, .42 * v, 'bandpass', 620, 1700, .6, blow, .004); hiss(t + .05, .8, .2 * v, 'lowpass', 900, 200, .6, blow, .05); hiss(t + .3, .9, .09, 'highpass', 3000, 2000, .6, blow, .15); for (let i = 0; i < 12; i++) plip(t + .12 + rnd() * .8, .04, 300 + rnd() * 620); },
    turn: t => hiss(t, .1, .03, 'bandpass', 1500, 700, .8), bump: t => osc('sine', 130, t, .07, .05, sfx),
    splash: (t, e) => { const b = e.big; hiss(t, b ? .5 : .2, b ? .2 : .09, 'bandpass', b ? 700 : 1100, b ? 1500 : 2000, .7); if (b) hiss(t, .3, .16, 'lowpass', 400, 120, .7); for (let i = 0; i < (b ? 7 : 3); i++) plip(t + .05 + rnd() * (b ? .5 : .15), .03 + rnd() * .025, 380 + rnd() * 500); },
    lost: t => [71, 67, 64].forEach((m, i) => felt(m, t + .15 + i * .14, .4, .06, sfx)), respawn: t => [64, 67, 71, 76].forEach((m, i) => kal(m, t + i * .07, .05, sfx)),
    petal: (t, e) => { const m = SCALE[2 + (e.n || 0) % 6]; bell(m, t, .06, 1.3, sfx); bell(SCALE[4 + (e.n || 0) % 6], t + .075, .055, 1.6, sfx); osc('sine', hz(m + 24), t + .02, .2, .012, sfx); },
    secret: t => SCALE.slice(1, 9).forEach((m, i) => kal(m, t + .16 + i * .062, .05, sfx)),
    lantern: t => { const c = chordAt(t); hiss(t, .35, .09, 'bandpass', 300, 1300, .7, sfx, .05); hiss(t + .05, .8, .03, 'lowpass', 900, 300, .5, sfx, .1); [c[1], c[2], c[3], c[4], c[2] + 12, c[4] + 12].forEach((m, i) => bell(m + 12, t + .1 + i * .085, .075 - i * .006, 2.8, sfx)); osc('sine', hz(c[0] + 12), t + .08, 2, .1, sfx, .05); },
    checkpoint: t => { const c = chordAt(t); bell(c[3] + 12, t, .035, 1.6, sfx); bell(c[4] + 12, t + .1, .03, 1.6, sfx); },
    underfall: t => hiss(t, .5, .12, 'bandpass', 1600, 500, .5, sfx, .03), updraft: t => hiss(t, .9, .09, 'bandpass', 300, 1500, 1.2, sfx, .2),
    lilysink: t => { for (let i = 0; i < 4; i++) plip(t + i * .09, .035, 300 + i * 40); }, lilyback: t => plip(t, .03, 420),
    ribbit: (t, e) => { for (let k = 0; k < 2; k++) for (let i = 0; i < 5; i++) hiss(t + k * .2 + i * .022, .018, .05 * (e.v || .5), 'bandpass', 620 + k * 90, 540, 9); }, plip: (t, e) => { hiss(t, .1, .04 * (e.v || .5), 'bandpass', 1300, 2000, 1); plip(t + .02, .045 * (e.v || .5), 480); }, drip: (t, e) => plip(t, .05 * (.4 + (e.v || 0)), 900 + rnd() * 700),
    hoot: (t, e) => { for (const [d, l] of [[0, .22], [.34, .12], [.52, .4]]) { const o = osc('sine', 392, t + d, l * 1.4, .03 * (e.v || .5), sfx, .05); o.frequency.linearRampToValueAtTime(352, t + d + l); } },
    /* [one] the last stand: the ground growls and a horn calls, a wave is over, things come back, the gate opens */
    heal: t => { const c = chordAt(t); [c[1], c[2], c[3], c[1] + 12].forEach((m, i) => { bell(m + 12, t + i * .06, .05, 1.8, sfx); kal(m + 24, t + .03 + i * .06, .02, sfx); }); },
    wavestart: (t, e) => { hiss(t, 1.1, .3, 'lowpass', 240, 110, .7, blow, .2); for (let i = 0; i < 5; i++) { sink(120, 46, t + i * .13, .2, .07 + .03 * i); osc('triangle', 230, t + i * .13, .08, .03 + .015 * i, blow, .001); } const c = chordAt(t); for (const [m, d, l] of [[c[0] + 12, .1, .5], [c[0] + 19, .55, 1.3]]) for (const q of [-7, 0, 6]) osc('sawtooth', hz(m), t + d, l, .05, horn, .07, q); },
    /* a moon lights up on its stone: a soft swell, then a run of bells that climbs one step higher with every wave won */
    waveend: (t, e) => { const c = chordAt(t), n = e.n || 0, run = [c[1], c[2], c[3], c[4], c[2] + 12, c[3] + 12, c[4] + 12, c[1] + 24].slice(0, 4 + n).map(m => m > 82 ? m - 12 : m); hiss(t, .9, .05, 'bandpass', 500, 2600, .8, sfx, .35); osc('sine', hz(c[0] + 12), t + .2, 2.2, .1, sfx, .08); run.forEach((m, i) => { bell(m + 12, t + .22 + i * .075, .055, 2.4, sfx); kal(m, t + .22 + i * .075, .035, sfx); }); },
    ambush: (t, e) => { const p = pan(e.pan || 0, blow); hiss(t, .45, .2, 'lowpass', 420, 160, .7, p, .08); osc('triangle', 210, t, .22, .05, p, .02).frequency.exponentialRampToValueAtTime(120, t + .2); for (let i = 0; i < 4; i++) hiss(t + .05 + i * .07, .03, .07, 'bandpass', 900 + 200 * i, 600, 1.6, p, .001); }, supply: t => { for (let i = 0; i < 4; i++) kal(SCALE[3 + i * 2] + 12, t + i * .05 + rnd() * .03, .018, sfx); hiss(t, .5, .03, 'bandpass', 900, 2400, 1, sfx, .15); },
    gateopen: t => { hiss(t + .4, 2, .3, 'lowpass', 190, 120, .8, blow, .4); for (let i = 0; i < 7; i++) { hiss(t + .9 + i * .24, .07, .1, 'bandpass', 620, 300, 1.4, blow, .002); sink(170, 70, t + .9 + i * .24, .1, .08); } for (let i = 0; i < 9; i++) bell(SCALE[i], t + 1.1 + i * .13, .05, 1.8, sfx); for (let i = 0; i < 22; i++) kal(SCALE[(i * 3) % 7 + Math.min(4, i >> 3)] + 12, t + 2.3 + i * .06, .014, sfx); },
    bonegone: (t, e) => { const p = pan(e.pan || 0, blow); hiss(t, .5, .24, 'bandpass', 720, 1600, .7, p); hiss(t, .3, .16, 'lowpass', 420, 130, .7, p); for (let i = 0; i < 6; i++) plip(t + .06 + rnd() * .5, .035, 340 + rnd() * 460); }, monland: (t, e) => { const p = pan(e.pan || 0, sfx); sink(150, 60, t, .1, .1, p); (bits.bone || bits.wood)(t, .5, .9, p); },
    boneburn: (t, e) => { const p = pan(e.pan || 0, blow); hiss(t, .6, .14, 'bandpass', 900, 3200, .8, p, .04); for (let i = 0; i < 7; i++) hiss(t + .05 + i * .06 + rnd() * .03, .012, .09, 'bandpass', 1800 + rnd() * 2200, 1500, 2, p, .001); }, shield: (t, e) => { const p = pan(e.pan || 0, blow); sink(190, 80, t, .09, .12, p); (bits[e.material] || bits.stone)(t, 1, 1, p); },
    gate: (t, e) => { if (e && e.how === 'open') { M.next = finale(t + .25); M.i = 8; M.end = 1; for (let i = 0; i < 20; i++) kal(SCALE[(i * 3) % 7 + Math.min(4, i >> 3)] + 12, t + 1 + i * .08, .013, sfx); return; } hiss(t + .5, 1.7, .22, 'lowpass', 130, 90, .8, sfx, .3); for (let i = 0; i < 9; i++) bell(SCALE[i], t + 1 + i * .11, .035, 1.2, sfx); for (let i = 0; i < 34; i++) kal(SCALE[(i * 3) % 7 + Math.min(4, i >> 3)] + 12, t + 3.1 + i * .075, .013, sfx); M.next = finale(t + 2.0); M.i = 8; M.end = 1; },
    results: t => [67, 71, 74, 79].forEach((m, i) => bell(m, t + i * .09, .04, 2.2, sfx)), start: t => [64, 71, 76].forEach((m, i) => bell(m, t + i * .1, .05, 2.4, sfx)), tap: t => kal(79, t, .04, sfx)
  };
  if (typeof monsterSounds !== 'undefined') monsterSounds({ ctx, on, bits, white, sfx, blow, pan, osc, hiss, whoosh, sink, steel, kal, bell, felt, plip, F, hz, rnd, chordAt });      // [monsters] bones, bow, arrow, the hero hurt: monsters-sound.js
  const world = typeof makeThingsSound !== 'undefined' ? makeThingsSound({ ctx, rnd, osc, hiss, whoosh, sink, steel, kal, bell, pan, G, F, loop, white, brown, buf, bits, blow, chordAt, hz, hall }) : null;      // [world] stones, wood, water, fire: things-sound.js
  /*[two]*/const two = typeof twoSounds !== 'undefined' ? twoSounds({ ctx, on, bits, steps, white, brown, buf, loop, sfx, blow, amb, music, hall, pan, osc, hiss, whoosh, sink, steel, kal, bell, felt, plip, F, G, hz, rnd, chordAt, drum }) : null;      // level two: what the teams let sound, see two-sound.js/*[/two]*/
  if (world) { music.gain.value = .62; amb.gain.value = 2; }      // here the things play first voice
  return { ctx, master, buses: { music, sfx, amb }, setAmb/*[two]*/: two ? (a, t) => { setAmb(a, t); two.setAmb(a, t); } : setAmb/*[/two]*/, setBlade, setWorld: world && world.setWorld, musicUntil, musicStart, M, play: (n, e, t) => { if (world && world.play(n, e || {}, t)) return; if (on[n]) on[n](t, e || {}); } };
}
