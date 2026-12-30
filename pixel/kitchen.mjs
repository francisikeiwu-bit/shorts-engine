// Her kitchen, seen whole: a quiet morning, the moment a sound from the street turns it back into that road, and 3 AM.
import { Buf, noise, fbm, tone, clamp, lerp, smooth, bayer, ramp, TAU } from './lib.mjs';
import { shade } from './people.mjs';
import { figure, headPoint } from './cast.mjs';
import { DRIVER } from './car.mjs';

export const W = 440, H = 740, FLOOR = 640;
const WIN = [30, 250, 158, 178], TOP = 500, HOOK = [212, 316], CLOCK = [318, 262];
export const spots = { window: [110, 340], keys: [HOOK[0], HOOK[1] + 16], clock: CLOCK, counter: [150, TOP], floor: [176, 668] };
const MORN = { amb: [0.13, 0.12, 0.14], key: [1.08, 0.94, 0.7], rim: [0.45, 0.4, 0.5], fill: [0.76, 0.72, 0.74] }, MOON = { amb: [0.04, 0.05, 0.11], key: [0.36, 0.5, 0.95], rim: [0.42, 0.26, 0.3], fill: [0.24, 0.3, 0.55] }, ROAD = { amb: [0.03, 0.03, 0.08], key: [1.25, 1.12, 0.92], rim: [0.2, 0.3, 0.8], fill: [0.2, 0.26, 0.52] };
const mixL = (a, b, k) => Object.fromEntries(Object.keys(a).map((q) => [q, a[q].map((v, i) => lerp(v, b[q][i], k))]));

