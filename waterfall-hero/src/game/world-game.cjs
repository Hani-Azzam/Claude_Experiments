/* the Proving Ground without a browser: for tests, pictures and films (node-game.cjs does the same for the river level) */
const fs = require('fs'), path = require('path'), png = require('./png.cjs'), A = path.join(__dirname, '../../assets/'), J = f => JSON.parse(fs.readFileSync(A + f)), read = f => fs.readFileSync(path.join(__dirname, f), 'utf8');
const RULES = ['hero-sim.js', 'bodies.js', 'things.js', 'grab.js', 'sim.js', 'regrow.js', 'levels/proving.js', 'levels/tour.js'], LOOKS = ['font.js', 'hero-view.js', 'slam-view.js', 'render.js', 'things-fx.js', 'things-view.js', 'view.js'];
const run = (files, give) => new Function(`"use strict";${files.map(read).join('\n')}\n;return {${give}};`)();      // like in the page: one scope, real globals
/* only the rules: fast, for tests */
function rules() { const M = run(RULES, 'makeSim,makeProving,makeTour,addRegrow,KINDS,POSES,HANDS,MATERIALS'), art = J('things.json').sprites, { LV, GRID } = M.makeProving(J('level.json'), art); const sim = M.makeSim(LV, GRID, art); M.addRegrow(sim); sim.reset(); return { M, LV, GRID, sim }; }
function load(vw, vh, emit, fh = vh) {
  const M = run([...RULES, ...LOOKS], 'makeSim,makeProving,makeTour,addRegrow,makeRenderer,makeView,addHero,addThings,paintWorld'), SPR = J('sprites.json'), assets = { layers: {}, sprites: png.read(A + 'sprites.png') };
  const T = J('things.json'), { LV, GRID } = M.makeProving(J('level.json'), T.sprites); for (const k of ['sky', 'far', 'hills', 'mid', 'bank', 'fg']) assets.layers[k] = png.read(A + k + '.png'); assets.things = M.addThings(SPR, png.read(A + 'things.png'), T); Object.assign(assets.layers, M.paintWorld(LV, SPR, assets.layers.fg));
  assets.hero = M.addHero(SPR, png.read(A + 'hero.png'), J('hero.json')); const sim = M.makeSim(LV, GRID, T.sprites); M.addRegrow(sim); sim.reset(); const R = M.makeRenderer(assets, LV, J('palette.json'), SPR); R.size(vw, vh, fh); const view = M.makeView(sim, R, assets, SPR, emit || (() => {})); view.V.touch = true; view.reset();
  const shot = (out, k, o = 0, W = vw * k) => { const { pal } = view.draw(); out = out || Buffer.alloc(W * fh * k * 3); for (let y = 0; y < fh; y++) { const row = Buffer.alloc(vw * k * 3); for (let x = 0, q = 0; x < vw; x++) { const c = pal[R.fb[y * vw + x]]; for (let i = 0; i < k; i++) { row[q++] = c & 255; row[q++] = c >> 8 & 255; row[q++] = c >> 16 & 255; } } for (let i = 0; i < k; i++) row.copy(out, o + (y * k + i) * W * 3); } return out; };
  const put = (x, y) => { const S = sim.S; S.x = x; S.y = y; S.vx = S.vy = 0; S.ground = false; S.kind = 1; S.standing = -1; view.snap(); };
  return { M, sim, R, view, shot, LV, put, png };
}
module.exports = { load, rules, png };
