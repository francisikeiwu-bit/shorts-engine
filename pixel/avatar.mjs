// Channel profile photo for BrainXplain: a brain, bold enough to read at 40 px inside a round crop.
// node pixel/avatar.mjs <x|head|scan> out.png     (writes 1080 x 1080, 6 px per art pixel)
import { spawnSync } from 'node:child_process';
import { Buf, polyField, capsule, curve, path, rng, noise, fbm, tone, clamp, lerp, hex } from './lib.mjs';
import { P } from './palette.mjs';
import { PROFILE, spline } from './club.mjs';

const N = 180, SC = 6;
const CEREBRUM = [[14, 88], [15, 70], [24, 53], [40, 40], [62, 32], [88, 29], [114, 33], [137, 44], [153, 60], [162, 80], [161, 97], [150, 108], [130, 112], [106, 110], [80, 106], [56, 108], [34, 108], [20, 101]];
const TEMPORAL = [[42, 101], [50, 91], [66, 87], [88, 84], [110, 79], [122, 82], [128, 94], [124, 108], [108, 119], [86, 126], [62, 126], [47, 117]];
const CEREBEL = [[108, 114], [124, 107], [146, 104], [156, 110], [154, 124], [142, 135], [124, 137], [111, 128]];

function folds(s1, s2, seed) {
  let u = Float32Array.from({ length: N * N }, (_, i) => noise((i % N) * 0.6 + seed, Math.floor(i / N) * 0.6) - 0.5);
  const blur = (a, s) => {
    const r = Math.ceil(s * 2.4), k = []; let q = 0;
    for (let i = -r; i <= r; i++) { k.push(Math.exp((-i * i) / (2 * s * s))); q += k[k.length - 1]; }
    const pass = (src, dx, dy) => Float32Array.from(src, (_, p) => { const x = p % N, y = (p / N) | 0; let v = 0; for (let i = -r; i <= r; i++) v += k[i + r] * src[clamp(y + i * dy, 0, N - 1) * N + clamp(x + i * dx, 0, N - 1)]; return v / q; });
    return pass(pass(a, 1, 0), 0, 1);
  };
  for (let n = 0; n < 24; n++) { const a = blur(u, s1), c = blur(u, s2); u = a.map((v, i) => clamp((v - c[i]) * 9, -1, 1)); }
  return blur(u, 1);
}

/** Side view of a brain, facing left, moved and scaled by (ox, oy, k). Returns a mask function. */
export function brain(b, { ox = 0, oy = 0, k = 1, rp = P.brain, stem = true, seed = 5, s = 2.3 } = {}) {
  const m = (p) => spline(p).map(([x, y]) => [(x - 90) * k + 90 + ox, (y - 90) * k + 90 + oy]);
  const cer = polyField(m(CEREBRUM), N, N, 2), tem = polyField(m(TEMPORAL), N, N, 2), cb = polyField(m(CEREBEL), N, N, 2);
  const F = folds(s, s * 2, seed), at = (x, y) => F[clamp(y | 0, 0, N - 1) * N + clamp(x | 0, 0, N - 1)];
  const q = (x, y) => [(x - 90) * k + 90 + ox, (y - 90) * k + 90 + oy], [ax, ay] = q(101, 112), [bx, by] = q(112, 152);
  const st = (x, y) => (stem ? -capsule(x, y, ax, ay, bx, by, 9 * k, 6 * k) : -999);
  const dome = (e, r) => Math.sqrt(1 - (1 - clamp(e / r)) ** 2);
  const lobe = (f) => (x, y) => dome(f(x, y), 8 * k) * (0.3 + 0.7 * (0.5 + 0.5 * at(x, y)));
  const cbh = (x, y) => dome(cb(x, y), 8 * k) * (0.55 + 0.45 * Math.sin((y - 0.0022 * (x - 132 * k - ox) ** 2 * 4) * 1.35 / Math.max(k, 0.8)));
  const paint = (f, h, r) => {
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const e = f(x, y); if (e <= -1.6) continue;
      if (e <= 0) { b.set(x, y, P.ink[0]); continue; }
      const v = 0.1 + h(x, y) * 0.55 + (h(x + 1, y) - h(x - 1, y)) * 0.55 + (h(x, y + 1) - h(x, y - 1)) * 0.65 + 0.16 * (1 - (y - oy) / 130);
      b.set(x, y, e < 1 ? r[1] : tone(r, v, x, y, 0.6));
    }
  };
  paint(st, (x, y) => dome(st(x, y), 8 * k), rp === P.brain ? P.whiteMatter : rp); paint(cb, cbh, rp); paint(cer, lobe(cer), rp); paint(tem, lobe(tem), rp);
  return (x, y) => Math.max(cer(x, y), tem(x, y), cb(x, y), st(x, y));
}

function backdrop(b, inner, outer, cx = 90, cy = 84) {
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const v = clamp(1.05 - Math.hypot(x - cx, y - cy) / 95) + (fbm(x * 0.04, y * 0.04) - 0.5) * 0.2;
    b.set(x, y, tone([outer, outer.map((c, i) => lerp(c, inner[i], 0.33)), outer.map((c, i) => lerp(c, inner[i], 0.66)), inner], v, x, y, 1));
  }
}
function rim(b, f, c, w = 3) { for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const e = f(x, y); if (e <= 0 && e > -w) b.set(x, y, c); } }

