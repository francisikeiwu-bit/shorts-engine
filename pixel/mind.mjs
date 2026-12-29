// The brain from the side and the hippocampus up close, 720 x 420, as they change through a life.
import { BEAT, Buf, sprite, ball, curve, path, polyField, rng, noise, fbm, tone, clamp, lerp, smooth, surge, ramp, TAU } from './lib.mjs';
import { P } from './palette.mjs';
import { folds } from './brain.mjs';
import { spline } from './club.mjs';

export const W = 720, H = 420;
const CER = [[176, 232], [160, 196], [166, 150], [196, 104], [246, 66], [310, 46], [380, 42], [446, 56], [502, 88], [540, 132], [556, 180], [548, 226], [522, 252], [486, 262], [452, 262], [420, 290], [374, 310], [318, 318], [270, 308], [246, 282], [240, 262], [214, 252]];
const CB = [[454, 268], [494, 262], [532, 262], [544, 288], [528, 322], [490, 340], [452, 330], [436, 298]], STEM = [[404, 296], [440, 292], [450, 330], [456, 420], [422, 420], [416, 340]];
const SYL = [[238, 256], [270, 250], [310, 240], [356, 222], [404, 202], [440, 184]], CEN = [[366, 42], [362, 84], [346, 124], [334, 164], [322, 206]];
export const SPOT = { pfc: [214, 164], broca: [264, 214], motor: [342, 110], touch: [382, 116], hearing: [368, 236], words: [432, 218], letters: [470, 256], sight: [526, 206], others: [452, 168], amygdala: [300, 266], hippocampus: [366, 272], balance: [494, 300], song: [390, 244] };
const COL = { teal: [60, 220, 180], rose: [250, 100, 180], gold: [255, 176, 46], ice: [120, 200, 255], red: [255, 80, 60], violet: [170, 120, 255] };

