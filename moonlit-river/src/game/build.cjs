/* node build.cjs  ->  ../../index.html, one file with everything inside */
const fs = require('fs'), path = require('path'), zlib = require('zlib'), png = require('./png.cjs'), D = __dirname, A = path.join(D, '../../assets/'), t = f => fs.readFileSync(path.join(D, f), 'utf8').replace(/\r/g, '');
const pack = {}; let art = 0;
for (const k of ['sky', 'far', 'hills', 'mid', 'world', 'front', 'fg', 'bank', 'sprites', 'collision']) {
  const { w, h, px } = png.read(A + k + '.png'), x = Uint8Array.from(px); for (let i = px.length - 1; i >= w; i--) x[i] = px[i] ^ px[i - w];
  const c = [[0, px], [1, x]].map(([u, p]) => [u, zlib.deflateRawSync(Buffer.from(p), { level: 9, memLevel: 9 })]).sort((a, b) => a[1].length - b[1].length)[0]; pack[k] = [w, h, c[0], c[1].toString('base64')]; art += pack[k][3].length;
}
const J = f => JSON.stringify(JSON.parse(fs.readFileSync(f, 'utf8'))), strip = s => s.replace(/\nif \(typeof module[^\n]*\n?/g, '\n');
const code = ['"use strict";', `const LEVEL=${J(A + 'level.json')},PALETTE=${J(A + 'palette.json')},SPRITES=${J(A + 'sprites.json')},DEMO=${J(path.join(D, 'demo.json'))},PACK=${JSON.stringify(pack)};`, ...['sim.js', 'font.js', 'render.js', 'view.js', 'audio.js', 'main.js'].map(f => strip(t(f)))].join('\n');
if (/<\/script/i.test(code)) throw Error('script end inside the code');
const html = t('page.html').replace('/*CODE*/', () => `(function(){\n${code}\n})();`); fs.writeFileSync(path.join(D, '../../index.html'), html); console.log('index.html', (html.length / 1024).toFixed(0), 'KB, art', (art / 1024).toFixed(0), 'KB');
