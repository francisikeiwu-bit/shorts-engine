// Title card covers for BrainXplain videos, drawn from the same scenes as the episodes.
// node pixel/cover.mjs <first|firstTiktok|years|adhd|trauma|life> out.png     (6 px per art pixel: 2160 x 3840 for Shorts and TikTok, 3840 x 2160 for `life`)
// Apps crop covers: everything that matters stays inside the middle 3:4 (art rows 80 to 560).
import { spawnSync } from 'node:child_process';
import { Buf, text, textW, tone, clamp, lerp, smooth, noise, fbm, bayer, hex } from './lib.mjs';
import { P } from './palette.mjs';
import { makeClub } from './club.mjs';
import { makeHeart } from './heart.mjs';
import { brain } from './avatar.mjs';
import { makeStudy } from './study.mjs';
import { makeCar } from './car.mjs';
import { person, headPoint, CAST } from './cast.mjs';

const SC = 6;
let W = 360, H = 640, c = new Buf(W, H);

/** Copy a scene into the cover, centred on scene point (cx, cy). */
function shot(src, cx, cy, z) {
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const i = (clamp(Math.floor(cy + (y - H / 2) / z), 0, src.h - 1) * src.w + clamp(Math.floor(cx + (x - W / 2) / z), 0, src.w - 1)) * 3;
    c.set(x, y, [src.d[i], src.d[i + 1], src.d[i + 2]]);
  }
}
/** Darken towards a colour, dithered so it stays pixel art. a(x, y) is the strength. */
function veil(col, a) { for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const v = clamp(a(x, y)), q = Math.floor(v * 10 + bayer(x, y)) / 10; if (q > 0) c.mix(x, y, col, Math.min(1, q)); } }

/** Title line: chunky letters with a lit face, a side and a thick dark edge. */
function title(str, y, k, rp, { x: X = null, side = Math.max(2, Math.round(k * 0.6)), edge = 3 } = {}) {
  const w = textW(str, k), x0 = X ?? Math.round((W - w) / 2), m = new Uint8Array(W * H), on = (x, y) => x >= 0 && y >= 0 && x < W && y < H && m[y * W + x];
  text({ rect: (x, y, w, h) => { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) m[(y + j) * W + x + i] = 1; } }, str, x0, y, null, k);
  for (let yy = y - edge; yy < y + 7 * k + side + edge; yy++) for (let x = x0 - edge; x < x0 + w + edge; x++) { let hit = false; for (let j = -edge - side; j <= edge && !hit; j++) for (let i = -edge; i <= edge && !hit; i++) hit = on(x + i, yy + j); if (hit) c.set(x, yy, P.dark); }
  for (let yy = y; yy < y + 7 * k + side; yy++) for (let x = x0; x < x0 + w; x++) {
    if (on(x, yy)) { const v = 1 - (yy - y) / (7 * k); c.set(x, yy, !on(x, yy - 1) ? rp[3] : tone(rp.slice(1), 0.25 + v * 0.6, x, yy, 1)); }
    else for (let s = 1; s <= side; s++) if (on(x, yy - s)) { c.set(x, yy, rp[0]); break; }
  }
}
/** Channel name, with the X in gold. */
function brand(y) {
  const s = 'BRAINXPLAIN', w = textW(s, 2), x = Math.round((W - w) / 2);
  c.rect(x - 9, y - 6, w + 18, 26, P.dark, 0.9); c.rect(x - 9, y + 20, w + 18, 2, P.amber);
  text(c, s, x, y, P.cream, 2); text(c, 'X', x + 60, y, P.amber, 2);
}
function strap(str, y, k, col) { const w = textW(str, k); c.rect((W - w) / 2 - 11, y - 8, w + 22, 7 * k + 16, P.dark); c.rect((W - w) / 2 - 8, y - 5, w + 16, 7 * k + 10, col); text(c, str, Math.round((W - w) / 2), y, P.dark, k); }

