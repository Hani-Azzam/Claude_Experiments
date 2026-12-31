// The living: sheep, gulls, mill sails and the old round clouds, posed as whole objects.
import { OB, objects } from './island/world.js';
import { K, HITS, END, world, WB, W2, W0, uTB } from './timeline.js';
import { NOBJ } from './shaders.js';
import { curve, clamp, smooth, lerp, add, sub, mul, mad, norm, cross, len, mix, qAxis, qMul, qSlerp, qId } from './math.js';
const STEP = .78, F = (x, k) => (x > 0 ? 1 - Math.exp(-k * x) : 0), yawQ = (a) => [0, Math.sin(a / 2), 0, Math.cos(a / 2)];
export const SWAP = K.slam + .06; // the new island takes over in the flash of the last blow. Both stand in the same place in the same colours
export const NATIVE = 10.4; // the finished moment of the generator's own day
// Three places on the new island where a sheep can stand, apart from each other and in full view of the last camera.
export function homes(RB, c) { const V = RB.V, top = new Map(), solid = new Set(), wet = new Set(), k2 = (x, z) => x + ',' + z, k3 = (x, y, z) => x + ',' + y + ',' + z;
  for (let i = 0; i < V.n; i++) { const st = V.style[i], x = V.x[i], y = V.y[i], z = V.z[i]; if (st === 5) continue; if (st === 3) wet.add(k2(x, z)); if (V.grp[i] === 0 && (st === 0 || st === 13)) top.set(k2(x, z), Math.max(top.get(k2(x, z)) ?? -99, y)); solid.add(k3(x, y, z)); }
  const scr = (p) => { const d = sub(p, c.tgt); return [d[0] * c.right[0] + d[1] * c.right[1] + d[2] * c.right[2], d[0] * c.up[0] + d[1] * c.up[1] + d[2] * c.up[2]]; };
  const seen = (p) => { let n = 0; for (const u of [0, 1.5, 3, 4.5]) for (const s of [-1.5, 0, 1.5]) { let hit = 0; for (let k = 2; k < 50 && !hit; k++) { const q = add(add(p, [0, u, 0]), add(mul(c.dir, k), mul(c.right, s))); if (solid.has(k3(...q.map(Math.round)))) hit = 1; } n += 1 - hit; } return n / 12; };
  const all = []; for (const [k, y] of top) { const [x, z] = k.split(',').map(Number); let ok = true; for (let a = -3; a <= 3 && ok; a++) for (let b = -3; b <= 3 && ok; b++) { const r = Math.hypot(a, b); if (r > 3.2) continue; const t = top.get(k2(x + a, z + b)) ?? -99; if (r < 1.6 ? t !== y || wet.has(k2(x + a, z + b)) : t > y) ok = false; for (let u = 1; u < 7 && ok; u++) if (solid.has(k3(x + a, y + u, z + b))) ok = false; } if (ok) { const p = [x, y + 1, z], v = seen(p); if (v > .75) all.push({ p, v, s: scr(p) }); } }
  const out = []; for (let i = 0; i < 3 && all.length; i++) { let best = all[0], bs = -1e9; for (const o of all) { let g = 14; for (const q of out) g = Math.min(g, Math.hypot(o.s[0] - q.s[0], (o.s[1] - q.s[1]) * 1.3)); const s = g * 1.4 - Math.abs(o.s[0]) * .12 - o.s[1] * .2 + o.v * 12 - (g < 7 ? 50 : 0); if (s > bs) { bs = s; best = o; } } out.push(best); } return out.map((o) => o.p); }
