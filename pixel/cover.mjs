// Title card covers for BrainXplain videos, drawn from the same scenes as the episodes.
// node pixel/cover.mjs <first|years|adhd|life> out.png     (6 px per art pixel: 2160 x 3840 for Shorts and TikTok, 3840 x 2160 for `life`)
// Apps crop covers: everything that matters stays inside the middle 3:4 (art rows 80 to 560).
import { spawnSync } from 'node:child_process';
import { Buf, text, textW, tone, clamp, lerp, smooth, noise, bayer, hex } from './lib.mjs';
import { P } from './palette.mjs';
import { makeClub } from './club.mjs';
import { makeHeart } from './heart.mjs';
import { brain } from './avatar.mjs';
import { makeStudy } from './study.mjs';
import { person, headPoint, LOOK, LIGHT } from './people.mjs';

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

const CREAM = ['#8a4a5e', '#f0b98c', '#ffe2b4', '#fffaf0'].map(hex), ICE = ['#24508c', '#59a6dc', '#b4e6fa', '#ffffff'].map(hex), GOLD = ['#8a3c0c', '#ff9d1c', '#ffd45a', '#fffbdc'].map(hex), RED = ['#5e0a22', '#dd2f3c', '#ff7a5c', '#ffe0c4'].map(hex);

