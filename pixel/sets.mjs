// The places a childhood happens in, 760 x 400: the living room (seen again every year), bedroom, park and school.
import { Buf, rng, noise, fbm, tone, clamp, lerp, smooth, bayer } from './lib.mjs';
import { shade, LIGHT } from './people.mjs';

export const W = 760, H = 400, FLOOR = 306;
/** Paint surface colours once, then light them from one lamp or window. */
export function canvas(light, src, paint, { reach = 260, amb = 0.25 } = {}) {
  const b = new Buf(W, H), alb = new Float32Array(W * H * 3), sl = new Float32Array(W * H), em = new Uint8Array(W * H), L = LIGHT[light];
  const put = (x, y, c, s = 0, e = 0) => { x = Math.round(x); y = Math.round(y); if (x < 0 || y < 0 || x >= W || y >= H) return; const i = y * W + x; alb[i * 3] = c[0]; alb[i * 3 + 1] = c[1]; alb[i * 3 + 2] = c[2]; sl[i] = s; em[i] = e; };
  const box = (x, y, w, h, c, o = {}) => { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const e = Math.min(i, j, w - 1 - i, h - 1 - j); put(x + i, y + j, e < 1 ? c.map((v) => v * 0.35) : o.f ? o.f(i, j) : c, (i < 3 || j < 3 ? 0.4 : i > w - 4 || j > h - 4 ? -0.35 : 0) + (o.wood ? (Math.sin(j * 0.7 + 5 * noise(i * 0.02, j * 0.12)) > 0.5 ? -0.14 : 0.05) : 0)); } };
  const disc = (cx, cy, rx, ry, c, bump = 1) => { for (let j = -ry; j <= ry; j++) for (let i = -rx; i <= rx; i++) { const q = (i / rx) ** 2 + (j / ry) ** 2; if (q < 1) put(cx + i, cy + j, q > 1 - 2.4 / Math.min(rx, ry) ? c.map((v) => v * 0.4) : c, bump * (-(i / rx) * 0.35 - (j / ry) * 0.4)); } };
  paint({ put, box, disc });
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x, a = [alb[i * 3], alb[i * 3 + 1], alb[i * 3 + 2]]; if (em[i]) { b.set(x, y, a.map((v) => v * 255)); continue; } const d = Math.hypot(x - src[0], (y - src[1]) * 1.15), m = (1.15 / (1 + (d / reach) ** 2)) * (1 + sl[i]), v = 1 - 0.4 * smooth(260, 480, Math.hypot(x - W / 2, (y - H / 2) * 1.2)); b.set(x, y, shade(a, L, m * v, 0.22 * (1 + sl[i]) * v * smooth(200, 700, Math.abs(x - src[0])), (amb + sl[i] * 0.2) * v, x, y)); }
  return b;
}
const BOOKS = [[0.8, 0.3, 0.3], [0.3, 0.6, 0.75], [0.85, 0.7, 0.35], [0.45, 0.72, 0.5], [0.6, 0.45, 0.8]];
export const wallpaper = (c1, c2, T = 30) => (x, y) => { const u = ((x + (Math.floor(y / T) & 1) * T / 2) % T) - T / 2, v = (y % T) - T / 2; return Math.abs(u) + Math.abs(v) * 0.7 < 5 || Math.abs(Math.abs(u) - 6) + Math.abs(v + 3) < 2.4 ? c2 : c1; };
export const floor = (put, c, y0 = FLOOR) => { for (let y = y0; y < H; y++) for (let x = 0; x < W; x++) { const p = (y - y0) / (H - y0), row = Math.floor(Math.pow(p, 0.7) * 7), e = Math.abs(Math.pow(p, 0.7) * 7 - row) < 0.09, ox = (x - W / 2) / (0.75 + p * 0.5) + row * 97; put(x, y, e || Math.abs(ox % 92) < 1.2 ? c.map((v) => v * 0.5) : c, 0.1 + 0.3 * (noise(ox * 0.02, y * 0.4 + row * 9) - 0.5) + (y - y0 < 3 ? -0.5 : 0)); } };
export const WIN = { living: [60, 58, 156, 150], bed: [70, 52, 128, 120] };

