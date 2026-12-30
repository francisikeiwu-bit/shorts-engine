// The ADHD episode's room and person: a student seen whole, from the side, at a desk at night, so the restless leg is in the picture.
import { Buf, noise, clamp, lerp, tone, bayer } from './lib.mjs';
import { shade, LIGHT } from './people.mjs';
import { figure, headPoint } from './cast.mjs'; // head, neck and body are one piece there

const W = 440, H = 740, FLOOR = 664, DESK = 494, WIN = [262, 66, 156, 214], LAMP = [396, 392], CLOCK = [70, 268];
export const spots = { book: [322, 478], phone: [408, 484], clock: CLOCK, knee: [262, 560] };
export const LOOK = { baby: 0, size: 1, wide: 0.92, fem: 1, lash: 1, style: 'bun', hair: [0.2, 0.14, 0.17], skin: [0.74, 0.49, 0.35], lip: [0.66, 0.3, 0.3], iris: [0.42, 0.28, 0.18], glasses: true, ring: true, f: { nose: 0.05, bridge: -0.1, lips: 0.1, cheek: 0.2 }, cloth: [0.18, 0.68, 0.64] };
const H0 = 590, SEAT = 562, TOR = 0.29 * H0, HS = 0.15 * H0 / 292;
const PINK = [1, 0.5, 0.6], YEL = [1, 0.85, 0.3], MINT = [0.45, 0.9, 0.7], SKY = [0.5, 0.75, 1];

