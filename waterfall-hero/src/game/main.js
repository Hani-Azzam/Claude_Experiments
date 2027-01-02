/* Page side: unpacking the art, window shapes, thumbs and keys, the clock, and the hooks used by the tests. */
(function () {
  const $ = id => document.getElementById(id), stage = $('stage'), cv = $('game'), ui = $('ui'), cx = cv.getContext('2d', { alpha: false }), ux = ui.getContext('2d');

  // ---- unpacking: a small inflate, so nothing depends on image decoding or colour profiles --------------------
  function inflate(s, size) {
    const b = atob(s), n = b.length, src = new Uint8Array(n); for (let i = 0; i < n; i++) src[i] = b.charCodeAt(i);
    const out = new Uint8Array(size); let p = 0, o = 0, hold = 0, cnt = 0;
    const bits = k => { while (cnt < k) { hold |= src[p++] << cnt; cnt += 8; } const v = hold & ((1 << k) - 1); hold >>>= k; cnt -= k; return v; };
    const tree = L => { const count = new Uint16Array(16), offs = new Uint16Array(16), sym = new Uint16Array(L.length); for (const l of L) count[l]++; count[0] = 0; for (let i = 1; i < 16; i++) offs[i] = offs[i - 1] + count[i - 1]; L.forEach((l, i) => { if (l) sym[offs[l]++] = i; }); return { count, sym }; };
    const read = T => { let code = 0, first = 0, index = 0; for (let l = 1; l < 16; l++) { code |= bits(1); const c = T.count[l]; if (code - c < first) return T.sym[index + code - first]; index += c; first = (first + c) << 1; code <<= 1; } throw Error('art'); };
    const LB = [3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258], LX = [0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0], DB = [1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577], DX = [0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
    for (let last = 0; !last;) {
      last = bits(1); const type = bits(2);
      if (type === 0) { hold = cnt = 0; const len = src[p] | src[p + 1] << 8; p += 4; out.set(src.subarray(p, p + len), o); p += len; o += len; continue; }
      let A, D;
      if (type === 1) { const l = []; for (let i = 0; i < 288; i++) l.push(i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8); A = tree(l); D = tree(new Array(30).fill(5)); }
      else { const hl = bits(5) + 257, hd = bits(5) + 1, hc = bits(4) + 4, c = new Array(19).fill(0); for (let i = 0; i < hc; i++) c[[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15][i]] = bits(3); const C = tree(c), l = []; while (l.length < hl + hd) { const s2 = read(C); if (s2 < 16) l.push(s2); else { const v = s2 === 16 ? l[l.length - 1] : 0; let r = s2 === 16 ? 3 + bits(2) : s2 === 17 ? 3 + bits(3) : 11 + bits(7); while (r--) l.push(v); } } A = tree(l.slice(0, hl)); D = tree(l.slice(hl)); }
      for (;;) { const s2 = read(A); if (s2 < 256) out[o++] = s2; else if (s2 === 256) break; else { const len = LB[s2 - 257] + bits(LX[s2 - 257]), d = read(D), dist = DB[d] + bits(DX[d]); for (let i = 0; i < len; i++, o++) out[o] = out[o - dist]; } }
    }
    return out;
  }
  const pic = k => { const [w, h, up, z] = PACK[k], px = inflate(z, w * h); if (up) for (let i = w; i < px.length; i++) px[i] ^= px[i - w]; return { w, h, px }; };
  const A = { layers: {}, sprites: pic('sprites') }; A.hero = addHero(SPRITES, pic('hero'), HERO); for (const k of ['sky', 'far', 'hills', 'mid', 'world', 'front', 'fg', 'bank']) if (PACK[k]) A.layers[k] = pic(k); if (BREAKS) A.layers.breaks = readBreaks(pic('breaks'), BREAKS);
  if (typeof MONSTER_TEST !== 'undefined') MONSTER_TEST.setup(LEVEL);      // [monsters] the test page: his start and his lantern
  const ONE = typeof makeLevelOne !== 'undefined', ARTS = typeof THINGS === 'undefined' ? null : /*[two]*/typeof TWOART !== 'undefined' ? Object.assign({}, THINGS.sprites, ...Object.values(TWOART.sheets).map(q => q.sprites)) : /*[/two]*/ONE ? Object.assign({}, THINGS.sprites, LEVELART.sprites) : THINGS.sprites;      // [one] level one: things and monsters together, with scenery of its own
  /*[two]*/const MAKE2 = typeof makeLevelTwo !== 'undefined' ? makeLevelTwo : typeof makePeopleTest !== 'undefined' ? makePeopleTest : null, TWO = !!MAKE2, PEOPLE = typeof makePeopleTest !== 'undefined', OPT = platform.options;      // level two, or the test page for its people/*[/two]*/
  const PLAY = /*[two]*/TWO ? MAKE2(LEVEL, ARTS) : /*[/two]*/ONE ? makeLevelOne(LEVEL, ARTS) : typeof makeProving !== 'undefined' ? makeProving(LEVEL, ARTS) : null; if (PLAY) { A.things = addThings(SPRITES, pic('things'), THINGS); if (ONE) addThings(SPRITES, pic('level1'), LEVELART); Object.assign(A.layers, paintWorld(PLAY.LV, SPRITES, A.layers.fg)); /*[two]*/if (TWO) loadTwo(A, SPRITES, pic, PLAY.LV); /*[/two]*/}      // [world] the Proving Ground is built from pieces
  const LVL = PLAY ? PLAY.LV : LEVEL, sim = makeSim(LVL, PLAY ? PLAY.GRID : pic('collision').px, ARTS), S = sim.S, R = makeRenderer(A, LVL, PALETTE, SPRITES), pend = [], GRABS = sim.world ? 32 : 0;
  if (typeof MONSTER_TEST !== 'undefined') { A.monsters = PACK.monsters ? addMonsterArt(SPRITES, pic('monsters'), MONSTERART) : null; addMonsters(sim, MONSTER_TEST, A.monsters); sim.reset(); }      // [monsters]
  if (ONE) { A.monsters = addMonsterArt(SPRITES, pic('monsters'), MONSTERART); addMonsters(sim, PLAY, A.monsters); addStand(sim, PLAY.arena); }
  /*[two]*/if (TWO) { addMonsters(sim, { monsters: [] }, null); addTwo(sim, PLAY); }      // no skeletons here, but his health and his hearts/*[/two]*/
  if (PLAY) { addRegrow(sim); sim.reset(); }      // [world] platforms that grow back: regrow.js
  const CAN_RESET = /*[two]*/TWO ? PEOPLE : /*[/two]*/!ONE && !!(sim.monsters || sim.world), view = makeView(sim, R, A, SPRITES, (n, e) => pend.push([n, e])), V = view.V;

  // ---- window shapes --------------------------------------------------------------------------------------------
  const Lx = { k: 1, css: 1, gx: 0, gy: 0, up: false, touch: /*[two]*/platform.touch()/*[else]*/matchMedia('(pointer: coarse)').matches || 'ontouchstart' in window/*[/two]*/ }; V.touch = Lx.touch;
  let img = null, d32 = null, dirty = true, btn = {};
  /*[two]*/const safe = () => platform.safeEdges($('safe'));/*[else]*/function safe() { const c = getComputedStyle($('safe')); return { t: parseFloat(c.paddingTop) || 0, r: parseFloat(c.paddingRight) || 0, b: parseFloat(c.paddingBottom) || 0, l: parseFloat(c.paddingLeft) || 0 }; }/*[/two]*/
  function choose(W, H) {                                          // whole number of screen pixels per picture pixel
    let best = null; const up = H > W * 1.02;
    for (let k = 1; k <= 16; k++) {
      const vw = Math.min(up ? 240 : 420, Math.floor(W / k)), vh = Math.min(320, Math.floor(H / k)); if (vw < 120 || vh < 120) break;
      let c = up ? Math.abs(Math.log(vw / 190)) * 2 + Math.max(0, .9 - vh / 320) * 1.5 : Math.abs(Math.log(vh / 192)) * 1.2 + Math.max(0, 320 - vw) / 90;
      c += (1 - vw * k / W) * 1.6 + (up ? 0 : (1 - vh * k / H) * 1.6); if (!best || c < best.c) best = { k, vw, vh, c, up };
    }
    return best || { k: 1, vw: Math.max(120, Math.min(420, W)), vh: Math.max(120, Math.min(320, H)), up };
  }
  function layout() {
    const W = stage.clientWidth, H = stage.clientHeight; if (!W || !H) return; const dpr = /*[two]*/platform.sharp()/*[else]*/window.devicePixelRatio || 1/*[/two]*/, dw = Math.round(W * dpr), dh = Math.round(H * dpr), b = choose(dw, dh), s = safe(), k = b.k;
    Lx.k = k; Lx.css = k / dpr; Lx.up = b.up; Lx.W = W; Lx.H = H;
    const spareX = dw - b.vw * k, spareY = dh - b.vh * k, gx = Math.floor(spareX / 2), gy = b.up ? Math.min(spareY, Math.round(s.t * dpr)) : Math.floor(spareY / 2); Lx.gx = gx / dpr; Lx.gy = gy / dpr;
    const fh = b.up ? Math.max(b.vh, Math.floor((dh - gy) / k)) : b.vh;      // on tall screens the near bank fills the rest
    if (b.vw !== R.vw || b.vh !== R.vh || fh !== R.fh) { if (Lx.was !== undefined && Lx.was !== b.up && V.started && S.mode === 'play' && !demoKeys && !manual) { drop(); still = .7; } Lx.was = b.up; R.size(b.vw, b.vh, fh); cv.width = b.vw; cv.height = fh; img = cx.createImageData(b.vw, fh); d32 = new Uint32Array(img.data.buffer); view.snap(); }
    cv.style.cssText = `left:${gx / dpr}px;top:${gy / dpr}px;width:${b.vw * k / dpr}px;height:${fh * k / dpr}px`;
    // buttons live on the same pixel grid, in a second picture that covers the whole page
    const c = Lx.css, ox = Math.ceil(gx / k), oy = Math.ceil(gy / k), uw = Math.ceil(dw / k) + 2, uh = Math.ceil(dh / k) + 2; ui.width = uw; ui.height = uh; Lx.ox = ox; Lx.oy = oy; Lx.ux = gx / dpr - ox * c; Lx.uy = gy / dpr - oy * c; ui.style.cssText = `left:${Lx.ux}px;top:${Lx.uy}px;width:${uw * c}px;height:${uh * c}px`;
    const px = v => Math.round(v / c), L = px(s.l), Rr = px(s.r), B = px(s.b), top = oy + Math.max(0, px(s.t) - Math.round(gy / k)), band = Math.floor((dh - gy - b.vh * k) / k), right = Math.floor(dw / k), bottom = Math.floor(dh / k) + oy;
    // left and right under the left thumb; jump in the corner, attack beside it and the special in the notch above them under the right thumb
    const size = (a, s2) => { const r = Math.max(13, Math.ceil(a / c - .5)), rs = Math.max(11, Math.ceil(s2 / c - .5)), gap = Math.max(2, px(5)), dx = (r * 2 + 1 + gap) / 2, dy = Math.ceil(Math.sqrt((r + rs + gap) ** 2 - dx * dx)); return { r, rs, gap, dy, h: r * 2 + dy + rs - r }; };
    let z = size(33, 27), roomy = b.up && band - B >= z.h + 5; if (!roomy) { z = size(28, 24); roomy = b.up && band - B >= z.h + 3; }
    const { r, rs, gap, dy } = z, y1 = roomy ? oy + b.vh + Math.round((band - B - z.h) / 2) + z.h - r : bottom - B - r - (b.up ? 5 : 4), e = b.up ? 7 : Math.max(8, px(12)), xj = right - Rr - e - r, xa = xj - r * 2 - 1 - gap;
    btn = { left: { x: L + e + r, y: y1, r }, right: { x: L + e + r * 3 + 1 + gap, y: y1, r }, jump: { x: xj, y: y1, r }, attack: { x: xa, y: y1, r }, special: { x: Math.round((xj + xa) / 2), y: y1 - dy, r: rs } };
    if (GRABS) { const gx2 = btn.special.x - rs * 2 - 1 - gap, d2 = xa - gx2; btn.grab = { x: gx2, y: Math.min(y1 - dy, y1 - Math.ceil(Math.sqrt(Math.max(0, (r + rs + gap) ** 2 - d2 * d2)))), r: rs }; }      // [world] next on the same arc of the thumb
    const q = 8, hit = Math.max(q, px(24)); btn.mute = { x: right - Rr - Math.max(q + 3, px(24)), y: top + Math.max(q + 2, px(24)), r: q, hit }; btn.pause = { x: btn.mute.x - Math.max(q * 2 + 4, px(48)), y: btn.mute.y, r: q, hit }; btn.reset = { x: btn.pause.x - Math.max(q * 2 + 4, px(48)), y: btn.mute.y, r: q, hit };
    V.safe = { l: Math.max(0, L - ox), r: Math.max(0, Rr - ox), t: Math.max(0, top - oy), b: 0 }; dirty = true;
  }

  // ---- drawing the thumbs' buttons --------------------------------------------------------------------------------
  const ICON = { hurl: ['.....###....', 'oo..#####.#.', '....#####.##', 'ooo.########', '....#####.##', 'oo..#####.#.', '.....###....'].map(r => r.replace(/o/g, '#')), bash: ['....#....', '#...#...#', '.##.#.##.', '..#####..', '#########', '..#####..', '.##.#.##.', '#...#...#', '....#....'], grab: ['...#.#...', '.#.#.#...', '.#.#.#.#.', '.#.#.#.#.', '.#######.', '########.', '.#######.', '..######.', '...####..'], reset: ['..###.#', '.#...##', '#...###', '#......', '#.....#', '.#...#.', '..###..'], left: ['...##', '..##.', '.##..', '##...', '.##..', '..##.', '...##'], right: ['##...', '.##..', '..##.', '...##', '..##.', '.##..', '##...'], jump: ['...#...', '..###..', '.##.##.', '##...##', '...#...', '..###..', '.##.##.', '##...##'], attack: ['........##', '.......###', '......###.', '.....###..', '#...###...', '##.###....', '.####.....', '..##......', '.#.##.....', '#...#.....'], special: ['.....###.#.', '...#.......', '...#.......', '###########', '...#.......', '...#.......', '.#.####....'], pause: ['##.##', '##.##', '##.##', '##.##', '##.##'], play: ['##...', '####.', '#####', '####.', '##...'], sound: ['..#..#.', '.##.#.#', '###.#.#', '.##.#.#', '..#..#.'], mute: ['..#....', '.##.#.#', '###..#.', '.##.#.#', '..#....'] };
  const under = b => { const dx = S.x - V.camx + Lx.ox - b.x, dy = S.y - 14 - V.camy + Lx.oy - b.y; return dx * dx + dy * dy < (b.r + 18) ** 2; };   // the hero is behind this button: draw it fainter
  const BIT = { left: LEFT, right: RIGHT, jump: JUMP, attack: ATTACK, special: SPECIAL }; if (GRABS) BIT.grab = GRABS;      // [world]
  const rings = new Map(); let uiAt = 0;
  function drawUI() {
    ux.clearRect(0, 0, ui.width, ui.height);
    const ring = (b, on, glow, off) => {                               // each look of a button is painted once and kept
      const r = b.r, g = Math.round(glow * 4) / 4, thin = (under(b) && !glow) || off ? .35 : 1, k = `${r},${on ? 1 : 0},${g},${thin}`; let c = rings.get(k);
      if (!c) { c = document.createElement('canvas'); c.width = c.height = r * 2 + 1; const q = c.getContext('2d'); for (let y = -r; y <= r; y++) for (let x = -r; x <= r; x++) { const d = Math.sqrt(x * x + y * y); if (d > r) continue; const edge = d > r - 1.1, rim = d > r - 2.6 && !edge && x + y < 0; q.fillStyle = edge ? `rgba(159,220,204,${(on ? .9 : .36 + g * .5) * thin})` : rim && on ? 'rgba(253,246,216,.5)' : `rgba(${on ? '45,120,135,' + .45 * thin : '6,14,28,' + .34 * thin})`; q.fillRect(x + r, y + r, 1, 1); } if (rings.size > 60) rings.clear(); rings.set(k, c); }
      ux.drawImage(c, b.x - r, b.y - r);
    };
    const icon = (n, x, y, a) => { const g = ICON[n], x0 = x - (g[0].length >> 1), y0 = y - (g.length >> 1); for (const [dx, dy, c] of [[0, 1, `rgba(4,8,18,${a * .8})`], [1, 0, `rgba(4,8,18,${a * .5})`], [0, 0, `rgba(253,246,216,${a})`]]) { ux.fillStyle = c; g.forEach((r, j) => [...r].forEach((q, i) => q === '#' && ux.fillRect(x0 + i + dx, y0 + j + dy, 1, 1))); } };
    const play = V.started && !paused && S.mode !== 'end';
    if (Lx.touch && play) {                                       // the next thing not tried yet glows softly
      const p = Math.max(0, Math.sin(uiT * 5)), ask = !V.moved ? 'right' : !V.jumped ? 'jump' : view.slam.asks ? 'jump' : !V.attacked ? 'attack' : !V.threw ? 'special' : '', none = GRABS && S.grab.at === 'free' && S.grab.cand < 0, full = GRABS && S.grab.b >= 0, away = S.blade.at !== 'hand';
      for (const n in BIT) { const b = btn[n], on = held & BIT[n], g = n === ask ? p : n === 'left' && ask === 'right' ? p * .5 : 0, off = n === 'grab' ? none : n === 'special' ? away || full : n === 'attack' && away && !full; ring(b, on, n === 'grab' && !none ? V.grabbed ? .75 : p : g, off); if (n === 'grab' && full && S.grab.down > 0) { const q = Math.min(1, S.grab.down / HANDS.HOLD) * 6.283, r = b.r + 1; ux.fillStyle = 'rgba(253,246,216,.95)'; for (let a = 0; a < q; a += .07) for (const d of [0, 1]) ux.fillRect(Math.round(b.x + Math.sin(a) * (r - d)), Math.round(b.y - Math.cos(a) * (r - d)), 1, 1); }      // [world] lit when there is something to lift; while it is held the ring closes, then he sets it down
        icon(n === 'grab' && full ? 'hurl' : n === 'attack' && full ? 'bash' : n, b.x + (n === 'left' ? -1 : n === 'right' ? 1 : 0), b.y - (n === 'jump' && g > .5 ? 1 : 0), off ? .25 : on ? 1 : .6 + g * .4); }
    }
    icon(muted ? 'mute' : 'sound', btn.mute.x, btn.mute.y, .75); if (V.started && S.mode !== 'end') icon(paused ? 'play' : 'pause', btn.pause.x, btn.pause.y, .75); if (CAN_RESET && V.started && !paused && S.mode !== 'end') icon('reset', btn.reset.x, btn.reset.y, .75);      // RESET: everything stands again
  }

  // ---- sound -----------------------------------------------------------------------------------------------------
  let snd = null, muted = false, ambT = 0; /*[two]*/muted = platform.load('mute') === '1';/*[else]*/try { muted = sessionStorage.getItem('waterfall-hero-mute') === '1'; } catch (e) { /* no storage here: fine */ }/*[/two]*/
  function wake() {
    try { if (!snd) { /*[two]*/const ctx = platform.startSound(); if (!ctx) return;/*[else]*/const C = window.AudioContext || window.webkitAudioContext; if (!C) return; if (navigator.audioSession) try { navigator.audioSession.type = 'playback'; } catch (e) { /* older system */ } const ctx = new C();/*[/two]*/ snd = makeSound(ctx); snd.master.gain.value = muted ? 0 : 1; snd.musicStart(ctx.currentTime + .15); } if (snd.ctx.state !== 'running' && !paused) snd.ctx.resume().catch(() => {}); } catch (e) { snd = null; }
  }
  function setMute(m) { muted = m; /*[two]*/platform.save('mute', m ? '1' : '0');/*[else]*/try { sessionStorage.setItem('waterfall-hero-mute', m ? '1' : '0'); } catch (e) { /* fine */ }/*[/two]*/ if (snd) snd.master.gain.setTargetAtTime(m ? 0 : 1, snd.ctx.currentTime, .03); dirty = true; }
  /* [one] a phone that cannot keep up: work is the time a picture takes at the moment (ms). Then the small noises in a crowd of things get rarer, they cost as much as a third of the rules */
  const SMALL = { thud: .11, hit: .07, bonehit: .12, crack: .14, needles: .3, cut: .15, monstep: .2, grit: .4, crumble: .25, plank: .1, rustle: .3 }, soft = {}; let work = 0;
  const rare = n => { if (!ONE/*[two]*/ && !TWO/*[/two]*/ || work < 10 || !SMALL[n]) return false; const t = V.clock / 120, k = SMALL[n] * Math.min(2, work / 12); if (t - (soft[n] === undefined ? -9 : soft[n]) < k && t >= soft[n]) return true; soft[n] = t; return false; };
  const sound = (n, e) => { if (e && e.hush) return; if (e && e.x !== undefined && e.pan === undefined) e.pan = Math.max(-1, Math.min(1, (e.x - V.camx - R.vw / 2) / (R.vw / 2))) * .7; if (sim.world && e && e.x !== undefined) e.far = Math.max(0, Math.abs(e.x - V.camx - R.vw / 2) / R.vw - .5);      // [world] what happens outside the picture is softer
    if (log) log.push([V.clock / 120, n, slim(e)]); if (snd && snd.ctx.state === 'running' && !quiet && !rare(n)) snd.play(n, e, snd.ctx.currentTime + .005); };
  const slim = e => { const o = {}; for (const k of ['v', 'n', 'a', 'surface', 'big', 'kind', 'move', 'material', 'power', 'dir', 'pan', 'id', 'to', 'how', 'from', 'far', 'w', 'h', 'm', 'on', 'size']) if (e && e[k] !== undefined) o[k] = e[k]; return o; };

  // ---- game clock ------------------------------------------------------------------------------------------------
  let still = 0, tap = 0, sent = 0;                                  // still: a short breath after turning the phone; tap: buttons pressed since the last step, never lost, also while a hit holds the world
  let paused = false, held = 0, keys = 0, pad = 0, demoKeys = null, demoI = 0, uiT = 0, log = null, quiet = false, manual = false, block = false, lastUI = '';
  function begin() { if (V.started) return; view.start(); sound('start'); dirty = true; block = true; }
  function restart() {
    if (sim.world && V.started && !ONE/*[two]*/ && !TWO/*[/two]*/) { const { safeX, safeY } = sim.world.T, f = S.face; sim.reset(); sim.world.T.safeX = safeX; sim.world.T.safeY = safeY; sim.world.putBack(); S.face = f; view.rebuilt(); sound('rebuilt'); dirty = true; return; }      // [world] everything stands again, and he stays where he is
    sim.reset(); view.reset(); demoKeys = null; if (snd && snd.ctx.state === 'running') { snd.M.end = 0; } begin(); }
  function pause(p) { if (paused === p || (p && !V.started)) return; paused = p; dirty = true; if (snd) (p ? snd.ctx.suspend() : snd.ctx.resume()).catch(() => {}); if (!p) block = true; }
  function buttons() {
    let inp = held | keys | pad; for (const b of [JUMP, ATTACK, SPECIAL, GRABS, DOWN]) if (tap & b) { if (sent & b) inp &= ~b; else { inp |= b; tap &= ~b; } } if (block) { if (!inp) block = false; inp = 0; tap = 0; } sent = inp;
    if (demoKeys) { inp = demoKeys.next ? demoKeys.next() : demoI < demoKeys.length ? demoKeys[demoI] : 0; demoI++; } return inp;
  }
  function advance() { view.advance(buttons, e => sound(e.type, e)); while (pend.length) { const [n, e] = pend.shift(); if (V.started) sound(n, e); } }
  /* options on the pause page: what shakes. To try out; the user decides */
  const SHAKES = [['Third strike shakes', 'jolt'], ['Sword throw shakes', 'joltThrow'], ['Ground slam shakes', 'joltSlam']], ROW = { w: 148, h: 18, gap: 21, x: 0, y: 0 };
  function options(fb) {
    if (!sim.world) return; const { w, h, gap } = ROW, x = ROW.x = (R.vw - w) >> 1, top = ROW.y = Math.min(R.vh - gap * SHAKES.length - 1, (R.vh >> 1) + 18), put = (i, j, c) => { if (i >= 0 && i < R.vw && j >= 0 && j < R.vh) fb[j * R.vw + i] = c; };
    SHAKES.forEach(([name, key], n) => { const on = sim.world.T[key] !== false, y = top + n * gap; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const e = i === 0 || j === 0 || i === w - 1 || j === h - 1; if (!(e && (i === 0 || i === w - 1) && (j === 0 || j === h - 1))) put(x + i, y + j, e ? 26 : INK); }
      R.text((Lx.touch ? '' : n + 1 + '  ') + name, x + 8, y + 5, CREAM); R.text(on ? 'ON' : 'OFF', x + w - 24, y + 5, on ? CREAM : 26); });
  }
  function turn(n) { const q = SHAKES[n]; if (!q) return; sim.world.T[q[1]] = sim.world.T[q[1]] === false; dirty = true; sound('tap'); }
  function paint() { V.paused = paused; const { pal } = view.draw(), fb = R.fb; if (paused) { for (let i = 0; i < fb.length; i++) fb[i] = B8[((i / R.vw | 0) & 7) * 8 + (i % R.vw & 7)] < .56 ? INK : R.DIM[fb[i]]; R.text('Paused', R.vw >> 1, (R.vh >> 1) - (sim.world ? 18 : 12), CREAM, { center: true }); R.text(Lx.touch ? 'Tap to continue' : 'Press any key', R.vw >> 1, (R.vh >> 1) + (sim.world ? -3 : 4), 26, { center: true }); options(fb); } for (let i = 0; i < fb.length; i++) d32[i] = pal[fb[i]]; cx.putImageData(img, 0, 0); }
  let last = 0, acc = 0; const perf = { n: 0, ms: 0, max: 0 };
  function frame(now) {
    requestAnimationFrame(frame); if (manual) return; let d = Math.min(100, now - last); last = now; const snapd = Math.round(d / (1000 / 120)); if (Math.abs(d - snapd * 1000 / 120) < 1.6) d = snapd * 1000 / 120;
    const t0 = performance.now(); pollPad(); uiT += d / 1000;
    if (still > 0) { still -= d / 1000; V.t += d / 1000; }
    else if (!paused) { acc += d * .12; let n = Math.min(12, Math.floor(acc + 1e-6)); acc = n === 12 ? 0 : acc - n; while (n-- > 0) advance(); }
    paint(); if (snd && snd.ctx.state === 'running') { const t = snd.ctx.currentTime; if (snd.M.next < t - .5) snd.M.next = t + .05; snd.musicUntil(t + .35, () => S.lit.reduce((a, b) => a + b, 0), ONE/*[two]*/ || TWO/*[/two]*/ ? () => view.ambience() : null); snd.setBlade(paused ? { v: 0, pan: 0 } : view.hero.hum(), t); if (snd.setWorld) snd.setWorld(view.things.hum(), t);      // [world]
      if (now - ambT > 90) { ambT = now; snd.setAmb(view.ambience(), t); } }
    const key = `${held}${paused}${muted}${V.started}${S.mode}${V.moved}${V.jumped}${V.attacked}${V.threw}${view.slam.asks}${S.blade.at === 'hand'}${GRABS ? S.grab.at + (S.grab.cand < 0) + !!V.grabbed + (S.grab.down > 0 ? Math.floor(S.grab.down * 40) : '') : ''}${V.started && Lx.touch ? Object.keys(BIT).map(n => under(btn[n])).join() : ''}`; if (dirty || key !== lastUI || (V.started && Lx.touch && (!V.moved || !V.jumped || !V.attacked || !V.threw || view.slam.asks || (GRABS && !V.grabbed && S.grab.cand >= 0)) && now - uiAt > 60)) { uiAt = now; lastUI = key; dirty = false; drawUI(); }
    const ms = performance.now() - t0; work += (ms - work) * .08; perf.n++; perf.ms += ms; perf.max = Math.max(perf.max, ms);
  }

  // ---- thumbs, mouse, keys, pads -----------------------------------------------------------------------------------
  const pts = new Map(), at = (x, y) => [(x - Lx.ux) / Lx.css, (y - Lx.uy) / Lx.css], inHit = (b, x, y) => b && Math.abs(x - b.x) <= b.hit && Math.abs(y - b.y) <= b.hit;
  function tapUI(cxx, cyy) {                                       // true if a small button or the panel took the tap
    const [x, y] = at(cxx, cyy); if (inHit(btn.mute, x, y)) { setMute(!muted); if (!muted) sound('tap'); return true; }
    if (paused) { const gx = x - Lx.ox, gy = y - Lx.oy; const n = Math.floor((gy - ROW.y + 1) / ROW.gap); if (sim.world && gx > ROW.x - 6 && gx < ROW.x + ROW.w + 6 && n >= 0 && n < SHAKES.length) turn(n); else pause(false); return true; } if (V.started && S.mode !== 'end' && inHit(btn.pause, x, y)) { pause(true); return true; }
    if (!V.started) { begin(); return true; } if (CAN_RESET && S.mode !== 'end' && inHit(btn.reset, x, y)) { sound('tap'); restart(); return true; }
    if (V.resultsT > 0) { const b = V.button, gx = x - Lx.ox, gy = y - Lx.oy; if (b && gx > b.x - 10 && gx < b.x + b.w + 10 && gy > b.y - 8 && gy < b.y + b.h + 8) { sound('tap'); restart(); } return true; }
    return S.mode === 'end';
  }
  /* the left half belongs to the left thumb; on the right half the nearest button counts, so nothing has to be looked at */
  const MINE = { [JUMP]: 'jump', [ATTACK]: 'attack', [SPECIAL]: 'special' }, RIGHTS = [JUMP, ATTACK, SPECIAL], onGrab = (x, y) => GRABS && far(btn.grab, ...at(x, y)) < 5, far = (b, x, y) => Math.hypot(x - b.x, y - b.y) - b.r;
  if (GRABS) { MINE[GRABS] = 'grab'; RIGHTS.push(GRABS); }
  const leftZone = x => at(x, 0)[0] < (btn.left.x + btn.right.x) / 2 ? LEFT : RIGHT;
  function rightZone(x, y, was) { const [a, b] = at(x, y); let best = was || JUMP, d = far(btn[MINE[best]], a, b) - (was ? 5 : 0); for (const k of RIGHTS) { const q = far(btn[MINE[k]], a, b); if (q < d) { d = q; best = k; } } return best; }
  function mix() { let h = 0; for (const v of pts.values()) h |= v; if ((h & 3) === 3) { const l = [...pts.values()].filter(v => v & 3); h = (h & ~3) | l[l.length - 1]; } held = h; }
  const T = (name, fn) => stage.addEventListener(name, e => { if (e.cancelable) e.preventDefault(); fn(e); }, { passive: false });
  T('touchstart', e => { if (!Lx.touch) { Lx.touch = V.touch = true; layout(); } wake(); demoStop(); for (const t of e.changedTouches) if (!tapUI(t.clientX, t.clientY)) { const z = t.clientX > Lx.W / 2 || onGrab(t.clientX, t.clientY) ? rightZone(t.clientX, t.clientY) : leftZone(t.clientX); pts.set(t.identifier, z); tap |= z & ~3; } still = 0; mix(); });
  T('touchmove', e => { for (const t of e.changedTouches) if (pts.has(t.identifier)) { const was = pts.get(t.identifier), z = was & 3 ? (t.clientX > Lx.W / 2 ? RIGHT : leftZone(t.clientX)) : rightZone(t.clientX, t.clientY, was); if (z !== was) { pts.set(t.identifier, z); tap |= z & ~3; } } mix(); });
  const lift = e => { wake(); for (const t of e.changedTouches) pts.delete(t.identifier); if (!e.touches.length) pts.clear(); mix(); }; T('touchend', lift); T('touchcancel', lift);
  stage.addEventListener('mousedown', e => { e.preventDefault(); try { window.focus(); } catch (x) { /* fine */ } wake(); demoStop(); tapUI(e.clientX, e.clientY); });
  for (const n of ['contextmenu', 'gesturestart', 'gesturechange', 'dblclick', 'selectstart', 'dragstart']) document.addEventListener(n, e => e.preventDefault(), { passive: false });
  document.addEventListener('touchmove', e => { if (e.cancelable) e.preventDefault(); }, { passive: false });
  const KEY = { ArrowLeft: LEFT, KeyA: LEFT, ArrowRight: RIGHT, KeyD: RIGHT, Space: JUMP, ArrowUp: JUMP, ArrowDown: DOWN, KeyS: DOWN, KeyW: JUMP, KeyZ: JUMP, KeyJ: ATTACK, KeyX: ATTACK, KeyK: SPECIAL, KeyC: SPECIAL }; if (GRABS) KEY.KeyL = KEY.KeyF = GRABS;      // [world]
  addEventListener('keydown', e => {
    if (e.metaKey || e.ctrlKey || e.altKey) return; if (KEY[e.code] || e.code === 'Enter') e.preventDefault(); if (e.repeat) return; wake(); demoStop(); if (Lx.touch && KEY[e.code] && !pts.size) { Lx.touch = V.touch = false; dirty = true; }
    if (e.code === 'KeyM') return setMute(!muted); if (e.code === 'KeyR' && CAN_RESET && V.started && !paused) return restart(); if (e.code === 'KeyP' || e.code === 'Escape') return pause(!paused); if (paused && sim.world && /^(Digit|Numpad)[1-3]$/.test(e.code)) return turn(+e.code.slice(-1) - 1); if (paused) return pause(false); if (!V.started) return begin();
    if (V.resultsT > 0) { if (V.button && (e.code === 'Enter' || e.code === 'Space')) restart(); return; } if (KEY[e.code]) { keys |= KEY[e.code]; tap |= KEY[e.code] & ~3; still = 0; }
  });
  addEventListener('keyup', e => { if (KEY[e.code]) keys &= ~KEY[e.code]; });
  let padWas = 0; function pollPad() { let p = 0, any = 0; try { for (const g of /*[two]*/platform.pads()/*[else]*/navigator.getGamepads ? navigator.getGamepads() : []/*[/two]*/) if (g) { const x = g.axes[0] || 0, b = i => g.buttons[i] && g.buttons[i].pressed; if (x < -.35 || b(14)) p |= LEFT; if (x > .35 || b(15)) p |= RIGHT; if (b(0)) p |= JUMP; if ((g.axes[1] || 0) > .6 || b(13)) p |= DOWN; if (b(2) || b(5)) p |= ATTACK; if (b(1) || (b(3) && !GRABS)) p |= SPECIAL; if (GRABS && (b(3) || b(4))) p |= GRABS; any |= b(9) ? 1 : 0; } } catch (e) { p = 0; } if ((p & ~3 || any) && !padWas) { wake(); if (paused) pause(false); else if (!V.started) begin(); else if (V.resultsT > 0 && V.button) restart(); else if (any) pause(true); } padWas = p & ~3 || any; pad = p; }
  const drop = () => { pts.clear(); held = keys = tap = 0; }; /*[two]*/platform.onSleep(() => { drop(); pause(true); }, () => { last = performance.now(); }, drop);/*[else]*/document.addEventListener('visibilitychange', () => { if (document.hidden) { drop(); pause(true); } else last = performance.now(); }); addEventListener('blur', drop); addEventListener('pagehide', () => pause(true));/*[/two]*/
  let rt = 0; const re = () => { layout(); clearTimeout(rt); rt = setTimeout(layout, 250); }; /*[two]*/platform.onShape(stage, re, layout);/*[else]*/addEventListener('resize', re); addEventListener('orientationchange', re); if (window.ResizeObserver) new ResizeObserver(layout).observe(stage);/*[/two]*/

  // ---- hooks: tests, automatic run, film --------------------------------------------------------------------------
  const demoRun = station => /*[two]*/TWO ? makeRunner(sim, station) : /*[/two]*/ONE ? makeChampion(sim, station) : sim.world ? makeTour(sim, station) : unpackDemo(DEMO.keys);      // [world] the tour plays itself: levels/tour.js
  function demoStop() { if (demoKeys && !manual) { demoKeys = null; block = true; V.noHints = false; } }
  window.game = {
    sim, view, perf, get layout() { return { k: Lx.k, css: Lx.css, vw: R.vw, vh: R.vh, upright: Lx.up, touch: Lx.touch, btn, origin: [Lx.ux, Lx.uy], game: [Lx.gx, Lx.gy] }; }, get sound() { return snd && { state: snd.ctx.state, muted, bar: snd.M.i }; }, get paused() { return paused; }, get held() { return held; },
    state: () => ({ mode: S.mode, t: S.t, x: S.x, y: S.y, vx: S.vx, vy: S.vy, ground: S.ground, face: S.face, zone: S.zone, checkpoint: S.checkpoint, petals: S.petalCount, lanterns: S.lit.reduce((a, b) => a + b, 0), secrets: S.secrets.reduce((a, b) => a + b, 0), falls: S.falls, seconds: S.runTicks / 120, started: !!V.started, results: V.resultsT > 0, pose: S.state, blade: S.blade.at, ...(GRABS ? { grab: S.grab.at, holding: S.grab.b >= 0 ? sim.world.P.b[S.grab.b].kind : '', reach: S.grab.cand >= 0 ? sim.world.P.b[S.grab.cand].kind : '' } : {}) }),
    begin, restart, pause, mute: setMute, demo(station) { if (sim.world) { sim.reset(); view.reset(); begin(); } else restart(); demoKeys = demoRun(station); if (demoKeys.from) { S.x = demoKeys.from; S.y -= 30; S.ground = false; view.snap(); } demoI = 0; block = false; V.noHints = !!sim.world; },
    goto(i) { if (!V.started) begin(); for (let j = 0; j <= i; j++) if (!S.lit[j]) { S.lit[j] = 1; S.litAt[j] = S.t; } S.mode = 'play'; S.modeT = 0; sim.goCheckpoint(i); view.snap(); },
    /* stop the page's own clock and play n steps with the given buttons */
    step(n = 1, input = 0) { manual = true; block = false; held = input; for (let i = 0; i < n; i++) advance(); held = 0; paint(); return this.state(); }, free() { manual = false; last = performance.now(); },
    /* everything heard during the automatic run, rendered at once: returns 16-bit stereo as base64 */
    async renderAudio(lead = 0, tail = 6, only) {
      const wasManual = manual; manual = true; quiet = true; log = []; restart(); if (sim.world) { sim.reset(); view.reset(); view.start(); log.length = 0; pend.length = 0; V.noHints = true; } demoKeys = demoRun(); demoI = 0; block = false; const amb = [], lit = [], hum = []; let i = 0, left = Math.round(tail * 120); for (; left > 0; i++) { if (i % 10 === 0) amb.push([i / 120, view.ambience()]); if (i % 2 === 0) hum.push([i / 120, view.hero.hum(), sim.world && i % 6 === 0 ? { ...view.things.hum() } : null]); lit.push(S.lit.reduce((a, b) => a + b, 0)); advance(); if (demoI >= demoKeys.length) { left--; if (sim.world && !ONE/*[two]*/ && !TWO/*[/two]*/ && left === Math.round(tail * 120) - 120) restart(); } }      // [world] the tour ends with RESET
      const N = i;
      const L = log; log = null; quiet = false; manual = wasManual; const dur = lead + N / 120, oc = new OfflineAudioContext(2, Math.ceil(dur * 44100), 44100), s = makeSound(oc); if (only) for (const b in s.buses) if (b !== only) s.buses[b].gain.value = 0; const n = t => t < lead ? 1 : lit[Math.min(N - 1, Math.floor((t - lead) * 120))]; s.setAmb(amb[0][1], 0); s.musicStart(.2);
      let ai = 0, li = 0, hi = 0; const feel = ONE/*[two]*/ || TWO/*[/two]*/ ? t => amb[Math.max(0, Math.min(amb.length - 1, Math.round((t - lead) * 12)))][1] : null, slice = until => { while (ai < amb.length && lead + amb[ai][0] < until) { s.setAmb(amb[ai][1], lead + amb[ai][0]); ai++; } while (hi < hum.length && lead + hum[hi][0] < until) { s.setBlade(hum[hi][1], lead + hum[hi][0]); if (hum[hi][2]) s.setWorld(hum[hi][2], lead + hum[hi][0]); hi++; } while (li < L.length && lead + L[li][0] < until) { const [t, k, e] = L[li++]; s.musicUntil(lead + t + (k === 'gate' ? .4 : 0), n, feel); s.play(k, e, lead + t + .005); } s.musicUntil(until, n, feel); };
      slice(1.2); for (let q = 1; q < dur - .5; q++) oc.suspend(q).then(() => { slice(q + 1.2); oc.resume(); });      // one second at a time: quick, and exactly how the page plays it
      const b = await oc.startRendering(), l = b.getChannelData(0), r = b.getChannelData(1), o = new Int16Array(l.length * 2); for (let q = 0; q < l.length; q++) { o[q * 2] = Math.max(-1, Math.min(1, l[q])) * 32767; o[q * 2 + 1] = Math.max(-1, Math.min(1, r[q])) * 32767; } const u = new Uint8Array(o.buffer); let z = ''; for (let q = 0; q < u.length; q += 32768) z += String.fromCharCode.apply(null, u.subarray(q, q + 32768)); return btoa(z);
    }
  };
  /*[two]*/window.game.at = function (x, y) { if (!V.started) begin(); sim.two.put(x, y); view.snap(); return this.state(); };      // for tests and for looking at a place: he stands there at once/*[/two]*/
  layout(); view.reset(); last = performance.now(); requestAnimationFrame(frame); /*[two]*/if (OPT.mute) setMute(true); if (OPT.at !== undefined) window.game.at(OPT.at); if (OPT.demo) window.game.demo(OPT.demo);/*[else]*/if (/demo/.test(location.hash)) window.game.demo();/*[/two]*/
})();
