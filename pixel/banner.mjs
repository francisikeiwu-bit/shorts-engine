// TikTok profile background for BrainXplain, made to sit behind the scan profile photo.
// node pixel/banner.mjs out.png     (1920 x 1080, 6 px per art pixel)
// The app lays the name and photo over the lower part, so the scan line and the nerve cells stay in the upper middle.
import { spawnSync } from 'node:child_process';
import { Buf, path, rng, noise, tone, clamp, lerp, smooth, bayer, hex } from './lib.mjs';
import { P } from './palette.mjs';

const W = 320, H = 180, SC = 6, b = new Buf(W, H), R = rng(23);

/** Winding folds: noise sharpened until it settles into ridges and grooves. */
function folds(s1, s2, seed) {
  let u = Float32Array.from({ length: W * H }, (_, i) => noise((i % W) * 0.4 + seed, Math.floor(i / W) * 0.4) - 0.5);
  const blur = (a, s) => {
    const r = Math.ceil(s * 2.4), k = []; let q = 0;
    for (let i = -r; i <= r; i++) { k.push(Math.exp((-i * i) / (2 * s * s))); q += k[k.length - 1]; }
    const pass = (src, dx, dy) => Float32Array.from(src, (_, p) => { const x = p % W, y = (p / W) | 0; let v = 0; for (let i = -r; i <= r; i++) v += k[i + r] * src[clamp(y + i * dy, 0, H - 1) * W + clamp(x + i * dx, 0, W - 1)]; return v / q; });
    return pass(pass(a, 1, 0), 0, 1);
  };
  for (let n = 0; n < 26; n++) { const a = blur(u, s1), c = blur(u, s2); u = a.map((v, i) => clamp((v - c[i]) * 9, -1, 1)); }
  return blur(u, 1.6);
}
const F = folds(3.6, 7.2, 9), h = (x, y) => 0.5 + 0.5 * F[clamp(y, 0, H - 1) * W + clamp(x, 0, W - 1)];
const cut = (y) => 150 - (y - 60) * 0.28;

// left of the scan line: living tissue; right of it: the same folds seen through
for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
  const e = h(x, y), v = 0.1 + e * 0.56 + (h(x + 1, y) - h(x - 1, y)) * 1.0 + (h(x, y + 1) - h(x, y - 1)) * 1.2 + (noise(x * 0.5, y * 0.5) - 0.5) * 0.08;
  b.set(x, y, x < cut(y) ? tone(P.brain, v, x, y, 0.6) : tone(P.glass, v * 0.62, x, y, 0.8));
}
// blood vessels creep over the tissue
const vessel = (pts, w0, w1) => { const g = path(pts), n = 500; for (let pass = 0; pass < 2; pass++) for (let i = 0; i <= n; i++) { const [x, y] = g(i / n), w = lerp(w0, w1, i / n) + (pass ? 0 : 1); for (let q = -w; q <= w; q++) for (let p = -w; p <= w; p++) if (Math.hypot(p, q) <= w && x + p < cut(y + q)) b.set(Math.round(x + p), Math.round(y + q), pass ? tone(P.wall, 0.6 - (p + q) * 0.13, x, y) : P.wall[0]); } };
vessel([[-4, 34], [26, 44], [52, 36], [84, 52], [112, 44], [160, 58]], 2.4, 1.2);
vessel([[52, 36], [66, 20], [92, 12], [108, -4]], 1.4, 0.7); vessel([[84, 52], [92, 74], [116, 88], [126, 110]], 1.4, 0.6); vessel([[26, 44], [30, 70], [18, 96]], 1.3, 0.6);

// nerve cells and the links between them
const cells = [];
for (let i = 0; i < 6000 && cells.length < 24; i++) { const y = 10 + R() * 150, x = cut(y) + 14 + R() * 170; if (x < W - 4 && cells.every((c) => Math.hypot(c[0] - x, c[1] - y) > 27)) cells.push([x, y, 2.6 + R() * 2.2]); }
const links = new Set();
cells.forEach((c, i) => cells.map((d, j) => [Math.hypot(c[0] - d[0], c[1] - d[1]), j]).sort((p, q) => p[0] - q[0]).slice(1, 4).forEach(([, j]) => links.add([Math.min(i, j), Math.max(i, j)].join())));
for (const l of links) {
  const [i, j] = l.split(',').map(Number), [ax, ay] = cells[i], [bx, by] = cells[j], k = (R() - 0.5) * 0.3, g = path([[ax, ay], [(ax + bx) / 2 + (by - ay) * k, (ay + by) / 2 - (bx - ax) * k], [bx, by]]), n = Math.ceil(Math.hypot(ax - bx, ay - by) * 1.5);
  for (let q = 0; q <= n; q++) { const [x, y] = g(q / n); if (x < cut(y)) continue; b.set(Math.round(x), Math.round(y) + 1, P.dopamine[0]); }
  for (let q = 0; q <= n; q++) { const [x, y] = g(q / n); if (x < cut(y)) continue; b.set(Math.round(x), Math.round(y), P.dopamine[q % 9 < 2 ? 3 : 2]); }
  const [sx, sy] = g(0.25 + R() * 0.5); b.glow(sx, sy, 6, [255, 170, 60], 0.7, 3); b.rect(Math.round(sx) - 1, Math.round(sy) - 1, 2, 2, P.dopamine[4]); // a signal on its way
}
for (const [x, y, r] of cells) {
  b.glow(x, y, r * 5, [255, 130, 20], 0.6, 5);
  for (let i = 0, a0 = R() * 6; i < 6; i++) { const a = a0 + i * 1.05 + (R() - 0.5) * 0.5, l = r * (2 + R() * 0.8); for (let q = 0; q < l; q++) { const X = Math.round(x + Math.cos(a) * q), Y = Math.round(y + Math.sin(a) * q); b.set(X, Y, P.dopamine[q > l * 0.7 ? 1 : 2]); if (q < l * 0.45) b.set(X + 1, Y, P.dopamine[2]); } }
  for (let j = -6; j <= 6; j++) for (let i = -6; i <= 6; i++) { const d = Math.hypot(i, j); if (d < r) b.set(Math.round(x) + i, Math.round(y) + j, d > r - 1 ? P.dopamine[1] : d < r * 0.45 ? [255, 255, 246] : P.dopamine[i + j < 0 ? 4 : 3]); }
}
// scan line, then a stepped fade to the photo's indigo so names and buttons stay readable
for (let y = 0; y < H; y++) { b.glow(cut(y), y, 11, [70, 180, 255], 0.13, 4); }
for (let y = 0; y < H; y++) b.rect(Math.round(cut(y)) - 1, y, 3, 1, [240, 255, 255]);
const deep = hex('#150c40');
for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const q = Math.floor((smooth(72, 165, y) * 0.9 + 0.12) * 12 + bayer(x, y)) / 12; b.mix(x, y, deep, Math.min(0.94, q)); }

const out = process.argv[2] || 'banner.png';
const r = spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${W}x${H}`, '-i', '-', '-vf', `scale=${W * SC}:${H * SC}:flags=neighbor`, '-frames:v', '1', out], { input: Buffer.from(b.d) });
if (r.status) throw new Error(String(r.stderr));
