/* The sounds of the skeletons and of the hero being hurt. All made from oscillators and noise with the instruments of audio.js, which calls this once.
   Bones are a xylophone that takes its notes from the chord the night song is playing, so a clattering heap is always in tune with it.
   Everything passes a doorman (room): so many voices in a short time and no more, the quietest ones are dropped first. */
const BONE_KEYS = { skull: [0, 12], ribs: [1, 24], skull2: [0, 12], ribs2: [1, 24], rib: [2, 36], pelvis: [0, 24], spine: [3, 24], jaw: [3, 36], thigh: [0, 24], shin: [1, 24], uparm: [2, 24], loarm: [3, 24], hand: [3, 36], foot: [2, 36], sword: [2, 24], bow: [1, 12], arrow: [3, 36], arrow_a: [3, 36], arrow_b: [2, 36] };      // which note of the chord, how many half tones up

function monsterSounds(T) {
  const { ctx, on, bits, sfx, blow, pan, osc, hiss, whoosh, sink, steel, kal, bell, felt, plip, F, hz, rnd, chordAt } = T;
  /* room(name, most, seconds): may one more of this sort sound now? */
  const doors = {}; function room(n, most, secs, t) { const d = doors[n] || (doors[n] = []); while (d.length && (d[0] < t - secs || d[0] > t + 2)) d.shift(); if (d.length >= most) return false; d.push(t); return true; }
  const side = e => pan(Math.max(-.9, Math.min(.9, e.pan || 0)), blow), up = (t, k) => { const c = chordAt(t); return c[1 + k % 4] + 12 * Math.floor(k / 4); };      // k-th note upwards through the chord
  /* one dry click of bone on bone: nothing but the knock */
  const dry = (t, f, v, p) => { osc('triangle', f, t, .018, v, p, .0008); osc('sine', f * 2.7, t, .008, v * .5, p, .0006); hiss(t, .009, v * 1.1, 'bandpass', f * 2.1, f * 1.5, 1.8, p, .0006); };
  /* a bar of the xylophone */
  const bar = (m, t, v, p) => { osc('sine', hz(m), t, .26, v, p, .001); osc('sine', hz(m) * 3.01, t, .07, v * .34, p, .001); hiss(t, .01, v * .55, 'bandpass', Math.min(7000, hz(m) * 4), 1800, 1.1, p, .0006); };
  const hollow = (t, f, v, p) => { osc('sine', f, t, .07, v, p, .001).frequency.exponentialRampToValueAtTime(f * .78, t + .05); osc('triangle', f * 2.4, t, .025, v * .4, p, .001); hiss(t, .014, v * .6, 'bandpass', f * 4, f * 2.5, 1.4, p, .0008); };

  bits.bone = (t, v, r, p) => { hollow(t, 520 * r, .12 * v, p); hiss(t, .035, .13 * v, 'bandpass', 3300 * r, 1500, 1, p, .001); dry(t + .018, 1500 * r, .05 * v, p); };

  /* ---- out of the ground. Between one event and the next the clicks get closer together and higher ---- */
  const RISE = [[520, [0, .075]], [620, [0, .035]], [760, [0, .05, .09, .125]], [980, [0, .018, .034, .048]], [1200, [0, .05, .095, .135, .17, .2, .225, .247]]], voices = {};
  const own = {
    rattle: (t, e) => { const p = side(e); for (let i = 0; i < 4; i++) dry(t + i * .07 + rnd() * .03, 700 + rnd() * 500, .03 * (1 - i * .15), p); },
    wake: (t, e) => { if (!room('wake', 3, .3, t)) return; const p = side(e); hiss(t, .5, .13, 'lowpass', 900, 160, .6, p, .015); sink(88, 44, t, .24, .09, p); for (let i = 0; i < 11; i++) hiss(t + .03 + i * .032 + rnd() * .03, .018, .05 * (1 - i / 14), 'bandpass', 900 + rnd() * 1700, 700, 2.2, p, .001); },
    bone: (t, e) => {
      const p = side(e), n = e.n || 0, many = room('rise', 9, .5, t) ? 1 : .4;
      if (n < 5) { const [f, at] = RISE[n]; at.forEach((d, i) => dry(t + d, f * (1 + i * .055) * (.97 + rnd() * .06), (.05 + n * .007) * many, p)); bar(up(t, n) + 12, t, .018 * many, p); }
      if (n === 5) { hollow(t, 330, .2 * many, p); hiss(t, .03, .2 * many, 'highpass', 2400, 1500, .7, p, .0008); dry(t + .004, 2300, .1 * many, p); sink(150, 62, t, .1, .1 * many, p); bar(up(t, 5) + 12, t + .01, .04 * many, p); }      // the skull snaps on
      if (n === 6 && e.kind === 'bow') { osc('triangle', 147, t, .3, .05, p, .002); osc('sine', 294, t, .16, .03, p, .001); dry(t, 900, .05, p); } else if (n === 6) { hiss(t, .2, .06, 'bandpass', 2200, 5600, 4, p, .03); steel(1480, t + .06, .016, .5, p); }
    },
    jaw: (t, e) => { if (!room('jaw', 2, .4, t)) return; const p = side(e); for (let i = 0; i < 9; i++) { const q = t + i * .046 + (i > 5 ? (i - 5) * .012 : 0), v = .095 * (1 - i * .06); hollow(q, (i & 1 ? 225 : 262) * (1 - i * .012), v, p); osc('triangle', (i & 1 ? 905 : 1050) * (1 - i * .012), q, .022, v * .8, p, .0008); hiss(q, .014, v * 1.5, 'bandpass', 1900, 1300, 3, p, .0008); } },

    /* ---- walking and the sword ---- */
    monstep: (t, e) => { if (!room('step', 4, .25, t)) return; const p = side(e); dry(t, 640 + rnd() * 160, .017, p); dry(t + .03 + rnd() * .02, 940 + rnd() * 240, .011, p); if (e.worn && e.n) hiss(t + .05, .16, .035, 'bandpass', 1500, 2300, 3, p, .05); },      // the bad leg drags
    monwind: (t, e) => { const p = side(e); for (let i = 0; i < 5; i++) dry(t + i * .05, 560 + i * 90, .042, p); hiss(t + .05, .32, .08, 'bandpass', 1900, 4300, 5, p, .1); steel(1320, t + .3, .011, .5, p); },
    monswing: (t, e) => { const p = side(e); whoosh(t, .19, .17, 420, 1900, 1.3, p); whoosh(t + .01, .17, .07, 2100, 4600, 3, p); },
    /* the first blow: one bone snaps, k-rack, dry and low, no tune: the tune belongs to the end. Then he reels, rattling downwards. A heap that is not up yet only clatters */
    monhurt: (t, e) => {
      const p = side(e), v = room('snap', 3, .12, t) ? .76 : .42; if (e.how === 'jolt') { hollow(t, 410, .12 * v, p); for (let i = 0; i < 5; i++) dry(t + .01 + i * .03, 800 + rnd() * 700, .05 * v, p); return; }
      hiss(t, .012, .34 * v, 'highpass', 2600, 1800, .7, p, .0005); dry(t, 1150, .13 * v, p); hiss(t + .026, .05, .3 * v, 'bandpass', 2300, 620, 1.3, p, .0006); hollow(t + .026, 232, .24 * v, p); osc('square', 176, t + .026, .035, .05 * v, p, .0008); sink(190, 74, t + .02, .12, .13 * v, p);
      if (!room('reel', 3, .3, t)) return; [.1, .15, .22, .3, .39].forEach((d, i) => dry(t + d + rnd() * .012, 980 - i * 120, (.055 - i * .006) * v, p));
    },

    /* ---- he falls apart: a crack, a run up the chord, and for a whole group one run that keeps climbing ---- */
    break: (t, e) => {
      if (e.material !== 'bone') return old.break(t, e); const p = side(e), w = e.power || 1, n = Math.min(6, e.n || 1), v = n === 1 ? 1 : .72, big = w >= 3 && room('big', 1, .25, t);
      hiss(t, .045, .24 * v, 'highpass', 1900, 900, .6, p, .0008); hollow(t, 300, .2 * v, p); sink(140, 40, t, .2 + .04 * w, .13 * v, p); if (!room('run', 5, .35, t)) return;
      const low = m => { while (m > 108) m -= 12; return m; };      // four and more in one go: the run turns back down instead of climbing out of hearing
      for (let i = 0; i < 6; i++) bar(low(up(t, i + (n - 1) * 2) + 12), t + .03 + i * .03, (.062 - i * .005) * v, p); hiss(t + .05, .35, .05 * v, 'bandpass', 2600, 700, .6, p, .03);
      if (big) { sink(78, 29, t, .55, .26, p); hiss(t, .4, .14, 'lowpass', 700, 90, .7, p, .003); for (let i = 0; i < 5; i++) bell(up(t, 4 + i) + 12, t + .12 + i * .055, .02, 1.5, sfx); }
      if (n === 3) for (let i = 0; i < 9; i++) bell(up(t, 3 + i) + 12, t + .1 + i * .042, .024, 1.6, sfx);      // three at once: the night rings
    },
    bonehit: (t, e) => {
      const v = Math.max(.12, Math.min(1, e.v || 0)); if (!room('clack', v > .55 ? 7 : 4, .2, t)) return; const p = side(e), [k, o] = BONE_KEYS[e.kind] || [2, 24], c = chordAt(t);
      if (/^skull/.test(e.kind)) { hollow(t, 360 - 30 * (e.n || 0), .17 * v, p); bar(c[1] + 12, t, .04 * v, p); return; } if (e.kind === 'sword') { steel(hz(c[3] + 24), t, .028 * v, .5, p); dry(t, 1900, .05 * v, p); return; }
      bar(c[1 + (k + (e.n || 0)) % 4] + o, t, .085 * v, p);
    },
    bonewater: (t, e) => { if (e.id) hush(e.id, t); if (!room('plop', 4, .2, t)) return; const p = side(e); osc('sine', 420 + rnd() * 260, t, .09, .05, p, .002).frequency.exponentialRampToValueAtTime(1100, t + .07); hiss(t, .12, .05, 'bandpass', 1200, 2200, .9, p); },

    /* ---- bow and arrow ---- */
    draw: (t, e) => { const p = side(e); for (let i = 0; i < 17; i++) { const u = i / 17, q = t + .1 + .66 * (1 - Math.pow(1 - u, 1.35)) + rnd() * .012, f = 190 + 150 * u; osc('sawtooth', f, q, .024, .06 + .045 * u, p, .001); hiss(q, .026, .26 + .16 * u, 'bandpass', f * 4.6, f * 4.2, 6, p, .001); hiss(q, .012, .07 + .05 * u, 'bandpass', 2600 + 900 * u, 2200, 4, p, .0008); } },      // wood under strain: it slips in little jerks, faster and higher
    aim: (t, e) => { const p = side(e); dry(t, 1700, .05, p); osc('sine', hz(up(t, 3) + 36), t, .5, .026, p, .004); osc('sine', hz(up(t, 3) + 36) * 1.5, t, .3, .012, p, .004); },      // the creaking stops, one clear note: now
    loose: (t, e) => { const p = side(e); osc('triangle', 208, t, .22, .13, p, .001).frequency.exponentialRampToValueAtTime(150, t + .16); osc('sine', 416, t, .1, .06, p, .001); hiss(t, .02, .14, 'highpass', 1500, 900, .7, p, .0008); whoosh(t, .14, .12, 900, 3600, 1.4, p); },
    /* the arrow sings until it meets something, and moves from one ear towards the other */
    whistle: (t, e) => {
      hush(e.id, t); if (!room('arrow', 4, .8, t)) return; const fast = e.v > 1.2, pn = pan(e.pan || 0, blow), g = ctx.createGain(), dur = fast ? .7 : 1.5, v = fast ? .034 : .03, f = fast ? 2500 : 1950;
      if (pn.pan) { pn.pan.setValueAtTime(e.pan || 0, t); pn.pan.linearRampToValueAtTime(e.to === undefined ? e.pan || 0 : e.to, t + 1); } g.connect(pn); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + (fast ? .05 : .32)); g.gain.setTargetAtTime(0, t + dur * .7, dur * .12);
      const o = ctx.createOscillator(), o2 = ctx.createOscillator(), w = ctx.createOscillator(), wg = ctx.createGain(); o.type = o2.type = 'sine'; o.frequency.setValueAtTime(f, t); o.frequency.linearRampToValueAtTime(f * .8, t + dur); o2.frequency.setValueAtTime(f * 1.52, t); o2.frequency.linearRampToValueAtTime(f * 1.2, t + dur); w.frequency.value = 17; wg.gain.value = 34; w.connect(wg); wg.connect(o.frequency); const half = ctx.createGain(); half.gain.value = .35; o.connect(g); o2.connect(half); half.connect(g);
      const s = ctx.createBufferSource(), b = F('bandpass', f * 1.3, 5), ng = ctx.createGain(); s.buffer = T.white; s.loop = true; ng.gain.value = 1.7; s.connect(b); b.connect(ng); ng.connect(g); for (const q of [o, o2, w]) { q.start(t); q.stop(t + dur * 1.4); } s.start(t, rnd()); s.stop(t + dur * 1.4); voices[e.id] = { g, end: t + dur * 1.4 };
    },
    arrowhit: (t, e) => {
      hush(e.id, t); const p = side(e); if (e.how === 'hero') return;
      if (e.how === 'stick') { sink(210, 85, t, .09, .2, p); (bits[e.material === 'earth' ? 'flesh' : 'wood'])(t, 1, .8, p); for (let i = 0; i < 8; i++) osc('triangle', 118 - i, t + .02 + i * .034, .03, .05 * (1 - i / 8), p, .004); }      // thud, and the shaft trembles
      if (e.how === 'break') { bits.stone(t, .8, 1.1, p); bits.wood(t + .01, .7, 1.5, p); } if (e.how === 'cut') { steel(1760, t, .03, .4, p); bits.wood(t, .9, 1.6, p); dry(t + .03, 1500, .04, p); }
      if (e.how === 'back') { steel(1174.7, t, .07, .9, p); steel(2349, t + .008, .03, .7, p); hiss(t, .03, .2, 'bandpass', 3800, 2400, 1.2, p, .0008); sink(220, 90, t, .07, .1, p); }
    },

    /* ---- the hero is hurt: his own body, no voice ---- */
    herohurt: (t, e) => { const p = side(e); sink(170, 52, t, .2, .2, p); hiss(t, .1, .17, 'lowpass', 1100, 260, .8, p, .001); hiss(t, .035, .2, 'bandpass', 2100, 1100, 1, p, .001); if (e.from === 'sword') steel(930, t, .026, .35, p); felt(chordAt(t)[2] - 12, t + .015, .2, .07, sfx); felt(chordAt(t)[2] - 15, t + .11, .3, .05, sfx); },
    herodown: (t, e) => { const p = side(e); sink(92, 32, t + .1, .5, .18, p); hiss(t + .1, .16, .12, 'lowpass', 700, 160, .7, p); steel(587, t + .22, .05, 1.2, p); hiss(t + .2, .05, .1, 'bandpass', 1900, 1000, 1, p, .001); [64, 59, 55, 52].forEach((m, i) => felt(m, t + .18 + i * .17, .6, .06, sfx)); },
    heroback: t => { hiss(t, .7, .05, 'bandpass', 500, 2400, .9, sfx, .25); const c = chordAt(t); [c[1], c[2], c[3], c[4], c[2] + 12].forEach((m, i) => bell(m + 12, t + .05 + i * .075, .042, 1.9, sfx)); }
  };
  function hush(id, t) { const o = voices[id]; if (!o) return; delete voices[id]; if (o.end < t) return; try { o.g.gain.cancelScheduledValues(t); o.g.gain.setTargetAtTime(0, t, .012); } catch (e) { /* already gone */ } }
  const old = { break: on.break }; Object.assign(on, own);
}
if (typeof module !== 'undefined') module.exports = { monsterSounds };
