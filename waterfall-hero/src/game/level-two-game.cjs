/* level two without a browser, from the same list of files as the page (build-two.cjs).
     rules(what, o)            fast, only the rules. what: 'level2' or 'people'; o.change(L) may change the level before it is made -> { M, L, LV, sim, S }
     load(what, vw, vh, fh)    with pictures: also view, R, put(x, y), png(file, k) writes a picture k times as large, step(n, buttons) plays n steps */
const fs = require('fs'), path = require('path'), png = require('./png.cjs'), B = require('./build-two.cjs'), A = B.A, J = f => JSON.parse(fs.readFileSync(A + f));
const NAMES = 'makeSim,addTwo,makePlace,addMonsters,addRegrow,makeRunner,KINDS,HEALTH,LEFT,RIGHT,JUMP,ATTACK,SPECIAL', LOOK = ',makeRenderer,makeView,addHero,addThings,paintWorld,loadTwo';
const run = (files, give) => new Function(`"use strict";${files.map(f => B.marks(fs.readFileSync(path.join(B.D, f), 'utf8'), 1).replace(/\nif \(typeof (module|require)[^\n]*\n?/g, '\n')).join('\n')}\n;return {${give}};`)();
function start(M, what, T, o = {}) {
  const art = Object.assign({}, J('things.json').sprites, ...Object.values(T.sheets).map(q => q.sprites)), L = M.make(J('level.json'), art); if (o.change) o.change(L);
  const sim = M.makeSim(L.LV, L.GRID, art); M.addMonsters(sim, { monsters: [] }, null); M.addTwo(sim, L); M.addRegrow(sim); sim.reset(); return { M, L, LV: L.LV, sim, S: sim.S };
}
const maker = what => ',make:' + (what === 'people' ? 'makePeopleTest' : 'makeLevelTwo');
function rules(what = 'level2', o) { return start(run(B.files(B.RULES, what), NAMES + maker(what)), what, B.art(what), o); }
function load(what = 'level2', vw = 195, vh = 320, fh = vh, o) {
  const T = B.art(what), M = run(B.files([...B.RULES, ...B.LOOKS], what), NAMES + LOOK + maker(what)), SPR = J('sprites.json'), assets = { layers: {}, sprites: png.read(A + 'sprites.png') }, pic = k => png.read(A + k + '.png');
  assets.hero = M.addHero(SPR, pic('hero'), J('hero.json')); assets.things = M.addThings(SPR, pic('things'), J('things.json')); const g = start(M, what, T, o), { sim, LV } = g; Object.assign(assets.layers, M.paintWorld(LV, SPR)); M.loadTwo(assets, SPR, pic, LV, T);
  const R = M.makeRenderer(assets, LV, J('palette.json'), SPR); R.size(vw, vh, fh); const view = M.makeView(sim, R, assets, SPR, () => {}); view.V.touch = true; view.reset();
  const shot = (out, k, at = 0, W = vw * k) => { const { pal } = view.draw(); out = out || Buffer.alloc(W * fh * k * 3); for (let y = 0; y < fh; y++) { const row = Buffer.alloc(vw * k * 3); for (let x = 0, q = 0; x < vw; x++) { const c = pal[R.fb[y * vw + x]]; for (let i = 0; i < k; i++) { row[q++] = c & 255; row[q++] = c >> 8 & 255; row[q++] = c >> 16 & 255; } } for (let i = 0; i < k; i++) row.copy(out, at + (y * k + i) * W * 3); } return out; };
  return Object.assign(g, { R, view, assets, shot, put(x, y) { if (!view.V.started) view.start(); sim.two.put(x, y); view.snap(); }, step(n = 1, buttons = 0) { if (!view.V.started) view.start(); for (let i = 0; i < n; i++) view.advance(typeof buttons === 'function' ? buttons : () => buttons); }, png(file, k = 2) { png.writeRGB(file, vw * k, fh * k, shot(null, k)); } });
}
module.exports = { rules, load, png };
