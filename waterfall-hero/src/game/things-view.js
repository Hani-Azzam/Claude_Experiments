/* Draws the living world: the level from its pieces, every body, rope, plant and animal, water, fire, dust and glow. Rules are in things.js;
   nothing here changes them. Pictures: assets/things.png + things.json. Something without a picture is drawn as a flat shape. */
/* unpacked picture and table of assets/things.* -> sprites with their own sheet */
function addThings(SPR, img, J) { const sheet = { w: img.w, h: img.h, px: img.px }; for (const n in J.sprites) SPR[n] = Object.assign({ sheet, ms: 100 }, J.sprites[n]); return J; }
const DIMW = Uint8Array.from({ length: 256 }, (_, i) => i >= 40 && i < 56 ? i + 193 : i >= 233 && i < 249 ? i - 177 : i >= 88 && i < 100 ? i + 145 : i);      // falling water in the shade
/* the level as one picture, stamped from its pieces when it loads */
function paintWorld(LV, SPR, FG) {
  const W = LV.w, H = LV.h, blank = () => ({ w: W, h: H, px: new Uint8Array(W * H).fill(255) }), world = blank(), front = blank();
  const stamp = (L, n, x, y, x0 = 0, x1 = W, y1 = H) => { const dim = n.slice(-4) === '~dim', s = SPR[dim ? n.slice(0, -4) : n]; if (!s) return; const f = s.frames[0], Q = s.sheet.px, sw = s.sheet.w; x -= s.ax; y -= s.ay; for (let j = Math.max(0, -y); j < f[3] && y + j < y1; j++) for (let i = Math.max(0, x0 - x); i < f[2] && x + i < x1; i++) { const v = Q[(f[1] + j) * sw + f[0] + i]; if (v !== 255) L.px[(y + j) * W + x + i] = dim ? DIMW[v] : v; } };
  for (const t of LV.far) stamp(world, ...t); const behind = world.px.slice(), shelves = (LV.oneway || []).map((o, i) => ({ i, o })), breaks = [];
  /* what stands behind a ledge that can break: the picture as it was before the ledge was stamped */
  for (const t of LV.terrain) { const q = shelves.find(q => q.o.at ? q.o.at === t : q.o.piece === t[0] && Math.abs(q.o.x + q.o.y.length / 2 - t[1]) < 1 && q.o.y[0] === t[2]), s = q && SPR[t[0]], f = s && s.frames[0], was = s && world.px.slice(); stamp(world, ...t); if (s) { const b = { i: q.i, x: t[1] - s.ax, y: t[2] - s.ay, w: f[2], h: f[3], px: new Uint8Array(f[2] * f[3]).fill(254) }; for (let y = 0; y < b.h; y++) for (let x = 0; x < b.w; x++) { const X = b.x + x, n = (b.y + y) * W + X; if (X >= 0 && X < W && world.px[n] !== was[n]) b.px[y * b.w + x] = was[n]; } breaks.push(b); } }
  const mask = world.mask = new Uint8Array(W * H); const own = blank(); for (const t of LV.terrain) stamp(own, ...t); for (let i = 0; i < mask.length; i++) if (own.px[i] !== 255) mask[i] = 1;      // mask: where the ground stands in front of the young trees
  for (const [n, x, y] of LV.deco) stamp(world, n, x, y, 0, W, n === 'hang_beam_post' ? y : H); for (const t of LV.near || []) stamp(front, ...t);
  // the dark grass close to the eye: pieces of the river level's, put in this order
  let fg = { w: 1, h: 1, px: new Uint8Array([255]) }; if (FG && LV.nearby) { const w = Math.max(...LV.nearby.map(c => c[0] + c[2] - c[1])); fg = { w, h: FG.h, px: new Uint8Array(w * FG.h).fill(255) }; for (const [x, a, b] of LV.nearby) for (let y = 0; y < FG.h; y++) for (let i = 0; i < b - a && x + i < w; i++) fg.px[y * w + x + i] = FG.px[y * FG.w + a + i]; }
  for (const L of [front, fg]) { const B = L.box = [L.w, L.h, 0, 0]; for (let y = 0, i = 0; y < L.h; y++) for (let x = 0; x < L.w; x++, i++) if (L.px[i] !== 255) { if (x < B[0]) B[0] = x; if (x >= B[2]) B[2] = x + 1; if (y < B[1]) B[1] = y; B[3] = y + 1; } }
  return { world, front, fg, breaks };
}

