// Inside a small vein: a prodrug slips into a red blood cell, an enzyme there cuts it in two, and the working half leaves.
import { Buf, sprite, oval, noise, fbm, tone, clamp, lerp, smooth, ramp, TAU } from './lib.mjs';
import { P } from './palette.mjs';

export const W = 440, H = 740, CELL = [220, 372], CUT = [226, 372];
export const DEX = ramp('#063a3a', '#0f8a7c', '#3fe0b8', '#a8ffe2', '#f2fffa'), LYS = ramp('#4a1c08', '#b0561a', '#ff9d3c', '#ffd08a', '#fff2d8');
const bead = (rp, r) => sprite(2 * r + 5, 2 * r + 5, (x, y) => { const q = 1 - (x * x + y * y) / (r * r); return q > 0 ? Math.sqrt(q) : 0; }, rp, { base: 0.5, gain: 0.7 });
/** The working half: a ring with a short tail, as chemists draw it. */
const RING = sprite(33, 33, (x, y) => { const d = Math.hypot(x, y), a = Math.atan2(y, x), hex = 9.6 / Math.cos(((a + TAU) % (TAU / 6)) - TAU / 12), q = 1 - Math.abs(d - hex * 0.86) / 3.4; return q > 0 ? Math.sqrt(q) : 0; }, DEX, { base: 0.55, gain: 0.8 });
const D = bead(DEX, 5), L = bead(LYS, 8), L2 = bead(LYS, 5);