export function makeSide() {
  const still = new Buf(W, H), b = new Buf(W, H), cer = polyField(spline(CER), W, H, 4), cb = polyField(spline(CB), W, H, 4), st = polyField(spline(STEM), W, H, 4), FW = 220, FH = 150, F = folds(FW, FH, 1.55, 3.0, 11), R = rng(3);
  const fold = (x, y) => { const u = clamp((x - 140) / 2, 0, FW - 2), v = clamp((y - 30) / 2, 0, FH - 2), i = u | 0, j = v | 0, a = u - i, c = v - j; return lerp(lerp(F[j * FW + i], F[j * FW + i + 1], a), lerp(F[(j + 1) * FW + i], F[(j + 1) * FW + i + 1], a), c); };
  const gro = new Float32Array(W * H).fill(1); for (const [p, w] of [[SYL, 7], [CEN, 4]]) for (const [x, y, , d] of curve(path(p), 400, 10, W, H).cells) gro[y * W + x] = Math.min(gro[y * W + x], Math.abs(d) / w);
  const z = (x, y) => { const e = clamp(cer(x, y) / 26), g = Math.min(1, gro[clamp(y | 0, 0, H - 1) * W + clamp(x | 0, 0, W - 1)]); return Math.sqrt(1 - (1 - e) ** 2) * (0.35 + 0.65 * (0.5 + 0.5 * fold(x, y)) * g); };
  const paint = (old) => { for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const c = cer(x, y), k = cb(x, y), s = st(x, y); let v;
    if (c > 0) { const g = z(x, y), sh = 0.14 + g * 0.5 + (z(x + 1.5, y) - z(x - 1.5, y)) * 1.0 + (z(x, y + 1.5) - z(x, y - 1.5)) * 1.1 + 0.16 * smooth(90, -90, (y - 160) + (x - 340) * 0.35) - old * smooth(0.52, 0.2, g) * 0.35; v = c < 1.5 ? P.brain[0] : tone(old ? ramp('#2c1428', '#583048', '#8c5a68', '#b88890', '#dcbcb4', '#f4e4da') : P.brain, sh, x, y); if (old && g < 0.3) v = [22, 14, 40]; }
    else if (k > 0) { const a = y + 0.0035 * (x - 490) ** 2; v = k < 1.4 ? P.brain[0] : tone(P.brain, 0.5 + (Math.sin(a * 0.95) > 0.2 ? 0.14 : -0.22) - (y - 300) * 0.004 - (x - 490) * 0.0016, x, y); }
    else if (s > 0) v = s < 1.4 ? P.whiteMatter[0] : tone(P.whiteMatter, 0.62 - (x - 434) * 0.02 + (Math.sin(x * 0.9) > 0.6 ? -0.12 : 0), x, y);
    else v = tone(P.ink, 0.12 + fbm(x * 0.012, y * 0.012) * 0.5 + 0.35 * Math.exp(Math.max(c, k, s) / 12), x, y, 1); still.set(x, y, v); } };
  const arcs = {}; const arc = (p) => { const k = p.map((q) => (typeof q === 'string' ? SPOT[q] : q)); return (arcs[JSON.stringify(p)] ??= curve(path(k), 260, 2, W, H)); }; const stills = {};
  /** on: { place: [colour, strength 0..1, radius] }, links: [[places or points], colour, strength], song 0..1, old 0..1, busy 0..1, dim 0..1 */
  function draw(t, { on = {}, links = [], song = 0, old = 0, busy = 0.5, dim = 0.35, beat = 0 } = {}) {
    const key = old > 0.5 ? 1 : 0; if (!stills[key]) { paint(key); stills[key] = still.d.slice(); } b.d.set(stills[key]);
    if (dim > 0) for (let i = 0; i < b.d.length; i += 3) { b.d[i] *= 1 - 0.5 * dim; b.d[i + 1] *= 1 - 0.52 * dim; b.d[i + 2] *= 1 - 0.3 * dim; }
    for (let i = 0; i < 90 * busy; i++) { const n = Math.floor(t * 2.2 + i * 0.37), k = (t * 2.2 + i * 0.37) % 1, x = 160 + noise(n * 3.1 + i * 17, 2) * 400, y = 45 + noise(n * 5.7 + i * 9, 6) * 270; if (cer(x, y) < 8) continue; const g = Math.sin(k * Math.PI) * 0.8; b.glow(x, y, 9, [120, 170, 255], 0.55 * g, 3); b.rect(Math.round(x) - 1, Math.round(y) - 1, 2, 2, [230, 240, 255], g); }
    for (const [name, [c, s, r = 34]] of Object.entries(on)) if (s > 0) { const [cx, cy] = SPOT[name], C = COL[c]; for (let y = cy - r * 1.3 | 0; y < cy + r * 1.3; y++) for (let x = cx - r * 1.4 | 0; x < cx + r * 1.4; x++) { if (Math.max(cer(x, y), cb(x, y)) < 1.5) continue; const q = 1 - Math.hypot((x - cx) / (r * 1.25), (y - cy) / r) + (noise(x * 0.09, y * 0.09) - 0.5) * 0.4; if (q > 0) { const g = name === 'balance' ? 0.8 : 0.35 + 0.9 * z(x, y); b.mix(x, y, C.map((v) => v * g), clamp(Math.ceil(q * 5) / 4) * 0.78 * s); } } b.glow(cx, cy, r * (1.5 + 0.5 * beat), C, (0.32 + 0.4 * beat) * s, 5); }
    for (const [p, c, s] of links) { const l = arc(p), C = COL[c]; l.pts.forEach(([x, y, d], j) => { if (j / l.pts.length > s) return; const hit = surge(d, t, 80); for (let w = -1; w <= 1; w++) b.mix(x, y + w, hit > 0.5 ? [255, 255, 255] : C.map((v) => v * (w ? 0.6 : 1)), 0.9); if (hit > 0.75 && j % 5 === 0) b.glow(x, y, 11, C, 0.5, 2); }); }
    if (song > 0) { const [x, y] = SPOT.song; b.glow(x, y, 26 + 16 * beat, COL.gold, 0.7 * song, 5); for (let i = 0; i < 9; i++) { const a = i * 2.4, r = Math.sqrt(i) * 5; b.blit(NEU, x + Math.cos(a) * r, y + Math.sin(a) * r * 0.8, { a: song, to: P.dopamine[4], lit: clamp(0.5 + 0.5 * Math.sin(t / BEAT * Math.PI - i * 0.7)) * 0.7 }); } }
    return b;
  }
  return { draw };
}
const NEU = sprite(13, 13, ball(4.2), P.dopamine, { base: 0.6, gain: 0.7 });