export function makeActors(RA, RB, cam, E) {
  const A = new Float32Array(NOBJ * 4), B = new Float32Array(NOBJ * 4), Q = new Float32Array(NOBJ * 4);
  // each sheep stops at the end of a hop when it looks up
  const wStop = RA.sheep.map((s, i) => { const off = s.t0 + .3 + i * .25, q = (NATIVE + world(K.look + i * .12) - off) / STEP; return Math.ceil(q) * STEP + off - .001; });
  const tBub = RA.sheep.map((_, i) => K.clouds + 1.75 + i * .26), hops = [[K.tremble + .55, 0], [K.tremble + .9, 1], [K.tremble + 1.35, 2], [K.tremble + 1.9, 0], [K.tremble + 2.1, 1]];
  const homeB = RB.sheep.map((s) => s.path[0]), nS = RA.sheep.length;
  const finalSpots = RA.sheep.map((_, i) => homeB[i % homeB.length] && (i < homeB.length ? homeB[i] : null));
  const tDown = RA.sheep.map((_, i) => K.sheep + i * .5), away = [[-1, .35], [.75, .5], [.15, .8]];
  // where a bubble hangs in the picture: right, up (share of the frame), distance (share of the camera's own)
  const hang = [curve([[24, [-.55, -.45, .55]], [27, [-.62, -.40, .52]], [31, [-.50, -.62, .5]], [35, [-.62, -.52, .54]], [K.pull + 1, [-.74, -.66, .62]], [K.slam, [-.76, -.72, .72]], [54.6, [-.55, .30, .80]]]), curve([[24, [.7, .5, .7]], [28, [.62, .55, .66]], [35, [.66, .40, .7]], [K.pull + 1, [.76, .62, .8]], [K.slam, [.80, .66, .86]], [55, [.72, .50, .9]]]), curve([[24, [-.2, .8, .9]], [28, [-.35, .74, .84]], [35, [-.58, .66, .82]], [K.pull + 1, [-.74, .74, .9]], [K.slam, [-.72, .80, .95]], [55.5, [.30, .74, .95]]])];
  const Rt = Math.PI / 2; const at = (c, s) => { const w = c.W, d = c.d; return add(add(mad(c.eye, c.dir, -d * s[2]), mul(c.right, s[0] * w * s[2])), mul(c.up, s[1] * w / (9 / 16) * s[2])); };
  const heroP = (() => { const t = K.slow0 + 1.15, c = cam(t); return { t, p: at(c, [-.42, -.34, .30]) }; })();
  const tmpA = new Float32Array(NOBJ * 4), tmpB = new Float32Array(NOBJ * 4);
  function sheep(t, w) { const res = []; const tau = w - WB, c = cam(t);
    for (let i = 0; i < nS; i++) { const j = OB.sheep + i, o = { bub: 0, q: null, s: .92, sq: 1, dip: 0, vis: 1 };
      objects(RA, NATIVE, Math.min(NATIVE + w, wStop[i]), 0, 0, RA.waterDir, tmpA, tmpB, 0); let p = [tmpA[j * 4], tmpA[j * 4 + 1], tmpA[j * 4 + 2]], yaw = tmpB[j * 4]; o.sq = tmpB[j * 4 + 2]; o.dip = tmpB[j * 4 + 3];
      const up = smooth(K.look + i * .12, K.look + .5 + i * .12, t); o.dip = lerp(o.dip, -.42 - .06 * Math.sin(t * 5 + i), up); yaw += up * Math.atan2(Math.sin(Math.atan2(c.dir[0], c.dir[2]) + [-.5, .3, .8][i] - yaw), Math.cos(Math.atan2(c.dir[0], c.dir[2]) + [-.5, .3, .8][i] - yaw)) * .8;
      for (const [h, k] of hops) if (k === i) { const s = (t - h) / .36; if (s > 0 && s < 1) { p[1] += Math.sin(s * Math.PI) * 1.5; } else if (s >= 1 && s < 2) o.sq = 1 - .2 * Math.exp(-(s - 1) * 6); }
      let q = yawQ(yaw); const b0 = tBub[i];
      if (t > b0 - .15) { const s = Math.max(0, w - world(b0)), pop = clamp((t - b0 + .15) / .35); o.bub = 4.5 * (1 + 2.6 * (pop - 1) ** 3 + 1.6 * (pop - 1) ** 2) * (1 + .03 * Math.sin(t * 6 + i)); const rise = (9 * smooth(0, .9, s) + 3 * s) * [1, 1.1, .5][i], out = [[-7.5, -5, 7][i] * s, 0, 0]; let P = add(add(p, [0, rise, 0]), mul(c.right, 0)); P = add(P, mul(camR0.right, out[0]));
        if (tau > 0) { const f = F(tau, .5), base = P, V = i === 0 ? mul(sub(heroP.p, base), 1 / F(world(heroP.t) - WB, .5)) : add(mul(camR0.right, away[i][0] * 62), add([0, away[i][1] * 60, 0], mul(camR0.dir, [0, 26, 12][i]))); P = mad(base, V, f); }
        const k = smooth(K.second - 1.4 + (i ? .8 : 0), K.second + 2.2, t); if (k > 0) P = mix(P, at(c, hang[i](t)), k); q = qMul(qAxis(norm([.3, .2 + i * .1, 1]), (tau > 0 ? 1.5 * F(tau, .4) + .16 * Math.max(0, t - K.second) : 0) * (i % 2 ? -1 : 1) + Math.sin(t * .7 + i) * .12), q); o.dip = -.2;
        // home again
        const home = finalSpots[i], td = tDown[i]; if (home && t > td - 3.4) { const u = clamp((t - td + 3.4) / 3.4), v = u * u * (3 - 2 * u), hov = add(home, [0, 3.2, 0]); const from = P, arc = add(hov, [0, 16, 0]); P = add(mul(add(mul(from, 1 - v), mul(arc, v)), 1 - v), mul(add(mul(arc, 1 - v), mul(hov, v)), v)); const face = Math.atan2(c.dir[0], c.dir[2]) + [-.55, .5, .1][i]; q = qSlerp(q, yawQ(face), smooth(.35, .95, u));
          if (t >= td) { o.bub = t < td + .08 ? 4.5 * (1 + (t - td) * 5) : 0; o.popT = t - td; const s = t - td; let y = 3.2 - 22 * s * s; o.sq = 1; const t1 = Math.sqrt(3.2 / 22); if (s > t1) { const a = s - t1; y = 0; if (a < .5) { y = Math.sin(a / .5 * Math.PI) * 2.2; } else if (a < .85) y = Math.sin((a - .5) / .35 * Math.PI) * .9; o.sq = 1 - .22 * Math.exp(-a * 9) - (a > .5 ? .2 * Math.exp(-(a - .5) * 10) : 0); const g = smooth(1.3, 1.6, a) * (1 - smooth(2.2, 2.45, a) * (i === 0 ? 1 : 0)); o.dip = g * (1 + .1 * Math.sin(t * 15)); } P = [home[0], home[1] + y, home[2]]; q = yawQ(face); } }
        else if (!home && t > K.water) { o.vis = 1 - smooth(K.water, K.grow, t); }
        o.c = add(P, [0, 2.4 * o.s, 0]); p = P; if (o.bub > 0) { const off = qRotY(q, 2.3 * o.s); p = sub(o.c, off); } }
      o.p = p; o.q = q; res.push(o); }
    return res; }
  const qRotY = (q, k) => { const [x, y, z, w] = q; return [k * 2 * (x * y - w * z), k * (1 - 2 * (x * x + z * z)), k * 2 * (y * z + w * x)]; };
  const camR0 = cam(K.blast);
  function fill(which, t, sh) { const RR = which === 'A' ? RA : RB, w = world(t), first = which === 'A', wN = first ? NATIVE + w : t - 47.6 + (K.slam - 50); const cz = cam(t).az - RR.waterDir;
    objects(RR, first ? NATIVE : 10.4, wN, 0, first ? 10 + w * .6 : 4 + t * .5, RR.waterDir, A, B, cz); B[OB.seed * 4] = 0; A[OB.seed * 4 + 3] = 0;
    for (let i = 0; i < NOBJ; i++) Q.set(qMul(yawQ(B[i * 4]), qAxis([0, 0, 1], B[i * 4 + 1])), i * 4);
    for (let i = 0; i < 3; i++) { const j = OB.sheep + i, o = sh[i]; if (!o || (first ? t >= SWAP : t < SWAP) || o.vis < .01) { A[j * 4 + 3] = 0; continue; } A.set([o.p[0], o.p[1], o.p[2], o.s * o.vis], j * 4); B.set([0, 0, o.sq, o.dip], j * 4); Q.set(o.q, j * 4); }
    for (let i = 0; i < 3; i++) { const j = OB.birds + i, s = Math.max(0, t - K.hush - i * .22), P = [A[j * 4], A[j * 4 + 1], A[j * 4 + 2]]; if (!first) { if (t < K.grow + 3) A[j * 4 + 3] = 0; continue; } if (t > K.contact) { A[j * 4 + 3] = 0; continue; } if (s > 0) { const o = norm([camFlee[0] + (i - 1) * .25, 0, camFlee[2] + (i - 1) * .2]), k = s * s / (s + .6), p = add(P, add(mul(o, 24 * k), [0, 7.5 * k, 0])); A.set(p, j * 4); const y = Math.atan2(o[0], o[2]); Q.set(qSlerp([Q[j * 4], Q[j * 4 + 1], Q[j * 4 + 2], Q[j * 4 + 3]], qMul(yawQ(y), qAxis([1, 0, 0], -.22)), smooth(0, .7, s)), j * 4); B[j * 4 + 3] = .3 + Math.sin(w * 17 + i * 1.7) * 1.05; if (s > 4.5) A[j * 4 + 3] = 0; } }
    const tau = w - WB; for (let i = 0; i < 6; i++) { const j = OB.clouds + i; if (first) { if (tau > 0) { const p = [A[j * 4], A[j * 4 + 1], A[j * 4 + 2]], e = F(tau - .2, 1.6); A.set(add(p, mul(norm(sub(p, E)), 90 * e)), j * 4); A[j * 4 + 3] *= 1 - smooth(.1, 1.1, tau); } } else A[j * 4 + 3] *= smooth(K.water + i * .3, K.water + 2.4 + i * .3, t); }
    if (first && RA.hub) { const j = OB.sails, h = [RA.hub.x, RA.hub.y, RA.hub.z]; if (t > K.contact) { const f = F(tau, .42), spinS = 1.2 * w; let p = mad(h, sailV, f), q = qMul(qAxis(sailAx, 1.5 * F(tau, .3) * 2.2), [Q[j * 4], Q[j * 4 + 1], Q[j * 4 + 2], Q[j * 4 + 3]]); const cr = smooth(0, .08, w - W0); p = add(p, mul(sailPush, cr)); A.set(p, j * 4); Q.set(q, j * 4); A[j * 4 + 3] = 1 - smooth(K.second + .4, K.second + 2.6, t); } }
    return { A, B, Q }; }
  const c9 = cam(K.hush + .5), camFlee = norm(add(mul(c9.right, -1), mul(c9.dir, -.35))); const hub = RA.hub ? [RA.hub.x, RA.hub.y, RA.hub.z] : [0, 0, 0];
  const sailT = K.slow0 + 2.1, sailP = at(cam(sailT), [.40, .40, .36]), sailV = mul(sub(sailP, hub), 1 / F(world(sailT) - WB, .42)), sailAx = norm([.6, .4, .5]), fz = RA.hub ? [Math.sin(RA.hub.rot * Rt), 0, Math.cos(RA.hub.rot * Rt)] : [0, 0, 1], sailPush = add(mul(fz, 1.5), [0, -.8, 0]);
  return { sheep, fill, tBub, hops, tDown, finalSpots, at, heroP, sailT, sailP };
}
