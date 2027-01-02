// The knee short's own pictures: a bright flat full of moving boxes, the skin over a bumped knee with its two kinds of nerve, and the gate in the spinal cord where they meet.
import { Buf, sprite, ball, amoeba, ramp, tone, noise, fbm, clamp, lerp, smooth, curve, path, TAU } from './lib.mjs';
import { canvas, floor, W as RW, H as RH, FLOOR } from './sets.mjs';
import { figure, headPoint, POSE } from './cast.mjs';

const room = new Buf(RW, RH), still = {};
const base = () => (still.a ??= canvas('day', [150, 60], ({ put, box, disc }) => {
  for (let y = 0; y < FLOOR; y++) for (let x = 0; x < RW; x++) put(x, y, y > 236 ? [0.94, 0.92, 0.88] : [0.98, 0.78, 0.5], (noise(x * 0.2, y * 0.2) - 0.5) * 0.06 + (y === 236 ? -0.3 : 0) + (y > 236 && x % 46 < 2 ? -0.12 : 0)); floor(put, [0.78, 0.58, 0.4]);
  box(84, 44, 150, 158, [0.96, 0.96, 0.98]); box(92, 52, 134, 142, [0.62, 0.84, 0.98], { f: (i, j) => (j > 104 + 9 * Math.sin(i * 0.06) ? [0.46, 0.74, 0.44] : noise(i * 0.04, j * 0.09) > 0.62 ? [0.98, 0.99, 1] : [0.6, 0.83, 0.98]) }); box(156, 52, 5, 142, [0.96, 0.96, 0.98]); box(92, 120, 134, 5, [0.96, 0.96, 0.98]);
  const carton = (x, y, w, h, s = 0) => { box(x, y, w, h, [0.76, 0.55, 0.34], { f: (i, j) => (Math.abs(i - w / 2) < 5 ? [0.9, 0.78, 0.56] : j < 3 ? [0.88, 0.68, 0.44] : [0.76, 0.55 + 0.02 * ((i >> 3) & 1), 0.34]) }); if (s) { box(x + 9, y + h * 0.5, 20, 3, [0.4, 0.24, 0.16]); box(x + 9, y + h * 0.5 + 6, 13, 3, [0.4, 0.24, 0.16]); } };
  carton(604, 206, 104, 100, 1); carton(618, 132, 78, 74); carton(262, 236, 78, 70, 1); carton(20, 244, 70, 62); disc(560, 262, 15, 15, [0.3, 0.6, 0.7]); box(556, 274, 9, 32, [0.5, 0.36, 0.26]); for (let i = 0; i < 9; i++) for (let k = 0; k < 64; k++) { const a = -Math.PI / 2 + (i - 4) * 0.3, w = 5 * Math.sin(k / 64 * Math.PI) + 1; for (let q = -w; q <= w; q++) put(560 + Math.cos(a) * k + q * Math.sin(a), 250 + Math.sin(a) * k + 0.004 * k * k * Math.abs(i - 4), [0.26, 0.62, 0.36], q > 0 ? -0.2 : 0.2); }
  box(424, 70, 84, 64, [0.3, 0.5, 0.76], { f: (i, j) => (Math.hypot(i - 56, j - 24) < 13 ? [1, 0.86, 0.5] : j > 40 + 6 * Math.sin(i * 0.1) ? [0.2, 0.36, 0.56] : [0.94, 0.56, 0.5]) });
}, { reach: 520, amb: 0.62 }));
/** x where she stands; walk: phase of the step, amt 0..1; hit 0..1 flash at the knee; hold 0..1 knee up in both hands; rub: seconds of rubbing (-1 none); face */
export function flat(look, t, { x = 330, walk = 0, amt = 0, hit = 0, hold = 0, rub = -1, face = 'rest', hurt = 0 } = {}) {
  const b = room; b.copy(base()); for (let y = 210; y < 400; y++) for (let X = 0; X < RW; X++) { const u = X - (y - 200) * 0.75 - 90; if (u > 0 && u < 140 && Math.abs(u - 68) > 4) b.add(X, y, [70, 54, 20], 0.5 * smooth(400, 240, y)); }
  const table = () => { b.rect(486, 284, 176, 3, [236, 184, 128]); b.rect(486, 287, 176, 7, [196, 132, 82]); b.rect(486, 294, 176, 2, [120, 70, 48]); for (const X of [492, 646]) b.rect(X, 296, 10, 68, [150, 94, 62]); b.rect(560, 262, 20, 22, [84, 170, 190]); b.rect(560, 262, 20, 3, [150, 220, 230]); b.rect(580, 267, 5, 10, [84, 170, 190]); b.rect(600, 276, 40, 8, [230, 110, 90]); };
  const r = rub >= 0 ? Math.sin(rub * TAU / 0.46875) : 0, w = POSE.walk(walk, amt), st = POSE.stand(t), mix = (a, c, k) => a.map((v, i) => lerp(v, c[i], k)), P = { ...st, lean: lerp(w.lean, 0.2 + 0.03 * hurt * Math.sin(t * 9), hold), thigh: mix(w.thigh, [1.34, -0.1], hold), shin: mix(w.shin, [-0.62, -0.16], hold), arm: w.arm, fore: w.fore, bob: w.bob + 0.016 * hurt * Math.abs(Math.sin(t * 7)) };
  const knee = [x + 72, 236], hands = hold > 0.02 ? [mix([x + 34, 236], [knee[0] - 15 + 9 * r, knee[1] - 3 + 3 * r], hold), mix([x + 20, 240], [knee[0] - 26, knee[1] + 4], hold)] : null;
  const f = figure(b, look, 'day', t, { x, y: 356, H: 258, flip: true, face, rot: 0.24 * hold - 0.06 * hurt, hands, pose: P }); table();
  const K = hold > 0.5 ? knee : [f.hip[0] + 34, f.hip[1] + 62]; if (hit > 0) { b.glow(486, 290, 60 * hit | 0, [255, 90, 60], 0.9 * hit, 4); for (let i = 0; i < 10; i++) { const a = i / 10 * TAU + 0.2, q = 1 - hit; for (let k = 12 + 40 * q; k < 24 + 52 * q; k++) b.rect(Math.round(486 + Math.cos(a) * k), Math.round(290 + Math.sin(a) * k), 2, 2, i & 1 ? [255, 240, 150] : [255, 110, 70], hit); } }
  if (hurt > 0 && hit <= 0) b.glow(K[0] + 4, K[1], 30, [255, 70, 50], 0.5 * hurt * (0.6 + 0.4 * Math.sin(t * 13)), 4);
  if (rub >= 0) for (let i = 0; i < 6; i++) { const q = (t * 1.3 + i / 6) % 1; b.rect(Math.round(K[0] + 16 + 16 * q), Math.round(K[1] - 18 + i * 6), 5, 2, [255, 220, 120], Math.sin(q * Math.PI)); }
  return [b, { head: f.head, brain: [f.head[0], f.head[1] - 14], knee: K, chest: [f.head[0], f.head[1] + 84], belly: K, hand: f.hand }];
}

