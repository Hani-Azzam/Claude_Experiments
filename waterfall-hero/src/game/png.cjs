/* reads an 8-bit palette PNG into {w,h,px} and writes RGB PNGs; nothing but node's own zlib */
const zlib = require('zlib'), fs = require('fs');
function read(file) {
  const b = fs.readFileSync(file); let p = 8, w = 0, h = 0, bits = 8, z = [];
  while (p < b.length) { const n = b.readUInt32BE(p), t = b.toString('latin1', p + 4, p + 8), d = b.subarray(p + 8, p + 8 + n); if (t === 'IHDR') { w = d.readUInt32BE(0); h = d.readUInt32BE(4); bits = d[8]; if (d[9] !== 3) throw Error('not indexed: ' + file); } if (t === 'IDAT') z.push(d); p += 12 + n; }
  const raw = zlib.inflateSync(Buffer.concat(z)), row = Math.ceil(w * bits / 8), px = new Uint8Array(w * h); let prev = new Uint8Array(row);
  for (let y = 0, q = 0; y < h; y++) {
    const f = raw[q++], cur = new Uint8Array(raw.subarray(q, q + row)); q += row;
    for (let i = 0; i < row; i++) { const a = i ? cur[i - 1] : 0, u = prev[i], c = i ? prev[i - 1] : 0; let v = 0; if (f === 1) v = a; else if (f === 2) v = u; else if (f === 3) v = (a + u) >> 1; else if (f === 4) { const e = a + u - c, pa = Math.abs(e - a), pb = Math.abs(e - u), pc = Math.abs(e - c); v = pa <= pb && pa <= pc ? a : pb <= pc ? u : c; } cur[i] += v; }
    for (let x = 0; x < w; x++) px[y * w + x] = bits === 8 ? cur[x] : (cur[x * bits >> 3] >> (8 - bits - (x * bits & 7))) & ((1 << bits) - 1);
    prev = cur;
  }
  return { w, h, px };
}
const T = new Uint32Array(256).map((_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
function crc(b) { let c = ~0; for (const v of b) c = T[(c ^ v) & 255] ^ (c >>> 8); return ~c >>> 0; }
function writeRGB(file, w, h, rgb) {
  const raw = Buffer.alloc((w * 3 + 1) * h); for (let y = 0; y < h; y++) Buffer.from(rgb.buffer, rgb.byteOffset + y * w * 3, w * 3).copy(raw, y * (w * 3 + 1) + 1);
  const ch = (t, d) => { const o = Buffer.alloc(12 + d.length); o.writeUInt32BE(d.length, 0); o.write(t, 4, 'latin1'); d.copy(o, 8); o.writeUInt32BE(crc(o.subarray(4, 8 + d.length)), 8 + d.length); return o; };
  const ih = Buffer.alloc(13); ih.writeUInt32BE(w, 0); ih.writeUInt32BE(h, 4); ih[8] = 8; ih[9] = 2;
  fs.writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), ch('IHDR', ih), ch('IDAT', zlib.deflateSync(raw, { level: 6 })), ch('IEND', Buffer.alloc(0))]));
}
module.exports = { read, writeRGB };
