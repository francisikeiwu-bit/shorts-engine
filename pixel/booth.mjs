// A tropical club booth, 760 x 400: palm-leaf wall, a neon flamingo, a rose velvet sofa, a gold lamp, lights that run with the beat, people dancing behind a low wall.
import { Buf, clamp, lerp, smooth, noise, TAU } from './lib.mjs';
import { canvas, floor, W, H, FLOOR } from './sets.mjs';
import { figure, headPoint, POSE } from './cast.mjs';
import { holding, item, sparkle } from './props.mjs';
import { topple } from './topple.mjs';

const b = new Buf(W, H), still = {}, PINK = [255, 96, 186], MINT = [90, 240, 200], SUN = [255, 190, 90];
/** One palm leaf: a bent spine with blades on both sides. */
const leaf = (put, x0, y0, a, n, c) => { for (let k = 0; k < n; k++) { const q = k / n, A = a + 0.9 * q * Math.sign(Math.cos(a) || 1), x = x0 + Math.cos(a) * k + 10 * q * q, y = y0 + Math.sin(a) * k + 26 * q * q, w = 15 * Math.sin(Math.PI * Math.min(1, q * 1.05)) ** 0.7; for (let s = -w; s <= w; s++) { if (k % 5 === 0 && Math.abs(s) > 3) continue; put(Math.round(x - Math.sin(A) * s + Math.abs(s) * 0.5 * Math.cos(a)), Math.round(y + Math.cos(A) * s * 0.8), c.map((v) => v * (Math.abs(s) < 1 ? 1.5 : 0.8 + 0.4 * q))); } } };
const base = () => (still.a ??= canvas('dusk', [470, 90], ({ put, box, disc }) => {
  for (let y = 0; y < FLOOR; y++) for (let x = 0; x < W; x++) put(x, y, [0.3, 0.12, 0.34], (noise(x * 0.05, y * 0.05) - 0.5) * 0.16);
  const safe = (x, y, c) => { if (x >= 0 && x < W && y >= 0 && y < FLOOR) put(x, y, c); };
  for (let i = 0; i < 34; i++) { const x = (i * 137) % 800 - 20, y = (i * 71) % 250, a = -2.6 + noise(i, 3) * 5; leaf(safe, x, y, a, 64, [[0.16, 0.5, 0.44], [0.12, 0.38, 0.42], [0.26, 0.56, 0.4]][i % 3]); }
  floor(put, [0.3, 0.16, 0.3]);
  box(20, 176, 176, 130, [0.16, 0.08, 0.2]); // the way out to the dance floor
  box(12, 168, 192, 9, [0.9, 0.66, 0.3]); box(12, 176, 9, 130, [0.9, 0.66, 0.3]); box(195, 176, 9, 130, [0.9, 0.66, 0.3]);
  for (let i = 0; i < 9; i++) { const x = 232 + i * 32; box(x, 214, 30, 66, [0.86, 0.3, 0.52]); disc(x + 15, 216, 15, 9, [0.92, 0.38, 0.6]); } // shell-backed sofa
  box(226, 272, 300, 34, [0.94, 0.42, 0.62]); box(226, 302, 300, 14, [0.5, 0.16, 0.34]); box(214, 244, 22, 74, [0.84, 0.3, 0.52]); box(516, 244, 22, 74, [0.84, 0.3, 0.52]); for (const x of [224, 522]) box(x, 318, 6, 14, [0.9, 0.66, 0.3]);
  box(626, 268, 120, 8, [0.95, 0.86, 0.8]); box(680, 276, 10, 62, [0.9, 0.66, 0.3]); disc(685, 340, 32, 6, [0.9, 0.66, 0.3]); // marble table
}, { reach: 460, amb: 0.44 }));
/** The neon flamingo. */
function flamingo(t, k, x = 512, y = 92) { const L = (p, c) => { for (let i = 1; i < p.length; i++) { b.line(x + p[i - 1][0], y + p[i - 1][1], x + p[i][0], y + p[i][1], c, k); b.line(x + p[i - 1][0] + 1, y + p[i - 1][1] + 1, x + p[i][0] + 1, y + p[i][1] + 1, c.map((v) => v * 0.7), k); } }; b.glow(x, y, 110, PINK, 0.42 * k, 6);
  const arc = (cx, cy, rx, ry, a0, a1, n = 14) => Array.from({ length: n + 1 }, (_, i) => { const a = lerp(a0, a1, i / n); return [cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]; });
  L([...arc(6, 14, 34, 19, Math.PI, Math.PI * 2.9), [-46, 30]], PINK); L([...arc(-34, -14, 14, 20, 1.2, -0.4), ...arc(-34, -40, 13, 12, 0.6, -3.1)], PINK); L([[-47, -40], [-58, -34], [-54, -28], [-46, -36]], SUN); L([[4, 33], [0, 56], [8, 80]], PINK); L([[14, 33], [30, 52], [6, 58]], PINK); L([[-2, 8], [18, 20], [34, 10]], MINT); }
