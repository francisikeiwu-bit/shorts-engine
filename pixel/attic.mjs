// A small attic room on a Sunday night, 760 x 400: a slanted window, a low bed, a clock that will not stop, tomorrow's shirt on its hanger, and the thoughts that go round over the pillow.
import { Buf, clamp, lerp, smooth, noise, text, textW, TAU } from './lib.mjs';
import { canvas, floor, W, H, FLOOR } from './sets.mjs';
import { figure, POSE } from './cast.mjs';
import { topple } from './topple.mjs';

const b = new Buf(W, H), still = {}, BED = 282;
const base = () => (still.a ??= canvas('night', [300, 90], ({ put, box, disc }) => {
  for (let y = 0; y < FLOOR; y++) for (let x = 0; x < W; x++) { const s = y < 150 - (x - 380) * 0.2; put(x, y, s ? (Math.floor(y / 17 + x * 0.012) % 2 ? [0.62, 0.52, 0.5] : [0.56, 0.47, 0.46]) : [0.36, 0.46, 0.62], (noise(x * 0.06, y * 0.4) - 0.5) * 0.14 + (s && Math.abs(((y + x * 0.2) % 17)) < 1 ? -0.3 : 0)); } floor(put, [0.46, 0.34, 0.3]);
  box(268, 34, 132, 104, [0.86, 0.84, 0.86]); // skylight frame
  box(252, 214, 14, 110, [0.62, 0.42, 0.3], { wood: 1 }); box(606, 246, 12, 78, [0.62, 0.42, 0.3], { wood: 1 }); box(262, 292, 348, 26, [0.52, 0.34, 0.25], { wood: 1 }); box(264, 270, 344, 24, [0.86, 0.86, 0.94]); disc(304, 266, 38, 13, [0.96, 0.95, 1]);
  box(184, 264, 58, 7, [0.66, 0.46, 0.32], { wood: 1 }); box(190, 271, 46, 48, [0.52, 0.35, 0.26], { wood: 1 }); disc(213, 286, 3, 3, [0.9, 0.76, 0.4]);
  box(560, 66, 150, 5, [0.66, 0.46, 0.32]); for (let i = 0; i < 26; i++) { box(631 + i, 80 + i * 0.5, 2, 2, [0.9, 0.8, 0.6]); box(631 - i, 80 + i * 0.5, 2, 2, [0.9, 0.8, 0.6]); } box(630, 70, 3, 12, [0.8, 0.8, 0.86]);
  box(602, 92, 60, 94, [0.84, 0.9, 1], { f: (i, j) => (Math.abs(i - 30) < 1 ? [0.6, 0.68, 0.84] : Math.abs(i - 30) < 5 && j > 3 && j < 60 ? [0.84, 0.24, 0.3] : [0.84, 0.9, 1]) }); box(588, 94, 16, 64, [0.76, 0.84, 0.98]); box(660, 94, 16, 64, [0.76, 0.84, 0.98]); box(606, 190, 54, 92, [0.24, 0.26, 0.4]); box(632, 212, 3, 70, [0.14, 0.15, 0.26]);
  box(674, 262, 52, 44, [0.5, 0.3, 0.2]); box(690, 254, 20, 9, [0.36, 0.2, 0.14]); // the work bag
  box(70, 176, 70, 130, [0.46, 0.32, 0.26], { wood: 1 }); for (let r = 0; r < 3; r++) for (let i = 0; i < 9; i++) box(76 + i * 6.6, 182 + r * 42, 5.6, 30, [[0.8, 0.3, 0.3], [0.3, 0.6, 0.6], [0.9, 0.7, 0.3], [0.5, 0.4, 0.7]][(i * 3 + r) % 4]);
}, { reach: 330, amb: 0.5 }));
const ICON = [ // what goes round in the head: mail, a clock, a chart that falls, a list, a pair of eyes
  (x, y, c) => { b.rect(x - 13, y - 9, 26, 18, [240, 236, 250]); for (let i = 0; i < 13; i++) { b.rect(x - 13 + i, y - 9 + Math.round(i * 0.7), 2, 2, c); b.rect(x + 12 - i, y - 9 + Math.round(i * 0.7), 2, 2, c); } },
  (x, y, c, t) => { for (let j = -12; j <= 12; j++) for (let i = -12; i <= 12; i++) { const d = Math.hypot(i, j); if (d < 12) b.set(x + i, y + j, d > 9.5 ? c : [244, 240, 250]); } for (let k = 0; k < 8; k++) b.rect(Math.round(x + Math.sin(t * 5) * k), Math.round(y - Math.cos(t * 5) * k), 2, 2, [40, 30, 60]); b.rect(x, y - 1, 6, 2, [40, 30, 60]); },
  (x, y, c) => { b.rect(x - 14, y - 11, 28, 22, [38, 44, 84]); [[-11, -6], [-5, -2], [1, -4], [6, 3], [11, 7]].reduce((p, q) => { b.line(x + p[0], y + p[1], x + q[0], y + q[1], c); b.line(x + p[0], y + p[1] + 1, x + q[0], y + q[1] + 1, c); return q; }); },
  (x, y, c) => { b.rect(x - 10, y - 13, 20, 26, [246, 240, 220]); for (let i = 0; i < 4; i++) { b.rect(x - 7, y - 9 + i * 6, 3, 3, c); b.rect(x - 2, y - 9 + i * 6, 9, 2, [120, 110, 140]); } },
  (x, y, c) => { b.rect(x - 15, y - 9, 30, 18, [60, 66, 110]); b.rect(x - 15, y - 9, 30, 4, c); text(b, '9:00', x - 11, y - 3, [255, 255, 255], 1); }];
