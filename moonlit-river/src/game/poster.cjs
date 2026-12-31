/* the title picture: node poster.cjs */
const { load, png } = require('./node-game.cjs'), g = load(320, 180); for (let i = 0; i < 360 || g.view.V.t % 1.6 < 1.2; i++) g.view.tick(); png.writeRGB(require('path').join(__dirname, '../../poster.png'), 1920, 1080, g.shot(null, 6));
