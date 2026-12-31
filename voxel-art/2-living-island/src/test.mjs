// Robustness sweep: every seed must give one connected island with running water, trees and a building.
import { generateNow, fails, S, GRID } from './generate.js'; import { packWorld, objects, OB } from './world.js';
// Sheep must never stand in something solid or in each other. Samples the scene while they are on show.
function flock(r) { const D = packWorld(r).dyn, A = new Float32Array(68), B = new Float32Array(68); let hit = 0, touch = 0; for (let t = 10; t < 13.5; t += .13) { objects(r, t, t, 0, t, r.waterDir, A, B); const cells = new Map(); for (let i = 0; i < D.n; i++) { const o = D.G[i * 4 + 2]; if (o < OB.sheep || o >= OB.birds || A[o * 4 + 3] < .5) continue; const y = B[o * 4], c = Math.cos(y), s = Math.sin(y), k = A[o * 4 + 3], x = D.A[i * 4] * k, z = D.A[i * 4 + 2] * k, q = [A[o * 4] + c * x + s * z, A[o * 4 + 1] + D.A[i * 4 + 1] * k, A[o * 4 + 2] - s * x + c * z].map(Math.round), key = q.join(); if (cells.has(key) && cells.get(key) !== o) touch++; cells.set(key, o); const a = r.occ[GRID.at(...q)]; if (a && q[1] > A[o * 4 + 1] && r.V.style[a - 1] !== S.DECOR) hit++; } } return hit + touch; }
const N = +(process.argv[2] || 300), st = {}, agg = { shell: [], total: [], trees: [], water: [], sheep: [], lips: [], ms: [], att: 0 }; let bad = 0;
for (let s = 1; s <= N; s++) {
  const t = performance.now(); let r; try { r = generateNow(s); } catch (e) { console.log('FAIL', s, e.message); bad++; continue; }
  agg.ms.push(performance.now() - t); if (r.attempt) agg.att++;
  const V = r.V; let n = 0, start = -1; for (let i = 0; i < r.occ.length; i++) if (r.occ[i]) n++; start = GRID.at(0, 0, 0);
  const seen = new Uint8Array(r.occ.length), q = [start]; seen[start] = 1; let c = 0; const { NX, NZ } = GRID;
  while (q.length) { const i = q.pop(); c++; for (const d of [1, -1, NX, -NX, NX * NZ, -NX * NZ]) if (r.occ[i + d] && !seen[i + d]) { seen[i + d] = 1; q.push(i + d); } }
  // leaves may hang by an edge only, so count disconnected share of the ground separately
  let loose = 0, ground = 0; for (let i = 0; i < r.occ.length; i++) if (r.occ[i] && (V.style[r.occ[i] - 1] === S.TERRAIN || V.style[r.occ[i] - 1] === S.WATER || V.style[r.occ[i] - 1] === S.BUILD)) { ground++; if (!seen[i]) loose++; }
  if (loose || r.treeSpots.length < 4 || r.lips.length < 2 || r.waterCells < 60 || !r.sheep.length || flock(r)) { bad++; console.log('BAD', s, r.palette.id, r.kind, { loose, trees: r.treeSpots.length, lips: r.lips.length, sheep: r.sheep.length, sheepHits: flock(r) }); }
  st[r.palette.id + '/' + r.kind] = (st[r.palette.id + '/' + r.kind] || 0) + 1;
  agg.shell.push(r.shell.length); agg.total.push(r.shell.length + r.core.length); agg.trees.push(r.treeSpots.length); agg.water.push(r.waterCells); agg.sheep.push(r.sheep.length); agg.lips.push(r.lips.length);
}
for (const k of ['shell', 'total', 'trees', 'water', 'sheep', 'lips', 'ms']) { const a = agg[k].sort((x, y) => x - y); console.log(k.padEnd(7), 'min', a[0]?.toFixed(0), 'median', a[a.length >> 1]?.toFixed(0), 'max', a[a.length - 1]?.toFixed(0)); }
console.log('seeds', N, 'bad', bad, 'needed a retry', agg.att); console.log(st);
console.log('retry reasons', fails);