const make = {
  /** The person at the peak, skull see-through: the reward pathway floods the brain with dopamine. */
  first() {
    const club = makeClub(), pose = { x: 256, y: 470, rot: 0.06, high: true };
    const s = club.draw(3.1, pose, { vivid: 1, beat: 1 }), KEY = [1, 2, 3], t = new Buf(180, 180);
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
    const arc = (a, b, h) => { for (let q = -5; q <= 5; q++) for (let i = 0; i <= 90; i++) { const k = i / 90, x = lerp(a[0], b[0], k), y = lerp(a[1], b[1], k) + Math.sin(k * Math.PI) * (h + q * 1.6) + q * 0.7; s.set(Math.round(x), Math.round(y), P.dopamine[2 + ((i + q * 3) % 9 < 3 ? 2 : (q & 1))]); if (i % 9 === 0 && q % 2 === 0) s.glow(x, y, 9, [255, 140, 20], 0.3, 3); } };
    s.glow(bx, by, 120, [255, 120, 10], 0.42, 7);
    arc(N[0], N[1], -7); arc(N[1], N[2], 9);
    for (let i = 0; i < 520; i++) { const a = noise(i * 5.3, 1) * 13, r = Math.sqrt(noise(i * 2.9, 4)) * 92, u = 80 + Math.cos(a) * r, v = 78 + Math.sin(a) * r * 0.7; if (f(u, v) < 3) continue; const [x, y] = inHead(u, v); s.rect(Math.round(x), Math.round(y), 2, 2, P.dopamine[3 + (i & 1)]); if (i % 3 === 0) s.glow(x, y, 7, [255, 150, 30], 0.5, 2); }
    N.forEach(([x, y], n) => { const r = [11, 13, 16][n]; s.glow(x, y, r * 3.2, [255, 150, 30], 0.8, 5); for (let i = 0; i < 14; i++) { const a = i * 2.4 + n, q = Math.sqrt(i / 14) * r, X = x + Math.cos(a) * q, Y = y + Math.sin(a) * q * 0.85; for (let j = -4; j <= 4; j++) for (let p = -4; p <= 4; p++) { const d = Math.hypot(p, j); if (d < 4.4) s.set(X + p, Y + j, d > 3.3 ? P.dopamine[1] : P.dopamine[p + j < 0 ? 4 : 3]); } } });
    shot(s, 238, 392, 1.12);
    veil([26, 6, 44], (x, y) => 0.92 * smooth(265, 140, y) + 0.8 * smooth(520, 640, y));
    brand(88); title('YOUR FIRST LINE OF', 124, 3, CREAM); title('COCAINE', 156, 7, ICE); title('FROM THE INSIDE', 220, 3, CREAM);
  },
  /** The heart years later: the main artery blocked, the muscle below it dying. */
  years() {
    const s = makeHeart().draw(0.32, { beat: 0, tight: 0.4, clot: 1, dead: 0.72, flow: 0.5 });
    shot(s, 236, 372, 1.12);
    veil([14, 5, 24], (x, y) => 0.95 * smooth(300, 170, y) + 0.85 * smooth(560, 640, y) + 0.5 * smooth(140, 240, Math.hypot(x - 180, (y - 390) * 0.8)));
    brand(88); title('WHAT YEARS OF', 122, 4, CREAM); title('COCAINE', 162, 7, RED); title('DO TO YOUR BODY', 226, 3, CREAM);
  },
  /** The page is open, the phone wins. */
  adhd() {
    const s = makeStudy().draw(1.3, { page: 1, phone: 1, look: 1, reach: 1, face: 'smile', hour: 23.33 });
    shot(s, 219, 318, 1.25);
    veil([10, 14, 34], (x, y) => 0.94 * smooth(275, 180, y) + 0.8 * smooth(560, 640, y));
    brand(88); title("WHY YOU'VE READ", 122, 3, CREAM);
    title('THIS LINE', 152, 5, CREAM); title('6 TIMES', 198, 7, GOLD);
  },
  /** One person at every age, one gold thread running through every head. Widescreen. */
  life() {
    W = 640; H = 360; c = new Buf(W, H);
    const SKY = ['#ffd27a', '#ff9d5c', '#e8607a', '#8a3f9e', '#3c2f8c', '#141a4e'].map(hex);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const k = clamp(x / W + (y / H - 0.5) * 0.1) * 5, i = Math.min(4, Math.floor(k)), f = Math.floor((k - i) * 6 + bayer(x, y)) / 6; c.set(x, y, SKY[i].map((v, q) => lerp(v, SKY[i + 1][q], Math.min(1, f)))); }
    for (let i = 0; i < 46; i++) { const x = 400 + noise(i * 7.7, 2) * 330 | 0, y = noise(i * 3.3, 8) * 230 | 0; c.set(x, y, [230, 236, 255]); if (i % 6 === 0) c.glow(x, y, 6, [140, 160, 255], 0.5, 2); }
    const age = [[LOOK.child(1.4), 50, 312, 0.5, 'day'], [LOOK.child(5), 146, 298, 0.52, 'day'], [LOOK.child(13), 252, 284, 0.55, 'day'], [LOOK.you(30, [0.3, 0.5, 0.74]), 360, 274, 0.58, 'day'], [LOOK.you(54, [0.34, 0.56, 0.42]), 468, 276, 0.58, 'lamp'], [LOOK.you(80, [0.56, 0.3, 0.5]), 574, 284, 0.57, 'lamp']];
    const pose = ([l, x, y, size]) => ({ x, y, size: size / l.size, flip: true, face: 'rest', keySide: 1 }), pts = age.map((a) => headPoint(a[0], pose(a), 14, -78));
    for (const a of [...age].reverse()) person(c, a[0], LIGHT[a[4]], 0, pose(a)); // youngest in front, so every face shows
    for (let n = 0; n < 5; n++) for (let i = 0; i <= 120; i++) { const k = i / 120, x = lerp(pts[n][0], pts[n + 1][0], k), y = lerp(pts[n][1], pts[n + 1][1], k) - Math.sin(k * Math.PI) * 9; c.rect(Math.round(x) - 2, Math.round(y) - 2, 5, 5, P.dark, 0.5); }
    for (let n = 0; n < 5; n++) for (let i = 0; i <= 120; i++) { const k = i / 120, x = lerp(pts[n][0], pts[n + 1][0], k), y = lerp(pts[n][1], pts[n + 1][1], k) - Math.sin(k * Math.PI) * 9; c.rect(Math.round(x) - 1, Math.round(y) - 1, 3, 3, P.dopamine[i % 12 < 4 ? 4 : 3]); if (i % 12 === 0) c.glow(x, y, 9, [255, 150, 30], 0.3, 3); }
    pts.forEach(([x, y]) => { c.glow(x, y, 30, [255, 150, 30], 0.75, 5); for (let j = -7; j <= 7; j++) for (let i = -7; i <= 7; i++) { const d = Math.hypot(i, j); if (d < 7.4) c.set(x + i, y + j, d > 5.8 ? P.dopamine[1] : P.dopamine[i + j < 0 ? 4 : 3]); } });
    title('A WHOLE LIFE', 24, 7, CREAM); title('IN ONE BRAIN', 86, 7, GOLD);
  },
};
if (process.argv[1]?.endsWith('cover.mjs')) {
  const [kind, out] = process.argv.slice(2); make[kind]();
  const r = spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${W}x${H}`, '-i', '-', '-vf', `scale=${W * SC}:${H * SC}:flags=neighbor`, '-frames:v', '1', out], { input: Buffer.from(c.d) });
  if (r.status) throw new Error(String(r.stderr));
}
