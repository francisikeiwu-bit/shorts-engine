// Organs for the long videos, 720 x 420, drawn so that every part grows out of the part it belongs to.
import { BEAT, Buf, sprite, ball, curve, path, polyField, rng, noise, fbm, tone, clamp, lerp, smooth, surge, ramp, TAU } from './lib.mjs';
import { P } from './palette.mjs';
import { folds } from './brain.mjs';
import { PROFILE, spline } from './club.mjs';

export const W = 720, H = 420;
const dot = (b, x, y, r, c, a = 1) => { for (let j = -Math.ceil(r); j <= r; j++) for (let i = -Math.ceil(r); i <= r; i++) if (i * i + j * j <= r * r + 0.3) b.mix(Math.round(x) + i, Math.round(y) + j, c, a); };
const tube = (b, f, n, r, rp, o = {}) => { for (const [x, y, s, d] of curve(f, n, r + 1, b.w, b.h).cells) if (Math.abs(d) <= r) b.set(x, y, Math.abs(d) > r - 1.1 ? rp[0] : tone(rp, 0.62 + (d / r) * 0.3 + (o.ring && s % o.ring < 1.6 ? -0.22 : 0) + (noise(x * 0.3, y * 0.3) - 0.5) * 0.1, x, y)); };

// ---- lungs: one airway branching into bunches of air sacs, each wrapped in the small vessels that carry its oxygen ----
export function makeAir() {
  const still = new Buf(W, H), b = new Buf(W, H), TIS = ramp('#2a0a24', '#46123a', '#6a2050', '#94385f'), AW = ramp('#5a1a3c', '#a04664', '#dc8488', '#f8bcae', '#ffe8dc'), VE = ramp('#1a1450', '#33308e', '#5a62cc', '#94a8f0', '#d4e0ff'), AR = ramp('#5a0a1c', '#a81e30', '#e04a44', '#ff8c70', '#ffd0b0');
  const WET = ramp('#0f2a4a', '#1c4c78', '#3480a8', '#6cb8cc', '#c0ecec'), AIR = ramp('#5a2440', '#8e3e58', '#c86a74', '#f0a090', '#ffd8c4');
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) still.set(x, y, tone(TIS, 0.2 + fbm(x * 0.02, y * 0.02) * 0.7, x, y, 1));
  const TREE = [[[360, -30], [358, 30], [360, 84], 19], [[360, 70], [290, 104], [216, 142], 13], [[360, 70], [436, 106], [506, 146], 13], [[360, 76], [364, 150], [358, 232], 11], [[220, 140], [160, 122], [104, 92], 9], [[220, 140], [160, 210], [116, 296], 9], [[226, 146], [246, 220], [240, 320], 9], [[502, 144], [566, 124], [618, 92], 9], [[502, 144], [560, 210], [612, 296], 9], [[496, 148], [476, 230], [478, 324], 9]];
  for (const [side, rp] of [[1, VE], [-1, AR]]) for (const [a, m, c, r] of TREE) tube(still, path([a, m, c].map(([x, y]) => [x + side * (r + 5), y + side * 3])), 200, 4.6, rp);
  for (const [a, m, c, r] of [...TREE].reverse()) tube(still, path([a, m, c]), 220, r, AW, { ring: 13 });
  const ENDS = [[104, 92], [116, 296], [240, 320], [358, 262], [478, 324], [612, 296], [618, 92]], R = rng(6), sac = []; ENDS.forEach(([x, y], q) => { for (let i = 0; i < 17; i++) { const a = i * 2.4 + q, r = 15.5 * Math.sqrt(i); sac.push({ x: x + Math.cos(a) * r * 1.12, y: y + Math.sin(a) * r, r: 20 + R() * 5, z: 60 - r, q, ph: i / 17 }); } });
  const own = new Int16Array(W * H).fill(-1), Z = new Float32Array(W * H).fill(-1); sac.forEach((s, k) => { for (let y = Math.floor(s.y - s.r); y <= s.y + s.r; y++) for (let x = Math.floor(s.x - s.r); x <= s.x + s.r; x++) { if (x < 0 || y < 0 || x >= W || y >= H) continue; const d = Math.hypot(x - s.x, y - s.y) / s.r; if (d > 1) continue; const z = s.z + s.r * Math.sqrt(1 - d * d), i = y * W + x; if (z > Z[i]) { Z[i] = z; own[i] = k; } } });
  const net = []; sac.forEach((s, k) => { for (let n = 0; n < 2; n++) { const rot = k * 1.3 + n * 1.5, e = 0.36 + 0.2 * n; for (let a = 0; a < Math.PI; a += 0.05) { const u = Math.cos(a) * s.r * 0.99, v = Math.sin(a) * s.r * e, x = Math.round(s.x + u * Math.cos(rot) - v * Math.sin(rot)), y = Math.round(s.y + u * Math.sin(rot) + v * Math.cos(rot)); if (x >= 0 && y >= 0 && x < W && y < H && own[y * W + x] === k) net.push([x, y, k, a / Math.PI + n * 0.5]); } } });
  /** air 0..1 pushes the fluid out, bunch by bunch */
  function draw(t, { air = 0 } = {}) {
    b.copy(still); const fill = sac.map((s) => clamp(air * 1.9 - s.q * 0.05 - s.ph * 0.5)), br = 0.5 + 0.5 * Math.sin(t * 1.3);
    for (let i = 0; i < own.length; i++) { const k = own[i]; if (k < 0) continue; const s = sac[k], f = fill[k], x = i % W, y = (i - x) / W, dx = (x - s.x) / s.r, dy = (y - s.y) / s.r, d = Math.hypot(dx, dy), rr = lerp(0.9, 0.95 + 0.05 * br, f), wet = dy + 0.05 * Math.sin(x * 0.14 + t * 1.6) > lerp(-1.3, 1.25, f), v = 0.52 - (dx + dy) * 0.3 + 0.5 * Math.exp(-(((dx + 0.36) / 0.18) ** 2) - ((dy + 0.42) / 0.14) ** 2); b.set(x, y, d > rr ? AW[0] : d > rr - 0.08 ? AW[2] : tone(wet ? WET : AIR, v, x, y)); }
    for (const [x, y, k, u] of net) { const rp = fill[k] > 0.7 ? AR : VE, q = (((u - t * 0.16) % 1) + 1) % 1; b.set(x, y, rp[q < 0.18 ? 4 : 2]); b.mix(x + 1, y + 1, rp[0], 0.6); }
    return b;
  }
  return { draw, sac, SAC: [104, 92], AIRWAY: [360, 40], CAP: [612, 280], TUBE: [300, 100] };
}

