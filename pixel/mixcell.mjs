// Two close views for the mixing short. The liver enzyme that joins two substances into a third, and the sodium gates of a heart cell with the heartbeat trace beneath them.
import { Buf, sprite, ball, ramp, tone, noise, fbm, clamp, lerp, smooth, TAU } from './lib.mjs';
import { P } from './palette.mjs';

export const W = 440, H = 740, ALC = ramp('#0c3a48', '#1f8f9c', '#56e0d4', '#b8fff2', '#ffffff'), COKE = ramp('#3a4468', '#8c9cc8', '#dce6ff', '#ffffff', '#ffffff'), MIX = ramp('#3a0a5a', '#8424c0', '#c86cff', '#eab8ff', '#fff4ff');
const two = (rp, s = 1) => sprite(Math.ceil(30 * s) | 1, Math.ceil(26 * s) | 1, (x, y) => Math.max(ball(7.5 * s)(x + 4 * s, y), ball(6 * s)(x - 6 * s, y - 3 * s), 0.8 * ball(3.6 * s)(x - 5 * s, y + 6 * s)), rp, { base: 0.62, gain: 0.9 });
export const sprites = { alc: sprite(19, 19, ball(6.5), ALC, { base: 0.6, gain: 0.9 }), coke: two(COKE), mix: two(MIX, 1.25), bit: sprite(13, 13, ball(4), ramp('#2a2c40', '#585c7c', '#8c90ac', '#bcc0d4', '#e4e6f0'), { base: 0.5 }), small: two(MIX, 0.62) };
const ER = ramp('#2c0c1c', '#5c2030', '#8f3c40', '#c46c58', '#eeb088'), ENZ = ramp('#0e2c1c', '#1c6038', '#3ca458', '#8ce07c', '#dcffc0'), CYC = 1.875;

