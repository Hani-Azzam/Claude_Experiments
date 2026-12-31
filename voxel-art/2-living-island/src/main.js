import * as THREE from '../../vendor/node_modules/three/build/three.module.js';
import { pickPalette, T, SEED_Y } from './generate.js';
import { makeWorld, makeWorldSliced, lightAt, mixLight, camDist, camFit, camY, camEl, orbit, objects, seedPose, thud, CHUNKS } from './world.js';
import { vertex, fragment, depthFragment, skyVertex, skyFragment, haloVertex, haloFragment, NOBJ } from './shaders.js';
import { clamp, smooth, lerp, hash3 } from './rng.js';

const root = document.getElementById('isle'), canvas = root.querySelector('canvas'), poster = root.querySelector('.poster');
const elName = root.querySelector('.name'), elNo = root.querySelector('.no'), btn = root.querySelector('button');
const Q = new URLSearchParams(location.search), CAPTURE = Q.has('capture');
const BEST = 207; // set by the build notes in README, the seed shown first
const calm = matchMedia('(prefers-reduced-motion: reduce)');
let inFrame = true; try { inFrame = window.self !== window.top; } catch { /* cross origin parent */ }
const scrolls = () => inFrame || document.documentElement.scrollHeight > innerHeight + 2;

function start() {
  const gl = canvas.getContext('webgl2', { antialias: true, alpha: false, powerPreference: 'high-performance' });
  if (!gl) return false;
  const renderer = new THREE.WebGLRenderer({ canvas, context: gl, antialias: true });
  renderer.autoClear = false; renderer.info.autoReset = false;
  const scene = new THREE.Scene(), glow = new THREE.Scene(), back = new THREE.Scene(), cam = new THREE.PerspectiveCamera(22, 1, 14, 420), light = new THREE.OrthographicCamera(-37, 37, 37, -37, 10, 190);
  for (const s of [scene, glow, back]) s.matrixWorldAutoUpdate = false;
  const small = Math.min(screen.width, screen.height) < 500, SH = CAPTURE ? 2048 : small ? 1280 : 1536;
  const target = new THREE.WebGLRenderTarget(SH, SH, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  target.depthTexture = new THREE.DepthTexture(SH, SH, THREE.UnsignedIntType); target.depthTexture.compareFunction = THREE.LessEqualCompare; target.depthTexture.minFilter = target.depthTexture.magFilter = THREE.LinearFilter;

  const v3 = () => ({ value: new THREE.Vector3() }), f = (v = 0) => ({ value: v });
  const U = { uT: f(), uW: f(), uD: f(), uFlight: f(T.flight), uNight: f(), uGlow: f(), uStop: f(1e9), uThud: f(), uCam: v3(), uSun: v3(), uSeedP: v3(), uLightM: { value: new THREE.Matrix4() }, uObjA: { value: new Float32Array(NOBJ * 4) }, uObjB: { value: new Float32Array(NOBJ * 4) }, uRip: { value: new THREE.Vector4() },
    uSunC: v3(), uAmbC: v3(), uGndC: v3(), uFogC: v3(), uLampC: { value: new THREE.Vector3(1.32, .70, .30) }, uHC: { value: new THREE.Vector3(1, .70, .34) }, uSh: { value: target.depthTexture }, uShT: f(1 / SH), uVis: f(1) };
  const mat = (vs, fs, o = {}) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: vs, fragmentShader: fs, uniforms: U, side: THREE.DoubleSide, ...o });
  const lit = mat(vertex, fragment), dep = mat('#define DEPTH\n' + vertex, depthFragment, { colorWrite: false });
  const SU = { uTop: v3(), uBot: v3(), uStar: f(), uAz: f(), uAsp: f(1), uW: U.uW, uTilt: f(), uGl: { value: new THREE.Vector2() }, uGlC: { value: new THREE.Vector3(1, .86, .62) } };
  const skyGeo = new THREE.BufferGeometry(); skyGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
  const skyMesh = new THREE.Mesh(skyGeo, mat(skyVertex, skyFragment, { uniforms: SU, depthTest: false, depthWrite: false })); skyMesh.frustumCulled = false; back.add(skyMesh);

  // three quads per cube
  const pos = [], idx = []; for (let a = 0; a < 3; a++) { for (const [u, v] of [[0, 0], [1, 0], [0, 1], [1, 1]]) pos.push(a, u, v); idx.push(a * 4, a * 4 + 1, a * 4 + 2, a * 4 + 2, a * 4 + 1, a * 4 + 3); }
  const cube = new THREE.BufferAttribute(new Float32Array(pos), 3), cubeI = new THREE.BufferAttribute(new Uint16Array(idx), 1);
  const CAP = { shell: 11000, core: 6000, dyn: 5200, halo: 80 };
  const makeMesh = (cap) => { // instanced draw with one matrix for all, the shader places the cubes
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', cube); g.setIndex(cubeI); g.instanceCount = 0; const B = (A, n, norm) => { const b = new THREE.InstancedBufferAttribute(A, n, norm); b.setUsage(THREE.DynamicDrawUsage); return b; };
    const at = { iA: B(new Float32Array(cap * 4), 4), iB: B(new Float32Array(cap * 4), 4), iC: B(new Uint8Array(cap * 4), 4, true), iD: B(new Uint8Array(cap * 4), 4, true), iE: B(new Uint32Array(cap * 2), 2), iF: B(new Uint8Array(cap * 4), 4, true), iG: B(new Uint8Array(cap * 4), 4, true) }; for (const k in at) g.setAttribute(k, at[k]);
    const m = new THREE.Mesh(g, lit); m.frustumCulled = false; m.matrixAutoUpdate = false; scene.add(m); return { g, m, at, n: 0, births: null }; };
  const MS = { shell: makeMesh(CAP.shell), dyn: makeMesh(CAP.dyn) }; for (let k = 0; k < CHUNKS; k++) MS['core' + k] = makeMesh(CAP.core);
  const hg = new THREE.InstancedBufferGeometry(); hg.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, -1, 1, 0, 1, 1, 0]), 3)); hg.setIndex([0, 1, 2, 2, 1, 3]); const hA = new THREE.InstancedBufferAttribute(new Float32Array(CAP.halo * 4), 4), hB = new THREE.InstancedBufferAttribute(new Float32Array(CAP.halo * 4), 4); hg.setAttribute('iA', hA); hg.setAttribute('iB', hB);
  const halo = new THREE.Mesh(hg, mat(haloVertex, haloFragment, { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthWrite: false })); halo.frustumCulled = false; glow.add(halo);

  let R = null, phi = 0;
  const upload = (M, p, from = 0, len = p.n) => { const map = { iA: p.A, iB: p.B, iC: p.C, iD: p.D, iE: p.E, iF: p.F, iG: p.G }, n = Math.min(len, M.at.iA.count); for (const k in map) { const a = M.at[k]; a.array.set(map[k].subarray(from * a.itemSize, (from + n) * a.itemSize)); a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; } M.n = n; M.births = new Float32Array(n); for (let i = 0; i < n; i++) M.births[i] = p.A[(from + i) * 4 + 3]; };
  function useWorld(w) { R = w.R; phi = R.waterDir; for (const k of ['shell', 'dyn']) upload(MS[k], w.pack[k]); let at = 0; w.pack.chunks.forEach((c, k) => { MS['core' + k].c = c; upload(MS['core' + k], w.pack.core, at, c.n); at += c.n; }); w.pack.halo.forEach((h, i) => { hA.array.set(h.slice(0, 4), i * 4); hB.array.set(h.slice(4), i * 4); }); hA.needsUpdate = hB.needsUpdate = true; hg.instanceCount = w.pack.halo.length; }
  const cache = new Map(); const world = (seed) => { let w = cache.get(seed); if (!w) { w = makeWorld(seed); cache.clear(); cache.set(seed, w); } return w; };
  const bornBy = (b, t) => { let a = 0, c = b.length; while (a < c) { const m = (a + c) >> 1; if (b[m] <= t) a = m + 1; else c = m; } return a; };

  const view = { w: 0, h: 0, dpr: 1 }; const eye = new THREE.Vector3(), tgt = new THREE.Vector3(), stats = { draws: 0, inst: 0, tris: 0 };
  function size(w, h, dpr) { if (view.w === w && view.h === h && view.dpr === dpr) return; Object.assign(view, { w, h, dpr }); renderer.setPixelRatio(dpr); renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); SU.uAsp.value = w / h; }

  // Draws one instant. Everything on screen follows from these arguments.
  function draw({ t, tD, w, wc, az, el, zoom, stop, light: LT, dT }) {
    U.uT.value = t; U.uW.value = w; U.uD.value = tD; U.uStop.value = stop; U.uThud.value = tD > 0 ? 0 : thud(t); U.uNight.value = LT.night; U.uVis.value = smooth(6, 9.2, t);
    const sp = seedPose(t, tD, R); U.uGlow.value = sp[4]; U.uSeedP.value.set(0, tD > 0 ? SEED_Y : sp[0], 0);
    objects(R, t, w, tD, wc, phi, U.uObjA.value, U.uObjB.value, az);
    const sa = LT.az + phi; U.uSun.value.set(Math.cos(sa) * Math.cos(LT.el), Math.sin(LT.el), Math.sin(sa) * Math.cos(LT.el));
    U.uSunC.value.fromArray(LT.sun); U.uAmbC.value.fromArray(LT.amb); U.uGndC.value.fromArray(LT.gnd); U.uFogC.value.fromArray(LT.top.map((v, i) => ((v * .35 + LT.bot[i] * .65)) ** 2.2));
    const tilt = Math.tan(cam.fov * Math.PI / 360), d = Math.max(31.5 / (tilt * Math.min(1, cam.aspect)), (cam.aspect < 1 ? 31.5 : 32.5) / tilt) * zoom * camDist(dT) * camFit(dT, R);
    tgt.set(0, camY(dT), 0); eye.set(Math.cos(az + phi) * Math.cos(el), Math.sin(el), Math.sin(az + phi) * Math.cos(el)).multiplyScalar(d).add(tgt); cam.position.copy(eye); cam.lookAt(tgt); cam.updateMatrixWorld(); U.uCam.value.copy(eye);
    light.position.copy(U.uSun.value).multiplyScalar(95).add(new THREE.Vector3(0, 0, 0)); light.lookAt(0, 0, 0); light.updateMatrixWorld(); light.updateProjectionMatrix(); U.uLightM.value.multiplyMatrices(light.projectionMatrix, light.matrixWorldInverse);
    SU.uTop.value.fromArray(LT.top); SU.uBot.value.fromArray(LT.bot); SU.uStar.value = LT.night; SU.uAz.value = az; SU.uTilt.value = el * .8; const gk = tD > 0 ? smooth(1.2, 2.4, tD) : 1 - smooth(.4, 1.6, t); SU.uGl.value.set(gk * .35, tD > 0 || t < .4 ? .0 : .0);
    MS.shell.g.instanceCount = bornBy(MS.shell.births, t); let inst = 0; for (let k = 0; k < CHUNKS; k++) { const M = MS['core' + k], n = tD > 0 ? M.c.stay : t > M.c.t0 && t < M.c.t1 ? M.n : 0; M.g.instanceCount = n; M.m.visible = n > 0; inst += n; } MS.dyn.g.instanceCount = MS.dyn.n;
    renderer.info.reset(); for (const k in MS) MS[k].m.material = dep; for (let k = 0; k < CHUNKS; k++) MS['core' + k].m.visible = false; // the shell alone casts the shadow
    renderer.setRenderTarget(target); renderer.clear(); renderer.render(scene, light);
    for (const k in MS) { MS[k].m.material = lit; MS[k].m.visible = MS[k].g.instanceCount > 0; } renderer.setRenderTarget(null); renderer.clear(); renderer.render(back, cam); renderer.render(scene, cam); if (LT.night > .01 || sp[4] > .01) renderer.render(glow, cam);
    stats.draws = renderer.info.render.calls; stats.tris = renderer.info.render.triangles; stats.inst = MS.shell.g.instanceCount + inst + MS.dyn.n;
  }

  // Only the morning sky belongs to a palette. While an island dissolves its sky turns into the next one's, so the change of island is invisible.
  const skyTo = (t, tD, P, N) => (tD > 0 && N !== P ? mixLight(lightAt(t, P), lightAt(t, N), smooth(.6, T.loop - T.dissolve - .1, tD)) : lightAt(t, P));

  // Exact capture: one instant of one life, camera on its closed orbit. opt.next is the seed that follows (default: the same again).
  let held = false;
  window.renderAt = (seconds, seed = BEST, opt = {}) => {
    held = true; const w = world(seed); if (R !== w.R) useWorld(w); const t = ((seconds % T.loop) + T.loop) % T.loop, dis = Math.max(0, t - T.dissolve); U.uRip.value.w = 0;
    size(opt.width || root.clientWidth || 720, opt.height || root.clientHeight || 720, opt.dpr || Math.min(devicePixelRatio, 2));
    draw({ t, tD: dis, w: t, wc: t, az: opt.az ?? orbit(t) + (opt.daz || 0), el: opt.el ?? camEl(t), zoom: opt.zoom || 1, stop: T.dissolve, light: skyTo(t, dis, R.palette, opt.next ? pickPalette(opt.next) : R.palette), dT: opt.dT ?? t });
    return { t, seed, kind: R.kind, palette: R.palette.id, ...stats };
  };
  window.islandStats = () => ({ ...stats, fps, seed: cur, t: clock, tD, kind: R?.kind, palette: R?.palette.id, fromWorker: helped });
  if (CAPTURE) { poster.hidden = true; root.classList.add('live'); return true; }

  // ---- live ----------------------------------------------------------------------------------------------
  let cur = BEST, clock = 0, tD = 0, wClock = 0, cloudClock = 0, stopAt = 1e9, az = orbit(0), azV = 0, elU = 0, zoom = 1, zoomT = 1, next = null, rush = 1, hurry = 1, queued = false, visit = 0, tapAt = -1, lt0 = null, fps = 60, camT = 0, lastTouch = -9, now = 0;
  const salt = Math.floor(Math.random() * 1e6); // every visit starts with the same island and then goes its own way
  const seedAfter = () => { const id = pickPalette(cur).id; for (let i = 0; ; i++) { const n = 1 + Math.floor(hash3(salt, ++visit, 77) * 9999); if (n !== cur && (i > 12 || pickPalette(n).id !== id)) return n; } };
  const label = () => { elName.textContent = R.palette.name; elNo.textContent = 'No. ' + String(cur).padStart(4, '0'); };
  let helper = null; try { helper = new Worker(URL.createObjectURL(new Blob([WORKER_SOURCE], { type: 'text/javascript' }))); helper.onmessage = (e) => { helped++; if (next && next.seed === e.data.seed) next.done ??= e.data.w; }; helper.onerror = () => { helper = null; if (next) next.asked = false; }; } catch { helper = null; }
  let helped = 0; // islands that came from the worker
  const prepare = () => { const s = seedAfter(); next = { palette: pickPalette(s), seed: s, gen: makeWorldSliced(s), done: null, asked: !!helper }; helper?.postMessage(s); };
  const work = (ms, now) => { if (!next || next.done || (next.asked && !now)) return; const t0 = performance.now(); while (performance.now() - t0 < ms) { const r = next.gen.next(); if (r.done) { next.done = r.value; return; } } };
  function swap() { while (!next.done) work(1e9, true); cur = next.seed; useWorld(next.done); clock = 0; tD = 0; wClock = 0; stopAt = 1e9; tapAt = -1; rush = hurry = 1; camT = 0; slowN = 0; label(); prepare(); }
  function renew() { if (calm.matches) { while (!next.done) work(1e9, true); cur = next.seed; useWorld(next.done); label(); prepare(); paint(); return; } btn.classList.add('busy');
    if (tD > 0) { hurry = rush = 1.9; return; } // already on its way: go faster
    if (clock < T.land + .12) { queued = true; return; } // the seed has to land first, the press is kept
    queued = false; tapAt = clock; lt0 = lightAt(clock, R.palette); rush = 1.35; stopAt = wClock; tD = 1e-4; }
  function paint() { const t = T.done; clock = t; draw({ t, tD: 0, w: t, wc: t, az: az, el: clamp(camEl(t) + elU, .06, 1.25), zoom, stop: 1e9, light: lightAt(9.3, R.palette), dT: t }); }

  function step(dt) {
    now += dt; const busy = drag.on || now - lastTouch < 1.6, inHold = tD === 0 && clock > 9.4 && clock < T.dissolve - .1; const slow = drag.on && inHold ? .12 : 1, end = T.loop - T.dissolve; // while a finger turns the finished island, its day waits
    wClock += dt; cloudClock += dt;
    if (tapAt >= 0) { tD += dt * rush; } else { clock += dt * slow * hurry; if (queued && tD === 0) { if (clock >= T.land + .12) renew(); } else if (tD === 0 && clock >= T.land && btn.classList.contains('busy')) btn.classList.remove('busy'); tD = Math.max(0, clock - T.dissolve); if (tD > 0 && stopAt > 1e8) stopAt = wClock; }
    if (tD >= end) swap();
    const target = tapAt >= 0 ? Math.max(clock, lerp(clock, T.loop, smooth(0, end, tD))) : clock; camT = tapAt >= 0 ? target : clock;
    if (!drag.on) { const auto = busy ? 0 : smooth(1.6, 3.2, now - lastTouch); const s = Math.min(clock + tD * (tapAt >= 0 ? 1 : 0), 16); az += azV * dt + (orbit(s + .01) - orbit(s)) / .01 * dt * auto;
      if (tD > 0 && !busy) { const e = orbit(tapAt >= 0 ? 0 : clock) - az, d = Math.atan2(Math.sin(e), Math.cos(e)); az += d * Math.min(1, dt * 2.6 / ((end - tD) / Math.max(rush, hurry) + .12)); } // each island opens from the side it was laid out for
      azV *= Math.exp(-dt * 2.6); }
    zoom += (zoomT - zoom) * (1 - Math.exp(-dt * 10)); if (U.uRip.value.w > 0) { U.uRip.value.w += dt; if (U.uRip.value.w > 3) U.uRip.value.w = 0; }
  }
  const lightNow = () => { if (tapAt < 0) return skyTo(clock, tD, R.palette, next.palette); return mixLight(lt0, lightAt(16, next.palette), smooth(.2, T.loop - T.dissolve - .1, tD)); };
  const frame = () => { const dT = camT; draw({ t: clock, tD, w: wClock, wc: cloudClock, az, el: clamp(camEl(dT) + elU, .06, 1.25), zoom, stop: stopAt, light: lightNow(), dT }); };

  // input: one finger turns, two fingers zoom, a tap sends a ripple through the ground
  const drag = { on: false, id: -1, x: 0, y: 0, x0: 0, y0: 0, t0: 0, pts: new Map(), pinch: 0 };
  const touchMode = () => { canvas.style.touchAction = scrolls() ? 'pan-y' : 'none'; };
  canvas.addEventListener('pointerdown', (e) => { drag.pts.set(e.pointerId, [e.clientX, e.clientY]); canvas.setPointerCapture?.(e.pointerId); if (drag.pts.size === 1) Object.assign(drag, { on: true, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t0: performance.now() }); else { const p = [...drag.pts.values()]; drag.pinch = Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]); drag.t0 = 0; } azV = 0; engaged = true; });
  let moved = 0, engaged = false;
  canvas.addEventListener('pointermove', (e) => { if (!drag.pts.has(e.pointerId)) return; const old = drag.pts.get(e.pointerId); drag.pts.set(e.pointerId, [e.clientX, e.clientY]);
    if (drag.pts.size >= 2) { const p = [...drag.pts.values()], d = Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]); if (drag.pinch > 0) zoomT = clamp(zoomT * drag.pinch / d, .45, 1.35); drag.pinch = d; lastTouch = now; if (calm.matches) { zoom = zoomT; paint(); } return; }
    const k = 5.2 / Math.max(320, Math.min(root.clientWidth, 900)), dx = e.clientX - old[0], dy = e.clientY - old[1]; az += dx * k; const dt = Math.max(4, e.timeStamp - moved) / 1000; moved = e.timeStamp; azV = lerp(azV, dx * k / dt, .35); elU = clamp(elU + dy * k * .7, -.34, .62); lastTouch = now; if (calm.matches) paint(); });
  const up = (e) => { if (!drag.pts.delete(e.pointerId)) return; drag.pinch = 0; if (drag.pts.size) return; drag.on = false; lastTouch = now; azV = clamp(azV, -5, 5); if (e.timeStamp - moved > 90) azV = 0;
    if (e.type === 'pointerup' && performance.now() - drag.t0 < 260 && Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0) < 9) { const b = canvas.getBoundingClientRect(), n = new THREE.Vector3((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2, .5).unproject(cam).sub(eye).normalize(), k = (3 - eye.y) / n.y, x = eye.x + n.x * k, z = eye.z + n.z * k; if (k > 0 && Math.hypot(x, z) < 34) U.uRip.value.set(x, 3, z, .001); lastTouch = -9; } };
  for (const n of ['pointerup', 'pointercancel']) canvas.addEventListener(n, up);
  canvas.addEventListener('pointerleave', () => { if (!drag.on) engaged = false; });
  canvas.addEventListener('wheel', (e) => { if (scrolls() && !e.ctrlKey && !engaged) return; e.preventDefault(); zoomT = clamp(zoomT * Math.exp(clamp(e.deltaY, -60, 60) * (e.ctrlKey ? .012 : .0022)), .45, 1.35); if (calm.matches) { zoom = zoomT; paint(); } }, { passive: false });
  canvas.addEventListener('keydown', (e) => { const k = { ArrowLeft: -.18, ArrowRight: .18 }[e.key]; if (k) { az += k; lastTouch = now; e.preventDefault(); if (calm.matches) paint(); } });
  btn.addEventListener('click', renew);

  // run only while visible
  let raf = 0, last = 0, on = true, lost = false, slowN = 0, cap = 2;
  const fullRes = () => { slowN = 0; if (cap < 2) { cap = 2; fit(); } };
  const fit = () => { const w = root.clientWidth, h = root.clientHeight; if (w && h) size(w, h, Math.min(devicePixelRatio || 1, cap)); touchMode(); if (calm.matches && R) paint(); };
  const tickF = (ms) => { raf = 0; if (held) return; const dt = Math.min(.05, (ms - last) / 1000 || .016); last = ms; fps = lerp(fps, 1 / Math.max(.001, dt), .05);
    // Lower the resolution only when frames are clearly slower than 30 a second. A steady 30 is the browser saving power, not a slow phone.
    if (dt > .042) slowN++; else slowN = Math.max(0, slowN - 2); if (slowN > 60 && cap > 1.5) { cap = Math.max(1.5, cap - .25); slowN = 0; fit(); }
    step(dt); frame(); if (clock > 2) work(3); go(); };
  const go = () => { if (!raf && on && !lost && !document.hidden && !calm.matches && !held) raf = requestAnimationFrame(tickF); }, wake = () => { last = performance.now(); if (calm.matches) paint(); else go(); };
  new IntersectionObserver((e) => { on = e[e.length - 1].isIntersecting; if (on) wake(); else { cancelAnimationFrame(raf); raf = 0; } }, { threshold: .02 }).observe(root);
  document.addEventListener('visibilitychange', () => { if (document.hidden) { cancelAnimationFrame(raf); raf = 0; } else { fullRes(); wake(); } });
  canvas.addEventListener('pointerdown', fullRes, { once: true });
  canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); lost = true; cancelAnimationFrame(raf); raf = 0; root.classList.remove('live'); });
  canvas.addEventListener('webglcontextrestored', () => { lost = false; root.classList.add('live'); for (const k in MS) for (const a in MS[k].at) { MS[k].at[a].clearUpdateRanges(); MS[k].at[a].needsUpdate = true; } wake(); });
  calm.addEventListener?.('change', () => { if (!calm.matches) { clock = T.life; wClock = clock; } wake(); });
  new ResizeObserver(fit).observe(root);

  useWorld(world(cur)); label(); prepare(); fit(); if (calm.matches) { az = orbit(9.6); while (!next.done) work(1e9, true); paint(); } root.classList.add('live'); wake(); return true;
}

let ok = false; try { ok = start(); } catch (e) { console.warn('island: showing the still image,', e.message); }
if (!ok) root.classList.add('still');