function paint() {
  const b = new Buf(W, H), alb = new Float32Array(W * H * 3), sl = new Float32Array(W * H);
  const put = (x, y, c, s = 0) => { x = Math.round(x); y = Math.round(y); if (x < 0 || y < 0 || x >= W || y >= H) return; const i = y * W + x; alb[i * 3] = c[0]; alb[i * 3 + 1] = c[1]; alb[i * 3 + 2] = c[2]; sl[i] = s; };
  const box = (x, y, w, h, c, wood) => { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const e = Math.min(i, j, w - 1 - i, h - 1 - j); put(x + i, y + j, e < 1 ? c.map((v) => v * 0.3) : c, (i < 3 || j < 3 ? 0.45 : i > w - 4 || j > h - 4 ? -0.35 : 0) + (wood && Math.sin(j * 0.7 + 5 * noise((i + x) * 0.02, (j + y) * 0.12)) > 0.5 ? -0.16 : 0)); } };
  for (let y = 0; y < FLOOR; y++) for (let x = 0; x < W; x++) { const u = (x % 40) - 20, v = ((y + (Math.floor(x / 40) & 1) * 20) % 40) - 20, on = Math.abs(Math.abs(u) + Math.abs(v) - 9) < 1.4; put(x, y, y > 540 ? (x % 26 < 1 ? [0.16, 0.26, 0.3] : [0.26, 0.42, 0.46]) : on ? [0.4, 0.58, 0.6] : [0.3, 0.45, 0.5], (noise(x * 0.3, y * 0.3) - 0.5) * 0.12); }
  box(0, 536, W, 7, [0.6, 0.66, 0.66]); box(0, FLOOR - 10, W, 10, [0.6, 0.66, 0.66]);
  for (let y = FLOOR; y < H; y++) for (let x = 0; x < W; x++) { const r = Math.floor((y - FLOOR) / 15), e = (y - FLOOR) % 15 < 1 || (x + r * 57) % 128 < 1; put(x, y, e ? [0.2, 0.12, 0.1] : [0.5, 0.33, 0.24], 0.3 * (noise(x * 0.03 + r * 9, y * 0.5) - 0.5)); }
  for (let y = -26; y < 27; y++) for (let x = -200; x < 200; x++) { const q = (x / 198) ** 2 + (y / 25) ** 2; if (q < 1) put(190 + x, 704 + y, q > 0.9 || (q > 0.55 && q < 0.64) ? [0.95, 0.8, 0.5] : [0.62, 0.26, 0.42], (x + y) & 1 ? 0.12 : -0.06); }
  // wall: planner, sticky notes, shelf of half-read books, clock
  box(24, 330, 74, 66, [0.94, 0.92, 0.88]); for (let y = 0; y < 64; y++) for (let x = 0; x < 72; x++) if (y < 11 || x % 12 < 1 || y % 12 < 1) put(25 + x, 331 + y, y < 11 ? [0.3, 0.55, 0.85] : [0.6, 0.6, 0.64]);
  [[112, 338, PINK], [140, 332, YEL], [116, 368, MINT], [146, 364, SKY], [174, 344, YEL], [32, 406, MINT], [62, 410, PINK]].forEach(([X, Y, c], q) => { for (let y = 0; y < 21; y++) for (let x = 0; x < 21; x++) put(X + x + Math.round(y * 0.1 * (q & 1 ? 1 : -1)), Y + y, y % 6 === 4 && x > 3 && x < 17 - (y * 5 + q * 3) % 8 ? [0.2, 0.18, 0.25] : c, y > 17 ? -0.25 : 0.1); });
  box(14, 214, 214, 9, [0.58, 0.38, 0.24], 1); for (let x = 112, q = 0; x < 216; q++) { const w = 9 + ((q * 7) % 8), h = 34 + ((q * 13) % 20), c = [PINK, [0.3, 0.6, 0.75], YEL, MINT, [0.6, 0.45, 0.8]][q % 5].map((v) => v * 0.82); box(x, 214 - h, w, h, c); for (let i = 1; i < w - 1; i++) { put(x + i, 214 - h + 7, [0.95, 0.9, 0.8]); put(x + i, 214 - h + 9, [0.95, 0.9, 0.8]); } x += w; }
  for (let y = -17; y < 18; y++) for (let x = -17; x < 18; x++) if (Math.hypot(x, y) < 17) put(56 + x, 196 + y, Math.abs(y - x * 0.2) < 3 ? [0.95, 0.8, 0.5] : [0.85, 0.48, 0.3], (-x - y) / 40); for (let x = -28; x < 29; x++) if (Math.abs(x) > 15) for (let k = 0; k < 3; k++) put(56 + x, 196 + x * 0.24 + k, [0.95, 0.85, 0.6]); // planet ornament
  for (let y = -27; y < 28; y++) for (let x = -27; x < 28; x++) { const r = Math.hypot(x, y); if (r < 26) put(CLOCK[0] + x, CLOCK[1] + y, r > 22 ? [0.85, 0.34, 0.3] : r > 17 && Math.abs(Math.sin(Math.atan2(y, x) * 6)) < 0.13 ? [0.2, 0.2, 0.26] : [0.95, 0.93, 0.88], r > 22 ? 0.2 : 0); }
  box(WIN[0], WIN[1], WIN[2], WIN[3], [0.84, 0.86, 0.88]); box(WIN[0] - 6, WIN[1] + WIN[3] - 2, WIN[2] + 12, 9, [0.9, 0.92, 0.94]);
  for (let y = 52; y < 316; y++) for (const [X, w] of [[240, 38], [410, 30]]) for (let x = 0; x < w; x++) put(X + x + Math.round(3 * Math.sin(y * 0.03)), y, [0.86, 0.42, 0.34], 0.5 * Math.sin(x * 0.55)); box(232, 46, 208, 6, [0.5, 0.34, 0.24]);
  // desk: a top seen slightly from above, drawers, one leg; school bag beneath
  box(214, DESK, 226, 13, [0.72, 0.47, 0.29], 1); for (let y = DESK - 17; y < DESK; y++) for (let x = 222 + (DESK - y) * 0.6; x < W; x++) put(x, y, Math.sin(y * 1.3 + 6 * noise(x * 0.012, y * 0.1)) > 0.55 ? [0.58, 0.37, 0.23] : [0.68, 0.45, 0.28], 0.25);
  box(222, DESK + 13, 11, FLOOR + 20 - DESK - 13, [0.56, 0.36, 0.23], 1); box(372, DESK + 13, 68, FLOOR + 20 - DESK - 13, [0.6, 0.39, 0.25], 1); for (const y of [0, 1, 2]) { box(379, DESK + 22 + y * 54, 60, 47, [0.7, 0.46, 0.29], 1); box(400, DESK + 40 + y * 54, 18, 5, [0.9, 0.75, 0.4]); }
  return [alb, sl, b];
}
/** o: phone 0..1 screen, page, dawn 0..1, beat, hour (decimal), jig 0..1 leg, slump, look 0..1 towards the phone, reach 0..1 for it, face */
export function makeStudy() {
  const [alb, sl] = paint(), night = new Buf(W, H), day = new Buf(W, H), b = new Buf(W, H);
  for (const [B, L, src, reach, amb] of [[night, LIGHT.lamp, LAMP, 235, 0.2], [day, { amb: [0.1, 0.09, 0.14], key: [1.1, 0.72, 0.5], rim: [0.4, 0.4, 0.8], fill: [0.75, 0.62, 0.7] }, [360, 180], 420, 0.42]]) for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x, m = (1.15 / (1 + (Math.hypot(x - src[0], y - src[1]) / reach) ** 2)) * (1 + sl[i]); B.set(x, y, shade([alb[i * 3], alb[i * 3 + 1], alb[i * 3 + 2]], L, m, 0.3 * (1 + sl[i]) * clamp((250 - x) / 250), amb + sl[i] * 0.2, x, y)); }
  /** Everything the figure needs, from the state of the room. down 0..1: face in both hands. flop 0..1: asleep on the book. sip 0..1: hand to mouth. */
  const pose = (o) => {
    const s = o.slump || 0, r = o.reach || 0, d = o.down || 0, fl = o.flop || 0, sip = o.sip || 0, lean = lerp(lerp(0.2, 0.06, s), 0.42, Math.max(d, 0)) + fl * 0.66, rot = lerp(-0.26, -0.1, s) + (o.look || 0) * 0.08 + (o.tilt || 0) - d * 0.16 + fl * 0.12 + sip * 0.3, j = o.jig || 0;
    const p = { x: 128, y: 700, H: H0, seat: SEAT, flip: true, face: o.face || 'rest', rot, trousers: [0.32, 0.33, 0.52], shoes: [0.92, 0.88, 0.82], pose: { lean, thigh: [1.45, 1.4], shin: [0, 0.1], arm: [0.7, 0.75], fore: [1.6, 1.56], bob: 0, sit: 1, foot: [Math.max(0, j) * 0.42, 0] }, feet: [[268, 680 - Math.max(0, j) * 9], [250, 680]] };
    const hp = head(p), face = headPoint(LOOK, hp, -62, 6), mouth = headPoint(LOOK, hp, -96, 74), mixP = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
    let near = mixP([304, 474], [380, 462], r), far = [330, 470]; near = mixP(near, face, d * (1 - fl)); far = mixP(far, [face[0] + 5, face[1] - 6], d * (1 - fl)); near = mixP(near, mouth, sip); if (fl) { near = mixP(near, [326, 484], fl); far = mixP(far, [340, 480], fl); }
    p.hands = [near, far]; return p;
  };
  const head = (p) => { const l = p.pose.lean, hr = p.rot - l * 0.5, nb = [p.x + Math.sin(l) * TOR, SEAT - Math.cos(l) * TOR]; return { x: nb[0] + (70 * Math.cos(hr) - 152 * Math.sin(hr)) * HS, y: nb[1] - (70 * Math.sin(hr) + 152 * Math.cos(hr)) * HS, rot: hr, size: HS, flip: true }; };
  function draw(t, o = {}) {
    const { phone = 0, page = 0, dawn = 0, noon = 0, beat = 0, hour = 23 } = o; b.copy(night);
    if (dawn > 0) for (let i = 0; i < b.d.length; i++) b.d[i] += (day.d[i] - b.d[i]) * dawn * 0.85;
    for (let y = WIN[1] + 7; y < WIN[1] + WIN[3] - 7; y++) for (let x = WIN[0] + 16; x < 410; x++) { // town outside
      if (Math.abs(x - 340) < 3 || Math.abs(y - 160) < 3) continue; const k = (y - WIN[1]) / WIN[3], col = Math.floor(x / 23), roof = 250 - noise(col * 3.1, 7) * 82, n = tone([[10, 14, 40], [18, 32, 74], [40, 56, 108]], k, x, y), d = tone([[86, 90, 164], [226, 130, 140], [255, 200, 130]], k, x, y); const z = noon > 0 ? tone([[70, 140, 214], [120, 186, 236], [196, 226, 244]], k, x, y) : d; let c = n.map((v, i) => lerp(v, lerp(d[i], z[i], noon), dawn));
      if (y > roof) c = x % 23 > 3 && x % 23 < 20 && x % 6 > 1 && y % 10 > 4 && noise(Math.floor(x / 6) * 2.3 + Math.floor(t * 0.4 + col) * 0.01, Math.floor(y / 10) * 3.7) > 0.6 + dawn * 0.4 ? [255, 206, 120] : [18 + dawn * (46 + 40 * noon), 20 + dawn * (28 + 70 * noon), 44 + dawn * (40 + 70 * noon)]; else if (dawn < 0.5 && noise(x * 1.7, y * 1.9) > 0.972) c = [200, 214, 255]; b.set(x, y, c);
    }
    if (dawn < 0.4) { b.glow(372, 108, 26, [150, 180, 255], 0.5, 4); for (let y = -9; y <= 9; y++) for (let x = -9; x <= 9; x++) if (Math.hypot(x, y) < 9 && Math.hypot(x + 4, y - 2) > 7.4) b.set(372 + x, 108 + y, [240, 244, 255]); }
    const hand = (a, l, w, c) => { for (let q = 0; q < w; q++) b.line(CLOCK[0] + q, CLOCK[1], CLOCK[0] + q + Math.sin(a) * l, CLOCK[1] - Math.cos(a) * l, c); }; hand(hour / 12 * Math.PI * 2, 10, 3, [40, 36, 50]); hand(hour * Math.PI * 2, 16, 2, [40, 36, 50]); hand(Math.floor(t / (60 / 128)) * Math.PI / 30, 17, 1, [220, 60, 50]);
    b.rect(38, 574, 116, 13, [44, 60, 82]); b.rect(38, 574, 116, 3, [92, 120, 150]); b.rect(92, 587, 8, 82, [40, 44, 60]); b.rect(94, 587, 2, 82, [110, 120, 140]); for (const s of [-1, 1]) for (let i = 0; i < 46; i++) b.rect(96 + s * i, 668 + i * 0.28, 2, 6, [40, 44, 60]); for (const s of [-42, 40]) b.rect(92 + s, 683, 9, 9, [24, 24, 34]); b.rect(28, 408, 13, 172, [40, 56, 78]); b.rect(28, 408, 3, 172, [92, 120, 150]); // chair
    const f = pose(o), L = dawn > 0.5 ? 'day' : 'lamp', r = figure(b, LOOK, L, t, f);
    // book on the desk, the line being read lit
    const [X, Y] = spots.book; for (let j = -8; j < 9; j++) for (let i = -46; i <= 46; i++) { const x = X + i - j * 0.9, y = Y + j - Math.round(7 * Math.abs(Math.sin(i * 0.068))) + 3, e = Math.abs(i) > 44 || Math.abs(j) > 7; b.set(x, y, e ? [130, 84, 70] : Math.abs(i) < 1.5 ? [160, 130, 110] : j % 4 === 0 && Math.abs(i) < 40 && noise(i * 0.5, j * 3) > 0.35 ? (i < 0 && j === [-4, 0, 4][Math.floor(page) % 3] ? [220, 70, 40] : [110, 90, 96]) : [246, 228, 196]); }
    // lamp
    const [lx, ly] = LAMP, on = 1 - dawn * 0.85; b.rect(416, 384, 4, 94, [54, 50, 68]); b.line(418, 384, lx, 366, [54, 50, 68]); b.line(418, 386, lx, 368, [130, 126, 150]); b.rect(404, 476, 28, 6, [54, 50, 68]); for (let y = 0; y < 26; y++) { const w = 8 + y * 0.72; for (let x = -w; x <= w; x++) b.set(lx + x, ly - 28 + y, tone([[20, 80, 90], [40, 150, 150], [150, 230, 210]], 0.5 + x / w * -0.3 + y / 90, lx + x | 0, y)); } b.rect(lx - 9, ly - 3, 18, 5, [255, 246, 200], on); b.glow(lx, ly + 6, 80, [255, 170, 70], (0.42 + 0.1 * beat) * on, 6);
    for (let y = 0; y < 80; y++) for (let x = -20 - y * 0.8; x < 20 + y * 0.8; x++) if (bayer(x + 99 | 0, y) < 0.5) b.add(lx + x, ly + y, [255, 170, 80], 0.09 * on * (1 - y / 90));
    // phone leaning on the lamp
    const [px, py] = spots.phone, bz = phone > 0.5 ? Math.round(1.5 * Math.sin(t * 95)) : 0; if (phone > 0) b.glow(px, py - 16, 66, [90, 170, 255], 0.8 * phone * (0.8 + 0.4 * beat), 5); if (!(o.reach > 0.5)) phoneAt(px + bz, py - 16, phone);
    if (o.reach > 0.5) { const [hx, hy] = r.hand; b.glow(hx + 8, hy - 22, 60, [90, 170, 255], 0.7 * phone, 5); phoneAt(hx + 10, hy - 18, phone); }
    if (o.glass) { const gx = 356, gy = 482; for (let y = -26; y < 5; y++) for (let x = -9; x <= 9; x++) { const e = Math.abs(x) > 7 || y > 2; b.mix(gx + x, gy + y, e ? [226, 240, 250] : y > -17 ? [120, 190, 224] : [170, 200, 210], e ? 0.85 : 0.5); } b.rect(gx - 5, gy - 22, 2, 20, [250, 255, 255]); }
    if (o.capsule > 0) { const [hx, hy] = r.hand; capsuleAt(b, hx + 5, hy - 5, 1, o.capsule); }
    if (o.chaos > 0) words(b, t, o.chaos, point(o, 10, -60), o.fall || 0);
    return b;
  }
  /** The page comes loose: words lift off the book and circle her head, more and faster as chaos rises; fall drops them all. */
  const INK = [[255, 226, 140], [255, 110, 190], [120, 226, 255], [250, 240, 220], [255, 130, 90]];
  function words(b, t, k, [cx, cy], fall) {
    for (let i = 0; i < 60; i++) {
      const on = clamp(k * 1.35 - noise(i * 3.1, 5) * 0.9 + 0) * 3; if (on <= 0) continue; const w = 7 + Math.floor(noise(i * 5.3, 1) * 20), R = 66 + noise(i * 2.7, 9) * 118, sp = 0.7 + noise(i * 1.3, 3) * 1.5, a = i * 2.4 + t * sp * (1 + k), rise = Math.min(1, on), x0 = spots.book[0] + (i % 9) * 8 - 34, y0 = spots.book[1] - 4;
      const x = lerp(x0, cx + Math.cos(a) * R, rise), y = lerp(y0, cy + Math.sin(a) * R * 0.72 - 10, rise) + fall * fall * (700 + 300 * noise(i, 7)), c = INK[i % 5], n = Math.max(2, Math.floor(w / 5)); if (y > 690) continue;
      b.glow(x, y, 16, c, 0.3, 2); for (let q = 0, X = Math.round(x - w); q < n; q++, X += 9) for (const [u, v] of [[0, 0], [0, 1], [0, 2], [0, 3], [1, (q * 3 + i) % 4], [2, 0], [2, 1], [2, 2], [2, 3], [1, (q + i) % 3]]) if ((q * 7 + u * 3 + v * 5 + i) % 4) { b.rect(X + u * 2 + 1, Math.round(y) + v * 2 + 1, 2, 2, [14, 10, 24]); b.rect(X + u * 2, Math.round(y) + v * 2, 2, 2, c); }
    }
  }
  const phoneAt = (px, py, phone) => { for (let j = -19; j < 20; j++) for (let i = -11; i < 12; i++) { const e = Math.abs(i) > 9 || Math.abs(j) > 17, n = Math.floor((j + 16) / 9); b.set(px + i, py + j, e ? [24, 22, 36] : phone > 0.05 ? (Math.abs(i) < 8 && (j + 16) % 9 > 1 && n >= 0 && n < Math.ceil(phone * 3) ? (i < -3 ? [[255, 90, 120], [255, 196, 70], [90, 220, 160]][n % 3] : [236, 244, 255]) : [48, 92, 190]) : [14, 14, 26]); } };
  const point = (o, x, y) => headPoint(LOOK, head(pose(o)), x, y);
  return { draw, point, W, H };
}

/** A plain two-part capsule, no brand: scale 1 in the room, larger in the close-ups. */
export function capsuleAt(b, cx, cy, k, a = 1) { b.glow(cx, cy, 24 * k, [120, 255, 214], 0.55 * a, 4); const L = 6 * k, r = 3.4 * k; for (let y = -r - 1; y <= r + 1; y++) for (let x = -L - r - 1; x <= L + r + 1; x++) { const d = Math.hypot(Math.max(0, Math.abs(x) - L), y); if (d > r + 0.6) continue; const X = Math.round(cx + x * 0.94 - y * 0.34), Y = Math.round(cy + x * 0.34 + y * 0.94); b.set(X, Y, d > r - 0.5 ? [28, 40, 56] : y < -r * 0.35 && x < L ? [255, 255, 255] : x < 0 ? [236, 240, 238] : [150, 226, 208]); } }
