// A patch of prefrontal cortex: a chain of pyramidal cells holding one thought, in a crowd of others that talk over it.
import { BEAT, Buf, sprite, curve, path, rng, noise, fbm, tone, clamp, lerp, smooth, TAU } from './lib.mjs';
import { P } from './palette.mjs';

export const W = 440, H = 740;
const CHAIN = [[62, 196], [142, 300], [232, 232], [318, 338], [232, 440], [330, 548]];
const CROWD = [[330, 150], [52, 372], [128, 470], [400, 236], [398, 440], [60, 560], [196, 580], [150, 130], [250, 96], [404, 610], [118, 668], [268, 676]];
const GOLD = ['#5a2a10', '#b8661c', '#ffb52e', '#ffe28a', '#fffbe0'], ROSE = ['#2a1244', '#5b2673', '#a63f9b', '#f06fc0', '#ffd0ee'];
const rgb = (l) => l.map((h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)));
const G = rgb(GOLD), Q = rgb(ROSE);
const SOMA = (rp) => sprite(47, 51, (x, y) => { const w = lerp(3.5, 17, clamp((y + 23) / 36)) * (y > 13 ? Math.sqrt(Math.max(0, 1 - ((y - 13) / 9) ** 2)) : 1), q = 1 - (x / w) ** 2; return y > -23 && w > 0.5 && q > 0 ? Math.sqrt(q) * 1.2 : 0; }, rp, { base: 0.5, gain: 1.7, cf: (x, y, v) => { const d = Math.hypot(x, y - 5); return d < 7 ? (d > 5.8 ? rp[0] : tone(P.nucleus, v + 0.1, x + 50 | 0, y + 50 | 0)) : null; } });

export function makeNetwork() {
  const still = new Buf(W, H), b = new Buf(W, H), R = rng(12), cells = [...CHAIN.map(([x, y]) => ({ x, y, on: 1 })), ...CROWD.map(([x, y]) => ({ x, y, on: 0 }))];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) still.set(x, y, tone([[9, 8, 24], [17, 14, 42], [29, 22, 62], [42, 30, 80]], 0.1 + fbm(x * 0.016, y * 0.016) * 0.85, x, y, 1));
  for (let i = 0; i < 240; i++) { let x = R() * W, y = R() * H, a = R() * TAU; for (let j = 0; j < 30 + R() * 60; j++) { a += (R() - 0.5) * 0.35; x += Math.cos(a); y += Math.sin(a); still.mix(x, y, [66, 52, 122], 0.45); } }
  const branch = (x, y, a, l, w, col) => { for (let i = 0; i < l; i++) { a += (R() - 0.5) * 0.22; x += Math.cos(a); y += Math.sin(a); const r = Math.max(0.5, w * (1 - i / l / 1.6)); for (let q = -r; q <= r; q++) for (let p = -r; p <= r; p++) if (p * p + q * q <= r * r + 0.3) still.set(Math.round(x + p), Math.round(y + q), col[p + q < 0 ? 2 : 1]); if (i % 4 === 1) { const s = i % 8 === 1 ? 1 : -1; still.rect(Math.round(x - Math.sin(a) * s * (r + 2)), Math.round(y + Math.cos(a) * s * (r + 2)), 2, 2, col[2]); } if (w > 1 && (i === Math.floor(l * 0.35) || i === Math.floor(l * 0.68))) branch(x, y, a + (i & 1 ? 0.7 : -0.7), l * 0.55, w * 0.62, col); } };
  for (const c of cells) { const col = c.on ? G : Q; branch(c.x, c.y - 18, -Math.PI / 2 + (R() - 0.5) * 0.4, 56, 2.6, col); for (const s of [-1, 1]) { branch(c.x + s * 11, c.y + 14, Math.PI / 2 - s * 1.05, 40, 2, col); branch(c.x + s * 9, c.y - 2, s > 0 ? -0.35 : Math.PI + 0.35, 26, 1.4, col); } }
  const wire = (p, q, k) => { const mx = (p.x + q.x) / 2 + (R() - 0.5) * 40, my = (p.y + q.y) / 2 + 26; const c = curve(path([[p.x, p.y + 20], [mx, my], [q.x + (R() - 0.5) * 8, q.y - 24]]), 260, k ? 3 : 2, W, H); return { c, p, q, k, ph: R() }; };
  const links = []; for (let i = 0; i < 5; i++) links.push(wire(cells[i], cells[i + 1], 1));
  for (let i = 6; i < cells.length; i++) for (let n = 0; n < 2; n++) links.push(wire(cells[i], cells[Math.floor(R() * 6)], 0)); for (let i = 6; i < cells.length; i++) links.push(wire(cells[i], cells[6 + ((i * 5 + 3) % 12)], 0));
  const lit = SOMA(G), other = SOMA(Q);

  /** tune 0..1: 0 = weak signal under loud noise, 1 = one clean chain in a quiet crowd. beat 0..1 */
  function draw(t, { tune = 0, beat = 0 } = {}) {
    b.copy(still); const loud = 1 - tune, step = t / BEAT;
    for (const { c, k, ph } of links) for (let i = 0; i < c.pts.length; i++) {
      const [x, y, s] = c.pts[i]; let a, col;
      if (k) { const f = ((s / c.len - step * (0.5 + 0.5 * tune) + 10) % 1 + 1) % 1, hit = Math.exp(-((Math.min(f, 1 - f) / 0.1) ** 2)), gap = loud > 0.4 && noise(i * 0.09, Math.floor(step) * 1.7 + ph * 9) < loud * 0.62; a = gap ? 0.2 : 0.55 + 0.45 * hit; col = G[gap ? 0 : hit > 0.5 ? 4 : hit > 0.15 ? 3 : 2]; if (hit > 0.75 && !gap && i % 5 === 0) b.glow(x, y, 9 + 5 * tune, [255, 170, 40], 0.4 + 0.3 * tune, 2); }
      else { const f = ((s / c.len - t * (0.7 + ph) + ph) % 1 + 1) % 1, hit = Math.exp(-((Math.min(f, 1 - f) / 0.07) ** 2)) * loud; a = 0.25 + 0.6 * hit; col = Q[hit > 0.5 ? 4 : hit > 0.15 ? 3 : 1]; if (hit > 0.75 && i % 7 === 0) b.glow(x, y, 8, [240, 90, 200], 0.4, 2); }
      b.mix(x, y, col, a); if (k) b.mix(x, y + 1, col, a * 0.8);
    }
    cells.forEach((c, i) => {
      if (c.on) { const f = Math.exp(-6 * ((((step - i * 0.5) % 2) + 2) % 2) / 2) * lerp(0.4, 1, tune), z = 34 + 22 * f; b.glow(c.x, c.y, z, [255, 160, 40], (0.25 + 0.55 * f) * (0.4 + 0.6 * tune), 4); b.blit(lit, c.x, c.y - 3 * f, { to: G[4], lit: 0.6 * f }); }
      else { const n = Math.pow(noise(t * 5 + i * 13, i), 3) * 2.2 * loud + beat * 0.5 * loud; b.glow(c.x, c.y, 32, [220, 70, 190], clamp(n) * 0.75, 4); b.blit(other, c.x + (loud > 0.5 ? Math.round(n) : 0), c.y, { to: tune > 0.5 ? [30, 18, 56] : Q[4], lit: tune > 0.5 ? 0.6 * tune : clamp(n) * 0.6 }); }
    });
    return b;
  }
  return { draw, CHAIN, CROWD };
}