// ---- the brain seen from the side, sitting inside the head it belongs to ----
const CER = [[176, 232], [160, 196], [166, 150], [196, 104], [246, 66], [310, 46], [380, 42], [446, 56], [502, 88], [540, 132], [556, 180], [548, 226], [522, 252], [486, 262], [452, 262], [420, 290], [374, 310], [318, 318], [270, 308], [246, 282], [240, 262], [214, 252]];
const CB = [[424, 270], [452, 236], [530, 232], [562, 262], [556, 300], [526, 330], [484, 340], [446, 328], [426, 300]], STEM = [[386, 268], [444, 262], [450, 300], [444, 330], [452, 366], [462, 430], [424, 430], [414, 374], [396, 344], [382, 312]];
const SYL = [[238, 256], [270, 250], [310, 240], [356, 222], [404, 202], [440, 184]], CEN = [[366, 42], [362, 84], [346, 124], [334, 164], [322, 206]];
export const SPOT = { pfc: [214, 164], broca: [264, 214], motor: [342, 110], touch: [382, 116], hearing: [368, 236], words: [432, 218], letters: [470, 256], sight: [526, 206], others: [452, 168], amygdala: [300, 266], hippocampus: [366, 272], balance: [494, 300], song: [390, 240], stem: [424, 350], hypothalamus: [340, 262] };
const COL = { teal: [60, 220, 180], rose: [250, 100, 180], gold: [255, 176, 46], ice: [120, 200, 255], red: [255, 80, 60], violet: [170, 120, 255] }, OLD = ramp('#2c1428', '#583048', '#8c5a68', '#b88890', '#dcbcb4', '#f4e4da');
export function makeSide() {
  const b = new Buf(W, H), cer = polyField(spline(CER), W, H, 4), cb = polyField(spline(CB), W, H, 4), st = polyField(spline(STEM), W, H, 4), FW = 220, FH = 150, F = folds(FW, FH, 1.55, 3.0, 11), hd = polyField(spline(PROFILE).map(([x, y]) => [340 + (x - 12) * 2.2, 206 + (y + 62) * 2.2]), W, H + 60, 5);
  const fold = (x, y) => { const u = clamp((x - 140) / 2, 0, FW - 2), v = clamp((y - 30) / 2, 0, FH - 2), i = u | 0, j = v | 0, a = u - i, c = v - j; return lerp(lerp(F[j * FW + i], F[j * FW + i + 1], a), lerp(F[(j + 1) * FW + i], F[(j + 1) * FW + i + 1], a), c); };
  const gro = new Float32Array(W * H).fill(1); for (const [p, w] of [[SYL, 7], [CEN, 4]]) for (const [x, y, , d] of curve(path(p), 400, 10, W, H).cells) gro[y * W + x] = Math.min(gro[y * W + x], Math.abs(d) / w);
  const z = (x, y) => { const e = clamp(cer(x, y) / 26), g = Math.min(1, gro[clamp(y | 0, 0, H - 1) * W + clamp(x | 0, 0, W - 1)]); return Math.sqrt(1 - (1 - e) ** 2) * (0.35 + 0.65 * (0.5 + 0.5 * fold(x, y)) * g); };
  const HEAD = ramp('#1c1032', '#2a1840', '#3a2150', '#4c2c5e'), rnd = (f, x, y, r) => { const q = (X, Y) => { const e = clamp(f(X, Y) / r); return Math.sqrt(1 - (1 - e) ** 2); }; return (q(x + 1, y) - q(x - 1, y) + (q(x, y + 1) - q(x, y - 1)) * 1.1) * 2.2; }, stills = {};
  const paint = (old) => { const s0 = new Buf(W, H); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const c = cer(x, y), k = cb(x, y), s = st(x, y), h = hd(x, y); let v;
    if (c > 0) { const g = z(x, y), sh = 0.14 + g * 0.5 + (z(x + 1.5, y) - z(x - 1.5, y)) * 1.0 + (z(x, y + 1.5) - z(x, y - 1.5)) * 1.1 + 0.16 * smooth(90, -90, (y - 160) + (x - 340) * 0.35) - old * smooth(0.5, 0.2, g) * 0.22; v = c < 1.5 ? P.brain[0] : tone(old ? OLD : P.brain, sh, x, y); }
    else if (k > 0) { const a = y + 0.0035 * (x - 490) ** 2; v = k < 1.4 ? P.brain[0] : tone(old ? OLD : P.brain, 0.5 + rnd(cb, x, y, 22) + (Math.sin(a * 0.95) > 0.2 ? 0.12 : -0.2) - 0.42 * smooth(-16, 0, c), x, y); }
    else if (s > 0) v = s < 1.4 ? P.whiteMatter[0] : tone(P.whiteMatter, 0.56 + rnd(st, x, y, 16) + (Math.sin(x * 0.9 + y * 0.05) > 0.6 ? -0.1 : 0) - 0.4 * smooth(-18, 0, Math.max(c, k)), x, y);
    else if (h > 0) v = h < 1.6 ? [150, 108, 150] : h < 9 ? tone(HEAD, 0.95, x, y) : h < 17 ? (h < 10.4 || h > 15.6 ? [70, 52, 84] : noise(x * 0.5, y * 0.5) > 0.6 ? [150, 132, 150] : [186, 168, 178]) : tone(HEAD, 0.25 + fbm(x * 0.02, y * 0.02) * 0.5 + 0.25 * Math.exp(Math.max(c, k, s) / 12), x, y, 1);
    else v = tone(P.ink, 0.12 + fbm(x * 0.012, y * 0.012) * 0.5, x, y, 1); s0.set(x, y, v); } return s0.d; };
  const arcs = {}, arc = (p) => (arcs[JSON.stringify(p)] ??= curve(path(p.map((q) => (typeof q === 'string' ? SPOT[q] : q))), 260, 2, W, H));
  /** on: { place: [colour, strength 0..1, radius] }, links: [[places or points], colour, how far], song 0..1, old 0..1, busy 0..1, dim 0..1, wave 0..1 slow sleep waves */
  function draw(t, { on = {}, links = [], song = 0, old = 0, busy = 0.5, dim = 0.35, wave = 0 } = {}) {
    const lv = Math.round(old * 2) / 2; b.d.set(stills[lv] ??= paint(lv)); const br = 0.5 + 0.5 * Math.sin(t * 1.2);
    if (dim > 0) for (let i = 0; i < b.d.length; i += 3) { b.d[i] *= 1 - 0.5 * dim; b.d[i + 1] *= 1 - 0.52 * dim; b.d[i + 2] *= 1 - 0.3 * dim; }
    if (wave > 0) for (let y = 40; y < 320; y++) for (let x = 158; x < 560; x++) { if (cer(x, y) < 1.5) continue; const q = Math.pow(0.5 + 0.5 * Math.sin((x - 160) * 0.022 - t * 1.5 + 0.004 * (y - 180)), 4); if (q > 0.12) b.add(x, y, [70, 110, 220], Math.round(q * 5) / 5 * wave * (0.25 + 0.6 * z(x, y))); }
    for (let i = 0; i < 70 * busy; i++) { const n = Math.floor(t * 0.7 + i * 0.37), k = (t * 0.7 + i * 0.37) % 1, x = 160 + noise(n * 3.1 + i * 17, 2) * 400, y = 45 + noise(n * 5.7 + i * 9, 6) * 270; if (cer(x, y) < 8) continue; const g = Math.sin(k * Math.PI) * 0.6; b.glow(x, y, 10, [120, 170, 255], 0.5 * g, 4); }
    const spots = { ...on }; if (song > 0) spots.song = ['gold', song, 30];
    for (const [name, [c, s, r = 34]] of Object.entries(spots)) if (s > 0) { const [cx, cy] = SPOT[name], C = COL[c], low = name === 'balance' || name === 'stem'; for (let y = cy - r * 1.3 | 0; y < cy + r * 1.3; y++) for (let x = cx - r * 1.4 | 0; x < cx + r * 1.4; x++) { if ((low ? Math.max(cb(x, y), st(x, y)) : cer(x, y)) < 1.5 || (low && cer(x, y) > 0)) continue; const q = 1 - Math.hypot((x - cx) / (r * 1.25), (y - cy) / r) + (noise(x * 0.09, y * 0.09) - 0.5) * 0.4; if (q > 0) { const g = low ? 0.8 : 0.35 + 0.9 * z(x, y); b.mix(x, y, C.map((v) => v * g), clamp(Math.ceil(q * 6) / 5) * (0.62 + 0.16 * br) * s); } } b.glow(cx, cy, r * (1.5 + 0.25 * br), C, (0.3 + 0.18 * br) * s, 7); }
    for (const [p, c, s] of links) { const l = arc(p), C = COL[c]; l.pts.forEach(([x, y, d], j) => { if (j / l.pts.length > s) return; const f = (((d / 90 - t * 0.5) % 1) + 1) % 1, hit = Math.exp(-((Math.min(f, 1 - f) / 0.14) ** 2)); for (let w = -1; w <= 1; w++) b.mix(x, y + w, hit > 0.5 ? [255, 255, 240] : C.map((v) => v * (w ? 0.6 : 1)), 0.9); if (hit > 0.8 && j % 6 === 0) b.glow(x, y, 9, C, 0.35, 3); }); }
    return b;
  }
  return { draw };
}