export function makeKitchen() {
  const alb = new Float32Array(W * H * 3), sl = new Float32Array(W * H), b = new Buf(W, H), LIT = [];
  const put = (x, y, c, s = 0) => { x = Math.round(x); y = Math.round(y); if (x < 0 || y < 0 || x >= W || y >= H) return; const i = y * W + x; alb[i * 3] = c[0]; alb[i * 3 + 1] = c[1]; alb[i * 3 + 2] = c[2]; sl[i] = s; };
  const box = (x, y, w, h, c, wood) => { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const e = Math.min(i, j, w - 1 - i, h - 1 - j); put(x + i, y + j, e < 1 ? c.map((v) => v * 0.32) : c, (i < 3 || j < 3 ? 0.4 : i > w - 4 || j > h - 4 ? -0.32 : 0) + (wood && Math.sin(j * 0.7 + 5 * noise((i + x) * 0.02, (j + y) * 0.12)) > 0.5 ? -0.14 : 0)); } };
  const disc = (cx, cy, rx, ry, c) => { for (let j = -ry; j <= ry; j++) for (let i = -rx; i <= rx; i++) { const q = (i / rx) ** 2 + (j / ry) ** 2; if (q < 1) put(cx + i, cy + j, q > 1 - 2.4 / Math.min(rx, ry) ? c.map((v) => v * 0.35) : c, -(i / rx) * 0.4 - (j / ry) * 0.35); } };
  const SAGE = [0.44, 0.58, 0.47], CREAM = [0.88, 0.76, 0.56], WOOD = [0.72, 0.48, 0.3], RUST = [0.84, 0.42, 0.26], BLUE = [0.3, 0.5, 0.7], WHITE = [0.93, 0.9, 0.86];
  for (let y = 0; y < FLOOR; y++) for (let x = 0; x < W; x++) { const u = (x % 36) - 18, v = ((y + (Math.floor(x / 36) & 1) * 18) % 36) - 18, leaf = Math.abs(u * 0.9 + Math.sin(v * 0.4)) < 1 && Math.abs(v) < 7 || Math.hypot(Math.abs(u) - 3.4, v + 2) < 2.2; put(x, y, leaf ? [0.76, 0.6, 0.4] : CREAM, (noise(x * 0.4, y * 0.4) - 0.5) * 0.1); }
  for (let y = 436; y < TOP; y++) for (let x = 0; x < 330; x++) { const r = Math.floor((y - 436) / 16), X = x + (r & 1) * 13, e = (y - 436) % 16 < 1 || X % 26 < 1, q = noise(Math.floor(X / 26) * 3.1, r * 5.7); put(x, y, e ? [0.86, 0.84, 0.8] : BLUE.map((v) => v * (0.82 + q * 0.4)), e ? 0 : (X % 26 < 4 ? 0.3 : 0)); }
  box(0, 432, 330, 5, WHITE); box(0, 182, W, 8, WHITE); // ledges
  // top cupboards behind the labels, with plates
  for (const x of [-6, 104, 214]) { box(x, 30, 108, 148, SAGE, 1); box(x + 10, 42, 88, 124, SAGE.map((v) => v * 1.12), 1); box(x + 88, 128, 5, 22, [0.9, 0.75, 0.4]); }
  box(326, 0, 114, 182, SAGE.map((v) => v * 0.9), 1);
  box(WIN[0], WIN[1], WIN[2], WIN[3], WHITE); box(WIN[0] - 8, WIN[1] + WIN[3] - 2, WIN[2] + 16, 9, WHITE);
  for (let y = 236; y < 300; y++) for (let x = WIN[0] - 8; x < WIN[0] + WIN[2] + 8; x++) { const e = 286 + 6 * Math.abs(Math.sin(x * 0.13)); if (y < e) put(x, y, (x >> 3) + (y >> 3) & 1 ? RUST : [0.95, 0.9, 0.82], 0.4 * Math.sin(x * 0.4)); } box(WIN[0] - 14, 232, WIN[2] + 28, 5, WOOD);
  // hooks with the car keys
  box(HOOK[0] - 13, HOOK[1] - 8, 27, 9, WOOD, 1); for (const x of [-7, 0, 7]) box(HOOK[0] + x - 1, HOOK[1] - 1, 3, 5, [0.9, 0.75, 0.4]);
  disc(...CLOCK, 23, 23, RUST); disc(...CLOCK, 18, 18, WHITE); for (let i = 0; i < 12; i++) put(CLOCK[0] + Math.sin(i / 12 * TAU) * 15, CLOCK[1] - Math.cos(i / 12 * TAU) * 15, [0.2, 0.2, 0.25]);
  // fridge with drawings and magnets
  box(344, 300, 100, 350, [0.82, 0.86, 0.84]); box(344, 408, 100, 3, [0.4, 0.44, 0.46]); box(352, 366, 6, 32, [0.55, 0.58, 0.6]); box(352, 424, 6, 60, [0.55, 0.58, 0.6]);
  box(378, 322, 34, 42, WHITE); for (let i = 0; i < 9; i++) for (let q = -i; q <= i; q++) put(395 + q, 330 + i, RUST); box(388, 339, 14, 14, [0.95, 0.8, 0.4]); box(374, 440, 44, 34, [0.95, 0.9, 0.72]); for (let i = 0; i < 5; i++) box(379, 446 + i * 5, 34 - (i * 9) % 14, 1, [0.4, 0.4, 0.5]); for (const [x, y, c] of [[395, 322, BLUE], [396, 440, RUST], [424, 384, SAGE]]) disc(x, y, 4, 4, c);
  // counter, cupboards beneath, sink and tap, kettle, bread, plant
  box(-4, TOP + 13, 236, FLOOR + 6 - TOP - 13, SAGE, 1); for (const x of [4, 82, 158]) { box(x, TOP + 24, 68, 104, SAGE.map((v) => v * 1.14), 1); box(x + 10, TOP + 34, 48, 84, SAGE, 1); box(x + 54, TOP + 40, 5, 18, [0.9, 0.75, 0.4]); } box(-4, FLOOR - 4, 236, 12, [0.24, 0.26, 0.26]);
  box(-4, TOP, 244, 14, WOOD, 1); for (let y = TOP - 14; y < TOP; y++) for (let x = 0; x < 236 - (TOP - y) * 0.5; x++) put(x, y, Math.sin(y * 1.3 + 6 * noise(x * 0.012, y * 0.1)) > 0.5 ? [0.66, 0.44, 0.27] : [0.78, 0.54, 0.34], 0.25);
  for (let y = 0; y < 9; y++) for (let x = 62 - y * 0.4; x < 134 - y * 0.4; x++) put(x, TOP - 12 + y, y < 1 || y > 7 ? [0.8, 0.84, 0.86] : [0.4, 0.45, 0.5], y < 2 ? 0.4 : -0.1); for (let i = 0; i < 40; i++) { const a = i / 39 * Math.PI, X = 100 - Math.cos(a) * 11, Y = TOP - 42 - Math.sin(a) * 11; box(Math.round(X), Math.round(Y), 4, 4, [0.78, 0.82, 0.86]); } box(111, TOP - 42, 4, 32, [0.78, 0.82, 0.86]); box(89, TOP - 42, 4, 8, [0.78, 0.82, 0.86]);
  disc(38, TOP - 24, 19, 17, RUST); box(28, TOP - 44, 20, 5, RUST.map((v) => v * 0.8)); disc(38, TOP - 47, 4, 4, [0.2, 0.2, 0.24]); for (let i = 0; i < 12; i++) box(55 + i, TOP - 30 - i, 4, 5, RUST); for (let i = 0; i < 40; i++) { const a = Math.PI + i / 39 * Math.PI; box(Math.round(38 + Math.cos(a) * 17), Math.round(TOP - 42 + Math.sin(a) * 20), 3, 3, [0.2, 0.2, 0.24]); }
  box(150, 408, 22, 20, RUST); // plant pot on the sill
  for (let y = FLOOR; y < H; y++) for (let x = 0; x < W; x++) { const p = 1 + (y - FLOOR) / 70, X = (x - 220) / p + 400, r = Math.floor(Math.log(p) * 9), ck = (Math.floor(X / 34) + r) & 1; put(x, y, ck ? [0.82, 0.74, 0.62] : [0.5, 0.36, 0.32], (noise(x * 0.3, y * 0.3) - 0.5) * 0.12 - (y < FLOOR + 12 ? 0.35 : 0)); }
  for (const [L, reach, amb] of [[MORN, 330, 0.4], [MOON, 230, 0.3], [ROAD, 120, 0.24]]) { const B = new Buf(W, H); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x, q = (1.1 / (1 + (Math.hypot(x - 110, y - 345) / reach) ** 2)) * (1 + sl[i]), beamy = L === MORN ? smooth(24, 0, Math.abs((x - 170) - (y - 430) * 0.55) - 44) * (y > 430 ? 0.5 : 0) : 0; B.set(x, y, shade([alb[i * 3], alb[i * 3 + 1], alb[i * 3 + 2]], L, q * 0.85 + beamy, 0.2 * clamp((x - 250) / 190) * (1 + sl[i]), amb + sl[i] * 0.2, x, y)); } LIT.push(B); }
  const G = [250, 688]; let last = null;
  /** o: night 0..1, flash 0..1 the road breaks in, act: hold | startle | chest | watch, k 0..1 into it, hour, car 0..1 passing outside, keys, mug: hand | air | table | gone, fall seconds since it dropped, face, breath */
  const pose = (o, t) => {
    const k = o.k ?? 1, br = Math.sin(t * (o.breath || 1.6)) * (o.gasp || 0.4), y = G[1], f = { x: G[0], y, H: 500, keySide: -1, face: o.face || 'rest', rot: 0.02 + 0.008 * br, feet: [[G[0] - 10, y - 14], [G[0] + 18, y - 18]] }, p = { lean: 0.02 + 0.008 * br, thigh: [0, 0], shin: [0, 0], arm: [0.25, 0.2], fore: [1.3, 1.2], bob: 0 };
    if (o.act === 'startle') { p.lean = lerp(0.02, -0.16, k); p.drop = 0.035 * k; f.rot = -0.1 * k; p.arm = [lerp(0.25, 0.75, k), lerp(0.2, 0.95, k)]; p.fore = [lerp(1.3, 2.35, k), lerp(1.2, 2.2, k)]; }
    else if (o.act === 'chest') { p.lean = lerp(0.02, 0.2, k) + 0.02 * br; p.drop = 0.02 * k; f.rot = 0.1 * k + 0.03 * br; p.arm = [lerp(0.25, -0.22, k), 0.55]; p.fore = [lerp(1.3, 2.5, k) + 0.04 * br, 1.0]; f.hands = [null, k > 0.4 ? [206, TOP - 6] : null]; }
    else if (o.act === 'watch') { p.lean = 0.12 + 0.008 * br; f.rot = 0.02; p.arm = [0.5, 0.6]; p.fore = [1, 1.1]; f.hands = [[200, TOP - 5], [190, TOP - 9]]; }
    else { p.arm = [0.35, 0.22]; p.fore = [1.62 + 0.02 * br, 1.35]; }
    return { ...f, rot: f.rot + (o.look || 0), pose: p };
  };
  const mugAt = (X, Y, L, a = 0) => { X = Math.round(X); Y = Math.round(Y); const c = Math.cos(a), s = Math.sin(a), S = (i, j, v) => b.set(X + i * c - j * s, Y + i * s + j * c, v); for (let j = -9; j <= 9; j += 0.7) for (let i = -8; i <= 8; i += 0.7) { const e = Math.abs(i) > 6.8 || Math.abs(j) > 7.8; S(i, j, e ? [16, 24, 40] : j < -6 ? [90, 50, 30] : shade(Math.abs(j) < 1.6 ? [0.95, 0.9, 0.8] : [0.28, 0.6, 0.72], L, 0.6 - i * 0.04, 0, 0.35, X + 50, Y)); } for (let q = 0; q < 40; q++) { const A = q / 39 * Math.PI - Math.PI / 2; S(8 + Math.cos(A) * 5, Math.sin(A) * 5, [20, 40, 60]); S(8 + Math.cos(A) * 4, Math.sin(A) * 4, [90, 170, 190]); } };
  function draw(t, o = {}) {
    const { night = 0, flash = 0, hour = 8, car = -1, keys = 1, mug = 'hand', beat = 0 } = o, [day, moon, road] = LIT;
    for (let i = 0; i < b.d.length; i++) { let v = day.d[i]; if (night > 0) v = lerp(v, moon.d[i], night); if (flash > 0) v = lerp(v, road.d[i], flash); b.d[i] = v; }
    const L = mixL(mixL(MORN, MOON, night), ROAD, flash), dark = Math.max(night, flash);
    for (let y = 286; y < WIN[1] + WIN[3] - 7; y++) for (let x = WIN[0] + 7; x < WIN[0] + WIN[2] - 7; x++) { // the street
      if (Math.abs(x - WIN[0] - WIN[2] / 2) < 3) continue; if (y < 286 + 6 * Math.abs(Math.sin(x * 0.13))) continue;
      const k = (y - 280) / 140; let d = tone(ramp('#8cc0e2', '#c6e2ea', '#f8ecd2'), k * 1.3, x, y, 1), n = tone(ramp('#080c24', '#101a40', '#1e2c5c'), k * 1.2, x, y, 1), h = Math.floor((x + 7) / 46), hx = (x + 7) % 46, roof = 322 + (h % 2) * 9 + Math.abs(hx - 23) * 0.55;
      if (y > roof) { const w = (hx > 8 && hx < 18 || hx > 28 && hx < 38) && y > 352 && y < 368; d = y < roof + 3 ? [110, 60, 56] : w ? [120, 160, 180] : [[206, 140, 110], [222, 196, 150], [170, 130, 140]][h % 3]; n = w && h === 1 && hx > 20 ? [255, 206, 120] : y < roof + 3 ? [20, 20, 44] : [24, 28, 56]; }
      if (y > 392) { d = y < 396 ? [196, 190, 180] : [120, 118, 126]; n = y < 396 ? [50, 54, 84] : [24, 26, 48]; } b.set(x, y, d.map((v, i) => lerp(lerp(v, n[i], night), [6, 8, 22][i] * (1 + k), flash)));
    }
    const inW = (x, y) => x > WIN[0] + 7 && x < WIN[0] + WIN[2] - 7 && y > 293 && y < WIN[1] + WIN[3] - 7 && Math.abs(x - WIN[0] - WIN[2] / 2) >= 3;
    if (car >= 0 && car <= 1 && flash < 0.5) { const X = lerp(-40, 260, car); for (let j = 0; j < 24; j++) for (let i = -34; i < 34; i++) { const top = j < 10, w = top ? Math.abs(i) < 14 + j * 0.9 : true, x = Math.round(X + i), y = 382 + j; if (!w || !inW(x, y)) continue; b.set(x, y, top ? (Math.abs(i) < 11 + j * 0.8 && j > 1 && Math.abs(i) > 1 ? [70, 100, 130] : [150, 40, 46]) : j > 20 ? [40, 20, 34] : i > 30 ? [255, 246, 200] : i < -31 ? [255, 70, 60] : [190, 54, 54]); } for (const w of [-20, 20]) for (let j = -6; j < 7; j++) for (let i = -6; i < 7; i++) if (Math.hypot(i, j) < 6.4 && inW(X + w + i, 405 + j)) b.set(X + w + i, 405 + j, Math.hypot(i, j) < 2.6 ? [170, 170, 180] : [22, 20, 30]); }
    if (flash > 0) { const r = lerp(2, 24, flash); for (const s of [-1, 1]) b.glow(110 + s * lerp(8, 34, flash), 350, 30 + 130 * flash, [255, 236, 190], 0.7 * flash, 7); for (const s of [-1, 1]) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) { const x = 110 + s * lerp(8, 34, flash) + i, y = 350 + j; if (Math.hypot(i, j) < r && inW(x, y)) b.set(x, y, [255, 254, 244]); } }
    // plant, keys, clock hands
    for (let i = 0; i < 13; i++) { const a = -Math.PI / 2 + (i - 6) * 0.2 + 0.03 * Math.sin(t * 1.4 + i), l = 24 + (i * 7) % 16; for (let q = 0; q < l; q++) { const k = q / l, X = 161 + Math.cos(a) * q + (i - 6) * k * k * 1.6, Y = 408 + Math.sin(a) * q + k * k * 9, w = 2.4 * Math.sin(k * Math.PI) + 0.5; for (let z = -w; z <= w; z++) b.set(X + z, Y, shade([0.3, 0.62, 0.34], L, 0.7 - z * 0.1, 0, 0.3, X | 0, Y | 0)); } }
    if (keys) { const a = 0.06 * Math.sin(t * 1.3) + (o.act === 'startle' ? 0.25 * Math.sin(t * 22) : 0), X = HOOK[0], Y = HOOK[1] + 3; for (let q = 0; q < 24; q++) b.set(X + Math.cos(q / 24 * TAU) * 4, Y + 4 + Math.sin(q / 24 * TAU) * 4, shade([0.8, 0.82, 0.86], L, 0.7, 0, 0.4, q, 1)); for (const [d, c, l] of [[-0.24, [0.85, 0.72, 0.36], 15], [0.12, [0.16, 0.16, 0.2], 19]]) for (let q = 6; q < l + 6; q++) { const w = q < 13 ? 3 : 1.4; for (let z = -w; z <= w; z++) b.set(X + Math.sin(a + d) * q + z, Y + Math.cos(a + d) * q, shade(c, L, 0.7 - z * 0.1, 0, 0.35, q, z + 9 | 0)); } }
    { const hand = (a, l, w, c) => { for (let q = 0; q < w; q++) b.line(CLOCK[0] + q, CLOCK[1], CLOCK[0] + q + Math.sin(a) * l, CLOCK[1] - Math.cos(a) * l, c); }; hand(hour / 12 * TAU, 8, 2, [36, 30, 46]); hand(hour * TAU, 13, 2, [36, 30, 46]); hand(Math.floor(t / (60 / 128)) * TAU / 60, 14, 1, [220, 60, 50]); }
    for (let i = 0; i < 26 && night < 1 && flash < 0.5; i++) { const x = 90 + ((noise(i, 2) * 220 + t * 6 * (noise(i, 5) - 0.3)) % 220), y = 400 + ((noise(i, 8) * 240 - t * 5) % 240 + 240) % 240; b.mix(x, y, [255, 244, 200], 0.6 * (1 - dark)); } // dust in the light
    for (let i = -58; i < 60; i++) for (let j = -8; j < 9; j++) if ((i / 58) ** 2 + (j / 8) ** 2 < 1) b.mix(G[0] + 4 + i, G[1] + 2 + j, [24, 10, 30], 0.45); // contact shadow
    if (mug === 'table') mugAt(178, TOP - 14, L);
    const f = pose(o, t), look = o.wide ? { ...DRIVER, f: { ...DRIVER.f, eye: 3.5, brow: -1 } } : DRIVER; last = figure(b, { ...look, cloth: o.robe ? [0.42, 0.44, 0.66] : [0.66, 0.38, 0.6], legs: [0.3, 0.32, 0.42], shoes: [0.86, 0.6, 0.62] }, L, t, f);
    if (mug === 'hand') { const [hx, hy] = last.hand; mugAt(hx - 5, hy - 5, L); for (let i = 0; i < 26; i++) { const k = (t * 0.45 + i / 26) % 1; b.mix(hx - 5 + 4 * Math.sin(k * 7 + i + t), hy - 16 - k * 34, [255, 255, 255], 0.5 * (1 - k) * (1 - dark * 0.6)); } }
    if (o.fall >= 0) { const u = o.fall, hit = 0.42, X0 = 128, Y0 = 402; if (u < hit) mugAt(lerp(X0, 146, u / hit), Y0 + (678 - Y0) * (u / hit) ** 2, L, u * 7); else { const v = u - hit; for (let j = -7; j <= 7; j++) for (let i = -46; i <= 46; i++) { const q = (i / 46) ** 2 + (j / 7) ** 2 + (noise(i * 0.2, j * 0.4) - 0.5) * 0.7; if (q < smooth(0, 0.35, v)) b.mix(146 + i, 690 + j, [96, 52, 30], 0.75); } for (let i = 0; i < 16; i++) { const vx = (noise(i, 3) - 0.5) * 210, vy = -70 - 150 * noise(i, 6), T = Math.min(v, 2 * -vy / 620), X = 148 + vx * T, Y = 684 + (noise(i, 9) - 0.5) * 12 + vy * T + 310 * T * T, s = 2 + 3 * noise(i, 12); for (let q = -s; q <= s; q++) for (let p = -s; p <= s - Math.abs(q); p++) b.set(X + p, Y + q, p === -Math.round(s) || q > s - 1 ? [16, 30, 50] : i % 3 ? [80, 160, 186] : [240, 228, 206]); } if (v < 0.4) for (let i = 0; i < 26; i++) { const vx = (noise(i, 23) - 0.5) * 260, X = 148 + vx * v, Y = 684 - (60 + 120 * noise(i, 26)) * v + 330 * v * v; b.rect(Math.round(X), Math.round(Y), 2, 2, [130, 76, 44]); } } }
    if (flash > 0) { for (let i = 0; i < 230; i++) { const v = 420 + 200 * noise(i, 4), y = (noise(i, 7) * 760 + t * v) % 760, x = (noise(i, 2) * 500 + y * 0.34) % 500 - 30, l = 9 + 12 * noise(i, 9); for (let q = 0; q < l; q++) b.mix(x + q * 0.34, y + q, [200, 216, 246], 0.55 * flash); } for (let y = 200; y < H; y++) for (let x = 0; x < W; x++) { const a = flash * Math.exp(-Math.hypot(x - 110, (y - 350) * 1.1) / 120); if (a > 0.04) b.add(x, y, [255, 230, 180], Math.ceil(a * 9 - bayer(x, y)) / 9 * 0.5); } }
    return b;
  }
  const point = (x, y) => headPoint(DRIVER, last.pose, x, y);
  return { draw, point, get chest() { return [last.shoulder[0] - 12, last.shoulder[1] + 22]; }, get hand() { return last.hand; } };
}