/** Glowing gold nerve cell shaped like the X in the name. */
export function nerveX(b, cx, cy, r) {
  const seg = [], limb = (pts, w0, w1) => { const g = path(pts), n = 10; for (let i = 0; i < n; i++) seg.push([...g(i / n), ...g((i + 1) / n), lerp(w0, w1, i / n), lerp(w0, w1, (i + 1) / n)]); };
  // four curved arms that taper and branch, each a little different, so it reads as a cell and as an X
  for (const [sx, sy, j] of [[-1, -1, 0.06], [1, -1, -0.05], [-1, 1, -0.06], [1, 1, 0.07]]) {
    const q = (u, v) => [cx + sx * r * u, cy + sy * r * v];
    limb([q(0, 0), q(0.5 + j, 0.5 - j), q(1, 1), q(1.38, 1.3 + j)], r * 0.25, r * 0.055);
    limb([q(0.82, 0.8), q(0.98, 1.12), q(0.94 + j, 1.42)], r * 0.12, r * 0.05);
    limb([q(0.62, 0.6), q(0.98, 0.7 + j), q(1.3, 0.62)], r * 0.11, r * 0.05);
  }
  const f = (x, y) => { let v = Math.min(...seg.map((s) => capsule(x, y, ...s))); return -Math.min(v, Math.hypot(x - cx, y - cy) - r * 0.42); };
  b.glow(cx, cy, r * 2, [255, 130, 20], 0.5, 6);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const e = f(x, y); if (e <= -2.6) continue;
    if (e <= 0) { b.set(x, y, P.ink[0]); continue; }
    const z = (X, Y) => Math.sqrt(1 - (1 - clamp(f(X, Y) / 6)) ** 2);
    b.set(x, y, tone(P.dopamine, 0.62 + (z(x + 1, y) - z(x - 1, y) + z(x, y + 1) - z(x, y - 1)) * 0.8 + z(x, y) * 0.12, x, y));
  }
  for (let y = -4; y <= 4; y++) for (let x = -4; x <= 4; x++) if (Math.hypot(x, y) < 4.3) b.set(cx + x, cy + y, Math.hypot(x, y) > 3.2 ? P.dopamine[1] : [255, 255, 246]);
}

const make = {
  x(b) {
    backdrop(b, hex('#6a45e0'), hex('#1c1156'));
    const f = brain(b, { oy: 6, k: 1.0 }); rim(b, f, P.ice, 2.6); nerveX(b, 88, 76, 27);
  },
  head(b) {
    backdrop(b, hex('#ffb52e'), hex('#d8541c'), 90, 80);
    const k = 0.5, pts = spline(PROFILE).map(([x, y]) => [(x - 14) * k + 92, y * k + 104]), h = polyField(pts, N, N, 2);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const e = h(x, y); if (e > 0) b.set(x, y, tone([...P.ink, hex('#3b2a6b')], 0.3 + (x / N) * 0.3 + (noise(x * 0.3, y * 0.3) - 0.5) * 0.15, x, y)); }
    rim(b, h, P.cream, 2.4);
    const f = brain(b, { ox: 3, oy: -23, k: 0.7, s: 1.9 }); rim(b, f, P.ice, 1.6);
  },
  scan(b) {
    backdrop(b, hex('#6a45e0'), hex('#1c1156'));
    const o = { oy: 6, k: 1.0 }, f = brain(b, o), c = new Buf(N, N); c.copy(b);
    brain(c, { ...o, rp: P.glass });
    const R = rng(11), pt = []; for (let i = 0; i < 900 && pt.length < 26; i++) { const p = [90 + R() * 74, 34 + R() * 100]; if (f(...p) > 7 && pt.every((q) => Math.hypot(q[0] - p[0], q[1] - p[1]) > 13)) pt.push(p); }
    for (const p of pt) for (const q of [...pt].sort((u, v) => Math.hypot(u[0] - p[0], u[1] - p[1]) - Math.hypot(v[0] - p[0], v[1] - p[1])).slice(1, 4)) { c.line(...p, ...q, P.dopamine[2]); c.line(p[0], p[1] + 1, q[0], q[1] + 1, P.dopamine[1]); }
    for (const [x, y] of pt) { c.glow(x, y, 9, [255, 140, 30], 0.7, 4); for (let j = -3; j <= 3; j++) for (let i = -3; i <= 3; i++) if (Math.hypot(i, j) < 3.3) c.set(x + i, y + j, P.dopamine[Math.hypot(i, j) > 2.4 ? 2 : 4]); }
    const cut = (y) => 96 - (y - 90) * 0.28;
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) if (x > cut(y)) b.set(x, y, c.d.slice((y * N + x) * 3, (y * N + x) * 3 + 3));
    rim(b, f, P.ice, 2.6);
    for (let y = 14; y < 166; y++) { b.glow(cut(y), y, 5, [90, 200, 255], 0.22, 3); b.rect(Math.round(cut(y)) - 1, y, 3, 1, [240, 255, 255]); }
  },
};

if (process.argv[1]?.endsWith('avatar.mjs')) {
  const [kind = 'x', out = 'avatar.png'] = process.argv.slice(2);
  const b = new Buf(N, N); make[kind](b);
  const r = spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${N}x${N}`, '-i', '-', '-vf', `scale=${N * SC}:${N * SC}:flags=neighbor`, '-frames:v', '1', out], { input: Buffer.from(b.d) });
  if (r.status) throw new Error(String(r.stderr));
}
