/* Level two, sound: audio.js calls this once with its instruments. Every team adds its sounds to on[event] = (t, e) => ..., and may give back { setAmb(a, t) } for what sounds all the time. docs/level-two.md */
function twoSounds(Z) {
  const { on, sfx, blow, hiss, sink, kal, bell, whoosh, chordAt } = Z;
  /* plain first sounds for the events of the plan; a team that sets its own takes their place */
  Object.assign(on, {
    caught: (t, e) => { sink(150, 60, t, .12, .14); hiss(t, .09, .12, 'bandpass', 900, 500, .9, blow); if (e.n > 1) [0, 1, 2].forEach(i => bell(chordAt(t)[1 + i] + 12, t + .08 * i, .05, 1.4, sfx)); },
    shoved: t => { whoosh(t, .18, .16, 500, 1700, 1); sink(120, 44, t + .05, .2, .14); }, personhurt: (t, e) => hiss(t, .07, .1, 'bandpass', 1100, 500, .9, blow), persondown: t => { sink(130, 44, t + .08, .2, .14); hiss(t + .08, .16, .08, 'lowpass', 700, 200, .7, blow); },
    personrise: t => hiss(t, .2, .07, 'bandpass', 900, 2200, .8, sfx, .05), levelend: t => on.gate(t, { how: 'open' })
  });
  const mods = []; for (const f of [typeof citySounds !== 'undefined' && citySounds, typeof peopleSounds !== 'undefined' && peopleSounds, typeof shipSounds !== 'undefined' && shipSounds]) if (f) { const m = f(Z); if (m) mods.push(m); }
  return { setAmb(a, t) { for (const m of mods) if (m.setAmb) m.setAmb(a, t); } };
}
if (typeof module !== 'undefined') module.exports = { twoSounds };
