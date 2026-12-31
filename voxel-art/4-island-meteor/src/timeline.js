// When things happen. Every time is read from ../cues.json, the sheet shared with the sound. The offsets are the moments the
// sheet names inside each act.
import cues from '../cues.json';
import { curve, clamp, smooth, lerp } from './math.js';
import { LIGHT } from './island/palettes.js';
const act = (id) => cues.acts.find((a) => a.id === id);
const omen = act('omen').from, fall = act('fall').from, hit = act('impact').from, after = act('aftermath').from, reform = act('reform').from, birth = act('rebirth').from;
// show: how strongly a hit is drawn. The first, soft ones still have to be seen in a crowded picture
export const HITS = cues.hits.map((h) => ({ ...h, show: Math.max(h.power, .62) })), END = cues.duration, FPS = cues.fps;
export const K = {
  glint: omen, hush: omen + 1, look: omen + 2.5, tremble: omen + 4.5,
  clouds: fall + .6, slowIn: fall + 3, hang: fall + 3.6,
  contact: hit, breath0: hit + .12, blast: hit + .35, slow0: hit + 1.6, slow1: hit + 4.6, second: hit + 5,
  after, beats: [after + 5, after + 7, after + 8.6], pull: reform, slam: HITS[HITS.length - 1].t,
  birth, grass: birth + 1.5, water: birth + 2.5, grow: birth + 3.5, sunrise: birth + 5, sheep: birth + 7, end: cues.duration,
};

// World clock: how fast the world runs against film time. All motion before the reform uses it, so slow motion is one curve.
const speed = curve([[0, 1], [K.slowIn - .1, 1], [K.slowIn + .5, .13], [K.contact - .03, .11], [K.contact, .8], [K.breath0 - .02, .5], [K.breath0 + .03, .03], [K.blast - .01, .03], [K.blast + .01, 1.05], [K.slow0 - .35, .95], [K.slow0 + .1, .17], [K.slow1 - .5, .15], [K.second - .02, .06], [K.second + .02, 1.15], [K.second + 1.4, .95], [K.after, .6], [K.pull - 2, .5], [K.pull, .8], [K.end, 1]]);
const SUB = 600, tab = new Float64Array(Math.ceil(END * SUB) + 2); for (let i = 1; i < tab.length; i++) tab[i] = tab[i - 1] + speed((i - .5) / SUB) / SUB;
export const world = (t) => { const x = clamp(t, 0, END) * SUB, i = Math.floor(x); return lerp(tab[i], tab[i + 1] ?? tab[i], x - i); };
export const W0 = world(K.contact), WB = world(K.blast), W2 = world(K.second);

// Light: colours in sRGB hex, strengths in linear light. Sun az is relative to the camera's own side at that act.
const lin = (h) => [1, 3, 5].map((i) => (parseInt(h.slice(i, i + 2), 16) / 255) ** 2.2), srgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
const L = {
  calm:   { sun: '#ffdcb0', sunI: 1.36, amb: '#b2c2ee', ambI: .68, gnd: '#d8b09a', gndI: .44, sky: ['#7c9fdc', '#ffdcb4'] },
  gold:   { ...LIGHT.gold },
  omen:   { sun: '#ff8a55', sunI: 1.15, amb: '#8f83bd', ambI: .60, gnd: '#c87468', gndI: .42, sky: ['#51508f', '#f08f6c'] },
  dread:  { sun: '#ff6f45', sunI: .62, amb: '#75699f', ambI: .50, gnd: '#a85a58', gndI: .36, sky: ['#2b2a5c', '#c95f52'] },
  held:   { sun: '#ff7a5a', sunI: .22, amb: '#6a5c8c', ambI: .30, gnd: '#8a4648', gndI: .22, sky: ['#15132e', '#74363c'] },
  blast:  { sun: '#ff8a5a', sunI: .34, amb: '#7a6890', ambI: .44, gnd: '#9a5048', gndI: .34, sky: ['#1c1838', '#8a4048'] },
  slow:   { sun: '#ffb08a', sunI: .55, amb: '#6f73a8', ambI: .46, gnd: '#7d4a58', gndI: .32, sky: ['#141636', '#5a3550'] },
  space:  { sun: '#ffb994', sunI: 1.30, amb: '#6675c4', ambI: .58, gnd: '#7a5490', gndI: .42, sky: ['#0c1236', '#6a3d6c'] },
  forge:  { sun: '#e0b8d0', sunI: .85, amb: '#6a70b4', ambI: .48, gnd: '#8a4f62', gndI: .36, sky: ['#10143a', '#54376a'] },
  pre:    { sun: '#ffb9a8', sunI: .80, amb: '#8f97d8', ambI: .66, gnd: '#b9829c', gndI: .46, sky: ['#39488f', '#e09aa6'] },
  rise:   { sun: '#ffc79a', sunI: 1.42, amb: '#aab2e6', ambI: .68, gnd: '#e0a08e', gndI: .46, sky: ['#6f8fd2', '#ffc9ab'] },
  morn:   { sun: '#ffdcb4', sunI: 1.46, amb: '#b4c4f0', ambI: .70, gnd: '#e6b8a4', gndI: .44, sky: ['#79a7e0', '#ffdcc4'] },
};
const seq = [[0, 'calm'], [4, 'calm'], [K.glint, 'gold'], [K.look, 'gold'], [K.tremble, 'omen'], [fall, 'dread'], [K.contact, 'dread'], [K.breath0 + .05, 'held'], [K.blast, 'held'], [K.blast + .12, 'blast'], [K.slow0, 'slow'], [K.slow1, 'slow'], [K.after, 'space'], [K.pull, 'space'], [K.pull + 6, 'forge'], [K.slam, 'forge'], [K.water + .6, 'pre'], [K.sunrise + .4, 'rise'], [K.end - 1.5, 'morn'], [K.end, 'morn']];
const flat = (o) => [...lin(o.sun).map((v) => v * o.sunI), ...lin(o.amb).map((v) => v * o.ambI), ...lin(o.gnd).map((v) => v * o.gndI), ...srgb(o.sky[0]), ...srgb(o.sky[1])];
const lightC = curve(seq.map(([t, n]) => [t, flat(L[n])]));
const sunAng = curve([[0, [0, .36]], [K.glint, [-.10, .30]], [fall, [-.16, .24]], [K.blast, [-.2, .24]], [K.second, [-.1, .5]], [K.after, [0, .34]], [K.pull, [0, .34]], [K.slam - 3, [0, .62]], [K.water, [.06, .16]], [K.sunrise + 1.2, [.1, .38]], [K.end, [.0, .44]]]);
const starC = curve([[0, 0], [K.slow1, 0], [K.second + .9, .55], [K.after + 1, 1], [K.slam, .9], [K.water, .35], [K.sunrise, 0]]);
export function light(t) { const v = lightC(t), [daz, el] = sunAng(t); return { sun: v.slice(0, 3), amb: v.slice(3, 6), gnd: v.slice(6, 9), top: v.slice(9, 12), bot: v.slice(12, 15), daz, el, star: starC(t) }; }

// Generator time of the new island: its own grass, water, trees and house run on this.
export const uTB = curve([[0, 2.62], [K.slam, 2.62], [K.grass, 2.8], [K.water, 4.2], [K.grow, 5.75], [K.grow + 1.45, 8.0], [K.grow + 2.7, 9.6], [K.end, 13]]);
export const uTBinv = (u) => { let a = K.slam, b = K.end; for (let i = 0; i < 30; i++) { const m = (a + b) / 2; if (uTB(m) < u) a = m; else b = m; } return (a + b) / 2; };
export { cues };