export function makeEnzyme() {
  const back = new Buf(W, H), b = new Buf(W, H), C = [220, 430];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const w = y * 0.085 + 2.2 * noise(x * 0.008, y * 0.006) + 0.9 * Math.sin(x * 0.013 + y * 0.004), v = Math.abs((w % 1) - 0.5) * 2, mid = smooth(250, 120, Math.hypot(x - C[0], (y - C[1]) * 0.9)); let c = tone([[30, 8, 24], [56, 18, 36], [84, 32, 48], [110, 48, 58], [140, 70, 70]], 0.3 + 0.35 * fbm(x * 0.02, y * 0.02), x, y); if (v > 0.55 && mid < 0.5) { c = tone(ER, 0.3 + 0.9 * (v - 0.55), x, y); if (v < 0.63 && noise(x * 0.5, y * 0.5) > 0.6) c = ER[4]; } back.set(x, y, c.map((q, i) => q * (1 + 0.15 * mid) + [6, 2, 14][i] * mid)); }
  // the enzyme: a folded green body with a pocket open at the top
  const enz = sprite(261, 231, (x, y) => { const r = Math.atan2(y, x), R = 1 + 0.07 * Math.sin(r * 5 + 1) + 0.05 * Math.sin(r * 8), d = 1 - Math.hypot(x / 118, (y - 4) / 100) / R, pocket = Math.hypot(x / 52, (y + 74) / 62) - 1; const q = Math.min(d, pocket * 0.55); return q > 0 ? 10 * Math.sqrt(Math.min(1, q * 1.7)) + 5 * noise(x * 0.05 + 9, y * 0.05) + 1.2 * noise(x * 0.16, y * 0.16) : 0; }, ENZ, { base: 0.5, gain: 0.42, rim: false, cf: (x, y, v) => { const q = Math.sin(x * 0.11 + 3 * noise(x * 0.02, y * 0.03)) * Math.cos(y * 0.1); return Math.abs(q) < 0.1 ? tone(ENZ, v - 0.2, x + 200 | 0, y + 200 | 0) : null; } });
  /** u: seconds; alc 0|1: alcohol is there too; from alc the enzyme joins instead of cuts. out: many of the third substance drift off 0..1 */
  function draw(t, { u = t, alc = 0, out = 0, beat = 0 } = {}) {
    b.copy(back); for (let i = 0; i < 34; i++) { const x = (noise(i, 1) * 560 + t * 26 * (0.5 + noise(i, 2))) % 500 - 30, y = 130 + noise(i, 3) * 560; if (Math.hypot(x - C[0], y - C[1]) < 130) continue; b.blit(i % 2 ? sprites.coke : alc ? sprites.alc : sprites.bit, x, y + 6 * Math.sin(t * 2 + i), { a: 0.85 }); }
    for (let i = 0; i < 46 * out; i++) { const k = (t * 0.3 + noise(i, 6)) % 1, a = noise(i, 7) * TAU, r = 90 + 330 * k; b.glow(C[0] + Math.cos(a) * r, C[1] + 30 + Math.sin(a) * r, 14, MIX[2], 0.45 * (1 - k), 3); b.blit(sprites.mix, C[0] + Math.cos(a) * r, C[1] + 30 + Math.sin(a) * r, { a: smooth(0, 0.2, k) * (1 - 0.5 * k) }); }
    const q = (((u % CYC) + CYC) % CYC) / CYC, S = [C[0], C[1] - 62], bite = smooth(0.34, 0.46, q) * (1 - smooth(0.6, 0.72, q)); b.glow(...C, 190, alc ? [200, 110, 255] : [110, 240, 130], 0.2 + 0.3 * bite + 0.08 * beat, 6);
    b.blit(enz, C[0], C[1] + 4 * bite, { to: [255, 255, 220], lit: 0.25 * bite });
    if (q < 0.47) { const k = smooth(0, 0.34, q); b.glow(lerp(60, S[0] - (alc ? 13 : 0), k), lerp(190, S[1], k), 26, COKE[2], 0.4, 3); b.blit(two1('coke'), lerp(60, S[0] - (alc ? 13 : 0), k), lerp(190, S[1], k)); if (alc) { b.glow(lerp(390, S[0] + 17, k), lerp(200, S[1] - 2, k), 24, ALC[2], 0.5, 3); b.blit(two1('alc'), lerp(390, S[0] + 17, k), lerp(200, S[1] - 2, k)); } }
    else { const k = smooth(0.56, 1, q); if (alc) { b.glow(S[0] + 90 * k, S[1] - 200 * k, 46, MIX[2], 0.75, 4); b.blit(two1('mix'), S[0] + 90 * k, S[1] - 200 * k); } else for (const s of [-1, 1]) b.blit(two1('bit'), S[0] + s * (12 + 130 * k), S[1] - 150 * k); }
    if (q > 0.42 && q < 0.6) { const f = 1 - Math.abs(q - 0.5) / 0.1; b.glow(...S, 70, [255, 255, 220], Math.max(0, f), 5); for (let i = 0; i < 8; i++) { const a = i / 8 * TAU, r0 = 22 + 200 * (q - 0.42); b.line(S[0] + Math.cos(a) * r0, S[1] + Math.sin(a) * r0, S[0] + Math.cos(a) * (r0 + 14), S[1] + Math.sin(a) * (r0 + 14), [255, 255, 230], Math.max(0, f)); } }
    return b;
  }
  const big = {}, two1 = (k) => (big[k] ??= k === 'alc' ? sprite(33, 33, ball(12), ALC, { base: 0.6, gain: 0.5 }) : k === 'bit' ? sprite(23, 23, ball(8), ramp('#2a2c40', '#585c7c', '#8c90ac', '#bcc0d4', '#e4e6f0'), { base: 0.5, gain: 0.7 }) : two(k === 'mix' ? MIX : COKE, k === 'mix' ? 2.1 : 1.7));
  return { draw, POCKET: [C[0], C[1] - 62], BODY: [C[0] - 40, C[1] + 50], OUT: [C[0] + 60, C[1] - 170] };
}

