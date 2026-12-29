// The head cut down the middle, facing left like the person: skull, folded cortex, deep structures and the reward pathway.
import { Buf, sprite, ball, curve, path, polyField, capsule, rng, noise, fbm, tone, clamp, lerp, smooth, surge } from './lib.mjs';
import { P } from './palette.mjs';
import { PROFILE, spline } from './club.mjs';

export const W = 440, H = 740, K = 1.52;
export const at = (x, y) => [204 + x * K, 336 + y * K];
const m = (p) => p.map(([x, y]) => at(x, y));
const CER = [[-62, -58], [-74, -72], [-79, -94], [-69, -118], [-42, -139], [0, -150], [48, -146], [86, -125], [108, -92], [113, -58], [102, -34], [80, -25], [58, -30], [44, -44], [18, -40], [-8, -44], [-28, -50], [-46, -50]];
const HULL = [[-62, -54], [-76, -72], [-81, -94], [-71, -120], [-43, -142], [0, -153], [49, -149], [88, -128], [111, -94], [117, -56], [112, -20], [100, 16], [74, 30], [46, 30], [22, 14], [8, -16], [-18, -30], [-44, -44]];
const CC = [[-22, -57], [-36, -62], [-41, -74], [-33, -88], [-8, -98], [24, -98], [50, -86], [62, -70], [55, -60]];
const SEPTUM = ['#2a1634', '#3e2346', '#573459', '#71496e', '#8d6284'].map((h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16))); // the thin wall between the fluid spaces
export const LC = at(37, -6), VTA = at(31, -40), NAC = at(-19, -54), PFC = at(-60, -94);

/** Winding folds: noise sharpened again and again until it settles into ridges and grooves. */
export function folds(w, h, s1, s2, seed) {
  let u = Float32Array.from({ length: w * h }, (_, i) => noise((i % w) * 0.9 + seed, Math.floor(i / w) * 0.9) - 0.5);
  const blur = (a, s) => { const r = Math.ceil(s * 2.4), k = []; let q = 0; for (let i = -r; i <= r; i++) { k.push(Math.exp((-i * i) / (2 * s * s))); q += k[k.length - 1]; }
    const t = new Float32Array(w * h), o = new Float32Array(w * h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let v = 0; for (let i = -r; i <= r; i++) v += k[i + r] * a[y * w + clamp(x + i, 0, w - 1)]; t[y * w + x] = v / q; }
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let v = 0; for (let i = -r; i <= r; i++) v += k[i + r] * t[clamp(y + i, 0, h - 1) * w + x]; o[y * w + x] = v / q; } return o; };
  for (let n = 0; n < 22; n++) { const a = blur(u, s1), c = blur(u, s2); u = a.map((v, i) => clamp((v - c[i]) * 9, -1, 1)); }
  return blur(u, 1);
}

