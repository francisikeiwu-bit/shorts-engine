// A small comedy club, 760 x 400: the corridor behind the curtain, and the stage with its brick wall, spotlight and full house.
import { Buf, clamp, lerp, smooth, noise, TAU, text, textW } from './lib.mjs';
import { canvas, floor, W, H, FLOOR } from './sets.mjs';
import { figure, headPoint, POSE } from './cast.mjs';
import { holding, crumbs } from './props.mjs';

const b = new Buf(W, H), still = {}, brick = (put, c, y1, warm = 0) => { for (let y = 0; y < y1; y++) for (let x = 0; x < W; x++) { const r = Math.floor(y / 13), u = (x + (r & 1) * 15) % 30, m = u < 2 || y % 13 < 2, n = noise(Math.floor((x + (r & 1) * 15) / 30) * 3.7, r * 5.1) - 0.5; put(x, y, m ? c.map((v) => v * 0.45) : c.map((v, i) => v * (1 + n * 0.45) + warm * (i ? 0 : 0.05)), m ? -0.3 : u < 4 || y % 13 < 4 ? 0.25 : 0); } };
const drape = (box, x, y, w, h, c) => box(x, y, w, h, c, { f: (i, j) => c.map((v) => v * (0.62 + 0.42 * Math.sin(i * 0.42 + 0.5 * Math.sin(j * 0.02)) * 0.8 + 0.1)) });
const set = (mode) => (still[mode] ??= mode === 'wings' ? canvas('lamp', [300, 90], ({ put, box, disc }) => {
  brick(put, [0.24, 0.42, 0.46], FLOOR); floor(put, [0.42, 0.3, 0.24]); for (let x = 0; x < W; x++) for (let y = FLOOR - 9; y < FLOOR; y++) put(x, y, [0.16, 0.2, 0.26]);
  box(208, 60, 132, 150, [0.5, 0.32, 0.2], { wood: 1 }); box(220, 72, 108, 126, [0.3, 0.44, 0.52], { f: (i, j) => ((i + j) % 46 < 9 ? [0.5, 0.68, 0.76] : [0.26, 0.4, 0.5]) }); // mirror
  box(190, 222, 176, 10, [0.6, 0.4, 0.24], { wood: 1 }); box(200, 232, 12, 76, [0.42, 0.27, 0.18]); box(344, 232, 12, 76, [0.42, 0.27, 0.18]); box(232, 204, 14, 18, [0.86, 0.5, 0.4]); box(252, 210, 22, 12, [0.4, 0.66, 0.6]); disc(312, 214, 12, 7, [0.9, 0.86, 0.76]);
  box(382, 92, 62, 84, [0.92, 0.84, 0.62], { f: (i, j) => (j < 26 ? [0.86, 0.3, 0.34] : j % 11 < 3 && i > 8 && i < 54 - (j % 5) * 3 ? [0.3, 0.24, 0.3] : [0.94, 0.87, 0.68]) }); // tonight's running order
  drape(box, 560, 0, 200, 316, [0.74, 0.16, 0.24]); box(480, 196, 9, 112, [0.5, 0.5, 0.56]); box(470, 188, 60, 8, [0.5, 0.5, 0.56]);
  for (const [x, y, w, h] of [[66, 246, 96, 62], [84, 198, 66, 48]]) { box(x, y, w, h, [0.2, 0.22, 0.28]); box(x + 5, y + 5, w - 10, h - 10, [0.28, 0.3, 0.38]); box(x + w / 2 - 9, y + 8, 18, 5, [0.75, 0.75, 0.8]); } // flight cases
  box(24, 0, 6, 306, [0.7, 0.56, 0.36]); box(36, 0, 6, 306, [0.62, 0.48, 0.3]);
}, { reach: 260, amb: 0.34 }) : canvas('lamp', [430, 40], ({ put, box }) => {
  brick(put, [0.62, 0.28, 0.22], 296, 1); for (let y = 296; y < H; y++) for (let x = 0; x < W; x++) put(x, y, y < 318 ? ((x + 7 * Math.floor((y - 296) / 6)) % 58 < 2 || (y - 296) % 7 < 1 ? [0.3, 0.17, 0.12] : [0.62, 0.38, 0.24]) : y < 340 ? [0.16, 0.09, 0.12] : [0.05, 0.03, 0.08], y < 299 ? -0.4 : 0);
  drape(box, 0, 0, 176, 306, [0.7, 0.14, 0.24]); drape(box, 640, 0, 120, 306, [0.7, 0.14, 0.24]);
  box(520, 226, 40, 7, [0.66, 0.46, 0.3], { wood: 1 }); for (const x of [524, 550]) box(x, 233, 5, 72, [0.44, 0.3, 0.2]); box(534, 206, 11, 20, [0.7, 0.84, 0.94]);
}, { reach: 230, amb: 0.2 }));
const CROWD = Array.from({ length: 34 }, (_, i) => ({ x: (i % 17) * 47 + (i > 16 ? 22 : 0) + 10 * noise(i, 3), y: i > 16 ? 392 : 366, r: 14 + 4 * noise(i * 3, 1), h: noise(i * 7, 5), p: i * 2.4 }));
/** laugh 0..1: shoulders shake and arms fly up; the people sit between us and the stage, dark against its light. */
function crowd(t, laugh, look) { for (const c of CROWD) { const y = c.y - laugh * 7 * Math.abs(Math.sin(t * 13 + c.p)) + Math.sin(t * 0.8 + c.p), x = c.x + laugh * 3 * Math.sin(t * 9 + c.p) + look * 2, col = [26 + 14 * c.h, 14 + 8 * c.h, 34 + 18 * c.h];
  if (laugh > 0.3 && c.h > 0.45) for (const s of [-1, 1]) { const q = 0.5 + 0.5 * Math.sin(t * 16 + c.p), hx = x + s * lerp(24, 6, q), hy = y - 34; for (let k = 0; k <= 10; k++) for (let j = -4; j < 5; j++) b.rect(lerp(x + s * 20, hx, k / 10) + j, lerp(y + 26, hy, k / 10), 1, 4, Math.abs(j) > 3 ? [190, 110, 90] : col); }
  for (let j = -c.r - 4; j < 60; j++) for (let i = -34; i < 35; i++) { const head = Math.hypot(i / c.r, j / (c.r + 3)), body = j > c.r + 2 ? Math.abs(i) - (20 + 12 * smooth(c.r, c.r + 20, j)) : 9; if (head > 1 && body > 0) continue; const rim = head < 1 ? head > 0.86 && j < 2 : body > -1.6 || j < c.r + 4; b.set(x + i, y + j, rim ? [214, 120, 92] : col); } } }