const GATE = ramp('#101a4a', '#2846a0', '#4c80e0', '#94c0ff', '#e0f0ff'), LIP = ramp('#5a1c10', '#a04420', '#e08838', '#ffc878', '#fff0c8'), ION = sprite(13, 13, ball(4.6), ramp('#5a3a08', '#c08414', '#ffc82e', '#fff08c', '#ffffff'), { base: 0.6 });
export function makeGates() {
  const b = new Buf(W, H), back = new Buf(W, H), XS = [64, 168, 272, 376], Y = 366;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const up = y < Y, n = fbm(x * 0.02, y * 0.02), z = !up && y < 540 ? Math.abs(((x + 6 * Math.sin(y * 0.05)) % 46) / 46 - 0.5) * 2 : 0; back.set(x, y, up ? tone([[10, 14, 44], [18, 30, 76], [30, 52, 110], [50, 84, 150]], 0.2 + 0.5 * n, x, y) : tone([[40, 8, 20], [84, 18, 34], [134, 36, 48], [180, 64, 66], [226, 110, 96]], 0.32 + 0.3 * n + (z > 0.9 ? 0.35 : 0) + 0.1 * Math.sin(y * 0.16) - smooth(520, 660, y) * 0.3, x, y)); }
  /** plug 0..1: how many gates are blocked; chaos 0..1: the trace loses its shape; ph: heartbeats so far */
  function draw(t, { plug = 0, chaos = 0, ph = t / 0.9375, beat = 0 } = {}) {
    b.copy(back); const f = ((ph % 1) + 1) % 1, open = chaos > 0.5 ? noise(t * 9, 2) : smooth(0, 0.06, f) * (1 - smooth(0.3, 0.45, f));
    for (let x = -4; x < W; x += 9) { if (XS.some((g) => Math.abs(x - g) < 33)) continue; const w = 2.4 * Math.sin(x * 0.05 + t * 2); for (const s of [-1, 1]) { const y = Y + w + s * 21; for (let k = 4; k < 19; k++) b.set(x + Math.round(1.4 * Math.sin(k * 0.8 + x + t * 3)) + (k & 1 ? 2 : -2), y - s * k, LIP[1]); for (let j = -5; j <= 5; j++) for (let i = -4; i <= 4; i++) if (i * i + j * j * 0.8 < 18) b.set(x + i, y + j, tone(LIP, 0.75 - (i + j) * 0.06, x + i, Math.round(y) + j)); } }
    XS.forEach((gx, n) => { const shut = clamp(plug * 4 - n), g = 11 * open * (1 - 0.85 * smooth(0.4, 0.9, shut)) + 2; for (const s of [-1, 1]) for (let j = -46; j <= 46; j++) { const rr = 15 * Math.sqrt(Math.max(0, 1 - (j / 47) ** 4)), inn = g + (Math.abs(j) > 30 ? (Math.abs(j) - 30) * 0.5 : 0); for (let i = 0; i <= rr + 5; i++) { const X = gx + s * (inn + i), e = Math.min(i, rr + 5 - i); b.set(X, Y + j, e < 1.4 || Math.abs(j) > 44 ? GATE[0] : tone(GATE, 0.5 - s * 0.16 * (i / 20) - j * 0.006 + (s < 0 ? 0.14 : 0) + 0.3 * open * (1 - shut) + (Math.floor((j + 50) / 15) & 1 ? 0.07 : 0), X | 0, Y + j)); } }
      b.glow(gx, Y, 54, [110, 170, 255], 0.5 * open * (1 - shut), 4);
      if (shut > 0) { const y = lerp(150, Y - 22, smooth(0, 0.8, shut)); b.glow(gx, y, 42, MIX[2], 0.7 * shut, 4); b.blit(PLUG, gx, y); } });
    for (let i = 0; i < 64; i++) { const n = i % 4, shut = clamp(plug * 4 - n) > 0.6, k = (noise(i, 2) + t * (shut ? 0.16 : 0.9)) % 1, x = XS[n] + (noise(i, 5) - 0.5) * lerp(90, 8, Math.min(1, smooth(0, 0.42, k) * 1)) + (k > 0.6 && !shut ? (noise(i, 8) - 0.5) * 150 * smooth(0.6, 1, k) : 0), y = shut ? 170 + 120 * noise(i, 4) + 10 * Math.sin(t * 3 + i) : k < 0.45 ? lerp(170, Y - 50, smooth(0, 0.45, k)) : lerp(Y - 50, 515, (k - 0.45) / 0.55); if (!shut && open < 0.25 && k > 0.45 && k < 0.66) continue; b.glow(x, y, 9, [255, 200, 60], 0.4, 2); b.blit(ION, x, y); }
    // the heartbeat trace on a dark strip: taller and narrower when the gates work, wide and late when they do not, then no shape at all
    for (let y = 560; y < 690; y++) for (let x = 0; x < W; x++) b.mix(x, y, (x % 22 === 0 || (y - 560) % 22 === 0) ? [34, 60, 62] : [6, 14, 20], 0.94); let py = null; const wd = 1 + 2.2 * plug;
    for (let x = 0; x < W; x++) { const a = ph - (W - x) / 200, r = ((a % 1) + 1) % 1, old = chaos > 0 && a > ph - chaos * 2.2, v = old ? 30 * Math.sin(a * 31 + 3 * noise(a * 7, 1)) * (0.45 + noise(a * 5, 4)) + 14 * Math.sin(a * 53) : 48 * Math.exp(-(((r - 0.2) / (0.022 * wd)) ** 2)) - 14 * Math.exp(-(((r - 0.2 - 0.045 * wd) / (0.02 * wd)) ** 2)) + 12 * Math.exp(-(((r - 0.55 - 0.06 * plug) / 0.06) ** 2)) + 6 * Math.exp(-(((r - 0.06) / 0.03) ** 2)), y = Math.round(640 - v); const c = old ? [255, 90, 80] : plug > 0.5 ? [255, 200, 90] : [110, 255, 170]; for (let q = Math.min(y, py ?? y); q <= Math.max(y, py ?? y); q++) b.rect(x, q, 2, 3, c); py = y; } b.glow(W - 6, py, 20, chaos > 0 ? [255, 80, 70] : [110, 255, 170], 0.7, 4);
    return b;
  }
  const PLUG = two(MIX, 1.9);
  return { draw, GATES: XS.map((x) => [x, Y]), TRACE: [300, 600] };
}
