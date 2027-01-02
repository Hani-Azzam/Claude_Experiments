/* node build.cjs level2  ->  ../../level-two.html     node build.cjs people  ->  ../../people.html, the test page for the foes of level two
   A file that is not there yet is left out and the stand-in of standins.js takes its place, so every team builds at any time.
   node build.cjs level2 /some/where/mine.html writes there. SKIP=city,ship node build.cjs level2 takes the stand-ins although these files (src/game/city*.js, assets/city*) are there: for when another team is in the middle of something. Borders: docs/level-two.md */
const fs = require('fs'), path = require('path'), zlib = require('zlib'), png = require('./png.cjs'), D = __dirname, A = path.join(D, '../../assets/'), ROOT = path.join(D, '../../');
/* the code, in this order. L: only in level two, P: only on the people page */
const CODE = ['platform.js', 'hero-sim.js', 'bodies.js', 'things.js', 'grab.js', 'two.js', 'L levels/level-two.js', 'P levels/people-test.js', 'sim.js', 'regrow.js', 'monsters.js',
  'people.js', 'L city.js', 'L thief.js', 'L ship.js', 'standins.js', 'L levels/two-player.js',
  'monsters-view.js', 'monsters-sound.js', 'font.js', 'hero-view.js', 'slam-view.js', 'render.js', 'things-fx.js', 'things-view.js',
  'people-view.js', 'L city-view.js', 'L thief-view.js', 'L ship-view.js', 'standins-view.js', 'two-view.js', 'view.js',
  'people-sound.js', 'L city-sound.js', 'L ship-sound.js', 'two-sound.js', 'audio.js', 'things-sound.js', 'main.js'];
const RULES = CODE.slice(1, CODE.indexOf('monsters-view.js')), LOOKS = CODE.slice(CODE.indexOf('monsters-view.js'), CODE.indexOf('people-sound.js'));
const SHEETS = ['people', 'thief', 'city', 'ship'];                 // assets/<name>.png with <name>.json; and all pictures assets/city-*.png and ship-*.png are layers
const SKIP = (process.env.SKIP || '').split(',').filter(Boolean), has = f => fs.existsSync(f) && !SKIP.some(s => path.basename(f).startsWith(s)), files = (list, what) => list.filter(f => !/^[LP] /.test(f) || f[0] === (what === 'people' ? 'P' : 'L')).map(f => f.replace(/^[LP] /, '')).filter(f => has(path.join(D, f)));
/* the marks in the shared files: [two] new [else] old [/two]. on = 1 keeps the new, 0 the old, to the last byte */
function marks(s, on) { if (!on) s = s.replace(/^[ \t]*\/\*\[two\]\*\/(?:(?!\/\*\[(?:else|\/two)\]).)*\/\*\[\/two\]\*\/[ \t]*(?:\/\/.*)?\n/gm, ''); return s.replace(/\/\*\[two\]\*\/([^]*?)\/\*\[\/two\]\*\//g, (_, q) => { const i = q.indexOf('/*[else]*/'); return i < 0 ? on ? q : '' : on ? q.slice(0, i) : q.slice(i + 10); }); }
const J = f => JSON.parse(fs.readFileSync(f, 'utf8'));
/* what the teams have painted so far: { sheets: { people: json }, layers: [names], palette } */
function art(what) {
  const sheets = {}, names = {}; for (const k of SHEETS) if (has(A + k + '.png') && has(A + k + '.json') && !(what === 'people' && (k === 'city' || k === 'ship'))) { sheets[k] = J(A + k + '.json'); for (const n in sheets[k].sprites) { if (names[n]) throw Error(`the picture ${n} is in ${names[n]} and in ${k}`); names[n] = k; } }
  const layers = fs.readdirSync(A).filter(f => what === 'people' ? /^city-(sky|far|town|street|under)\.png$/.test(f) : /^(city|ship)-.*\.png$/.test(f)).filter(f => has(A + f)).map(f => f.slice(0, -4)).sort(); return { sheets, layers, palette: J(A + 'palette-two.json') };
}
function pack(k) { const { w, h, px } = png.read(A + k + '.png'), x = Uint8Array.from(px); for (let i = px.length - 1; i >= w; i--) x[i] = px[i] ^ px[i - w]; const c = [[0, px], [1, x]].map(([u, p]) => [u, zlib.deflateRawSync(Buffer.from(p), { level: 9, memLevel: 9 })]).sort((a, b) => a[1].length - b[1].length)[0]; return [w, h, c[0], c[1].toString('base64')]; }
const PAGE = { level2: ['level-two.html', 'The Thief of the Greek City', 'an action game. Arrow keys to run, space to jump, twice to slam, J to strike, K to throw the blade, L to lift and throw things. Run into the thief to catch him.'], people: ['people.html', 'The people of the Greek City', 'test page for the foes. Arrow keys to run, space to jump, twice to slam, J to strike, K to throw the blade, L to lift and throw things, R to begin again.'] };
function build(what, to) {
  const T = art(what), P = {}, txt = o => JSON.stringify(o), strip = s => s.replace(/\nif \(typeof (module|require)[^\n]*\n?/g, '\n'); let size = 0; for (const k of ['sprites', 'hero', 'things', ...Object.keys(T.sheets), ...T.layers]) { P[k] = pack(k); size += P[k][3].length; }
  const SPR = J(A + 'sprites.json'); const code = ['"use strict";', `const LEVEL=${txt(J(A + 'level.json'))},PALETTE=${txt(J(A + 'palette.json'))},SPRITES=${txt(SPR)},HERO=${txt(J(A + 'hero.json'))},DEMO=null,BREAKS=null,PACK=${txt(P)},THINGS=${txt(J(A + 'things.json'))},TWOART=${txt(T)};`, ...files(CODE, what).map(f => strip(marks(fs.readFileSync(path.join(D, f), 'utf8').replace(/\r/g, ''), 1)))].join('\n');
  if (/<\/script/i.test(code)) throw Error('script end inside the code'); const [out, title, label] = PAGE[what];
  const html = fs.readFileSync(path.join(D, 'page.html'), 'utf8').replace(/\r/g, '').replace(/<title>[^<]*/, '<title>' + title).replace(/aria-label="[^"]*"/, `aria-label="${title}: ${label}"`).replace(/#070b1f/g, '#2c2a3c').replace(/#040812/g, '#15131f').replace('/*CODE*/', () => `(function(){\n${code}\n})();`);
  to = to ? path.resolve(to) : ROOT + out; fs.writeFileSync(to, html); console.log(path.basename(to), (html.length / 1024).toFixed(0), 'KB, pictures', (size / 1024).toFixed(0), 'KB; sheets:', Object.keys(T.sheets).join(' ') || 'none yet', '; layers:', T.layers.length, '; stand-ins for:', ['people.js', ...(what === 'people' ? [] : ['city.js', 'thief.js', 'ship.js', 'city-view.js', 'thief-view.js', 'ship-view.js']), 'people-view.js'].filter(f => !has(path.join(D, f))).join(' ') || 'nobody');
}
module.exports = { build, marks, art, files, RULES, LOOKS, CODE, A, D };
