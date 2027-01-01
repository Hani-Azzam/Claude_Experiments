/* the same game without a browser: used by the film and the still pictures */
const fs = require('fs'), path = require('path'), vm = require('vm'), png = require('./png.cjs'), A = path.join(__dirname, '../../assets/');
const J = f => JSON.parse(fs.readFileSync(A + f)), LV = J('level.json'), PAL = J('palette.json'), SPR = J('sprites.json');
function load(vw, vh, emit, fh = vh) {
  const src = ['hero-sim.js', 'sim.js', 'font.js', 'hero-view.js', 'slam-view.js', 'render.js', 'test-targets.js', 'view.js'].filter(f => fs.existsSync(path.join(__dirname, f))).map(f => fs.readFileSync(path.join(__dirname, f), 'utf8')).join('\n') + '\n;({makeSim,makeRenderer,makeView,addHero,readBreaks,unpackDemo})';
  const M = vm.runInNewContext(src, { console }), assets = { layers: {}, sprites: png.read(A + 'sprites.png') };
  for (const k of ['sky', 'far', 'hills', 'mid', 'world', 'front', 'fg', 'bank']) assets.layers[k] = png.read(A + k + '.png'); assets.layers.breaks = M.readBreaks(png.read(A + 'breaks.png'), J('breaks.json'));
  assets.hero = M.addHero(SPR, png.read(A + 'hero.png'), J('hero.json')); const sim = M.makeSim(LV, png.read(A + 'collision.png').px), R = M.makeRenderer(assets, LV, PAL, SPR); R.size(vw, vh, fh);
  const view = M.makeView(sim, R, assets, SPR, emit || (() => {})); view.V.touch = true; view.reset();
  const demo = M.unpackDemo(JSON.parse(fs.readFileSync(path.join(__dirname, 'demo.json'))).keys);
  const shot = (out, k, o = 0) => { const { pal } = view.draw(), W = vw * k; out = out || Buffer.alloc(W * fh * k * 3); for (let y = 0; y < fh; y++) { const row = Buffer.alloc(W * 3); for (let x = 0, q = 0; x < vw; x++) { const c = pal[R.fb[y * vw + x]]; for (let i = 0; i < k; i++) { row[q++] = c & 255; row[q++] = c >> 8 & 255; row[q++] = c >> 16 & 255; } } for (let i = 0; i < k; i++) row.copy(out, o + (y * k + i) * W * 3); } return out; };
  return { sim, R, view, demo, shot, LV };
}
module.exports = { load, png };
