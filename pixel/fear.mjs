// The head from the side with the cortex turned to glass over the threat circuit: thalamus, amygdala, hippocampus, prefrontal brake.
import { Buf, curve, path, polyField, noise, fbm, tone, clamp, lerp, smooth, surge, ramp, TAU } from './lib.mjs';
import { P } from './palette.mjs';
import { folds } from './brain.mjs';
import { PROFILE, spline } from './club.mjs';

export const W = 440, H = 740, K = 0.74;
export const at = (x, y) => [220 + (x - 356) * K, 316 + (y - 180) * K];
const m = (p) => p.map(([x, y]) => at(x, y));
const CER = [[176, 232], [160, 196], [166, 150], [196, 104], [246, 66], [310, 46], [380, 42], [446, 56], [502, 88], [540, 132], [556, 180], [548, 226], [522, 252], [486, 262], [452, 262], [420, 290], [374, 310], [318, 318], [270, 308], [246, 282], [240, 262], [214, 252]];
const CB = [[424, 270], [452, 236], [530, 232], [562, 262], [556, 300], [526, 330], [484, 340], [446, 328], [426, 300]], STEM = [[386, 262], [444, 258], [452, 300], [446, 334], [458, 380], [474, 470], [500, 780], [462, 780], [438, 470], [416, 380], [396, 344], [382, 312]];
const SYL = [[238, 256], [270, 250], [310, 240], [356, 222], [404, 202], [440, 184]], CEN = [[366, 42], [362, 84], [346, 124], [334, 164], [322, 206]];
const O = { amygdala: [290, 262], hippocampus: [372, 284], thalamus: [362, 224], hypothalamus: [318, 240], lc: [420, 322], vmpfc: [204, 214], pfc: [206, 150], sight: [522, 200], eye: [151, 259], ear: [366, 344], cord: [470, 560] };
export const SPOT = Object.fromEntries(Object.entries(O).map(([k, v]) => [k, at(...v)]));
const RED = ramp('#3c0610', '#8c1220', '#e0342c', '#ff8048', '#ffd69a'), GOLD = ramp('#4e210f', '#94501a', '#d8942d', '#f8d060', '#fff4b8'), TEAL = ramp('#0a3a3c', '#158070', '#3cd2aa', '#9cf6d4', '#eafff6'), ICE = ramp('#12305a', '#2f7fc4', '#6fd0ff', '#b8ecff', '#f0fcff'), LILAC = ramp('#2b1140', '#5a3080', '#8f5cc0', '#c090e8', '#efd8ff');

