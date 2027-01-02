/* Level two, picture: the one place where the painters of the teams are called, in a fixed order from back to front. docs/level-two.md
   Colours in the picture: 0-255 the old table (letters, dust, the kit of things.js), 256-319 the hero, 320-379 people, 380-383 the heart, 384-511 thief and shopkeeper, 512-767 the city, 768-1023 the ship */
const TABLE = { people: [320, 60], thief: [384, 128], city: [512, 255], ship: [768, 255] };

/* assets/<name>.png holds numbers 0 to 254 of its own table, 255 is clear. Here they get their place in the picture. json: { colours, sprites: { name: { ax, ay, ms, loop, frames: [[x, y, w, h, (ax, ay)]] } } } */
function lifted(img, base) { const px = new Uint16Array(img.px.length); for (let i = 0; i < px.length; i++) px[i] = img.px[i] === 255 ? 255 : base + img.px[i]; return { w: img.w, h: img.h, px }; }
function loadTwo(A, SPR, pic, LV, T = TWOART) {
  A.two = T; for (const k in T.sheets) { const J = T.sheets[k], sheet = lifted(pic(k), TABLE[k][0]); if (J.colours && J.colours.length > TABLE[k][1]) throw Error(`${k}: ${J.colours.length} colours, at most ${TABLE[k][1]}`); for (const n in J.sprites) SPR[n] = Object.assign({ ax: 0, ay: 0, ms: 100 }, J.sprites[n], { sheet }); }
  for (const n of T.layers) A.layers[n] = lifted(pic(n), TABLE[n.split('-')[0]][0]);
}

