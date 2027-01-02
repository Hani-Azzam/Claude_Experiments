/* The people of level two, picture: reads the state of people.js, changes nothing. Pictures: assets/people.png + .json (src/people_art/pack.py), coins from assets/thief.png. docs/level-two.md */
const PEOPLE_MS = (SPR, n) => { const s = SPR[n]; return s ? s.ms : 100; };
/* which picture he shows now: [name without side, number]. Whole moves are spread over the time their rule takes */
function peoplePose(s, SPR, t) {
  const K = PEOPLE[s.kind], n = (q) => SPR[q] ? SPR[q].frames.length : 1, loop = (q, a = s.t) => [q, Math.floor(a * 1000 / PEOPLE_MS(SPR, q)) % n(q)], once = (q, u) => [q, Math.min(n(q) - 1, Math.max(0, Math.floor(u * n(q))))], own = t + s.nr * .37;
  if (s.kind === 'poor') return s.mode === 'cower' ? loop('poor_cower') : s.mode === 'look' ? s.t < .5 ? once('poor_look', s.t / .55 * .6) : ['poor_look', 2 + Math.floor(s.t * 3) % 3] : s.mode === 'thank' ? once('poor_thank', s.t / 1.3) : loop('poor_sit', own);
  if (s.mode === 'down') {
    const k = s.kind; if (s.ph < 2) return once(k + '_fly', s.t / .5); if (s.ph === 2) return loop(k + '_down'); if (s.ph === 4) return loop(k === 'pirate' ? 'pirate2_fall' : k === 'potman' ? 'potman2_fall' : k + '_fall'); return [k + '_crawl', Math.floor(s.p / 2.7) % n(k + '_crawl')];
  }
  if (s.kind === 'beggar') {
    if (s.mode === 'sit') return s.tellT < .95 ? once('beggar_tell', s.tellT / .95) : loop('beggar_sit', own); if (s.mode === 'rise') return once('beggar_open', s.t / K.rise);
    if (s.air) return s.vf < -40 ? once('beggar_jump', .5 + .5 * Math.min(1, s.t * 6)) : loop('beggar_fall'); if (s.mode === 'wind') return once('beggar_wind', s.t / K.wind); if (s.mode === 'act') return once('beggar_stab', s.t / K.act); if (s.mode === 'rest') return once('beggar_rest', s.t / K.rest);
    if (s.mode === 'hurt') return once(s.behind ? 'beggar_hurtf' : 'beggar_hurt', s.t / K.stagger); if (s.turnT > 0) return once('beggar_turn', 1 - s.turnT / .12); if (s.mode === 'walk') { const q = Math.floor(s.p / 3.8) % 8; return ['beggar_walk', s.v < 0 ? 7 - q : q]; } return loop('beggar_idle', own);
  }
  if (s.kind === 'potman') {
    const p = s.hat ? 'potman' : 'potman2', w = (s.j * 3) % 1; if (s.air) return loop(p + '_fall'); if (s.mode === 'wind') return once(p + '_wind', s.t / K.wind); if (s.mode === 'act') return once(p + '_loose', s.t / K.act); if (s.mode === 'rest') return once(p + '_take', s.t / K.rest);
    if (s.mode === 'hurt') return once(s.behind ? 'potman_hurtf' : 'potman_hurt', s.t / K.stagger); if (s.mode === 'walk') return [p + (s.v < 0 ? '_back' : '_walk'), Math.floor((s.j * 3 % 2) * 6) % 12]; return [p + '_jug', Math.floor(w * 8) % 8];
  }
  const h = Math.min(2, 3 - Math.max(1, s.hp)), p = 'pirate' + h + '_', B = K.barrel, Hi = K.hit;
  if (s.mode === 'roll') { const k = Math.floor(s.t / Hi.t * 12) % 8; return [p + 'roll', k]; } if (s.mode === 'back') return loop(p + 'back'); if (s.mode === 'up') return once(p + 'up', s.t / Hi.up); if (s.mode === 'flee') return loop('pirate2_flee'); if (s.air) return loop(p + 'fall');
  if (s.mode === 'open') { if (s.angry) return s.t < Hi.angry - Hi.storm[2] && Math.abs(s.p - (s.was0 || 0)) > 0 ? [p + 'storm', Math.floor(s.p / 4.6) % 8] : loop(p + 'open'); return s.t < .34 ? once(p + 'warn', s.t / .34) : loop(p + 'open'); }
  if (s.mode === 'clap') return once(p + 'clap', s.t / K.clap.act * .5); if (s.mode === 'sore') return s.t < .13 ? once(p + 'clap', .5 + s.t / .13 * .5) : loop(p + 'sore');
  if (s.mode === 'lift') { const T = s.quick ? Hi.quick : B.wind * .8; if (s.t < T) return once(p + 'lift', s.t / T); return s.v ? [p + 'carry', s.v < 0 ? 7 - Math.floor(s.p / 4) % 8 : Math.floor(s.p / 4) % 8] : loop(p + 'hold'); } if (s.mode === 'throw') return once(p + 'throw', .17 + s.t / .36 * .83);
  if (s.turnT > 0) return once(p + 'turn', 1 - s.turnT / .12); if (s.mode === 'walk') { const q = Math.floor(s.p / 4) % 8; return [p + 'walk', s.v < 0 ? 7 - q : q]; } return loop(p + 'idle', own);
}