/** clock: what it says; think 0..1 thoughts over the pillow; red 0..1 how alarming they are; toss -1..1; breath 0..1 slow breaths drawn; face; cosy 0..1 warm calm light; zzz */
export function attic(look, t, { clock = '11:58', think = 0, red = 0, toss = 0, breath = 0, face = 'rest', cosy = 0, zzz = 0, beat = 0 } = {}) {
  b.copy(base()); for (let y = 42; y < 130; y++) for (let x = 276; x < 392; x++) { const k = (y - 42) / 88; if (Math.abs(x - 334) < 2) continue; b.set(x, y, noise(x * 1.9, y * 2.3) > 0.985 ? [230, 236, 255] : [lerp(14, 40, k), lerp(18, 44, k), lerp(52, 104, k)]); } const mx = 360, my = 68; for (let j = -12; j <= 12; j++) for (let i = -12; i <= 12; i++) if (Math.hypot(i, j) < 11.5 && Math.hypot(i - 5, j - 3) > 9) b.set(mx + i, my + j, [244, 244, 255]); b.glow(mx, my, 44, [150, 180, 255], 0.5, 4);
  for (let y = 130; y < 300; y++) for (let x = 250; x < 620; x++) { const u = x - 290 - (y - 130) * 0.55; if (u > 0 && u < 130 && Math.abs(u - 64) > 3) b.add(x, y, [70, 100, 190], 0.16); }
  const br = 2.2 * Math.sin(t * (breath || zzz ? 1.34 : 2.9)), [f, map] = topple(b, (B) => figure(B, look, 'phone', t, { x: 420, y: 356, H: 262, flip: true, face, keySide: -1, rot: 0.1 + 0.16 * toss, pose: { ...POSE.stand(t), arm: [0.05, 0], fore: [0.1, 0], lean: 0.02 * toss } }), -1.535, [420, 352], [532, 264]);
  const lump = (x) => 238 - 13 * Math.exp(-(((x - 536) / 26) ** 2)) - 6 * Math.exp(-(((x - 440) / 34) ** 2)) + 7 * smooth(346, 322, x) - br * Math.exp(-(((x - 372) / 46) ** 2)) + 3 * Math.sin(x * 0.07 + toss * 2) * (0.5 + Math.abs(toss)) + 30 * smooth(588, 612, x); // the cover
  for (let x = 326; x < 612; x++) { const y0 = lump(x), s = lump(x + 2) - lump(x - 2); for (let y = Math.round(y0); y < 304 + 5 * Math.sin(x * 0.06); y++) { const e = y - y0, c = x < 340 ? [214, 214, 238] : (Math.floor((x + y) / 17) + Math.floor((x - y + 800) / 17)) % 2 ? [66, 88, 150] : [54, 70, 128], k = 0.72 - s * 0.09 + (e < 3 ? 0.35 : 0) - 0.004 * e + 0.1 * Math.sin(x * 0.11 + y * 0.16); b.set(x, y, e < 1.2 ? [16, 14, 36] : c.map((v) => v * k)); } }
  const hot = clock.length > 4; b.rect(190, 240, 50, 24, [18, 16, 28]); b.rect(190, 240, 50, 2, [70, 64, 90]); text(b, clock, 215 - (textW(clock, 1) >> 1), 249, [255, 90, 80], 1); b.glow(215, 252, 46, [255, 60, 60], 0.42 + 0.14 * beat, 4);
  const h = map(f.head);
  if (think > 0) { b.glow(h[0] + 20, 176, 96, [lerp(90, 255, red), lerp(110, 80, red), lerp(230, 70, red)], 0.3 * think, 5); for (let i = 0; i < 3; i++) { const r = 3 + i * 2.4; for (let j = -r; j <= r; j++) for (let k = -r; k <= r; k++) if (Math.hypot(k, j) < r) b.mix(h[0] + 8 + i * 6 + k, h[1] - 30 - i * 13 + j, [210, 214, 244], 0.8 * think); } const n = Math.ceil(5 * think), c = [lerp(110, 250, red), lerp(130, 80, red), lerp(230, 80, red)]; for (let i = 0; i < n; i++) { const a = t * (0.55 + 0.9 * red) + i / 5 * TAU, x = Math.round(h[0] + 24 + 62 * Math.cos(a)), y = Math.round(172 + 25 * Math.sin(a)); b.glow(x, y, 25, c, 0.45, 3); ICON[i](x, y, c, t); } }
  if (breath > 0) for (let i = 0; i < 16; i++) { const q = (t * 0.213 + i / 64) % 1, k = smooth(0.25, 1, q); if (q < 0.25) continue; b.glow(h[0] + 14 + 34 * k + 5 * Math.sin(i * 2), h[1] - 22 - 70 * k, 12 + 8 * k, [130, 220, 220], 0.5 * breath * (1 - k), 3); }
  if (zzz > 0) for (let i = 0; i < 3; i++) { const q = (t * 0.28 + i / 3) % 1; text(b, 'Z', Math.round(h[0] + 16 + 30 * q + 4 * Math.sin(q * 9)), Math.round(h[1] - 32 - 74 * q), [190, 210, 255].map((v) => v * (0.3 + 0.7 * Math.sin(q * Math.PI)) * zzz + 20), 2 + (q > 0.5)); }
  if (cosy) b.glow(400, 230, 210, [80, 130, 190], 0.2 * cosy, 6);
  return [b, { head: [h[0], h[1] - 10], brain: h, chest: [h[0] + 84, 246], belly: [h[0] + 120, 246], clock: [215, 250], think: [h[0] + 24, 172], lying: 1, shirt: [632, 130] }];
}