const CREAM = ['#8a4a5e', '#f0b98c', '#ffe2b4', '#fffaf0'].map(hex), SOFT = ['#5c4470', '#e6b48c', '#ffd9a4', '#fff2d8'].map(hex), ICE = ['#24508c', '#59a6dc', '#b4e6fa', '#ffffff'].map(hex), GOLD = ['#8a3c0c', '#ff9d1c', '#ffd45a', '#fffbdc'].map(hex), RED = ['#5e0a22', '#dd2f3c', '#ff7a5c', '#ffe0c4'].map(hex);

/** Swap bright specks for the middle tone around them. */
function calm(b, x0, y0, x1, y1, r) {
  const src = b.d.slice(), lum = (i) => src[i] * 0.3 + src[i + 1] * 0.55 + src[i + 2] * 0.15;
  for (let y = Math.max(0, y0 | 0); y <= Math.min(b.h - 1, y1); y++) for (let x = Math.max(0, x0 | 0); x <= Math.min(b.w - 1, x1); x++) {
    const near = []; for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) { const X = x + i, Y = y + j; if (X >= 0 && Y >= y0 && X < b.w && Y < b.h) near.push((Y * b.w + X) * 3); }
    near.sort((p, q) => lum(p) - lum(q)); const m = near[near.length >> 1], o = (y * b.w + x) * 3; if (lum(o) > lum(m) + 10) b.set(x, y, [src[m], src[m + 1], src[m + 2]]);
  }
}

