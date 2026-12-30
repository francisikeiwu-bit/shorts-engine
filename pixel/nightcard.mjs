// Moving title card for the hour-long sleep film: its cover over the film's own opening sea, dissolving into the film's first frame.
// node pixel/nightcard.mjs out.mp4 | node pixel/nightcard.mjs --still 0,5,9.9 prefix      1920 x 1080, 24 fps, 10 s, silent
import './wide.mjs';
import { spawn } from 'node:child_process';
import { Buf, clamp, lerp, smooth, noise, text } from './lib.mjs';
import { P } from './palette.mjs';
import * as Set from './sets.mjs';
import { person, headPoint, CAST } from './cast.mjs';
import { layer, title, CREAM, SOFT } from './cover.mjs';
import { LW, LH, OW, OH, S, out, cam, project } from './stage.mjs';

const FPS = 24, DUR = 10, FADE = 2.4, FILM = 17; // FILM: seconds of the film's opening shot, whose camera this one leads into
const RB = new Buf(Set.W, Set.H), MOON = { amb: [0.1, 0.1, 0.19], key: [0.74, 0.66, 0.72], rim: [0.36, 0.42, 0.85], fill: [0.44, 0.42, 0.62] };
const AGES = [[CAST.you(0.4), 50, 316, 0.47], [CAST.you(5), 150, 302, 0.5], [{ ...CAST.you(15, [0.62, 0.34, 0.5]), style: 'bun' }, 258, 292, 0.52], [CAST.you(28, [0.3, 0.46, 0.66]), 366, 284, 0.54], [CAST.you(52, [0.3, 0.5, 0.46]), 474, 286, 0.54], [CAST.you(80, [0.44, 0.36, 0.6]), 580, 292, 0.52]];
const pose = ([l, x, y, size]) => ({ x, y, size: size / l.size, flip: true, face: 'calm', keySide: 1, rot: 0.03 });
const box = (l) => { let x0 = LW, x1 = 0, y0 = LH, y1 = 0; for (let y = 0; y < LH; y++) for (let x = 0; x < LW; x++) if (l.a[y * LW + x] > 0) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } return Object.assign(l, { x0, x1, y0, y1 }); };
const heads = AGES.map((a) => box(layer(LW, LH, (c) => person(c, { ...a[0], glasses: false }, MOON, 0, pose(a))))), pts = AGES.map((a) => headPoint(a[0], pose(a), 14, -78));
const words = box(layer(LW, LH, (c) => {
  title('A WHOLE LIFE', 28, 5, CREAM, { x: 36 }); title('IN ONE BRAIN', 72, 5, SOFT, { x: 36 });
  text(c, 'A STORY TO FALL ASLEEP TO', 38, 119, P.dark, 2); text(c, 'A STORY TO FALL ASLEEP TO', 37, 118, [190, 192, 224], 2);
}));

/** Lay a see-through layer on the picture, dy real pixels lower, at strength g. The bottom row is stretched so breathing never opens a gap. */
function lay(l, dy, g) {
  if (g <= 0.003) return; const o = out.d;
  for (let Y = Math.max(0, l.y0 * S + dy); Y < Math.min(OH, (l.y1 + 1) * S + dy + 12); Y++) {
    const y = Math.floor((Y - dy) / S), yy = y > l.y1 ? (l.y1 >= LH - 1 ? l.y1 : -1) : y; if (yy < 0) continue;
    for (let X = l.x0 * S; X < (l.x1 + 1) * S; X++) { const i = yy * LW + Math.floor(X / S), a = l.a[i] * g; if (a <= 0) continue; const q = (Y * OW + X) * 3; for (let j = 0; j < 3; j++) o[q + j] += (l.d[i * 3 + j] - o[q + j]) * a; }
  }
}
const breath = (n, t) => Math.round(3.4 * (0.5 - 0.5 * Math.cos((t / 5) * Math.PI * 2 - n * 0.7))); // one breath every 5 s
/** Soft light, smooth rather than stepped. */
function halo(x, y, r, col, a) { for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) { const d = 1 - Math.hypot(i, j) / r; if (d > 0) out.mix(Math.round(x + i), Math.round(y + j), col, a * d * d); } }

