// The beating heart from the front, with its great vessels and coronary arteries, between the lungs.
import { Buf, sprite, amoeba, curve, path, capsule, smin, rng, noise, fbm, tone, bayer, clamp, lerp, smooth, surge, TAU } from './lib.mjs';
import { P } from './palette.mjs';

export const W = 440, H = 740;
const C = [225, 420];

export function makeHeart() {
  const back = new Buf(W, H), front = new Buf(W, H), b = new Buf(W, H), layer = new Buf(W, H), mask = new Uint8Array(W * H), along = new Float32Array(W * H), R = rng(21);
  // lungs: packed air sacs, dark so the heart stands out
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) back.set(x, y, tone(P.ink, 0.3 + fbm(x * 0.02, y * 0.02) * 0.4, x, y, 1));
  const lungD = (x, y) => { const m = Math.min(x, 440 - x); return m < 120 + 26 * Math.sin(y * 0.008 + 0.6) - Math.max(0, 190 - y) * 0.35; };
  const LUNG = ['#170a20', '#2a1230', '#431d42', '#623055', '#86486a'].map((h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)));
  const sacs = [0, 1, 2, 3, 4].map((i) => sprite(25, 25, amoeba(8 + i * 0.9, i + 3, 0.22), LUNG, { base: 0.5, gain: 1.5 }));
  for (let i = 0; i < 2600; i++) { const x = R() * W, y = (i / 2600) * (H + 30) - 10; if (lungD(x, y)) back.blit(sacs[i % 5], x, y); }
  for (let i = 0; i < 26; i++) { let x = i & 1 ? 150 : 290, y = 200 + R() * 330, a = i & 1 ? Math.PI : 0; for (let q = 0; q < 170; q++) { a += (R() - 0.5) * 0.4; x += Math.cos(a); y += Math.sin(a) + 0.15; const w = Math.max(0.6, 3 - q * 0.02); if (lungD(x, y)) back.rect(Math.round(x), Math.round(y), Math.ceil(w), Math.ceil(w), (i >> 1) & 1 ? P.vein[1] : P.wall[1]); } }

  // solid shapes painted back to front with one light from the top left
  const solid = (f, rp, { r = 30, base = 0.42, gain = 1, tex = null, flow = null } = {}) => {
    const z = (x, y) => { const e = clamp(f(x, y) / r); return Math.sqrt(1 - (1 - e) ** 2) * r; };
    for (let y = 0; y < H; y++) for (let x = 40; x < 410; x++) { const d = f(x, y); if (d <= 0) continue; const v = base + ((z(x + 1.5, y) - z(x - 1.5, y)) * 0.13 + (z(x, y + 1.5) - z(x, y - 1.5)) * 0.15) * gain + (z(x, y) / r) * 0.14; along[y * W + x] = flow ? flow(x, y) : 0; front.set(x, y, d < 1.7 ? rp[0] : tone(rp, v + (tex ? tex(x, y, d) : 0), x, y)); mask[y * W + x] = 1; }
  };
  const tube = (pts, r, rp, o = {}) => { const c = curve(path(pts), 400, Math.ceil(r + 6), W, H), D = new Float32Array(W * H).fill(-9), S = new Float32Array(W * H); for (const [x, y, s, d] of c.cells) S[y * W + x] = s + 1, D[y * W + x] = (o.w ? o.w(s / c.len) : r) - Math.abs(d); solid((x, y) => D[Math.round(y) * W + Math.round(x)] ?? -9, rp, { r, base: 0.46, flow: (x, y) => S[y * W + x], tex: (x, y) => (noise(x * 0.5, y * 0.5) - 0.5) * 0.14, ...o }); };
  const nz = (x, y) => (noise(x * 0.12, y * 0.12) - 0.5) * 7;
  tube([[152, 470], [150, 540], [146, 780]], 20, P.vein);
  for (const [a, c] of [[[330, 300], [392, 276]], [[332, 330], [398, 336]], [[116, 300], [54, 282]]]) tube([a, [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2 - 5], c], 13, P.wall);
  solid((x, y) => (1 - Math.hypot((x - 270) / 72, (y - 318) / 46)) * 46, P.heart, { r: 24 });
  tube([[300, 390], [318, 300], [306, 214], [262, 160], [208, 176], [186, 240], [196, 330]], 29, P.wall, { base: 0.5 });
  for (const [x, x2] of [[212, 196], [242, 240], [274, 290]]) tube([[x, 168], [(x + x2) / 2, 128], [x2, -30]], 11, P.wall, { base: 0.52 });
  tube([[140, 330], [142, 220], [150, 100], [160, -30]], 20, P.vein);
  tube([[232, 346], [250, 290], [290, 250], [352, 236]], 27, P.vein, { base: 0.5, w: (k) => 29 - k * 7 });
  solid((x, y) => (1 - Math.hypot((x - 138) / 50, (y - 378) / 74)) * 50 + nz(x, y) * 0.6, P.heart, { r: 30, base: 0.4, tex: (x, y) => (fbm(x * 0.08, y * 0.05) - 0.5) * 0.35 });
  solid((x, y) => (1 - Math.hypot((x - 316 - (y - 330) * 0.3) / 28, (y - 338) / 28)) * 28 + nz(x * 1.6, y * 1.6) * 0.7, P.heart, { r: 14 });
  const vent = (x, y) => -smin(smin(capsule(x, y, 212, 398, 286, 552, 88, 38), capsule(x, y, 262, 400, 290, 540, 78, 40), 20), capsule(x, y, 168, 440, 262, 540, 48, 40), 24);
  solid(vent, P.heart, { r: 74, base: 0.42, tex: (x, y) => { const u = x * 0.86 - y * 0.5, v = x * 0.5 + y * 0.86; return (noise(u * 0.32, v * 0.045) - 0.5) * 0.42 + (fbm(x * 0.02, y * 0.02) - 0.5) * 0.25; } });
  // yellow fat in the grooves where the arteries run
  const LAD = [[246, 352], [256, 400], [262, 450], [276, 510], [302, 572]], RCA = [[196, 352], [168, 380], [156, 430], [166, 484], [204, 536]];
  const fat = (pts, w) => { const c = curve(path(pts), 300, w + 8, W, H); for (const [x, y, s, d] of c.cells) { const e = w * (1 - 0.45 * s / c.len) + (noise(x * 0.22, y * 0.22) - 0.5) * 13 - Math.abs(d); if (e > 0 && mask[y * W + x]) front.set(x, y, e < 1.3 ? P.fat[0] : tone(P.fat, 0.55 - d * 0.02 + (noise(x * 0.28, y * 0.28) - 0.5) * 0.9, x, y)); } };
  fat(LAD, 11); fat(RCA, 13); fat([[120, 330], [170, 344], [236, 346], [310, 356]], 8);

  const cor = [[LAD, 5.2, 0.33], [RCA, 5.2], [[[252, 382], [286, 408], [312, 452], [326, 500]], 3.8], [[[260, 440], [288, 468], [306, 512]], 3, 0], [[[258, 420], [234, 448], [222, 492]], 3], [[[268, 486], [250, 512], [246, 548]], 2.6, 0], [[[157, 420], [184, 440], [206, 482]], 3], [[[160, 462], [140, 470], [130, 450]], 2.4], [[[290, 414], [318, 418], [338, 440]], 2.6], [[[206, 482], [220, 500], [226, 530]], 2.2], [[[312, 452], [334, 466], [342, 490]], 2.2]].map(([p, w, below]) => [curve(path(p), 260, Math.ceil(w + 2), W, H), w, below]);
  const veins = [[[272, 380], [282, 440], [296, 500], [318, 552]], [[178, 400], [196, 430], [232, 470], [240, 520]]].map((p) => curve(path(p), 240, 4, W, H));
  for (const c of veins) for (const [x, y, , d] of c.cells) if (Math.abs(d) < 2.6) front.set(x, y, Math.abs(d) > 1.7 ? P.vein[0] : tone(P.vein, 0.6 - d * 0.15, x, y));

  /** beat 0..1 squeezes the heart, tight 0..1 narrows the coronary arteries, pale 0..1 is muscle short of blood,
   *  clot 0..1 blocks the main artery, dead 0..1 is how far the muscle below it has died */
  function draw(t, { beat = 0, tight = 0, pale = 0, dead = 0, clot = 0, flow = 1 } = {}) {
    const air = 1 + 0.02 * Math.sin(t * 3.3); // the lungs breathe behind it
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const o = (y * W + x) * 3, i = (clamp(Math.round(370 + (y - 370) * air + 2 * Math.sin(x * 0.03 + t * 2)), 0, H - 1) * W + clamp(Math.round(x < 220 ? x * air : W - 1 - (W - 1 - x) * air), 0, W - 1)) * 3; b.d[o] = back.d[i]; b.d[o + 1] = back.d[i + 1]; b.d[o + 2] = back.d[i + 2]; }
    layer.copy(front);
    if (pale > 0) for (let y = 400; y < 610; y++) for (let x = 190; x < 380; x++) { const k = Math.exp(-(((x - 300) / 42) ** 2) - ((y - 510) / 56) ** 2) * pale; if (k > 0.05 && mask[y * W + x]) layer.mix(x, y, [120, 92, 140], Math.round(k * 5) / 5 * 0.75); }
    if (dead > 0) for (let y = 380; y < 620; y++) for (let x = 170; x < 390; x++) { // damage spreads out from below the block
      if (!mask[y * W + x]) continue; const r = Math.hypot((x - 292) / 82, (y - 516) / 96) + (noise(x * 0.07, y * 0.07) - 0.5) * 0.5, k = dead * 1.25 - r; if (k <= 0) continue;
      const e = Math.min(1, k * 5); layer.mix(x, y, k < 0.07 ? [250, 190, 90] : tone([[26, 10, 30], [52, 24, 52], [84, 46, 78], [118, 78, 104]], 0.3 + noise(x * 0.25, y * 0.09) * 0.6, x, y), e * 0.86);
    }
    for (const [c, w0, below] of cor) { for (const [x, y, s, d] of c.cells) { const w = w0 * (1 - 0.5 * tight) * (1 + 0.38 * flow * surge(s, t, 110)), dry = clot > 0 && below !== undefined && s / c.len > below ? clot : 0, q = Math.abs(d); if (q > w + 1) continue; const fl = Math.pow(0.5 + 0.5 * Math.sin(s * 0.13 - t * 10), 6) * (1 - tight * 0.6); layer.set(x, y, q > w ? P.wall[0] : dry > bayer(x, y) ? tone([[40, 26, 50], [76, 56, 84], [116, 92, 120]], 0.6 - d * 0.1, x, y) : tone(P.wall, 0.62 - d * 0.1 + fl * 0.35 + (tight > 0.3 && Math.floor(s) % 7 < 1 ? -0.25 : 0), x, y)); } }
    if (clot > 0) for (let q = -7; q <= 7; q++) for (let p = -7; p <= 7; p++) if (Math.hypot(p, q) < 6.5 * clot) layer.set(259 + p, 424 + q, Math.hypot(p, q) > 6.5 * clot - 1.3 ? [20, 4, 14] : P.rbc[p + q < -3 ? 2 : 1]);
    for (let i = 0; i < along.length; i++) if (along[i] > 0) { const g = Math.round(surge(along[i], t - 0.09, 190) * 5) / 5 * flow; if (g > 0) { layer.d[i * 3] += 46 * g; layer.d[i * 3 + 1] += 40 * g; layer.d[i * 3 + 2] += 36 * g; } } // each beat sends a wave up the great vessels
    const s = 1 + 0.115 * beat, sv = 1 + 0.07 * beat, out = Math.exp(-(((beat - 0.35) / 0.3) ** 2)) * flow;
    for (let y = 0; y < H; y++) { const grip = smooth(250, 420, y); for (let x = 20; x < 430; x++) { const X = Math.round(C[0] + (x - C[0]) * lerp(1 - 0.045 * out, s, grip) + beat * 6 * grip * Math.sin((y - 420) * 0.02)), Y = Math.round(C[1] - 60 + (y - C[1] + 60) * lerp(1, sv, grip)); if (X < 0 || Y < 0 || X >= W || Y >= H || !mask[Y * W + X]) continue; const i = (Y * W + X) * 3; b.set(x, y, [layer.d[i] + beat * 16, layer.d[i + 1] + beat * 6, layer.d[i + 2] + beat * 4]); } }
    return b;
  }
  return { draw };
}
