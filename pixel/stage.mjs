// Camera, labels, time stamps and video output shared by every episode.
import { spawn } from 'node:child_process';
import { Buf, clamp, lerp, smooth, text, textW } from './lib.mjs';
import { P } from './palette.mjs';

const WIDE = !!globalThis.WIDE; // set by wide.mjs for long-form videos
// Tall phones crop the sides of a 9:16 video, so shorts are drawn on a canvas BX x BY art pixels bigger on every side and scaled to 1080 x 1920:
// the picture and labels (laid out in LW x LH) sit inside the crop, and the scene carries on to the edge.
export const FPS = 30, S = 3, BX = WIDE ? 0 : 18, BY = WIDE ? 0 : 32, LW = WIDE ? 640 : 360, LH = WIDE ? 360 : 640, OW = (LW + 2 * BX) * S, OH = (LH + 2 * BY) * S;
/** Video filter from the canvas to the finished size. */
export const FIT = WIDE ? '' : 'scale=1080:1920:flags=area:out_color_matrix=bt709';
export const out = new Buf(OW, OH);

/** Camera keys: [time, x, y, zoom], eased between keys and kept inside a w x h scene. */
export function cam(keys, t, w = 440, h = 740) {
  let i = 0; while (i < keys.length - 2 && t > keys[i + 1][0]) i++;
  const [a, b] = [keys[i], keys[i + 1]], k = smooth(a[0], b[0], t), z = Math.exp(lerp(Math.log(a[3]), Math.log(b[3]), k)) * (1 + rig.pump), hw = OW / S / 2 / z, hh = OH / S / 2 / z;
  return { x: clamp(lerp(a[1], b[1], k), Math.min(w / 2, hw + 3), Math.max(w / 2, w - hw - 3)), y: clamp(lerp(a[2], b[2], k), Math.min(h / 2, hh + 4), Math.max(h / 2, h - hh - 4)), z };
}
/** Beat punch: the frame sets this and every camera leans in with it. */
export const rig = { pump: 0, bulge: 0, stamp: null }; // bulge swells the middle of the picture like a chest
/** Looping title card (loopcard.mjs sets it). k: how much of the cover is showing; shift: seconds the card adds after the last frame; x, y, z: the cover's framing. */
export const card = { k: 0, shift: 0, x: 0, y: 0, z: 1, paint: null };
export const lean = (c) => (card.k > 0 ? { x: lerp(c.x, card.x, card.k), y: lerp(c.y, card.y, card.k), z: Math.exp(lerp(Math.log(c.z), Math.log(card.z), card.k)) } : c);
export const toScreen = (c, x, y) => [(x - c.x) * c.z + LW / 2, (y - c.y) * c.z + LH / 2];

/** Enlarge a scene with sharp pixels; tissue breathes by whole pixels. Only columns x0..x1 are written. */
const swell = (d) => 1 - rig.bulge * Math.exp(-((d / 150) ** 2));
export function project(src, c, t, { x0 = 0, x1 = OW, sway = 1.4 } = {}) {
  const k = c.z * S, d = out.d, s = src.d, xs = new Int32Array(OW), dy = new Float32Array(OW);
  for (let x = x0; x < x1; x++) { const o = (x - OW / 2 + 0.5) / k, w = Math.floor(o * swell(o * c.z) + c.x); xs[x] = clamp(w, 0, src.w - 1); dy[x] = sway * Math.sin(w * 0.021 + t * 1.9); }
  for (let y = 0; y < OH; y++) {
    const o = (y - OH / 2 + 0.5) / k, wy = o * swell(o * c.z * 0.8) + c.y;
    for (let x = x0; x < x1; x++) { const i = (clamp(Math.floor(wy + dy[x]), 0, src.h - 1) * src.w + xs[x]) * 3, o = (y * OW + x) * 3; d[o] = s[i]; d[o + 1] = s[i + 1]; d[o + 2] = s[i + 2]; }
  }
}
/** Split-open wipe: draws the next scene from the centre outwards with bright edges. k runs 0..1. */
export function wipe(k, drawNext) {
  const hw = Math.round((OW / 2) * k); drawNext({ x0: OW / 2 - hw, x1: OW / 2 + hw });
  if (hw < OW / 2 - 6) for (const x of [OW / 2 - hw - 6, OW / 2 + hw]) { out.rect(x - 9, 0, 24, OH, P.ice, 0.3); out.rect(x, 0, 6, OH, P.cream); }
}