export function makeBrain() {
  const still = new Buf(W, H), b = new Buf(W, H), R = rng(8);
  const head = polyField(m(spline(PROFILE)), W, H, 5), cer = polyField(m(spline(CER)), W, H, 4), hull = polyField(m(spline(HULL)), W, H, 4);
  const FW = 220, FH = 180, F = folds(FW, FH, 1.55, 3.0, 5), fy = 90;
  const fold = (x, y) => { const u = clamp(x / 2, 0, FW - 2), v = clamp((y - fy) / 2, 0, FH - 2), i = u | 0, j = v | 0, a = u - i, c = v - j; return lerp(lerp(F[j * FW + i], F[j * FW + i + 1], a), lerp(F[(j + 1) * FW + i], F[(j + 1) * FW + i + 1], a), c); };
  const cc = curve(path(m(CC)), 500, 40, W, H), ccD = new Float32Array(W * H).fill(99); for (const [x, y, , d] of cc.cells) ccD[y * W + x] = d;
  const cx = (x, y) => { // cortex height, with one smooth band (the cingulate gyrus) hugging the corpus callosum
    const e = clamp(cer(x, y) / 9), q = Math.abs(ccD[clamp(y | 0, 0, H - 1) * W + clamp(x | 0, 0, W - 1)]);
    let f = 0.5 + 0.5 * fold(x, y); if (q < 32) { const g = Math.min(1, Math.abs(q - 30) / 4.5) * Math.min(1, Math.abs(q - 11) / 4); f = q < 30 ? lerp(f, 1, 0.8) * g : f * g; }
    return Math.sqrt(1 - (1 - e) ** 2) * (0.35 + 0.65 * f);
  };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const h = head(x, y), u = hull(x, y);
    if (h <= 0) { still.set(x, y, tone(P.ink, 0.16 + fbm(x * 0.012, y * 0.012) * 0.45 + 0.35 * Math.exp(h / 16), x, y, 1)); continue; }
    let c;
    if (h < 1.6) c = P.glass[5]; else if (h < 9) c = tone(P.tissue, 0.75 - h * 0.05 + (noise(x * 0.4, y * 0.4) - 0.5) * 0.3, x, y); // skin and scalp
    else c = tone(P.tissue, 0.26 + (fbm(x * 0.05, y * 0.02) - 0.5) * 0.6 + 0.1 * Math.sin(y * 0.35 + 3 * noise(x * 0.03, y * 0.03)), x, y); // muscle of the face and neck
    if (u > -13 && h > 5) { const q = u + 13; c = q < 1.6 || q > 11.5 && q < 13 ? P.bone[0] : q <= 11.5 ? tone(P.bone, q > 3.5 && q < 9 && noise(x * 0.55, y * 0.55) > 0.56 ? 0.3 : 0.86 - Math.abs(q - 6) * 0.04, x, y) : c; }
    if (u > 0) c = tone([[20, 12, 44], [34, 24, 74], [58, 48, 112]], 0.35 + noise(x * 0.3, y * 0.3) * 0.5, x, y); // fluid round the brain
    still.set(x, y, c);
  }
  // nasal cavity with its three shelves, palate, teeth hint
  const cav = (x, y) => Math.max(-capsule(x, y, ...at(-96, 20), ...at(-38, 8), 9, 20), -capsule(x, y, ...at(-60, -12), ...at(-30, 0), 10, 14));
  for (let y = 270; y < 420; y++) for (let x = 40; x < 190; x++) { const d = cav(x, y); if (d > 0 && head(x, y) > 3) still.set(x, y, d < 2 ? P.pink[4] : d < 4 ? P.pink[2] : tone(P.cavity, 0.35 + noise(x * 0.2, y * 0.2) * 0.4, x, y)); }
  for (const [ax, ay, bx, by, r] of [[-74, 2, -38, -8, 6], [-82, 13, -36, 6, 7], [-84, 25, -36, 19, 6]]) { const [p, q] = at(ax, ay), [s, v] = at(bx, by); for (let y = q - 30; y < q + 24; y++) for (let x = p - 12; x < s + 12; x++) { const f = (X, Y) => -capsule(X, Y, p, q, s, v, r, r + 1), d = f(x, y); if (d > 0) still.set(x, y, d < 1.2 ? P.pink[0] : tone(P.pink, 0.55 + (f(x, y + 1) - f(x, y - 1)) * 0.2 + (noise(x * 0.4, y * 0.4) - 0.5) * 0.2, x, y)); } }
  // folded cortex
  for (let y = 90; y < 320; y++) for (let x = 60; x < 400; x++) if (cer(x, y) > 0) {
    const g = cx(x, y), v = 0.12 + g * 0.5 + (cx(x + 1.5, y) - cx(x - 1.5, y)) * 1.0 + (cx(x, y + 1.5) - cx(x, y - 1.5)) * 1.15 + (noise(x * 0.6, y * 0.6) - 0.5) * 0.06;
    still.set(x, y, cer(x, y) < 1.4 ? P.brain[0] : tone(P.brain, v, x, y));
  }
  // deep middle: fluid space, thalamus, corpus callosum
  const solid = (f, rp, o = {}) => { const [x0, y0, x1, y1] = o.box; for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) { const d = f(x, y); if (d <= 0) continue; const z = (X, Y) => { const e = clamp(f(X, Y) / (o.r || 14)); return Math.sqrt(1 - (1 - e) ** 2); }; still.set(x, y, d < 1.4 ? rp[0] : tone(rp, (o.base || 0.5) + (z(x + 1, y) - z(x - 1, y) + z(x, y + 1) - z(x, y - 1)) * 2 + z(x, y) * 0.12 + (o.tex ? o.tex(x, y, d) : 0), x, y)); } };
  const el = (px, py, rx, ry) => { const [a, c] = at(px, py); return (x, y) => (1 - Math.hypot((x - a) / (rx * K), (y - c) / (ry * K))) * Math.min(rx, ry) * K; };
  solid((x, y) => Math.max(el(8, -76, 40, 17)(x, y), el(34, -66, 22, 14)(x, y)), SEPTUM, { box: [120, 170, 320, 270], base: 0.5 });
  solid(el(24, -62, 23, 13), P.gland, { box: [180, 190, 300, 280], base: 0.62, tex: (x, y) => (noise(x * 0.35, y * 0.35) - 0.5) * 0.25 });
  solid(el(-2, -50, 13, 9), P.gland, { box: [160, 220, 260, 290], base: 0.45 });
  for (const [x, y, s, d] of cc.cells) { const w = 7.5 + 2.4 * smooth(0.8, 1, s / cc.len) + 1.5 * smooth(0.3, 0.1, s / cc.len); if (Math.abs(d) < w) still.set(x, y, Math.abs(d) > w - 1.2 ? P.whiteMatter[0] : tone(P.whiteMatter, 0.75 + d * 0.035 + (Math.sin(s * 1.1) > 0.6 ? -0.18 : 0), x, y)); }
  // mouth and throat
  const cap = (a, c, d, e, f, g) => { const p = [...at(a, c), ...at(d, e), f * K, g * K]; return (x, y) => -capsule(x, y, ...p); };
  for (const c of [[-31, 22, -10, 74, 7, 6], [-10, 74, 22, 126, 6, 5.5], [22, 126, 40, 290, 5.5, 5.5]]) solid(cap(...c), P.cavity, { box: [140, 330, 300, 740], base: 0.35, r: 6 });
  solid(cap(-90, 62, -44, 56, 7, 9), P.cavity, { box: [50, 400, 170, 460], base: 0.35, r: 6 });
  solid((x, y) => Math.max(el(-60, 82, 28, 17)(x, y), cap(-80, 72, -44, 84, 8, 14)(x, y)), P.pink, { box: [55, 420, 170, 500], base: 0.46, tex: (x, y) => (noise(x * 0.5, y * 0.5) - 0.5) * 0.2 });
  solid(cap(-92, 45, -44, 42, 3.4, 2.6), P.bone, { box: [50, 390, 160, 420], base: 0.6, r: 4 }); solid(cap(-86, 104, -80, 112, 7, 6), P.bone, { box: [55, 475, 100, 525], base: 0.55, r: 8 });
  for (const [a, c, d, e] of [[-92, 50, -93, 60], [-89, 97, -92, 84]]) solid(cap(a, c, d, e, 3, 1.6), P.bone, { box: [45, 395, 90, 495], base: 0.8, r: 3 });
  // brainstem and cord
  const stem = [[34, -42, 32, -26, 11, 11], [27, -18, 28, -6, 15, 14], [32, 2, 40, 26, 10, 7.5], [40, 26, 52, 74, 7.5, 6.5], [52, 74, 78, 280, 6.5, 6.5]].map(([a, c, d, e, f, g]) => [...at(a, c), ...at(d, e), f * K, g * K]);
  solid((x, y) => Math.max(...stem.map((s) => -capsule(x, y, ...s))), P.whiteMatter, { box: [200, 250, 360, 740], base: 0.5, r: 12, tex: (x, y) => (Math.sin(x * 1.1 + y * 0.12) > 0.5 ? -0.12 : 0) + (y < 345 && y > 300 && x < 240 && y % 5 < 1.4 ? -0.2 : 0) });
  for (let q = 0; q < 14; q++) { const [px, py] = at(66 + q * 2.6, 44 + q * 20); solid((x, y) => -capsule(x, y, px, py, px + 12, py + 5, 9, 6), P.bone, { box: [px - 14 | 0, py - 14 | 0, px + 26 | 0, py + 20 | 0], base: 0.6, r: 7 }); }
  solid(cap(34, -4, 62, 0, 9, 8), P.whiteMatter, { box: [240, 300, 320, 370], base: 0.5, r: 10 }); // the stalk that joins the cerebellum to the brainstem
  // cerebellum: fine leaves around a white branching tree
  const cb = at(79, 0), CB = (x, y) => (1 - Math.hypot((x - cb[0]) / (31 * K), (y - cb[1]) / (24 * K)) + 0.03 * Math.sin(Math.atan2(y - cb[1], x - cb[0]) * 9)) * 24 * K;
  solid(CB, P.brain, { box: [260, 280, 395, 400], base: 0.42, r: 9, tex: (x, y, d) => { const a = Math.atan2(y - cb[1], x - cb[0] + 26); return Math.sin(a * 46 + Math.sin(d * 0.4) * 0.9) > 0.35 ? -0.3 : 0.06; } });
  const twig = (x, y, a, l, w, n) => { for (let i = 0; i < l; i++) { x += Math.cos(a); y += Math.sin(a); a += (R() - 0.5) * 0.14; if (CB(x, y) < 4) return; for (let q = -w; q <= w; q++) for (let p = -w; p <= w; p++) if (Math.hypot(p, q) <= w) still.set(Math.round(x + p), Math.round(y + q), P.whiteMatter[p + q < 0 ? 3 : 2]); if (n && i % 9 === 8) twig(x, y, a + (i % 18 === 8 ? 0.8 : -0.8), l * 0.5, Math.max(0.4, w - 0.9), n - 1); } };
  for (const a of [-1.25, -0.62, 0, 0.6, 1.2]) twig(cb[0] - 34, cb[1], a, 62, 1.9, 2);
  // pituitary
  still.blit(sprite(17, 17, ball(7), P.goblet), ...at(-6, -31)); still.line(...at(-4, -44), ...at(-6, -36), P.goblet[2]);

  const arteries = [[[52, 250], [36, 126], [20, 76], [8, 32], [2, -6], [-6, -26], [-14, -40], [-34, -52], [-52, -72], [-46, -98], [-14, -114], [26, -114], [60, -98]], [[-52, -72], [-68, -90], [-62, -112]], [[-14, -114], [-22, -132], [-14, -144]], [[26, -114], [40, -132], [60, -136]], [[60, -98], [84, -100], [100, -78]], [[-6, -26], [18, -26], [44, -34], [74, -44], [100, -52]], [[-40, -56], [-58, -62], [-70, -76]]].map((p, i) => curve(path(m(p)), 400, 5, W, H));
  // reward pathway: bundles of dopamine fibres from the VTA to the nucleus accumbens and on to the prefrontal cortex
  const fib = []; for (let i = 0; i < 11; i++) { const o = (i - 5) * 1.5, j = () => (R() - 0.5) * 3; fib.push(curve(path(m([[31, -40 + o * 0.4], [14 + j(), -44 + o * 0.7 + j()], [-4 + j(), -50 + o], [-19 + j(), -54 + o * 0.9]])), 200, 2, W, H)); fib.push(curve(path(m([[-19, -54 + o * 0.5], [-38 + j(), -58 + o], [-52 + j(), -74 + o * 1.4], [-60 + o * 1.4, -94 + j() * 2 - Math.abs(o)]])), 200, 2, W, H)); }
  // alert system: noradrenaline fibres fanning from the locus coeruleus up through the whole cortex
  const wake = [[-56, -110], [-34, -128], [-4, -138], [28, -138], [60, -128], [88, -104], [100, -72], [-62, -84]].map(([x, y]) => curve(path(m([[37, -6], [36, -32], [lerp(34, x, 0.45), lerp(-70, y, 0.35)], [x, y]])), 260, 2, W, H));
  // two networks that take turns: the task network and the daydream network
  const NET = { task: [[-50, -112], [-26, -130], [62, -122], [84, -98]], drift: [[-64, -80], [-46, -84], [48, -96], [70, -84]] }, web = {};
  for (const [k, p] of Object.entries(NET)) { const q = p.map(([x, y]) => at(x, y)); web[k] = { q, w: [[0, 1], [1, 2], [2, 3], [0, 3]].map(([i, j]) => curve(path([q[i], [(q[i][0] + q[j][0]) / 2, Math.min(q[i][1], q[j][1]) - (k === 'task' ? 16 : 6)], q[j]]), 240, 2, W, H)) }; }
  const HUE = { task: [[20, 90, 80], [60, 210, 170], [190, 255, 225]], drift: [[90, 24, 90], [240, 100, 190], [255, 215, 240]] };
  const sight = path(m([[-84, -40], [-48, -46], [6, -44], [24, -58], [66, -56], [100, -62]]));
  const COLD = ['#12305a', '#2f7fc4', '#6fd0ff', '#e2f8ff'].map((h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)));
  const NEU = sprite(15, 15, ball(4.4), P.dopamine, { base: 0.6, gain: 0.7 });

  const signal = path([[78, 280], [52, 74], [40, 26], [31, 0], [28, -14], [31, -36]]);

  /** o: path 0..1 how far the pathway has lit, flood 0..1, ice 0..1 cocaine arriving in the arteries, beat 0..1, dim darkens everything else */
  function draw(t, { path: pw = 0, flood = 0, ice = 0, beat = 0, dim = 0, alert = 0, fast = 0, eyes = 0, task = 0, drift = 0 } = {}) {
    b.copy(still);
    if (dim > 0) for (let i = 0; i < b.d.length; i += 3) { b.d[i] *= 1 - 0.5 * dim; b.d[i + 1] *= 1 - 0.52 * dim; b.d[i + 2] *= 1 - 0.36 * dim; }
    arteries.forEach((c, q) => { const w0 = q ? 2.2 : 3.2; for (const [x, y, s, d] of c.cells) { const hit = surge(s + q * 40, t, 150), w = w0 * (1 + 0.8 * hit); if (Math.abs(d) < w && head(x, y) > 8) b.set(x, y, Math.abs(d) > w - 1 ? P.wall[0] : tone(P.wall, 0.55 + d * 0.12 + 0.4 * hit, x, y)); }
      if (ice > 0) for (let i = 0; i < (q ? 14 : 60); i++) { const k = ((noise(i * 3.3, q) * 3 + t * (q ? 0.7 : 0.42)) % 1); if (q ? ice < 0.45 : k > ice * 1.6) continue; const p = c.at(k * c.len); b.glow(p.x, p.y, 5, [90, 150, 190], 0.45, 2); b.rect(Math.round(p.x + p.nx * (i % 3 - 1)) - 1, Math.round(p.y + p.ny * (i % 3 - 1)) - 1, 2, 2, P.cocaine[3]); } });
    const base = 0.25 + pw * 0.2;
    // thoughts: sparks jump between folds, signals run along the brainstem
    for (let i = 0; i < 34; i++) { const n = Math.floor(t * 2.2 + i * 0.37), k = (t * 2.2 + i * 0.37) % 1, x = 80 + noise(n * 3.1 + i * 17, 2) * 300, y = 105 + noise(n * 5.7 + i * 9, 6) * 190; if (cer(x, y) < 8) continue; const g = Math.sin(k * Math.PI) * (1 - dim * 0.5); b.glow(x, y, 9, [120, 170, 255], 0.55 * g, 3); b.rect(Math.round(x) - 1, Math.round(y) - 1, 2, 2, [230, 240, 255], g); }
    for (let i = 0; i < 16; i++) { const k = (t * 0.55 + i / 16) % 1, [x, y] = at(...signal(k)); b.glow(x, y, 6, [120, 170, 255], 0.5, 2); b.rect(Math.round(x), Math.round(y) - 1, 2, 3, [225, 238, 255]); }
    fib.forEach((c, i) => { const seg = i & 1, lit = clamp(pw * 2 - seg); for (let q = 0; q < c.pts.length; q++) { const [x, y, s] = c.pts[q], k = s / c.len; if (pw <= 0 || k > lit) continue; const pulse = Math.pow(0.5 + 0.5 * Math.sin(s * 0.16 - t * (9 + flood * 9) + i * 0.7), 5); b.mix(x, y, P.dopamine[pulse > 0.55 ? 4 : pulse > 0.15 ? 3 : 2], 0.95); if (flood > 0.2 && pulse > 0.7 && q % 6 === 0) b.glow(x, y, 6, [255, 150, 30], 0.28 * flood, 2); } });
    const node = ([x, y], k, r, seed) => { if (k <= 0) return; b.glow(x, y, r * (1.5 + flood * 1.6 + beat * 1.1), [255, 140, 30], (0.4 + flood * 0.45 + beat * 0.35) * k, 5); for (let i = 0; i < 13; i++) { const a = i * 2.4 + seed, q = Math.sqrt(i / 13) * r * 0.62; b.blit(NEU, x + Math.cos(a) * q, y + Math.sin(a) * q * 0.8, { a: k, to: P.dopamine[4], lit: clamp(0.5 * Math.sin(t * 7 + i * 2) + flood * 0.3) }); } };
    node(VTA, smooth(0, 0.12, pw), 13, 1); node(NAC, smooth(0.42, 0.55, pw), 16, 2); node(PFC, smooth(0.86, 1, pw), 24, 3);
    if (eyes > 0) for (let i = 0; i < 46; i++) { const k = (t * 0.55 + i / 46) % 1; if (k > eyes) continue; const [x, y] = sight(k); b.glow(x, y, 8, [255, 220, 150], 0.5, 2); b.rect(Math.round(x) - 1, Math.round(y) - 1, 3, 3, [255, 246, 214]); }
    for (const [k, v] of [['task', task], ['drift', drift]]) if (v > 0) {
      const c = HUE[k], { q, w } = web[k];
      w.forEach((l, i) => { for (let j = 0; j < l.pts.length; j++) { const [x, y, s] = l.pts[j], hit = surge(s + i * 30, t, 90) * v; b.mix(x, y, c[hit > 0.4 ? 2 : 1], 0.35 + 0.6 * v); b.mix(x, y + 1, c[0], 0.6 * v); } });
      q.forEach(([x, y], i) => { const z = 0.6 + 0.4 * v, r = 12 * z + 7 * beat * v; b.glow(x, y, r * 2.3, c[1], 0.7 * v, 4); for (let j = -r; j <= r; j++) for (let p = -r; p <= r; p++) { const d = Math.hypot(p, j); if (d < r * 0.72) b.mix(x + p, y + j, d > r * 0.72 - 1.5 ? c[0] : c[p + j < 0 ? 2 : 1], 0.35 + 0.65 * v); } });
    }
    if (alert > 0) { // cold light climbs out of the brainstem on every beat
      wake.forEach((c, i) => { for (let q = 0; q < c.pts.length; q++) { const [x, y, s] = c.pts[q]; if (s / c.len > alert) continue; const hit = surge(s, t, 120); b.mix(x, y, COLD[hit > 0.6 ? 3 : hit > 0.2 ? 2 : 1], 0.95); if (hit > 0.35) b.mix(x + 1, y, COLD[2], 0.8); if (hit > 0.7 && q % 9 === 0) b.glow(x, y, 9, [60, 150, 255], 0.4, 2); } if (alert > 0.95) b.glow(...c.pts[c.pts.length - 1].slice(0, 2), 15 + beat * 9, [60, 150, 255], 0.35 + 0.35 * beat, 3); });
      b.glow(...LC, 16 + beat * 12, [60, 150, 255], 0.6 + 0.4 * beat, 4); b.rect(Math.round(LC[0]) - 3, Math.round(LC[1]) - 5, 6, 10, COLD[2]); b.rect(Math.round(LC[0]) - 1, Math.round(LC[1]) - 3, 3, 6, COLD[3]);
    }
    if (fast > 0) for (let i = 0; i < 46; i++) { // the front of the brain fires faster and faster
      const n = Math.floor(t * 9 + i * 0.37), k = (t * 9 + i * 0.37) % 1, x = PFC[0] + (noise(n * 3.1 + i * 17, 2) - 0.5) * 78, y = PFC[1] - 14 + (noise(n * 5.7 + i * 9, 6) - 0.5) * 96; if (cer(x, y) < 4) continue;
      const g = fast * (1 - k); b.glow(x, y, 10, [255, 210, 90], 0.75 * g, 3); b.rect(Math.round(x) - 1, Math.round(y) - 1, 3, 3, [255, 250, 220], g); const X = x + (noise(n, i) - 0.5) * 34, Y = y + (noise(i, n) - 0.5) * 34; if (cer(X, Y) > 3) b.line(x, y, X, Y, [255, 226, 140], 0.7 * g);
    }
    if (beat > 0.04) { const r = (1 - beat) * 210, [ox, oy] = flood > 0 ? NAC : pw > 0 ? VTA : at(10, -80), ring = flood > 0 ? [255, 150, 50] : [120, 200, 255]; // a wave of light rolls out through the folds on each beat
      for (let y = 90; y < 320; y++) for (let x = 60; x < 400; x++) { const q = Math.abs(Math.hypot(x - ox, y - oy) - r); if (q < 16 && cer(x, y) > 2) b.add(x, y, ring, Math.round((1 - q / 16) * beat * 4) / 4 * (flood > 0 ? 0.42 : 0.3)); } }
    if (flood > 0) for (let i = 0; i < 700 * flood; i++) { const a = noise(i * 5.3, 1) * 13, r = noise(i * 2.9, 4) * 230 * flood, x = NAC[0] + Math.cos(a) * r * 1.25 + 4 * Math.sin(t * 3 + i), y = NAC[1] - 18 + Math.sin(a) * r * 0.8; if (cer(x, y) > 3) { b.set(x, y, P.dopamine[3 + (i & 1)]); if (i % 4 === 0) b.glow(x, y, 7, [255, 140, 20], 0.5, 2); } }
    return b;
  }
  return { draw, at, web };
}
