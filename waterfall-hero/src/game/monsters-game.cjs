/* the monster test page without a browser: for tests, pictures and films (node-game.cjs does the same for the plain river level) */
const fs = require('fs'), path = require('path'), vm = require('vm'), png = require('./png.cjs'), A = path.join(__dirname, '../../assets/'), J = f => JSON.parse(fs.readFileSync(A + f)), read = f => fs.readFileSync(path.join(__dirname, f), 'utf8');
const RULES = ['hero-sim.js', 'sim.js', 'monsters.js', 'levels/monster-test.js'], LOOKS = ['monsters-view.js', 'font.js', 'hero-view.js', 'render.js', 'view.js'], art = () => fs.existsSync(A + 'monsters.json') ? J('monsters.json') : null;
const run = (files, names) => vm.runInNewContext(files.map(read).join('\n') + `\n;({${names}})`, { console }); let grid = null; const GRID = () => grid || (grid = png.read(A + 'collision.png').px);
/* only the rules: fast, for tests. level: { monsters, start } instead of the test page's own; ART null = without the pictures' bones */
function rules(level, ART = art()) { const M = run(RULES, 'makeSim,addMonsters,MONSTER_TEST,MONSTERS,HEALTH,ARROW,BONES,MOVES,skelPose,skelFrame'), LV = M.MONSTER_TEST.setup(J('level.json')), sim = M.makeSim(LV, GRID()), mon = M.addMonsters(sim, Object.assign({}, M.MONSTER_TEST, level), ART); sim.reset(); return { M, LV, sim, mon, S: sim.S, GRID: GRID() }; }
function load(vw, vh, fh = vh, level) {
  const M = run([...RULES, ...LOOKS], 'makeSim,addMonsters,MONSTER_TEST,MONSTERS,HEALTH,ARROW,BONES,makeRenderer,makeView,addHero,addMonsterArt'), SPR = J('sprites.json'), assets = { layers: {}, sprites: png.read(A + 'sprites.png') }, LV = M.MONSTER_TEST.setup(J('level.json')), ART = art();
  for (const k of ['sky', 'far', 'hills', 'mid', 'world', 'front', 'fg', 'bank']) assets.layers[k] = png.read(A + k + '.png'); assets.hero = M.addHero(SPR, png.read(A + 'hero.png'), J('hero.json')); assets.monsters = ART ? M.addMonsterArt(SPR, png.read(A + 'monsters.png'), ART) : null;
  const sim = M.makeSim(LV, GRID()), mon = M.addMonsters(sim, Object.assign({}, M.MONSTER_TEST, level), ART); sim.reset(); const R = M.makeRenderer(assets, LV, J('palette.json'), SPR); R.size(vw, vh, fh); const view = M.makeView(sim, R, assets, SPR, () => {}); view.V.touch = true; view.reset();
  const shot = (out, k, o = 0, W = vw * k) => { const { pal } = view.draw(); out = out || Buffer.alloc(W * fh * k * 3); for (let y = 0; y < fh; y++) { const row = Buffer.alloc(vw * k * 3); for (let x = 0, q = 0; x < vw; x++) { const c = pal[R.fb[y * vw + x]]; for (let i = 0; i < k; i++) { row[q++] = c & 255; row[q++] = c >> 8 & 255; row[q++] = c >> 16 & 255; } } for (let i = 0; i < k; i++) row.copy(out, o + (y * k + i) * W * 3); } return out; };
  return { M, sim, mon, R, view, shot, LV, S: sim.S };
}
module.exports = { load, rules, png };