// ---- hippocampus: two curls of cells folded into each other inside the temporal lobe ----
export function makeHippo() {
  const still = new Buf(W, H), b = new Buf(W, H), R = rng(14), BG = ramp('#1e0e2c', '#30173c', '#46244e', '#5e3460', '#784a72');
  const CA = [[618, 330], [560, 352], [470, 356], [372, 340], [276, 296], [214, 226], [222, 150], [286, 98], [370, 92], [430, 128], [440, 176]], DG = [[560, 266], [486, 282], [410, 272], [356, 236], [352, 190], [396, 176], [470, 190], [548, 208]], ca = curve(path(CA), 700, 58, W, H), dg = curve(path(DG), 500, 40, W, H), D0 = new Float32Array(W * H).fill(99), D1 = D0.slice();
  for (const [x, y, , d] of ca.cells) D0[y * W + x] = d; for (const [x, y, , d] of dg.cells) D1[y * W + x] = d;
  const lay = [[70, 48, 112], [96, 68, 146], [120, 92, 176]], lay2 = [[34, 74, 100], [44, 100, 122], [62, 130, 146]];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const a = Math.abs(D0[y * W + x]), c = Math.abs(D1[y * W + x]), n = (noise(x * 0.12, y * 0.12) - 0.5) * 6; let v = tone(BG, 0.2 + fbm(x * 0.016, y * 0.016) * 0.75 + (Math.sin(x * 0.05 + y * 0.32 + 4 * noise(x * 0.01, y * 0.02)) > 0.86 ? 0.1 : 0), x, y, 1); if (a + n < 46) v = tone(lay, 0.95 - (a + n) / 50, x, y, 1); if (a + n >= 46 && a + n < 48.5) v = [150, 120, 178]; if (c + n < 30 && c < a) v = tone(lay2, 0.95 - (c + n) / 34, x, y, 1); still.set(x, y, v); }
  const mk = (c, n, r, spread) => Array.from({ length: n }, (_, i) => { const s = (i + 0.5) / n * c.len, p = c.at(s), o = (((i * 0.618) % 1) - 0.5) * spread; return { x: p.x + p.nx * o, y: p.y + p.ny * o, s: s / c.len, r: r * (0.9 + R() * 0.2), nx: p.nx, ny: p.ny }; }), A = mk(ca, 210, 6.4, 17), D = mk(dg, 330, 3.9, 17);
  for (const c of A) for (const s of [1, -0.7]) for (let i = 0; i < 40 * Math.abs(s); i++) still.mix(c.x + Math.sign(s) * c.nx * i + 2 * Math.sin(i * 0.3 + c.s * 60), c.y + Math.sign(s) * c.ny * i, [160, 130, 220], 0.42 * (1 - i / 44)); for (const c of D) for (let i = 0; i < 26; i++) still.mix(c.x - c.nx * i, c.y - c.ny * i, [110, 190, 200], 0.34 * (1 - i / 26));
  const sp = (rp, r) => sprite(2 * Math.ceil(r) + 3, 2 * Math.ceil(r) + 3, ball(r), rp, { base: 0.55, gain: 1 }), PY = ramp('#2a1450', '#54309a', '#8a62d8', '#c0a4f8', '#f4ecff'), GR = ramp('#0c3044', '#1c6478', '#38a4a8', '#8ce4d0', '#ecfff4'), sA = sp(PY, 6.4), sD = sp(GR, 3.9), gA = sp(P.dopamine, 7), nD = sp(ramp('#1c4a10', '#3c9a20', '#7ce04a', '#c8ff90', '#fafff0'), 5);
  const WAY = [[path([[724, 246], [670, 238], [612, 246], [560, 266]]), 0, 0.2], [path([[354, 214], [310, 226], [264, 214], [222, 190]]), 0.42, 0.58], [path([[618, 330], [660, 322], [724, 300]]), 0.98, 1.12]], F = ramp('#5a3a18', '#a87a2c', '#e8bc58', '#ffe8a8'); for (const [f] of WAY) for (let q = -3; q <= 3; q++) for (let i = 0; i <= 160; i++) { const [x, y] = f(i / 160); still.set(x, y + q * 1.6, F[Math.abs(q) === 3 ? 0 : 1 + ((i + q * 3 & 4) ? 1 : 0)]); }
  /** keep 0..1 how much of one memory stays lit; young 0..1 newborn cells; pace: rounds of the circuit per second */
  function draw(t, { keep = 0, young = 0, pace = 0.11, run = 1 } = {}) {
    b.copy(still); const k = (t * pace) % 1.15, br = 0.5 + 0.5 * Math.sin(t * 1.2);
    for (const [f, a, z] of WAY) for (let i = 0; i < 120; i++) { const q = i / 120, [x, y] = f(q), hit = run * Math.exp(-(((a + q * (z - a) - k) / 0.03) ** 2)); if (hit > 0.1) { for (let w = -2; w <= 2; w++) b.mix(x, y + w, [255, 246, 200], hit); if (i % 4 === 0) b.glow(x, y, 13, [255, 190, 80], 0.4 * hit, 4); } }
    D.forEach((c, i) => { const hit = run * Math.exp(-(((lerp(0.2, 0.42, c.s) - k) / 0.03) ** 2)) * (i % 3 === 0 ? 1 : 0.15); b.blit(sD, c.x, c.y, { to: [255, 236, 170], lit: hit }); if (hit > 0.6) b.glow(c.x, c.y, 12, [255, 180, 60], 0.3, 4); if (i % 9 === 4 && ((i * 0.618) % 1) < young) { b.glow(c.x, c.y, 13 + 4 * br, [120, 255, 90], 0.4, 4); b.blit(nD, c.x, c.y); } });
    A.forEach((c, i) => { const mem = i % 9 === 4, hit = run * Math.exp(-(((lerp(1, 0.58, c.s) - k) / 0.04) ** 2)) * (mem ? 1 : 0.2), held = mem ? keep : 0; b.blit(held > 0.4 ? gA : sA, c.x, c.y, { to: [255, 240, 190], lit: Math.max(hit, held * (0.15 + 0.3 * br)) }); if (hit > 0.5 || held > 0.3) b.glow(c.x, c.y, 17, [255, 170, 50], 0.4 * Math.max(hit, held * 0.7), 4); });
    return b;
  }
  return { draw, DG: [420, 274], CA1: [470, 356], CA3: [222, 190], IN: [650, 240] };
}

