// Deterministic randomness and lattice noise. Same numbers in node and in the browser.
export function mulberry(a) {
  a >>>= 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export function hash3(x, y, z, s = 0) {
  let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263) ^ Math.imul(z | 0, 2147483647) ^ Math.imul(s | 0, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h = Math.imul(h ^ (h >>> 16), 2246822519);
  return ((h ^ (h >>> 13)) >>> 0) / 4294967296;
}
const sm = (t) => t * t * (3 - 2 * t);
export function noise3(x, y, z, s = 0) {
  const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z);
  const u = sm(x - X), v = sm(y - Y), w = sm(z - Z);
  const L = (a, b, t) => a + (b - a) * t;
  return L(
    L(L(hash3(X, Y, Z, s), hash3(X + 1, Y, Z, s), u), L(hash3(X, Y + 1, Z, s), hash3(X + 1, Y + 1, Z, s), u), v),
    L(L(hash3(X, Y, Z + 1, s), hash3(X + 1, Y, Z + 1, s), u), L(hash3(X, Y + 1, Z + 1, s), hash3(X + 1, Y + 1, Z + 1, s), u), v), w);
}
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const lerp = (a, b, t) => a + (b - a) * t;
