/* The demonstration: a player made of code who visits every station of the Proving Ground and tries everything out. He sees the world and answers to it
   (so he also copes with another window width or a changed rule), and presses only the six buttons. Used by the page (#demo), the tests and the film.
   TOUR: [station, what must have happened by its end, steps]. A step is [what, ...]; see DO. Every step has a time limit; what went wrong is in tour.missed. */
const TOUR = [
  ['hand', 'clank lift hurl smash pulled', [['wait', 50], ['go', 42], ['hit', -1], ['wait', 10], ['take', 'rock12', 110, 145], ['wait', 45], ['throw', -1], ['wait', 50], ['take', 'pot', 170, 215], ['wait', 25], ['throw', -1], ['wait', 50], ['go', 166], ['combo', 1], ['wait', 50]]],
  ['slab', 'grit setdown hurl smash crack slam', [['go', 246], ['jump', 276], ['wait', 45], ['grab', 'slab48'], ['wait', 50], ['go', 284], ['lay', 1], ['wait', 45], ['jump', 312], ['wait', 30], ['jump', 336], ['wait', 30], ['grab', ''], ['wait', 35], ['throw', 1], ['wait', 90], ['go', 392], ['slam', 424], ['wait', 70], ['go', 470], ['combo', -1], ['wait', 50]]],
  ['rock', 'strain pulled setdown thud smash', [['take', 'rock20', 494, 545], ['wait', 30], ['throw', -1], ['wait', 60], ['take', 'rock34|rock20', 540, 590], ['wait', 50], ['go', 588], ['lay', 1], ['wait', 190], ['go', 690], ['combo', 1], ['wait', 30], ['hit', 1], ['wait', 40]]],
  ['hang', 'land cutrope smash', [['go', 962], ['jump', 1000], ['wait', 100], ['hit', 1], ['wait', 60], ['take', 'raft44', 970, 1060], ['wait', 50], ['throw', -1], ['wait', 70], ['go', 992], ['combo', -1], ['wait', 10], ['combo', -1], ['wait', 110], ['go', 1092], ['jump', 1110, 1], ['wait', 60], ['hit', 1], ['wait', 60]]],
  ['pine', 'needles felled strain pulled bash hurl', [['go', 1180], ['take', 'pine', 1186, 1310], ['wait', 50], ['go', 1206], ['face', 1], ['smash'], ['wait', 50], ['smash'], ['wait', 60], ['throw', -1], ['wait', 90], ['go', 1262], ['hit', -1], ['wait', 30], ['hit', -1], ['wait', 30], ['hit', -1], ['wait', 120]]],
  ['bridge', 'creak plank', [['go', 1422], ['wait', 20], ['jump', 1470, 1], ['wait', 55], ['jump', 1486, 1], ['wait', 60], ['combo', 1], ['wait', 90], ['go', 1524], ['take', 'rock34|rock20|lump|log|trunk|pulled', 1530, 1620], ['wait', 30], ['throw', -1], ['wait', 90]]],
  ['water', 'plunge skim part', [['take', 'slab28|half', 1600, 1660], ['wait', 20], ['throw', 1], ['wait', 110], ['go', 1710], ['jump', 1778, 1], ['wait', 30], ['blade', 1], ['wait', 50], ['go', 1792, 1], ['jump', 1856, 1], ['hit', 1], ['wait', 25], ['hit', 1], ['wait', 25], ['hit', 1], ['wait', 50], ['go', 1888], ['wait', 80]]],
  ['crystal', 'ring shatter lift', [['take', 'glow|cluster', 1940, 2230], ['wait', 60], ['go', 2176], ['wait', 20], ['throw', -1], ['wait', 90], ['go', 2122], ['combo', -1], ['wait', 130]]],
  ['leaf', 'boing cut', [['go', 2444], ['jump', 2476, 1], ['bounce', 2476, 230], ['bounce', 2544, 230], ['wait', 30], ['go', 2510], ['combo', 1], ['wait', 50]]],
  ['fire', 'spill ignite', [['take', 'lamp', 2200, 2300], ['wait', 60], ['go', 2318], ['face', 1], ['smash'], ['wait', 20], ['smash'], ['wait', 30], ['go', 2256], ['face', 1], ['wait', 420]]],
  ['wall', 'crack smash shock', [['go', 2580], ['combo', 1], ['wait', 30], ['combo', 1], ['wait', 120], ['go', 2640], ['combo', 1], ['wait', 60], ['combo', 1], ['wait', 90], ['go', 2646], ['slam', 2666], ['wait', 70]]],
  ['all', 'smash hurl bash', [['go', 2712], ['hit', 1], ['wait', 20], ['hit', 1], ['wait', 50], ['take', 'rock34|rock20', 2740, 2860], ['wait', 30], ['smash'], ['wait', 60], ['throw', 1], ['wait', 90], ['take', 'pine|trunk|log|raft44|slab48|half|lump', 2780, 2940], ['wait', 40], ['throw', 1], ['wait', 80], ['go', 2930], ['combo', 1], ['wait', 50], ['combo', 1], ['wait', 200]]]
];
function makeTour(sim, only, plan = TOUR, more = null) {      // another plan, and steps of its own, for another level: levels/champion.js
  const S = sim.S, W = sim.world, L = 1, R = 2, J = 4, A = 8, B = 16, G = 32, list = []; for (const [name, must, steps] of plan) if (!only || name === only) { list.push(['station', name, must.split(' ')]); list.push(...steps); list.push(['check']); }
  const t = { i: 0, n: 0, done: false, station: '', must: [], seen: {}, all: {}, missed: [], log: [], x0: 0, still: 0, hop: 0, phase: 0, press: 0 };
  const miss = why => t.missed.push(`${t.station} #${t.i} ${JSON.stringify(list[t.i])}: ${why} at x ${Math.round(S.x)}, y ${Math.round(S.y)}`), toward = x => S.x < x ? R : L, held = () => S.grab.b >= 0;
  /* runs to x; what is in his way he jumps over */
  function run(x, near = 3) {
    if (Math.abs(S.x - x) <= near) return Math.abs(S.vx) > 30 ? (S.vx > 0 ? L : R) : -1; let b = toward(x); t.still = Math.abs(S.x - t.x0) < .25 ? t.still + 1 : 0; t.x0 = S.x; if (t.hop > 0) { t.hop--; return b | J; } if (t.still > 9 && S.ground) { t.hop = 30; t.still = 0; }
    const d = x > S.x ? 1 : -1, gap = S.ground && !W.rock(S.x + d * 16, S.y + 22) && !sim.support(S.x + d * 15, S.y - 8, S.y + 24, S.t); if (gap && Math.abs(x - S.x) > 20 && Math.abs(S.vx) > 70) t.hop = 34; return b;
  }
  const tap = (b, len = 7) => t.n < len ? b : 0;
  const DO = {                                                     // each gives the buttons for this step, or -1 when it is finished
    station: (name, must) => { t.station = name; t.must = must; t.seen = {}; return -1; },
    check: () => { for (const m of t.must) if (!t.seen[m]) t.missed.push(`${t.station}: no "${m}"`); return -1; },
    wait: n => t.n >= n ? -1 : 0, go: (x, near) => { const q = run(x, near); if (q < 0) return -1; if (t.n > 900) { miss('did not get there'); return -1; } return q; },
    face: d => S.face === d ? -1 : d > 0 ? R : L,
    /* a leap that comes down at x; hard: as high as he can */
    jump: (x, hard) => { if (t.n === 0) t.phase = 0; if (!t.phase && !S.ground && t.n > 4) t.phase = 1; if ((t.phase && S.ground) || S.events.some(e => e.type === 'boing' && e.hero)) return -1; if (t.n > 200) { miss('hangs in the air'); return -1; } const d = x - S.x, lead = S.vx * .16; return (Math.abs(d - lead) > 3 ? (d > lead ? R : L) : 0) | (t.n < (hard ? 60 : 34) ? J : 0); },
    /* stays on the mushroom at x for n steps, holding jump to be thrown high */
    bounce: (x, n) => { if (t.n > n && S.ground) return -1; if (t.n > n + 300) return -1; const d = x - S.x, lead = S.vx * .14; return (Math.abs(d - lead) > 3 ? (d > lead ? R : L) : 0) | (t.n % 40 < 34 || !S.ground ? J : 0); },
    /* jumps towards x and comes straight down there with the sword, through whatever can break */
    slam: x => { if (t.n === 0) t.phase = 0; if (S.slam.at === 'hit' || S.mode !== 'play') t.phase = 9; if (t.phase === 9) return S.slam.at ? 0 : -1; if (t.n > 400) { miss('no slam'); return -1; } const d = x - S.x, b = Math.abs(d) > 3 && !S.slam.at ? (d > 0 ? R : L) : 0; if (S.slam.at) return b; if (S.ground) { t.phase = 1; return b | (t.n % 30 > 3 ? J : 0); } if (t.phase === 1 && S.vy < -50) return b | J; t.phase = Math.min(8, t.phase + 1); return b | (t.phase > 4 && Math.abs(d) < 14 ? J : 0); },
    grab: kind => { if (held() && S.grab.at === 'carry') return -1; if (t.n > 260) { miss('nothing in his hands'); return -1; } if (S.grab.at !== 'free') return 0; if (t.n % 60 < 8) { const c = S.grab.cand >= 0 ? W.P.b[S.grab.cand].kind : ''; if (kind && c !== kind) return t.n > 20 ? (S.face > 0 ? R : L) : 0; return G; } return 0; },
    /* walks up to the nearest thing of these kinds between x0 and x1 and lifts it */
    take: (kinds, x0, x1) => {
      if (held() && S.grab.at === 'carry') return -1; if (t.n > 700) { miss('could not take it'); return -1; } if (S.grab.at !== 'free') return 0; const re = new RegExp(`^(${kinds})$`), c = S.grab.cand >= 0 ? W.P.b[S.grab.cand] : null; if (t.press > 0) { t.press--; return G; } if (c && ((re.test(c.kind) && c.x > x0 && c.x < x1) || t.n > 200) && Math.abs(S.vx) < 40) { t.press = 6; return G; }
      let b = null; for (const q of W.P.b) if (q.on && q.mode !== 3 && re.test(q.kind) && q.x > x0 && q.x < x1 && (!b || Math.abs(q.x - S.x) < Math.abs(b.x - S.x))) b = q; if (!b) { if (t.n > 60 && !c) { miss('there is none'); return -1; } return 0; } const side = S.x < b.x ? -1 : 1, q = run(b.x + side * (b.ghost && !b.deep ? 5 : (b.x1 - b.x0) / 2 + 5), 4); return q < 0 ? (S.face === -side ? 0 : side < 0 ? R : L) : q;
    },
    throw: d => { if (t.n === 0 && !held()) { miss('has nothing to throw'); return -1; } if (S.face !== d && t.n < 20) { t.n = 1; return d > 0 ? R : L; } if (t.n > 22 && !held()) return -1; if (t.n > 120) { miss('still holds it'); return -1; } return t.n >= 8 && t.n < 15 ? G : 0; },
    lay: d => { if (t.n === 0 && !held()) { miss('has nothing to set down'); return -1; } if (t.n < 3 && S.face !== d) return d > 0 ? R : L; if (!held() && t.n > 20) return -1; if (t.n > 160) { miss('found no room'); return -1; } return t.n % 80 > 4 && t.n % 80 < 50 ? G : 0; },
    smash: () => t.n > 50 ? -1 : tap(A), hit: d => t.n > 26 ? -1 : t.n < 3 && S.face !== d ? (d > 0 ? R : L) : t.n < 11 ? A : 0,
    combo: d => t.n > 105 ? -1 : t.n < 2 && S.face !== d ? (d > 0 ? R : L) : [3, 24, 47].some(a => t.n >= a && t.n < a + 8) ? A : 0, blade: d => { if (t.n > 20 && S.blade.at === 'hand') return -1; if (t.n > 260) return -1; return t.n < 3 && S.face !== d ? (d > 0 ? R : L) : t.n < 12 ? B : 0; }
  };
  if (more) Object.assign(DO, more({ sim, S, W, t, run, miss, held, toward, DO }));
  /* called once for every step of the rules */
  t.next = () => {
    for (const e of S.events) { t.seen[e.type] = (t.seen[e.type] || 0) + 1; t.all[e.type] = (t.all[e.type] || 0) + 1; } if (S.mode !== 'play') return 0;
    for (let k = 0; k < 8 && t.i < list.length; k++) { const [what, ...a] = list[t.i]; if (t.n === 0) { t.still = t.hop = 0; t.x0 = -9; } const b = DO[what](...a); if (b >= 0) { t.n++; return b; } t.i++; t.n = 0; } t.done = t.i >= list.length; return 0;
  };
  const first = list.find(q => q[0] === 'go' || q[0] === 'take'); t.from = only && first ? Math.max(30, first[first[0] === 'go' ? 1 : 2] - 40) : 0;      // one station alone: he starts close to it
  Object.defineProperty(t, 'length', { get: () => t.done ? 0 : 1e9, configurable: true }); return t;
}
if (typeof module !== 'undefined') module.exports = { makeTour, TOUR };