// ---- inside ----
export const W = 440, H = 740; const PAIN = ramp('#4a0610', '#a01a24', '#ff4a38', '#ff9a70', '#ffe2c0'), FEEL = ramp('#4a2a06', '#a86a14', '#ffc030', '#ffe488', '#fffbe4'), KEEP = ramp('#06343a', '#128078', '#36dcb8', '#9cfae0', '#f0fffa'), MY = ramp('#3a3050', '#6e6694', '#b0a8d0', '#dcd8f0', '#ffffff');
const spark = (b, x, y, c, r = 22) => { b.glow(x, y, r, c[2], 0.85, 4); for (let j = -3; j <= 3; j++) for (let i = -3; i <= 3; i++) if (i * i + j * j < 11) b.set(x + i, y + j, c[i * i + j * j < 4 ? 4 : 3]); };
const cable = (b, c, w, rp, { bead = 0 } = {}) => { for (const [x, y, s, d] of c.cells) { const k = bead ? w * (1 - 0.42 * smooth(0.86, 1, Math.abs(((s / bead) % 1) * 2 - 1))) : w, e = k - Math.abs(d); if (e <= 0) continue; b.set(x, y, e < 1.3 ? rp[0] : tone(rp, 0.72 - 0.32 * (d / k) + 0.14 * noise(s * 0.2, d), x, y)); } };
const CU = (p, m = 16) => curve(path(p), 500, m, W, H);