function makeTwoView(sim, R, SPR, V, fx, A) {
  const S = sim.S, LV = sim.LV, two = sim.two, T = A.two, { hero, slam, things } = fx, clamp = (v, a, b) => v < a ? a : v > b ? b : v, ease = u => u < 0 ? 0 : u > 1 ? 1 : u * u * (3 - 2 * u), level = !two.PLAY.test;
  const pack = (r, g, b) => (0xff000000 | b << 16 | g << 8 | r) >>> 0;
  /* gives a table its colours; may be called at any time to try others: game.view.two.colours('city', [[r, g, b], ...]) */
  function colours(name, list) { (list || []).slice(0, TABLE[name][1]).forEach(([r, g, b], i) => { R.pal32[TABLE[name][0] + i] = pack(r, g, b); }); }
  const paints = () => { colours('city', T.palette.colours); for (const k in T.sheets) if (k !== 'city') colours(k, T.sheets[k].colours); };

  const MODS = [], use = (f, stand) => { const m = (f || stand)(sim, R, SPR, V, fx, A); if (m) MODS.push(m); return m; };
  const city = use(level && typeof makeCityView !== 'undefined' ? makeCityView : null, standCityView), ship = level && typeof makeShipView !== 'undefined' ? use(makeShipView) : null, people = use(typeof makePeopleView !== 'undefined' ? makePeopleView : null, standPeopleView), thief = level ? use(typeof makeThiefView !== 'undefined' ? makeThiefView : null, standThiefView) : null;
  const each = (n, ...a) => { for (const m of MODS) if (m[n]) m[n](...a); };

  /* ---- camera: what the rules ask for (sim.two.wish). at: where he stands in the picture, 0 to 1; keep: this x must be in it too; look, k: the middle goes to x, wholly at k = 1 ---- */
  function wantS(s) { const w = two.wish(); if (!w) return s; if (w.at !== undefined) s = w.at * R.vw; if (w.keep !== undefined) { const d = w.keep - S.x; s = clamp(s, 26 - d, R.vw - 26 - d); } return clamp(s, 28, R.vw - 28); }
  function place() { const w = two.wish(); if (w && w.look !== undefined) V.camx = Math.round(V.camx + (clamp(w.look - R.vw / 2, 0, LV.w - R.vw) - V.camx) * clamp(w.k === undefined ? 1 : w.k, 0, 1)); }

  function onEvent(e) { if (e.type === 'levelend') V.flare = 1; each('onEvent', e); }
  function tick() { each('tick'); const want = S.mode === 'play' ? two.drive() : 0, d = V.drive || 0; V.drive = d + (want - d) * DT * (want > d ? 3 : .45); }
  function reset() { paints(); V.drive = 0; each('reset'); }

  /* ---- the picture ---- */
  function draw() {
    const { camx, camy } = V, vw = R.vw, vh = R.vh, E = S.mode === 'end' ? S.modeT : 0, m = fx.monsters(), Y = y => y - camy;
    each('sky', camx, camy); each('far', camx, camy); each('back', camx, camy);
    things.behind(camx, camy); slam.behind(camx, camy); fx.parts(0); each('behind', camx, camy);
    if (S.mode !== 'lost') hero.draw(camx, camy); else if (S.modeT < .4) { const keep = S.y; S.y += S.modeT * 75; hero.draw(camx, camy, Math.round(Y(keep)) - 4); S.y = keep; } else if (S.modeT > .85) hero.draw(camx, camy);
    things.inHands(camx, camy); things.before(camx, camy); hero.swooshes(camx, camy); hero.blade(camx, camy); each('front', camx, camy); slam.before(camx, camy); fx.parts(1);
    hero.before(camx, camy); each('near', camx, camy); hero.after(); if (R.fh > vh) { R.fb.fill(INK, vh * vw); each('below', camx, camy, vh, R.fh); }
    if (S.mode === 'lost') { const t = S.modeT, big = Math.hypot(vw, vh) * .75; if (t > .3) R.iris(S.x - camx, Math.min(S.y, 300) - camy - 8, t < .85 ? big * (1 - ease((t - .3) / .5)) - 18 : big * ease((t - .85) / .4) - 18); } else R.nudge(Math.round(V.kx), Math.round(V.ky));
    m.over(); each('over', camx, camy); fx.lettering(E);
    const pal = R.palette(0, V.t * 1000, V.glow, 0, 0), kit = T.palette.kit || {}; for (const i in kit) pal[i] = pack(...kit[i]); each('shades', pal, V.t); return { pal };
  }

  /* ---- title and results ---- */
  function logo(cx, y, fade) {
    const [a, b] = LV.title, w = textW(b) * 2, x = Math.round(cx - w / 2), ok = (i, j) => fade >= 1 || B8[(j & 7) * 8 + (i & 7)] < fade, big = f => eachPixel(b, 0, 0, (i, j, r) => { for (let q = 0; q < 4; q++) f(x + i * 2 + (q & 1), y + 13 + j * 2 + (q >> 1), r); }, FONT);
    R.text(a, cx, y, CREAM2, { center: true, fade }); big((i, j) => { for (let q = -1; q < 3; q++) for (let p = -1; p < 2; p++) if (ok(i + p, j + q)) R.dot(i + p, j + q, INK); }); big((i, j, r) => { if (ok(i, j)) R.dot(i, j, r < 3 ? CREAM : r < 5 ? CREAM2 : CREAM3); });
  }
  function results() {
    if (!(V.resultsT > 0)) return null; const u = ease(V.resultsT * 1.6), vw = R.vw, w = vw > R.vh * 1.05, s = Math.floor(S.runTicks / 120), rows = [['Time', `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`], ...two.rows(), ['Things smashed', String(S.smashed)]], pw = 136, ph = 56 + rows.length * 12, x = w ? Math.max(V.safe.l + 8, Math.round(vw * .035)) : (vw - pw) >> 1, y = Math.round((w ? Math.max(V.safe.t + 4, (R.vh - ph) * .3) : V.safe.t + 6) + (1 - u) * 12), mx = x + (pw >> 1);
    R.rect(x + 2, y, pw - 4, ph, INK, u); R.rect(x, y + 2, pw, ph - 4, INK, u); R.rect(x + 2, y + 2, pw - 4, ph - 4, 21, u); for (const [a, b, c, d] of [[3, 3, pw - 6, 1], [3, ph - 4, pw - 6, 1], [3, 3, 1, ph - 6], [pw - 4, 3, 1, ph - 6]]) R.rect(x + a, y + b, c, d, 23, u); if (u < .7) return null;
    R.text('Level complete', mx, y + 11, CREAM, { center: true }); rows.forEach((r, i) => { if (V.resultsT < .7 + i * .28) return; const yy = y + 27 + i * 12; R.text(r[0], x + 13, yy, 26); for (let q = x + 17 + textW(r[0]); q < x + pw - 17 - textW(r[1]); q += 3) R.dot(q, yy + 6, 23); R.text(r[1], x + pw - 13, yy, CREAM, { right: true }); });
    if (V.resultsT < 1.9) return null; const bw = 70, bh = 17, bx = mx - (bw >> 1), by = y + ph - bh - 6; R.rect(bx + 1, by, bw - 2, bh, 8); R.rect(bx, by + 1, bw, bh - 2, 8); R.rect(bx + 1, by + 1, bw - 2, bh - 3, V.t % 1.4 < .7 ? 7 : 22); R.rect(bx + 2, by + 1, bw - 4, 1, 9); R.text('Play again', mx, by + 5, CREAM, { center: true }); return { x: bx, y: by, w: bw, h: bh };
  }

  /* what the ear gets: the keys audio.js knows, and for the teams x, zone, and what their painters add with ambience() */
  function ambience() { const a = { fall: 0, pan: 0, river: 0, cave: 0, wind: .12, night: 0, lift: 0, press: 0, lit: Math.min(8, S.lit.reduce((q, v) => q + v, 0)), end: S.mode === 'end' ? S.modeT : 0, drive: V.drive || 0, mood: S.zone, x: V.camx + R.vw / 2, zone: S.zone }; for (const q of MODS) if (q.ambience) Object.assign(a, q.ambience()); return a; }
  return { city, ship, people, thief, colours, wantS, place, onEvent, tick, reset, draw, logo, results, ambience };
}
if (typeof module !== 'undefined') module.exports = { makeTwoView, loadTwo, TABLE };