// ---- before birth: new cells climbing long guide fibres to build the cortex from the inside out ----
export function makeClimb() {
  const still = new Buf(W, H), b = new Buf(W, H), R = rng(21), BG = ramp('#1a0a24', '#2c1236', '#421d4a', '#5c2c5c'), GL = ramp('#1c4a5c', '#2f7c8a', '#5cb8b4', '#aeeadc'), CE = ramp('#5a1a4a', '#a83e78', '#ee7ca4', '#ffc0cc', '#fff0ee'), floor = (x) => 366 + 7 * Math.sin(x * 0.02), roof = (x) => 44 + 9 * Math.sin(x * 0.017 + 1);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const f = floor(x), r = roof(x); let v = tone(BG, 0.2 + fbm(x * 0.02, y * 0.012) * 0.7, x, y, 1); if (y < r) v = y > r - 3 ? [190, 130, 160] : tone(ramp('#12203e', '#1c3258', '#2c4a74'), 0.3 + noise(x * 0.04, y * 0.1) * 0.5, x, y, 1); if (y > f + 34) v = y < f + 37 ? [150, 190, 200] : tone(ramp('#12304a', '#1c4c66', '#2c6c80'), 0.3 + noise(x * 0.04, y * 0.1) * 0.5, x, y, 1); still.set(x, y, v); }
  const G = Array.from({ length: 19 }, (_, i) => { const x = 16 + i * 38.5, f = path([[x, floor(x)], [x + 10 * Math.sin(i), 260], [x - 9 * Math.sin(i * 2), 150], [x + 5, roof(x) + 2]]); return { x, f, c: curve(f, 300, 2, W, H) }; });
  for (const g of G) { for (const [x, y, , d] of g.c.cells) if (Math.abs(d) < 1.7) still.set(x, y, GL[d < 0 ? 2 : 1]); const [ex, ey] = g.f(1); for (let i = -12; i <= 12; i++) still.set(ex + i, ey - 2 + Math.abs(i) * 0.12, GL[2]); }
  const body = (rx, ry, rp) => sprite(2 * Math.ceil(rx) + 3, 2 * Math.ceil(ry) + 3, (x, y) => { const q = 1 - (x / rx) ** 2 - (y / ry) ** 2; return q > 0 ? Math.sqrt(q) : 0; }, rp, { base: 0.55, gain: 1.4, cf: (x, y, v) => (Math.hypot(x / rx, y / ry) < 0.42 ? tone(P.nucleus, v, x + 40 | 0, y + 40 | 0) : null) }), GLB = body(9, 15, GL), CL = body(6.5, 12, CE), ST = body(8, 8.5, CE);
  /** built 0..1 how many layers are finished */
  function draw(t, { built = 0.3 } = {}) {
    b.copy(still); const N = 7, top = 74, gap = 21;
    G.forEach((g, i) => { b.blit(GLB, g.x, floor(g.x) + 14, { flip: false });
      const done = built * N; for (let n = 0; n < N; n++) { const k = clamp(done - n); if (k <= 0) continue; for (const o of [-9, 10]) { const y = roof(g.x) + top - 40 + (N - 1 - n) * gap; const [gx] = g.f(clamp((floor(g.x) - y) / (floor(g.x) - roof(g.x)))); b.blit(ST, gx + o, y + 3 * Math.sin(i * 3 + n), { a: k }); } }
      for (let m = 0; m < 2; m++) { const u = (t * 0.028 + noise(i, m) + m * 0.5) % 1, lim = lerp(0.42, 0.93, built), k = 0.04 + u * lim, [x, y] = g.f(k), [x2, y2] = g.f(k + 0.02), a = smooth(0, 0.08, u) * (1 - smooth(0.93, 1, u)); for (let q = 12; q < 30; q++) b.mix(x + (x2 - x) * q / 8, y - q, CE[2], a * 0.9); b.glow(x, y, 20, [255, 130, 170], 0.35 * a, 4); b.blit(CL, x, y + 1.5 * Math.sin(t * 2 + i), { a }); } });
    return b;
  }
  return { draw, GUIDE: [401, 250], NURSERY: [401, 380], TOP: [401, 90] };
}