/** Window view: sky, trees and weather. season 0 spring, 1 summer, 2 autumn, 3 winter; night 0..1 */
export function windowView(b, t, [wx, wy, ww, wh], { season = 0, night = 0, rain = 0 }) {
  const sky = season === 3 ? [[150, 164, 196], [196, 204, 222], [232, 230, 236]] : season === 2 ? [[120, 130, 176], [214, 160, 130], [250, 214, 160]] : [[92, 156, 214], [150, 204, 232], [226, 240, 236]], nk = [[10, 12, 40], [18, 26, 70], [40, 44, 100]];
  const leaf = [[150, 210, 120], [70, 150, 80], [224, 120, 44], [214, 222, 236]][season];
  for (let y = wy + 7; y < wy + wh - 7; y++) for (let x = wx + 7; x < wx + ww - 7; x++) {
    if (Math.abs(x - wx - ww / 2) < 3 || Math.abs(y - wy - wh * 0.42) < 2) continue; const k = (y - wy) / wh; let c = tone(sky, k, x, y, 1), d = tone(nk, k, x, y, 1); if (night > 0.4 && noise(x * 1.7, y * 1.9) > 0.975 && k < 0.6) d = [210, 220, 255];
    const hill = wy + wh * 0.74 + 8 * Math.sin(x * 0.05), tx = wx + ww * 0.3, blob = Math.hypot((x - tx) / 34, (y - wy - wh * 0.42) / 30) + (noise(x * 0.16, y * 0.16) - 0.5) * 0.7 + 0.03 * Math.sin(t * 2 + y * 0.2);
    if (y > hill) { c = season === 3 ? [226, 230, 240] : tone([[50, 90, 60], [84, 134, 74], [130, 172, 92]], 0.3 + noise(x * 0.2, y * 0.3) * 0.6, x, y); d = [14, 22, 40]; }
    if ((Math.abs(x - tx - Math.sin(y * 0.1) * 2) < (season === 3 ? 1 + (y - wy) / wh * 5 : 4) && y > wy + wh * (season === 3 ? 0.18 : 0.4) && y < hill + 6) || (season === 3 && y > wy + wh * 0.16 && y < hill - 8 && [0.62, 0.52, 0.42, 0.34].some((h, i) => { const D = (i & 1 ? 1 : -1) * (x - tx); return D > 0 && D < 34 - i * 5 && Math.abs(y - (wy + wh * h - D * 0.9)) < 1.8 - D * 0.03; }))) { c = [84, 58, 52]; d = [16, 12, 30]; } if (season !== 3 && blob < 0.92) { const q = 0.5 + noise(x * 0.3, y * 0.3) * 0.7; c = leaf.map((v) => v * q); d = [12, 26 * q, 44 * q]; }
    b.set(x, y, [0, 1, 2].map((i) => lerp(c[i], d[i], night)));
  }
  if (season === 3 || season === 2 || rain) for (let i = 0; i < (rain ? 60 : 26); i++) { const v = rain ? 160 : season === 3 ? 18 : 26, y = wy + 8 + ((noise(i, 3) * wh + t * v * (0.7 + noise(i, 9))) % (wh - 16)), x = wx + 8 + ((noise(i, 5) * ww + (rain ? 0 : 9 * Math.sin(t * 1.5 + i))) + ww) % (ww - 16); b.rect(Math.round(x), Math.round(y), rain ? 1 : 2, rain ? 6 : 2, rain ? [170, 200, 236] : season === 3 ? [250, 250, 255] : [236, 140, 50], 0.8); }
}
const cache = {};
const base = (k, f) => (cache[k] ??= f());

