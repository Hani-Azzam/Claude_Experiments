/* The ship and the sea, picture: everything to the right of x 6488 (the harbour gate): sky, far shore, sea, quay, gangway, the galley of 920 px with her living sail, what hangs, breaks and falls. Painted by src/ship_art (assets/ship.png, ship-*.png).
   Rules are in ship.js. She never moves in the world; the sea and the shore move instead, and under a slam the whole horizon rocks. */
function makeShipView(sim, R, SPR, V, fx, A) {
  const S = sim.S, LV = sim.LV, PD = sim.two.PLAY.data, D = PD.deck, SEA = PD.sea, ship = sim.ship, s = ship.state || {}, J = A.two.sheets.ship, L = A.layers, { rr, px, anim, hero } = fx, clamp = (v, a, b) => v < a ? a : v > b ? b : v, ease = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); }, TAU = Math.PI * 2;
  if (!J || !L['ship-back'] || ship.stand) return {};
  const N = J.names, c = (k, i) => 768 + N[k][0] + i, X0 = 6710, WL = 296, HOR = 208, SAIL = L['ship-sail'], CX = X0 + 440, SY0 = 22, lamps = LV.lanterns.map((l, i) => [l, i]).filter(q => q[0].x > D.x0), plat = LV.oneway.map((o, i) => [o, i]).filter(q => q[0].x > 6900);
  const st = { t: 0, sail: 0, gone: 0, fall: 0, slam: 0, chips: [], rings: [], loose: [0, 0], wind: 0 }, hash = (x, y, q = 0) => { let n = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(q, 1274126177) | 0; n = Math.imul(n ^ n >>> 13, 1274126177); return ((n ^ n >>> 16) & 65535) / 65536; };
  const rock = () => Math.round((s.rock || 0) + 1.6 * Math.sin(st.t * TAU / 5));      // how far she has gone down just now: sea and shore go up by it
  const away = () => st.gone > 0 ? Math.max(0, st.gone - .6) : 0, slide = () => { const a = away(); return a * a * 7 + a * 4; };      // how far the quay is behind her

  function tick() {
    st.t += DT; if (s.away && S.mode !== 'lost') st.gone += DT; else if (!s.away) st.gone = 0; st.slam = Math.max(0, st.slam - DT);
    ship.knots.forEach((k, i) => { const want = k.state.on ? 0 : 1; st.loose[i] += (want - st.loose[i]) * DT * (want ? 7 : 2.5); });
    for (let i = st.chips.length - 1; i >= 0; i--) { const q = st.chips[i]; q.t += DT; q.x += q.vx * DT; q.y += q.vy * DT; q.vy += 620 * DT; const g = q.sea ? WL + 8 : sim.two.PLAY.line(clamp(Math.round(q.x), 0, LV.w - 1)); if (q.y > g && q.vy > 0) { if (q.sea) { splash(q.x, 6); q.t = 99; } else { q.y = g; q.vy = q.vy > 70 ? -q.vy * .35 : 0; q.vx *= .6; } } if (q.t > q.life) st.chips.splice(i, 1); }
    for (let i = st.rings.length - 1; i >= 0; i--) if ((st.rings[i].t += DT) > 1.1) st.rings.splice(i, 1);
  }
  const splash = (x, n) => { st.rings.push({ x, t: 0 }); for (let i = 0; i < n; i++) V.parts.push({ k: 'chunk', x: x + rr(-5, 5), y: WL, vx: rr(-50, 50), vy: -rr(60, 190), g: 520, c: c('SEA', 5 + Math.floor(rr(0, 3))), s: 1 + (i & 1), t: 0, life: rr(.4, .8) }); };
  const chunks = (x, y, n, v, k = 'WOO') => { for (let i = 0; i < n; i++) V.parts.push({ k: 'chunk', x: x + rr(-14, 14), y: y - rr(0, 30), vx: rr(-v, v), vy: -rr(30, v * 1.6), g: 560, c: c(k, 3 + i % 4), s: 2 + (i % 3 === 0), t: 0, life: rr(.5, 1.1) }); };
  function onEvent(e) {
    if (e.type === 'slam' && e.x > D.x0) { st.slam = .5; for (let i = 0; i < 9; i++) splash(D.x0 + rr(20, 740), 3); }
    if (e.type === 'shipaway') { st.gone = DT; fx.say('No way back'); }
    if (e.type === 'wave') fx.say(['First wave', 'Second wave', 'Third wave'][e.n - 1]);
    if (e.type === 'heaptip') { hero.kick(2, 0); } if (e.type === 'heapshut') { hero.kick(0, 3); for (let i = 0; i < 6; i++) anim('dust', e.x + rr(0, 28), e.y + 1, { t: -rr(0, .2) }); }
    if (e.type === 'heapcrack') chunks(e.x, e.y + 14, 6, 80);
    if (e.type === 'heapfall') { hero.kick(e.burst ? 5 : 3, 2); chunks(e.x, e.y - 6, 26, 150); for (let i = 0; i < 4; i++) st.chips.push({ n: i & 1 ? 'ship_cargo2' : 'pile_stall', x: e.x + rr(-10, 10), y: e.y - 10 - i * 16, vx: (e.burst ? -1 : i & 1 ? 1 : -1) * rr(50, 150), vy: -rr(80, 190), t: 0, life: 1.3 }); for (let i = 0; i < 8; i++) anim('dust', e.x + rr(-24, 24), e.y + 1, { t: -rr(0, .3) }); }
    if (e.type === 'doorthump') { hero.kick(0, 3); st.slam = .3; for (let i = 0; i < 4; i++) anim('dust', e.x + rr(-20, 20), e.y + 1); }
    if (e.type === 'doorburst') { hero.kick(4, 3); chunks(e.x, e.y + 8, 30, 190, 'BLU'); for (let i = 0; i < 8; i++) anim('dust', e.x + rr(-24, 24), e.y + 17, { t: -rr(0, .2) }); V.stop = Math.max(V.stop, .06); }
    if (e.type === 'overboard') splash(e.x, 4);
    if (e.type === 'netfall') { hero.kick(0, 4); chunks(e.x, e.y, 20, 130); for (let i = 0; i < 9; i++) V.parts.push({ k: 'chunk', x: e.x + rr(-14, 14), y: e.y - 8, vx: rr(-90, 90), vy: -rr(60, 190), g: 560, c: c('SAF', 4 + i % 4), s: 2, t: 0, life: rr(.6, 1.2) }); }
    if (e.type === 'sweep') { hero.kick(e.i ? 3 : -3, 0); for (let i = 0; i < 10; i++) px(rr(e.x0, e.x1), e.y - rr(0, 30), (e.i ? 1 : -1) * rr(60, 180), rr(-20, 20), 24, .4, 30, { over: 1 }); }
    if (e.type === 'platbreak' && e.x0 > 6900) chunks((e.x0 + e.x1) / 2, e.y + 16, 18, 130);
  }
  function reset() { st.chips.length = st.rings.length = 0; Object.assign(st, { gone: 0, slam: 0, loose: [0, 0] }); }

  /* ---- sky, shore and sea: only to the right of the last house ---- */
  function sky(camx, camy) {
    const vw = R.vw, vh = R.vh, x0 = Math.max(0, SEA - camx); if (x0 >= vw) return; const K = L['ship-sky'], H = L['ship-shore'], r = rock(), par = Math.round((camx - 6060) * .3), sail = Math.min(500, slide() * .05 + away() * 3), off = clamp(par, 0, 400), far = clamp(Math.round(par + sail), 0, H.w - vw);
    for (let y = 0; y < vh; y++) { const yy = clamp(y + camy + 20 + r, 0, K.h - 1), p = yy * K.w + off; R.fb.set(K.px.subarray(p + x0, p + vw), y * vw + x0); }
    const sy = camy - 10 + r; if (!x0) R.layer(H, far, sy); else for (let y = Math.max(0, -sy); y < vh && y + sy < H.h; y++) { const p = (y + sy) * H.w + far; for (let x = x0; x < vw; x++) { const v = H.px[p + x]; if (v !== 255) R.fb[y * vw + x] = v; } }
    for (let i = 0; i < 26; i++) { const y = HOR + 4 + i * 3 - camy - r, q = Math.floor(st.t * 1.3 + hash(i, 1) * 7), x = Math.floor(hash(i, q, 3) * (vw + 40)) - 20 - (camx * .4 % 20 | 0), w = 2 + i / 5; if (y > 0 && y < vh) for (let a = 0; a < w; a++) if (x + a >= x0 && x + a < vw) R.fb[y * vw + x + a] = c('DSE', 3); }      // light on the waves
    for (let i = 0; i < 6; i++) { const a = st.t * .5 + i * 1.3, x = Math.round((i * 170 + 40 + 46 * Math.cos(a) - camx * .5) % 900 + 900) % 900 - 60, y = Math.round(58 + i * 37 % 80 + 12 * Math.sin(a) - camy); if (x > x0) R.put('ship_gull', x, y, Math.floor(st.t * 9 + i * 3) % 8, Math.sin(a) > 0); }
  }
  /* ---- the sail: the flat cloth of ship-sail.png in the wind. Bulges, folds and hem as in the drawing (src/ship_art/ship.py); painted anew 15 times a second: a quarter of the rows in every picture, all four with the wind of the same moment, into a second cloth that is shown when it is whole. Otherwise a loose sail is torn into a comb ---- */
  const SW = 396, SH = 168, SIN = Float32Array.from({ length: 4096 }, (_, i) => Math.sin(i / 4096 * TAU)), sin = x => SIN[x * 651.8986 & 4095]; let shown = new Uint16Array(SW * SH).fill(255), buf = shown.slice(), drawn = -9, turn = 0, wind = null;
  function cloth() {
    const all = !wind || st.t - drawn > .1 || st.t < drawn; drawn = st.t; if (all) turn = 0; if (!turn) wind = { ph: st.t * TAU / 4, l0: st.loose[0], l1: st.loose[1], push: (s.rockV || 0) * .05, flap: 30 + 14 * Math.sin(st.t * 9), flap2: 26 + 8 * Math.sin(st.t * 8) };
    const { ph, l0, l1, push, flap, flap2 } = wind, tx = SAIL.px, TW = SAIL.w, TH = SAIL.h, B = N.BLU[0] + 768, edge = c('CLO', 4);
    for (let j = 0; j < SH; j++) {
      if (!all && (j & 3) !== turn) continue; const vv = j / 128, bul = 8 * Math.sin(Math.min(1, vv) * Math.PI) + 2 * Math.sin(vv * 5 - ph), half = 172 + bul * .9 - 5 * vv, sway = -2.2 * Math.sin(vv * 3.4 - ph) * vv - push * vv * 6, w1 = 1.3 * Math.sin(vv * 2.6 - ph) + .5, row = j * SW, hem = j > 100;
      for (let i = 0; i < SW; i++) {
        const d = i - SW / 2, free = d < 0 ? l0 : l1, u = (d + sway - (free > .01 ? -free * vv * vv * flap * d / 150 : 0)) / half, au = u < 0 ? -u : u; if (au > 1) { buf[row + i] = 255; continue; }
        const low = 134 + 20 * au * au * (.82 + .18 * au) + 2.2 * sin(u * 5 + ph) + 1.2 * sin(u * 11 - ph * 2) - free * au * flap2; if ((hem || free > .01) && j > low) { buf[row + i] = 255; continue; }
        const ty = Math.max(0, Math.min(TH - 1, (j > low - 18 ? TH - 1 - (low - j) : j / low * (TH - 18)) | 0)), k = tx[ty * TW + Math.min(TW - 1, ((u + 1) / 2 * TW) | 0)], f = sin(u * 13 + w1) + .45 * sin(u * 27 - vv * 3 + ph), pal = k >= B && k < B + 8; if (au > .988) { buf[row + i] = edge; continue; }
        const q = pal ? f > -.45 && u < -.2 ? f > .95 ? 1 : 0 : f < -1.1 ? -1 : 0 : (f > .95 ? 1 : f < -.95 ? -2 : f < -.45 ? -1 : 0) - (u > .55) - (u > .93) + (u < -.5 && f > .2 ? 1 : 0), g = k - 768 & 7, l = g + q; buf[row + i] = k - g + (l > 7 ? 7 : pal ? l < 1 ? 1 : l : l < 4 ? 4 : l);
      }
    }
    turn = all ? 0 : turn + 1 & 3; if (!turn) [shown, buf] = [buf, shown];
  }
  function sail(camx, camy) {
    const X = CX - SW / 2 - camx, x0 = Math.max(0, -X), x1 = Math.min(SW, R.vw - X), y0 = Math.max(0, camy - SY0), y1 = Math.min(SH, camy + R.vh - SY0); if (x1 <= x0 || y1 <= y0) return; cloth();
    for (let j = y0; j < y1; j++) { const q = (j + SY0 - camy) * R.vw + X; for (let i = x0; i < x1; i++) { const v = shown[j * SW + i]; if (v !== 255) R.fb[q + i] = v; } }
  }
  const rope = (x0, y0, x1, y1, sag, a = c('CLO', 6), b = c('CLO', 3)) => { const n = Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)) + sag) + 1; for (let i = 0; i <= n; i++) { const u = i / n; R.dot(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + 4 * sag * u * (1 - u), i >> 1 & 1 ? a : b); } };
  const box = (x, y, w, h, v) => R.rect(Math.round(x), Math.round(y), w, h, v);

  /* ---- water close by: strokes of turquoise, the dark picture of the hull in it, a white line where wood meets water ---- */
  const calm = new Float32Array(1);
  function water(camx, camy, from, to, left) {
    const vw = R.vw, r = rock(), ph = st.t * TAU / 4, drift = away() * 26 * ease(away() / 6), q0 = Math.max(left, 0);
    for (let y = from; y < to; y++) {
      const wy = y + camy, d = wy - (WL - 18) + r, row = Math.floor(d / 3), sz = 9 + Math.max(0, d) * .3, b = d < 5 ? 5 : d < 15 ? 4 : d < 30 ? 3 : d < 48 ? 2 : d < 74 ? 1 : 0, k3 = ((d % 3) + 3) % 3, sway = 2.4 * Math.sin(ph + row * 1.7); let was = 1e9, v = 0, m = 0;
      for (let x = q0; x < vw; x++) {
        const wx = x + camx, base = WL - r + 1.3 * Math.sin(wx * .09 + ph) + .8 * Math.sin(wx * .23 - ph * 2); if (wy < base) continue; const a = wx + drift + row * 13 + sway, k = Math.floor(a / sz), u = Math.abs(a / sz - k - .5); if (k !== was) { was = k; v = hash(k, row, 77); m = Math.sin(ph + v * 6.28); }
        let l = b; if (v < .3 && k3 === 1 && u < .4) l = b - 1; else if (v > .92 && k3 === 0 && m > .4 && u < .22 && d < 70) l = b + 4; else if (v > .82 && k3 === 1 && u < .14 + .22 * m) l = b + 2; else if (v > .62 && k3 === 0 && u < .24 + .2 * m) l = b + 1;
        const sx = wx - X0, hull = sx > 66 && sx < 840, deep = Math.min(sx - 60, 846 - sx) > 26 * hash(row, 9); if (deep && wy - WL < 20 + 16 * hash(Math.floor((wx + 3 * Math.sin(wy * .5 + ph)) / 9), 5)) l -= 2; if ((hull || sx > 6 && sx <= 66) && wy - base < 1 && Math.sin(wx * .35 + ph + 2 * Math.sin(wx * .11)) > -.45) l = 7; R.fb[y * vw + x] = c('SEA', clamp(l, 0, 7));
      }
    }
    for (const q of st.rings) { const w = 4 + q.t * 22, X = q.x - camx, Y = WL + 7 - camy - r; for (let a = 0; a < TAU; a += .22) if (hash(Math.floor(a * 9), Math.floor(q.t * 8)) > q.t * .8) { const x = Math.round(X + w * Math.cos(a)), y = Math.round(Y + w * .3 * Math.sin(a)); if (x >= q0 && x < vw && y >= from && y < to) R.fb[y * vw + x] = c('SEA', 6); } }
  }
  /* the oars rest in the water until she has left the quay, then they row */
  function oars(camx, camy) {
    const k = ease((away() - 1) / 2), ph = st.t * 1.9; for (let i = 0; i < 15; i++) {
      const x0 = X0 + 294 + i * 36 - camx, y0 = 277 - camy; if (x0 < -50 || x0 > R.vw + 50) continue; const a = ph - i * .12, x1 = x0 - 34 + k * 17 * Math.cos(a) + 2 * Math.sin(st.t * 1.5 + i * .45), y1 = y0 + 38 - k * 9 * Math.max(0, Math.sin(a)), red = [c('VER', 6), c('VER', 5), c('VER', 4), c('VER', 3)], wood = [c('WOO', 7), c('WOO', 6), c('WOO', 5), c('WOO', 2)];
      for (let y = Math.round(y0); y <= y1; y++) { const u = (y - y0) / (y1 - y0), x = x0 + (x1 - x0) * u; (u > .24 && u < .36 ? red : wood).forEach((v, j) => R.dot(x - 1 + j, y, v)); }
      if (k > .5 && Math.sin(a) < -.1 && Math.sin(a) > -.16) st.rings.push({ x: x1 + camx, t: .3 });
    }
  }
  /* the gangway: lies on the quay until he is on board, then it falls into the water */
  function gangway(camx, camy) {
    const f = st.gone > 0 ? st.gone : 0, y0 = 250, y1 = 218; if (f > 1.6) return; const fall = f * f * 240; if (f > .45 && st.fall !== 1) { st.fall = 1; for (let i = 0; i < 6; i++) splash(6740 + i * 18, 5); } if (!f) st.fall = 0;
    for (let x = 6690; x < 6840; x++) { const u = (x - 6704) / 151, y = y0 + (y1 - y0) * clamp(u, 0, 1) + fall * (.3 + .7 * u), X = x - camx, Y = Math.round(y - camy); if (X < 0 || X >= R.vw) continue; [c('DEK', 7), c('DEK', 6), c('DEK', 4), x % 10 < 3 ? c('GLD', 6) : c('VER', 5), x % 10 < 3 ? c('GLD', 5) : c('VER', 4), c('GLD', 5), c('WOO', 2)].forEach((v, j) => { if (Y + j >= 0 && Y + j < R.vh && Y + j + camy < WL + 4) R.fb[(Y + j) * R.vw + X] = v; }); if (x % 10 === 5) { R.dot(X, Y - 1, c('DEK', 7)); } }
    if (f < .5) for (const [a, b] of [[6726, 6774], [6774, 6826]]) { const h = x => y0 + (y1 - y0) * (x - 6704) / 151 + fall * .6 - camy; box(a - camx, h(a) - 14, 2, 15, c('WOO', 6)); box(b - camx, h(b) - 14, 2, 15, c('WOO', 6)); rope(a - camx, h(a) - 12, b - camx, h(b) - 12, 3); }
  }

  function back(camx, camy) {
    sky(camx, camy);
    const vw = R.vw, vh = R.vh; if (camx + vw < SEA - 2) return; const sx = camx - X0, left = Math.max(0, SEA - camx), r = rock();
    if (camx + vw > X0 - 10) {
      R.layer(L['ship-back'], sx, camy); rope(X0 + 158 - camx, 58 - camy, X0 + 236 - camx, 220 - camy, 0, c('WOO', 6), c('WOO', 4));
      R.put('ship_flag', X0 + 158 - camx, 40 - camy, Math.floor(st.t * 9)); box(X0 + 157 - camx, 38 - camy, 2, 20, c('WOO', 6));
      sail(camx, camy);
      /* ropes of the sail, with red knots: to be struck */
      const sh = (s.rockV || 0) * .3; ship.knots.forEach((k, i) => { const x = k.x - camx, y = k.y - 30 - camy, l = st.loose[i], X = CX + (i ? 160 : -160) - camx - (i ? 1 : -1) * l * 34, Y = SY0 + 150 - l * 26 - camy; if (k.state.on && l < .4) { const hum = k.state.t < .5 ? 2 * Math.sin(k.state.t * 60) * (.5 - k.state.t) : 0; rope(X, Y, x + hum, y, 1); rope(x, y + 4, x, k.y - camy, 0); box(x - 3, y, 7, 4, c('VER', 5)); box(x - 3, y, 7, 1, c('VER', 6)); box(x + 4, y + 3, 2, 5, c('VER', 4)); } else { rope(X, Y, X + (i ? -1 : 1) * 16 * Math.sin(st.t * 11), Y + 26, 3); rope(x, k.y - 10 - camy, x + 4, k.y - camy, 1); } box(X - 3, Y - 2, 6, 5, c('GLD', 6)); });
      /* pennants from the masts to the stern */
      const line = (x0, y0, x1, y1, sag, n, q) => { rope(x0 - camx, y0 - camy, x1 - camx, y1 - camy, sag, c('WOO', 6), c('WOO', 4)); for (let i = 0; i < n; i++) { const u = (i + .5) / n; R.put('ship_pen' + (i + q) % 4, x0 + (x1 - x0) * u - camx, y0 + (y1 - y0) * u + 4 * sag * u * (1 - u) - camy + 1, Math.floor(st.t * 7 + i * 1.7)); } };
      line(X0 + 162, 66, X0 + 246, 16, 8, 8, 3); line(X0 + 636, 16, X0 + 791, 120, 10, 10, 1); line(X0 + 791, 120, X0 + 852, 112, 7, 5, 2);
      R.layer(L['ship-front'], sx, camy);
      for (const [o, i] of plat) { const n = { cargo: o.y[0] > 200 ? 'ship_cargo' : 'ship_cargo2', barrels: o.y[0] > 210 ? 'ship_barrels' : 'ship_barrels2', 'house roof': 'ship_roof', 'mast basket': 'ship_basket' }[o.kind], g = S.gone[i]; if (!n || g > .7) continue; R.put(n, o.x + (n === 'ship_basket' ? 26 : 0) - camx, (n === 'ship_roof' || n === 'ship_basket' ? o.y[0] : 243) - camy, 0, false, g > 0 ? { fade: 1 - g / .7 } : null); }
      if (s.door) R.put('ship_door_open', 7444 - camx, 239 - camy); else if (s.at === 'boom') { const q = st.slam > 0 ? Math.round(Math.sin(st.slam * 70) * 2) : 0; if (q) R.put('ship_door', 7444 + q - camx, 239 - camy); }
      ship.heaps.forEach((q, i) => { const o = q.state, x = q.x + D.wide / 2 - camx, y = q.y - camy; if (o.on === 3 || x < -40 || x > vw + 40) return; if (!o.on) return R.put('ship_heap_back', x + 4, y - 3, i); const u = o.on === 1 ? o.t / ship.SHIP.TIP : 1, h = o.on === 1 ? Math.round(18 * Math.sin(Math.PI * Math.min(1, u))) : 0, j = o.hit < .25 ? Math.round(Math.sin(o.hit * 80) * 2) : 0; R.put('ship_heap', x + j + Math.round(4 * (1 - u)), y - h, i); });
      for (const [l, i] of lamps) { const x = l.x - camx, y = l.y - camy; if (S.lit[i]) { R.put('ship_lamp_lit', x, y, Math.floor(st.t * 8 + i)); } else R.put('ship_lamp', x, y); }
      /* nets full of cargo on a rope from the yard */
      for (const q of ship.nets) { const o = q.state, x = q.x - camx; if (x < -60 || x > vw + 60) continue; const top = SY0 - 6 - camy, a = o.a + sh + 1.5 * Math.sin(st.t * 1.5 + q.x), y = q.y - 132 + o.drop - camy; if (o.on === 0 && o.t < 7) { rope(x, top, x + 3 * Math.sin(st.t * 3), top + 60, 0); continue; } const up = o.on === 0 ? (1 - ease(o.t - 7)) * 150 : 0; if (o.on === 2) rope(x, top, x + 5 * Math.sin(st.t * 9), top + 50, 0); else rope(x, top, x + a, y - up, 0); R.put('ship_net', x + a, y - up); }
    }
    if (camx < X0 + 20) { const q = Math.round(slide()); if (q < 400) R.layer(L['ship-quay'], camx - SEA + q, camy); gangway(camx, camy); if (q < 60) for (const [a, b] of [[6670, 6802], [6692, 6808]]) rope(a - q - camx, 240 - camy, b - camx, 226 - camy + (q ? 20 : 0), 10 - Math.min(9, q * .2)); }
    const q = Math.round(slide()), edge = Math.max(left, X0 + 2 - q - camx); water(camx, camy, Math.max(0, WL - 8 - camy), vh, edge); if (camx + vw > X0 + 200) oars(camx, camy);
  }
  function behind(camx, camy) { for (const q of st.chips) R.put(q.n, q.x - camx, q.y - camy, 0, q.vx < 0, { fade: clamp((q.life - q.t) * 3, 0, 1) }); }
  function below(camx, camy, y0, y1) { const q = Math.round(slide()), left = Math.max(0, SEA - camx), edge = Math.max(left, X0 + 2 - q - camx); if (left >= R.vw) return; const K = L['ship-quay']; for (let y = y0; y < y1; y++) { for (let x = left; x < Math.min(edge, R.vw); x++) R.fb[y * R.vw + x] = c('LIM', 0); } water(camx, camy, y0, y1, edge); }
  return { back, behind, below, onEvent, tick, reset, ambience: () => ({ sea: clamp((V.camx + R.vw - SEA + 200) / 500, 0, 1) }) };
}
if (typeof module !== 'undefined') module.exports = { makeShipView };
