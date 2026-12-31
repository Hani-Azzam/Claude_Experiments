// The meteor: a knobbly voxel rock with glowing cracks, broken open on one side so that its crystal heart shows.
import { K, world, W0 } from './timeline.js';
import { bakeObject } from './island/world.js';
import { mulberry, hash3, noise3, clamp, smooth, lerp, add, sub, mul, dot, len, norm, qAxis, qRot, ball } from './math.js';
export const GEM = ['#1fa9b8', '#35c9cc', '#6fe9de', '#b9fff0'];
const lin = (h) => [1, 3, 5].map((i) => (parseInt(h.slice(i, i + 2), 16) / 255) ** 2.2); export const GEM_L = GEM.map(lin);
export function makeMeteor(tip, dir, toCam) {
  const R = 8.6, rnd = mulberry(4711), ax = norm([.5, .35, -.8]), spin = .75, c0 = add(tip, mul(dir, R * .86)), V = 58, wh = world(K.hang);
  const open = qRot(qAxis(ax, -spin * (wh - W0)), norm(add(toCam, [0, -.35, 0]))), seeds = Array.from({ length: 25 }, () => mul(ball(rnd), R * (.55 + .5 * rnd())));
  const vox = [], cubes = []; const n = Math.ceil(R * 1.2);
  for (let x = -n; x <= n; x++) for (let y = -n; y <= n; y++) for (let z = -n; z <= n; z++) { const d = Math.hypot(x, y, z), u = d ? [x / d, y / d, z / d] : [0, 1, 0], q = R * (.80 + .42 * noise3(x * .17 + 9, y * .17, z * .17, 8)) - (hash3(x, y, z, 2) > .8 ? .6 : 0); if (d > q || d < 3.7) continue; const o = dot(u, open), cone = Math.acos(clamp(o, -1, 1)); if (cone < .62 + .1 * hash3(x, y, z, 4)) continue;
    let a = 99, b = 99; for (const s of seeds) { const e = Math.hypot(x - s[0], y - s[1], z - s[2]); if (e < a) { b = a; a = e; } else if (e < b) b = e; } const edge = b - a, crack = edge < .62 ? 1 : cone < .80 ? .35 : d < 4.6 ? .6 : 0, k = noise3(x * .4, y * .4, z * .4, 6) * .7 + hash3(x, y, z, 1) * .3, c = ['#3a3040', '#463a48', '#544552', '#65535c'][Math.min(3, Math.floor(k * 4))]; vox.push([x, y, z, parseInt(c.slice(1), 16)]); cubes.push({ p: [x, y, z], crack, h: hash3(x, y, z, 11), front: 0, c: parseInt(c.slice(1), 16) }); }
  bakeObject(vox, true).forEach(([, e0, e1, vis], i) => Object.assign(cubes[i], { e0, e1, vis }));
  const gem = []; for (let x = -4; x <= 4; x++) for (let y = -4; y <= 4; y++) for (let z = -4; z <= 4; z++) if (Math.abs(x) * .9 + Math.abs(y) * .75 + Math.abs(z) * .9 <= 3.3) gem.push({ p: [x, y, z], c: GEM_L[Math.min(3, Math.floor(hash3(x, y, z, 5) * 2.2 + (y + 3) * .3))] });
  const path = (w) => { const x = W0 - w; return add(c0, mul(dir, x > 0 ? V * x + 5 * x * x : V * Math.max(x, -.095))); };
  const pose = (t) => { const w = world(Math.min(t, K.blast)); return { p: path(w), q: qAxis(ax, spin * (w - W0)), s: smooth(K.clouds - 1.2, K.clouds - .15, t) }; };
  const heat = (i, t) => { const c = cubes[i], g = t < K.contact ? 1 : .95, f = .5 + .5 * noise3(c.p[0] * .3 + world(t) * 3, c.p[1] * .3, c.p[2] * .3, 9); return (c.crack * (.36 + .36 * f) + .02 + .05 * c.h * f) * g; };
  return { R, cubes, gem, pose, path, heat, dir, V, c0 };
}
