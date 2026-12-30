// A corner cafe on a wet morning, 760 x 400: brick wall, espresso machine, hanging lamps, a table by the window.
import { Buf, clamp, lerp, smooth, noise, TAU } from './lib.mjs';
import { canvas, floor, windowView, W, H, FLOOR } from './sets.mjs';
import { figure, headPoint, POSE } from './cast.mjs';
import { item, holding } from './props.mjs';

const still = {}, WINDOW = [60, 40, 210, 190], b = new Buf(W, H);
const base = (light) => (still[light] ??= canvas(light, light === 'lamp' ? [380, 120] : [170, 130], ({ put, box, disc }) => {
  for (let y = 0; y < FLOOR; y++) for (let x = 0; x < W; x++) { const r = Math.floor(y / 11), u = (x + (r & 1) * 13) % 26, m = y % 11 < 1 || u < 1, k = 0.8 + 0.35 * noise(Math.floor((x + (r & 1) * 13) / 26) * 3.1 + 7, r * 2.3); put(x, y, y > 238 ? (y < 243 ? [0.36, 0.24, 0.2] : x % 38 < 2 ? [0.1, 0.22, 0.24] : [0.16, 0.34, 0.36]) : m ? [0.36, 0.26, 0.24] : [0.62 * k, 0.34 * k, 0.26 * k], m ? -0.1 : (noise(x * 0.4, y * 0.4) - 0.5) * 0.12); }
  floor(put, [0.42, 0.3, 0.24]); for (let x = 0; x < W; x++) for (let y = FLOOR - 7; y < FLOOR; y++) put(x, y, [0.1, 0.2, 0.22]);
  const [wx, wy, ww, wh] = WINDOW; box(wx - 5, wy - 5, ww + 10, wh + 10, [0.18, 0.14, 0.16]); box(wx, wy, ww, wh, [0.3, 0.24, 0.24]); box(wx - 12, wy + wh + 2, ww + 24, 9, [0.5, 0.34, 0.24], { wood: 1 });
  box(520, 176, 240, 134, [0.34, 0.2, 0.15], { wood: 1 }); box(510, 166, 250, 13, [0.74, 0.5, 0.32], { wood: 1 }); for (let i = 0; i < 6; i++) box(530 + i * 40, 190, 30, 106, [0.28, 0.16, 0.13], { wood: 1 }); // counter
  box(560, 100, 112, 66, [0.72, 0.74, 0.78]); box(566, 92, 100, 10, [0.84, 0.86, 0.9]); box(570, 112, 92, 16, [0.2, 0.2, 0.26]); for (const x of [588, 636]) { box(x, 128, 12, 9, [0.3, 0.3, 0.36]); box(x + 2, 154, 12, 11, [0.95, 0.93, 0.88]); disc(x + 6, 120, 5, 5, [0.9, 0.3, 0.26]); } for (let i = 0; i < 6; i++) box(572 + i * 15, 84, 12, 9, [0.94, 0.92, 0.86]); // machine and cups on top
  for (const y of [38, 66]) { box(440, y + 18, 290, 5, [0.5, 0.33, 0.22], { wood: 1 }); for (let i = 0; i < 12; i++) if (y > 40 ? i < 4 : true) { const h = 11 + ((i * 7 + y) % 7), c = [[0.8, 0.5, 0.3], [0.9, 0.84, 0.7], [0.3, 0.52, 0.5], [0.72, 0.28, 0.24]][(i + (y > 40)) % 4]; box(448 + i * 23, y + 18 - h, 14, h, c); } } // shelves of jars
  box(330, 50, 84, 104, [0.12, 0.15, 0.17], { f: (i, j) => (i < 4 || j < 4 || i > 79 || j > 99 ? [0.5, 0.34, 0.22] : (j % 15 < 3 && i > 12 && i < 28 + 40 * noise(Math.floor(j / 15) * 3.3, 5)) || (j < 24 && Math.hypot((i - 42) / 16, (j - 15) / 6) < 1) ? [0.9, 0.88, 0.8] : [0.12, 0.15, 0.17]) }); // chalk board
}, { reach: light === 'lamp' ? 250 : 330, amb: light === 'lamp' ? 0.2 : 0.4 }));
export const TABLE = [470, 262];
function steam(B, x, y, t, a = 0) { for (let i = 0; i < 3; i++) for (let j = 0; j < 26; j++) { const q = j / 26; B.mix(x - 4 + i * 4 + 12 * Math.sin(a) + 3 * Math.sin(j * 0.3 + t * 3 + i * 2), y - 9 * Math.cos(a) - j, [255, 250, 240], 0.5 * (1 - q) * (0.5 + 0.5 * Math.sin(j * 0.5 - t * 5 + i))); } }
function mug(x, y, t, light, full = 1, a = 0) { item(b, 'mug', light, x, y, a, t); if (full) steam(b, x, y, t); }
/** o: sip 0..1 lifts the mug, face, cups stacked on the table, type 0..1 hands on the laptop, jig 0..1 jitters, slump 0..1, light, night 0..1 */
export function cafe(look, t, { sip = 0, face = 'rest', cups = 0, type = 0, jig = 0, slump = 0, light = 'day', night = 0, rain = 1, beat = 0, spill = -1, off = 0 } = {}) {
  b.copy(base(light)); windowView(b, t, WINDOW, { season: 2, night, rain });
  for (const x of [250, 420, 590]) { const X = x + 2 * Math.sin(t * 0.8 + x); b.line(x, 0, X, 30, [30, 24, 34]); for (let y = 0; y < 16; y++) for (let i = -6 - y; i <= 6 + y; i++) b.set(X + i, 30 + y, y > 13 ? [255, 236, 170] : Math.abs(i) > 4 + y ? [20, 40, 46] : i < 0 ? [60, 130, 130] : [40, 96, 104]); b.glow(X, 50, 70, [255, 180, 90], 0.36 + 0.14 * beat, 5); }
  const J = (k) => jig * 2.2 * Math.sin(t * (31 + k * 7)), [tx, ty] = TABLE, seat = 268; // chair
  for (const [x, y, w, h] of [[338, 200, 7, 156], [338, 200, 7, 60], [340, 266, 74, 8], [406, 270, 6, 86]]) b.rect(x, y, w, h, [70, 40, 36]); for (let i = 0; i < 4; i++) b.rect(338, 206 + i * 15, 9, 5, [118, 70, 50]);
  const hs = [424 + J(1), 254 + J(2)], he = headPoint(look, { x: 402, y: 150, flip: true, size: 0.17 / look.size }, 0, 0);
  const falling = spill >= 0, held = type && !sip || falling ? null : holding('mug', sip, { rest: [tx - 26, ty - 11], light, t, jig: [J(1), J(2)], hand2: (h) => [h[0] - 3, h[1] + 3], after: (B, at) => steam(B, at.x, at.y, t, at.a) }), cup = [lerp(tx - 26, 432, sip), lerp(ty - 11, 174, sip)], hands = held ? held.hands : type ? [[tx - 8 + 5 * Math.sin(t * 17), ty - 7 + 2 * Math.abs(Math.sin(t * 23))], [tx - 18 + 5 * Math.sin(t * 19 + 2), ty - 7]] : [[cup[0] - 8 + J(1), cup[1] + 2 + J(2)], [cup[0] - 6, cup[1] + 6]];
  for (let i = 0; i < cups; i++) item(b, 'mug', light, tx - 58 + (i % 2) * 3, ty - 9 - i * 14, 0, t);
  const f = figure(b, look, light, t, { x: 372, y: 356, seat, H: 262, flip: true, pose: { ...POSE.sit(t), lean: 0.04 + 0.16 * slump - 0.05 * sip }, hands, carry: held?.carry, face, rot: 0.22 * slump - 0.2 * sip + 0.01 * J(3) });
  for (let y = 0; y < 8; y++) for (let x = -72; x < 74; x++) if (y < 5 || Math.abs(x) < 70) b.set(tx + x, ty + y, y < 1 ? [226, 164, 110] : y > 5 ? [60, 32, 30] : noise(x * 0.1, y) > 0.5 ? [168, 106, 70] : [146, 90, 62]); for (let y = 8; y < 92; y++) b.rect(tx - 3, ty + y, 7, 1, [44, 34, 44]); for (let i = -26; i < 27; i++) b.rect(tx + i, ty + 91 + Math.abs(i) * 0.12, 1, 4, [44, 34, 44]); // table
  for (let y = 0; y < 44; y++) b.rect(tx + 34 + Math.round((44 - y) * 0.22) - 6, ty - 46 + y, 4, 1, y < 2 ? [150, 156, 176] : [92, 98, 120]); b.rect(tx - 14, ty - 3, 46, 3, [120, 126, 146]); if (!off && !(spill > 0.9)) b.glow(tx + 24, ty - 22, 26, [120, 190, 255], 0.35, 3); // laptop, side on
  if (spill >= 0) { // seconds since the mug slipped: it flips onto the laptop
    const s = Math.min(spill, 0.42), mx = cup[0] + 95 * s, my = Math.min(ty - 7, cup[1] - 150 * s + 560 * s * s); for (let i = 0; i < 130; i++) { const q = spill - noise(i * 3.7, 2) * 0.35; if (q < 0) continue; const x = cup[0] + 4 + q * (20 + noise(i, 5) * 190), y = cup[1] - 6 - q * (60 + noise(i, 9) * 170) + 520 * q * q; if (y > ty - 2) { if (Math.abs(x - tx) < 72) b.rect(Math.round(x), ty - 2, 5, 2, [84, 44, 24]); continue; } b.rect(Math.round(x), Math.round(y), 3, 3 + (i % 3), i % 4 ? [110, 60, 32] : [190, 130, 84]); }
    for (let y = 0; y < 2; y++) b.rect(tx - 40, ty - 2 + y, Math.min(100, 220 * Math.max(0, spill - 0.3)), 1, [96, 52, 28]); for (let i = 0; i < Math.min(5, Math.floor(spill * 4 - 1)); i++) b.rect(tx + 60 - i * 13, ty + 7, 2, 6 + ((spill * 90 + i * 17) % 60), [110, 60, 32]);
    if (spill > 0.45) { const z = Math.sin(spill * 60) > 0 ? 1 : 0; b.glow(tx + 26, ty - 14, 26, [255, 230, 120], 0.7 * z, 3); for (let i = 0; i < 5; i++) b.line(tx + 24, ty - 10, tx + 24 + 16 * Math.cos(i * 1.3 + Math.floor(spill * 14)), ty - 14 - 14 * Math.abs(Math.sin(i * 2.1 + Math.floor(spill * 14))), [255, 246, 190]); }
    mug(mx, my, t, light, 0, 4.4 * s);
  } else if (!held) mug(tx - 34, ty - 9, t, light);
  return [b, { head: f.head, hand: f.hand, mug: held ? [held.at.x, held.at.y] : cup, face: headPoint(look, f.pose, -80, -38), chest: f.shoulder, brain: headPoint(look, f.pose, 34, -90) }];
}