// ---- hippocampus: two interlocking curls of cells that turn a moment into a memory ----
export function makeHippo() {
  const still = new Buf(W, H), b = new Buf(W, H), R = rng(14); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) still.set(x, y, tone(ramp('#0a0b20', '#121536', '#1d2250', '#2a326c'), 0.12 + fbm(x * 0.014, y * 0.014) * 0.8, x, y, 1));
  const CA = [[618, 330], [560, 352], [470, 356], [372, 340], [276, 296], [214, 226], [222, 150], [286, 98], [370, 92], [430, 128], [440, 176]], DG = [[560, 266], [486, 282], [410, 272], [356, 236], [352, 190], [396, 176], [470, 190], [548, 208]], ca = curve(path(CA), 700, 26, W, H), dg = curve(path(DG), 500, 18, W, H);
  for (const [c, col] of [[ca, [60, 44, 110]], [dg, [40, 74, 104]]]) for (const [x, y, , d] of c.cells) still.mix(x, y, col, 0.55 * (1 - Math.abs(d) / 30));
  const mk = (c, n, r, spread) => Array.from({ length: n }, (_, i) => { const s = (i + 0.5) / n * c.len, p = c.at(s), o = (R() - 0.5) * spread; return { x: p.x + p.nx * o, y: p.y + p.ny * o, s: s / c.len, r: r * (0.85 + R() * 0.3), nx: p.nx, ny: p.ny }; }); const A = mk(ca, 150, 6.4, 22), D = mk(dg, 260, 3.9, 20);
  for (const c of A) for (let i = 0; i < 44; i++) still.mix(c.x + c.nx * i + 3 * Math.sin(i * 0.3 + c.s * 60), c.y + c.ny * i, [110, 78, 170], 0.42 * (1 - i / 44)); for (const c of D) if (R() < 0.6) for (let i = 0; i < 26; i++) still.mix(c.x - c.nx * i, c.y - c.ny * i, [70, 130, 150], 0.4 * (1 - i / 26));
  const sp = (rp, r) => sprite(2 * Math.ceil(r) + 3, 2 * Math.ceil(r) + 3, ball(r), rp, { base: 0.55, gain: 1 }), PY = ramp('#2a1450', '#54309a', '#8a62d8', '#c0a4f8', '#f4ecff'), GR = ramp('#0c3044', '#1c6478', '#38a4a8', '#8ce4d0', '#ecfff4'), sA = sp(PY, 6.4), sD = sp(GR, 3.9), gA = sp(P.dopamine, 7), nD = sp(ramp('#1c4a10', '#3c9a20', '#7ce04a', '#c8ff90', '#fafff0'), 5), IN = path([[720, 250], [640, 236], [600, 240], [556, 236]]), M = path([[430, 230], [330, 250], [262, 236]]);
  /** play 0..1 position of one memory running round the circuit (repeats); keep 0..1 how much of it stays lit; young 0..1 newborn cells; quiet 0..1 */
  function draw(t, { keep = 0, young = 0, quiet = 0, beat = 0, speed = 1 } = {}) {
    b.copy(still); const k = ((t / BEAT / 4) * speed) % 1;
    for (const [f, a, z, c] of [[IN, 0, 0.22, [255, 230, 150]], [M, 0.4, 0.6, [255, 200, 90]]]) for (let i = 0; i < 120; i++) { const q = i / 120, [x, y] = f(q), hit = Math.exp(-(((a + q * (z - a) - k) / 0.035) ** 2)); b.mix(x, y, hit > 0.3 ? [255, 250, 220] : c, 0.3 + 0.6 * hit); b.mix(x, y + 1, c, 0.3); if (hit > 0.7 && i % 3 === 0) b.glow(x, y, 13, [255, 180, 60], 0.5, 3); }
    D.forEach((c, i) => { const hit = Math.exp(-(((lerp(0.2, 0.42, c.s) - k) / 0.03) ** 2)) * (i % 3 === 0 ? 1 : 0.15) * (1 - quiet); b.blit(sD, c.x, c.y, { to: [255, 236, 170], lit: hit }); if (hit > 0.6) b.glow(c.x, c.y, 14, [255, 180, 60], 0.5, 3); if (young > 0 && i % 9 === 4 && (i / D.length) < young) { b.glow(c.x, c.y, 15 + 6 * beat, [120, 255, 90], 0.5, 3); b.blit(nD, c.x, c.y); } });
    A.forEach((c, i) => { const mem = [3, 9, 14, 22, 31, 38, 47, 55, 64, 72, 80, 91, 99, 108, 117, 126, 138].includes(i), hit = Math.exp(-(((lerp(1, 0.58, c.s) - k) / 0.04) ** 2)) * (mem ? 1 : 0.2) * (1 - quiet * 0.8), held = mem ? keep : 0; b.blit(held > 0.4 ? gA : sA, c.x, c.y, { to: [255, 240, 190], lit: Math.max(hit, held * (0.2 + 0.4 * beat)) }); if (hit > 0.5 || held > 0.3) b.glow(c.x, c.y, 18, [255, 170, 50], 0.55 * Math.max(hit, held * 0.7), 3); });
    return b;
  }
  return { draw, DGpt: [470, 282], CA1: [470, 356], CA3: [222, 190], IN: [640, 236] };
}