function mic(x, y, cable = 1) { if (cable) { b.rect(x - 1, y + 6, 3, 296 - y, [150, 152, 170]); b.rect(x + 1, y + 6, 1, 296 - y, [70, 70, 92]); b.rect(x - 13, 300, 27, 4, [110, 112, 130]); } for (let j = -7; j < 8; j++) for (let i = -6; i < 7; i++) if (i * i + j * j < 40) b.set(x + i, y + j, i * i + j * j > 28 ? [40, 40, 56] : (i + j) & 1 ? [120, 122, 142] : i + j < -3 ? [240, 240, 250] : [178, 180, 200]); b.rect(x - 3, y + 7, 7, 13, [40, 40, 56]); }
/** o: mode 'wings' | 'stage', x, face, clutch 0..1 hands on the stomach, run (phase) for running, up 0..1 arms thrown up, breathe 0..1, growl 0..1, laugh 0..1, eat 0..1 a sandwich from hand to mouth, eaten bites gone, bit seconds since the last bite, shake */
export function club(look, t, { mode = 'wings', x = 420, face = 'rest', clutch = 0, run = 0, up = 0, breathe = 0, growl = 0, laugh = 0, eat = -1, eaten = 0, bit = -1, shake = 0, beat = 0, sign = 0, dim = 0 } = {}) {
  b.copy(set(mode)); const stage = mode === 'stage', light = 'lamp', gy = stage ? 312 : 354, HH = stage ? 224 : 256, z = HH / 256, X = x + shake * 1.6 * Math.sin(t * 47), dir = run < 0 ? -1 : 1;
  if (stage) { for (let y = 0; y < 316; y++) for (let i = 0; i < W; i++) { const w = 46 + y * 0.36, d = Math.abs(i - 420 - (y - 316) * 0.12), k = smooth(w, w - 22, d); if (k > 0) b.add(i, y, [96, 76, 44], k * (0.42 + 0.1 * beat)); else b.mix(i, y, [16, 6, 30], 0.42 + 0.4 * dim); } for (let i = 0; i < 40; i++) { const px = 330 + noise(i * 3.3, 1) * 190, py = (noise(i * 5.1, 2) * 300 - t * 9 * (0.4 + noise(i, 9)) + 900) % 300; b.rect(px + 5 * Math.sin(t + i), py, 1, 1, [255, 236, 190], 0.7); } }
  else { for (let i = 0; i < 14; i++) { const [lx, ly] = i < 5 ? [214 + i * 30, 66] : i < 10 ? [214 + (i - 5) * 30, 204] : [i < 12 ? 214 : 334, 112 + (i % 2) * 46], on = 0.75 + 0.25 * beat; b.rect(lx - 3, ly - 3, 7, 7, [255, 232, 170]); b.glow(lx, ly, 24, [255, 190, 90], 0.32 * on, 4); }
    for (let y = 0; y < 330; y++) for (let i = 556; i < 566; i++) b.add(i, y, [255, 170, 110], 0.6 - 0.05 * Math.abs(i - 560)); b.glow(560, 200, 90, [255, 150, 90], 0.26, 5);
    b.rect(462, 34, 92, 28, [30, 10, 24]); b.rect(465, 37, 86, 22, sign ? [70, 14, 20] : [40, 16, 24]); const c = sign && Math.sin(t * 13.4) > -0.4 ? [255, 90, 80] : [120, 50, 56]; text(b, 'ON AIR', 508 - textW('ON AIR', 2) / 2, 41, c, 2); if (sign) b.glow(508, 48, 60, [255, 60, 50], 0.5, 4); }
  const flip = dir > 0, ph = t * 11, hold = [X + 36 * z, gy - 118 * z + 3 * Math.sin(t * 9) * clutch], hold2 = [X + 30 * z, gy - 128 * z], br = breathe * (0.5 - 0.5 * Math.cos(t * TAU / 3.75));
  const held = eat >= 0 ? holding('sandwich', eat, { rest: [X + (eaten > 3 ? lerp(52, 36, smooth(0.6, 1.1, bit)) : 52), 236], light, t, eaten, gone: eaten > 3 }) : null;
  let hands = null, pose = { ...POSE.stand(t), lean: 0.02 + 0.2 * clutch - 0.05 * up + 0.03 * br, bob: 0.012 * beat * (laugh || 0) };
  if (run) { pose = { ...POSE.walk(ph, 1.15), lean: 0.22 }; hands = [[X + dir * 36, gy - 116], null]; } else if (clutch > 0.05) { pose.thigh = [0.2 * clutch, 0.06]; pose.shin = [-0.16 * clutch, -0.1]; hands = [hold, hold2]; } else if (eat >= 0) hands = held.hands;
  else if (up > 0.02) { pose.arm = [0.3 + 2.0 * up, -0.2 - 1.9 * up]; pose.fore = [1.0 + 1.7 * up + 0.12 * Math.sin(t * 8), -0.2 - 2.4 * up]; } else if (stage) hands = [[X + 54 * z, gy - 150 * z], null];
  const f = figure(b, look, light, t, { x: X, y: gy - br * 1.5, H: HH + br * 3, flip, face, rot: 0.16 * clutch - 0.1 * up - 0.1 * br, hands, pose, carry: held?.carry });
  if (eat >= 0) crumbs(b, f.lips || [X + 24, gy - 190], bit, [230, 180, 110]);
  const bel = [f.hip[0] + 5 * dir, f.hip[1] - 32 * z];
  if (stage) mic(Math.round(420 + 52), Math.round(gy - 200 * z));
  if (clutch > 0.2 && !growl) for (let i = 0; i < 6; i++) { const a = t * 3 + i * TAU / 6, r = 13 + 6 * Math.sin(t * 5 + i * 2), w = Math.abs(Math.sin(t * 17 + i)), px = bel[0] + 18 * dir + Math.cos(a) * r, py = bel[1] + Math.sin(a) * r * 0.8; b.glow(px, py, 9, [190, 110, 255], 0.5 * clutch, 3); for (const s of [-1, 1]) b.rect(Math.round(px + (s > 0 ? 1 : -1 - 3 * w)), Math.round(py - 2 - 2 * w), 1 + Math.round(3 * w), 4, [226, 170, 255], clutch); b.rect(Math.round(px), Math.round(py) - 2, 1, 5, [60, 20, 80], clutch); }
  if (growl > 0) for (let n = 0; n < 5; n++) { const k = (t * 1.7 + n / 5) % 1, r = 12 + 118 * k; for (let i = 0; i < 260; i++) { const a = i / 260 * TAU, w = r + 5 * Math.sin(a * 11 + t * 26); b.mix(bel[0] + Math.cos(a) * w, bel[1] + Math.sin(a) * w * 0.8, [190, 240, 90], growl * (1 - k)); b.mix(bel[0] + Math.cos(a) * (w + 1), bel[1] + Math.sin(a) * w * 0.8, [90, 150, 40], growl * (1 - k)); } b.glow(...bel, 30, [170, 230, 80], 0.2 * growl, 4); }
  if (stage) { crowd(t, laugh, 0); if (laugh > 0.2) for (let i = 0; i < 16; i++) { const k = (t * 0.55 + i / 16) % 1, hx = 60 + noise(i * 9, Math.floor(t * 0.55 + i / 16)) * 640, hy = 350 - k * 210; text(b, 'HA', Math.round(hx), Math.round(hy), [[255, 206, 92], [255, 130, 200], [120, 230, 255]][i % 3], 2 + (i % 2)); } }
  return [b, { head: f.head, hand: f.hand, belly: [bel[0] + 14 * dir, bel[1]], mic: [472, gy - 200 * z], foot: f.foot, crowd: [430, 356], brow: headPoint(look, f.pose, 0, -70) }];
}