/** The skull see-through and dopamine flooding forward. a: how strongly it shows; run: how far the dopamine has moved. */
function flood(s, club, pose, a = 1, run = 0) {
  const under = a < 1 ? s.d.slice() : null, KEY = [1, 2, 3], t = new Buf(180, 180);
  for (let i = 0; i < t.d.length; i += 3) t.d.set(KEY, i);
  const f = brain(t, { k: 1.02, stem: false }), O = [-62, -146]; // brain origin in head coordinates
  const inHead = (x, y) => club.point(pose, x * 1.0 + O[0], y * 1.0 + O[1]);
  const ca = Math.cos(pose.rot), sa = Math.sin(pose.rot);
  const [bx, by] = inHead(88, 78);
  for (let y = 0; y < s.h; y++) for (let x = 0; x < s.w; x++) {
    const dx = x - pose.x, dy = y - pose.y, u = dx * ca + dy * sa - O[0], v = -dx * sa + dy * ca - O[1], e = u > 0 && v > 0 && u < 179 && v < 179 ? f(u, v) : -99;
    if (e <= -13) continue;
    if (e > -1.6) { const i = ((v | 0) * 180 + (u | 0)) * 3; s.set(x, y, [t.d[i], t.d[i + 1], t.d[i + 2]]); } else if (e > -4.5) s.set(x, y, P.ice); else if (e > -10) s.mix(x, y, [16, 10, 44], 0.85); else s.set(x, y, P.glass[4]);
  }
  // dopamine: from deep in the brain forward to the front, then everywhere
  const N = [[112, 102], [70, 94], [34, 72]].map((p) => inHead(...p));
  const arc = (a, b, h) => { for (let q = -5; q <= 5; q++) for (let i = 0; i <= 90; i++) { const k = i / 90, x = lerp(a[0], b[0], k), y = lerp(a[1], b[1], k) + Math.sin(k * Math.PI) * (h + q * 1.6) + q * 0.7; s.set(Math.round(x), Math.round(y), P.dopamine[2 + ((i + q * 3 + 900 - run) % 9 < 3 ? 2 : (q & 1))]); if (i % 9 === 0 && q % 2 === 0) s.glow(x, y, 9, [255, 140, 20], 0.3, 3); } };
  s.glow(bx, by, 120, [255, 120, 10], 0.42, 7);
  arc(N[0], N[1], -7); arc(N[1], N[2], 9);
  for (let i = 0; i < 520; i++) { const a = noise(i * 5.3, 1) * 13 + run * 0.004 * (1 + (i % 3)), r = Math.sqrt(noise(i * 2.9, 4)) * 92, u = 80 + Math.cos(a) * r, v = 78 + Math.sin(a) * r * 0.7; if (f(u, v) < 3) continue; const [x, y] = inHead(u, v); s.rect(Math.round(x), Math.round(y), 2, 2, P.dopamine[3 + (i & 1)]); if (i % 3 === 0) s.glow(x, y, 7, [255, 150, 30], 0.5, 2); }
  N.forEach(([x, y], n) => { const r = [11, 13, 16][n]; s.glow(x, y, r * 3.2, [255, 150, 30], 0.8, 5); for (let i = 0; i < 14; i++) { const a = i * 2.4 + n, q = Math.sqrt(i / 14) * r, X = x + Math.cos(a) * q, Y = y + Math.sin(a) * q * 0.85; for (let j = -4; j <= 4; j++) for (let p = -4; p <= 4; p++) { const d = Math.hypot(p, j); if (d < 4.4) s.set(X + p, Y + j, d > 3.3 ? P.dopamine[1] : P.dopamine[p + j < 0 ? 4 : 3]); } } });
  if (under) for (let i = 0; i < under.length; i++) s.d[i] = under[i] + (s.d[i] - under[i]) * a;
}
/** The brain drawn over the driver's head, its amygdala ringing. a: how strongly it shows; ring: how far the rings have spread. */
let skull = null;
function alarm(s, car, a = 1, ring = 0) {
  if (!skull) { const t = new Buf(180, 180), f = brain(t, { k: 0.45, s: 1.4, stem: false }); skull = [t, new Float32Array(180 * 180).map((_, i) => f(i % 180, Math.floor(i / 180)))]; }
  const [t, e] = skull, RED = [255, 70, 30], [cx, cy] = car.point(38, -82).map(Math.round), [x, y] = [cx - 7, cy + 8], show = (X, Y, col) => (a >= 1 ? s.set(X, Y, col) : s.mix(X, Y, col, a));
  for (let n = 0; n < 4; n++) { const r = 50 + ((n * 16 + ring) % 64), near = clamp((114 - r) / 14) * clamp((r - 46) / 4); for (let q = 0; q < 900; q++) for (let w = 0; w < 2; w++) s.mix(cx + Math.cos(q / 900 * 6.2832) * r + w, cy + Math.sin(q / 900 * 6.2832) * r, [255, 96, 60], (0.95 - r / 125) * near * a); }
  for (let v = 0; v < 180; v++) for (let u = 0; u < 180; u++) { const d = e[v * 180 + u], X = cx + u - 90, Y = cy + v - 88; if (d <= -5) continue; if (d > -1.6) { const i = (v * 180 + u) * 3; show(X, Y, [t.d[i], t.d[i + 1] * 0.8, t.d[i + 2] * 0.85]); } else show(X, Y, d > -3 ? P.ice : [16, 10, 44]); }
  s.glow(x, y, 34, RED, a, 6); s.glow(x, y, 14, [255, 200, 90], 0.9 * a, 4);
  for (let j = -6; j <= 6; j++) for (let i = -8; i <= 8; i++) { const q = Math.hypot((i * 0.92 + j * 0.38) / 7.5, (-i * 0.38 + j * 0.92) / 5); if (q < 1) show(x + i, y + j, q > 0.78 ? [120, 12, 24] : q > 0.45 ? [255, 120, 60] : [255, 244, 210]); }
}