/** chair: 'red' | 'gone'; marks: pencil lines on the door frame, one a year; lamp on or off */
export function living(b, t, { season = 0, night = 0, marks = 0, light = 'day', chair = 'red', rain = 0, toys = 0, open = 0 } = {}) {
  const lampOn = light === 'lamp' || light === 'night';
  b.copy(base(`living${light}${chair}${toys}${open}`, () => canvas(light, lampOn ? [262, 150] : [140, 130], ({ put, box, disc }) => {
    const wp = wallpaper([0.58, 0.5, 0.44], [0.68, 0.58, 0.48]); for (let y = 0; y < FLOOR; y++) for (let x = 0; x < W; x++) put(x, y, y > 214 ? (y < 219 ? [0.8, 0.74, 0.66] : x % 46 < 3 ? [0.5, 0.42, 0.36] : [0.68, 0.6, 0.52]) : wp(x, y), y > 214 && y < 219 ? 0.35 : (noise(x * 0.3, y * 0.3) - 0.5) * 0.08);
    floor(put, [0.52, 0.34, 0.22]); for (let x = 0; x < W; x++) for (let y = FLOOR - 8; y < FLOOR; y++) put(x, y, [0.76, 0.7, 0.62], y < FLOOR - 6 ? 0.4 : 0);
    for (let j = -24; j <= 24; j++) for (let i = -190; i <= 190; i++) { const q = Math.hypot(i / 190, j / 24); if (q < 1) put(360 + i, 352 + j, q > 0.93 || (q > 0.72 && q < 0.78) ? [0.82, 0.68, 0.4] : (Math.sin(i * 0.12) * Math.sin(j * 0.4) > 0.6) ? [0.76, 0.56, 0.36] : [0.56, 0.22, 0.24], (noise(i * 0.6, j * 0.9) - 0.5) * 0.3); } // rug
    const [wx, wy, ww, wh] = WIN.living; box(wx, wy, ww, wh, [0.86, 0.82, 0.76]); box(wx - 8, wy + wh - 2, ww + 16, 9, [0.9, 0.86, 0.8]); for (const [s, x] of [[1, wx - 26], [-1, wx + ww - 6]]) for (let y = wy - 17; y < wy + wh + 46; y++) for (let i = 0; i < 32; i++) put(x + i + s * 3 * Math.sin(y * 0.03), y, [0.62, 0.3, 0.28], 0.6 * Math.sin(i * 0.75)); // curtains
    box(wx - 34, wy - 22, ww + 68, 6, [0.5, 0.34, 0.22]); disc(wx - 36, wy - 19, 5, 5, [0.7, 0.5, 0.26]); disc(wx + ww + 35, wy - 19, 5, 5, [0.7, 0.5, 0.26]); // the rail the curtains hang from
    [[276, 58, 44, 54], [330, 74, 36, 36], [378, 52, 40, 50]].forEach(([x, y, w, h], q) => box(x, y, w, h, [0.62, 0.44, 0.24], { f: (i, j) => (i < 4 || j < 4 || i > w - 5 || j > h - 5 ? [0.7, 0.5, 0.26] : Math.hypot(i - w / 2, j - h * 0.42) < w * 0.17 ? [0.9, 0.68, 0.56] : j > h * 0.62 && Math.abs(i - w / 2) < w * 0.3 ? BOOKS[q] : Math.hypot(i - w / 2, j - h * 0.36) < w * 0.24 ? [[0.76, 0.75, 0.8], [0.16, 0.13, 0.18], [0.16, 0.13, 0.18]][q] : [0.72, 0.76, 0.74]) }));
    if (chair !== 'gone') { const c = [0.62, 0.24, 0.24]; disc(318, 214, 34, 40, c); box(284, 214, 68, 62, c); disc(288, 262, 14, 16, c.map((v) => v * 1.1)); box(276, 262, 24, 34, c.map((v) => v * 1.05)); box(298, 262, 58, 18, c.map((v) => v * 1.25)); disc(352, 258, 12, 14, c.map((v) => v * 1.1)); box(342, 260, 22, 36, c); for (const x of [280, 354]) box(x, 294, 6, 16, [0.3, 0.18, 0.12]); disc(330, 232, 14, 13, [0.8, 0.66, 0.36]); }
    const P = [0.3, 0.17, 0.12]; box(452, 160, 150, 58, P, { wood: 1 }); box(446, 152, 162, 10, [0.38, 0.22, 0.15]); box(446, 216, 162, 14, P); box(452, 230, 150, 80, [0.26, 0.15, 0.11], { wood: 1 }); for (const x of [448, 598]) box(x, 228, 9, 84, P); // piano
    box(462, 176, 58, 30, [0.36, 0.2, 0.14]); box(534, 176, 58, 30, [0.36, 0.2, 0.14]); box(506, 178, 42, 30, [0.94, 0.9, 0.8], { f: (i, j) => (j % 7 < 1 || ((i * 7 + j * 3) % 19 < 2 && j % 7 > 2) ? [0.3, 0.26, 0.3] : [0.94, 0.9, 0.8]) });
    for (let i = 0; i < 140; i++) for (let j = 0; j < 8; j++) put(457 + i, 211 + j, i % 6 === 0 ? [0.3, 0.26, 0.26] : j < 5 && [1, 2, 4, 5, 6].includes(Math.floor(i / 6) % 7) && i % 6 > 3 ? [0.08, 0.07, 0.1] : [0.96, 0.94, 0.88], 0.2);
    disc(476, 144, 9, 9, [0.36, 0.5, 0.36]); box(470, 144, 13, 9, [0.72, 0.42, 0.3]); disc(470, 132, 8, 9, [0.36, 0.56, 0.34]); disc(484, 130, 7, 10, [0.4, 0.62, 0.36]); box(560, 134, 26, 19, [0.76, 0.6, 0.3], { f: (i, j) => (Math.hypot(i - 13, j - 9) < 7 ? [0.96, 0.94, 0.88] : [0.6, 0.4, 0.22]) });
    box(676, 56, 12, 252, [0.88, 0.84, 0.76]); box(744, 56, 16, 252, [0.88, 0.84, 0.76]); box(676, 46, 84, 12, [0.9, 0.86, 0.78]); box(688, 58, 56, 250, open ? [0.14, 0.11, 0.16] : [0.6, 0.5, 0.4], open ? {} : { wood: 1 }); if (!open) disc(736, 190, 4, 4, [0.9, 0.7, 0.3]);
    box(258, 142, 4, 166, [0.22, 0.17, 0.2]); disc(260, 308, 16, 4, [0.22, 0.17, 0.2]);
    if (toys) { [[196, 330, [0.85, 0.3, 0.3]], [214, 332, [0.3, 0.55, 0.85]], [204, 316, [0.95, 0.78, 0.3]]].forEach(([x, y, c]) => box(x, y, 16, 15, c)); disc(430, 340, 13, 13, [0.9, 0.5, 0.3]); disc(430, 340, 6, 6, [0.95, 0.9, 0.8]); }
  }, { reach: lampOn ? 190 : 330, amb: lampOn ? 0.16 : 0.42 })));
  windowView(b, t, WIN.living, { season, night, rain });
  for (let y = 0; y < 34; y++) { const w = 13 + y * 0.55; for (let x = -w; x <= w; x++) b.set(260 + x, 108 + y, tone(lampOn ? [[170, 76, 28], [240, 146, 54], [255, 210, 110], [255, 244, 194]] : [[120, 96, 84], [168, 138, 112], [206, 180, 146]], 0.4 + y / 70 + (1 - Math.abs(x / w)) * 0.25, 260 + x | 0, y)); } if (lampOn) b.glow(260, 150, 92, [255, 160, 60], 0.3, 6);
  if (light === 'day') for (let y = 214; y < H; y++) for (let x = 90; x < 330; x++) { const u = x - (y - 208) * 0.55 - 74; if (u > 0 && u < 142 && Math.abs(u - 71) > 5) b.add(x, y, [255, 214, 140], 0.13 * (1 - (y - 214) / 220)); } // sun on the floor
  for (let n = 0; n < marks; n++) { const y = MARK(n); b.rect(677, y, 9, 1, [60, 50, 70]); if (n === Math.ceil(marks) - 1) b.rect(677, y, 9, 2, [200, 70, 50]); }
  for (let i = 0; i < 26; i++) { const x = 90 + ((i * 53 + t * 6) % 260), y = 120 + ((i * 37 + 9 * Math.sin(t * 0.7 + i) + t * 3) % 180); b.mix(x, y, [255, 240, 200], 0.35); } // dust in the light
  return b;
}
/** Height of the pencil mark made at age n. */
export const MARK = (n) => Math.round(lerp(238, 128, Math.pow((n + 1) / 14, 0.85)));

