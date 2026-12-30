// The person's eye from the front, close enough to see the iris muscle open the pupil.
import { Buf, ramp, rng, noise, fbm, tone, clamp, lerp, smooth, TAU } from './lib.mjs';
import { P } from './palette.mjs';

export const W = 440, H = 740;
const EX = 220, EY = 372, IR = 74;
const SK = ramp('#1c0a22', '#3c1534', '#6b2846', '#9c4656', '#c96f68', '#ec9f88', '#ffcfb2'), SC = ramp('#4a3a66', '#8b7fa8', '#c5c0d8', '#efeaf2', '#ffffff'), IRIS = ramp('#1f0a10', '#5a2410', '#9c4c16', '#d6842a', '#f7c25c', '#fff0b0');
const u = (x) => (x - EX) / 172;
const top = (x) => { const k = u(x); return EY - 88 * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(k + 0.04), 2.1)), 0.72) + 14 * k; };
const bot = (x) => { const k = u(x); return EY + 58 * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(k), 2.3)), 0.85) + 14 * k; };

export function makeEye({ iris, brow = [[28, 10, 26], [84, 34, 58], [40, 16, 34]], glitter = true, beams = false, heart = true } = {}) {
  const irisRamp = iris ? ramp(...iris) : IRIS;
  const still = new Buf(W, H), b = new Buf(W, H), R = rng(6);
  const z = (x, y) => { // face relief: brow ridge, socket, lids, nose side
    const k = Math.abs(u(x)), T = top(x), B = bot(x), brow = 34 * Math.exp(-(((y - 196 - 16 * u(x) ** 2) / 62) ** 2)), sock = -26 * Math.exp(-(((y - 254) / 44) ** 2)) * (1 - 0.4 * k), ball = 44 * Math.exp(-(((u(x) * 0.95) ** 2 + ((y - EY) / 118) ** 2) ** 1.5) * 1.1);
    const crease = -9 * Math.exp(-(((y - T + 27 - 8 * k) / 5) ** 2)) * smooth(1.02, 0.8, k), bag = -5 * Math.exp(-(((y - B - 34) / 9) ** 2)) * smooth(1, 0.5, k), rim = 5 * Math.exp(-(((y - B - 5) / 5) ** 2)) * smooth(1.05, 0.9, k), nose = 60 * smooth(70, -60, x);
    return brow + sock + ball + crease + bag + rim + nose + 22 * smooth(480, 620, y);
  };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const gx = z(x + 2, y) - z(x - 2, y), gy = z(x, y + 2) - z(x, y - 2), pore = (noise(x * 0.8, y * 0.8) - 0.5) * 0.09 + (fbm(x * 0.07, y * 0.07) - 0.5) * 0.14 + (Math.abs(((x * 0.8 + 3 * noise(x * 0.1, y * 0.1) * 6 + y * 0.35) % 11) - 1) < 0.7 && y > EY + 60 ? -0.05 : 0);
    const c = tone(SK, 0.5 + gx * 0.035 + gy * 0.05 + pore - 0.2 * smooth(200, 420, Math.hypot(x - EX, (y - EY) * 0.62)), x, y).slice();
    const mg = clamp(gx * 0.05 + smooth(240, 0, x) * 0.32), cy = clamp(-gx * 0.05 + smooth(230, 440, x) * 0.42); // club light from each side
    c[0] += mg * 70 - cy * 70; c[1] += cy * 40 - mg * 20; c[2] += mg * 70 + cy * 110; still.set(x, y, c);
  }
  // eyebrow
  for (let i = 0; i < 620; i++) { const k = R(), x0 = 52 + k * 330, y0 = 214 - 46 * Math.sin(Math.min(1, k * 1.15 + 0.12) * Math.PI * 0.86) + (R() - 0.5) * 30 * (1 - k * 0.6), a = lerp(-1.1, 0.35, k) + (R() - 0.5) * 0.3, l = 14 + R() * 14; for (let j = 0; j < l; j++) { const X = x0 + Math.cos(a) * j, Y = y0 + Math.sin(a) * j + j * j * 0.012; still.set(X, Y, i % 5 ? brow[0] : brow[1]); still.set(X + 1, Y, brow[2]); } }
  // glitter on the lid
  if (glitter) for (let i = 0; i < 300; i++) { const x = 90 + R() * 270, y = top(x) - 6 - R() * 40; still.set(x, y, [[255, 230, 250], [255, 120, 200], [120, 220, 255]][i % 3]); }
  const inEye = (x, y) => Math.abs(u(x)) < 1.02 && y > top(x) && y < bot(x);
  const vein = []; for (let i = 0; i < 30; i++) { const s = i & 1 ? 1 : -1; let x = EX + s * (150 + R() * 14), y = EY + (R() - 0.4) * 60, a = s > 0 ? Math.PI : 0; for (let j = 0; j < 26 + R() * 40; j++) { a += (R() - 0.5) * 0.5; x += Math.cos(a); y += Math.sin(a) * 0.7; vein.push([Math.round(x), Math.round(y), j]); } }
  const lash = []; for (let i = 0; i < 74; i++) { const k = i / 73, x = lerp(56, 390, k), s = (k - 0.45) * 1.5; lash.push([x, top(x), s, 30 + 14 * Math.sin(k * Math.PI) + R() * 10 + k * 12, -1]); if (i % 2) lash.push([x, bot(x) + 2, s * 0.9, 11 + R() * 7, 1]); }

  /** read >= 0 sweeps the eye along lines of text (1 per line); pupil 0..1 opens, red 0..1 bloodshot, beat 0..1 */
  function draw(t, { pupil = 0, red = 0, beat = 0, shut = 0, read = -1 } = {}) {
    b.copy(still); const dx = read >= 0 ? lerp(-15, 13, Math.min(1, Math.floor((read % 1) * 6) / 4.2)) : 1.6 * Math.sin(t * 5.1) + (Math.sin(t * 2.3) > 0.7 ? 3 : 0), ix = Math.round(EX - 2 + dx), iy = EY - 14, pr = lerp(21, 55, pupil) + beat * 4.5;
    for (let y = EY - 100; y < EY + 76; y++) for (let x = 40; x < 400; x++) {
      if (!inEye(x, y)) continue;
      if (y < lerp(top(x), bot(x), shut)) { b.set(x, y, tone(SK, 0.5 + 0.2 * Math.sin((y - top(x)) * 0.05), x, y)); continue; }
      const d = Math.hypot(x - ix, y - iy), a = Math.atan2(y - iy, x - ix), T = y - top(x), sh = smooth(0, 26, T);
      let c;
      if (d < pr) c = d > pr - 1.5 ? [30, 8, 20] : [8, 4, 14];
      else if (d < IR) { // muscle fibres bunch up as the pupil opens
        const q = (d - pr) / (IR - pr), f = noise(Math.cos(a) * 26 + 50, Math.sin(a) * 26 + 50 + q * 0.8), g = noise(Math.cos(a) * 9 + 20, Math.sin(a) * 9 + 20 + q * 3), ring = Math.exp(-(((q - 0.3) / 0.12) ** 2)) * 0.22;
        c = d > IR - 5 ? tone(irisRamp, 0.08 + (IR - d) * 0.03, x, y) : tone(irisRamp, 0.2 + f * 0.42 + g * 0.28 + ring - q * 0.12 + smooth(-40, 60, y - iy) * 0.2 - (1 - sh) * 0.4, x, y);
      } else c = tone(SC, 0.86 - Math.abs(u(x)) * 0.42 + (y - EY) * 0.0016 - (1 - sh) * 0.5 - (d < IR + 4 ? 0.15 : 0) + (noise(x * 0.05, y * 0.05) - 0.5) * 0.12, x, y);
      b.set(x, y, c);
    }
    for (const [x, y, j] of vein) if (inEye(x, y) && Math.hypot(x - ix, y - iy) > IR + 6) b.mix(x, y, [214, 40, 62], (0.28 + red * 0.6) * (1 - j / 90));
    for (let x = 44; x < 398; x++) { // wet lid edges and tear duct
      if (Math.abs(u(x)) > 1.02) continue; const T = Math.round(lerp(top(x), bot(x), shut)), B = Math.round(bot(x)); for (let j = -5; j < 2; j++) b.set(x, T + j, [24, 8, 26]); b.set(x, B - 2, SC[4]); b.set(x, B - 1, SC[2]); for (let j = 0; j < 6; j++) b.set(x, B + j, tone(SK, 0.92 - j * 0.07, x, B + j)); b.set(x, B + 6, SK[2]);
    }
    for (let y = EY - 26; y < EY + 16; y++) for (let x = 48; x < 84; x++) if (inEye(x, y) && Math.hypot((x - 46) / 30, (y - EY - 1) / 17) < 1) b.set(x, y, tone(P.pink, 0.75 - (x - 48) * 0.008 + noise(x * 0.4, y * 0.4) * 0.2, x, y));
    // reflections: the neon heart and a cyan strip
    if (shut < 0.3 && read >= 0) for (let l = 0; l < 6; l++) for (let i = 0; i < 26; i++) b.rect(ix - 40 + i, iy - 34 + l * 4, 1, 3, l % 2 && noise(i * 0.5, l) > 0.35 ? [150, 110, 90] : [255, 240, 208], 0.9); // the page, reflected
    if (beams) for (const s of [-1, 1]) { b.glow(ix - 16 + s * 13, iy - 26, 30, [255, 240, 200], 0.9, 4); for (let j = -8; j <= 8; j++) for (let i = -8; i <= 8; i++) if (Math.hypot(i, j) < 8) b.set(ix - 16 + s * 13 + i, iy - 26 + j, [255, 254, 240]); } // two headlights, reflected
    if (!heart && shut < 0.3) for (let i = -9; i <= 9; i++) { const h = 30 * Math.exp(-((i / 5) ** 2)) * (0.7 + 0.5 * noise(i * 0.3, t * 5)) + 3; for (let j = 0; j < h; j++) b.rect(ix - 28 + i, iy - 14 - j, 1, 1, j < h * 0.4 ? [255, 246, 200] : [255, 160, 60]); } // a campfire, reflected
    if (heart && shut < 0.3 && read < 0 && !beams) for (let i = 0; i < 200; i++) { const a = (i / 200) * TAU, x = ix - 27 + 0.95 * 16 * Math.sin(a) ** 3, y = iy - 26 - 0.95 * (13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)); b.rect(Math.round(x), Math.round(y), 2, 2, [255, 120 + beat * 90, 200]); }
    if (shut < 0.3 && !beams) for (let j = 0; j < 30; j++) b.rect(ix + 38 + Math.round(j * 0.25), iy - 32 + j, 5, 1, [170, 236, 255], 0.85); if (shut < 0.3) b.rect(ix - 44, iy + 22, 7, 5, [255, 255, 255], 0.9);
    for (const [x, y0, s, l, dir] of lash) for (let j = 0; j < l; j++) { const k = j / l, X = x + s * j * 0.75, Y = (dir < 0 ? lerp(y0, bot(x), shut) : y0) + 0.8 * Math.sin(t * 9 + x) + dir * (j * 0.9 * (dir < 0 ? 1 - 1.6 * shut : 1) - k * k * l * (dir < 0 ? 0.35 : 0.1)), w = k < 0.5 ? 3 : k < 0.8 ? 2 : 1; b.rect(Math.round(X), Math.round(Y), w, 1, dir < 0 ? [16, 5, 20] : [46, 16, 38]); }
    return b;
  }
  return { draw, pupil: (p, a) => [EX - 2 + Math.cos(a) * p, EY - 14 + Math.sin(a) * p] };
}