const make = {
  /** First-use cover for TikTok: a neutral title, nothing that looks like powder. */
  firstTiktok() { make.first(true); },
  /** The person at the peak, skull see-through: the reward pathway floods the brain with dopamine. */
  first(tiktok = false) {
    const club = makeClub(), pose = { x: 256, y: 470, rot: 0.06, high: true, collar: 1 };
    const s = club.draw(3.1, pose, { vivid: 1, beat: 1 }); flood(s, club, pose);
    if (tiktok) { // cheek glitter and counter flecks could pass for powder
      const [gx, gy] = club.point(pose, -46, -10); calm(s, gx - 36, gy - 24, gx + 36, gy + 24, 4); calm(s, 0, club.COUNTER + 3, s.w - 1, s.h - 1, 5);
    }
    shot(s, 238, 392, 1.12);
    veil([26, 6, 44], (x, y) => 0.92 * smooth(265, 140, y) + 0.8 * smooth(520, 640, y));
    brand(88); if (tiktok) { title('WHAT', 116, 4, CREAM); title('C*CAINE', 156, 7, ICE); title('DOES TO YOUR BRAIN', 220, 3, CREAM); }
    else { title('YOUR FIRST LINE OF', 124, 3, CREAM); title('C*CAINE', 156, 7, ICE); title('FROM THE INSIDE', 220, 3, CREAM); }
  },
  /** The heart years later: the main artery blocked, the muscle below it dying. */
  years() {
    const s = makeHeart().draw(0.32, { beat: 0, tight: 0.4, clot: 1, dead: 0.72, flow: 0.5 });
    shot(s, 236, 372, 1.12);
    veil([14, 5, 24], (x, y) => 0.95 * smooth(300, 170, y) + 0.85 * smooth(560, 640, y) + 0.5 * smooth(140, 240, Math.hypot(x - 180, (y - 390) * 0.8)));
    brand(88); title('WHAT YEARS OF', 122, 4, CREAM); title('C*CAINE', 162, 7, RED); title('DO TO YOUR BODY', 226, 3, CREAM);
  },
  /** The page is open, the phone wins. */
  adhd() {
    const s = makeStudy().draw(1.3, { page: 1, phone: 1, look: 1, reach: 1, face: 'smile', hour: 23.33 });
    shot(s, 219, 318, 1.25);
    veil([10, 14, 34], (x, y) => 0.94 * smooth(275, 180, y) + 0.8 * smooth(560, 640, y));
    brand(88); title("WHY YOU'VE READ", 122, 3, CREAM);
    title('THIS LINE', 152, 5, CREAM); title('6 TIMES', 198, 7, GOLD);
  },
  /** Headlights on a night road, and the alarm in her brain already ringing. */
  trauma() {
    const car = makeCar(), s = car.draw(3.7, { road: 3.7, rt: 3.7, beam: 0.86, brace: 1, wide: 1 }); alarm(s, car);
    shot(s, 212, 304, 1);
    veil([8, 8, 26], (x, y) => 0.93 * smooth(300, 190, y) + 0.75 * smooth(540, 640, y));
    brand(88); title('WHY YOUR BRAIN', 118, 4, CREAM); title('REPLAYS', 156, 5, CREAM); title('TRAUMA', 202, 8, ['#5e0a22', '#dd2f3c', '#ff7a5c', '#ffe0c4'].map(hex));
  },
  /** The sleep film: one girl asleep at every age of her life, under one moon, one quiet thread through every head. Widescreen. */
  life() {
    W = 640; H = 360; c = new Buf(W, H);
    const SKY = ['#0a0d2a', '#121742', '#1d2358', '#2e2f6c', '#4a3f7c', '#6e5486'].map(hex);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) c.set(x, y, tone(SKY, y / H * 0.95 + (fbm(x * 0.008, y * 0.02) - 0.5) * 0.16, x, y, 1));
    for (let i = 0; i < 110; i++) { const x = noise(i * 7.7, 2) * 760 - 60 | 0, y = noise(i * 3.3, 8) * 260 | 0; c.mix(x, y, [226, 230, 255], 0.35 + 0.6 * noise(i, 4)); if (i % 9 === 0) c.glow(x, y, 6, [130, 150, 240], 0.45, 2); }
    const [mx, my, mr] = [566, 62, 30]; c.glow(mx, my, 105, [110, 120, 210], 0.42, 9);
    for (let y = -mr; y <= mr; y++) for (let x = -mr; x <= mr; x++) if (Math.hypot(x, y) < mr) c.set(mx + x, my + y, tone(['#b9b2cc', '#d9d0dc', '#f2e8e0', '#fffaf0'].map(hex), 0.95 - Math.hypot(x + 8, y + 8) / 90 - (fbm(x * 0.09 + 5, y * 0.09) > 0.55 ? 0.3 : 0), x, y));
    const MOON = { amb: [0.12, 0.11, 0.2], key: [0.86, 0.74, 0.76], rim: [0.36, 0.42, 0.85], fill: [0.5, 0.46, 0.66] };
    const age = [[CAST.you(0.4), 50, 306, 0.47], [CAST.you(5), 150, 292, 0.5], [{ ...CAST.you(15, [0.62, 0.34, 0.5]), style: 'bun' }, 258, 282, 0.52], [CAST.you(28, [0.3, 0.46, 0.66]), 366, 274, 0.54], [CAST.you(52, [0.3, 0.5, 0.46]), 474, 276, 0.54], [CAST.you(80, [0.44, 0.36, 0.6]), 580, 282, 0.52]];
    const pose = ([l, x, y, size]) => ({ x, y, size: size / l.size, flip: true, face: 'calm', keySide: 1, rot: 0.03 }), pts = age.map((a) => headPoint(a[0], pose(a), 14, -78));
    for (const a of [...age].reverse()) person(c, { ...a[0], glasses: false }, MOON, 0, pose(a)); // youngest in front, so every face shows
    const dot = (n, k) => [lerp(pts[n][0], pts[n + 1][0], k), lerp(pts[n][1], pts[n + 1][1], k) - Math.sin(k * Math.PI) * 9];
    for (let n = 0; n < 5; n++) for (let i = 0; i <= 120; i++) { const [x, y] = dot(n, i / 120).map(Math.round); c.rect(x - 1, y - 1, 3, 3, P.dopamine[2]); c.set(x, y, P.dopamine[4]); if (i % 10 === 0) c.glow(x, y, 9, [255, 160, 60], 0.22, 3); }
    pts.forEach(([x, y]) => { c.glow(x, y, 28, [255, 160, 60], 0.6, 6); for (let j = -5; j <= 5; j++) for (let i = -5; i <= 5; i++) { const d = Math.hypot(i, j); if (d < 5.4) c.set(x + i, y + j, P.dopamine[d > 4 ? 2 : 4]); } });
    title('A WHOLE LIFE', 24, 6, CREAM, { x: 40 }); title('IN ONE BRAIN', 76, 6, SOFT, { x: 40 });
    text(c, 'A STORY TO FALL ASLEEP TO', 42, 132, P.dark, 2); text(c, 'A STORY TO FALL ASLEEP TO', 41, 131, hex('#cfd0ee'), 2);
  },
};
/** Draw with the cover helpers on see-through ground: painted over black and over white, the difference is the alpha. Returns { w, h, d, a }. */
export function layer(w, h, draw) {
  const keep = [W, H, c], pass = (v) => { W = w; H = h; c = new Buf(w, h); c.d.fill(v); draw(c); return c.d; };
  const lo = pass(0), hi = pass(255), a = new Float32Array(w * h), d = new Float32Array(w * h * 3); [W, H, c] = keep;
  for (let i = 0; i < a.length; i++) { a[i] = clamp(1 - (hi[i * 3 + 1] - lo[i * 3 + 1]) / 255); if (a[i] > 0.004) for (let j = 0; j < 3; j++) d[i * 3 + j] = Math.min(255, lo[i * 3 + j] / a[i]); }
  return { w, h, d, a };
}
export { alarm, flood, title, brand, CREAM, SOFT, ICE, GOLD, RED };
if (process.argv[1]?.endsWith('cover.mjs')) {
  const [kind, out] = process.argv.slice(2); make[kind]();
  const r = spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${W}x${H}`, '-i', '-', '-vf', `scale=${W * SC}:${H * SC}:flags=neighbor`, '-frames:v', '1', out], { input: Buffer.from(c.d) });
  if (r.status) throw new Error(String(r.stderr));
}