/** Skin over the knee, cut open: thin bare pain endings and a thick touch nerve with its onion-shaped ending. */
export function makeSkin() {
  const back = new Buf(W, H), b = new Buf(W, H), red = [[[60, 300], [110, 360], [150, 440], [170, 540], [176, 760]], [[150, 268], [146, 340], [158, 430], [172, 520], [176, 760]], [[238, 300], [206, 372], [182, 460], [176, 560], [176, 760]]].map((p) => CU(p, 9)), gold = CU([[316, 392], [314, 460], [300, 540], [288, 620], [284, 760]], 18);
  const SK = ramp('#5c2a2a', '#9c5648', '#d08a68', '#f0b890', '#ffe0c0'), DE = ramp('#3a1020', '#702838', '#a84c50', '#d47c70', '#f4b09c'), FA = ramp('#6a4010', '#b47c24', '#e8b848', '#ffdc88', '#fff4cc'), edge = (x) => 212 + 7 * Math.sin(x * 0.03);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const e = edge(x), j = 286 + 15 * Math.sin(x * 0.085) + 5 * Math.sin(x * 0.03); let c; if (y < e) c = tone([[20, 26, 52], [36, 46, 84], [60, 74, 120], [90, 108, 160]], 0.25 + 0.3 * fbm(x * 0.02, y * 0.02), x, y); else if (y < j) { const r = Math.floor((y - e) / 13), u = (x + (r & 1) * 11) % 22; c = tone(SK, 0.78 - 0.005 * (y - e) * 3 + (u < 1.5 || (y - e) % 13 < 1.4 ? -0.34 : 0) + (r > 1 && Math.hypot(u - 11, ((y - e) % 13) - 6.5) < 3 ? -0.3 : 0) + (y - e < 4 ? 0.2 : 0), x, y); } else if (y < 560 + 14 * Math.sin(x * 0.04)) c = tone(DE, 0.4 + 0.35 * fbm(x * 0.03, y * 0.05) + (Math.abs(Math.sin(x * 0.05 + 5 * noise(x * 0.012, y * 0.02) + y * 0.06)) < 0.14 ? 0.2 : 0), x, y); else { const u = (x + (Math.floor(y / 44) & 1) * 27) % 54 - 27, v = (y % 44) - 22, q = Math.hypot(u / 27, v / 22); c = tone(FA, q > 0.95 ? 0.15 : 0.8 - q * 0.35 - (u + v) * 0.006, x, y); } back.set(x, y, c); }
  cable(back, gold, 15, MY, { bead: 92 }); for (const c of red) cable(back, c, 4.4, PAIN);
  const ONION = sprite(75, 107, oval2(33, 48), MY, { base: 0.55, gain: 1, cf: (x, y, v) => (Math.hypot(x / 33, y / 48) < 0.24 ? tone(FEEL, v + 0.2, x + 50 | 0, y + 50 | 0) : (Math.hypot(x / 33, y / 48) * 7) % 1 < 0.2 ? tone(MY, v - 0.36, x + 50 | 0, y + 50 | 0) : null) });
  /** pain, touch 0..1: how busy each nerve is; press -1..1 where the hand is as it rubs (null none) */
  function draw(t, { pain = 0, touch = 0, press = null, beat = 0 } = {}) {
    const dip = (x) => (press === null ? 0 : 26 * Math.exp(-(((x - 220 - press * 90) / 74) ** 2))); for (let x = 0; x < W; x++) { const d = dip(x); for (let y = 0; y < H; y++) { const s = y - d * smooth(560, 200, y) * (y > 150 ? 1 : smooth(60, 150, y)), i = (y * W + x) * 3, j = (clamp(Math.round(s), 0, H - 1) * W + x) * 3; b.d[i] = back.d[j]; b.d[i + 1] = back.d[j + 1]; b.d[i + 2] = back.d[j + 2]; } }
    b.blit(ONION, 316, 348 + 0.6 * dip(316), { to: [255, 236, 150], lit: 0.5 * touch * (0.5 + 0.5 * beat) }); b.glow(316, 348, 70, FEEL[2], 0.5 * touch * (0.4 + 0.6 * beat), 5);
    if (press !== null) { const X = 220 + press * 90; for (let j = -150; j < 60; j++) for (let i = -96; i < 96; i++) { let q = -99; for (let f = 0; f < 4; f++) q = Math.max(q, 21 - Math.hypot(i - (f - 1.5) * 43, Math.max(0, -j - 0) * 0 + Math.max(0, j - 18))); if (j < -60) q = Math.max(q, 88 - Math.abs(i)); const y = edge(X) + 2 + j; if (q > 0 && y < edge(X + i) + dip(X + i) - 1) b.set(X + i, y, q < 1.6 ? [60, 24, 24] : tone([[150, 84, 66], [206, 134, 104], [240, 180, 146], [255, 216, 186]], 0.35 + 0.02 * q - i * 0.001 - j * 0.0012, Math.round(X + i), Math.round(y))); } }
    if (pain > 0) { b.glow(150, 292, 110, [255, 60, 40], 0.6 * pain * (0.6 + 0.4 * beat), 6); for (const [n, c] of red.entries()) for (let i = 0; i < 3; i++) { const k = (t * 0.55 + i / 3 + n * 0.21) % 1; if (i / 3 > pain) continue; const p = c.at(k * c.len); spark(b, p.x, p.y, PAIN, 24); } }
    if (touch > 0) for (let i = 0; i < 4; i++) { const k = (t * 1.5 + i / 4) % 1, p = gold.at(k * gold.len); spark(b, p.x, p.y, FEEL, 34); }
    return b;
  }
  return { draw, RED: [158, 430], GOLD: [306, 520], ONION: [316, 348] };
}
function oval2(a, c) { return (x, y) => { const q = 1 - Math.hypot(x / a, y / c); return q > 0 ? Math.sqrt(q * (2 - q)) : 0; }; }

