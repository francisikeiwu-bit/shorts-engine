// Inside a coronary artery: blood cells streaming past, plaque swelling out of the wall, then a clot that shuts it.
import { Buf, sprite, amoeba, rng, noise, tone, clamp, lerp, smooth, surge, TAU } from './lib.mjs';
import { P } from './palette.mjs';
import { RBC, WBC, PLT } from './nose.mjs';

export const W = 440, H = 740;
const CY = 372, R0 = 118, XP = 232;
const FOAM = [0, 1, 2].map((i) => sprite(25, 25, amoeba(9 + i * 1.3, i + 5, 0.2), P.fat, { base: 0.55, gain: 1.4, cf: (x, y, v) => (Math.hypot(x - 2, y - 2) < 3 ? tone(P.nucleus, v * 0.7, x + 30 | 0, y + 30 | 0) : noise(x * 0.7 + 30, y * 0.7 + 30) > 0.66 ? P.fat[3] : null) }));
const DARKRBC = RBC.map((s) => ({ ...s, px: s.px.map((c) => c && [c[0] * 0.62, c[1] * 0.5, c[2] * 0.62]) }));

export function makeArtery() {
  const still = new Buf(W, H), b = new Buf(W, H), R = rng(14);
  const mid = (x) => CY + 6 * Math.sin(x * 0.012 + 0.5), up = (x) => mid(x) - R0 + 3 * Math.sin(x * 0.03), dn = (x) => mid(x) + R0 + 3 * Math.sin(x * 0.027 + 2);
  // heart muscle: striped, branching fibres with nuclei
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const v = y + 0.16 * x + 13 * noise(x * 0.012, y * 0.03), f = ((v % 27) + 27) % 27, id = Math.floor(v / 27), st = Math.sin((x + id * 11 + 2 * Math.sin(y * 0.2)) * 1.15) > 0.45; still.set(x, y, f < 2.2 ? P.heart[0] : tone(P.heart, 0.34 + 0.3 * Math.sin((f / 27) * Math.PI) - (st ? 0.13 : 0) + (noise(id * 3.3, x * 0.02) - 0.5) * 0.2, x, y)); }
  for (let i = 0; i < 46; i++) { const id = Math.floor(R() * 34), x = R() * W, y = id * 27 + 13 - 0.16 * x; still.blit(sprite(23, 11, (a, c) => { const q = 1 - (a / 10) ** 2 - (c / 4) ** 2; return q > 0 ? Math.sqrt(q) : 0; }, P.nucleus), x, y); }
  // wall: outer coat, ringed muscle, elastic line, lining cells
  for (let x = 0; x < W; x++) for (const s of [-1, 1]) {
    const e = s < 0 ? up(x) : dn(x);
    for (let k = 0; k < 66; k++) {
      const y = Math.round(e + s * k); let c;
      if (k > 48) { if (noise(x * 0.06, k * 0.35) < (k - 48) / 26) continue; c = tone(P.membrane, 0.35 + noise(x * 0.05 + k, k * 0.5) * 0.5, x, y); }
      else if (k > 13) { const q = (x + (Math.floor((k - 13) / 9) & 1) * 14 + 3 * Math.sin(k)) % 28, w = (k - 13) % 9; c = w < 1.2 || q < 1.4 ? P.wall[1] : Math.hypot((q - 14) / 5, (w - 5) / 2) < 1 ? P.nucleus[2] : tone(P.wall, 0.62 - w * 0.02 - s * 0.08, x, y); }
      else if (k > 9) c = P.fibro[Math.sin(x * 0.5) > 0 ? 4 : 3];
      else { const q = ((x % 34) + 34) % 34; c = k < 1.2 ? P.pink[5] : q < 1.4 ? P.pink[0] : Math.hypot((q - 17) / 6, (k - 5) / 2.6) < 1 ? P.nucleus[3] : tone(P.pink, 0.7 - k * 0.03, x, y); }
      still.set(x, y, c);
    }
  }
  const cells = Array.from({ length: 540 }, (_, i) => ({ s: R() * (W + 60), n: R() * 1.76 - 0.88, k: i % 4, v: 0.85 + R() * 0.3, type: i % 41 === 7 ? 1 : i % 9 === 4 ? 2 : 0, r: R() })).sort((p, q) => p.k - q.k);
  const foam = Array.from({ length: 60 }, () => [XP + (R() - 0.5) * 210, R(), Math.floor(R() * 3)]), crys = Array.from({ length: 26 }, () => [XP + (R() - 0.5) * 130, R(), R() * 3]);
  const plate = Array.from({ length: 760 }, () => [XP - 26 + (R() + R() - 1) * 120, R(), R()]), threads = Array.from({ length: 70 }, () => [XP - 26 + (R() - 0.5) * 150, R(), R() * TAU, 24 + R() * 44]);
  const bump = (x, p) => p * 172 * Math.exp(-(Math.abs((x - XP) / 92) ** 2.6)) * (0.95 + 0.08 * Math.sin(x * 0.09));

  /** plaque 0..1 narrows the channel, tear 0..1 opens its cap, clot 0..1 fills what is left, flow = seconds of travel */
  function draw(t, { plaque = 0, tear = 0, clot = 0, flow = t, beat = 0 } = {}) {
    b.copy(still);
    const wave = (x) => 7 * surge(x, t, 300) * (1 - clot), bot = (x) => dn(x) + wave(x) - bump(x, plaque), top = (x) => up(x) - wave(x) + 26 * plaque * Math.exp(-(((x - XP) / 100) ** 2));
    for (let x = 0; x < W; x++) {
      const y0 = Math.round(up(x) - wave(x)), y1 = Math.round(dn(x) + wave(x)), T = top(x), B = bot(x);
      for (let y = y0; y < y1; y++) {
        if (y > T && y < B) { const q = (y - (T + B) / 2) / ((B - T) / 2 || 1); b.set(x, y, tone(P.lumen, 0.75 - 0.45 * Math.abs(q) + 0.35 * (noise((x - flow * 260) * 0.03, y * 0.09) - 0.5) + beat * 0.12, x, y)); continue; }
        const d = y >= B ? y - B : T - y, tr = tear > 0 && Math.abs(x - XP + 26 + 4 * Math.sin(d)) < 11 * tear && y >= B;
        if (d < 9 && tr) { b.set(x, y, P.rbc[1 + ((x + y) & 1)]); continue; }
        b.set(x, y, d < 1.5 ? P.pink[5] : d < 9 ? tone(P.fibro, 0.7 - d * 0.04 + (Math.sin(x * 0.4 + d) > 0.5 ? -0.15 : 0), x, y) : tone(P.fat, 0.35 + noise(x * 0.11, y * 0.11) * 0.55, x, y));
      }
    }
    for (const [x, k, i] of foam) { const B = bot(x), D = dn(x); if (D - B > 34) b.blit(FOAM[i], x, lerp(B + 21, D - 8, k)); }
    for (const [x, k, a] of crys) { const B = bot(x), D = dn(x); if (D - B > 60) { const y = lerp(B + 30, D - 12, k); b.line(x - 8 * Math.cos(a), y - 8 * Math.sin(a), x + 8 * Math.cos(a), y + 8 * Math.sin(a), P.cream); b.line(x - 8 * Math.cos(a), y + 1 - 8 * Math.sin(a), x + 8 * Math.cos(a), y + 1 + 8 * Math.sin(a), P.fat[1]); } }
    // blood: once the clot holds, cells pile up on the left and the right side runs empty
    for (const c of cells) {
      const jam = clamp(clot * 1.6 - 0.5), L = W + 60, base = ((c.s + flow * 190 * c.v) % L + L) % L - 30, x = jam > 0 && base > XP - 60 ? lerp(base, (c.r * (XP - 50)) - 10, jam) : base;
      if (jam > 0.6 && base > XP - 60 && c.r > 0.75) continue;
      const T = top(x) + 9, B = bot(x) - 9, y = (T + B) / 2 + c.n * (B - T) / 2 + Math.sin(t * 5 + c.s) * 1.2;
      if ((B - T) < 70 && c.r > (B - T) / 75) continue;
      b.blit(c.type === 1 ? WBC : c.type === 2 ? PLT : (jam > 0.5 ? DARKRBC : RBC)[(c.k + Math.floor(flow * 5 + c.s)) % 4], x, y);
    }
    if (clot > 0) {
      const inC = (x, k) => { const T = top(x), B = bot(x); return lerp(B - 3, T + 3, k); };
      plate.forEach(([x, k, r], i) => { const g = clot * 1.25 - k * 0.8 - r * 0.25; if (g <= 0) return; const e = smooth(0, 0.12, g), sx = x - 200 * (1 - e); b.blit(i % 2 === 0 ? DARKRBC[i % 4] : PLT, sx, inC(sx, k)); });
      threads.forEach(([x, k, a, l], i) => { if (clot < 0.35 + (i / 70) * 0.55) return; const y = inC(x, k); for (let j = -l / 2; j < l / 2; j++) { const X = x + Math.cos(a) * j, Y = y + Math.sin(a) * j * 0.6 + 3 * Math.sin(j * 0.2 + i); if (Y > top(X) && Y < bot(X)) { b.set(X, Y, P.fibro[4]); b.mix(X, Y + 1, P.rbc[0], 0.7); } } });
    }
    return b;
  }
  return { draw, bot: (x, p) => dn(x) - bump(x, p), top: up, XP, CY };
}