const bare = new Float32Array(out.d.length);
export function frame(t) {
  const u = t - DUR; // film time: 0 is the film's first frame
  Set.sea(RB, u, { night: 1 }); project(RB, cam([[-FADE, 380, 200, 1.0], [FILM + FADE, 380, 200, 1.12]], Math.max(u, -FADE), RB.w, RB.h), u * 0.5, { sway: 0 });
  for (let i = 0; i < out.d.length; i += 3) { out.d[i] *= 0.94; out.d[i + 1] *= 0.94 * 0.98; out.d[i + 2] *= 0.94 * 0.98; }
  const fade = 1 - smooth(6.6, 9.8, t), g = 1; if (fade <= 0) return; if (fade < 1) bare.set(out.d);
  const at = pts.map(([x, y], n) => [x * S, y * S + breath(n, t)]);
  for (let n = 5; n >= 0; n--) lay(heads[n], breath(n, t), g);
  const dot = (q) => { const n = Math.min(4, Math.floor(q)), k = q - n; return [lerp(at[n][0], at[n + 1][0], k), lerp(at[n][1], at[n + 1][1], k) - Math.sin(k * Math.PI) * 9 * S]; };
  const q = -0.6 + 6.4 * (t / 9), lit = (p) => Math.exp(-(((p - q) / 0.42) ** 2)); // the light of one life, passing slowly from the newborn to the old woman
  const cell = new Map(); for (let i = 0; i <= 900; i++) { const p = i / 180, [x, y] = dot(p); cell.set(`${Math.round(x / S)},${Math.round(y / S)}`, p); }
  for (const [k, p] of cell) { const [x, y] = k.split(',').map(Number); out.rect((x - 1) * S, (y - 1) * S, 9, 9, P.dopamine[1], 0.55 * g); }
  for (const [k, p] of cell) { const [x, y] = k.split(',').map(Number); out.rect(x * S, y * S, S, S, P.dopamine[4], (0.5 + 0.5 * lit(p)) * g); }
  at.forEach(([x, y], n) => { const l = lit(n); halo(x, y, 96, [255, 160, 60], (0.3 + 0.4 * l) * g); const X = Math.round(x / S), Y = Math.round(y / S); for (let j = -4; j <= 4; j++) for (let i = -4; i <= 4; i++) { const d = Math.hypot(i, j); if (d < 4.5) out.rect((X + i) * S, (Y + j) * S, S, S, P.dopamine[d > 3.2 ? 2 : 4], (0.7 + 0.3 * l) * g); } });
  if (q > 0 && q < 5) { const [x, y] = dot(q); halo(x, y, 80, [255, 180, 90], 0.5 * g); }
  lay(words, 0, 1);
  if (fade < 1) for (let i = 0; i < bare.length; i++) out.d[i] = bare[i] + (out.d[i] - bare[i]) * fade; // everything leaves as one picture
}
const [mode, list, pre] = process.argv.slice(2), ff = (a) => spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${OW}x${OH}`, '-r', `${FPS}`, '-i', '-', ...a], { stdio: ['pipe', 'inherit', 'inherit'] });
if (mode === '--still') for (const s of list.split(',').map(Number)) { const p = ff(['-frames:v', '1', `${pre}${s}.png`]); frame(s); p.stdin.end(Buffer.from(out.d)); await new Promise((r) => p.on('close', r)); }
else if (process.argv[1]?.endsWith('nightcard.mjs')) {
  const p = ff(['-c:v', 'libx264', '-preset', 'slow', '-crf', '10', '-vf', 'scale=out_color_matrix=bt709', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', mode]);
  for (let f = 0; f < DUR * FPS; f++) { frame(f / FPS); if (!p.stdin.write(Buffer.from(out.d))) await new Promise((r) => p.stdin.once('drain', r)); } p.stdin.end(); await new Promise((r) => p.on('close', r));
}