export function bedroom(b, t, { night = 1, light = 'night', age = 4, gap = 0, eyes = 0, season = 0, dawn = 0 } = {}) {
  const teen = age > 9; b.copy(base(`bed${light}${teen}${Math.round(gap * 10)}`, () => canvas(light, light === 'night' ? [134, 110] : light === 'phone' ? [420, 250] : [134, 120], ({ put, box, disc }) => {
    const wp = teen ? () => [0.4, 0.42, 0.56] : (x, y) => { const u = (x % 44) - 22, v = ((y + (Math.floor(x / 44) & 1) * 22) % 44) - 22, r = Math.hypot(u, v), a = Math.atan2(v, u); return r < 5 + 2.6 * Math.cos(a * 5) ? [0.9, 0.84, 0.5] : [0.36, 0.46, 0.62]; };
    for (let y = 0; y < FLOOR; y++) for (let x = 0; x < W; x++) put(x, y, wp(x, y), (noise(x * 0.3, y * 0.3) - 0.5) * 0.08); floor(put, [0.46, 0.34, 0.28]); for (let x = 0; x < W; x++) for (let y = FLOOR - 7; y < FLOOR; y++) put(x, y, [0.7, 0.68, 0.7]);
    const [wx, wy, ww, wh] = WIN.bed; box(wx, wy, ww, wh, [0.8, 0.8, 0.84]); box(wx - 6, wy + wh - 2, ww + 12, 8, [0.86, 0.86, 0.9]);
    const D = [0.44, 0.3, 0.24]; box(556, 62, 156, 246, D.map((v) => v * 0.8)); box(562, 70, 144, 236, [0.03, 0.02, 0.05]); const g = gap * 42; box(562 - 0, 70, 72 - g, 236, D, { wood: 1 }); box(634 + g, 70, 72 - g, 236, D, { wood: 1 }); // wardrobe, doors sliding apart
    const q = teen ? [0.3, 0.32, 0.5] : [0.72, 0.4, 0.36]; box(262, 196, 14, 112, [0.56, 0.38, 0.26], { wood: 1 }); box(500, 232, 12, 76, [0.56, 0.38, 0.26], { wood: 1 }); box(272, 268, 232, 26, [0.5, 0.34, 0.24], { wood: 1 }); for (let x = 276; x < 500; x++) { const top = 236 + 5 * Math.sin(x * 0.045) + (x < 330 ? 6 : 0); for (let y = top; y < 278; y++) put(x, y, x < 326 ? [0.92, 0.9, 0.94] : ((Math.floor((x + (y | 0)) / 14) & 1) ^ (Math.floor((x - y + 400) / 14) & 1)) && !teen ? [0.92, 0.76, 0.5] : q, 0.5 * Math.cos(x * 0.09 + y * 0.12) + (y - top < 3 ? 0.4 : 0)); } disc(304, 238, 26, 11, [0.95, 0.93, 0.98]);
    if (teen) { box(336, 70, 58, 76, [0.9, 0.3, 0.4], { f: (i, j) => (Math.hypot(i - 29, j - 34) < 18 ? [0.1, 0.08, 0.16] : j > 60 ? [0.95, 0.9, 0.85] : [0.86, 0.3, 0.4]) }); box(410, 84, 74, 48, [0.2, 0.5, 0.6], { f: (i, j) => ((i + j * 2) % 26 < 9 ? [0.95, 0.75, 0.3] : [0.16, 0.4, 0.52]) }); }
    else { box(338, 96, 140, 8, [0.62, 0.44, 0.3]); let x = 344; BOOKS.concat(BOOKS).forEach((c, i) => { const w = 7 + (i * 5) % 5, h = 20 + (i * 7) % 9; box(x, 96 - h, w, h, c); x += w; }); disc(456, 84, 11, 11, [0.7, 0.5, 0.34]); disc(456, 70, 9, 8, [0.7, 0.5, 0.34]); disc(449, 63, 4, 4, [0.7, 0.5, 0.34]); disc(463, 63, 4, 4, [0.7, 0.5, 0.34]); }
  }, { reach: 230, amb: light === 'night' ? 0.3 : 0.4 })));
  windowView(b, t, WIN.bed, { season, night: night * (1 - dawn) }); if (night > 0.5 && dawn < 0.5) { b.glow(160, 84, 34, [150, 180, 255], 0.5, 4); for (let y = -10; y <= 10; y++) for (let x = -10; x <= 10; x++) if (Math.hypot(x, y) < 9.5 && Math.hypot(x - 5, y - 2) > 8) b.set(160 + x, 84 + y, [240, 244, 255]); for (let y = 200; y < H; y++) for (let x = 100; x < 330; x++) { const u = x - (y - 172) * 0.6 - 78; if (u > 0 && u < 112 && Math.abs(u - 56) > 4) b.add(x, y, [90, 130, 230], 0.12); } }
  if (eyes > 0) for (const x of [627, 645]) { const w = Math.sin(t * 0.9) > 0.94 ? 1 : 4; b.glow(x, 158, 9, [255, 210, 90], 0.5 * eyes, 3); b.rect(x - 2, 160 - w, 4, w * 1.4, [255, 230, 140], eyes); }
  return b;
}