/** Round opening at [cx, cy] of the picture on out. inside: the next scene grows inside the circle; otherwise the old scene shrinks into it. k runs 0..1. */
const kept = new Buf(OW, OH);
export function iris(k, [cx, cy], inside, drawNext) {
  kept.d.set(out.d); drawNext({ x0: 0, x1: OW }); const X = (cx + BX) * S, Y = (cy + BY) * S, far = Math.hypot(Math.max(X, OW - X), Math.max(Y, OH - Y)) + 12, r = far * (inside ? k ** 1.6 : (1 - k) ** 1.6), q = 6; // edge in blocks, so it is as pixelated as the picture
  for (let y = 0; y < OH; y++) { const dy = (Math.floor(y / q) + 0.5) * q - Y; for (let x = 0; x < OW; x += q) { const d = Math.hypot((x / q + 0.5) * q - X, dy); if (Math.abs(d - r) < 5) { for (let i = x; i < Math.min(OW, x + q); i++) out.d.set(P.cream, (y * OW + i) * 3); continue; } if ((d < r) === inside) continue; const a = (y * OW + x) * 3, b = (y * OW + Math.min(OW, x + q)) * 3; out.d.set(kept.d.subarray(a, b), a); } }
}
export const hud = { rect: (x, y, w, h, c, a = 1) => out.rect(Math.round((x + BX) * S), Math.round((y + BY) * S), Math.round(w * S), Math.round(h * S), c, a) };
export const small = { rect: (x, y, w, h, c) => out.rect(x + BX * S, y + BY * S, w, h, c) }; // glyph pixels of 4 device pixels
function hline(x0, y0, x1, y1, c) { const n = Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), 1)); for (let i = 0; i <= n; i++) hud.rect(Math.round(lerp(x0, x1, i / n)) + 1, Math.round(lerp(y0, y1, i / n)) + 1, 1, 1, P.dark, 0.7); for (let i = 0; i <= n; i++) hud.rect(Math.round(lerp(x0, x1, i / n)), Math.round(lerp(y0, y1, i / n)), 1, 1, c); }