/** The back horn of the spinal cord. Thin pain nerve (left) and thick touch nerve (right) come in from below; a relay cell sends what it hears up to the brain; the gatekeeper between them can shut the door on the pain nerve. */
export function makeGate() {
  const back = new Buf(W, H), b = new Buf(W, H), red = CU([[96, 770], [100, 640], [128, 540], [178, 470], [204, 424]], 9), gold = CU([[340, 770], [338, 650], [332, 560], [318, 486], [300, 420], [286, 300], [300, 180], [320, -30]], 18), twig = CU([[322, 520], [308, 514], [296, 510], [284, 508]], 8), up = CU([[220, 318], [212, 250], [196, 170], [170, 80], [150, -30]], 12), arm = CU([[250, 496], [236, 478], [222, 458], [212, 440]], 8), D = [214, 420];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const g = Math.hypot((x - 220) / 226, (y - 420) / 330) + 0.06 * Math.sin(x * 0.03 + y * 0.02); back.set(x, y, g < 1 ? tone([[30, 16, 54], [52, 30, 84], [80, 50, 116], [112, 78, 148]], 0.3 + 0.45 * fbm(x * 0.025, y * 0.025), x, y) : tone([[24, 26, 60], [44, 48, 96], [74, 80, 138], [120, 126, 186]], 0.35 + 0.25 * Math.sin(x * 0.5 + 2 * noise(x * 0.05, y * 0.01)) + 0.2 * noise(x * 0.1, y * 0.02), x, y)); }
  const R = (i, k) => noise(i * 3.3, k * 7.1); for (let i = 0; i < 46; i++) { const x0 = R(i, 1) * W, y0 = 120 + R(i, 2) * 560; if (Math.hypot(x0 - 220, y0 - 420) < 110) continue; for (let a = 0; a < 5; a++) { let x = x0, y = y0, h = a * 1.26 + R(i, 3) * 6; for (let k = 0; k < 34; k++) { h += (R(k, i + a) - 0.5) * 0.5; x += Math.cos(h); y += Math.sin(h); back.mix(x, y, [150, 110, 196], 0.5 * (1 - k / 34)); } } back.blit(sprite(17, 17, ball(6), ramp('#2a1450', '#4c2f80', '#7654b0', '#a888dc', '#e0ccff')), x0, y0, { a: 0.7 }); }
  cable(back, gold, 15, MY, { bead: 120 }); cable(back, twig, 6, FEEL); cable(back, up, 9, ramp('#1a1450', '#3c3498', '#6c68dc', '#aaa8ff', '#eceaff')); cable(back, red, 6, PAIN);
  const star = (r, rp, n, seed) => sprite(2 * r + 41, 2 * r + 41, (x, y) => { const a = Math.atan2(y, x), q = 1 - Math.hypot(x, y) / (r * (1 + 0.3 * Math.max(0, Math.cos(a * n + seed)) ** 3)); return q > 0 ? Math.sqrt(q * (2 - q)) : 0; }, rp, { base: 0.5, gain: 1.9, cf: (x, y, v) => (Math.hypot(x, y) < r * 0.34 ? tone(ramp('#1a1030', '#3a2860', '#6a50a0', '#a890d8', '#ffffff'), v, x + 90 | 0, y + 90 | 0) : null) });
  const RELAY = star(52, ramp('#1a1450', '#3c3498', '#6c68dc', '#aaa8ff', '#eceaff'), 5, 1), GUARD = star(27, KEEP, 6, 0), HOT = star(52, PAIN, 5, 1);
  /** pain, touch 0..1: traffic on each nerve; shut 0..1: the gate */
  function draw(t, { pain = 1, touch = 0, shut = 0, beat = 0 } = {}) {
    b.copy(back); const open = 1 - shut, hot = pain * open; b.blit(RELAY, 222, 352); if (hot > 0.05) b.blit(HOT, 222, 352, { a: hot * (0.45 + 0.35 * beat) }); b.glow(222, 352, 110, PAIN[2], 0.6 * hot * (0.5 + 0.5 * beat), 5);
    b.glow(262, 506, 76, KEEP[2], 0.25 + 0.7 * touch * (0.6 + 0.4 * beat), 5); cable(b, arm, 5, KEEP); b.blit(GUARD, 262, 506, { to: [255, 255, 255], lit: 0.25 * touch * beat });
    for (let i = 0; i < 4; i++) { const k = (t * 0.5 + i / 4) % 1, p = red.at(k * red.len); if (i / 4 < pain) spark(b, p.x, p.y, PAIN, 26); if (hot > 0.2) { const q = up.at(k * up.len); spark(b, q.x, q.y, PAIN, 28); } }
    for (let i = 0; i < 14 * hot; i++) { const k = (t * 1.6 + i / 14) % 1, x = D[0] - 8 + 24 * noise(i, 3) + 3 * Math.sin(i + t * 4), y = D[1] + 2 - 26 * k; b.glow(x, y, 7, PAIN[2], 0.6, 2); b.rect(Math.round(x) - 1, Math.round(y) - 1, 3, 3, PAIN[3]); }
    if (touch > 0) for (let i = 0; i < 5; i++) { const k = (t * 0.95 + i / 5) % 1, p = gold.at(k * gold.len); spark(b, p.x, p.y, FEEL, 36); if (i < 3) { const q = twig.at(((t * 2 + i / 3) % 1) * twig.len); spark(b, q.x, q.y, FEEL, 18); const a = arm.at(((t * 1.8 + i / 3) % 1) * arm.len); spark(b, a.x, a.y, KEEP, 18); } }
    // the door: two leaves that swing across the mouth of the pain nerve
    const a = lerp(1.25, 0.02, smooth(0, 1, shut)) + 0.03 * Math.sin(t * 14) * shut * (1 - shut) * 8; for (const s of [-1, 1]) { const hx = D[0] + s * 42, hy = D[1] + 4; for (let k = 0; k <= 42; k++) for (let w = -4; w <= 4; w++) { const x = hx - s * (Math.cos(a) * k) + Math.sin(a) * w * s, y = hy + Math.sin(a) * k * 0.9 + Math.cos(a) * w; b.set(x, y, Math.abs(w) === 4 || k > 40 ? KEEP[0] : tone(KEEP, 0.62 - w * 0.08 + (k % 9 < 2 ? -0.25 : 0), Math.round(x), Math.round(y))); } b.glow(hx, hy, 15, KEEP[2], 0.6, 3); for (let j = -6; j <= 6; j++) for (let i = -6; i <= 6; i++) if (i * i + j * j < 34) b.set(hx + i, hy + j, i * i + j * j > 22 ? KEEP[0] : KEEP[3]); }
    if (shut > 0.7) { b.glow(D[0], D[1] + 4, 66, KEEP[2], 0.6 * shut * (0.6 + 0.4 * beat), 5); for (let i = 0; i < 7; i++) { const k = (t * 1.1 + i / 7) % 1; b.rect(Math.round(D[0] - 20 + i * 6 + (i - 3) * 9 * k), Math.round(D[1] + 16 + 30 * k), 3, 3, PAIN[3], 1 - k); } }
    return b;
  }
  return { draw, DOOR: D, GUARD: [262, 506], RELAY: [222, 352], RED: [104, 620], GOLD: [338, 640] };
}
