/* The running thief, picture: every pose comes by name from assets/thief.json (people team), the soft end of his cap is a small chain that swings by itself. Also the opening with the shopkeeper, lost coins, what he pulls over, and the sign at the edge when he is out of the picture.
   Rules are in thief.js, nothing here changes them. Missing pictures are replaced by the nearest one. */

/* the soft end of the cap, from work/level2/round4/thief/cap.js. rule: `cloth` (he runs) and `cloth_still` (he stands: low and soft, not like a gnome's hat) of thief.json */
const CAP_STEP = .015, CAP_COMB = 2600;
class ThiefCap {
  constructor(rule, x, y, back) { this.V = rule; this.t = 0; this.acc = 0; this.p = []; for (let i = 0; i <= rule.links; i++) this.p.push([x + back * i * rule.link * .45, y + i * rule.link * .85]); this.q = this.p.map(a => a.slice()); this.last = null; }
  shift(dx, dy) { for (const l of [this.p, this.q]) for (const a of l) { a[0] += dx; a[1] += dy; } }
  run(dt, ax, ay, back, hx, hy, ground) { const L = this.last; if (this.back && this.back !== back) for (const l of [this.p, this.q]) for (const a of l) a[0] = 2 * hx - a[0]; this.back = back;      // he turned round: the cloth goes with him
     if (!L || Math.hypot(ax - L[0], ay - L[1]) > 40) { if (L) this.shift(ax - L[0], ay - L[1]); this.last = [ax, ay]; } else if (Math.abs(ay - L[1]) > .6) this.shift(0, (ay - L[1]) * .7);      // in a fall the cloth goes most of the way with him, or it would stand up like a gnome's hat
    this.acc += dt; while (this.acc >= CAP_STEP) { this.acc -= CAP_STEP; this.step(ax, ay, back, hx, hy, ground); } this.last = [ax, ay]; }
  step(ax, ay, back, hx, hy, ground) {
    const V = this.V, p = this.p, q = this.q, n = V.links, L = V.link, hr = V.head, DTC = CAP_STEP, keep = Math.max(0, 1 - V.drag * DTC); this.t += DTC; p[0][0] = ax; p[0][1] = ay;
    for (let i = 1; i <= n; i++) {
      const a = p[i], b = p[i - 1]; let vx = a[0] - q[i][0]; const vy = a[1] - q[i][1]; q[i][0] = a[0]; q[i][1] = a[1]; const sp = Math.min(1, Math.hypot(vx, vy) / DTC / 110), dx = a[0] - b[0], dy = a[1] - b[1], d = Math.hypot(dx, dy) || 1, w = V.wave * (.12 * (V.calm || 1) + sp) * (.35 + .65 * i / n) * Math.sin(this.t * V.beat - i * V.lag) * DTC * DTC;
      if ((a[0] - hx) * back < 2 && a[1] < hy + hr) vx += back * CAP_COMB * DTC * DTC; a[0] += vx * keep - dy / d * w; a[1] += vy * keep + V.weight * DTC * DTC + dx / d * w;      // cloth on the wrong side of his head slides to the back
    }
    const r = V.root; p[1][0] += (ax + back * r[0] * L - p[1][0]) * r[2]; p[1][1] += (ay + r[1] * L - p[1][1]) * r[2]; const z = (V.curl || 0) * back, cz = Math.cos(z), sz = Math.sin(z);
    for (let i = 2; i <= n; i++) { const a = p[i - 2], b = p[i - 1], c = p[i], dx = b[0] - a[0], dy = b[1] - a[1]; c[0] += (b[0] + dx * cz - dy * sz - c[0]) * V.bend; c[1] += (b[1] + dx * sz + dy * cz - c[1]) * V.bend; }
    for (let k = 0; k < 6; k++) {
      for (let i = 1; i <= n; i++) { const a = p[i - 1], b = p[i], dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1, f = (d - L) / d; if (i === 1) { b[0] -= dx * f; b[1] -= dy * f; } else { a[0] += dx * f * .4; a[1] += dy * f * .4; b[0] -= dx * f * .6; b[1] -= dy * f * .6; } }
      for (let i = 2; i <= n; i++) { const b = p[i], dx = b[0] - hx, dy = b[1] - hy, d = Math.hypot(dx, dy) || 1; if (d < hr) { b[0] += dx / d * (hr - d) * .5; b[1] += dy / d * (hr - d) * .5; } if (ground !== null && b[1] > ground - 1.5) b[1] = ground - 1.5; }
    }
  }
  curve() { const p = this.p, n = p.length, o = []; for (let i = 0; i < n - 1; i++) { const a = p[Math.max(0, i - 1)], b = p[i], c = p[i + 1], d = p[Math.min(n - 1, i + 2)]; for (let j = 0; j < 5; j++) { const t = j / 5, f = m => .5 * (2 * b[m] + (c[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * c[m] - d[m]) * t * t + (3 * b[m] - a[m] - 3 * c[m] + d[m]) * t * t * t); o.push([f(0), f(1)]); } } o.push(p[n - 1].slice()); return o; }
  width(s) { const w = this.V.wide, u = s * (w.length - 1), i = Math.min(w.length - 2, Math.floor(u)); return w[i] + (w[i + 1] - w[i]) * (u - i); }
  /* put(x, y, tone): 0 to 3 the cloth, -1 the dark line around it. isCap(x, y): there the picture of the man already shows light cloth of the cap, so no line is drawn */
  draw(put, isCap) {
    const V = this.V, C = this.curve(), N = C.length - 1, xs = C.map(a => a[0]), ys = C.map(a => a[1]), X0 = Math.trunc(Math.min(...xs)) - 7, Y0 = Math.trunc(Math.min(...ys)) - 7, W = Math.trunc(Math.max(...xs)) + 8 - X0, H = Math.trunc(Math.max(...ys)) + 8 - Y0; if (!(W * H < 9000)) return;
    const l = new Int8Array(W * H).fill(-2);
    for (let y = Y0 + 1; y < Y0 + H - 1; y++) for (let x = X0 + 1; x < X0 + W - 1; x++) {
      let best = 1e9, s = 0, ex = 0, ey = 0, past = 0;
      for (let i = 0; i < N; i++) { const ax = C[i][0], ay = C[i][1], dx = C[i + 1][0] - ax, dy = C[i + 1][1] - ay, LL = dx * dx + dy * dy || 1e-9, tq = ((x - ax) * dx + (y - ay) * dy) / LL, u = Math.max(0, Math.min(1, tq)), fx = x - ax - dx * u, fy = y - ay - dy * u, d = fx * fx + fy * fy - i * 1e-6; if (d < best) { best = d; s = (i + u) / N; ex = fx; ey = fy; past = i === N - 1 ? (tq - 1) * Math.sqrt(LL) : 0; } }
      const r = this.width(s), d = Math.sqrt(Math.max(0, best)); if (d > r || past > 9) continue; const nx = ex / r, ny = ey / r, z = Math.sqrt(Math.max(0, 1 - nx * nx - ny * ny)), k = -.60 * nx - .62 * ny + .50 * z + V.fold * Math.sin(s * V.folds * 6.2832 - this.t * V.beat * .5); l[(y - Y0) * W + x - X0] = (k > -.42) + (k > .06) + (k > .62);
    }
    for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {
      const i = y * W + x, v = l[i], M = [l[i - W], l[i + W], l[i - 1], l[i + 1]]; if (v === -2) { if (M.some(a => a >= 0) && !isCap(X0 + x, Y0 + y)) put(X0 + x, Y0 + y, -1); continue; }
      let o = v; if (!M.includes(v) && [l[i - W - 1], l[i - W + 1], l[i + W - 1], l[i + W + 1]].filter(a => a === v).length < 2) { let n = 0; for (const a of M) if (a >= 0) { const c = M.filter(b => b === a).length; if (c > n) { n = c; o = a; } } } put(X0 + x, Y0 + y, o);
    }
  }
}

function makeThiefView(sim, R, SPR, V, fx, A) {
  const S = sim.S, T = sim.thief, s = T.state, P = sim.two.PLAY.data.thief, J = A.two.sheets.thief, { rr, px, anim, hero } = fx, N = A.two.palette.names, city = (k, i) => 512 + N[k][0] + i, clamp = (v, a, b) => v < a ? a : v > b ? b : v;
  if (!J) return Object.assign(standThiefView(sim, R, SPR, V, fx, A), {});      // no pictures yet: the plain stand-in
  const PRE = 'thief_b_', LIKE = { run: 'run', back: 'run', tired: 'run', walk: 'run', stand: 'mock', pant: 'mock', laugh: 'mock', count: 'mock', nose: 'mock', sit: 'mock', cower: 'mock', gasp: 'cower', rope: 'jump', steal: 'grab', up: 'land', lie: 'down', trip: 'fall', hide: 'down', idle: 'stand', hurl: 'grab' }, name = n => { for (let i = 0; i < 4 && !SPR[PRE + n]; i++) n = LIKE[n] || 'run'; return n; };
  const STILL = new Set((J.still || []).concat(PRE + 'grab')), CAP = J.ramps.cap.map(i => 384 + i), LINE = 384, pic = { n: 'stand', i: 0, t: 0, runP: 0, landT: 9, face: 1, lx: 0, lookT: 0 }, bits = [], words = [], caps = {}; let now = 0, out = 0;

  /* ---- which picture ---- */
  function pose() {
    const M = s.mode, air = !T.FIRM[clamp(Math.round(s.x), 0, T.FIRM.length - 1)] || s.h > 3, step = Math.floor(pic.runP);
    if (M === 'held') return ['held', -1]; if (M === 'shove' || s.poseT < .62 && s.pose === 'shove') return ['shove', Math.floor(s.poseT / .07)];
    if (M === 'trip') { const u = 1 - s.t / s.long, k = s.long > .5; return u < (k ? .35 : .55) ? ['trip', Math.floor(u / (k ? .35 : .55) * 6)] : k && u < .62 ? ['lie', -1] : ['up', Math.floor((u - (k ? .62 : .55)) / (k ? .38 : .45) * 4)]; }
    if (M === 'hide') return s.up ? ['up', 3] : ['hide', -1]; if (M === 'climb') return ['rope', -1];
    if (M === 'open') return s.act === 'run' ? ['run', step] : s.act === 'steal' || s.act === 'grab' ? s.act === 'steal' ? ['steal', Math.floor((s.clock - T.CHASE.OPEN.GRAB + .35) / .09)] : ['grab', Math.min(7, 4 + Math.floor((s.clock - T.CHASE.OPEN.GRAB) / .12))] : [s.act, -1];
    if (/wait|perch|plank|end/.test(M)) { if (s.h > 3 && M !== 'perch') return [s.vh < 0 ? 'jump' : 'fall', -1]; return [s.act, -1]; }
    if (air) return [s.h > 3 ? s.vh < 20 ? 'jump' : 'fall' : 'jump', -1]; if (pic.landT < .12) return ['land', Math.floor(pic.landT / .05)];
    if (Math.abs(s.v) < 12) return ['stand', -1]; return [s.pant || s.stumble > 0 ? 'tired' : s.look && s.lead <= 0 && M === 'run' ? 'back' : 'run', step];
  }
  const sprite = () => SPR[PRE + pic.n + (pic.face < 0 && SPR[PRE + pic.n + '_l'] ? '_l' : '')];
  const seat = () => pic.n === 'sit' && s.mode !== 'perch' ? -8 : 0;
  function tick() {
    now += DT; pic.landT += DT; pic.runP += Math.abs(s.x - pic.lx) > 30 ? 0 : Math.abs(s.x - pic.lx) / 6.6; pic.lx = s.x; let [n, i] = pose(); n = name(n); pic.face = s.face < 0 ? -1 : 1; if (n !== pic.n) { pic.n = n; pic.t = 0; } else pic.t += DT;
    const q = sprite(), all = q.frames.length, loops = !/trip|up|shove|steal|grab|land/.test(n); pic.i = i < 0 ? Math.floor(pic.t * 1000 / q.ms) % all : loops ? i % all : clamp(i, 0, all - 1);
    /* the cloth: one chain while he runs, one while he stands */
    const w = J.sew && J.sew[PRE + n], a = w && w[Math.min(w.length - 1, pic.i)], k = STILL.has(PRE + n) && J.cloth_still ? 'cloth_still' : 'cloth'; pic.cap = ''; if (a && n !== 'hide') { const f = pic.face, x = Math.round(s.x), y = Math.round(s.y) + seat(), g = /lie|trip|down/.test(n) ? y : null, back = a[4] * f; for (const c of ['cloth', 'cloth_still']) if (J[c]) { const o = caps[c] || (caps[c] = new ThiefCap(J[c], x + a[0] * f, y + a[1], back)); if (pic.cap !== c) o.run(DT, x + a[0] * f, y + a[1], back, x + a[2] * f, y + a[3], g); } pic.cap = k; }
    for (let j = bits.length - 1; j >= 0; j--) { const b = bits[j]; b.t += DT; b.x += b.vx * DT; b.y += b.vy * DT; b.vy += b.g * DT; if (b.floor !== undefined && b.y > b.floor && b.vy > 0) { b.y = b.floor; b.vy = b.vy > 60 ? -b.vy * .4 : 0; b.vx *= .6; } if (b.t > b.life) bits.splice(j, 1); }
    for (let j = words.length - 1; j >= 0; j--) if ((words[j].t += DT) > words[j].life) words.splice(j, 1);
    if ((s.mode === 'run' && s.pant || pic.n === 'pant') && Math.floor(now * 5) !== Math.floor((now - DT) * 5)) { const f = pic.n === 'pant' ? pic.face : 1; px(s.x - f * rr(0, 5), s.y - 32, -f * rr(10, 40), -rr(10, 30), 230 + Math.floor(rr(0, 2)), .35, 160, { over: 1 }); }      // drops of sweat
    if (s.mode === 'held' && s.held > .5 && s.held < 4.2 && Math.floor(now * 14) !== Math.floor((now - DT) * 14)) bit('coin', s.x + rr(-9, 9), s.y - 8, rr(-46, 46), -rr(20, 90), { floor: S.y - 2, life: rr(1.2, 2.6) });
    const x = s.x - V.camx; out = S.mode === 'play' && V.started && (x > R.vw + 6 || x < -8) && s.mode !== 'open' ? Math.min(1, out + DT * 4) : Math.max(0, out - DT * 5);
  }
  const bit = (n, x, y, vx, vy, o) => bits.push(Object.assign({ n, x, y, vx, vy, g: 420, t: 0, life: 1, p: rr(0, 4) }, o)), word = (w, x, y, life = .7) => { if (words.length < 5) words.push({ w, x, y, t: 0, life }); };

  function onEvent(e) {
    const see = Math.abs(e.x - V.camx - R.vw / 2) < R.vw;
    if (e.type === 'caught') { V.stop = Math.max(V.stop, .14); hero.kick(e.n > 1 ? 4 : 3, 0); V.parts.push({ k: 'star', x: e.x, y: S.y - 18, r: 11, t: 0, life: .12, over: 1 }); if (e.n > 1) fx.say('Caught!'); }
    if (e.type === 'shoved') { hero.kick(e.dir * 4, 0); for (let i = 0; i < 5; i++) anim('dust', S.x + e.dir * rr(-4, 12), S.y + 1, { t: -rr(0, .2) }); if (!e.small) fx.say('He got away!'); word('!', S.x, S.y - 44, .6); }
    if (e.type === 'thieftrip') { for (let i = 0; i < 4; i++) anim('dust', e.x + rr(-8, 12), e.y + 1, { t: -rr(0, .15) }); word('!', e.x, e.y - 42, .5); hero.kick(1, 1); }
    if (e.type === 'dodge' && see) word('!', e.x, e.y - 44, .45);
    if (e.type === 'thieflaugh' && see) { word('ha', e.x + 2, e.y - 42); word('ha', e.x + 10, e.y - 48, .95); }
    if (e.type === 'thiefland') { pic.landT = 0; anim('dust', e.x, e.y + 1); }
    if (e.type === 'thiefrun' && see && T.CHASE.SPRINT - 4 < s.v) anim('dust', e.x - 6, e.y + 1);
    if (e.type === 'steal') for (let i = 0; i < 10; i++) bit('coin', e.x - 4, e.y - 22, rr(-50, 40), -rr(50, 130), { floor: e.y - 2, life: rr(.8, 1.6) });
    if (e.type === 'coin') { anim('sparkle_gold', e.x, e.y - 3, { over: 1 }); }
    if (e.type === 'results') T.again = 1;      // who plays again has seen the theft
    if (e.type === 'found') word('!', e.x, e.y - 34, .6);
    if (e.type === 'whistle') word('!', e.x + 6, e.y - 40, .5);
    if (e.type === 'jarhit' || e.type === 'flybreak' || e.type === 'pilebreak') { const c = e.kind === 'awning' ? city('RED', 4) : e.kind === 'stall' || e.kind === 'shelf' ? city('WOO', 4) : city('TER', 4); for (let i = 0; i < 12; i++) V.parts.push({ k: 'chunk', x: e.x + rr(-6, 6), y: e.y + rr(-6, 4), vx: rr(-70, 70), vy: -rr(20, 130), g: 520, c: c + Math.floor(rr(0, 3)), s: 2, t: 0, life: rr(.4, .9) }); if (e.type === 'jarhit') { word('!', S.x, S.y - 40, .5); hero.kick(-3, 0); } }
  }
  function reset() { bits.length = words.length = 0; for (const k in caps) delete caps[k]; Object.assign(pic, { n: 'stand', t: 0, landT: 9, runP: 0, lx: s.x }); now = out = 0; }

  /* ---- drawing ---- */
  function man(camx, camy) {
    const x = Math.round(s.x) - camx, y = Math.round(s.y) - camy + seat(); if (x < -50 || x > R.vw + 50) return; const left = pic.face < 0; R.put(PRE + pic.n + (left && SPR[PRE + pic.n + '_l'] ? '_l' : ''), x, y, pic.i, left);
    const c = pic.cap && caps[pic.cap]; if (c) c.draw((a, b, t) => R.dot(a - camx, b - camy, t < 0 ? LINE : CAP[t]), (a, b) => { a -= camx; b -= camy; if (a < 0 || b < 0 || a >= R.vw || b >= R.vh) return false; const v = R.fb[b * R.vw + a]; return v === CAP[1] || v === CAP[2] || v === CAP[3]; });
  }
  function keeper(camx, camy) {
    const x = P.keeper - camx, y = T.lineAt(P.keeper) - camy, t = s.clock, O = T.CHASE.OPEN; if (x < -60 || x > R.vw + 60 || !SPR.keeper_stand) return; const open = s.mode === 'open', n = !open ? Math.abs(S.x - P.keeper) < 200 && V.t % 7 < 3.4 ? 'shout' : 'weep' : t < O.GRAB ? t > 1.2 ? 'proud' : 'sell' : t < O.SHOUT ? 'gasp' : t < 4.8 ? 'shout' : 'weep', k = SPR['keeper_' + n] ? 'keeper_' + n : 'keeper_stand', q = SPR[k];
    R.put(k, x, y, n === 'gasp' ? Math.floor((t - O.GRAB) / .09) : Math.floor((open ? t : V.t) * 1000 / q.ms) % q.frames.length); const d = t < O.GRAB + .1 ? 'keeper_stall' : 'keeper_stall_robbed'; if (SPR[d]) R.put(d, x, y);
  }
  const bar = (x, y, w, h, c) => R.rect(Math.round(x), Math.round(y), Math.round(w), Math.round(h), c);
  const crate = (x, y, w, h) => { const c = i => city('WOO', i); bar(x, y, w, h, c(0)); bar(x + 1, y + 1, w - 2, h - 2, c(4)); bar(x + 1, y + 1, w - 2, 1, c(6)); bar(x + 2, y + (h >> 1), w - 4, 1, c(2)); bar(x + 1, y + h - 3, w - 2, 1, c(3)); };
  /* what he has pulled over */
  function thrown(camx, camy) {
    for (const q of T.piles) { const o = q.state, x = q.x0 - camx, w = q.x1 - q.x0, y = q.y - camy; if (!o.on || o.on === 3 || x < -60 || x > R.vw + 20) continue; const u = o.on === 2 ? 1 : clamp(o.t / .3, 0, 1), d = (1 - u * u) * 26; if (SPR['pile_' + q.what]) R.put('pile_' + q.what, x + (w >> 1), y - d, o.on === 2 ? 1 : 0); else { crate(x, y - 13 - d, 15, 13); crate(x + 13, y - 11 - d * 1.2, 13, 11); crate(x + 5, y - q.tall - d * 1.5, 14, q.tall - 12); } }
    for (const q of T.flying) { const o = q.state; if (!o.on) continue; const x = o.x - camx, y = o.y - camy; if (q.what === 'jar') { const n = SPR.fly_jar ? 'fly_jar' : 'jar_round', f = SPR[n].frames.length; R.put(n, x, y + (n === 'fly_jar' ? 0 : 6), Math.floor(o.t * 14) % f); } else if (SPR.fly_awning) R.put('fly_awning', x, y, Math.floor(o.t * 9)); else for (let i = 0; i < 44; i++) { const h = 7 + Math.round(3 * Math.sin(i * .25 + o.t * 12)); bar(x - 22 + i, y - 8 + Math.round(3 * Math.sin(i * .14 + o.t * 7)), 1, h, city(i / 7 & 1 ? 'RED' : 'CLO', i % 7 < 2 ? 4 : 5)); } }
    if (T.own()) for (const q of T.poles) { const x = q.x - camx, y = q.y - camy; if (x < -40 || x > R.vw + 10) continue; const k = q.state, up = k.on, sw = up && k.t < 1 ? Math.round(3 * Math.sin(k.t * 20) * (1 - k.t)) : 0; if (up) { bar(x - 1, y - 50, 2, 50, city('WOO', 3)); bar(x - 5 + sw, y - 48, 11, 9, city('GLD', 5)); bar(x - 5 + sw, y - 48, 11, 1, city('GLD', 7)); } else if (k.t < 5) bar(x, y - 3, 40, 3, city('WOO', 4)); }
    if (T.own()) T.gates.forEach((q, i) => { const w = sim.two.walls()['gate' + i], x = q.x - 14 - camx, y = T.lineAt(q.x) - camy; if (w && x > -20 && x < R.vw) { crate(x, y - 70, 10, 70); bar(x + 2, y - 60, 6, 2, city('GLD', 5)); bar(x + 2, y - 20, 6, 2, city('GLD', 5)); } });
  }
  function coins(camx, camy) { s.coins.forEach((c, i) => { const x = c[0] - camx; if (x > -4 && x < R.vw + 4) R.put('coin', x, c[1] - camy + 2, Math.floor(V.t * 9 + i)); }); for (const b of bits) if (b.t < b.life - .5 || Math.floor(b.t * 16) & 1) R.put(b.n, b.x - camx, b.y - camy + 2, Math.floor(b.t * 12 + b.p)); }
  /* he is out of the picture: his purse at the edge, with an arrow, as high as he is */
  function sign(camx, camy) {
    if (out <= 0) return; const right = s.x > camx + R.vw / 2, y = clamp(Math.round(s.y - 18 - camy), 46, R.vh - 90), b = Math.round(1.5 * Math.sin(V.t * 7)), x = right ? R.vw - 15 - b : 15 + b, e = V.safe || { l: 0, r: 0 }, X = x + (right ? -e.r : e.l), d = right ? 1 : -1; R.put('purse', X - d * 2, y + 5, 0, false, { fade: out });
    for (let i = 0; i < 5; i++) for (let j = -i; j <= i; j++) if (out > .5) R.dot(X + d * (11 - i), y + j, i === 4 || Math.abs(j) === i ? 20 : 24);
  }
  function over(camx, camy) { for (const w of words) { const u = w.t / w.life; R.text(w.w, w.x - camx, Math.round(w.y - camy - 10 * u), 24, { center: true, fade: u > .7 ? (1 - u) / .3 : 1 }); } sign(camx, camy); }
  return { behind(camx, camy) { keeper(camx, camy); coins(camx, camy); thrown(camx, camy); man(camx, camy); }, over, onEvent, tick, reset, pic };
}
if (typeof module !== 'undefined') module.exports = { makeThiefView, ThiefCap };