function makePeopleView(sim, R, SPR, V, fx, A) {
  const S = sim.S, LV = sim.LV, P = sim.people, J = A.two.sheets.people, rp = J.ramps, c0 = 320, FIR = rp.fir.map(i => c0 + i), GRY = rp.gry.map(i => c0 + i), LEA = rp.lea.map(i => c0 + i), CLY = rp.cly.map(i => c0 + i), SND = rp.snd.map(i => c0 + i), { px, anim, rr, hero } = fx, bits = [], coins = [], rings = [], loose = [], clamp = (v, a, b) => v < a ? a : v > b ? b : v, near = (x, m = 50) => x > V.camx - m && x < V.camx + R.vw + m;
  const solid = (x, y) => { x |= 0; y |= 0; return x < 0 || x >= LV.w || y < 0 || y >= LV.h ? 0 : sim.GRID[y * LV.w + x]; }, floorAt = (x, y0, y1) => { for (let y = Math.max(0, y0 | 0); y <= y1 && y < LV.h; y++) if (solid(x, y)) return y; const q = sim.world.floor(x, Math.round(y0), Math.round(y1)); return q ? q.y : -1; };
  const dust = (x, y, o) => anim(SPR.skel_dust ? 'skel_dust' : 'dust', x, y, o), star = (x, y, r, life) => V.parts.push({ k: 'star', x, y, r, t: 0, life, over: 1 }), chunk = (x, y, vx, vy, c, s, life) => V.parts.push({ k: 'chunk', x, y, vx, vy, g: 520, c, s, t: 0, life });
  const sheet = 'thief' in A.two.sheets ? 'coin' : null, GOLD = [rp.saf[2], rp.saf[3]].map(i => c0 + i), parade = sim.two.PLAY.test && typeof makePeopleParade !== 'undefined' ? makePeopleParade(sim, R, SPR, V, fx, A) : null;
  /* something light that flies off and stays lying for a while: cloak, hat, scarf, belt, a pot that falls */
  const bit = (n, x, y, vx, vy, g, o) => { bits.push(Object.assign({ n, x, y, vx, vy, g, t: 0, a: 0, life: 7, lift: 4, spin: 1, flip: false, still: 0, drag: .4 }, o)); if (bits.length > 24) bits.shift(); };
  function money(x, y, dir, n) { for (let i = 0; i < n; i++) coins.push({ x: x + rr(-5, 5), y: y - rr(6, 18), vx: dir * rr(-10, 80) + rr(-50, 50), vy: -rr(110, 250), t: 0, a: rr(0, 4), still: 0, n: 0 }); if (coins.length > 60) coins.splice(0, coins.length - 60); }
  const flameBits = (x, y, n, v) => { for (let i = 0; i < n; i++) px(x + rr(-4, 4), y - rr(0, 5), rr(-v, v), -rr(v * .3, v * 1.3), FIR[Math.floor(rr(0, 4))], rr(.2, .55), 60, { over: 1 }); };
  const shards = (x, y, n, dir) => { for (let i = 0; i < n; i++) chunk(x + rr(-4, 4), y - rr(0, 4), dir * rr(0, 70) + rr(-70, 70), -rr(40, 170), CLY[i % 3], i % 3 ? 1 : 2, rr(.35, .7)); };

  function onEvent(e) {
    if (parade) parade.onEvent(e); if (e.x === undefined || !near(e.x, 90)) return; const y = e.y, q = e.kind;
    switch (e.type) {
      case 'persontell': px(e.x, y - 30, 0, -4, c0 + rp.wht[1], .1, 0, { over: 1 }); break;
      case 'personrise': if (q === 'beggar' && e.how !== 'come') { const p = P.all.find(p => p.state.x === e.x && p.state.y === y), f = p ? p.state.face : 1; bit('beggar_cloak', e.x - f * 3, y - 14, -f * rr(44, 62), -rr(150, 180), 330, { lift: 2, slow: 1, drag: 1.1, flip: f < 0, land: 'beggar_heap', life: 9 }); for (let i = 0; i < 7; i++) px(e.x + rr(-9, 9), y - rr(2, 20), rr(-40, 40), -rr(10, 70), GRY[1 + i % 3], rr(.25, .5), 160); dust(e.x - 8, y); dust(e.x + 8, y, { t: -.05 }); } if (q === 'pirate') { hero.kick(0, 2); dust(e.x - 9, y); dust(e.x + 10, y); } break;
      case 'personwind': break;
      case 'stab': for (let i = 0; i < 4; i++) dust(e.x - e.dir * (4 + i * 4), y, { t: -.03 * i }); break;
      case 'personstep': if (q === 'pirate') { dust(e.x + rr(-4, 4), y, { t: -.02 }); hero.kick(0, .6); } break;
      case 'personland': { const big = q === 'pirate'; dust(e.x - 7, y); dust(e.x + 8, y, { t: -.04 }); if (big || e.hard || e.v > 220) { hero.kick(0, big ? 4 : 2); if (big) for (let i = -3; i < 4; i++) dust(e.x + i * 9, y, { t: -.03 * Math.abs(i) }); } break; }
      case 'personhurt': {
        const by = y - (q === 'pirate' ? 20 : 17); V.stop = Math.max(V.stop, HIT_STOP[e.move] || .06); star(e.x - e.dir * 3, by, q === 'pirate' ? 12 : 9, .08); hero.kick(e.dir * 3, 1); for (let i = 0; i < 9; i++) px(e.x - e.dir * rr(-2, 6), by + rr(-7, 7), e.dir * rr(40, 190), rr(-70, 20), i & 1 ? 230 : GOLD[1], rr(.1, .26), 120, { over: 1 });
        if (q === 'pirate') { if (e.hp === 2) bit('pirate_scarf', e.x, y - 44, e.dir * 20 + 20, -170, 380, { lift: 3, life: 12, drag: .9 }); if (e.hp === 1) bit('pirate_belt', e.x, y - 20, -e.dir * 70, -210, 520, { lift: 4, life: 12 }); money(e.x, y - 10, e.dir, 3); for (let i = 0; i < 8; i++) px(e.x + rr(-9, 9), y - rr(8, 34), e.dir * rr(20, 80), -rr(20, 90), 88 + i % 8, rr(.25, .5), 320, { over: 1 }); } else money(e.x, y, e.dir, 1); break; }
      case 'persondown': V.stop = Math.max(V.stop, e.power >= 3 || q === 'pirate' ? .1 : .07); star(e.x, y - 18, q === 'pirate' ? 18 : 14, .1); hero.kick(e.dir * 5, q === 'pirate' ? 5 : 3); money(e.x, y, e.dir, q === 'pirate' ? 14 : q === 'potman' ? 4 : 5); if (q === 'beggar') bit('beggar_knife', e.x + e.dir * 4, y - 20, e.dir * 60, -210, 620, { lift: 1, life: 5 }); break;
      case 'personwater': for (const d of [-9, 0, 9]) anim(d ? 'splash_small' : 'splash', e.x + d, y + 3, { over: 1, t: -Math.abs(d) * .006 }); anim('ripple', e.x, y + 5); fx.drops(e.x, y, 20, 180, 60); break;
      case 'personburn': flameBits(e.x, y - 8, 16, 60); break; case 'hatoff': bit('potman_hat', e.x, y - 42, e.dir * 46, -190, 430, { lift: 3, life: 9, drag: .7 }); break;
      case 'potdrop': { const s = { x: e.x, y, face: 1, j: e.j, has: e.has, mode: 'idle', t: 0 }; for (let k = 0; k < 3; k++) if (e.has >> k & 1) { const [a, b] = juggled((e.j + k / 3) % 1); loose.push({ x: s.x + a, y: s.y + b, vx: e.dir * rr(5, 60) + rr(-30, 30), vy: -rr(0, 120), t: 0, a: k }); } break; }
      case 'pot': flameBits(e.x, y, 5, 40); break; case 'potback': star(e.x, y, 11, .09); V.stop = Math.max(V.stop, .06); hero.kick(e.dir * 2, 0); flameBits(e.x, y, 9, 90); break;
      case 'potfire': shards(e.x, y - 2, 12, 0); flameBits(e.x, y - 4, 16, 90); hero.kick(0, 2); star(e.x, y - 5, 10, .07); dust(e.x - 10, y); dust(e.x + 10, y); break; case 'potwater': anim('splash_small', e.x, y + 2, { over: 1 }); anim('ripple', e.x, y + 4); for (let i = 0; i < 8; i++) px(e.x + rr(-4, 4), y - 3, rr(-12, 12), -rr(20, 60), GRY[2 + i % 2], rr(.5, 1), -20); break;
      case 'clapwarn': for (let i = 0; i < 2; i++) dust(e.x + (i ? 10 : -10), y); break;
      case 'clap': rings.push({ x: e.x, y, t: 0 }); hero.kick(e.dir * 4, 2); V.stop = Math.max(V.stop, .03); for (let i = 0; i < 14; i++) { const a = i / 14 * 6.283; px(e.x + Math.cos(a) * 10, y + Math.sin(a) * 10, Math.cos(a) * rr(90, 170), Math.sin(a) * rr(90, 170), i & 1 ? 230 : GOLD[1], rr(.1, .22), 0, { over: 1 }); } for (let i = 0; i < 5; i++) dust(e.x + e.dir * i * 7, y + 21, { t: -.03 * i }); break;
      case 'barrelup': dust(e.x - e.dir * 16, y); dust(e.x - e.dir * 22, y, { t: -.05 }); break; case 'barrelland': hero.kick(0, 3); dust(e.x - 7, y + 8); dust(e.x + 7, y + 8); break; case 'barrelback': star(e.x, y, 13, .1); V.stop = Math.max(V.stop, .07); hero.kick(e.dir * 4, 1); for (let i = 0; i < 7; i++) chunk(e.x, y, -e.dir * rr(0, 80), -rr(20, 120), LEA[i % 3], 1, rr(.3, .6)); break;
      case 'barrelburst': anim('barrel_burst', e.x, (floorAt(e.x, y, y + 60) + 1 || y + 9) - 1, { over: 1 }); hero.kick((e.dir || 1) * 3, 2); star(e.x, y, 14, .09); for (let i = 0; i < 12; i++) chunk(e.x + rr(-6, 6), y + rr(-6, 6), rr(-120, 120), -rr(30, 190), LEA[i % 3], i % 4 ? 1 : 2, rr(.4, .8)); break;
      case 'pirateroll': for (let i = 0; i < 4; i++) dust(e.x + e.dir * i * 9, y, { t: -.08 * i }); break; case 'thanks': break;
    }
  }
  /* where a pot of the juggle is, u = part of its round: high over his hat to the near hand, low from hand to hand. The hands are drawn to fit: hands() in people_moves.py */
  function juggled(u) { if (u < .66) { const v = u / .66; return [14 - 27 * v, -24 - 44 * 4 * v * (1 - v)]; } const v = (u - .66) / .34, e = v * v * (3 - 2 * v); return [-13 + 26 * e, -24 + 5 * Math.sin(v * Math.PI)]; }
  const hand = (n, i, far) => { const a = J.hands[n] && J.hands[n][i]; return a ? [a[far ? 2 : 0], a[far ? 3 : 1] - 4] : [0, -24]; };
  function pots3(s, name, i, x, y) {
    const K = PEOPLE.potman, f = s.face, t = V.t, at = (a, b, k) => R.put('pot', x + a * f, y + b, Math.floor(t * 14 + k)); if (!s.has || s.air) return;
    if (/wind|act|rest/.test(s.mode)) {      // one in the throwing hand, one comes down into the other hand, one flies very high; then a new one out of the bag
      const T = s.mode === 'wind' ? s.t : s.mode === 'act' ? K.wind + s.t : K.wind + K.act + s.t, all = K.wind + K.act + K.rest, n = name.replace('2', ''), up = K.turn / 3, low = all - up, v = T / all; at(14 - 27 * v, -24 - 100 * 4 * v * (1 - v), 2);
      if (T < up) { const u = .33 + .33 * T / up, q = juggled(u); at(q[0] + (13 - -13) * (T / up) * .999, q[1], 1); } else if (T < low) at(...hand(n, i, 1), 1); else { const q = juggled((T - low) / up * .33); at(q[0], q[1], 1); }
      if (s.mode === 'wind') at(...hand(n, i, 0), 0); else if (s.mode === 'rest' && s.t > K.rest * .45) { const k = (s.t / K.rest - .45) / .55, a = hand(n, i, 0), b = [13, -24]; at(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, 0); } return;
    }
    if (/hurt/.test(s.mode)) return; for (let k = 0; k < 3; k++) if (s.has >> k & 1) at(...juggled((s.j + k / 3) % 1), k);
  }
  function tick() {
    if (parade) parade.tick();
    for (let i = bits.length - 1; i >= 0; i--) { const b = bits[i]; b.t += DT; if (b.t > b.life) { bits.splice(i, 1); continue; } if (b.still) continue; b.vy = Math.min(b.slow ? 84 : 300, b.vy + b.g * DT); b.vx *= 1 - b.drag * DT; if (b.slow && b.vy > 0) b.x += Math.sin(b.t * 6) * 14 * DT; b.x += b.vx * DT; b.y += b.vy * DT; if (solid(b.x + Math.sign(b.vx) * 4, b.y - 3) === 1) b.vx *= -.3; if (b.vy > 0) { const g = floorAt(b.x, b.y - 2, b.y + b.lift + 1); if (g >= 0) { b.y = g; b.still = 1; b.vx = 0; } } if (b.y > LV.h + 20) bits.splice(i, 1); }
    for (let i = coins.length - 1; i >= 0; i--) { const c = coins[i]; c.t += DT; if (c.t > 9) { coins.splice(i, 1); continue; } if (c.t > .5 && S.mode === 'play' && Math.abs(c.x - S.x) < 11 && c.y > S.y - 30 && c.y < S.y + 5) { coins.splice(i, 1); fx.emit('coinget', { x: c.x, y: c.y }); for (let k = 0; k < 4; k++) px(c.x, c.y - 3, rr(-26, 26), -rr(20, 60), GOLD[k & 1], rr(.2, .4), 60, { over: 1 }); continue; }
      if (c.still) continue; c.vy += 640 * DT; c.a += (Math.abs(c.vx) + 60) * .1 * DT * 1.6; const nx = c.x + c.vx * DT; if (solid(nx, c.y - 2) === 1) c.vx *= -.5; else c.x = nx; c.y += c.vy * DT; if (c.vy > 0) { const g = floorAt(c.x, c.y - c.vy * DT - 1, c.y + 1); if (g >= 0) { c.y = g; if (c.vy > 50 && c.n < 4) { c.n++; if (c.n < 3) fx.emit('coindrop', { x: c.x, y: c.y, v: c.vy / 300 }); c.vy *= -.45; c.vx *= .65; } else { c.vy = 0; c.vx *= .9; if (Math.abs(c.vx) < 6) c.still = 1; } } } if (c.y > LV.h) coins.splice(i, 1); }
    for (let i = loose.length - 1; i >= 0; i--) { const b = loose[i]; b.t += DT; b.vy += 700 * DT; b.x += b.vx * DT; b.y += b.vy * DT; const g = b.vy > 0 ? floorAt(b.x, b.y - 2, b.y + 4) : -1; if (g >= 0 || b.y > LV.h) { shards(b.x, b.y, 8, 0); flameBits(b.x, b.y, 6, 50); fx.emit('potbreak', { x: b.x, y: b.y }); loose.splice(i, 1); } }
    for (let i = rings.length - 1; i >= 0; i--) if ((rings[i].t += DT) > .25) rings.splice(i, 1);
    for (const q of P.pots) { const s = q.state; if (s.at === 'fly' && near(s.x) && rr(0, 1) < .5) px(s.x + rr(-2, 2), s.y + rr(-3, 2), -s.vx * .12 + rr(-10, 10), rr(-26, 6), FIR[Math.floor(rr(0, 4))], rr(.14, .34), 20, { over: 1 }); if (s.at === 'burn' && near(s.x) && s.t < .95 && rr(0, 1) < .16) px(s.x + rr(-10, 10), s.y - rr(2, 10), rr(-6, 6), -rr(20, 60), FIR[Math.floor(rr(0, 3))], rr(.25, .6), -10, { over: 1 }); }
    for (const q of P.barrels) { const s = q.state; if (s.at === 'roll' && near(s.x) && rr(0, 1) < .1) dust(s.x - Math.sign(s.vx) * 6, s.y + 8); }
    for (const p of P.all) if (p.kind === 'pirate' && near(p.state.x)) { const s = p.state; if (s.mode === 'roll' && rr(0, 1) < .14) dust(s.x, s.y); if (s.mode === 'open' && s.angry && rr(0, 1) < .06) px(s.x + rr(-5, 5), s.y - 46, rr(-14, 14), -rr(20, 40), SND[3], rr(.3, .5), -20); if (s.mode === 'flee' && rr(0, 1) < .12) px(s.x + rr(-6, 6), s.y - 40, rr(-10, 10) - s.face * 30, -rr(20, 70), 90, rr(.3, .5), 260, { over: 1 }); }
  }
  const order = { poor: 0, beggar: 1, potman: 1, pirate: 2 };
  function draw(p, camx, camy) {
    const s = p.state; if (s.mode === 'away' || s.mode === 'gone' || !near(s.x, 60)) return; const [n, i] = peoplePose(s, SPR, V.t), x = Math.round(s.x) - camx, shake = s.jolt < .1 ? (Math.floor(s.jolt * 60) & 1 ? 1 : -1) : 0, y = Math.round(s.y + s.dy) - camy, left = s.face < 0, name = left && SPR[n + '_l'] ? n + '_l' : n; if (!SPR[name]) return;
    const fade = s.mode === 'down' && s.ph === 5 ? 1 - s.t / PEOPLE.CRAWL[2] : 1, white = s.jolt < .03; R.put(name, x + shake, y, i, left, white ? { col: 230, fade } : { fade }); if (p.kind === 'potman' && s.mode !== 'down') pots3(s, n, i, x, y);
    /* the warning of the dagger: it flashes at its highest point */
    if (s.mode === 'wind' && s.kind === 'beggar' && s.t > .12 && s.t < .42) { const a = s.t < .24 ? s.t - .12 : .42 - s.t, r = 1 + Math.round(a * 26), X = x - s.face * 11, Y = y - 41; for (let q = -r; q <= r; q++) { R.dot(X + q, Y, 230); R.dot(X, Y + q, 230); } }
    if (s.mode === 'sit' && s.kind === 'beggar' && s.tellT > .36 && s.tellT < .6) { const r = s.tellT < .5 ? 2 : 1; for (let q = -r; q <= r; q++) { R.dot(x - s.face * 15 + q, y - 3, 230); R.dot(x - s.face * 15, y - 3 + q, 230); } }
  }
  function behind(camx, camy) {
    if (parade) parade.behind(camx, camy);
    for (const b of bits) { const x = b.x - camx, y = b.y - camy, fade = Math.min(1, (b.life - b.t) * 1.5); if (b.n === 'beggar_cloak') { if (b.still) R.put(b.land, x, y, 0, b.flip, { fade }); else R.put(b.n, x, y, Math.min(8, Math.floor(b.t * 11)), b.flip, { fade }); } else if (SPR[b.n]) { const N = SPR[b.n].frames.length; R.put(b.n, x, y - (b.still ? b.lift : 0), b.still ? 0 : Math.floor(b.t * 1000 / SPR[b.n].ms) % N, b.flip, { fade }); } }
    for (const k of [0, 1, 2]) for (const p of P.all) if (order[p.kind] === k && /down|gone/.test(p.state.mode)) draw(p, camx, camy); for (const k of [0, 2, 1]) for (const p of P.all) if (order[p.kind] === k && !/down|gone/.test(p.state.mode)) draw(p, camx, camy);
    for (const c of coins) { const fade = c.t > 8 ? 9 - c.t : 1; if (sheet) R.put('coin', c.x - camx, c.y - camy - 1, c.still ? 1 : Math.floor(c.a) % 4, false, { fade }); else R.rect(Math.round(c.x - camx) - 1, Math.round(c.y - camy) - 2, 2, 2, GOLD[0]); if (c.still && Math.floor(V.t * 3 + c.x) % 7 === 0) R.dot(Math.round(c.x - camx), Math.round(c.y - camy) - 3, 230); }
  }
  function front(camx, camy) {
    for (const b of loose) R.put('pot_spin', b.x - camx, b.y - camy, Math.floor(b.t * 20 + b.a));
    for (const q of P.pots) { const s = q.state; if (s.at === 'off' || !near(s.x)) continue; const x = s.x - camx, y = s.y - camy; if (s.at === 'fly') { const d = Math.hypot(s.vx, s.vy) || 1; for (let k = 4; k > 0; k--) { const r = k < 2 ? 2 : k < 4 ? 1.6 : 1; R.rect(Math.round(x - s.vx / d * (2 + k * 2.4) - r), Math.round(y - s.vy / d * (2 + k * 2.4) - r), Math.round(r * 2), Math.round(r * 2), FIR[4 - k]); } R.put('pot_spin', x, y, (s.vx < 0 ? 7 - Math.floor(s.t * 22) % 8 : Math.floor(s.t * 22) % 8)); } else R.put('pot_fire', x, y, Math.min(13, Math.floor(s.t / PEOPLE.pot.burn * 14))); }
    for (const q of P.barrels) { const s = q.state; if (s.at === 'off' || !near(s.x)) continue; if (s.at === 'fly') R.put('barrel_fly', s.x - camx, s.y - camy, ((Math.floor(s.t * 26) * (s.vx < 0 ? -1 : 1)) % 16 + 16) % 16); else R.put('cask', s.x - camx, s.y - camy, ((Math.floor(s.p / (Math.PI * 16) * 16)) % 16 + 16) % 16); }
    for (const r of rings) R.put('clap_ring', r.x - camx, r.y - camy, Math.min(5, Math.floor(r.t / .042)));
    if (P.shared.daze > 0 && S.mode === 'play') for (let i = 0; i < 3; i++) { const a = V.t * 9 + i * 2.1, x = Math.round(S.x - camx + Math.cos(a) * 9), y = Math.round(S.y - camy - 33 + Math.sin(a) * 2.4); R.dot(x, y, GOLD[1]); R.dot(x + 1, y, GOLD[0]); R.dot(x - 1, y, GOLD[0]); R.dot(x, y - 1, GOLD[0]); }
  }
  return { behind, front, tick, onEvent, back: parade && parade.back ? parade.back : undefined, far: parade && parade.far ? parade.far : undefined, sky: parade && parade.sky ? parade.sky : undefined, below: parade && parade.below ? parade.below : undefined, over: parade && parade.over ? parade.over : undefined, near: parade && parade.near ? parade.near : undefined, reset() { bits.length = coins.length = rings.length = loose.length = 0; if (parade) parade.reset(); } };
}
if (typeof module !== 'undefined') module.exports = { makePeopleView, peoplePose };