export function stamp(t, from, str, icon) {
  if (rig.stamp) [from, str, icon] = rig.stamp; // a recap keeps one stamp over borrowed shots
  const n = Math.min(str.length, Math.floor((t - from) * 34)), x = 20, y = WIDE ? 22 : 44, w = 34 + textW(str, 2);
  hud.rect(x - 7, y - 6, w, 26, P.dark, 0.78); hud.rect(x - 7, y + 20, w, 2, P.amber);
  const tri = (ox) => { for (let i = 0; i < 7; i++) hud.rect(x + ox + i, y + i, 1, 14 - 2 * i, P.amber); };
  if (icon === 'slow') tri(4); else if (icon === 'fast') { tri(0); tri(7); } else for (const o of [2, 9]) hud.rect(x + o, y, 4, 14, P.amber);
  text(hud, str.slice(0, n), x + 21, y, P.cream, 2);
}
/** Where we are: heading under the time stamp. */
export function place(t, from, str) {
  const n = Math.min(str.length, Math.floor((t - from) * 40)), x = 20, y = WIDE ? 49 : 71; if (n <= 0) return;
  hud.rect(x - 7, y - 4, 32 + n * 12, 22, P.ice, 0.94);
  for (const [i, j, w, h] of [[2, 0, 6, 2], [0, 2, 2, 6], [8, 2, 2, 6], [2, 8, 6, 2], [9, 9, 3, 3], [11, 11, 3, 3]]) hud.rect(x - 2 + i, y + j, w, h, P.dark); // magnifier
  text(hud, str.slice(0, n), x + 18, y, P.dark, 2);
}
/** Where in the body the picture is: a small figure at the top right with a beating dot at [mx, my] (0..1 of the figure). */
const FIG = [[0.5, 0.09, 5, 6], [0.5, 0.2, 2, 4], [0.5, 0.33, 8, 7], [0.5, 0.45, 6, 8], [0.5, 0.54, 7, 5], [0.19, 0.38, 2, 13], [0.81, 0.38, 2, 13], [0.36, 0.77, 3, 16], [0.64, 0.77, 3, 16]];
export function bodyMap(t, [mx, my], a = 1) {
  const x = LW - 53, y = WIDE ? 18 : 38, w = 40, h = 74; if (a <= 0.02) return; hud.rect(x, y, w, h, P.dark, 0.82 * a); hud.rect(x, y + h, w, 2, P.ice, a);
  for (const g of [1, 0]) for (const [fx, fy, rx, ry] of FIG) for (let j = -ry - g; j <= ry + g; j++) { const m = Math.floor((rx + g) * Math.sqrt(Math.max(0, 1 - (j / (ry + g + 0.5)) ** 2)) + 0.4); hud.rect(x + 7 + fx * 26 - m, y + 5 + fy * 64 + j, 2 * m + 1, 1, g ? P.ice : [44, 58, 104], a); }
  const X = x + 7 + mx * 26, Y = y + 5 + my * 64, r = 3 + 5 * ((t * 1.07) % 1); for (let i = 0; i < 20; i++) hud.rect(X + Math.cos(i * 0.314) * r, Y + Math.sin(i * 0.314) * r, 1, 1, P.amber, a * (1 - (r - 3) / 5)); hud.rect(X - 3, Y - 3, 7, 7, P.dark, a); hud.rect(X - 2, Y - 2, 5, 5, P.amber, a);
}
/** Soft out-of-focus shapes drifting past the lens, for depth. */
export function motes(t, col, a = 1, n = 13) {
  for (let i = 0; i < n; i++) {
    const r = 5 + ((i * 7) % 13), v = 14 + ((i * 11) % 23), x = ((((i * 67 + t * v * (i & 1 ? 1.6 : 1.1)) % (LW + 60)) + LW + 60) % (LW + 60)) - 30, y = ((((i * 131 - t * v * 1.3 + 14 * Math.sin(t * 1.3 + i)) % (LH + 60)) + LH + 60) % (LH + 60)) - 30;
    for (let j = -r; j <= r; j += 1) { const w = Math.round(Math.sqrt(r * r - j * j)); hud.rect(x - w, y + j, 2 * w, 1, col, a * (0.07 + 0.05 * (i % 3))); }
  }
}
/** What is happening: large typed label with a line to a moving target; sub says what that does. */
export function event(t, a, b, str, tx, ty, lx, ly, tab, sub = '') {
  if (t < a || t > b - 0.05) return;
  const g = smooth(a, a + 0.16, t), n = Math.floor((t - a - 0.1) * 34), w = textW(str, 2) + 20, px = clamp(tx, lx + 6, lx + w - 6), py = ty > ly ? ly + (sub ? 37 : 20) : ly - 6;
  hline(tx, ty, lerp(tx, px, g), lerp(ty, py, g), P.cream);
  hud.rect(tx - 3, ty - 3, 7, 7, P.dark); hud.rect(tx - 2, ty - 2, 5, 5, tab); hud.rect(tx - 1, ty - 1, 2, 2, P.cream);
  if (n < 0) return;
  hud.rect(lx, ly - 6, w, 26, P.dark, 0.88); hud.rect(lx, ly - 6, 4, 26, tab);
  text(hud, str.slice(0, n), lx + 12, ly, P.cream, 2); if (n < str.length) hud.rect(lx + 12 + n * 12, ly, 8, 14, P.cream);
  const m = Math.floor((t - a - 0.3) * 48); if (!sub || m < 0) return;
  hud.rect(lx, ly + 20, sub.length * 8 + 20, 17, tab, 0.95); text(small, sub.slice(0, m), Math.round((lx + 12) * S), Math.round((ly + 24) * S), P.dark, 4);
}
/** What it is: smaller anatomy tag. side 'l' or 'r' pins it to that margin at height ly. */
export function tag(t, a, b, str, [tx, ty], side, ly) {
  if (t < a || t > b) return;
  const g = smooth(a, a + 0.2, t), n = Math.floor((t - a - 0.12) * 38), w = str.length * 8 + 9, lx = side === 'l' ? 13 : LW - 13 - w, ex = side === 'l' ? lx + w : lx;
  hline(tx, ty, lerp(tx, ex, g), lerp(ty, ly + 8, g), P.cream);
  hud.rect(tx - 2, ty - 2, 5, 5, P.dark); hud.rect(tx - 1, ty - 1, 3, 3, P.cream);
  if (n < 0) return;
  hud.rect(lx, ly, w, 16, P.dark, 0.86); hud.rect(side === 'l' ? lx : lx + w - 1, ly, 1, 16, P.cream);
  text(small, str.slice(0, n), Math.round((lx + 5) * S), Math.round((ly + 3.5) * S), P.cream, 4);
}
/** Window onto the organ behind what the person is feeling: scene point (cx, cy) shown in a framed square, with a line to the body. */
export function inset(t, a, b, src, [cx, cy], zoom, [tx, ty], bx = 14, by = 146, size = 104) {
  if (t < a || t > b - 0.05) return;
  const g = smooth(a, a + 0.2, t), h = Math.round(size * g * S), x0 = Math.round((bx + BX) * S), y0 = Math.round((by + BY + (size * (1 - g)) / 2) * S);
  hline(bx + size, by + size / 2, tx, ty, P.ice);
  out.rect(x0 - 9, y0 - 9, size * S + 18, h + 18, P.dark); out.rect(x0 - 6, y0 - 6, size * S + 12, h + 12, P.ice);
  for (let y = 0; y < h; y++) for (let x = 0; x < size * S; x++) {
    const i = (clamp(Math.floor(cy + (y - h / 2) / (S * zoom)), 0, src.h - 1) * src.w + clamp(Math.floor(cx + (x - (size * S) / 2) / (S * zoom)), 0, src.w - 1)) * 3, o = ((y0 + y) * OW + x0 + x) * 3;
    out.d[o] = src.d[i]; out.d[o + 1] = src.d[i + 1]; out.d[o + 2] = src.d[i + 2];
  }
}
export function brackets(x, y, r, c = P.cream) { for (const [g, col] of [[1, P.dark], [0, c]]) for (const sx of [-1, 1]) for (const sy of [-1, 1]) { const px = x + sx * r, py = y + sy * r; hud.rect((sx < 0 ? px : px - 13) - g, (sy < 0 ? py : py - 2) - g, 14 + 2 * g, 3 + 2 * g, col); hud.rect((sx < 0 ? px : px - 2) - g, (sy < 0 ? py : py - 13) - g, 3 + 2 * g, 14 + 2 * g, col); } }