export function makeBlood() {
  const still = new Buf(W, H), b = new Buf(W, H), cells = Array.from({ length: 30 }, (_, i) => ({ x: noise(i * 3.7, 1) * 520 - 40, y: noise(i * 7.1, 3) * 900, z: 0.5 + noise(i, 9) * 0.7, k: i % 3 })).sort((p, q) => p.z - q.z);
  const wall = (y, s) => (s < 0 ? 26 + 7 * Math.sin(y * 0.015) : W - 26 + 7 * Math.sin(y * 0.013 + 2));
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const l = wall(y, -1) - x, r = x - wall(y, 1), d = Math.max(l, r); if (d > 0) { const c = ((y + (d > 14 ? 24 : 0)) % 48) / 48; still.set(x, y, d < 3 ? P.wall[4] : tone(P.wall, 0.6 - d * 0.008 + (c < 0.04 || d % 14 < 1.4 ? -0.3 : 0.12 * Math.sin(c * Math.PI)), x, y)); } else still.set(x, y, tone([[34, 5, 22], [62, 10, 32], [98, 20, 42], [136, 36, 54]], 0.62 - clamp(-d / 170) * 0.4 + (fbm(x * 0.02, y * 0.012) - 0.5) * 0.6, x, y)); }
  const disc = (r, q) => sprite(2 * r + 5, 2 * r + 5, oval(r, r * q, 0.4), P.rbc, { base: 0.5, gain: 1.5, cf: (x, y, v) => (Math.hypot(x, y / q) < r * 0.42 ? tone(P.rbc, v - 0.24, x + 60 | 0, y + 60 | 0) : null) }), SM = [disc(26, 0.95), disc(25, 0.6), disc(26, 0.35)];
  // the one cell opened up: thick rim, paler inside packed with haemoglobin
  const RX = 158, RY = 150, big = new Buf(W, H), inside = new Uint8Array(W * H); big.d.fill(-1);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const dx = (x - CELL[0]) / RX, dy = (y - CELL[1]) / RY, d = Math.hypot(dx, dy) + 0.018 * Math.sin(Math.atan2(dy, dx) * 5); if (d > 1) continue; const e = (1 - d) * RX; inside[y * W + x] = 1; const grain = noise(x * 0.21, y * 0.21) > 0.6 ? 0.12 : 0;
    big.set(x, y, e < 2 ? [40, 4, 16] : e < 5 ? [255, 176, 150] : e < 8 ? [120, 14, 28] : e < 11 ? [255, 150, 126] : e < 30 ? tone(P.rbc, 0.75 - (e - 11) * 0.014 - dx * 0.16 - dy * 0.2, x, y) : tone([[88, 10, 30], [132, 20, 38], [176, 36, 48], [214, 66, 64]], 0.5 + grain - dx * 0.16 - dy * 0.24 + (fbm(x * 0.03, y * 0.03) - 0.5) * 0.4, x, y)); }
  const N = 13, every = 0.42, trip = 2.5; // one pair arrives every `every` seconds; the first one is followed by the labels
  /** Where molecule i is at time u, and how far its two halves have come apart. */
  function mol(i, u) {
    const k = (u - i * every) / trip; if (k < 0 || k > 2.1) return null; const a = i ? -Math.PI / 2 + (noise(i * 4.1, 2) - 0.5) * 2.6 : -1.9, from = [CELL[0] + Math.cos(a) * 270, CELL[1] + Math.sin(a) * 380], spot = [CUT[0] + (i % 3 - 1) * 24, CUT[1] + ((i * 2) % 3 - 1) * 16], q = smooth(0, 0.62, k), out = smooth(0.8, 1.9, k), b2 = 0.5 + (i % 2 ? 0.75 : 1.6) + noise(i, 8) * 0.6, wob = 5 * Math.sin(u * 4 + i * 2);
    const at = [lerp(from[0], spot[0], q) + wob, lerp(from[1], spot[1], q) + wob * 0.6]; return { at, split: smooth(0.68, 0.8, k), cut: Math.exp(-(((k - 0.72) / 0.05) ** 2)), dex: [at[0] + Math.cos(b2) * out * 330, at[1] + Math.sin(b2) * out * 330], lys: [at[0] - 90 * out - 20 * smooth(0.68, 0.9, k), at[1] + 40 * out], k };
  }
  function draw(t, u, { beat = 0 } = {}) {
    b.copy(still);
    for (const c of cells) { const y = ((c.y + t * 120 * c.z) % 900) - 60, x = c.x + 8 * Math.sin(t * 1.4 + c.y); if (Math.hypot((x - CELL[0]) / 200, (y - CELL[1]) / 190) > 1) b.blit(SM[(c.k + Math.floor(t * 2 + c.x) + 300) % 3], x, y, { to: [60, 8, 26], lit: c.z < 0.8 ? 0.45 : 0.1 }); }
    const s = 1 + 0.018 * beat; for (let y = CELL[1] - 162; y < CELL[1] + 163; y++) for (let x = CELL[0] - 170; x < CELL[0] + 171; x++) { const X = Math.round(CELL[0] + (x - CELL[0]) / s), Y = Math.round(CELL[1] + (y - CELL[1]) / s); if (inside[Y * W + X]) { const i = (Y * W + X) * 3; b.set(x, y, [big.d[i], big.d[i + 1], big.d[i + 2]]); } }
    const ms = Array.from({ length: N }, (_, i) => mol(i, u)).filter(Boolean), cut = Math.max(0, ...ms.map((m) => m.cut));
    b.glow(...CUT, 74, [255, 220, 130], 0.25 + 0.55 * cut, 5);
    for (const sgn of [-1, 1]) { const op = 0.55 - 0.45 * cut; for (let q = 0; q < 60; q++) { const a = sgn * (0.35 + op), x = CUT[0] + 92 - Math.cos(a) * q * 1.6, y = CUT[1] + Math.sin(a) * q * 1.4, r = lerp(17, 5, q / 60); for (let v = -r; v <= r; v++) for (let w = -r; w <= r; w += 1) { const d = Math.hypot(v, w); if (d <= r) b.set(x + w, y + v, d > r - 1.4 ? P.gland[0] : tone(P.gland, 0.72 - (v + w) * 0.03, x + w + 99 | 0, y + v + 99 | 0)); } } } // the enzyme: two jaws that close on the bond
    for (const m of ms) {
      const near = m.k < 0.68; if (m.split < 1) { const g = 13 * (1 + m.split); b.line(m.at[0] - g, m.at[1], m.at[0] + g, m.at[1], [255, 250, 220]); b.line(m.at[0] - g, m.at[1] + 1, m.at[0] + g, m.at[1] + 1, [120, 90, 70]); }
      const lx = near ? m.at[0] - 17 : m.lys[0] - 17, ly = near ? m.at[1] : m.lys[1]; b.blit(L, lx, ly, { a: 1 - smooth(1.4, 2, m.k) }); b.blit(L2, lx - 9, ly + 8, { a: 1 - smooth(1.4, 2, m.k) });
      const p = near ? m.at : m.dex; b.glow(p[0] + 13, p[1], 20 + 26 * m.split, DEX[2], 0.25 + 0.55 * m.split, 4); b.blit(RING, p[0] + 13, p[1]); b.blit(D, p[0] + 26, p[1] - 9);
      if (m.cut > 0.3) b.glow(m.at[0], m.at[1], 40, [255, 255, 230], m.cut, 5);
    }
    return b;
  }
  return { draw, mol };
}
