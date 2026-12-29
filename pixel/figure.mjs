// Whole people seen from the side: a jointed body under the same relief head, so a toddler, a child and an adult all move.
import { clamp, lerp, noise } from './lib.mjs';
import { person, shade, LIGHT } from './people.mjs';

/** Angles in radians from straight down, positive = forward (the way the person faces). */
export const POSE = {
  stand: (t) => ({ lean: 0.02, thigh: [0.03, -0.04], shin: [0, -0.05], arm: [0.1 + 0.04 * Math.sin(t * 2), -0.05], fore: [0.3, 0.2], bob: Math.sin(t * 2.2) * 0.004 }),
  walk: (p, a = 1) => { const s = Math.sin(p), c = Math.cos(p); return { lean: 0.06 * a, thigh: [0.5 * s * a, -0.5 * s * a], shin: [0.5 * s * a - (0.15 + 0.55 * Math.max(0, c)) * a, -0.5 * s * a - (0.15 + 0.55 * Math.max(0, -c)) * a], arm: [-0.45 * s * a, 0.45 * s * a], fore: [-0.45 * s * a + 0.5, 0.45 * s * a + 0.5], bob: 0.012 * Math.abs(c) }; },
  toddle: (p) => { const s = Math.sin(p), c = Math.cos(p); return { lean: 0.1 + 0.1 * Math.sin(p * 0.5), thigh: [0.42 * s + 0.1, -0.42 * s + 0.1], shin: [0.42 * s - 0.25 * Math.max(0, c), -0.42 * s - 0.25 * Math.max(0, -c)], arm: [2.0 + 0.2 * s, 1.7 - 0.2 * s], fore: [2.5 + 0.2 * s, 2.2], bob: 0.015 * Math.abs(c) }; },
  sit: (t) => ({ lean: 0.04 + 0.02 * Math.sin(t * 1.7), thigh: [1.45, 1.38], shin: [0.05, 0.12], arm: [0.35, 0.25], fore: [1.35, 1.25], bob: 0, sit: 1 }),
  hug: () => ({ lean: 0.18, thigh: [0.08, -0.1], shin: [0, -0.12], arm: [1.0, 0.85], fore: [1.7, 1.5], bob: 0 }),
};
/** o: x, y ground under the hips, H height in pixels, pose, flip, trousers, shoes, face, tear, rot head tilt */
export function figure(b, look, light, t, { x, y, H, pose, flip = false, trousers = [0.3, 0.34, 0.52], shoes = [0.85, 0.8, 0.76], face = 'rest', rot = 0, tear = 0, keySide = -1, skirt = 0 }) {
  const L = LIGHT[light] || light, f = flip ? 1 : -1, bb = look.baby, leg = lerp(0.47, 0.35, bb) * H, tor = lerp(0.31, 0.33, bb) * H, headH = lerp(0.145, 0.29, bb) * H, fat = lerp(1, 1.25, bb) * H, armL = lerp(0.33, 0.27, bb) * H;
  const hip = [x, y - (pose.sit ? leg * 0.52 : leg * 0.985) - pose.bob * H + (pose.drop || 0) * H], go = (p, a, l) => [p[0] + f * Math.sin(a) * l, p[1] + Math.cos(a) * l], neck = [hip[0] + f * Math.sin(pose.lean) * tor, hip[1] - Math.cos(pose.lean) * tor];
  const limb = (parts, col, dark = 1) => { // tapered capsules sharing one outline, lit like the head
    let X0 = 1e9, X1 = 0, Y0 = 1e9, Y1 = 0; for (const [a, c, r, q] of parts) { const m = Math.max(r, q) + 2; X0 = Math.min(X0, a[0] - m, c[0] - m); X1 = Math.max(X1, a[0] + m, c[0] + m); Y0 = Math.min(Y0, a[1] - m, c[1] - m); Y1 = Math.max(Y1, a[1] + m, c[1] + m); }
    for (let yy = Math.max(0, Math.floor(Y0)); yy <= Math.min(b.h - 1, Y1); yy++) for (let xx = Math.max(0, Math.floor(X0)); xx <= Math.min(b.w - 1, X1); xx++) {
      let best = 9, nx = 0, ny = 0, R = 1; for (const [a, c, r, q] of parts) { const vx = c[0] - a[0], vy = c[1] - a[1], k = clamp(((xx - a[0]) * vx + (yy - a[1]) * vy) / (vx * vx + vy * vy || 1)), dx = xx - a[0] - vx * k, dy = yy - a[1] - vy * k, rr = lerp(r, q, k), d = Math.hypot(dx, dy) / rr; if (d < best) { best = d; nx = dx / rr; ny = dy / rr; R = rr; } }
      if (best > 1) continue; const nz = Math.sqrt(1 - best * best), fold = (noise(xx * 0.16, yy * 0.09) - 0.5) * 0.3, km = Math.max(0, nx * 0.74 * keySide + ny * -0.42 + nz * 0.45 + fold), kc = Math.max(0, nx * -0.86 * keySide + ny * 0.2 + nz * 0.08), kw = Math.max(0, ny * -0.5 + nz * 0.72);
      b.set(xx, yy, (1 - best) * R < 1.1 ? [20, 9, 24] : shade(col, L, km * 0.8 * dark, kc * dark, (kw * 0.95 + 0.1) * 0.62 * dark, xx, yy, 8, 0.35));
    }
  };
  const legs = (i, dark) => { const kn = go(hip, pose.thigh[i], leg * 0.5), an = go(kn, pose.shin[i], leg * 0.45), toe = [an[0] + f * 0.05 * fat, an[1] + 0.012 * fat]; limb([[hip, kn, 0.052 * fat, 0.036 * fat], [kn, an, 0.036 * fat, 0.024 * fat]], trousers, dark); limb([[[an[0] - f * 0.008 * fat, an[1] + 0.008 * fat], toe, 0.022 * fat, 0.017 * fat]], shoes, dark); };
  const sh = go(neck, 0, 0.045 * H), arms = (i, dark) => { const el = go(sh, pose.arm[i], armL * 0.5), hn = go(el, pose.fore[i], armL * 0.45); limb([[el, hn, 0.02 * fat, 0.016 * fat], [hn, go(hn, pose.fore[i], 0.02 * fat), 0.02 * fat, 0.016 * fat]], look.skin, dark); limb([[sh, el, 0.034 * fat, 0.026 * fat], [el, [lerp(el[0], hn[0], 0.6), lerp(el[1], hn[1], 0.6)], 0.026 * fat, 0.024 * fat]], look.cloth, dark); return hn; };
  arms(1, 0.55); legs(1, 0.62);
  const S = headH / 300, top = [neck[0] + f * 0.006 * H, neck[1] - headH * lerp(0.42, 0.3, bb)];
  limb([[neck, top, 0.026 * fat, 0.022 * fat]], look.skin, 0.8);
  limb([[[hip[0], hip[1] - 0.01 * H], [neck[0], neck[1] + 0.055 * H], 0.062 * fat, 0.058 * fat]], look.cloth); legs(0, 1); if (skirt) limb([[[hip[0], hip[1] - 0.02 * H], [hip[0] + f * 0.01 * H, hip[1] + 0.2 * H], 0.062 * fat, 0.085 * fat]], look.cloth.map((v) => v * 0.75));
  person(b, { ...look, size: 1 }, L, t, { x: top[0] + f * 0.01 * H, y: top[1] - headH * 0.12, size: S, flip, body: false, face, rot, tear, keySide });
  const hand = arms(0, 1); return { hand, hip, neck, head: top };
}