/** Outdoors: scroll moves the world past, with near and far layers. kit: 'swing' adds the playground. */
export function park(b, t, { scroll = 0, season = 1, kit = '', dusk = 0 } = {}) {
  const sky = dusk ? [[70, 58, 130], [190, 96, 130], [255, 176, 112]] : season === 2 ? [[104, 128, 186], [182, 176, 196], [248, 216, 172]] : [[84, 150, 214], [140, 198, 232], [220, 240, 236]], G = dusk ? [[34, 44, 60], [56, 70, 66], [96, 98, 72]] : season === 2 ? [[74, 82, 46], [122, 120, 56], [172, 150, 74]] : [[44, 96, 56], [82, 144, 66], [136, 188, 86]], LF = dusk ? [[40, 34, 70], [86, 56, 84], [170, 92, 84]] : season === 2 ? [[120, 44, 24], [206, 96, 34], [250, 176, 70]] : [[30, 84, 56], [62, 138, 66], [140, 200, 96]];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    let c; if (y < 232) { c = tone(sky, y / 232, x, y, 1); const cl = fbm((x + scroll * 0.05 + t * 4) * 0.012, y * 0.03 + 4); if (cl > 0.6 && y < 150) c = c.map((v) => lerp(v, 255, Math.round((cl - 0.6) * 12) / 5)); const X = x + scroll * 0.18, ht = 186 + 22 * Math.sin(X * 0.012) + 9 * Math.sin(X * 0.05); if (y > ht) c = tone(LF.map((q, i) => q.map((v, k) => lerp(v, sky[2][k], 0.35))), 0.3 + noise(X * 0.12, y * 0.12) * 0.7 - (y - ht) * 0.008, x, y); }
    else if (y > 316 && y < 372) { const X = x + scroll; c = tone(dusk ? [[60, 48, 72], [96, 76, 92], [140, 108, 108]] : [[120, 104, 104], [168, 150, 136], [208, 190, 164]], 0.45 + (noise(X * 0.35, y * 0.5) - 0.5) * 0.5 - (y < 319 || y > 369 ? 0.35 : 0), x, y); }
    else { const X = x + scroll * lerp(0.4, 1, clamp((y - 232) / 84)); c = tone(G, 0.35 + (noise(X * 0.3, y * 0.22) - 0.5) * 0.7 + (y - 232) * 0.0022, x, y); if (noise(X * 0.9, y * 0.9) > 0.93) c = season === 2 ? [226, 130, 50] : [250, 240, 200]; }
    b.set(x, y, c);
  }
  for (let n = -1; n < 5; n++) { const span = 230, X = n * span - ((scroll * 0.55) % span) + 120, id = Math.floor(scroll * 0.55 / span) + n; for (let y = 120; y < 262; y++) for (let x = -8; x < 9; x++) if (Math.abs(x) < 5 + (y > 246 ? (y - 246) * 0.3 : 0)) b.set(X + x, y, tone([[40, 26, 34], [84, 56, 50], [130, 92, 70]], 0.6 - x * 0.07 + (noise(x, y * 0.3) - 0.5) * 0.4, x + 20, y)); for (let y = 30; y < 172; y++) for (let x = -72; x < 73; x++) { const q = Math.hypot(x / 64, (y - 100 - 6 * noise(id, 2)) / 60) + (noise((x + id * 50) * 0.09, y * 0.09) - 0.5) * 0.42; if (q < 0.95) b.set(X + x + 1.5 * Math.sin(t * 1.8 + y * 0.05), y, tone(LF, 0.72 - (x / 64 + (y - 100) / 60) * 0.25 + (noise((x + id * 9) * 0.35, y * 0.35) - 0.5) * 0.7 - q * 0.25, x + 100, y)); } }
  if (kit === 'swing') { const X = 470; for (const [a, c] of [[-60, -84], [-60, -36], [60, 84], [60, 36]]) for (let i = 0; i <= 200; i++) b.rect(Math.round(X + lerp(a, c, i / 200)), 116 + i, 4, 1, i % 40 < 20 ? [226, 90, 70] : [240, 220, 190]); b.rect(X - 62, 113, 126, 5, [226, 90, 70]); for (const [o, ph] of [[-28, 0], [28, 1.4]]) { const a = 0.3 * Math.sin(t * 2.1 + ph), ex = X + o + Math.sin(a) * 146, ey = 118 + Math.cos(a) * 146; b.line(X + o - 8, 118, ex - 8, ey, [90, 84, 104]); b.line(X + o + 8, 118, ex + 8, ey, [90, 84, 104]); b.rect(Math.round(ex - 11), Math.round(ey), 22, 4, [60, 50, 80]); } }
  return b;
}
/** School: 'hall' has lockers and a long row of doors, 'class' a board and desks. word types itself on the board. */
export function school(b, t, { room = 'hall', word = '' } = {}) {
  b.copy(base('school' + room, () => canvas('day', room === 'hall' ? [640, 90] : [90, 120], ({ put, box, disc }) => {
    for (let y = 0; y < FLOOR; y++) for (let x = 0; x < W; x++) put(x, y, y > 190 ? [0.46, 0.62, 0.58] : [0.82, 0.8, 0.7], Math.abs(y - 190) < 3 ? 0.4 : (noise(x * 0.3, y * 0.3) - 0.5) * 0.06);
    for (let y = FLOOR; y < H; y++) for (let x = 0; x < W; x++) { const p = 1 + (y - FLOOR) / 90, u = Math.floor((x - W / 2) / (46 * p) + 100), v = Math.floor(Math.log(p) * 7); put(x, y, (u + v) & 1 ? [0.66, 0.64, 0.6] : [0.5, 0.52, 0.54], 0.1); }
    if (room === 'hall') { for (let i = 0; i < 11; i++) { const c = [[0.8, 0.42, 0.3], [0.86, 0.68, 0.32], [0.34, 0.56, 0.66]][i % 3]; box(16 + i * 42, 84, 41, 224, c); for (let j = 0; j < 4; j++) box(28 + i * 42, 100 + j * 7, 18, 3, c.map((v) => v * 0.6)); box(47 + i * 42, 186, 4, 14, [0.86, 0.86, 0.9]); } box(530, 74, 110, 234, [0.86, 0.82, 0.72]); box(540, 84, 90, 224, [0.42, 0.3, 0.24], { wood: 1 }); box(556, 104, 58, 66, [0.9, 0.96, 1], { f: () => [0.86, 0.95, 1] }); disc(552, 206, 5, 5, [0.95, 0.76, 0.3]); [[656, 110, 30, 38], [696, 96, 40, 30], [662, 160, 34, 26]].forEach(([x, y, w, h], q) => box(x, y, w, h, BOOKS[q + 1], { f: (i, j) => (Math.hypot(i - w / 2, j - h / 2) < 8 ? BOOKS[(q + 3) % 5] : [0.94, 0.92, 0.86]) })); }
    else { box(150, 54, 400, 140, [0.62, 0.42, 0.26]); box(158, 62, 384, 124, [0.13, 0.28, 0.24], { f: (i, j) => { const n = fbm(i * 0.02, j * 0.06) * 0.1; return [0.12 + n, 0.27 + n, 0.23 + n]; } }); for (let q = 0; q < 26; q++) box(30 + q * 27, 20, 24, 22, BOOKS[q % 5]); [[30, 70, 90, 110]].forEach(([x, y, w, h]) => box(x, y, w, h, [0.9, 0.96, 1], { f: (i, j) => (Math.abs(i - 45) < 2 || Math.abs(j - 50) < 2 ? [0.8, 0.78, 0.74] : [0.72, 0.9, 1]) })); box(600, 90, 100, 90, [0.7, 0.5, 0.3], { f: (i, j) => ((Math.floor(i / 25) * 3 + Math.floor(j / 24)) % 4 ? [0.94, 0.9, 0.82] : BOOKS[(i >> 4) % 5]) }); }
  }, { reach: 420, amb: 0.5 }))); return b;
}

