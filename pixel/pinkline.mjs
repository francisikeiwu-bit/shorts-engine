// The taking, close up, 440 x 620: she leans over the marble table of the booth and the pink lines go up through a rolled note. Same woman and same room as booth.mjs.
import { Buf, clamp, lerp, smooth, noise } from './lib.mjs';
import { canvas } from './sets.mjs';
import { figure } from './cast.mjs';
import { item } from './props.mjs';

const W = 440, H = 620, TOP = 418, b = new Buf(W, H), still = {}, SIGN = -1, PINK = [255, 96, 186], HOT = [255, 190, 232], MINT = [90, 240, 200], SUN = [255, 190, 90], INK = [22, 11, 26];
/** the lines on the tray: where each starts (near her) and ends */
export const LINES = [[[214, 462], [322, 450]], [[222, 488], [334, 476]], [[230, 514], [346, 502]]];
function base() {
  if (still.a) return still.a; const s = new Buf(W, H), put = (x, y, c, k = 1) => s.set(x, y, c.map((v) => Math.min(255, v * 255 * k)));
  const leaf = (x0, y0, a, n, c) => { for (let k = 0; k < n; k++) { const q = k / n, x = x0 + Math.cos(a) * k + 18 * q * q, y = y0 + Math.sin(a) * k + 44 * q * q, w = 27 * Math.sin(Math.PI * Math.min(1, q * 1.05)) ** 0.7, A = a + 0.8 * q; for (let v = -w; v <= w; v++) { if (k % 8 < 2 && Math.abs(v) > 4) continue; const X = Math.round(x - Math.sin(A) * v + Math.abs(v) * 0.5 * Math.cos(a)), Y = Math.round(y + Math.cos(A) * v * 0.8); if (Y < TOP - 110) for (const d of [0, 1]) put(X + d, Y, c, Math.abs(v) < 1.5 ? 1.5 : 0.75 + 0.45 * q); } } };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const g = Math.hypot(x - 330, (y - 120) * 0.9) / 420; put(x, y, [lerp(0.46, 0.17, clamp(g)), lerp(0.1, 0.05, clamp(g)), lerp(0.34, 0.2, clamp(g))], 0.94 + 0.12 * noise(x * 0.06, y * 0.06)); }
  for (let i = 0; i < 20; i++) leaf((i * 137) % 480 - 20, (i * 83) % 250, -2.6 + noise(i, 3) * 5, 108, [[0.1, 0.38, 0.34], [0.08, 0.26, 0.32], [0.2, 0.42, 0.3]][i % 3]);
  for (let i = 0; i < 6; i++) { const cx = 20 + i * 82; for (let y = TOP - 130; y < TOP; y++) for (let x = cx - 39; x < cx + 39; x++) { const u = (x - cx) / 39, top = TOP - 96 - 34 * Math.sqrt(Math.max(0, 1 - u * u)); if (y > top && x >= 0 && x < W) put(x, y, [0.8, 0.24, 0.46], (0.55 + 0.42 * (1 - u * u)) * (Math.abs(u) > 0.95 ? 0.5 : 1)); } }
  for (let y = TOP; y < H; y++) for (let x = 0; x < W; x++) { const d = y - TOP, v = Math.abs(Math.sin(x * 0.016 + y * 0.03 + 5 * noise(x * 0.012, y * 0.02))), vein = v < 0.05; put(x, y, d < 5 ? [1, 0.8, 0.42] : vein ? [0.55, 0.42, 0.56] : [0.84, 0.72, 0.84], (d < 5 ? 1 - d * 0.08 : 0.74 - 0.18 * d / 200) * (0.97 + 0.06 * noise(x * 0.3, y * 0.3))); }
  for (let y = 434; y < 536; y++) { const sk = (536 - y) * 0.16, x0 = 186 - sk * -0.4, x1 = 372 + sk * 0.2; for (let x = Math.round(x0); x < x1; x++) { const e = Math.min(x - x0, x1 - x, y - 434, 535 - y), sh = Math.abs(((x + y * 0.9) % 130) - 64) < 9; put(x, y, e < 3 ? [0.95, 0.72, 0.34] : sh ? [0.24, 0.16, 0.36] : [0.1, 0.06, 0.18]); } for (let x = 0; x < 6; x++) s.mix(Math.round(x1) + x, y + 4, [20, 8, 30], 0.35); } // a black glass tray
  return (still.a = s);
}
/** What is left of a line, k 0 whole .. 1 gone; it goes from her side outwards. */
function powder([a, z], k, seed) { for (let i = 0; i < 900; i++) { const q = noise(i * 1.7, seed); if (q < k) { if (noise(i, seed + 3) > 0.045) continue; } const r = noise(i * 7.3, seed + 1) + noise(i * 3.1, seed + 9) - 1, h = 5.2 * Math.sin(Math.PI * clamp(0.06 + q * 0.9)) ** 0.4, x = lerp(a[0], z[0], q), y = lerp(a[1], z[1], q) + r * h; b.rect(Math.round(x), Math.round(y), 1 + (i % 4 === 0), 1, r < -0.25 ? [255, 222, 242] : r < 0.25 ? [255, 130, 200] : [206, 54, 142]); } if (k < 0.95) for (let j = 0; j < 4; j++) { const q = lerp(k, 1, (j + 0.5) / 4); b.glow(lerp(a[0], z[0], q), lerp(a[1], z[1], q), 20, PINK, 0.3, 4); } }
/** o: down 0..1 leaning to the tray, line: which one (0..2), pull 0..1 how much of it is gone, gone: lines already finished, up 0..1 head back after it, heat 0..1, bags on the table */
export function pinkline(look, t, { down = 1, line = 0, pull = 0, gone = 0, up = 0, heat = 0, shake = 0, beat = 0, bags = 1, face = 'rest' } = {}) {
  b.copy(base()); const L = LINES[line], at = [lerp(L[0][0], L[1][0], pull), lerp(L[0][1], L[1][1], pull) - 2], busy = pull > 0 && pull < 1 && up < 0.2;
  for (const [x, y, c, r] of [[70, 70, MINT, 30], [390, 60, PINK, 44], [300, 150, SUN, 22], [150, 30, PINK, 26], [420, 210, MINT, 20]]) { const R = r * (0.9 + 0.2 * beat); b.glow(x + 8 * Math.sin(t + r), y, R * 2, c, 0.35 + 0.25 * beat, 5); }
  LINES.forEach((l, i) => powder(l, i < gone ? 1 : i === line ? pull : 0, i * 20 + 1));
  for (let i = 0; i < bags; i++) item(b, 'vial', 'dusk', 398 - i * 6, 470 + i * 46, 0, t, { liquid: PINK, fill: i ? 0.15 : 0.6, scale: 1.9 });
  const sh = shake * 2 * Math.sin(t * 43), k = smooth(0, 1, down) * (1 - 0.8 * smooth(0, 1, up)), rot = lerp(0.2, 0.7, k) * SIGN - 0.5 * up * SIGN, head = [lerp(128, 176, k) + pull * 60 * k + line * 5 * k - 10 * up + sh, lerp(196, 318, k) + line * 20 * k - 20 * up + (busy ? 2 * Math.sin(t * 9) : 0)];
  let tip = at, nose = [0, 0];
  const f = figure(b, look, 'dusk', t, { x: 0, y: 0, H: 1120, flip: true, face: busy || up > 0.3 ? 'shut' : face, keySide: 1, rot: rot, headAt: head, pose: { lean: lerp(0.35, 0.8, k), thigh: [-0.2, -0.2], shin: [0, 0], arm: [0.5, 0.2], fore: [1.2, 1.2], bob: 0, sit: 1 },
    hands: (l, n) => { nose = n; const low = [lerp(232, at[0], k), lerp(440, at[1], k)]; tip = [lerp(low[0], n[0] + 66, up), lerp(low[1], n[1] + 120, up)]; const from = k > 0.55 && up < 0.3 ? n : [tip[0] - 22, tip[1] - 78]; nose = from; return [[lerp(from[0], tip[0], 0.45) - 4, lerp(from[1], tip[1], 0.45) + 4], [150, 540]]; },
    carry: (B) => { const [x0, y0] = [nose[0] + 1, nose[1] - 3], [x1, y1] = tip, n = Math.ceil(Math.hypot(x1 - x0, y1 - y0)), px = -(y1 - y0) / n, py = (x1 - x0) / n; for (let i = 0; i <= n; i++) for (let w = -6; w <= 6; w += 0.5) { const q = i / n, e = Math.abs(w) > 4.9 || i < 1.2 || i > n - 1.2, x = Math.round(lerp(x0, x1, q) + px * w), y = Math.round(lerp(y0, y1, q) + py * w), s = 0.72 + 0.4 * Math.cos((w + 1.6) / 3.4), edge = Math.abs(((i * 0.5 + w * 1.4) % 17) - 8) < 0.8; B.set(x, y, e ? INK : (i % 23 < 3 ? [150, 190, 150] : edge ? [120, 160, 128] : [214, 232, 204]).map((v) => v * s)); } } });
  if (busy) { // the powder runs up to the note and into the nose
    for (let i = 0; i < 70; i++) { const q = (t * 2.6 + i / 70) % 1, a = i * 2.4, r = (1 - q) * 30 * noise(i, 5), x = tip[0] + Math.cos(a) * r, y = tip[1] + Math.sin(a) * r * 0.35 + 3; b.rect(Math.round(x), Math.round(y), 1 + (i % 3 === 0), 1, i % 2 ? HOT : [255, 130, 200]); if (i % 5 === 0) b.glow(x, y, 9, PINK, 0.4, 3); }
    for (let i = 0; i < 26; i++) { const q = (t * 3 + i / 26) % 1; if (q < 0.78) continue; b.rect(Math.round(lerp(tip[0], nose[0], q) + 3 * (noise(i, 2) - 0.5)), Math.round(lerp(tip[1], nose[1], q)), 2, 2, HOT, 0.7); } b.glow(nose[0], nose[1], 34, PINK, 0.55, 4); }
  const hp = f.head; if (up > 0.2 || gone > 0) { for (let i = 0; i < 26; i++) { const a = i * 2.4, r = 9 * noise(i, 8); b.rect(Math.round(f.pose.x ? noseAt(f)[0] + Math.cos(a) * r : 0), Math.round(noseAt(f)[1] + 3 + Math.sin(a) * r * 0.5), 1, 1, HOT, 0.9); } } // what stays round the nostril
  if (heat > 0) { b.glow(hp[0] + 20, hp[1] + 60, 190, [255, 70, 50], 0.22 * heat * (0.7 + 0.3 * beat), 6); for (let i = 0; i < 20 * heat; i++) { const q = (t * 0.5 + i / 20) % 1; b.rect(Math.round(hp[0] - 20 + ((i * 29) % 80)), Math.round(hp[1] + 20 + 130 * q), 2, 4, [200, 230, 255], 1 - q); } }
  return [b, { nose: noseAt(f), head: hp, hand: f.hand, tray: [290, 480], line: at }];
  function noseAt(g) { const p = g.pose, S = look.size * p.size, c = Math.cos(p.rot), s = Math.sin(p.rot), x = -106, y = 30; return [p.x - (x * c - y * s) * S, p.y + (x * s + y * c) * S]; }
}