// ---- the sleeping brain: the spaces between cells open and clear water runs along the vessels, carrying the day's waste away ----
export function makeWash() {
  const still = new Buf(W, H), b = new Buf(W, H), R = rng(33), CEL = ramp('#26123c', '#40205a', '#64387e', '#8c5aa2', '#b88cc8'), W2 = ramp('#0a2440', '#12406a', '#2470a0', '#5cb4d4', '#c4f0f6'), VES = ramp('#4a0c1c', '#8a1c2c', '#c83c3c', '#f07a5c', '#ffc8a0'), va = path([[-20, 120], [160, 96], [380, 150], [560, 130], [740, 176]]), vb = path([[-20, 352], [200, 330], [420, 356], [600, 330], [740, 346]]), A = curve(va, 500, 44, W, H), B = curve(vb, 500, 40, W, H), DA = new Float32Array(W * H).fill(99), SA = DA.slice(); for (const c of [A, B]) for (const [x, y, s, d] of c.cells) if (Math.abs(d) < Math.abs(DA[y * W + x])) { DA[y * W + x] = d; SA[y * W + x] = s; }
  const seeds = []; for (let i = 0; i < 4000 && seeds.length < 150; i++) { const c = [R() * W, R() * H]; if (seeds.every((s) => Math.hypot(s[0] - c[0], s[1] - c[1]) > 40)) seeds.push(c); } const own = new Int16Array(W * H), E = new Float32Array(W * H); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let d1 = 1e9, d2 = 1e9, k = 0; const X = x + 8 * (noise(x * 0.05, y * 0.05) - 0.5), Y = y + 8 * (noise(x * 0.05 + 9, y * 0.05) - 0.5); seeds.forEach((s, i) => { const d = Math.hypot(X - s[0], Y - s[1]); if (d < d1) { d2 = d1; d1 = d; k = i; } else if (d < d2) d2 = d; }); own[y * W + x] = k; E[y * W + x] = (d2 - d1) / 2; }
  const waste = Array.from({ length: 70 }, (_, i) => ({ s: R(), o: R() < 0.5 ? -1 : 1, v: 0.6 + R() * 0.6, r: 1.6 + R() * 1.6, c: i & 1 ? va : vb, C: i & 1 ? A : B }));
  /** open 0..1 how far the gaps between the cells have widened; flow 0..1 */
  function draw(t, { open = 0, flow = 1, clear = 0 } = {}) {
    const g = 1.4 + open * 4.6 + 0.4 * Math.sin(t * 1.1) * open, r0 = 13 + 1.5 * Math.sin(t * 1.1), r1 = r0 + 8 + 5 * open;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x, d = Math.abs(DA[i]); let c;
      if (d < r0) c = d > r0 - 2 ? VES[0] : tone(VES, 0.5 + DA[i] * 0.018 + 0.18 * (noise(SA[i] * 0.09 - t * 2.2, DA[i] * 0.3) - 0.5), x, y); else if (d < r1) c = tone(W2, 0.42 + 0.34 * Math.sin(SA[i] * 0.05 - t * 0.9 * flow + d) * 0.5 + (d > r1 - 1.6 ? 0.3 : 0), x, y);
      else if (E[i] < g) c = tone(W2, 0.3 + 0.22 * Math.sin(x * 0.03 + y * 0.012 - t * 0.8 * flow) + open * 0.15, x, y); else { const s = seeds[own[i]], e = E[i] - g; c = Math.hypot(x - s[0], y - s[1]) < 7 ? tone(P.nucleus, 0.6 - (x - s[0] + y - s[1]) * 0.03, x, y) : e < 1.3 ? CEL[4] : tone(CEL, 0.35 + e * 0.012 - (x - s[0] + y - s[1]) * 0.006 + (noise(x * 0.2, y * 0.2) - 0.5) * 0.15, x, y); }
      b.set(x, y, c); }
    for (const w of waste) { const k = (w.s + t * 0.02 * w.v * flow) % 1, p = w.C.at(k * w.C.len), o = w.o * (r0 + r1) / 2, a = 1 - clear * (noise(w.s * 99, 1) < 0.75 ? 1 : 0); if (a <= 0) continue; dot(b, p.x + p.nx * o, p.y + p.ny * o, w.r, [240, 200, 90], a); }
    return b;
  }
  return { draw, VESSEL: [380, 150], GAP: [seeds[40][0] + 18, seeds[40][1]] };
}