function makeThingsView(sim, R, SPR, V, fx, J) {
  const S = sim.S, LV = sim.LV, world = sim.world, { P, T, Y } = world, { px, anim, rr, emit, hero } = fx, clamp = (v, a, b) => v < a ? a : v > b ? b : v, MAP = J.maps, PI = Math.PI; let clock = 0;
  FREEZE.thrown = .001; FREEZE.bash = .07; KICK.thrown = .01; KICK.bash = 3;
  const has = n => SPR[n] !== undefined;
  let veil = null;                                                 // while something grows or fades: which pixels of it are there already
  /* a sprite, through a colour table if wanted. cut: nothing below this row; fade 0..1 in ordered dither */
  function draw(n, x, y, i = 0, o) {
    const s = SPR[n]; if (!s) return; const N = s.frames.length, f = s.frames[s.loop ? ((i % N) + N) % N : clamp(i, 0, N - 1)], w = f[2], h = f[3], vw = R.vw, vh = R.vh, fb = R.fb, Q = s.sheet || fx.sprites, map = o && o.map, fade = o && o.fade !== undefined ? o.fade : 1, over = o && o.over, near = o && o.near; x = Math.round(x) - s.ax; y = Math.round(y) - s.ay;
    const x0 = Math.max(0, -x), x1 = Math.min(w, vw - x), y0 = Math.max(0, -y), y1 = Math.min(h, (o && o.cut !== undefined ? Math.min(vh, o.cut) : vh) - y);
    if (!map && !over && fade >= 1 && !veil) { const px = Q.px; for (let j = y0; j < y1; j++) for (let r = (f[1] + j) * Q.w + f[0] + x0, q = (y + j) * vw + x + x0, e = q + x1 - x0; q < e; q++, r++) { const v = px[r]; if (v !== 255) fb[q] = v; } return; }      // the common case, kept short
    for (let j = y0; j < y1; j++) for (let k = x0, r = (f[1] + j) * Q.w + f[0], q = (y + j) * vw + x; k < x1; k++) { let v = Q.px[r + k]; if (v === 255) continue; if (fade < 1 && B8[((y + j) & 7) * 8 + ((x + k) & 7)] >= fade) continue; if (veil && !veil(x + k, y + j)) continue; if (over && !over(fb[q + k])) continue; if (map && !(near && (x + k - near[0]) ** 2 + (y + j - near[1]) ** 2 > near[2])) v = map[v]; fb[q + k] = v; }
  }
  const put = draw, dot = (x, y, c) => { if (!veil || veil(Math.round(x), Math.round(y))) R.dot(x, y, c); };
  /* a tree of the backdrop, its top pushed b pixels aside; the ground stands in front of its foot */
  function bent(n, x, y, b, map) {
    const s = SPR[n]; if (!s) return; const f = s.frames[0], w = f[2], h = f[3], Q = s.sheet, M = fx.layers().world.mask, W = LV.w, vw = R.vw, vh = R.vh, fb = R.fb; x = Math.round(x) - s.ax; y = Math.round(y) - s.ay;
    for (let j = Math.max(0, -y); j < h && y + j < vh; j++) { const X = x + Math.round(b * Math.pow(1 - j / h, 1.4)), r = (f[1] + j) * Q.w + f[0], q = (y + j) * vw + X, m = (y + j + V.camy) * W + X + V.camx; for (let k = Math.max(0, -X), e = Math.min(w, vw - X); k < e; k++) { const v = Q.px[r + k]; if (v !== 255 && !M[m + k]) fb[q + k] = map ? map[v] : v; } }
  }
  const under = (x, y) => fx.layers().world.mask[(y + V.camy) * LV.w + x + V.camx] === 1;
  /* a line of light around the thing his hand would take */
  function edge(n, x, y, i, c, buried) {
    const s = SPR[n]; if (!s) return; const N = s.frames.length, f = s.frames[s.loop ? ((i % N) + N) % N : clamp(i, 0, N - 1)], w = f[2], h = f[3], Q = s.sheet.px, sw = s.sheet.w, full = (u, v) => u >= 0 && v >= 0 && u < w && v < h && Q[(f[1] + v) * sw + f[0] + u] !== 255; x = Math.round(x) - s.ax; y = Math.round(y) - s.ay;
    for (let v = -1; v <= h; v++) for (let u = -1; u <= w; u++) if (!full(u, v) && (full(u - 1, v) || full(u + 1, v) || full(u, v - 1) || full(u, v + 1)) && !(buried && under(x + u, y + v))) R.dot(x + u, y + v, c);
  }
  /* how far the picture of a round thing ends above the ground it lies on: uneven stones touch the ground with whatever side is down */
  const LOW = new Map(), lowOf = (n, i) => { const k = n + i; let v = LOW.get(k); if (v === undefined) { const s = SPR[n], f = s.frames[i % s.frames.length]; v = 0; for (let j = f[3] - 1; j >= 0 && !v; j--) for (let u = 0; u < f[2]; u++) if (s.sheet.px[(f[1] + j) * s.sheet.w + f[0] + u] !== 255) { v = j + 1 - s.ay; break; } LOW.set(k, v); } return v; };
  const turnOf = (n, a) => { const N = SPR[n].turn || 1; let i = Math.round(a / (2 * PI / N)) % N; return i < 0 ? i + N : i; };
  const nameOf = b => { const end = (KINDS[b.kind].state || [])[b.state] || '', n = b.sp; if (b.char && has(n + '_char')) return n + '_char'; if (b.burn > 0 && has(n + '_burn')) return n + '_burn'; if (b.kind === 'lamp' && !b.burning && has(n + '_out')) return n + '_out'; return end && has(n + end) ? n + end : n; };
  const mapOf = (b, n) => blink.get(b.n) > V.clock || (b.piece && P.tick - b.born < 3 && V.clock < st.white) ? MAP.flash : b.char && !/char|burnt/.test(n) ? MAP.char : b.wetness > .5 && b.kind !== 'lamp' ? MAP.wet : null;
  const see = (x0, x1, m = 40) => x1 > V.camx - m && x0 < V.camx + R.vw + m;

  /* ---- what happens: every blow has a contact (a white blink, a short stop, a push of the camera along the blow), matter that flies by the force
     and the material (things-fx.js), and something that settles afterwards. Sounds hear the same events: things-sound.js ---- */
  const fly = makeThingsFx(R, SPR, V, Y, hero, rr), blink = new Map(), { puff, dust, burst, bit, spray, splash, drops, stop, rumble, light } = fly, over = { over: 1 };
  const star = (x, y, r) => V.parts.filter(p => p.k === 'star').length > 1 ? 0 : V.parts.push({ k: 'star', x, y, r, t: 0, life: .09, over: 1 }), ground = (x, y) => { for (let j = 0; j < 9; j++) if (Y.sdf(x, y + j) < 1) return y + j; return y; };
  function onEvent(e) {
    if (e.type === 'hurl' && Math.abs(e.x - S.x) < 60) Object.assign(st, { aim: e.n, aimT: 0, aimX: e.x, aimD: e.dir, landed: 0 }); else if (st.aim >= 0 && e.n === st.aim && e.type === 'smash') st.landed = st.landed || .01;
    const near = e.x === undefined || see(e.x, e.x, 60); if (!near) return; const x = e.x, y = e.y, m = e.material, d = e.dir || 0;
    switch (e.type) {
      case 'hit': { if (e.move !== 'thrown') { if (V.clock - st.struck < 48) V.stop = Math.min(V.stop, st.more++ < 2 ? .016 : .006); else { st.more = 0; st.struck = V.clock; st.stars = 0; V.stop = Math.min(V.stop, Math.max(.01, .11 - st.tired)); st.tired += V.stop; } }      // one stop for one swing, however much it meets, and two stars of sparks at most
        const n = 'spark_' + m; if (has(n) && (e.move === 'thrown' || st.stars++ < 2)) anim(n, x, y, over); if (m === 'crystal') light(x, y, 46, .2, 'cold'); let best = null, bd = 400; for (const b of P.b) if (b.on && b.mat === m && x > b.x0 - 8 && x < b.x1 + 8 && y > b.y0 - 8 && y < b.y1 + 8) { const q = (b.x - x) ** 2 + (b.y - y) ** 2; if (q < bd) { bd = q; best = b; } } if (best) blink.set(best.n, V.clock + 6); st.spot = [x, y]; if (m === 'stone' || m === 'clay') for (let i = 0; i < 2; i++) puff(x, y, d * rr(20, 60), -rr(4, 24), 2.2, .3, m); break; }
      case 'clank': anim('spark_stone', x, y, over); spray('stone', x - d * 2, y, 4 + 3 * e.power, -d, 60 + 25 * e.power, 2, 4); for (let i = 0; i < 2 + e.power; i++) puff(x - d * 2, y + rr(-4, 4), -d * rr(14, 50), -rr(2, 20), 2 + .5 * e.power, .35, 'stone'); hero.kick(-d * (.6 + .6 * e.power), 0); if (e.power >= 3) { stop(.04); rumble(1.2, .2); } break;      // steel on the rock of the level
      case 'crack': spray(m, x, y, 6, d, 100, 8, 5); blink.set(e.n, V.clock + 6); burst(x, y, 10, 6, .12, m, d); break;
      case 'smash': {
        st.white = V.clock + 7; st.spot = [x - d * 6, y];
        const w = e.w, h = e.h, big = clamp(Math.max(w, h) / 46 + (m === 'stone' && w > 20 ? .15 : 0), .08, 1), c = m === 'moss' ? 'soil' : m; spray(m, x, y, clamp(Math.round(3 + big * 11), 3, 14), d, 90 + 70 * big + 20 * (e.power || 1), w / 2, h / 2);
        if (m === 'clay') { star(x, y, 5); for (let i = 0; i < 3; i++) puff(x + rr(-4, 4), y + rr(-4, 4), d * 30 + rr(-30, 30), -rr(0, 20), 3, .35, 'clay'); } else if (m !== 'crystal') burst(x, y, w, h, big, c, d);
        const old = /^(half|lump|chunk|plank|stick|round|shard)$/.test(e.kind); if (!old) { stop((.018 + .075 * big) * (m === 'clay' ? .5 : 1)); hero.kick(d * (1 + 3 * big), (d ? .5 : 1) * (1 + 2.5 * big)); if (big > .55) rumble(2.2 * big, .35); } else if (big > .3) hero.kick(d, 1); break;
      }
      case 'pulled': {                                                // it gives way: soil goes up, clods rain down
        const s = clamp(e.size / 34, .3, 1), n = Math.round(6 + 14 * s); for (let i = 0; i < n; i++) { const a = rr(-1, 1); bit('clod_' + 'abc'[i % 3], x + a * 11 * s, y - 2, a * rr(30, 130), -rr(110, 190 + 130 * s), 2); } spray('soil', x, y - 2, Math.round(10 * s), 0, 150, 12 * s, 2);
        for (let i = 0; i < 6 + 15 * s; i++) { const a = rr(-1, 1); puff(x + a * 13 * s, y - 2, a * (70 + 130 * s), -rr(20, 80 + 120 * s) * (1.1 - Math.abs(a)), rr(1.6, 2.6) + 3 * s * rr(.3, 1), rr(.35, .5) + .35 * s, i % 3 ? 'moss' : 'stone'); } hero.kick(0, 2 + 3 * s); stop(.03 + .05 * s); rumble(2.4 * s, .4); break;
      }
      case 'strain': st.pull = .04; break;
      case 'lift': V.grabbed = 1; if (S.ground || y > S.y - 30) { dust(S.x, S.y, .06 + .2 * e.w, 'moss', 7); } for (let i = 0; i < 5 * e.w + 1; i++) bit('bit_soil', x + rr(-8, 8), y + rr(0, 8), rr(-20, 20), rr(0, 30)); break;
      case 'hurl': { const w = e.w; V.thrown = 1; for (let i = 0; i < 3 + 6 * w; i++) puff(S.x - d * rr(2, 12), S.y - 1, -d * rr(30, 70 + 80 * w), -rr(2, 14), 2 + 3.4 * w, .3 + .3 * w, 'moss'); for (let i = 0; i < 6 + 8 * w; i++) px(x - d * rr(4, 18), y + rr(-7, 7) * (1 + w), d * rr(90, 260), rr(-14, 14), i & 1 ? 24 : 27, rr(.08, .2), 0, over); hero.kick(d * (1 + w * 3), 0); for (const q of T.plants) if ((q.x - S.x) * d > -12 && (q.x - S.x) * d < 90 && Math.abs(q.y - S.y) < 24) q.v += d * 14 * (.4 + w) * (1 - Math.abs(q.x - S.x) / 110); break; }
      case 'setdown': V.laid = 1; dust(x, ground(x, y - 2), .1 + .35 * e.w, 'moss', 8 + 14 * e.w); hero.kick(0, Math.round(2.4 * e.w)); break;
      case 'bash': { const w = e.w; star(x, y - 5, 7 + 8 * w); dust(x, y, .35 + .65 * w, e.ground ? 'moss' : m, 10); spray(m, x, y - 4, 6 + Math.round(8 * w), d, 150); if (e.ground) spray('soil', x, y - 2, 8, d, 130, 10, 1); hero.kick(d * 2, 2.5 + w * 3.5); stop(.045 + .07 * w); rumble(1 + 2.4 * w, .25 + .25 * w); break; }
      case 'slip': case 'bonk': star(x, y, 5); if (m === 'stone') spray(m, x, y, 4, d, 70); break;
      case 'thud': {                                                  // f: how hard it comes down; heavy things shake the whole picture, small ones only tick
        const w = heavy(e.m), f = clamp(e.v * Math.sqrt(e.m / 300) / 900, 0, 1), c = e.on === 'moss' ? 'moss' : e.on === 'soil' ? 'soil' : e.on; if (e.v > 130) dust(x, y, f * .85, CLOUD[c] ? c : 'stone', 4 + 15 * w * (f > .3)); else if (e.v > 60 && w > .4) puff(x + rr(-6, 6), y - 1, rr(-26, 26), -4, 2.2, .3, 'moss');
        if (f > .25) { spray(e.on === 'moss' ? 'soil' : m, x, y - 1, Math.round(3 + 12 * f), 0, 70 + 110 * f, 5 + 10 * w, 1); hero.kick(0, 4.5 * f); } if (f > .45 && w > .5) { rumble(2.8 * f, .3 + .3 * f); stop(.03 * f); } break;
      }
      case 'shock': { const firm = Y.sdf(x, y + 4) < 4; if (e.v > .3 && firm) dust(x, y, .2 + .7 * e.v, 'moss', 12 + 16 * e.v); if (!e.calm) { hero.kick(0, 1 + 3 * e.v); if (e.v > .5) rumble(1 + 2.5 * e.v, .45); } for (let i = 0; i < 6 + 10 * e.v; i++) { const a = rr(-1, 1); if (firm) bit('bit_soil', x + a * (24 + 50 * e.v), y - 2, a * 40, -rr(40, 90 + 90 * e.v), .6); } break; }
      case 'grit': for (let i = 0; i < 9; i++) bit(i % 3 ? 'bit_soil' : 'bit_stone', rr(e.x0, e.x1), y + 2, rr(-8, 8), rr(0, 30), rr(.4, .8)); for (let i = 0; i < 4; i++) puff(rr(e.x0, e.x1), y + 2, 0, rr(14, 34), 1.8, .5, 'stone', { up: -6 }); break;
      case 'plunge': { const f = clamp(e.v * Math.sqrt(Math.max(e.m, 30) / 250) / 620, .04, 1), w = clamp(Math.sqrt(e.m) * .28, 3, 17); splash(x, y, f, w); anim(f > .3 ? 'ripple_m' : 'ripple_s', x, y + 2); if (f > .5) hero.kick(0, 3 * f); break; }
      case 'skip': splash(x, y, .2, 5); anim('ripple_s', x, y + 1); break;
      case 'skim': if (e.move === 'blade') drops(x, y, 4, 120, 40); else splash(x, y, .16 + .07 * e.power, 10); break;
      case 'part': if (e.power) { anim('fall_cut', x, y, over); drops(x, y, 20 + 6 * e.power, 130, 150, 16); } else drops(x, y, 9, 90, 80, 8); break;
      case 'quench': anim('steam_s', x, y, over); for (let i = 0; i < 7; i++) puff(x + rr(-7, 7), y - rr(0, 6), rr(-16, 16), -rr(20, 50), rr(2, 4), rr(.5, .9), 'steam', { up: 30 }); break;
      case 'ignite': light(x, y, 44, .25); for (let i = 0; i < 8; i++) px(x + rr(-6, 6), y, rr(-26, 26), -rr(20, 90), 196 + i % 6, rr(.4, .9), -20, over); break;
      case 'spill': light(x, y, 92, .45); star(x, y, 6); hero.kick(0, 2); stop(.04); for (let i = 0; i < 22; i++) px(x, y, rr(-120, 120), -rr(20, 170), 196 + i % 6, rr(.4, .9), 320, over); for (let i = 0; i < 5; i++) puff(x + rr(-8, 8), y - 4, rr(-20, 20), -rr(20, 50), 4, .7, 'smoke', { up: 26 }); V.glow = Math.max(V.glow, .5); break;
      case 'shatter': anim('crystal_flash', x, y, over); anim('crystal_wave', x, y, over); light(x, y, 110, .4, 'cold'); stop(.05); hero.kick(d * 2, 2); for (let i = 0; i < 16; i++) { const a = rr(0, 6.28), v = rr(50, 210); bit('bit_crystal', x + Math.cos(a) * 6, y + Math.sin(a) * 8, Math.cos(a) * v + d * 40, Math.sin(a) * v - 60, 2); } break;
      case 'ring': light(x, y, 30 + 24 * e.v, .3, 'cold'); for (let i = 0; i < 3; i++) px(x + rr(-9, 9), y + rr(-9, 6), rr(-8, 8), -rr(10, 34), 217 + i, rr(.3, .7), -8, over); break;
      case 'snap': spray('crystal', x, y, 8, 0, 80); star(x, y, 4); for (let i = 0; i < 4; i++) puff(x + rr(-8, 8), y, rr(-16, 16), rr(4, 20), 2, .4, 'stone', { up: -4 }); break;
      case 'needles': for (let i = 0; i < (e.kind ? 3 + e.n * 1.5 : 6 + e.n * 5); i++) bit('bit_needle', x + rr(-13, 13), y + rr(-26, 14), d * rr(0, 90) + rr(-24, 24), rr(-60, 10), 3, 90); break;
      case 'rustle': if (!e.kind) for (let i = 0; i < 5; i++) bit('bit_needle', x + rr(-10, 10), y + rr(-10, 16), rr(-14, 14), 0, 3, 70); break;
      case 'felled': spray('wood', x, y + 14, 16, d, 150); for (let i = 0; i < 6; i++) puff(x + rr(-4, 4), y + 16, rr(-40, 40), -rr(2, 16), 2.6, .4, 'wood'); hero.kick(d * 3, 1); stop(.06); break;
      case 'cut': { const k = e.kind; if (k[0] === 'p') { for (let i = 0; i < 5; i++) bit('bit_stone', x + rr(-7, 7), y, d * rr(10, 110), -rr(40, 130), 2); puff(x, y, d * 20, -6, 2.2, .3, 'moss'); break; } if (k[0] === 's') { for (let i = 0; i < 5; i++) bit('bit_petal', x + rr(-5, 5), y - 3, d * rr(10, 90), -rr(40, 120), 2, 160); for (let i = 0; i < 3; i++) puff(x + rr(-4, 4), y - 4, d * rr(5, 40), -rr(4, 24), 2.4, .4, 'leaf'); break; } for (let i = 0; i < 4; i++) bit(i & 1 ? 'blade_a' : 'blade_b', x + rr(-3, 3), y + rr(-4, 3), d * rr(20, 130), -rr(40, 140), 2, 190); if (k[0] === 'r') bit('reed_top', x, y - 12, d * rr(40, 90), -90, 2, 320); if (/^flower/.test(k)) { bit('flower_head_' + k[7], x, y - 4, d * rr(40, 110), -rr(80, 140), 2, 190); for (let i = 0; i < 3; i++) bit('bit_petal', x, y - 4, d * rr(10, 80), -rr(40, 100), 2, 80); } break; }
      case 'cutrope': spray('rope', x, y, 9, d, 90); star(x, y, 3); if (!e.burnt) hero.kick(d, 0); break;
      case 'plank': spray(m, x, y, 7, d, 90); puff(x, y, d * 30, -10, 2.4, .3, 'wood'); hero.kick(d, 1); break;
      case 'kick': spray(m, x, y, 1, d, 50); break;
      case 'crumble': for (let i = 0; i < 2; i++) puff(x + rr(-3, 3), y, rr(-14, 14), -8, 2.2, .4, e.char ? 'smoke' : m); spray(m, x, y, 3, 0, 40); break;
      case 'charred': for (let i = 0; i < 5; i++) puff(x + rr(-14, 14), y, rr(-8, 8), -rr(14, 30), 3.4, .9, 'smoke', { up: 22 }); break;
      case 'boing': if (e.hero) { for (let i = V.parts.length - 1; i >= 0; i--) if (V.parts[i].n === 'dust' && V.parts[i].t <= 0) V.parts.splice(i, 1);      // soft as it is: no dust of the ground up here
        for (let i = 0; i < 8; i++) { const a = i & 1 ? 1 : -1; puff(x + a * rr(4, 12), y, a * rr(30, 80), -rr(4, 20), 2.4, .35, 'leaf'); px(x + a * rr(2, 14), y, a * rr(10, 60), -rr(60, 150), [229, 231, 24][i % 3], rr(.4, .8), 260); } hero.kick(0, 2); } break;
      case 'knock': star(x, y, 3); break;
      case 'creak': for (let i = 0; i < 4; i++) bit('bit_wood', x + rr(-14, 14), y + 2, 0, 10, .6); break;
      case 'scrape': puff(x, y - 1, rr(-16, 16), -4, 2 + 1.6 * heavy(e.m), .3, 'moss'); break;
      case 'noroom': V.ky = 0; hero.kick(2, 0); break;
      case 'supply': light(x, y - 12, 62, .7, 'cold'); for (let i = 0; i < 16; i++) puff(x + rr(-18, 18), y - rr(0, 14), rr(-18, 18), -rr(2, 16), rr(2.5, 5), rr(.6, 1.2), 'steam', { up: 10 }); for (let i = 0; i < 10; i++) px(x + rr(-16, 16), y - rr(0, 20), rr(-6, 6), -rr(12, 40), 218 + i % 6, rr(.5, 1.1), -6, over); break;      // [one] in the last stand
      case 'platgrow': case 'platback': { const back = e.type === 'platback', w = (e.x1 || x) - (e.x0 || x); light(x, y + 4, 34 + w * .2, back ? .45 : .7, 'cold', back ? .5 : .35); break; }      // soft light, the same for boughs and for things
      case 'flee': if (e.kind === 'bird') for (let i = 0; i < 3; i++) bit('bit_petal', x, y - 4, rr(-20, 20), -rr(10, 40), 2, 60); break;
    }
  }
  /* things that roll, slide, burn or hang by a last thread leave their traces all the time; hum() tells the ear how much of it there is */
  const st = { roll: 0, scrape: 0, fire: 0, rx: 0, sx: 0, fx: 0, float: 0, pull: 0, lastF: -1, rise: 9, white: 0, calm: 99, spot: null, struck: -99, stars: 0, tired: 0, more: 0, sign: 0, aim: -1, aimT: 0, aimX: 0, aimD: 1, landed: 0, told: {}, toldT: 0 }, loud = { roll: 0, rollW: 0, scrape: 0, fire: 0, rp: 0, sp: 0, fp: 0 };
  function tick() {
    clock += DT; st.rise += DT; st.tired = Math.max(0, st.tired - DT * .09); fly.tick();      // tired: in a long row of blows the stops get shorter
    if (st.aim >= 0) { const b = P.b[st.aim]; st.aimT += DT; if (b && b.on && !st.landed) { st.aimX = b.x; if (Math.abs(b.vx) < 70 || b.zz || st.aimT > 1.3) st.landed = .01; } else st.landed = st.landed || .01; if (st.landed) st.landed += DT; if (st.landed > .5 || (S.vx * st.aimD < -30) || S.grab.b >= 0 || S.mode !== 'play') st.aim = -1; } let roll = 0, rw = 0, rx = 0, slide = 0, sx = 0, burn = 0, bx = 0; const mid = V.camx + R.vw / 2, pan = x => clamp((x - mid) / (R.vw / 2), -1, 1) * .7, close = x => clamp(1.3 - Math.abs(x - mid) / R.vw, 0, 1);
    for (const b of P.b) {
      if (!b.on || !see(b.x0, b.x1)) continue; const sp = Math.abs(b.vx), w = heavy(b.m);
      if (b.mode === 1 && !b.zz && b.touch && sp > 24) { if (b.r) { const q = Math.min(1, sp / 160) * (.25 + .75 * w) * close(b.x); if (q > roll) { roll = q; rw = w; rx = b.x; } if (w > .25 && rr(0, 1) < DT * sp * .1 * w) { puff(b.x - Math.sign(b.vx) * b.r * .5, b.y1 - 1, -b.vx * .2, -rr(2, 14), 1.6 + 2.2 * w, .35 + .2 * w, 'moss'); if (rr(0, 1) < .4) bit('bit_soil', b.x, b.y1 - 1, -b.vx * .4 + rr(-20, 20), -rr(20, 70)); } } else if (b.sunk <= 0) { const q = Math.min(1, sp / 140) * (.2 + .8 * w) * close(b.x); if (q > slide) { slide = q; sx = b.x; } if (rr(0, 1) < DT * sp * .12 * (.3 + w)) puff(rr(b.x0, b.x1), b.y1 - 1, rr(-12, 12), -4, 1.6 + 1.6 * w, .3, 'moss'); if (b.mat === 'stone' && sp > 90 && rr(0, 1) < DT * 30) px(b.vx > 0 ? b.x1 : b.x0, b.y1 - 1, -b.vx * .4, -rr(10, 70), 196 + Math.floor(rr(0, 6)), rr(.1, .3), 300, over); } }
      if (b.burn > 0) { const q = close(b.x) * (b.x1 - b.x0 > 25 ? 1 : .6); burn += q; bx += q * b.x; if (rr(0, 1) < DT * 14) px(rr(b.x0, b.x1), b.y0, rr(-10, 10) - b.vx * .1, -rr(25, 70), 196 + Math.floor(rr(0, 6)), rr(.5, 1.1), -14, over); if (rr(0, 1) < DT * 5) puff(rr(b.x0, b.x1), b.y0 - 8, rr(-6, 6), -rr(16, 30), rr(2, 4), rr(.7, 1.2), 'smoke', { up: 20, drag: 1 }); }
      if (b.wetness > 2 && b.sunk <= 0 && rr(0, 1) < DT * 7) fly.blob(rr(b.x0, b.x1), b.y1, 0, 10, 1); if (b.sunk > 0 && b.mode === 1 && sp > 20 && rr(0, 1) < DT * sp * .15) drops(b.vx > 0 ? b.x1 : b.x0, b.y, 1, 50, 20, 2);
      if (b.drop > 0 && rr(0, 1) < DT * 60) bit('bit_stone', rr(b.x0, b.x1), b.y0 + 1, 0, 10, .6); if (b.crack > .7 && b.mode !== 3 && b.mat === 'stone' && rr(0, 1) < DT * 1.5) bit('bit_soil', rr(b.x0, b.x1), b.y1 - 1, 0, 5, .5);
      if (b.hurled > 0 && b.mat === 'stone' && sp > 220 && rr(0, 1) < DT * 26 * w) bit('bit_soil', b.x - b.vx * .02, b.y + rr(-b.hh, b.hh || 6), b.vx * .25, rr(-10, 30), .6); if (b.hurled > 0 && /pulled|trunk/.test(b.kind) && rr(0, 1) < DT * 40) bit('bit_needle', rr(b.x0, b.x1), rr(b.y0, b.y1), b.vx * .2, rr(-10, 20), 3, 70);
    }
    for (const f of T.flames) if (see(f.x, f.x)) { const q = .35 * close(f.x); burn += q; bx += q * f.x; if (rr(0, 1) < DT * 1.6) puff(f.x, f.y - 9, rr(-5, 5), -rr(14, 26), rr(1.6, 3), rr(.6, 1), 'smoke', { up: 18, drag: 1 }); if (rr(0, 1) < DT * 2) px(f.x, f.y - 5, rr(-10, 10), -rr(30, 60), 196 + Math.floor(rr(0, 6)), rr(.4, .9), -14, over); } for (const q of T.plants) if (q.fire > 0 && see(q.x, q.x)) { burn += .2; bx += .2 * q.x; } for (const r of P.ropes) if (r.on && r.fire && see(r.x0, r.x1)) for (let i = 0; i < r.fire.length; i++) if (r.fire[i] > 0) { burn += .15; bx += .15 * r.X[i]; }
    const near = (a, b, k) => a + (b - a) * k; loud.roll = near(loud.roll, roll, roll > loud.roll ? .2 : .06); if (roll) { loud.rollW = rw; loud.rp = pan(rx); } loud.scrape = near(loud.scrape, slide, slide > loud.scrape ? .25 : .08); if (slide) loud.sp = pan(sx); loud.fire = near(loud.fire, Math.min(1, burn * .4), .03); if (burn) loud.fp = pan(bx / burn);
    // his own effort: soil cracks loose while he pulls, and with something huge overhead every step is heard by the ground
    if (S.grab.at === 'pull') { const g = S.grab, u = g.t / g.dur, w = g.w, b = P.b[g.b], x = b ? b.x : S.x; if (rr(0, 1) < DT * (16 + 70 * u)) bit('bit_soil', x + rr(-1, 1) * (8 + 12 * w), S.y - 1, rr(-50, 50), -rr(30, 70 + 80 * u)); if (rr(0, 1) < DT * 24 * u) puff(x + rr(-1, 1) * (8 + 12 * w), S.y - 1, rr(-16, 16), -rr(4, 14), 2, .4, 'soil'); if ((st.pull -= DT) < 0) { st.pull = .05; hero.kick((Math.floor(clock * 20) & 1 ? 1 : -1) * (.6 + 1.2 * w * u), 0); } }
    if (S.grab.at === 'carry' && S.ground && S.grab.w > .5 && Math.abs(S.vx) > 30 && S.frame !== st.lastF && (S.frame === 1 || S.frame === 5)) { dust(S.x, S.y, .12 * S.grab.w, 'moss', 5); hero.kick(0, 1.6 * S.grab.w); emit('tramp', { w: S.grab.w, x: S.x }); } st.lastF = S.frame;
  }

  /* the camera looks after what he has thrown until it has struck: the place it should show, or null */
  const aim = () => st.aim >= 0 ? { x: st.aimX, dir: st.aimD } : null;
  /* what his hand would take, and whether it may be shown */
  const cue = () => { const c = S.grab.cand, b = c >= 0 && S.grab.at === 'free' && S.mode === 'play' && V.started && !V.noHints ? P.b[c] : null; return b && b.on && st.calm > 14 ? b : null; };

  /* ---- bodies ---- */
  const FIRES = ['fire_s', 'fire_m', 'fire_l'];
  function flames(x0, x1, y, seed, big) { const n = big ? 'fire_m' : 'fire_s', gap = big ? 11 : 7, w = Math.max(gap, x1 - x0), k = Math.max(1, Math.round(w / gap)); for (let i = 0; i < k; i++) put(n, x0 + (i + .5) * w / k, y + (i & 1), Math.floor(clock / .07) + i * 3 + seed); }
  /* is this pixel of the picture part of the sprite that was put at x, y? */
  const solid = (n, x, y, i) => { const s = SPR[n], f = s.frames[i % s.frames.length], x0 = Math.round(x) - s.ax, y0 = Math.round(y) - s.ay; return (px, py) => { const u = px - x0, v = py - y0; return u >= 0 && v >= 0 && u < f[2] && v < f[3] && s.sheet.px[(f[1] + v) * s.sheet.w + f[0] + u] !== 255; }; };
  /* a thing that only breathes by a fraction of a pixel must not flicker between two rows */
  const seat = new Map(), steady = b => { let q = seat.get(b.seq); if (!q) { if (seat.size > 400) seat.clear(); seat.set(b.seq, q = [b.x, b.y]); } for (const i of [0, 1]) { const v = i ? b.y : b.x; if (Math.abs(v - q[i]) > .8 || Math.abs(i ? b.vy : b.vx) > 24) q[i] = v; else q[i] = Math.round(q[i]); } return q; };
  function body(b, camx, camy) {
    const line = cue() === b ? (Math.abs(S.vx) > 60 ? 27 : Math.floor(clock / .28) & 1 ? CREAM : 26) : 0, put = line ? (n, x, y, i = 0, o) => { if (!/^(glow|fire|hole|rim)/.test(n)) edge(n, x, y, i, line); draw(n, x, y, i, o); } : draw;
    const k = KINDS[b.kind], jig = b.wob && (b.deep || b.mode === 2) ? Math.round(Math.sin(clock * 70) * Math.min(1, Math.abs(b.wob) * 1.2)) : 0, dip = Math.round(b.dip), [bx, by] = b.mode === 1 ? steady(b) : [b.x, b.y], X = bx - camx + jig, Yy = by - camy + dip, n = nameOf(b), o = { map: mapOf(b, n) }; if (o.map === MAP.flash && st.spot && (b.area > 300 || b.piece || b.kind === 'pine')) o.near = [st.spot[0] - camx, st.spot[1] - camy, 460];      // something big only lights up where it was struck
     if (b.die > 0) o.fade = b.die / .6; const back = (st.rise - Math.abs(b.x - S.x) / 420) * 2.6; if (back < 1) { if (back <= 0) return; o.fade = back; } const foot = b.y1 - camy, t = clock;
    if (b.kind === 'pine') { if (b.char) put('pine_stand_char', X, foot, 0, o); else put(n, X, foot, 4 + Math.round(b.bend), o); if (b.burn > 0) { const h = Math.min(1, b.burn / 2.5); put('fire_climb', X, foot - 6, Math.floor(t / .07)); if (h > .4) put('fire_l', X, foot - 16, Math.floor(t / .07) + 3); if (h > .9) put('fire_m', X + 1, foot - 38, Math.floor(t / .07) + 5); } return; }
    if (b.kind === 'shroom') { const q = b.dip; put(b.char ? 'shroom_char' : 'shroom', X, foot, b.char ? 0 : q > 5 ? 3 : q > 2.5 ? 2 : q > .8 ? 1 : q < -.5 ? 4 : Math.abs(b.bend) > .5 ? (b.bend < 0 ? 5 : 6) : 0, o); if (b.burn > 0) flames(b.x0 - camx, b.x1 - camx, foot - 16, 0, 1); return; }
    if (k.mat === 'crystal' && (b.kind === 'cluster' || b.kind === 'spike')) { const r = b.ring; put('glow_cool_' + (r > .4 ? 'l' : 'm'), X, Yy, 0, { fade: .5 + .5 * r, over: R.isBack }); put(n, X, b.kind === 'spike' ? b.y0 - camy : foot, r > .8 ? 3 : r > .25 ? 1 + (Math.floor(t * 14) & 1) : 0, o); return; }
    if (b.kind === 'boulder') { const y = foot - Math.round((b.strain || 0) * 5), q = solid(n, X, y, 0); if (line) edge(n, X, y, 0, line, 1); bent(n, X, y, 0, o.map === MAP.flash ? null : o.map); return fly.cracks(b, X, Yy, (u, v) => q(u, v) && !under(u, v)); }      // half of it is in the ground
    if (k.fixed && (b.beam >= 0 || b.kind === 'mark' || b.kind === 'beam' || b.kind === 'bpost')) { const y = b.kind === 'beam' ? b.y0 - camy : foot; if (b.burn > 2) o.map = o.map || MAP.char; put(n, X, y, 0, o); if (b.mat === 'stone' || b.crack > .25) fly.cracks(b, X, Yy, solid(n, X, y, 0)); if (b.burn > 0) { if (b.kind === 'beam') flames(b.x0 - camx, b.x1 - camx, y + 4, b.n, 1); else { const high = Math.min(b.hh * 2 - 4, 14 + b.burn * 34); for (let j = high - 12, q = 0; j > 0; j -= 11, q++) put(q ? 'fire_climb' : 'fire_m', X + (q & 1 ? 1 : -1), foot - j, Math.floor(t / .07) + q * 3); put('fire_l', X, foot, Math.floor(t / .07)); } } return; }
    if (b.kind === 'wall') { put(n, X, foot, 0, o); return fly.cracks(b, X, Yy, solid(n, X, foot, 0)); } if (b.kind === 'soft') { const y = b.y0 - camy + Math.max(0, dip); put(n, X, y, 0, o); return fly.cracks(b, X, Yy, solid(n, X, y, 0)); } if (b.kind === 'stump' || b.kind === 'lamppost') { put(n, X, foot, 0, o); if (b.burn > 0) flames(X - 5, X + 5, foot - 5, 0); return; }
    if (b.deep) { const s = b.strain || 0, i = Math.min(4, Math.ceil(s * 4)), g = b.base - camy; put('hole' + b.deep, b.x - camx, g, 0); const y = Yy - [0, 1, 2, 4, 6][i]; put(n, X, y, turnOf(n, b.a), o); fly.cracks(b, X, y, solid(n, X, y, turnOf(n, b.a))); put('rim' + b.deep, b.x - camx, g, i); return; }
    const own = b.mode === 3 && S.grab.at !== 'bash', fit = b.r > 4 && has(n) && (own || ((b.touch || b.zz) && !(b.sunk > 0))) ? clamp(Math.round(b.r - lowOf(n, turnOf(n, b.a))), -2, 4) : 0, grip = own && b.x1 - b.x0 < 16 ? 3 : 0;      // uneven stones lie on the side that is down; small things sit between his hands
    const c = cosD(b.a), s = sinD(b.a), ax = X - (b.ax * c - b.ay * s), ay = Yy + fit + grip - (b.ax * s + b.ay * c);
    if (k.lamp && (k.lamp === 'cool' || b.burning)) put(`glow_${k.lamp}_${b.ring > .3 || k.lamp === 'warm' ? 'l' : 'm'}`, X, Yy, 0, { over: R.isBack });
    if (!has(n)) { const w = (b.r || b.hw) | 0, h = (b.r || b.hh) | 0; R.rect(Math.round(X) - w, Math.round(Yy) - h, w * 2, h * 2, 10); return; }
    const ti = turnOf(n, b.a + (b.mount >= 0 ? b.bend * .13 : 0)); put(n, ax, ay, ti, o); if (b.mat === 'stone' && b.crack > .05 && !o.map) fly.cracks(b, X, Yy, solid(n, ax, ay, ti)); if (b.burn > 0 && !/_burn$/.test(n)) flames(b.x0 - camx, b.x1 - camx, b.y0 - camy + 4, b.n, b.x1 - b.x0 > 20); else if (b.burn > 0) flames(b.x0 - camx + 3, b.x1 - camx - 3, b.y0 - camy + 4, b.n, 1);
  }

  /* ---- ropes ---- */
  function piece(n, x0, y0, x1, y1, o) { if (y1 < y0 || (y1 === y0 && x1 < x0)) { let q = x0; x0 = x1; x1 = q; q = y0; y0 = y1; y1 = q; } const a = Math.atan2(y1 - y0, x1 - x0), N = SPR[n].half || 16; put(n, x0, y0, Math.min(N - 1, Math.round(a / (PI / N))) % N, o); }
  function rope(r, camx, camy) {
    const X = i => r.X[i] - camx, Yy = i => r.Y[i] - camy, n = r.X.length - 1, base = r.kind === 'vine' ? 'vine_' + 'abc'[(r.v || 0) % 3] : 'rope', whole = r.kind === 'bridge' && !r.cut && r.A.t && r.B.t;
    if (whole) { const hand = i => [X(i), Yy(i) - 25 + 6 * (1 - Math.abs(2 * i / n - 1)) - (r.Y[i] - r.A.y) * .55]; let q = hand(0); for (let i = 1; i <= n; i++) { const p = hand(i); line(q[0], q[1] + 1, p[0], p[1] + 1, 212, 211); line(q[0], q[1], p[0], p[1], 227, 214); if (i % 2 === 0 && i < n) line(p[0], p[1] + 2, X(i), Yy(i) - 2, 214, 213); q = p; } }
    for (let i = 0; i < n; i++) { const c = r.char[i], f = r.fire[i] > 0; if (r.planks && r.planks[i].on && Math.abs(X(i + 1) - X(i)) > 5) continue; piece(r.kind === 'chain' ? (i & 1 ? 'chain_b' : 'chain_a') : base.slice(0, 4) === 'vine' ? (c || f ? 'vine_char' : base) : f ? 'rope_burn' : c ? 'rope_char' : 'rope', X(i), Yy(i), X(i + 1), Yy(i + 1)); }
    if (r.planks) for (let i = 0; i < n; i++) if (r.planks[i].on) { if (Math.abs(X(i + 1) - X(i)) > 5) { board(X(i), Yy(i), X(i + 1), Yy(i + 1), r.planks[i], r.char[i]); continue; } const p = 'bplank_' + 'abc'[r.planks[i].v], N = p + (r.char[i] ? '_char' : ''), a = Math.atan2(Yy(i + 1) - Yy(i), X(i + 1) - X(i)); put(N, (X(i) + X(i + 1)) / 2, (Yy(i) + Yy(i + 1)) / 2, turnOf(N, a)); }
    for (let i = 0; i < n; i++) if (r.fire[i] > 0) put(r.planks ? 'fire_s' : 'fire_climb', (X(i) + X(i + 1)) / 2, (Yy(i) + Yy(i + 1)) / 2 + 3, Math.floor(clock / .07) + i * 3);
    if (r.kind === 'rope') { if (r.A.t === 1) put('rope_knot', X(0), Yy(0)); if (!r.B.t && !r.planks) put('rope_end', X(n), Yy(n), turnOf('rope_end', Math.atan2(Yy(n) - Yy(n - 1), X(n) - X(n - 1)))); } if (r.kind === 'vine' && !r.B.t) put('vine_tip', X(n), Yy(n), 0);
  }
  /* one board of a bridge, seen a little from above: lit edge, top, front, and a gap to the next. It follows the slope of the rope in whole pixels */
  const WOOD = [[227, 214, 213, 212, 211], [214, 213, 213, 212, 211], [227, 213, 212, 212, 211]];
  function board(x0, y0, x1, y1, p, char) {
    if (x1 < x0) { let q = x0; x0 = x1; x1 = q; q = y0; y0 = y1; y1 = q; } const a = Math.round(x0), e = Math.round(x1) - 1, mid = Math.round((y0 + y1) / 2), k = (y1 - y0) / Math.max(1, x1 - x0), C = WOOD[p.v]; for (let x = a; x < e; x++) { const y = Math.round(mid + k * (x - (a + e) / 2) * .9) - 2, end = x === a || x === e - 1, nail = x === a + 2 || x === e - 3; for (let j = 0; j < 5; j++) { if (end && (j === 0 || j === 4)) continue; let c = C[j]; if (nail && j === 1) c = 211; else if (end) c = C[Math.min(4, j + 1)]; else if (p.v === 1 && j === 0 && x - a > 3) c = 18; dot(x, y + j, p.hp < 3 && x === a + 5 && j > 0 ? 20 : char ? MAP.char[c] : c); } }
  }
  function line(x0, y0, x1, y1, c, d) { const n = Math.max(1, Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)))); for (let i = 0; i <= n; i++) dot(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, i % 3 ? c : d); }

  /* ---- what grows back (regrow.js): it thickens out of single dots like the boughs, floors from the middle to both ends, what stands on the ground from the ground up. The old ropes fade meanwhile ---- */
  const gaps = h => { const r = P.ropes.find(r => r.on && r.of === h.i && r.planks && !r.cut && r.A.t && r.B.t), q = h.rope[0], out = []; q.planks.forEach((p, i) => { if (p.on && !(r && r.planks[i].on)) out.push([q.X[i], q.X[i + 1], (r || q).Y[i] - 2, (r || q).Y[i + 1] - 2]); }); return out; };
  function growing(camx, camy) {
    const G = sim.regrow; if (!G || G.off) return; G.homes.forEach((h, k) => {
      const g = G.state.t[k], [x0, y0, x1, y1] = h.box; if (g > REGROW.GROW && h.what !== 'bpost' && see(x0, x1)) promise(R, h.what === 'bridge' ? gaps(h) : h.body.filter(b => !/post|^frame/.test(b.kind)).map(b => [b.x0, b.x1, b.y0, b.y0]), camx, camy, clock, g);
      if (!(g > 0 && g <= REGROW.GROW) || G.state.part[k] || !see(x0, x1)) return; const u = 1 - g / REGROW.GROW, up = h.what === 'frame' || h.what === 'platform' || h.what === 'bpost' || h.what === 'shroom', mid = (x0 + x1) / 2 - camx, w = x1 - x0, foot = y1 - camy, tall = y1 - y0 + 1, dots = (x, y) => B8[((y + camy) & 7) * 8 + ((x + camx) & 7)];
      const old = P.ropes.filter(r => r.on && r.of === h.i), now = old.find(r => r.planks && !r.cut && r.A.t && r.B.t); veil = (x, y) => dots(x, y) < 1 - u * 1.2; if (!now) for (const r of old) rope(r, camx, camy);
      const held = h.what !== 'bridge' && g <= REGROW.HOLD + .01 && G.waits(h) ? .46 + .16 * Math.sin(clock * 5) : 0;      // he stands in it: it stays half there, and breathes
      veil = held ? (x, y) => dots(x, y) < held : up ? (x, y) => dots(x, y) < u * 1.9 - (foot - y) / tall * .9 : (x, y) => dots(x, y) < u * 1.9 - Math.abs(x - mid) / w * 1.8;
      if (now) h.rope[0].planks.forEach((p, i) => { const x = now.X[i], e = now.X[i + 1]; if (p.on && !now.planks[i].on && Math.abs(e - x) > 5) board(x - camx, now.Y[i] - camy, e - camx, now.Y[i + 1] - camy, { v: p.v, hp: 3 }, 0); }); else { for (const r of h.rope) rope(r, camx, camy); for (const b of h.body) if (b.kind !== 'beam') body(b, camx, camy); for (const b of h.body) if (b.kind === 'beam') body(b, camx, camy); }
      veil = null;
    });
  }

  /* ---- water ---- */
  const artOf = f => (LV.falls || [])[P.falls.indexOf(f)] || {};
  function pools(camx, camy, front) {
    const fb = R.fb, vw = R.vw, vh = R.vh, tile = SPR.pool_tile, rim = SPR.pool_top; if (!tile) return; const Q = tile.sheet.px, sw = tile.sheet.w, [tx, ty] = tile.frames[0], [rx, ry, , rh] = rim.frames[0];
    for (const p of P.pools) { if (!see(p.x0, p.x1)) continue; for (let x = Math.max(0, p.x0 - camx); x < Math.min(vw, p.x1 - camx); x++) { const wx = x + camx, col = ((wx % 96) + 96) % 96, s = Math.round(Y.surf(p, wx)) - camy, bed = Math.min(vh, LV.h - camy), M = ((LV.pools || LV.water)[P.pools.indexOf(p)] || {}).through ? fx.layers().world.mask : null; if (!M && LV.top && LV.top[wx] < p.y + 2) continue;      // seen from the front: the bed is not cut open, only an island stands in it
      for (let y = Math.max(0, s - 1); y < bed; y++) { const wy = y + camy; if (M && M[wy * LV.w + wx]) continue; const d = y - s + 1; let v; if (d < rh) { v = Q[(ry + d) * sw + rx + col]; if (v === 255) { if (d < 2) continue; v = Q[(ty + (wy & 63)) * sw + tx + col]; } if (front && d > 2 && B8[(wy & 7) * 8 + (wx & 7)] > .6) continue; } else { if (front && B8[(wy & 7) * 8 + (wx & 7)] > .52) continue; v = Q[(ty + (wy & 63)) * sw + tx + col]; } fb[y * vw + x] = v; } } }
  }
  /* [one] where the first fall meets the pool of the title picture: a round bed of foam, laid over the line of the water. It is thinner where the fall is parted */
  function foam(camx, camy) {
    for (const f of P.falls) { if (!see(f.x0, f.x1, 60)) continue; const p = Y.poolAt((f.x0 + f.x1) / 2); if (!p || !(LV.pools[P.pools.indexOf(p)] || {}).through) continue;
      const open = f.cy.filter((c, i) => c >= f.y1 - 1 || f.ct[i] < f.y1).length / f.cy.length, mid = (f.x0 + f.x1) / 2, y0 = f.y1 + 2, M = fx.layers().world.mask; if (open < .2) continue;
      for (let b = -9; b < 10; b++) for (let a = -37; a < 38; a++) { const x = Math.round(mid + a - camx), wy = y0 + b, y = wy - camy; if (x < 0 || x >= R.vw || y < 0 || y >= R.vh || (b > 0 && M && M[wy * LV.w + Math.round(mid + a)])) continue;
        const k = (1.12 - (a / 35) ** 2 - (b / (b < 0 ? 7 : 8)) ** 2 + .1 * Math.sin(a * .9 + clock * 7) + .1 * Math.sin(a * .37 - clock * 5 + b)) * (.55 + .45 * open); if (k * 1.5 <= B8[(wy & 7) * 8 + (x + camx & 7)]) continue;
        const h = Math.sin(Math.floor(a / 2) * 12.9 + b * 47.3) * 437.5, r = h - Math.floor(h); R.fb[y * R.vw + x] = k > .62 && r > .9 ? 24 : 88 + Math.floor(r * 4 + (a + 40) / 9 + (b + 9) / 3) % 12; } }
  }
  function cascades(camx, camy, front) {
    const fb = R.fb, vw = R.vw, vh = R.vh, tile = SPR.fall_tile; if (!tile) return; const Q = tile.sheet.px, sw = tile.sheet.w, [tx, ty] = tile.frames[0];
    for (const f of P.falls) { if (!see(f.x0, f.x1, 60)) continue; const p = Y.poolAt((f.x0 + f.x1) / 2), own = artOf(f), A = own.art && SPR[own.art], AF = A && A.frames[0], AQ = A && A.sheet.px, AW = A && A.sheet.w, M = A ? fx.layers().world.mask : null;
      if (front) { for (const q of [...P.b.filter(b => b.on && b.x1 > f.x0 + 3 && b.x0 < f.x1 - 3 && b.y0 > f.y0 && b.y0 < f.y1 - 4 && b.x1 - b.x0 > 9), ...(S.x > f.x0 + 9 && S.x < f.x1 - 9 && S.y > f.y0 + 10 && !(S.grab.b >= 0) && f.cy[clamp((S.x - f.x0) / 2 | 0, 0, f.cy.length - 1)] > S.y - 46 ? [{ x0: S.x - 7, x1: S.x + 7, y0: S.y - 34 }] : [])]) { const w = Math.min(q.x1, f.x1) - Math.max(q.x0, f.x0), n = w > 41 ? 48 : w > 27 ? 34 : w > 16 ? 20 : 12; put('fall_over_' + n, (Math.max(q.x0, f.x0) + Math.min(q.x1, f.x1)) / 2 - camx, q.y0 - camy, Math.floor(clock / .09), { cut: Math.round((p ? Y.surf(p, (q.x0 + q.x1) / 2) : f.y1) - camy) + 2 }); } continue; }
      for (let i = 0; i < f.cy.length; i++) for (let k = 0; k < 2; k++) { const wx = f.x0 + i * 2 + k, x = wx - camx; if (wx >= f.x1 || x < 0 || x >= vw) continue; const torn = f.cy[i] < f.y1 - 1, j = (wx * 37 % 13) * .8 + 3 * Math.sin(wx * .5 + clock * 13), a = f.cy[i] - j, b = f.ct[i] + j * .7;      // torn water: a ragged edge with white tips
        for (let y = Math.max(0, f.y0 - camy); y < Math.min(vh, f.y1 - camy + 2); y++) { const wy = y + camy; if (M && M[wy * LV.w + wx]) continue; if (torn) { if (wy > a && wy < b) continue; if ((wy > a - 3 && wy <= a) || (wy < b + 2 && wy >= b)) { fb[y * vw + x] = wy & 1 ? 24 : 89; continue; } if (wy > a - 8 && B8[(wy & 7) * 8 + (wx & 7)] > .6) continue; } let v; if (A) { const i = wx - f.x0 + A.ax, j = wy - f.y0 + A.ay; v = i >= 0 && i < AF[2] && j >= 0 && j < AF[3] ? AQ[(AF[1] + j) * AW + AF[0] + i] : 255; } else v = Q[(ty + (wy & 127)) * sw + tx + (wx - f.x0) % 48]; if (v !== 255) fb[y * vw + x] = own.dim ? DIMW[v] : v; } }
      if (!A) for (const [n, x, i] of [['fall_edge_l', f.x0, 0], ['fall_edge_r', f.x1, f.cy.length - 1]]) put(n, x - camx, f.y0 - camy, 0, { cut: Math.round(f.cy[i]) - camy }); const open = f.cy.filter((c, i) => c >= f.y1 - 1 || f.ct[i] < f.y1).length / f.cy.length; if (open > .3 && own.foot !== '') put(own.foot || 'fall_foot', (f.x0 + f.x1) / 2 - camx, (p ? Y.surf(p, (f.x0 + f.x1) / 2) : f.y1) - camy, Math.floor(clock / .11)); }
  }

  /* light of flames, lamps and crystals: a table of colours per pixel, in ordered dither, fading with the distance. It falls on rock, hero and things
     alike, so it is laid on when they are all painted: near the flame the warm colours of lantern light, farther out each colour one step brighter; the open air behind takes only a little of it. warm: how near he is to a flame (his own colours) */
  const COLD = Uint16Array.from({ length: 512 }, (_, i) => i < 256 ? MAP.cold[i] : i), HOT = R.HOT, LIT = R.LIT, lights = [], AIR = .42; let clean = null, warm = 0;
  function gather() {
    lights.length = 0; for (const b of P.b) { if (!b.on || !see(b.x0, b.x1)) continue; const k = KINDS[b.kind]; if (b.burn > 0) lights.push([b.x, b.y - 6, b.x1 - b.x0 > 25 ? 62 : 42, 'hot', 1]); else if (k.lamp === 'warm' && b.burning) lights.push([b.x, b.y, 52, 'hot', .9]); else if (k.mat === 'crystal' && !b.piece && (b.ring > .1 || b.kind === 'glow')) lights.push([b.x, b.y, 34 + 30 * b.ring, 'cold', .5 + .5 * b.ring]); }
    let last = -99; for (const f of T.flames) if (see(f.x, f.x) && Math.abs(f.x - last) > 15) { last = f.x; lights.push([f.x, f.y - 5, 38, 'hot', .9]); } last = -99; for (const q of T.plants) if (q.fire > 0 && see(q.x, q.x) && Math.abs(q.x - last) > 18) { last = q.x; lights.push([q.x, q.y - 6, 34, 'hot', .9]); }
    for (const r of P.ropes) if (r.on && r.fire && see(r.x0, r.x1)) { last = -99; for (let i = 0; i < r.fire.length; i++) if (r.fire[i] > 0 && Math.abs(r.X[i] - last) + Math.abs(r.Y[i]) > 20) { last = r.X[i]; lights.push([r.X[i], r.Y[i], 32, 'hot', .8]); } }
    for (const q of fly.bursts) if (q.k === 'light') { const u = 1 - q.t / q.life; lights.unshift([q.x, q.y, q.r * (.6 + .4 * u), q.hue, q.a * u]); }
    // flames side by side are one light: a whole heap on fire costs no more than a few
    for (let i = 0; i < lights.length; i++) { const a = lights[i]; for (let j = lights.length - 1; j > i; j--) { const b = lights[j]; if (b[3] === a[3] && Math.abs(a[0] - b[0]) < a[2] * .55 && Math.abs(a[1] - b[1]) < a[2] * .55) { a[2] = Math.max(a[2], b[2]); a[4] = Math.max(a[4], b[4]); lights.splice(j, 1); } } }
    warm = 0; for (const l of lights) if (l[3] === 'hot') warm = Math.max(warm, l[4] * (1 - Math.hypot(l[0] - S.x, l[1] - S.y + 16) / (l[2] * 1.3)));
  }
  /* [one] the same lights for the dark of a cave, and the faint glow of crystals at rest */
  function lamps() { const out = lights.map(([x, y, r, hue, a]) => [x, y, r * (hue === 'hot' ? 1.75 : 1.5), a]); for (const b of P.b) if (b.on && KINDS[b.kind].mat === 'crystal' && !b.piece && see(b.x0, b.x1)) out.push([b.x, b.y, b.kind === 'glow' ? 74 : 40, b.kind === 'glow' ? .95 : .55 + .4 * b.ring]); return out; }
  function keep() { const n = R.vw * R.vh; if (!clean || clean.length !== n) clean = new Uint16Array(n); clean.set(R.fb.subarray(0, n)); gather(); }
  function shine(camx, camy) {
    const fb = R.fb, vw = R.vw, vh = R.vh, L = fx.layers().world, big = lights.length > 6 ? .8 : 1; for (const [lx, ly, r0, name, a] of lights.slice(0, 9)) {
      const M = name === 'cold' ? COLD : null, r = r0 * big + 1.5 * Math.sin(clock * 11 + lx), X = lx - camx, Yy = ly - camy; for (let y = Math.max(0, Math.ceil(Yy - r)); y < Math.min(vh, Yy + r); y++) { const half = Math.sqrt(Math.max(0, r * r - (y - Yy) ** 2)), wr = (y + camy) * L.w + camx; for (let x = Math.max(0, Math.ceil(X - half)); x < Math.min(vw, X + half); x++) {
        const q = y * vw + x, v = fb[q]; if (v > 255) continue; let k = (1 - Math.sqrt((x - X) ** 2 + (y - Yy) ** 2) / r) * a * (M ? 1.3 : 1.7); if (v === clean[q] && L.px[wr + x] === 255) k *= AIR; const d = B8[((y + camy) & 7) * 8 + ((x + camx) & 7)]; if (M) { if (Math.min(k, .74) > d) fb[q] = M[v]; } else if (k > d + .5) fb[q] = HOT[v]; else if (k > d) fb[q] = LIT[v]; } } }
  }

  /* ---- the three places of the picture: behind the hero, in his hands, before him ---- */
  const fading = r => { const G = sim.regrow, k = G && !G.off ? G.of.get(r.of) : undefined; return k !== undefined && G.state.t[k] > 0 && G.state.t[k] <= REGROW.GROW && !G.state.part[k] && (!r.planks || r.cut || !r.A.t || !r.B.t); };      // growing draws it
  const fixedFirst = b => KINDS[b.kind].back || b.kind === 'mark' ? -1 : b.mode === 2 ? 0 : 1;
  function behind(camx, camy) {
    keep(); const t = clock; for (const q of T.trees) if (!q.gone && see(q.x, q.x)) { const back = (st.rise - Math.abs(q.x - S.x) / 420) * 2.6; if (back <= 0) continue; bent(q.n, q.x - camx, q.y - camy + Math.max(0, Math.round((1 - back) * 12)), q.b * (.5 + q.h / 60), q.char || q.fire > 2.5 ? MAP.char : null); if (q.fire > 0) { const h = q.h * Math.min(1, q.fire / 2.2), X = q.x - camx, y = q.y - camy; for (let j = h - 8, i = 0; j > 4; j -= 10, i++) put(i ? 'fire_climb' : 'fire_m', X + (i & 1 ? 2 : -2), y - j, Math.floor(t / .07) + i * 3); put('fire_l', X, y, Math.floor(t / .07)); } }
    pools(camx, camy, 0); cascades(camx, camy, 0);
    for (const q of T.holes) if (see(q.x, q.x)) put(q.sp, q.x - camx, q.y - camy, q.k); for (const d of T.dents) if (see(d.x, d.x)) put('dent', d.x - camx, d.y - camy, d.l); for (const q of T.scars) if (see(q.x, q.x)) for (let i = -2 - 2 * q.p; i <= 3 + 2 * q.p; i++) { const X = q.x - camx + Math.round(i * .5) * q.d + q.d * 2, y = q.y - camy + i; R.dot(X, y, 20); if (i & 1) R.dot(X + q.d, y, 11); }
    for (const b of P.b) if (b.on && (b.beam >= 0 || b.kind === 'beam' || b.kind === 'bpost') && b.mode === 2 && see(b.x0, b.x1)) body(b, camx, camy);
    for (const r of P.ropes) if (r.on && r.x0 !== undefined && see(r.x0, r.x1) && !(r.of >= 0 && fading(r))) rope(r, camx, camy); growing(camx, camy);
    fly.drawClouds(camx, camy, 0);                                  // dust rises behind the pieces, so that one sees what breaks
    const list = P.b.filter(b => b.on && b.mode !== 3 && !(b.mode === 2 && (b.beam >= 0 || b.kind === 'beam' || b.kind === 'bpost')) && see(b.x0, b.x1)).sort((a, b) => fixedFirst(a) - fixedFirst(b) || a.seq - b.seq); for (const b of list) if (b.hurled > 0 || b.vy > 300) fly.streaks(b, camx, camy); for (const b of list) body(b, camx, camy); const own = inHandsNow(); if (own && low()) body(own, camx, camy);
    for (const q of T.plants) { if (!see(q.x, q.x)) continue; const x = q.x - camx, y = q.y - camy + 1; if (q.cut) put(q.k + '_cut', x, y); else if (q.char) { if (has(q.k + '_char')) put(q.k + '_char', x, y); else put(q.k, x, y, 0, { map: MAP.char }); } else put(q.k, x, y, 4 + Math.round(q.b)); if (q.fire > 0) put(q.h > 14 ? 'fire_m' : 'fire_s', x, y, Math.floor(t / .07) + q.x); }
    for (const f of T.flames) if (see(f.x, f.x)) { if (f.on) put('fire_ground', f.x - camx, f.y - camy + 1, Math.floor(t / .07) + Math.round(f.life * 9), f.t > f.life - .6 ? { fade: (f.life - f.t) / .6 } : null); else put('ember', f.x - camx, f.y - camy, Math.floor(t / .05)); }
    T.critters.forEach((c, i) => { if (!see(c.x, c.x, 10) || c.st === 3) return; const l = c.f < 0 ? '_l' : '', x = c.x - camx, y = c.y - camy; if (c.k === 'moth') put('moth', x, y, Math.floor(t / .09) + i); else if (c.k === 'frog') put((c.st === 1 ? 'frog_jump' : 'frog_sit') + l, x, y, Math.floor(t / .38) + i); else put((c.st === 1 ? 'bird_fly' : 'bird_sit') + l, x, y, c.st === 1 ? Math.floor(t / .06) : Math.floor(t / .45) + i * 2); });
  }
  /* ---- the first times: small pictures over his head show what the grab button does. Each goes away for good once it has been done ---- */
  const SIGN = {
    lift: ['....#####....', '...#######...', '...#######...', '....#####....', '.............', '......#......', '.....###.....', '....#####....', '......#......', '......#......', '.............', 'oooo.....oooo'],
    hurl: ['......####..........', 'ooo..######.....#...', '.....######.....##..', 'oooo.######.#######.', '.....######.#######.', 'ooo..######.....##..', '......####......#...'],
    lay: ['......#......', '......#......', '....#####....', '.....###.....', '......#......', '.............', '.###########.', '.###########.', '..##.....##..', '..##.....##..', 'ooooooooooooo'],
    hand: ['.#.#.#.', '.#.#.#.', '######.', '.#####.', '..###..'], key: ['.#.....', '.#.....', '.#.....', '.#.....', '.####..']
  }, sign = (n, x, y) => SIGN[n].forEach((r, j) => [...r].forEach((c, i) => { if (c !== '.') R.dot(x + i, y + j, c === '#' ? CREAM : 11); }));
  /* the button, pressed for a moment (hold 0) or for long (hold 1: a line under it fills) */
  function button(x, y, hold) { const u = (V.t % 1.3) / 1.3, on = hold ? u < .72 : u < .16 || (u > .5 && u < .62), d = on ? 1 : 0, c = on ? 10 : 8; for (let j = 0; j < 11; j++) for (let i = 0; i < 11; i++) { const q = Math.abs(i - 5) + Math.abs(j - 5); if (q > 8) continue; R.dot(x + i, y + j + d, q > 7 || i % 10 === 0 || j % 10 === 0 ? 11 : c); } sign(V.touch ? 'hand' : 'key', x + 2, y + 3 + d); if (hold) for (let i = 0; i < 11; i++) R.dot(x + i, y + 13, on && i < u / .6 * 11 ? WHITE : 9); }
  function panel(x, y, w, h) { R.rect(x + 1, y, w - 2, h, INK); R.rect(x, y + 1, w, h - 2, INK); R.rect(x + 2, y + 1, w - 4, 1, 9); R.rect(x + 2, y + h - 2, w - 4, 1, 9); R.rect(x + 1, y + 2, 1, h - 4, 9); R.rect(x + w - 2, y + 2, 1, h - 4, 9); }
  /* [one] in a real level the signs do not follow him for ever: each has its time in all (seconds on the screen), and they stay away in a fight */
  const TOLD = { lift: 9, hurl: 7, lay: 6 };
  function hints() {
    const dt = clamp(V.t - (st.toldT || 0), 0, .05), spare = n => !LV.one || (st.told[n] = st.told[n] || 0) < TOLD[n]; st.toldT = V.t; if (LV.one && S.grab.at === 'free' && sim.monsters.all.some(t => !/asleep|broken|gone/.test(t.state.mode) && Math.abs(t.state.x - S.x) < 130)) return;/*[two]*/ if (sim.people && sim.people.busy && sim.people.busy(S.x, 130)) return;/*[/two]*/
    if (S.mode !== 'play' || !V.started || V.noHints || V.paused || V.zoneT < 3.2) return; const g = S.grab, own = inHandsNow(), list = []; if (g.at === 'free' && g.cand >= 0 && !V.grabbed && V.moved && spare('lift')) list.push(['lift', 0]); else if (g.at === 'carry' && own && g.t > .25) { if (!V.thrown && spare('hurl')) list.push(['hurl', 0]); if (!V.laid && spare('lay')) list.push(['lay', 1]); } if (LV.one) for (const [n] of list) st.told[n] += dt; st.sign = list.length ? Math.min(1, st.sign + .12) : 0; if (!list.length) return;
    const wide = list.map(([n]) => 11 + 5 + SIGN[n][0].length), w = wide.reduce((a, b) => a + b, 0) + 12 + (list.length - 1) * 9, h = 21, top = Math.min(S.y - 34, own ? own.y0 : 1e9) - V.camy, x = clamp(Math.round(S.x - V.camx - w / 2), V.safe.l + 2, R.vw - V.safe.r - w - 2), y = clamp(Math.round(top - h - 13 + 5 * (1 - st.sign)), V.safe.t + 20, R.vh - h); panel(x, y, w, h); let q = x + 6; list.forEach(([n, hold], i) => { button(q, y + 3, hold); sign(n, q + 16, y + 10 - (SIGN[n].length >> 1)); q += wide[i] + 9; if (i < list.length - 1) R.rect(q - 5, y + 4, 1, h - 8, 9); });
  }
  /* in front of him while he carries; behind him while it strikes the ground or is put down, so that he is never hidden by it */
  const low = () => S.grab.at === 'set' || (S.grab.at === 'bash' && S.grab.t > HANDS.BASH), inHandsNow = () => { const b = S.grab.b >= 0 ? P.b[S.grab.b] : null; return b && b.on && b.mode === 3 ? b : null; };
  function inHands(camx, camy) { const b = inHandsNow(); if (b && !low()) body(b, camx, camy); }
  function before(camx, camy) {
    shine(camx, camy); cascades(camx, camy, 1); pools(camx, camy, 1); if (LV.one) foam(camx, camy); fly.drawWater(camx, camy); fly.drawBits(camx, camy, put, S.mode === 'play' ? S : null); fly.drawClouds(camx, camy, 1);
    st.calm = S.act ? 0 : st.calm + 1;
  }
  function reset() { fly.reset(); blink.clear(); Object.assign(loud, { roll: 0, scrape: 0, fire: 0 }); }
  const rebuild = () => { reset(); st.rise = 0; };                   // after RESET everything grows back, from him outwards
  return { lamps, onEvent, tick, behind, inHands, before, hints, reset, rebuild, hum: () => loud, aim, cue, warm: () => warm, fly };
}
if (typeof module !== 'undefined') module.exports = { makeThingsView, paintWorld, addThings };
