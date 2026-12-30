// TikTok profile background for BrainXplain, made to sit behind the scan profile photo.
// node pixel/banner.mjs out.png [seconds]     one still (1920 x 1080, 6 px per art pixel)
// node pixel/banner.mjs out.mp4                a seamless 6 second loop
// The app lays the name and photo over the lower part, so the scan line and the nerve cells stay in the upper middle.
import { spawn } from 'node:child_process';
import { once } from 'node:events';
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


// Everything below repeats exactly every LOOP seconds, so the video has no visible join.
const LOOP = 6, FPS = 30, turn = (Math.PI * 2) / LOOP;
const sweep = (t) => 92 * Math.sin(t * turn); // the scan line travels right, then left, and passes the still's position at t = 0
const pulse = (s, t, len, n) => { const f = (((s / len - (t * n) / LOOP) % 1) + 1) % 1, d = Math.min(f, 1 - f); return Math.exp(-((d / 0.13) ** 2)); };
const HOME = (y) => 150 - (y - 60) * 0.28;

// shading of the folds, worked out once
const V = new Float32Array(W * H);
for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) V[y * W + x] = 0.1 + h(x, y) * 0.56 + (h(x + 1, y) - h(x - 1, y)) * 1.0 + (h(x, y + 1) - h(x, y - 1)) * 1.2 + (noise(x * 0.5, y * 0.5) - 0.5) * 0.08;

// blood vessels creep over the whole tissue
const VESSELS = [
  [[[-4, 34], [26, 44], [52, 36], [84, 52], [112, 44], [160, 58], [204, 46], [246, 60], [284, 48], [326, 62]], 2.4, 1.5],
  [[[52, 36], [66, 20], [92, 12], [108, -4]], 1.4, 0.7], [[[84, 52], [92, 74], [116, 88], [126, 110]], 1.4, 0.6], [[[26, 44], [30, 70], [18, 96]], 1.3, 0.6],
  [[[204, 46], [216, 28], [242, 20], [256, -4]], 1.4, 0.7], [[[246, 60], [250, 84], [274, 98], [280, 124]], 1.4, 0.6], [[[160, 58], [168, 82], [156, 108]], 1.2, 0.6],
].map(([pts, w0, w1], v) => { const g = path(pts), n = 700, q = []; for (let i = 0; i <= n; i++) q.push([...g(i / n), lerp(w0, w1, i / n)]); return { q, off: v * 0.17 }; });

// nerve cells and links: first the ones in the still, then the rest of the field
const cells = [], far = (x, y) => cells.every((c) => Math.hypot(c[0] - x, c[1] - y) > 27);
for (let i = 0; i < 6000 && cells.length < 24; i++) { const y = 10 + R() * 150, x = HOME(y) + 14 + R() * 170; if (x < W - 4 && far(x, y)) cells.push([x, y, 2.6 + R() * 2.2]); }
for (let i = 0; i < 6000; i++) { const y = 10 + R() * 150, x = 6 + R() * 150; if (x < HOME(y) + 14 && far(x, y)) cells.push([x, y, 2.6 + R() * 2.2]); }
const seen = new Set();
cells.forEach((c, i) => cells.map((d, j) => [Math.hypot(c[0] - d[0], c[1] - d[1]), j]).sort((p, q) => p[0] - q[0]).slice(1, 4).forEach(([, j]) => seen.add([Math.min(i, j), Math.max(i, j)].join())));
const links = [...seen].map((l) => {
  const [i, j] = l.split(',').map(Number), [ax, ay] = cells[i], [bx, by] = cells[j], k = (R() - 0.5) * 0.3, g = path([[ax, ay], [(ax + bx) / 2 + (by - ay) * k, (ay + by) / 2 - (bx - ax) * k], [bx, by]]);
  return { g, n: Math.ceil(Math.hypot(ax - bx, ay - by) * 1.5), at: R(), dir: R() < 0.5 ? -1 : 1, speed: 3 + Math.floor(R() * 3), to: [i, j] };
});
const arms = cells.map(([, , r]) => { const a0 = R() * 6; return Array.from({ length: 6 }, (_, i) => [a0 + i * 1.05 + (R() - 0.5) * 0.5, r * (2 + R() * 0.8)]); });
const deep = hex('#150c40'), veil = new Float32Array(W * H);
for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) veil[y * W + x] = Math.min(0.94, Math.floor((smooth(72, 165, y) * 0.9 + 0.12) * 12 + bayer(x, y)) / 12);
const net = new Buf(W, H);

