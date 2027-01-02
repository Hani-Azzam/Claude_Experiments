/* Simple pictures until a team has painted its own: plain blocks in the colours of the city's table. Same places in the picture as the real painters, see docs/level-two.md */
function standCityView(sim, R, SPR, V, fx, A) {
  const S = sim.S, LV = sim.LV, W = LV.w, H = LV.h, N = A.two.palette.names, c = (k, i) => 512 + N[k][0] + i, RAMP = ['LIM', 'MAR', 'TER', 'ROS', 'BLU', 'WOO'], D = sim.two.PLAY.data, SEA = D.sea || 1e9, hash = n => { n = Math.imul(n ^ n >>> 13, 1274126177); return ((n ^ n >>> 16) >>> 0) % 997 / 997; };
  /* ground and steps once as a picture */
  const px = new Uint16Array(W * H).fill(255), L = { w: W, h: H, px }; for (let x = 0; x < W; x++) { const k = RAMP[LV.zones.findIndex(z => x < z.x1)] || 'LIM'; let y = 0; while (y < H && sim.GRID[y * W + x] !== 1) y++; for (let j = y; j < H; j++) { const d = j - y, row = d >> 4, e = (x + (row & 1) * 16) % 32 === 0 || d % 16 === 0; px[j * W + x] = d < 2 ? c(k, 7) : d < 5 ? c(k, 6) : e ? c(k, 2) : d < 20 ? c(k, 5) : d < 44 ? c(k, 4) : c(k, 3); } }
  const bar = (x, y, w, h, v) => R.rect(Math.round(x), Math.round(y), w, h, v), box = (x, y, w, h, k, i = 5) => { bar(x, y, w, h, c(k, i - 2)); bar(x, y, w - 1, h - 1, c(k, i)); bar(x, y, w - 1, 1, c(k, i + 1)); };
  return {
    sky(camx, camy) { const vw = R.vw, vh = R.vh; for (let y = 0; y < vh; y++) { const u = (y + camy) / 230 * 8; for (let x = 0; x < vw; x++) R.fb[y * vw + x] = c('SKY', Math.max(0, Math.min(8, Math.floor(u + B8[(y & 7) * 8 + (x & 7)])))); } },
    far(camx, camy) {      // two rows of houses, and the sea behind the last of them
      if (camx + R.vw > SEA) for (let y = Math.max(0, 196 - camy); y < R.vh; y++) for (let x = Math.max(0, SEA - camx); x < R.vw; x++) R.fb[y * R.vw + x] = c('BLU', (y + camy + (x + camx >> 4)) % 7 ? 5 : 6);
      for (const [f, k, h0, w0] of [[.35, 'FAR', 150, 46], [.6, 'CIT', 176, 62]]) for (let i = Math.floor(camx * f / w0) - 1; i * w0 - camx * f < R.vw; i++) { const x = Math.round(i * w0 - camx * f), h = h0 - hash(i * 7 + w0) * 60; if (x + camx > SEA - w0) continue; bar(x, h - camy, w0 - 2, 300, c(k, 1)); bar(x, h - camy, w0 - 10, 300, c(k, 3)); for (let j = 0; j < 3; j++) bar(x + 8 + j * 12, h + 14 - camy, 4, 8, c(k, 0)); }
    },
    back(camx, camy) {
      const see = (a, b) => b > camx - 4 && a < camx + R.vw + 4; for (const w of LV.water) if (see(w.x0, w.x1)) { bar(w.x0 - camx, w.y - camy, w.x1 - w.x0, 90, c('BLU', 4)); bar(w.x0 - camx, w.y - camy, w.x1 - w.x0, 2, c('BLU', 7)); }
      R.layer(L, camx, camy); LV.oneway.forEach((o, i) => { const w = o.y.length, y = o.y[0], k = o.material === 'cloth' ? 'RED' : o.material === 'stone' ? 'MAR' : 'WOO'; if (!see(o.x, o.x + w) || S.gone[i] > .35) return; if (o.material !== 'cloth') for (const q of [3, w - 7]) bar(o.x + q - camx, y - camy, 3, Math.max(4, sim.two.PLAY.line(o.x + q) - y), c('WOO', 2)); box(o.x - camx, y - camy, w, 6, k); if (o.material === 'cloth') for (let q = 0; q < w; q += 12) bar(o.x + q - camx, y + 6 - camy, 6, 4, c('CLO', 5)); });
      LV.lanterns.forEach((l, i) => { if (!see(l.x - 9, l.x + 9)) return; const x = l.x - camx, y = l.y - camy; bar(x - 2, y - 22, 4, 22, c('WOO', 3)); box(x - 5, y - 27, 11, 5, 'GLD'); if (S.lit[i]) { const q = Math.floor(V.t * 8 + i) % 3; bar(x - 2, y - 32 - q, 4, 5 + q, c('FIR', 1)); bar(x - 1, y - 30, 2, 3, c('FIR', 3)); } });
      for (const [k, q] of Object.entries(sim.two.walls())) if (see(q[0], q[2])) box(q[0] - camx, q[1] - camy, q[2] - q[0], q[3] - q[1], k ? 'WOO' : 'WOO', 4);
    },
    onEvent(e) { if (e.type === 'platbreak' && e.x0 !== undefined) for (let i = 0; i < 18; i++) V.parts.push({ k: 'chunk', x: fx.rr(e.x0, e.x1), y: e.y, vx: fx.rr(-60, 60), vy: -fx.rr(10, 120), g: 520, c: c(e.material === 'cloth' ? 'RED' : 'WOO', 3 + i % 3), s: 2, t: 0, life: fx.rr(.4, .9) }); },
    below(camx, camy, y0, y1) { for (let y = y0; y < y1; y++) R.fb.fill(c('GRD', y - y0 < 3 ? 2 : 1), y * R.vw, (y + 1) * R.vw); }
  };
}
/* a body of two blocks and a head; k: [cloth, trousers] */
function standBody(R, c, x, y, face, big, cloth, legs, hat, low, t) { const w = big ? 20 : 11, r = (a, b, e, f, v) => R.rect(Math.round(x + (face < 0 ? -a - e : a)), Math.round(y + b), e, f, v), d = low ? 10 : 0; if (!low) { const q = Math.round(3 * Math.sin(t * 14)); r(-4 + q, -9, 4, 9, c(legs, 3)); r(1 - q, -9, 4, 9, c(legs, 4)); } r(-w / 2, -20 + d, w, low ? 10 : 12, c(cloth, 4)); r(-w / 2, -20 + d, 3, low ? 10 : 12, c(cloth, 2)); r(-4, -28 + d, 8, 8, c('TER', 6)); r(1, -25 + d, 2, 2, c('WOO', 0)); r(-5, -30 + d, 10, 3, c(hat, 5)); }
function standPeopleView(sim, R, SPR, V, fx, A) {
  const N = A.two.palette.names, c = (k, i) => 512 + N[k][0] + i, LOOK = { beggar: ['CLO', 'WOO', 'CLO'], poor: ['WOO', 'WOO', 'WOO'], potman: ['BLU', 'BLU', 'GLD'], pirate: ['LIM', 'BLU', 'RED'] };
  return { behind(camx, camy) { for (const p of sim.people.all) { const s = p.state, x = s.x - camx; if (/away|gone/.test(s.mode) || x < -30 || x > R.vw + 30) continue; const [a, b, h] = LOOK[p.kind]; if (s.mode === 'down') { R.rect(Math.round(x) - 13, Math.round(s.y - camy) - 6, 26, 6, c(a, 4)); continue; } standBody(R, c, x, s.y - camy, s.face, p.kind === 'pirate', a, b, h, s.mode === 'sit', s.mode === 'walk' ? V.t : 0); if (s.mode === 'wind' || s.mode === 'hit') R.rect(Math.round(x) + (s.face > 0 ? 6 : -18), Math.round(s.y - camy) - 15, s.mode === 'hit' && s.t < .2 ? 14 : 6, 2, 24); } } };
}
function standThiefView(sim, R, SPR, V, fx, A) { const N = A.two.palette.names, c = (k, i) => 512 + N[k][0] + i, s = sim.thief.state; return { behind(camx, camy) { const x = s.x - camx; if (x > -30 && x < R.vw + 30) standBody(R, c, x, s.y - camy, s.face, false, 'GLD', 'WOO', 'RED', false, s.v ? V.t : 0); }, onEvent(e) { if (e.type === 'caught') fx.say(e.n > 1 ? 'Caught!' : 'He shoves you off!'); } }; }
if (typeof module !== 'undefined') module.exports = { standCityView, standPeopleView, standThiefView };
