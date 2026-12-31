// Vectors are plain arrays, turns are quaternions [x, y, z, w].
export { mulberry, hash3, noise3, clamp, smooth, lerp } from './island/rng.js';
import { clamp, lerp } from './island/rng.js';
export const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
export const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = (a) => Math.hypot(a[0], a[1], a[2]), norm = (a) => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
export const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], mix = (a, b, k) => a.map((v, i) => lerp(v, b[i], k)), mad = (a, b, k) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
export const qId = [0, 0, 0, 1], qAxis = (n, a) => { const s = Math.sin(a / 2); return [n[0] * s, n[1] * s, n[2] * s, Math.cos(a / 2)]; };
export const qMul = (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
export const qRot = (q, v) => { const [x, y, z, w] = q, tx = 2 * (y * v[2] - z * v[1]), ty = 2 * (z * v[0] - x * v[2]), tz = 2 * (x * v[1] - y * v[0]); return [v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx]; };
export const qSlerp = (a, b, t) => { let d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3], s = 1; if (d < 0) { d = -d; s = -1; } let u = 1 - t, v = t; if (d < .9995) { const o = Math.acos(d), n = Math.sin(o); u = Math.sin(u * o) / n; v = Math.sin(v * o) / n; } v *= s; const q = [a[0] * u + b[0] * v, a[1] * u + b[1] * v, a[2] * u + b[2] * v, a[3] * u + b[3] * v], l = Math.hypot(...q); return [q[0] / l, q[1] / l, q[2] / l, q[3] / l]; };
export const ball = (R) => { const u = R() * 2 - 1, a = R() * 6.28318, s = Math.sqrt(1 - u * u); return [s * Math.cos(a), u, s * Math.sin(a)]; };
export const easeOut = (x, p = 3) => 1 - (1 - clamp(x)) ** p, easeIn = (x, p = 3) => clamp(x) ** p;
// Smooth curve through keys [time, value]. It never overshoots a key, and repeated values hold still.
export function curve(keys) {
  const n = keys.length, x = keys.map((k) => k[0]), vec = Array.isArray(keys[0][1]), dim = vec ? keys[0][1].length : 1, out = [];
  for (let c = 0; c < dim; c++) { const y = keys.map((k) => (vec ? k[1][c] : k[1])), d = [], m = []; for (let i = 0; i < n - 1; i++) d.push((y[i + 1] - y[i]) / (x[i + 1] - x[i]));
    for (let i = 0; i < n; i++) { if (i === 0 || i === n - 1) { m.push(0); continue; } const a = d[i - 1], b = d[i]; if (a * b <= 0) { m.push(0); continue; } const h0 = x[i] - x[i - 1], h1 = x[i + 1] - x[i], w1 = 2 * h1 + h0, w2 = h1 + 2 * h0; m.push((w1 + w2) / (w1 / a + w2 / b)); } out.push({ y, m }); }
  return (t) => { let i = 0; if (t <= x[0]) return keys[0][1]; if (t >= x[n - 1]) return keys[n - 1][1]; while (t > x[i + 1]) i++; const h = x[i + 1] - x[i], s = (t - x[i]) / h, s2 = s * s, s3 = s2 * s; const r = out.map(({ y, m }) => (2 * s3 - 3 * s2 + 1) * y[i] + (s3 - 2 * s2 + s) * h * m[i] + (-2 * s3 + 3 * s2) * y[i + 1] + (s3 - s2) * h * m[i + 1]); return vec ? r : r[0]; };
}