function frame(t) {
  const dx = sweep(t), cut = (y) => HOME(y) + dx;
  // living tissue, with a soft swell of light rolling through it
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const v = V[y * W + x]; b.set(x, y, tone(P.brain, v + 0.09 * pulse(x + y * 0.6, t, 160, 6), x, y, 0.6)); }
  for (const { q, off } of VESSELS) for (let pass = 0; pass < 2; pass++) q.forEach(([x, y, w0], i) => {
    const hit = pulse(i * 0.5 + off * 100, t, 120, 6), w = w0 * (1 + 0.45 * hit) + (pass ? 0 : 1);
    for (let k = -Math.ceil(w); k <= w; k++) for (let p = -Math.ceil(w); p <= w; p++) if (Math.hypot(p, k) <= w) b.set(Math.round(x + p), Math.round(y + k), pass ? tone(P.wall, 0.58 - (p + k) * 0.13 + 0.25 * hit, x, y) : P.wall[0]);
  });
  // the same place seen through: cold glass folds and the network inside
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) net.set(x, y, tone(P.glass, V[y * W + x] * 0.62, x, y, 0.8));
  const spark = cells.map(() => 0), sparks = [];
  for (const l of links) {
    for (let q = 0; q <= l.n; q++) { const [x, y] = l.g(q / l.n); net.set(Math.round(x), Math.round(y) + 1, P.dopamine[0]); }
    for (let q = 0; q <= l.n; q++) { const [x, y] = l.g(q / l.n); net.set(Math.round(x), Math.round(y), P.dopamine[q % 9 < 2 ? 3 : 2]); }
    const k = (l.at + (t * l.speed) / LOOP) % 1, e = l.dir > 0 ? k : 1 - k; // a signal on its way; the cell it reaches flashes
    sparks.push([l.g(e), l.g(clamp(e - 0.07 * l.dir)), l.g(clamp(e - 0.14 * l.dir))]);
    const end = l.dir > 0 ? l.to[1] : l.to[0]; spark[end] = Math.max(spark[end], k > 0.94 ? (k - 0.94) / 0.06 : k < 0.22 ? 1 - k / 0.22 : 0);
  }
  cells.forEach(([x, y, r0], c) => {
    const f = spark[c], r = r0 + f * 1.1; net.glow(x, y, r * (4.6 + 2 * f), [255, 130, 20], 0.5 + 0.4 * f, 5);
    for (const [a, l] of arms[c]) for (let q = 0; q < l; q++) { const X = Math.round(x + Math.cos(a) * q), Y = Math.round(y + Math.sin(a) * q); net.set(X, Y, P.dopamine[q > l * 0.7 ? 1 : f > 0.4 ? 3 : 2]); if (q < l * 0.45) net.set(X + 1, Y, P.dopamine[2]); }
    for (let j = -7; j <= 7; j++) for (let i = -7; i <= 7; i++) { const d = Math.hypot(i, j); if (d < r) net.set(Math.round(x) + i, Math.round(y) + j, d > r - 1 ? P.dopamine[1] : d < r * (0.45 + 0.3 * f) ? [255, 255, 246] : P.dopamine[i + j < 0 ? 4 : 3]); }
  });
  for (const [[x, y], [x1, y1], [x2, y2]] of sparks) { net.glow(x, y, 7, [255, 170, 60], 0.8, 3); net.rect(Math.round(x2), Math.round(y2), 1, 1, P.dopamine[3]); net.rect(Math.round(x1), Math.round(y1), 2, 1, P.dopamine[4]); net.rect(Math.round(x) - 1, Math.round(y) - 1, 3, 3, P.dopamine[4]); }
  for (let y = 0; y < H; y++) { const x0 = Math.max(0, Math.round(cut(y))), i = (y * W + x0) * 3, e = (y + 1) * W * 3; if (x0 < W) b.d.set(net.d.subarray(i, e), i); }
  // scan line, then a stepped fade to the photo's indigo so names and buttons stay readable
  for (let y = 0; y < H; y++) b.glow(cut(y), y, 11, [70, 180, 255], 0.1, 4);
  for (let y = 0; y < H; y++) b.rect(Math.round(cut(y)) - 1, y, 3, 1, [240, 255, 255]);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) b.mix(x, y, deep, veil[y * W + x]);
  return Buffer.from(b.d);
}

const out = process.argv[2] || 'banner.png', film = out.endsWith('.mp4');
const raw = ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${W}x${H}`, '-r', String(FPS), '-i', '-'], big = ['-vf', `scale=${W * SC}:${H * SC}:flags=neighbor`];
const ff = spawn('ffmpeg', film ? [...raw, '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', ...big, '-shortest', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-movflags', '+faststart', out] : [...raw, ...big, '-frames:v', '1', out], { stdio: ['pipe', 'inherit', 'inherit'] });
for (let i = 0, n = film ? LOOP * FPS : 1; i < n; i++) if (!ff.stdin.write(frame(film ? i / FPS : Number(process.argv[3] || 0)))) await once(ff.stdin, 'drain');
ff.stdin.end();
const [code] = await once(ff, 'close'); if (code) throw new Error(`ffmpeg ${code}`);