const encode = (args) => spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${OW}x${OH}`, '-r', `${FPS}`, '-i', '-', ...args], { stdio: ['pipe', 'inherit', 'inherit'] });
/** --still 1.2,4 prefix | --part a b out.mp4 (seconds) */
export async function run(frame, dur, argv) {
  if (argv[0] === '--still') {
    for (const s of argv[1].split(',').map(Number)) { const p = encode([...(FIT ? ['-vf', FIT] : []), '-frames:v', '1', `${argv[2]}${s}.png`]); frame(s); p.stdin.end(Buffer.from(out.d)); await new Promise((r) => p.on('close', r)); }
    return;
  }
  const a = Math.round(Number(argv[1]) * FPS), b = Math.min(Math.round(dur * FPS), Math.round(Number(argv[2]) * FPS));
  const p = encode(['-c:v', 'libx264', '-preset', 'medium', '-crf', process.env.CRF || '17', '-threads', process.env.THREADS || '2', '-vf', FIT || 'scale=out_color_matrix=bt709', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', argv[3]]);
  for (let f = a; f < b; f++) { frame(f / FPS); if (!p.stdin.write(Buffer.from(out.d))) await new Promise((r) => p.stdin.once('drain', r)); }
  p.stdin.end(); await new Promise((r) => p.on('close', r));
}