export function makeFear() {
  const still = new Buf(W, H), b = new Buf(W, H), cer = polyField(spline(m(CER)), W, H, 3), cb = polyField(spline(m(CB)), W, H, 3), st = polyField(spline(m(STEM)), W, H, 4), hd = polyField(spline(PROFILE).map(([x, y]) => at(340 + (x - 12) * 2.2, 206 + (y + 62) * 2.2)), W, H, 4);
  const FW = 180, FH = 120, F = folds(FW, FH, 1.55, 3.0, 11), fold = (x, y) => { const u = clamp((x - 60) / 2, 0, FW - 2), v = clamp((y - 200) / 2, 0, FH - 2), i = u | 0, j = v | 0, a = u - i, c = v - j; return lerp(lerp(F[j * FW + i], F[j * FW + i + 1], a), lerp(F[(j + 1) * FW + i], F[(j + 1) * FW + i + 1], a), c); };
  const gro = new Float32Array(W * H).fill(1); for (const [p, w] of [[SYL, 6], [CEN, 3.4]]) for (const [x, y, , d] of curve(path(m(p)), 400, 9, W, H).cells) gro[y * W + x] = Math.min(gro[y * W + x], Math.abs(d) / w);
  const z = (x, y) => { const e = clamp(cer(x, y) / 20), g = Math.min(1, gro[clamp(y | 0, 0, H - 1) * W + clamp(x | 0, 0, W - 1)]); return Math.sqrt(1 - (1 - e) ** 2) * (0.35 + 0.65 * (0.5 + 0.5 * fold(x, y)) * g); };
  const rnd = (f, x, y, r) => { const q = (X, Y) => { const e = clamp(f(X, Y) / r); return Math.sqrt(1 - (1 - e) ** 2); }; return (q(x + 1, y) - q(x - 1, y) + (q(x, y + 1) - q(x, y - 1)) * 1.1) * 2.2; };
  const [gx, gy] = at(350, 246), glass = (x, y) => smooth(1.15, 0.7, Math.hypot((x - gx) / (112 * K), (y - gy) / (66 * K)));
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const c = cer(x, y), k = cb(x, y), s = st(x, y), h = hd(x, y); let v;
    if (c > 0) { const g = z(x, y), sh = 0.14 + g * 0.5 + (z(x + 1.5, y) - z(x - 1.5, y)) * 1.0 + (z(x, y + 1.5) - z(x, y - 1.5)) * 1.1 + 0.16 * smooth(70, -70, (y - 300) + (x - 210) * 0.35); v = c < 1.4 ? P.brain[0] : tone(P.brain, sh, x, y); const q = glass(x, y); if (q > 0) v = v.map((w, i) => lerp(w, [30, 14, 48][i], Math.round(q * 6) / 6 * 0.72)); }
    else if (k > 0) v = k < 1.3 ? P.brain[0] : tone(P.brain, 0.5 + rnd(cb, x, y, 16) + (Math.sin((y + 0.005 * (x - 320) ** 2) * 1.2) > 0.2 ? 0.12 : -0.2) - 0.42 * smooth(-12, 0, c), x, y);
    else if (s > 0) v = s < 1.3 ? P.whiteMatter[0] : tone(P.whiteMatter, 0.54 + rnd(st, x, y, 12) + (Math.sin(x * 0.9 + y * 0.05) > 0.6 ? -0.1 : 0) - 0.4 * smooth(-14, 0, Math.max(c, k)), x, y);
    else if (h > 0) { const n = Math.max(c, k); v = h < 1.5 ? P.glass[5] : h < 7 ? tone(P.tissue, 0.74 - h * 0.05 + (noise(x * 0.4, y * 0.4) - 0.5) * 0.3, x, y) : tone(P.tissue, 0.2 + (fbm(x * 0.05, y * 0.02) - 0.5) * 0.6 + 0.09 * Math.sin(y * 0.35 + 3 * noise(x * 0.03, y * 0.03)), x, y); if (n > -15 && h > 5) { const q = n + 15; v = q < 1.4 ? P.bone[0] : q < 9.5 ? tone(P.bone, q > 3 && q < 7.5 && noise(x * 0.55, y * 0.55) > 0.56 ? 0.3 : 0.84, x, y) : q < 10.8 ? P.bone[0] : tone([[20, 12, 44], [34, 24, 74], [58, 48, 112]], 0.35 + noise(x * 0.3, y * 0.3) * 0.5, x, y); } }
    else v = tone(P.ink, 0.14 + fbm(x * 0.012, y * 0.012) * 0.45 + 0.3 * Math.exp(h / 14), x, y, 1);
    still.set(x, y, v);
  }
  // the eye and the ear canal, where the alarm comes in
  const [ex, ey] = SPOT.eye; for (let j = -13; j < 14; j++) for (let i = -13; i < 14; i++) { const d = Math.hypot(i, j); if (d < 12 && hd(ex + 8 + i, ey + j) > 0) still.set(ex + 8 + i, ey + j, d > 10.8 ? [50, 20, 50] : i < -7 ? [70, 130, 120] : tone(ramp('#6a5a86', '#b0a8cc', '#e6e2f0', '#ffffff'), 0.7 - (i + j) * 0.03, i + 20, j + 20)); }
  { const c = curve(path(m([[162, 259], [200, 262], [250, 256], [300, 248]])), 200, 4, W, H); for (const [x, y, , d] of c.cells) if (Math.abs(d) < 2.6 && cer(x, y) < 6) still.set(x, y, tone(P.nerve, 0.6 - d * 0.15, x, y)); // optic nerve
    const [qx, qy] = SPOT.ear; for (let q = 0; q < 300; q++) { const a = q * 0.045, r = 2 + q * 0.036; for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) still.set(qx + Math.cos(a) * r + i, qy + Math.sin(a) * r + j, P.bone[i + j < 0 ? 4 : i + j === 0 ? 3 : 1]); } } // inner ear
  const el = ([cx, cy], rx, ry, rot = 0) => (x, y) => { const u = (x - cx) * Math.cos(rot) + (y - cy) * Math.sin(rot), v = -(x - cx) * Math.sin(rot) + (y - cy) * Math.cos(rot); return (1 - Math.hypot(u / rx, v / ry)) * Math.min(rx, ry); };
  const hip = curve(path(m([[312, 276], [334, 288], [372, 290], [408, 280], [432, 256], [434, 230]])), 400, 12, W, H), hipW = (k) => lerp(9, 4, Math.pow(k, 0.8)) + 0.9 * Math.sin(k * 34), forn = curve(path(m([[434, 232], [420, 200], [384, 180], [340, 184], [312, 208], [314, 236]])), 300, 4, W, H);
  const bump = (f, cells, rp, o = {}) => cells.forEach(([x, y]) => { const d = f(x, y); if (d > 0) o.b.set(x, y, d < 1.2 ? rp[0] : tone(rp, (o.base || 0.45) + rnd(f, x, y, o.r || 9) + (o.lit || 0), x, y)); });
  const box = ([cx, cy], r) => { const l = []; for (let y = -r; y <= r; y++) for (let x = -r; x <= r; x++) l.push([Math.round(cx) + x, Math.round(cy) + y]); return l; };
  const thal = el(SPOT.thalamus, 25, 15, 0.15), amy = (g) => { const [cx, cy] = SPOT.amygdala, e = el([cx, cy], 15 + g, 11 + g, -0.35); return (x, y) => e(x, y) + 1.6 * Math.sin(Math.atan2(y - cy, x - cx) * 3 + 1); }, hypo = el(SPOT.hypothalamus, 8, 7), cT = box(SPOT.thalamus, 28), cA = box(SPOT.amygdala, 24), cH = box(SPOT.hypothalamus, 10);
  const line = (p) => curve(path(m(p)), 260, 2, W, H), L = {
    see: line([[162, 259], [230, 252], [300, 240], [345, 226]]), hear: line([[366, 344], [404, 322], [408, 262], [374, 232]]), fast: line([[350, 234], [326, 248], [296, 260]]), slow: line([[376, 218], [440, 176], [524, 200]]), down: line([[290, 268], [318, 242], [368, 262], [414, 306], [426, 350], [446, 430], [474, 640], [484, 740]]), back: line([[352, 290], [324, 282], [298, 268]]),
  };
  const brakes = [-2, -1, 0, 1, 2, 3].map((i) => line([[204 + i * 4, 206 + i * 9], [236, 238 + i * 5], [262, 254 + i * 3], [282, 261 + i * 2]]));
  const wake = [[196, 120], [250, 74], [320, 54], [390, 52], [460, 72], [516, 112], [540, 176], [180, 190]].map(([x, y]) => line([[420, 322], [414, 270], [lerp(400, x, 0.5), lerp(180, y, 0.4)], [x, y]]));
  const wire = (c, rp, t, k, { a = 1, gap = 90, fade = 0, ph = 0, w = 1 } = {}) => { if (k <= 0) return; for (let j = 0; j < c.pts.length; j++) { const [x, y, s] = c.pts[j], q = s / c.len; if (q > k) break; const v = a * (1 - fade * smooth(0.25, 0.7, q)), hit = surge(s + ph, t, gap) * v; if (v < 0.04) continue; for (let i = 0; i < w; i++) b.mix(x, y + i, rp[hit > 0.6 ? 4 : hit > 0.2 ? 3 : 2], v * 0.95); b.mix(x, y + w, rp[0], v * 0.7); if (hit > 0.7 && j % 5 === 0) b.glow(x, y, 9, rp[2], 0.5 * v, 2); } };

  /** Every strength runs 0..1. see / hear: the signal's way in; fast: thalamus to amygdala; alarm: amygdala on; down: out to the body; wake: brainstem noradrenaline;
   *  brake: prefrontal line to the amygdala, fail: how much of it is lost on the way; hip: hippocampus on; back: hippocampus to amygdala; dim darkens the rest */
  function draw(t, { see = 0, hear = 0, fast = 0, slow = 0, alarm = 0, down = 0, wake: wk = 0, brake = 0, fail = 0, hip: hp = 0.15, back = 0, dim = 0.3, beat = 0 } = {}) {
    b.copy(still); if (dim > 0) for (let i = 0; i < b.d.length; i += 3) { b.d[i] *= 1 - 0.55 * dim; b.d[i + 1] *= 1 - 0.55 * dim; b.d[i + 2] *= 1 - 0.36 * dim; }
    for (let i = 0; i < 26; i++) { const n = Math.floor(t * 2.2 + i * 0.37), k = (t * 2.2 + i * 0.37) % 1, x = 70 + noise(n * 3.1 + i * 17, 2) * 300, y = 215 + noise(n * 5.7 + i * 9, 6) * 190; if (cer(x, y) < 6) continue; const g = Math.sin(k * Math.PI) * 0.7; b.glow(x, y, 8, [120, 170, 255], 0.5 * g, 3); b.rect(Math.round(x), Math.round(y), 2, 2, [230, 240, 255], g); }
    if (wk > 0) { wake.forEach((c, i) => { wire(c, ICE, t, wk, { ph: i * 13, a: 0.9 }); if (wk > 0.95) b.glow(...c.pts[c.pts.length - 1].slice(0, 2), 15 + 9 * beat, [60, 150, 255], 0.35 + 0.35 * beat, 3); }); }
    if (brake > 0) { const g = brake * (1 - fail * 0.75); for (const [p, r] of [[SPOT.vmpfc, 24], [SPOT.pfc, 20]]) { b.glow(...p, r * (1.7 + 0.5 * beat), TEAL[2], (0.35 + 0.35 * beat) * g, 5); for (let y = p[1] - r | 0; y < p[1] + r; y++) for (let x = p[0] - r | 0; x < p[0] + r; x++) { const q = 1 - Math.hypot(x - p[0], y - p[1]) / r + (noise(x * 0.14, y * 0.14) - 0.5) * 0.5; if (q > 0 && cer(x, y) > 1.5) b.mix(x, y, TEAL[2].map((v) => v * (0.3 + 0.9 * z(x, y))), clamp(Math.ceil(q * 4) / 3) * 0.8 * g); } } }
    // deep structures
    for (const [x, y, s, d] of forn.cells) { const w = 2.4; if (Math.abs(d) < w) b.set(x, y, Math.abs(d) > w - 0.9 ? P.whiteMatter[0] : tone(P.whiteMatter, 0.55 + d * 0.1 + (surge(s, t, 90) > 0.6 ? 0.3 : 0) * hp, x, y)); }
    bump(thal, cT, LILAC, { b, lit: Math.max(see, hear, fast) * 0.12 * (1 + beat) }); bump(hypo, cH, LILAC, { b, lit: down * 0.3 * beat, r: 6 });
    if (hp > 0.2) b.glow(...SPOT.hippocampus, 46 + 8 * beat, [255, 180, 60], 0.45 * hp, 5);
    for (const [x, y, s, d] of hip.cells) { const k = s / hip.len, w = hipW(k); if (Math.abs(d) < w) { const e = d / w, on = hp > 0.2 ? 0.2 * hp * (0.6 + beat) : -0.12; b.set(x, y, Math.abs(d) > w - 1.2 ? GOLD[0] : tone(GOLD, 0.42 + on + e * 0.28 + 0.2 * Math.sqrt(1 - e * e) + (Math.sin(s * 0.9) > 0.75 ? -0.16 : 0), x, y)); } }
    for (const k of ['see', 'hear', 'slow']) wire(L[k], k === 'slow' ? LILAC : ICE, t, { see, hear, slow }[k], { gap: 60, w: 2 });
    wire(L.back, GOLD, t, back, { gap: 50, w: 2 });
    const g = 3 * alarm + 4 * alarm * beat; if (alarm > 0) b.glow(...SPOT.amygdala, 34 + 34 * alarm + 26 * beat * alarm, [255, 60, 40], 0.35 * alarm + 0.5 * beat * alarm, 6);
    bump(amy(g), cA, RED, { b, base: 0.34 + 0.26 * alarm, lit: 0.2 * alarm * beat }); wire(L.fast, ICE, t, fast, { gap: 40, w: 2 });
    if (alarm > 0.5 && beat > 0.05) { const r = (1 - beat) * 120, [ox, oy] = SPOT.amygdala; for (let y = oy - 125 | 0; y < oy + 125; y++) for (let x = ox - 125 | 0; x < ox + 125; x++) { const q = Math.abs(Math.hypot(x - ox, y - oy) - r); if (q < 9 && cer(x, y) > 1) b.add(x, y, [255, 70, 50], Math.round((1 - q / 9) * beat * 4) / 4 * 0.5 * alarm); } }
    wire(L.down, RED, t, down, { w: 2, gap: 80 }); brakes.forEach((c, i) => wire(c, TEAL, t, brake, { fade: fail, ph: i * 17, gap: 60, a: lerp(1, 0.75, fail) }));
    if (wk > 0) { b.glow(...SPOT.lc, 15 + 10 * beat, [60, 150, 255], 0.6 + 0.4 * beat, 4); b.rect(Math.round(SPOT.lc[0]) - 3, Math.round(SPOT.lc[1]) - 5, 6, 10, ICE[2]); b.rect(Math.round(SPOT.lc[0]) - 1, Math.round(SPOT.lc[1]) - 3, 3, 6, ICE[4]); }
    return b;
  }
  return { draw };
}
