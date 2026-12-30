// The inside of a small car seen from the passenger side: rain and headlights at night, or the same road in daylight.
import { Buf, noise, fbm, tone, clamp, lerp, smooth, bayer, ramp, TAU } from './lib.mjs';
import { shade } from './people.mjs';
import { figure, headPoint } from './cast.mjs';

export const W = 440, H = 740;
/** Forties, freckled, ash-blonde ponytail, red jumper. */
export const DRIVER = { baby: 0, size: 1, wide: 1.14, belly: 0.5, fem: 1, lash: 1, style: 'pony', hair: [0.8, 0.62, 0.38], skin: [1.0, 0.76, 0.63], lip: [0.86, 0.42, 0.42], freckle: 1, iris: [0.32, 0.56, 0.36], cloth: [0.82, 0.2, 0.18], legs: [0.24, 0.3, 0.46], shoes: [0.42, 0.28, 0.2], f: { nose: -0.1, bridge: 0.1, lips: -0.1, chin: 0, heavy: 0.45, cheek: 0.7, brow: -0.2 } };
const NIGHT = { amb: [0.05, 0.05, 0.1], key: [0.42, 0.52, 0.95], rim: [0.75, 0.4, 0.2], fill: [0.34, 0.36, 0.6] }, BEAM = { amb: [0.12, 0.11, 0.12], key: [1.7, 1.55, 1.2], rim: [0.2, 0.24, 0.6], fill: [0.7, 0.68, 0.7] }, DAY = { amb: [0.14, 0.14, 0.16], key: [1.05, 0.93, 0.72], rim: [0.35, 0.5, 0.75], fill: [0.72, 0.74, 0.8] };
const mixL = (a, b, k) => Object.fromEntries(Object.keys(a).map((q) => [q, a[q].map((v, i) => lerp(v, b[q][i], k))]));
const inPoly = (p, x, y) => { let s = false; for (let a = 0, c = p.length - 1; a < p.length; c = a++) if (p[a][1] > y !== p[c][1] > y && x < ((p[c][0] - p[a][0]) * (y - p[a][1])) / (p[c][1] - p[a][1]) + p[a][0]) s = !s; return s; };
const SIDE = [[196, 236], [440, 226], [440, 462], [66, 470]], FRONT = [[-2, 222], [166, 226], [22, 462], [-2, 462]], WHEEL = [122, 494];

