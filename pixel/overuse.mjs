// What too much does, for the endings of the drug shorts: a liver that scars, and a brain in which every cell fires at once.
import { Buf, rng, noise, tone, clamp, lerp, smooth, surge, ramp, TAU, BEAT } from './lib.mjs';
export const W = 440, H = 740;
const CELL = ramp('#3a0c18', '#6e1c26', '#a03a34', '#cc6a4c', '#eca47c'), SICK = ramp('#241420', '#4a2c2a', '#74503a', '#9c7850', '#c4a474'), SCAR = ramp('#4a3a4e', '#8a7480', '#c4aca8', '#ece0d0'), FAT = ramp('#6a4a10', '#c49428', '#f6d060', '#fff2b0'), BLOOD = ramp('#4a0612', '#a01424', '#e03a3a', '#ff8a6c');
/** Liver lobules under the microscope: plates of cells round a central vein, blood running in from the corners. fat, scar: 0..1. */
export function makeLiver() {
  const b = new Buf(W, H), S = 78, seeds = [], R = rng(4), own = new Int16Array(W * H), E = new Float32Array(W * H), A = new Float32Array(W * H), Q = new Float32Array(W * H), wob = new Float32Array(W * H);
  for (let r = -1; r < 8; r++) for (let c = -1; c < 5; c++) seeds.push([c * S * 1.732 + (r & 1) * S * 0.866 + 10 + 14 * (R() - 0.5), r * S * 1.5 + 14 * (R() - 0.5)]);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x, X = x + 14 * (noise(x * 0.03, y * 0.03) - 0.5), Y = y + 14 * (noise(x * 0.03 + 9, y * 0.03) - 0.5); let a = 1e9, c = 1e9, k = 0; seeds.forEach((s, j) => { const d = Math.hypot(X - s[0], Y - s[1]); if (d < a) { c = a; a = d; k = j; } else if (d < c) c = d; }); own[i] = k; E[i] = (c - a) / 2; Q[i] = a; A[i] = Math.atan2(Y - seeds[k][1], X - seeds[k][0]); wob[i] = noise(x * 0.09, y * 0.09); }
  const drops = Array.from({ length: 520 }, () => [R() * W, R() * H, 2 + R() * 6, R()]);
  function draw(t, { fat = 0, scar = 0, beat = 0, flow = 1 } = {}) {
    const band = 2.4 + scar * 19;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x, q = Q[i], e = E[i]; let c;
      if (q < 9) c = q > 7.4 ? BLOOD[0] : tone(BLOOD, 0.5 * (1 - 0.4 * scar) + 0.2 * Math.sin(q - t * 5) - (x - seeds[own[i]][0]) * 0.02, x, y);
      else if (e < band * (0.6 + 0.8 * wob[i])) c = scar < 0.06 ? CELL[1] : tone(SCAR, 0.2 + 0.55 * scar + 0.35 * Math.sin((A[i] * q) * 0.5 + wob[i] * 9 + y * 0.2) * 0.6, x, y);
      else { const n = Math.max(10, Math.round(q / 5)), u = ((A[i] / TAU + 1) * n + wob[i] * 0.7) % 1, gap = u < 0.2, v = q % 11; const rp = noise(own[i] * 3.3, 7) < scar * 1.3 ? SICK : CELL;
        if (gap) { const hit = surge(-q - own[i] * 9, t * flow, 46); c = tone(BLOOD, 0.2 + 0.7 * hit * (1 - 0.7 * scar), x, y); } else c = v < 1.2 ? rp[1] : Math.hypot(v - 6, (u - 0.6) * q * 0.55) < 2.1 ? rp[0] : tone(rp, 0.6 + 0.12 * beat - 0.02 * v + (wob[i] - 0.5) * 0.3, x, y); }
      b.set(x, y, c); }
    for (const [x, y, r, p] of drops) { const k = clamp(fat * 1.6 - p * 0.6); if (k <= 0) continue; const z = r * k; for (let j = -Math.ceil(z); j <= z; j++) for (let i = -Math.ceil(z); i <= z; i++) { const d = Math.hypot(i, j); if (d < z) b.set(x + i, y + j, d > z - 1.1 ? FAT[1] : i + j < -z * 0.6 ? FAT[3] : FAT[2]); } }
    return b;
  }
  return { draw, VEIN: seeds.reduce((a, s) => (Math.hypot(s[0] - 220, s[1] - 370) < Math.hypot(a[0] - 220, a[1] - 370) ? s : a)), seeds };
}
/** A seizure: over the drawn brain, thousands of cells flash together, twice a second and no faster; k 0..1. ell: [cx, cy, rx, ry] of the cortex. */
export function storm(b, t, k, [cx, cy, rx, ry] = [222, 206, 150, 104], hue = [255, 226, 130]) {
  const f = ((t % BEAT) + BEAT) % BEAT / BEAT, hit = Math.exp(-4 * f);
  for (let i = 0; i < 230 * k; i++) { const n = Math.floor(t / BEAT), a = noise(i * 7.3, n) * 19, r = Math.sqrt(noise(i * 3.1, n + 5)), x = cx + Math.cos(a) * r * rx, y = cy + Math.sin(a) * r * ry; b.rect(Math.round(x) - 1, Math.round(y) - 1, 3, 3, [255, 252, 232], hit); if (i % 3 === 0) b.glow(x, y, 15, hue, 0.6 * hit, 3);
    if (i % 2) { let X = x, Y = y; for (let j = 0; j < 4; j++) { const nx = X + (noise(i * 5.7 + j, n) - 0.5) * 44, ny = Y + (noise(i * 2.9 + j, n + 3) - 0.5) * 44; if (Math.hypot((nx - cx) / rx, (ny - cy) / ry) > 1) break; b.line(X, Y, nx, ny, j & 1 ? hue : [255, 255, 240], hit * 0.85); X = nx; Y = ny; } } }
  b.glow(cx, cy, 170, hue, 0.3 * k * hit, 5);
}
