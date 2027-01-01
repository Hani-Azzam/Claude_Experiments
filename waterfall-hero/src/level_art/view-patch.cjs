/* node view-patch.cjs <things-view.js>   small additions to the drawing of water, so that level one's pieces work in it. Old levels look the same.
   LV.falls: { x0, x1, y0, y1, art: 'op_fall', foot: 'op_foot', dim: 1 }   art: this piece instead of the repeating tile, ground stands in front of it; foot: its foam ('' = none); dim: water in the shade, behind fights
   LV.pools: { ..., through: 1 }   the water is seen wherever no ground is painted, also below and in front of a bank whose top lies higher */
const fs = require('fs'), F = process.argv[2]; let s = fs.readFileSync(F, 'utf8'); if (s.includes('artOf')) { console.log('already in'); process.exit(0); }
const put = (a, b) => { if (s.split(a).length !== 2) throw Error('place not found, or found twice: ' + a.slice(0, 80)); s = s.replace(a, () => b); };
put('  /* ---- water ---- */', `  /* ---- water ---- */
  const artOf = f => (LV.falls || [])[P.falls.indexOf(f)] || {};`);
put('const wx = x + camx, col = ((wx % 96) + 96) % 96, s = Math.round(Y.surf(p, wx)) - camy, bed = Math.min(vh, LV.h - camy); if (LV.top && LV.top[wx] < p.y + 2) continue;', 'const wx = x + camx, col = ((wx % 96) + 96) % 96, s = Math.round(Y.surf(p, wx)) - camy, bed = Math.min(vh, LV.h - camy), M = ((LV.pools || LV.water)[P.pools.indexOf(p)] || {}).through ? fx.layers().world.mask : null; if (!M && LV.top && LV.top[wx] < p.y + 2) continue;');
put('for (let y = Math.max(0, s - 1); y < bed; y++) { const wy = y + camy;', 'for (let y = Math.max(0, s - 1); y < bed; y++) { const wy = y + camy; if (M && M[wy * LV.w + wx]) continue;');
put('const p = Y.poolAt((f.x0 + f.x1) / 2);', "const p = Y.poolAt((f.x0 + f.x1) / 2), own = artOf(f), A = own.art && SPR[own.art], AF = A && A.frames[0], AQ = A && A.sheet.px, AW = A && A.sheet.w, M = A ? fx.layers().world.mask : null;");
put('for (let y = Math.max(0, f.y0 - camy); y < Math.min(vh, f.y1 - camy + 2); y++) { const wy = y + camy;', 'for (let y = Math.max(0, f.y0 - camy); y < Math.min(vh, f.y1 - camy + 2); y++) { const wy = y + camy; if (M && M[wy * LV.w + wx]) continue;');
put('const v = Q[(ty + (wy & 127)) * sw + tx + (wx - f.x0) % 48]; if (v !== 255) fb[y * vw + x] = v;', 'let v; if (A) { const i = wx - f.x0 + A.ax, j = wy - f.y0 + A.ay; v = i >= 0 && i < AF[2] && j >= 0 && j < AF[3] ? AQ[(AF[1] + j) * AW + AF[0] + i] : 255; } else v = Q[(ty + (wy & 127)) * sw + tx + (wx - f.x0) % 48]; if (v !== 255) fb[y * vw + x] = own.dim ? DIMW[v] : v;');
put("for (const [n, x, i] of [['fall_edge_l'", "if (!A) for (const [n, x, i] of [['fall_edge_l'");
put("if (open > .3) put('fall_foot',", "if (open > .3 && own.foot !== '') put(own.foot || 'fall_foot',");
// the mask of the ground had holes where ground and backdrop happen to have the same colour; the water would shine through them
put('for (let i = 0; i < mask.length; i++) if (world.px[i] !== behind[i]) mask[i] = 1;', 'const own = blank(); for (const t of LV.terrain) stamp(own, ...t); for (let i = 0; i < mask.length; i++) if (own.px[i] !== 255) mask[i] = 1;');
// a piece named 'gf_sheet_a~dim' in LV.far, terrain or near is stamped in the shade
put('/* the level as one picture, stamped from its pieces when it loads */', `const DIMW = Uint8Array.from({ length: 256 }, (_, i) => i >= 40 && i < 56 ? i + 193 : i >= 233 && i < 249 ? i - 177 : i >= 88 && i < 100 ? i + 145 : i);      // falling water in the shade
/* the level as one picture, stamped from its pieces when it loads */`);
put('const s = SPR[n]; if (!s) return; const f = s.frames[0], Q = s.sheet.px, sw = s.sheet.w; x -= s.ax;', "const dim = n.slice(-4) === '~dim', s = SPR[dim ? n.slice(0, -4) : n]; if (!s) return; const f = s.frames[0], Q = s.sheet.px, sw = s.sheet.w; x -= s.ax;");
put('if (v !== 255) L.px[(y + j) * W + x + i] = v;', 'if (v !== 255) L.px[(y + j) * W + x + i] = dim ? DIMW[v] : v;');
fs.writeFileSync(F, s); console.log('done');
