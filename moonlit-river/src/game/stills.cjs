/* contact sheet of the demo run at given seconds:  node stills.cjs out.png vw vh scale cols t1 t2 ... (t<0 = title) */
const { load, png } = require('./node-game.cjs'), [out, vw, vh, k, cols, ...ts] = process.argv.slice(2), W = +vw, H = +vh, K = +k, C = +cols, g = load(W, Math.min(320, H), null, H);
const N = ts.length, rows = Math.ceil(N / C), P = 4, SW = (W * K + P) * C, SH = (H * K + P) * rows, sheet = Buffer.alloc(SW * SH * 3, 60); let step = 0;
const put = n => { const b = g.shot(null, K); for (let y = 0; y < H * K; y++) b.copy(sheet, ((Math.floor(n / C) * (H * K + P) + y) * SW + (n % C) * (W * K + P)) * 3, y * W * K * 3, (y + 1) * W * K * 3); };
for (let i = 0; i < 60; i++) g.view.tick();
let n = 0; const T = ts.map(Number).sort((a, b) => a - b); while (T[n] < 0) { put(n); n++; }
g.view.start(); while (n < N) { while (step < T[n] * 120) { g.sim.step(g.demo[step] || 0); g.view.tick(); step++; } put(n++); }
png.writeRGB(out, SW, SH, sheet);
