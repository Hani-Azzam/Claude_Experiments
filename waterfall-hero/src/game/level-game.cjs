/* level one without a browser: rules(opts) fast, for tests; load(vw, vh) with pictures. Same form as world-game.cjs */
const fs = require('fs'), path = require('path'), png = require('./png.cjs'), A = path.join(__dirname, '../../assets/'), J = f => JSON.parse(fs.readFileSync(A + f)), read = f => fs.readFileSync(path.join(__dirname, f), 'utf8');
const RULES = ['hero-sim.js', 'bodies.js', 'things.js', 'grab.js', 'sim.js', 'monsters.js', 'levels/level-one.js', 'levels/tour.js', 'levels/champion.js', 'stand.js', 'regrow.js'], LOOKS = ['monsters-view.js', 'font.js', 'hero-view.js', 'slam-view.js', 'render.js', 'things-fx.js', 'things-view.js', 'view.js'];
const run = (files, give) => new Function(`"use strict";${files.map(read).join('\n')}\n;return {${give}};`)(), NAMES = 'makeSim,makeLevelOne,addMonsters,addStand,addRegrow,REGROW,KINDS,POSES,HEALTH,MONSTERS,ONE_ARENA,ONE_MONSTERS,ONE_GROUND,ONE_PETALS,ONE_LANTERNS,ONE_THINGS,skelPose,skelFrame,makeChampion,makeTour,CHAMPION_DO';
/* the scenery pieces of this level, when they are there */
const X1 = ['../../assets/level1', '../../../../../assets/level1'].map(f => path.join(__dirname, f)).find(f => !process.env.PLAIN && fs.existsSync(f + '.json') && fs.existsSync(f + '.png')), X = X1 ? { json: JSON.parse(fs.readFileSync(X1 + '.json')), png: png.read(X1 + '.png') } : null, arts = () => Object.assign({}, J('things.json').sprites, X ? X.json.sprites : {});
function build(M, art, o = {}) { const L = M.makeLevelOne(J('level.json'), art); if (o.change) o.change(L); const sim = M.makeSim(L.LV, L.GRID, art), mon = M.addMonsters(sim, { monsters: o.calm ? [] : L.monsters }, J('monsters.json')); M.addStand(sim, L.arena); M.addRegrow(sim); sim.reset(); return { M, LV: L.LV, GRID: L.GRID, sim, mon, S: sim.S, L }; }
function rules(o) { const M = run(RULES, NAMES); return build(M, arts(), o); }
function load(vw, vh, fh = vh, o = {}) {
  const M = run([...RULES, ...LOOKS], NAMES + ',makeRenderer,makeView,addHero,addThings,addMonsterArt,paintWorld'), SPR = J('sprites.json'), assets = { layers: {}, sprites: png.read(A + 'sprites.png') }, T = J('things.json');
  const all = arts();
  for (const k of ['sky', 'far', 'hills', 'mid', 'bank', 'fg']) assets.layers[k] = png.read(A + k + '.png'); assets.things = M.addThings(SPR, png.read(A + 'things.png'), T); if (X) M.addThings(SPR, X.png, X.json);
  assets.hero = M.addHero(SPR, png.read(A + 'hero.png'), J('hero.json')); assets.monsters = M.addMonsterArt(SPR, png.read(A + 'monsters.png'), J('monsters.json'));
  const g = build(M, all, o), { LV, sim } = g; Object.assign(assets.layers, M.paintWorld(LV, SPR, assets.layers.fg)); const R = M.makeRenderer(assets, LV, J('palette.json'), SPR); R.size(vw, vh, fh); const view = M.makeView(sim, R, assets, SPR, () => {}); view.V.touch = true; view.reset();
  const shot = (out, k, at = 0, W = vw * k) => { const { pal } = view.draw(); out = out || Buffer.alloc(W * fh * k * 3); for (let y = 0; y < fh; y++) { const row = Buffer.alloc(vw * k * 3); for (let x = 0, q = 0; x < vw; x++) { const c = pal[R.fb[y * vw + x]]; for (let i = 0; i < k; i++) { row[q++] = c & 255; row[q++] = c >> 8 & 255; row[q++] = c >> 16 & 255; } } for (let i = 0; i < k; i++) row.copy(out, at + (y * k + i) * W * 3); } return out; };
  const put = (x, y) => { const S = sim.S; S.x = x; S.y = y; S.vx = S.vy = 0; S.ground = false; S.kind = 1; S.standing = -1; view.snap(); };
  return Object.assign(g, { R, view, shot, put, png, assets });
}
module.exports = { rules, load, png };