/** Night city: 'office' is a desk by the window, 'roof' the open skyline. storm 0..1 rain; dawn 0..1 */
export function city(b, t, { room = 'office', storm = 0, dawn = 0, screen = 1, beat = 0 } = {}) {
  const sky = [[8, 10, 34], [22, 22, 66], [62, 46, 104]], dk = [[70, 74, 140], [206, 124, 140], [255, 196, 140]], hor = room === 'roof' ? 262 : 250;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const k = y / hor; let c = tone(sky, k, x, y, 1); if (dawn) { const d = tone(dk, k, x, y, 1); c = c.map((v, i) => lerp(v, d[i], dawn)); } if (dawn < 0.6 && !storm && noise(x * 1.7, y * 1.9) > 0.982) c = [210, 220, 255]; b.set(x, y, c); }
  for (const [n, w, lo, hi, col, sp] of [[0, 34, 60, 150, 0.42, 2.1], [1, 52, 20, 110, 0.2, 5.3]]) for (let x = 0; x < W; x++) { const q = Math.floor(x / w), top = hor - lo - noise(q * 3.7 + sp, 2) * (hi - lo + 60), u = x - q * w; for (let y = Math.max(0, top | 0); y < H; y++) { const lit = u > 3 && u < w - 3 && u % 7 > 2 && (y - top) % 10 > 4 && y > top + 5 && noise(q * 17 + Math.floor(u / 7) * 2.3 + Math.floor(t * 0.25 + q) * 0.013, Math.floor((y - top) / 10) * 3.1) > 0.58 + dawn * 0.3; b.set(x, y, lit ? (n ? [255, 212, 130] : [200, 160, 130]) : [lerp(70, 22, n) * (0.4 + col) + dawn * 50, lerp(60, 18, n) * (0.4 + col) + dawn * 26, lerp(120, 48, n) * (0.4 + col) + dawn * 30]); } }
  for (let i = 0; i < 9; i++) { const x = ((i * 97 + t * (30 + i * 5)) % (W + 40)) - 20; if (room === 'roof') b.rect(Math.round(x), 250 + (i % 3) * 3, 3, 2, i & 1 ? [255, 90, 80] : [255, 240, 190]); }
  if (storm) for (let i = 0; i < 190; i++) { const y = (noise(i, 3) * H + t * 420 * (0.7 + noise(i, 9) * 0.5)) % H, x = (noise(i, 5) * W + y * 0.12) % W; b.line(x, y, x + 1.5, y + 11, [150, 176, 226], 0.4); }
  if (room === 'roof') { for (let y = 262; y < H; y++) for (let x = 0; x < W; x++) { const wall = y < 300; b.set(x, y, wall ? tone([[34, 24, 44], [62, 42, 62], [92, 62, 78]], 0.5 + ((y - 262) % 13 < 1 || (x + (Math.floor((y - 262) / 13) & 1) * 14) % 28 < 1 ? -0.4 : 0) + (y < 266 ? 0.5 : 0) + (noise(x * 0.3, y * 0.3) - 0.5) * 0.3, x, y) : tone([[24, 20, 40], [44, 36, 60], [66, 54, 80]], 0.4 + (noise(x * 0.2, y * 0.5) - 0.5) * 0.7, x, y)); } for (const X of [20, 377, 734]) { for (let y = 92; y < 264; y++) b.rect(X - 2, y, 4, 1, [70, 56, 70]); b.rect(X - 4, 90, 8, 3, [110, 90, 100]); } for (let i = 0; i < 15; i++) { const x = 20 + i * 51, y = 96 + 26 * Math.sin((i % 5) / 5 * Math.PI); b.glow(x, y, 26, [255, 180, 90], 0.5 + 0.35 * (i % 2 ? beat : 1 - beat), 4); b.rect(x - 2, y - 2, 5, 6, [255, 240, 190]); if (i < 14) b.line(x, y, x + 51, 96 + 26 * Math.sin(((i + 1) % 5) / 5 * Math.PI), [120, 98, 112]); } return b; }
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const e = x % 190 < 9 || y < 26 || Math.abs(y - 214) < 4, low = y > 250; if (low) b.set(x, y, tone([[16, 14, 28], [30, 26, 46], [48, 42, 66]], 0.45 + (noise(x * 0.4, y * 0.4) - 0.5) * 0.4 - (y - 250) * 0.001, x, y)); else if (e) b.set(x, y, tone([[12, 11, 22], [26, 24, 42], [52, 50, 78]], x % 190 < 3 ? 0.9 : 0.4, x, y)); }
  for (let y = 278; y < 290; y++) for (let x = 404; x < 730; x++) b.set(x, y, y < 281 ? [126, 96, 88] : [70, 48, 52]); for (const x of [416, 708]) b.rect(x, 290, 9, 84, [46, 34, 44]);
  b.glow(486, 236, 120, [80, 150, 255], 0.5 * screen, 6); for (let y = 0; y < 62; y++) for (let x = 0; x < 98; x++) { const e = x < 3 || y < 3 || x > 94 || y > 58, ln = (y - 6) % 8 < 3 && x > 8 && x < 20 + 70 * noise(Math.floor((y - 6 + t * 26) / 8) * 2.7, 4); b.set(438 + x, 206 + y, e ? [30, 28, 44] : screen > 0 ? (ln ? [220, 236, 255] : [44, 86, 170]) : [14, 14, 26]); } b.rect(482, 268, 10, 10, [40, 36, 54]); b.rect(464, 275, 46, 4, [40, 36, 54]);
  [[570, 5], [614, 9], [650, 7]].forEach(([x, n], q) => { for (let i = 0; i < n; i++) b.rect(x + ((i * 5 + q) % 4), 275 - i * 4, 36, 3, i & 1 ? [206, 200, 206] : [160, 154, 170]); }); b.rect(545, 262, 14, 16, [190, 80, 70]); b.rect(559, 266, 4, 8, [190, 80, 70]);
  return b;
}
/** Before birth: warm dark, fluid, the wall of the womb pulsing with her heart. */
export function womb(b, t, { beat = 0, light = 0 } = {}) {
  const R = [[26, 4, 20], [62, 10, 32], [122, 26, 44], [196, 62, 58], [255, 140, 96], [255, 220, 180]];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const d = Math.hypot((x - 380) / 330, (y - 200) / 190) * (1 - 0.03 * beat), v = Math.abs(Math.sin(x * 0.021 + 5 * noise(x * 0.008, y * 0.01) + y * 0.013)) < 0.05 + 0.03 * beat && d > 0.72 ? 0.24 : 0; b.set(x, y, tone(R, 0.6 - Math.abs(d - 0.86) * 0.9 - (d < 0.8 ? 0.12 : 0) + (fbm(x * 0.012 + t * 0.05, y * 0.014) - 0.5) * 0.35 + v + 0.09 * beat + light * (0.55 - d * 0.2), x, y, 1)); }
  for (let i = 0; i < 40; i++) { const x = (i * 61 + t * 7) % W, y = (i * 37 + 12 * Math.sin(t * 0.6 + i)) % H; b.mix(x, y, [255, 190, 150], 0.6); b.mix(x + 1, y, [255, 190, 150], 0.4); } return b;
}
/** The sea at the end of the road. dusk 0..1, night 0..1; scroll moves the shore past. */
export function sea(b, t, { dusk = 0, night = 0, scroll = 0 } = {}) {
  const D = [[120, 168, 214], [178, 208, 228], [240, 232, 214]], K = [[86, 74, 140], [208, 118, 130], [255, 192, 122]], N = [[8, 12, 38], [20, 28, 70], [50, 58, 110]], mixT = (k, x, y) => { const a = tone(D, k, x, y, 1), c = tone(K, k, x, y, 1), n = tone(N, k, x, y, 1); return a.map((v, i) => lerp(lerp(v, c[i], dusk), n[i], night)); }, sx = 520, sy = lerp(110, 176, dusk);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let c;
    if (y < 198) { c = mixT(y / 198, x, y); const cl = fbm((x + t * 2) * 0.008, y * 0.035 + 2); if (cl > 0.58) c = c.map((v, i) => lerp(v, lerp(250, [60, 66, 110][i], night), Math.round((cl - 0.58) * 10) / 6)); if (night > 0.5 && noise(x * 1.7, y * 1.9) > 0.985) c = [214, 224, 255]; const d = Math.hypot(x - sx, y - sy); if (d < 17) c = night > 0.5 ? [236, 240, 255] : [255, 236, 190]; }
    else { const edge = 296 + 9 * Math.sin(t * 0.55) + 6 * Math.sin((x + scroll) * 0.013) + 4 * Math.sin((x + scroll) * 0.037 + 1); if (y < edge) { const p = (y - 198) / 98, w = Math.sin((y - 198) * (1.5 - p) + 4 * noise(x * 0.012 * (1.4 - p) + t * 0.1, y * 0.06) + t * 0.7), g = Math.exp(-(((x - sx) / (26 + p * 60)) ** 2)); c = tone([[38, 84, 126], [64, 122, 160], [118, 176, 196], [210, 232, 230]], 0.32 + p * 0.22 + w * 0.13 + g * 0.35 * (0.5 + 0.5 * w), x, y); const k2 = mixT(0.5, x, y); c = c.map((v, i) => lerp(lerp(v, v * 0.6 + k2[i] * 0.4, dusk), v * [0.24, 0.32, 0.52][i], night)); if (edge - y < 5 + 2 * noise(x * 0.1, t)) c = c.map((v) => lerp(v, lerp(250, 150, night), 0.75)); }
      else { const wet = smooth(edge + 26, edge, y); c = tone([[150, 122, 96], [196, 164, 124], [228, 200, 156]], 0.6 + (noise((x + scroll) * 0.4, y * 0.5) - 0.5) * 0.5 - wet * 0.4, x, y).map((v, i) => lerp(v * [1, 1 - 0.18 * dusk, 1 - 0.1 * dusk][i], v * [0.22, 0.27, 0.44][i], night)); } }
    b.set(x, y, c); }
  b.glow(sx, sy, 90, night > 0.5 ? [150, 180, 255] : [255, 210, 140], 0.4, 8); return b;
}
