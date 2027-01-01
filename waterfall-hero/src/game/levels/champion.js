/* Level one played by itself: somebody who knows the toys and uses them, and the sword for the rest. He sees the world and answers to it, and presses only
   the buttons. Used by the page (level-one.html#demo), by level-test.cjs (champ) and by the film. Steps as in levels/tour.js, and some more: see CHAMPION_DO.
   CHAMPION: [place, what must have happened by its end, steps] */
const CHAMPION = [
  ['pool', 'lift hurl break', [['wait', 70], ['go', 322], ['take', 'rock20', 330, 360], ['wait', 12], ['aim', 440, 70], ['throw', 1], ['fight', 380, 480]]],
  ['garden', 'hurl break smash', [['go', 578], ['take', 'rock20', 580, 632], ['aim', 690, 62], ['throw', 1], ['fight', 640, 790], ['go', 800], ['slam', 840], ['wait', 30], ['go', 852], ['jump', 872, 1]]],
  ['bridge', 'cutrope', [['go', 950], ['combo', 1], ['combo', 1], ['wait', 30], ['fight', 940, 990], ['go', 984], ['jump', 1038, 1], ['go', 1055], ['jump', 1107, 1]]],
  ['river', 'break hurl', [['fight', 1100, 1210], ['take', 'rock20', 1180, 1214], ['go', 1212], ['aim', 1356, 90], ['throw', 1], ['wait', 30], ['go', 1326], ['fight', 1300, 1390], ['go', 1387], ['jump', 1434, 1], ['take', 'rock20', 1430, 1470], ['aim', 1530, 60], ['throw', 1], ['wait', 20], ['go', 1459], ['jump', 1510, 1], ['fight', 1490, 1590], ['go', 1581], ['jump', 1630, 1], ['fight', 1610, 1680], ['go', 1655], ['jump', 1706, 1], ['go', 1716]]],
  ['cave', 'snap break', [['go', 1940], ['high', 1], ['wait', 70], ['fight', 1950, 2080], ['go', 2092]]],
  ['chain', 'shatter break', [['go', 2150], ['combo', 1], ['wait', 30], ['fight', 2140, 2310]]],
  ['wall', 'smash break', [['go', 2390], ['take', 'rock20', 2396, 2420], ['throw', 1], ['wait', 20], ['breach', 2450], ['fight', 2460, 2640], ['go', 2664]]],
  ['tower', 'felled break', [['go', 2856], ['chop', 2872, 1], ['wait', 40], ['fight', 2850, 3000]]],
  ['lamp', 'cutrope break', [['go', 3036], ['air', 3050], ['wait', 20], ['fight', 3000, 3170], ['chop', 3158, 1], ['wait', 40], ['fight', 3100, 3240], ['go', 3262]]],
  ['glade', 'felled break', [['go', 3426], ['combo', 1], ['combo', 1], ['wait', 40], ['fight', 3430, 3590]]],
  ['shrine', 'hurl break', [['go', 3690], ['take', 'rock34', 3710, 3740], ['throw', 1], ['wait', 30], ['fight', 3690, 3980], ['go', 3990]]],
  ['crest', 'hurl break', [['take', 'rock34', 3996, 4070], ['go', 4030], ['throw', 1], ['wait', 30], ['take', 'rock34', 3996, 4080], ['go', 4036], ['throw', 1], ['wait', 60], ['fight', 4120, 4306]]],
  ['gorge', 'hurl break', [['go', 4305], ['jump', 4354, 1], ['go', 4391], ['jump', 4443, 1], ['take', 'rock20', 4450, 4490], ['throw', 1], ['wait', 20], ['go', 4481], ['jump', 4532, 1], ['fight', 4510, 4640], ['go', 4680]]],
  ['stand', 'wavestart gateopen', [['stand'], ['wait', 420], ['go', 5150], ['wait', 90]]]
];
const CHAMPION_DO = ({ sim, S, W, t, run, held, miss }) => {
  const L = 1, R = 2, J = 4, A = 8, B = 16, G = 32, all = sim.monsters.all, up = m => !/asleep|broken|gone/.test(m), foes = (a, b) => all.filter(q => up(q.state.mode) && !q.state.sink && q.state.x > a && q.state.x < b && S.foot - q.state.y < 100).sort((p, q) => Math.abs(p.state.x - S.x) - Math.abs(q.state.x - S.x));
  let quiet = 0, beat = 0, idle = 0;
  /* walks up to the nearest one and strikes in a steady beat; an arrow on its way is cut down or jumped over; who stands too high is fetched with a jump, or the blade */
  function strike(f) {
    const s = f.state, d = s.x - S.x, a = Math.abs(d), dir = d > 0 ? R : L, high = S.y - s.y, arrow = sim.monsters.arrows.find(q => q.state.at === 'fly' && q.state.by === 'monster' && Math.abs(q.state.x - S.x) < 40 && (S.x - q.state.x) * q.state.vx > 0); beat++;
    if (held()) return Math.sign(d) !== S.face ? dir : beat % 24 < 7 ? G : 0; if (arrow) return (Math.sign(arrow.state.x - S.x) !== S.face ? (arrow.state.x > S.x ? R : L) : 0) | (beat % 14 < 7 ? A : 0);
    if (Math.abs(high) > 30) { if (S.blade.at === 'hand' && a < 130 && a > 30 && high > 0 && high < 60 && S.ground && beat % 90 < 30) return J | (S.face !== Math.sign(d) ? dir : 0); if (!S.ground && S.blade.at === 'hand' && Math.abs(S.y - s.y) < 14 && a > 24) return B; if (high > 30 && a < 40) return (S.ground ? (beat % 70 < 40 ? J : 0) : J | (S.y < s.y + 18 && beat % 14 < 7 ? A : 0)) | (a > 12 ? dir : 0); }
    if (a > 34) return run(s.x - Math.sign(d) * 30, 4) < 0 ? 0 : Math.max(0, run(s.x - Math.sign(d) * 30, 4)); if (Math.sign(d) !== S.face && a > 2) return dir; return beat % 15 < 7 ? A : 0;
  }
  return {
    /* until nobody stands between a and b any more, and nobody rises */
    fight: (a, b) => { if (t.n === 0) quiet = idle = 0; const f = foes(a - 40, b + 40)[0], rising = (sim.monsters.coming(a, b) && ++idle < 300) || all.some(q => q.state.mode === 'asleep' && q.state.late >= 0 && q.state.x > a && q.state.x < b); if (!f && !rising) { if (++quiet > 30) return -1; return 0; } if (f) idle = 0; const near = f ? 0 : sim.monsters.coming(a, b); if (near && idle > 60 && Math.abs(near - S.x) < 46) return S.ground && near - 50 < a || (near < S.x && S.x < b) ? R : L; quiet = 0; if (t.n > 120 * 25) { miss('the fight does not end'); return -1; } return f ? strike(f) : 0; },
    /* goes on until the first one is so near that the throw reaches him */
    aim: (x, far) => { const f = foes(S.x, x + 60)[0], at = f ? f.state.x : x; if (at - S.x < far + 8 || t.n > 260) return Math.abs(S.vx) > 30 ? 0 : S.face < 0 ? R : -1; return Math.max(0, run(at - far, 4)); },
    /* a jump, and the blade level with what hangs there */
    high: d => t.n > 60 ? -1 : t.n < 2 && S.face !== d ? (d > 0 ? R : L) : t.n < 20 ? J : t.n < 27 ? J | B : 0,
    /* a jump with a cut at its top */
    air: x => { if (t.n > 150) return -1; if (S.ground && t.n < 90) return S.x < x - 14 ? R | (S.x > x - 34 ? J : 0) : J; return (S.vy > -160 && t.n % 14 < 7 ? A : 0) | (S.vy < 0 ? J : 0); },
    /* strikes at x until what stands there has fallen */
    chop: (x, d) => { if (t.n > 560) return -1; const wood = W.P.b.find(q => q.on && /^(frame|pine)$/.test(q.kind) && Math.abs(q.x - x) < 9); if (!wood) return -1; const f = foes(S.x - 42, S.x + 42)[0]; if (f && Math.abs(f.state.y - S.y) < 20) return strike(f); const at = x - d * 22; if (Math.abs(S.x - at) > 7) return Math.max(0, run(at, 5)); if (S.face !== d) return d > 0 ? R : L; return t.n % 15 < 7 ? A : 0; },
    breach: x => { if (t.n > 560 || !W.P.b.some(q => q.on && q.kind === 'wall' && Math.abs(q.x - x) < 9)) return -1; return Math.abs(S.x - x + 40) > 9 ? Math.max(0, run(x - 40, 6)) : S.face < 0 ? R : t.n % 15 < 7 ? A : 0; },
    /* the last stand: throws what lies at hand while they are still far, and the sword for who comes near */
    stand: () => {
      if (S.gate || t.n > 120 * 200) return -1; if (sim.stand.at === 'won') return 0; if (/quiet|again/.test(sim.stand.at)) return run(4740, 4) < 0 ? 0 : Math.max(0, run(4740, 4)); const f = foes(0, 1e9)[0], d = f ? Math.abs(f.state.x - S.x) : 999; if (!f) { const q = held() || t.n % 600 > 300 ? null : W.P.b.find(q => q.on && /^rock(20|34)$/.test(q.kind) && q.mode === 1 && q.x > 4680 && q.x < 4990 && Math.abs(q.x - S.x) < 60); if (q && S.grab.at === 'free') { if (S.grab.cand >= 0 && P(S.grab.cand) === q) return t.n % 40 < 7 ? G : 0; return Math.abs(S.x - q.x) > 20 ? Math.max(0, run(q.x, 18)) : S.x < q.x ? R : L; } return S.x < 4760 ? R : S.x > 4880 ? L : 0; }
      if (held() && S.grab.at === 'carry') { if (Math.abs(f.state.y - S.y) > 30 && d < 300) return d > 70 ? Math.max(0, run(f.state.x, 60)) : strike(f); if (d > 130) return f.state.x > S.x ? R : L; return f.state.mode === 'waking' && f.state.t < .7 ? 0 : strike(f); }
      if (d > 48 && S.grab.at === 'free' && S.grab.cand >= 0 && /^(rock20|rock34|log|jar|pot|lump)$/.test(P(S.grab.cand).kind) && t.n % 40 < 7) return G; return strike(f);
    }
  };
  function P(n) { return W.P.b[n]; }
};
function makeChampion(sim, only) { const t = makeTour(sim, only, CHAMPION, CHAMPION_DO), over = () => t.done || sim.S.mode === 'end'; return Object.defineProperties(t, { over: { get: over }, length: { get: () => over() ? 0 : 1e9 } }); }
if (typeof module !== 'undefined') module.exports = { makeChampion, CHAMPION };