/** The pink powder: a small bottle with a candy glow. pull 0..1 it rises to [nx, ny] */
function candy(B, x, y, t, pull, nx, ny) { B.glow(x, y, 28, PINK, 0.55, 4); for (let i = 0; i < 32; i++) { const q = (t * 0.9 + i / 32) % 1, X = pull > 0 ? lerp(x, nx, q) + 5 * Math.sin(q * 9 + i) * (1 - q) : x + 10 * Math.sin(q * 5 + i), Y = pull > 0 ? lerp(y, ny, q ** 0.8) : y - 24 * q; B.glow(X, Y, 7, PINK, 0.5 * (pull > 0 ? pull : 0.7), 3); B.rect(Math.round(X), Math.round(Y), 1 + (i % 3 === 0), 1, [255, 214, 240]); } }
const MATE = { baby: 0, size: 1, style: 'short', hair: [0.9, 0.78, 0.5], skin: [0.78, 0.55, 0.42], iris: [0.3, 0.3, 0.2], f: { nose: 0.3, chin: 0.2 }, wide: 1.08, cloth: [0.98, 0.72, 0.24], legs: [0.16, 0.3, 0.42], shoes: [0.95, 0.95, 0.95] };
/** o: sniffAt 0..1 bottle to nose (-1 none), sniff 0..1, face, dance 0..1, sway 0..1 pulled two ways, heat 0..1 flushed light, shake 0..1, fall 0..1, lights 0..1, bags: bottles on the table */
export function booth(look, t, { sniffAt = -1, sniff = 0, face = 'rest', dance = 0, sway = 0, heat = 0, shake = 0, fall = 0, lights = 1, bags = 1, beat = 0 } = {}) {
  b.copy(base()); const p = t * Math.PI * 2 / 0.9375, s = Math.sin(p), light = 'dusk';
  for (let y = 177; y < 305; y++) for (let x = 21; x < 195; x++) { const k = (y - 177) / 128, c = [lerp(120, 40, k), lerp(40, 20, k), lerp(150, 90, k)], r = 0.5 + 0.5 * Math.sin(x * 0.06 - t * 3 + Math.sin(y * 0.05)); b.set(x, y, c.map((v, i) => (v * 0.6 + 70 * r * [1, 0.4, 0.9][i] * (0.5 + 0.5 * beat)) * (0.25 + 0.75 * lights))); }
  for (let i = 0; i < 16; i++) { const x = 30 + ((i * 47) % 158), h = 8 + 3 * noise(i, 3), y = 226 + (i % 3) * 20 - 7 * lights * Math.abs(Math.sin(p / 2 + i)); for (let j = -h | 0; j < 86; j++) for (let q = -18; q < 19; q++) { const d = j < h ? Math.hypot(q, j) / h : Math.abs(q) / (h * (1.2 + 0.4 * smooth(h, h * 2, j))), X = Math.round(x + q), Y = Math.round(y + j); if (d < 1 && X > 20 && X < 195 && Y < 305) b.set(X, Y, d > 0.84 ? [[255, 96, 186], [90, 240, 200], [255, 190, 90]][i % 3].map((v) => v * (0.3 + 0.5 * lights)) : [26, 12, 40]); } }
  flamingo(t, lights * (0.8 + 0.2 * beat) + 0.15);
  for (let i = 0; i < 30; i++) { const x = 8 + i * 26, y = 16 + 12 * Math.abs(Math.sin(i * 0.52)), on = ((Math.floor(t / 0.46875) + i) % 3) === 0; b.rect(x, y, 3, 4, on ? [255, 244, 200] : [150, 110, 90]); if (on) b.glow(x + 1, y + 2, 15, [SUN, PINK, MINT][i % 3], 0.7 * lights, 3); }
  for (const [ox, c] of [[560, MINT], [110, PINK]]) { const a = 1.5 + 0.5 * Math.sin(t * 0.8 + ox); for (let r = 0; r < 330; r++) { const x = ox + Math.cos(a) * r, y = 10 + Math.sin(a) * r, w = r * 0.09; for (let q = -w; q <= w; q += 1.5) b.add(Math.round(x + q), Math.round(y), c, 0.1 * lights * (1 - Math.abs(q) / (w + 1))); } }
  { const j = lights * (1 - shake) * s, call = fall > 0.5; figure(b, MATE, light, t, { x: 548 + 3 * j, y: 354, H: 258, flip: false, face: call || shake > 0.3 ? 'talk' : 'smile', keySide: 1, rot: 0.05 * j + (call ? 0.1 : 0), pose: { ...POSE.stand(t), lean: 0.04 * j, bob: 0.014 * Math.abs(j), arm: call ? [0.7, 0.2] : [0.5 + 0.2 * j, 0.3], fore: call ? [2.5, 0.5] : [1.5, 1.1 + 0.2 * j] } }); }
  for (let i = 0; i < bags; i++) { const x = 640 + i * 24, y = 256; b.glow(x, y, 20, PINK, 0.45, 4); item(b, 'vial', light, x, y, 0, t, { liquid: PINK, fill: i ? 0.25 : 0.8 }); }
  let nose = [452, 180]; const held = sniffAt >= 0 ? holding('vial', sniffAt, { rest: [488, 236], light, t, nose: 1, liquid: PINK, after: (B, at) => candy(B, at.x + 14 * Math.sin(at.a), at.y - 14 * Math.cos(at.a), t, sniff, nose[0], nose[1]) }) : null;
  const d = dance, w = sway * Math.sin(t * 2.1), sh = shake * 2.4 * Math.sin(t * 44), opt = { x: 420 + 6 * s * d + 7 * w + sh, y: 356, H: 262, flip: true, face, keySide: -1, rot: 0.07 * s * d + 0.16 * w - 0.1 * sniff + 0.05 * shake * Math.sin(t * 31), carry: held?.carry, hands: held ? (l, n) => { nose = n; return held.hands(l, n); } : null, pose: { ...POSE.stand(t), lean: 0.03 + 0.06 * s * d + 0.13 * w + 0.12 * shake, bob: 0.022 * Math.abs(s) * d, thigh: [0.05 + 0.22 * Math.max(0, s) * d + 0.1 * w + 0.16 * shake, -0.06 + 0.16 * Math.max(0, -s) * d], shin: [-0.02 - 0.28 * Math.max(0, s) * d - 0.2 * shake, -0.08 - 0.22 * Math.max(0, -s) * d], arm: [0.4 + 0.4 * s * d + 1.5 * d + 0.5 * shake, 0.3 - 0.4 * s * d + 1.5 * d], fore: [1.1 + 0.3 * s * d + 0.9 * d + 0.6 * shake + 0.14 * shake * Math.sin(t * 39), 0.9 + 1.0 * d + 0.5 * shake] } };
  let f, map = (q) => q;
  if (fall > 0) [f, map] = topple(b, (B) => figure(B, look, light, t, { ...opt, x: 420, rot: 0.2, hands: null, carry: null, face: 'shut', pose: { ...opt.pose, lean: 0.12, arm: [0.5, -0.3], fore: [0.9, 0.2], thigh: [lerp(0.35, 0.1, fall), -0.1], shin: [lerp(-0.3, -0.05, fall), -0.2] } }), 1.5 * fall * fall, [420, 352], [lerp(420, 360, fall), lerp(352, 366, fall)]);
  else f = figure(b, look, light, t, opt);
  if (heat > 0) { b.glow(f.head[0], f.head[1] + 20, 120, [255, 70, 50], 0.32 * heat * (0.7 + 0.3 * beat), 6); for (let i = 0; i < 12 * heat; i++) { const q = (t * 0.7 + i / 12) % 1; b.rect(Math.round(f.head[0] - 26 + ((i * 17) % 52)), Math.round(f.head[1] - 20 + 90 * q), 1, 3, [200, 230, 255], 1 - q); } }
  if (lights < 0.9) b.glow(440, 340, 190, [255, 200, 160], 0.26 * (1 - lights), 6);
  const h = map(f.head); return [b, { head: h, hand: held ? [held.at.x, held.at.y] : map(f.hand), nose: headPoint(look, f.pose, -100, 24), chest: map([f.head[0] + 2, f.head[1] + 84]), belly: map([f.head[0] + 4, f.head[1] + 118]), brain: [h[0], h[1] - 14], bag: [604, 250] }];
}