const mod = (a, n) => ((a % n) + n) % n; // the road runs through time zero, so times can be negative
export function makeCar() {
  const alb = new Float32Array(W * H * 3), sl = new Float32Array(W * H), glass = new Uint8Array(W * H), night = new Buf(W, H), beam = new Buf(W, H), day = new Buf(W, H), b = new Buf(W, H);
  const put = (x, y, c, s = 0) => { x = Math.round(x); y = Math.round(y); if (x < 0 || y < 0 || x >= W || y >= H) return; const i = y * W + x; alb[i * 3] = c[0]; alb[i * 3 + 1] = c[1]; alb[i * 3 + 2] = c[2]; sl[i] = s; glass[i] = 0; };
  const round = (x, y, w, h, r, c, f = null) => { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const dx = Math.max(r - i, i - (w - 1 - r), 0), dy = Math.max(r - j, j - (h - 1 - r), 0), d = r - Math.hypot(dx, dy); if (d < 0) continue; const e = Math.min(i, j, w - 1 - i, h - 1 - j, d); put(x + i, y + j, e < 1.2 ? c.map((v) => v * 0.3) : f ? f(i, j) : c, e < 5 ? (i < w / 2 && j < h / 2 ? 0.35 : -0.25) : 0); } };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    if (inPoly(SIDE, x, y) || inPoly(FRONT, x, y)) { glass[y * W + x] = 1; continue; }
    const roof = y < 236, n = (noise(x * 0.9, y * 0.9) - 0.5) * 0.16; if (roof) put(x, y, [0.5, 0.47, 0.5], n + (y > 206 ? 0.3 : 0) + 0.2 * Math.sin(x * 0.012)); else if (y < 474) put(x, y, [0.3, 0.29, 0.35], 0.2 + n);
    else { const d = y - 474; put(x, y, d < 9 ? [0.16, 0.15, 0.2] : d < 74 ? [0.42, 0.4, 0.46] : [0.3, 0.3, 0.38], n + (d === 9 ? 0.4 : 0) + (d > 72 && d < 76 ? -0.6 : 0)); }
  }
  for (const p of [SIDE, FRONT]) p.forEach((a, i) => { const c = p[(i + 1) % p.length]; for (let q = 0; q <= 500; q++) for (let w = -4; w <= 4; w++) for (let v = -4; v <= 4; v++) if (w * w + v * v < 18) { const x = lerp(a[0], c[0], q / 500) + w, y = lerp(a[1], c[1], q / 500) + v; if (y < 475) put(x, y, [0.1, 0.1, 0.14], w + v < -3 ? 0.9 : 0); } });
  // roof: sun visor, cabin light, handle
  round(60, 176, 116, 26, 10, [0.6, 0.56, 0.58]); round(250, 180, 60, 20, 8, [0.72, 0.7, 0.66]); round(330, 196, 84, 9, 4, [0.24, 0.23, 0.28]);
  // door: armrest, handle, speaker, pocket
  round(180, 556, 260, 24, 11, [0.24, 0.23, 0.3]); round(196, 506, 70, 18, 8, [0.62, 0.62, 0.68]); round(204, 511, 54, 8, 4, [0.16, 0.16, 0.2]);
  for (let y = -34; y < 35; y++) for (let x = -34; x < 35; x++) { const d = Math.hypot(x, y); if (d < 33) put(186 + x, 654 + y, d > 30 ? [0.5, 0.5, 0.56] : (x + 99) % 5 < 2 && (y + 99) % 5 < 2 ? [0.06, 0.06, 0.1] : [0.2, 0.2, 0.26], d > 30 ? 0.3 : 0); }
  // dashboard and column
  for (let y = 440; y < 610; y++) for (let x = 0; x < 150; x++) { const e = 112 - 0.0035 * (y - 500) ** 2 - (y < 470 ? (470 - y) * 1.6 : 0); if (x < e) put(x, y, x > e - 1.5 ? [0.05, 0.05, 0.08] : [0.25, 0.25, 0.32], x > e - 6 ? 0.5 : (noise(x * 0.8, y * 0.8) - 0.5) * 0.14 + (Math.abs(y - 540) < 1.4 ? -0.6 : 0)); }
  for (let y = 600; y < H; y++) for (let x = 0; x < 190; x++) { const e = 70 + 118 * Math.pow((y - 600) / 140, 0.7); if (x < e) put(x, y, x > e - 2 ? [0.4, 0.38, 0.44] : [0.13, 0.13, 0.18], (noise(x * 0.5, y * 0.5) - 0.5) * 0.3 + (x < 60 && y > 690 && y % 7 < 2 ? 0.5 : 0)); }
  for (const [B, L, src, r] of [[night, NIGHT, [70, 470], 330], [beam, BEAM, [20, 340], 420], [day, DAY, [240, 330], 520]]) for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x; if (glass[i]) continue; const q = (1.1 / (1 + (Math.hypot(x - src[0], y - src[1]) / r) ** 2)) * (1 + sl[i]); B.set(x, y, shade([alb[i * 3], alb[i * 3 + 1], alb[i * 3 + 2]], L, q * 0.8, 0.16 * (1 + sl[i]) * clamp((x - 150) / 290), 0.26 + sl[i] * 0.2, x, y)); }
  const pose = (o) => { const j = o.brace || 0, w = o.sway || 0; return { x: 306, y: 0, seat: 640, H: 800, rot: -0.04 + 0.1 * j + (o.nod || 0), face: o.face || 'rest', keySide: -1, pose: { lean: -0.08 - 0.05 * j + w, thigh: [1.42, 1.3], shin: [0.75, 0.62], arm: [0.7, 0.8], fore: [1.5, 1.6], bob: 0, sit: 1 }, hands: [[WHEEL[0] + 20, WHEEL[1] - 34], [WHEEL[0] - 4, WHEEL[1] - 60]] }; };
  const SKYN = ramp('#060818', '#0c1230', '#16204a', '#243364'), SKYD = ramp('#5f9fd8', '#8fc4e8', '#c4e2ec', '#f6ecd0');
  let last = null;
  /** o: road = distance travelled, rt = time of the rain (stop it to freeze the world), beam 0..1 oncoming headlights, day 0..1, brace 0..1, face, flash 0..1 white */
  function draw(t, o = {}) {
    const { road = t, rt = t, beam: bm = 0, day: dy = 0, beat = 0 } = o, lampX = mod(road * 150, 640) - 60, sweep = (1 - dy) * Math.exp(-(((lampX - 250) / 120) ** 2));
    for (let y = 220; y < 475; y++) for (let x = 0; x < W; x++) if (glass[y * W + x]) {
      const k = (y - 226) / 240, far = x - road * 60, near = x - road * 210; let n = tone(SKYN, k * 0.9, x, y, 1), d = tone(SKYD, k * 1.1, x, y, 1); const cl = fbm(far * 0.012 + 40, y * 0.03); if (cl > 0.56 && k < 0.6) { d = [250, 246, 238]; n = [22, 28, 58]; }
      const hill = 372 - 26 * fbm(far * 0.014, 3) * 1.6, tree = 420 - 74 * Math.pow(fbm(near * 0.02, 9), 1.2) - 12 * noise(near * 0.16, 2);
      if (y > hill) { n = [12, 18, 40]; d = tone(ramp('#5a8a60', '#86b070', '#b8cc84'), 0.4 + noise(far * 0.1, y * 0.2) * 0.5, x, y); } if (y > tree) { n = [7, 11, 26]; d = tone(ramp('#1e4a34', '#35704a', '#5f9a50', '#a4c862'), 0.25 + noise(near * 0.13, y * 0.16) * 0.7 - (y - tree) * 0.004, x, y); }
      if (y > 424) { const g = noise(near * 0.05, y * 0.6); n = g > 0.62 ? [40, 48, 82] : [15, 18, 36]; d = [128 + g * 22, 124 + g * 20, 132 + g * 16]; if (y > 446 && y < 451 && ((near % 120) + 120) % 120 < 66) { n = [120, 116, 110]; d = [246, 238, 214]; } } if (y > 414 && y < 418) { n = [50, 56, 84]; d = [206, 206, 212]; }
      b.set(x, y, dy <= 0 ? n : dy >= 1 ? d : n.map((v, i) => lerp(v, d[i], dy)));
    }
    if (dy < 0.6) { const X = lampX; for (let y = 262; y < 424; y++) b.rect(Math.round(X), y, 3, 1, [30, 34, 58], 1 - dy); for (let i = 0; i < 26; i++) b.rect(Math.round(X) - i, 260, 1, 3, [30, 34, 58], 1 - dy); b.glow(X - 26, 268, 74, [255, 170, 70], 0.75 * (1 - dy), 5); b.rect(Math.round(X) - 34, 263, 16, 5, [255, 236, 180], 1 - dy); b.glow(X - 26, 440, 34, [255, 160, 60], 0.4 * (1 - dy), 3); }
    if (bm > 0) { const r = lerp(3, 34, bm ** 2), X = lerp(74, 48, bm), Y = lerp(410, 352, bm); for (const s of [-1, 1]) b.glow(X + s * lerp(5, 38, bm ** 2), Y, 24 + 150 * bm, [255, 236, 190], 0.4 + 0.5 * bm, 7); for (const s of [-1, 1]) { const x = X + s * lerp(5, 38, bm ** 2); for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (Math.hypot(i, j) < r) b.set(x + i, Y + j, Math.hypot(i, j) > r * 0.75 ? [255, 236, 170] : [255, 255, 250]); } }
    if (dy < 1) for (let i = 0; i < 150; i++) { const v = 330 + 160 * noise(i, 4), y = 216 + mod(noise(i, 7) * 260 + rt * v, 262), x = mod(noise(i, 2) * W + (y - 216) * 0.34 + rt * 40, W), l = 7 + 9 * noise(i, 9); for (let q = 0; q < l; q++) b.mix(x + q * 0.34, y + q, bm > 0.3 ? [255, 246, 220] : [150, 180, 230], (0.4 + 0.4 * bm) * (1 - dy)); }
    if (dy < 1) for (let i = 0; i < 90; i++) { const k = mod(noise(i, 31) + rt * 0.05 * noise(i, 33), 1), x = noise(i, 21) * W + 3 * Math.sin(k * 30 + i), y = 228 + k * 232; b.mix(x, y, [220, 236, 255], 0.75 * (1 - dy)); b.mix(x, y + 1, [220, 236, 255], 0.5 * (1 - dy)); b.mix(x + 1, y + 1, [60, 76, 130], 0.7 * (1 - dy)); }
    for (let i = 0; i < W * H; i++) if (!glass[i]) for (let c = i * 3; c < i * 3 + 3; c++) b.d[c] = lerp(lerp(night.d[c] * (1 + 0.5 * sweep), beam.d[c], bm), day.d[c], dy);
    // instrument glow, wiper, hanging tree
    b.glow(98, 472, 34, [80, 200, 255], (0.5 + 0.2 * beat) * (1 - dy), 4); for (let i = 0; i < 9; i++) b.rect(74 + i * 4, 474 - (i > 4 ? 1 : 0), 2, 2 + ((i * 5 + Math.floor(t * 6)) % 5), i > 6 ? [255, 90, 70] : [120, 230, 255], 1 - 0.5 * dy);
    if (dy < 0.5) { const a = -0.15 + 0.85 * Math.abs(Math.sin(rt * 2.6)); for (let w = 0; w < 3; w++) b.line(8 + w, 462, 8 + Math.sin(a) * 190 + w, 462 - Math.cos(a) * 190 * 0.9, [14, 14, 22]); }
    { const a = (o.sway || 0) * 6 + 0.12 * Math.sin(rt * 3.1), X = 190 + Math.sin(a) * 60, Y = 196 + Math.cos(a) * 52; b.line(190, 200, X, Y, [170, 160, 150]); for (let j = 0; j < 30; j++) { const w = j > 25 ? 2 : 2 + ((j % 9) * 1.1) + j * 0.16; for (let i = -w; i <= w; i++) b.set(X + i - a * j * 0.3, Y + j, Math.abs(i) > w - 1 ? [16, 40, 34] : dy > 0.5 ? [70, 170, 96] : [30 + 60 * bm, 90 + 70 * bm, 70 + 40 * bm]); } }
    // seat
    const L = mixL(mixL(NIGHT, BEAM, bm), DAY, dy), seat = (x0, y0, w, h, r, lean) => { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const dx = Math.max(r - i, i - (w - 1 - r), 0), dyy = Math.max(r - j, j - (h - 1 - r), 0), d = r - Math.hypot(dx, dyy); if (d < 0) continue; const e = Math.min(d, i, w - 1 - i, j, h - 1 - j), X = Math.round(x0 + i + (h - j) * lean), Y = y0 + j; b.set(X, Y, e < 1.3 ? [12, 9, 20] : shade([0.42, 0.36, 0.42], L, 0.5 * clamp(1 - i / w) + 0.1 + (e < 7 ? 0.12 : 0) + ((j % 34) < 2 ? -0.18 : 0), clamp(i / w - 0.6) * 0.7, 0.3, X, Y)); } };
    seat(336, 300, 62, 84, 22, 0.12); seat(318, 376, 100, 300, 34, 0.12); seat(170, 648, 230, 92, 30, 0);
    const f = pose(o), belt = [];
    last = figure(b, o.wide ? { ...DRIVER, f: { ...DRIVER.f, eye: 3.5, brow: -1 } } : DRIVER, L, t, { ...f, carry: () => {
      for (let q = 0; q < 760; q++) { const a = (q / 760) * TAU, ca = Math.cos(a) * 17, sa = Math.sin(a) * 66, X = WHEEL[0] + ca * 0.94 + sa * 0.34, Y = WHEEL[1] - ca * 0.34 + sa * 0.94; for (let v = -5; v <= 5; v++) for (let u = -5; u <= 5; u++) { const d = Math.hypot(u, v); if (d < 5.2) { const s = -(u + v) / 7; if (d > 4) { if (!belt.includes((Math.round(Y + v)) * W + Math.round(X + u))) b.set(X + u, Y + v, [14, 12, 22]); } else { b.set(X + u, Y + v, shade([0.3, 0.27, 0.34], L, clamp(0.45 + s * 0.4), 0.1, 0.3, X + u | 0, Y + v | 0)); belt.push(Math.round(Y + v) * W + Math.round(X + u)); } } } }
      b.line(WHEEL[0] - 6, WHEEL[1] - 8, 60, 540, [20, 18, 28]); for (let w = 0; w < 10; w++) b.line(WHEEL[0] + 2, WHEEL[1] - 6 + w, 70, 526 + w, shade([0.26, 0.25, 0.32], L, 0.5 - w * 0.04, 0, 0.3, w, w));
    } });
    // seat belt over the chest
    const [sx, sy] = [last.neck[0] + 50, last.neck[1] + 6], [hx, hy] = [last.hip[0] - 46, last.hip[1] - 14]; for (let w = 0; w < 11; w++) b.line(sx - w * 0.9, sy + w * 0.35, hx - w * 0.9, hy + w * 0.35, w === 0 || w === 10 ? [14, 12, 24] : shade([0.34, 0.33, 0.42], L, 0.5 - w * 0.02, 0, 0.35, w, w));
    if (bm > 0.4) for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const a = (bm - 0.4) * Math.exp(-Math.hypot(x - 40, (y - 350) * 1.1) / 130); if (a > 0.03) b.add(x, y, [255, 230, 180], Math.ceil(a * 9 - bayer(x, y)) / 9 * 0.55); }
    if (o.flash > 0) b.rect(0, 0, W, H, [255, 250, 235], o.flash);
    return b;
  }
  const point = (x, y) => headPoint(DRIVER, last.pose, x, y);
  return { draw, point, WHEEL };
}
