// 13-second art test: powder on the nasal lining, then dopamine flooding a synapse.
//   node pixel/test01.mjs out.mp4 [sound.wav]      full render
//   node pixel/test01.mjs --still 1.2,4.6 prefix   PNG stills at those seconds
import { spawn } from 'node:child_process';
import { Buf, clamp, lerp, smooth, text, textW } from './lib.mjs';
import { P } from './palette.mjs';
import { makeNose } from './nose.mjs';
import { makeSynapse } from './synapse.mjs';

const FPS = 30, OW = 1080, OH = 1920, S = 3, BEAT = 60 / 128, DUR = 28 * BEAT + 0.4;
const CUT = 5.3, OPEN = 0.33, DROP = 20 * BEAT, COKE = DROP - 0.8;
const nose = makeNose(), syn = makeSynapse(), out = new Buf(OW, OH);

/** Camera keys: [time, x, y, zoom], eased between keys. */
const CAM1 = [[0, 220, 326, 1], [1.7, 220, 352, 1.12], [3.0, 214, 400, 1.16], [3.4, 220, 440, 1.18], [4.75, 220, 482, 1.42], [CUT + OPEN, 252, 520, 5]];
const CAM2 = [[CUT, 220, 372, 1], [6.2, 220, 390, 1.12], [8.3, 220, 402, 1.36], [DROP - 0.1, 220, 404, 1.56], [DROP + 0.28, 220, 400, 1.12], [DUR, 220, 384, 1.0]];
function cam(keys, t) {
  let i = 0; while (i < keys.length - 2 && t > keys[i + 1][0]) i++;
  const [a, b] = [keys[i], keys[i + 1]], k = smooth(a[0], b[0], t), z = Math.exp(lerp(Math.log(a[3]), Math.log(b[3]), k));
  const hw = 180 / z, hh = 320 / z;
  return { x: clamp(lerp(a[1], b[1], k), hw + 3, 440 - hw - 3), y: clamp(lerp(a[2], b[2], k), hh + 4, 740 - hh - 4), z };
}
const toScreen = (c, x, y) => [(x - c.x) * c.z + 180, (y - c.y) * c.z + 320];

/** Enlarge the scene with sharp pixels; tissue breathes by whole pixels. Only columns x0..x1 are written. */
function project(src, c, t, x0 = 0, x1 = OW) {
  const k = c.z * S, d = out.d, s = src.d, xs = new Int32Array(OW), dy = new Float32Array(OW);
  for (let x = x0; x < x1; x++) { const w = Math.floor((x - OW / 2 + 0.5) / k + c.x); xs[x] = clamp(w, 0, src.w - 1); dy[x] = 1.4 * Math.sin(w * 0.021 + t * 1.9); }
  for (let y = 0; y < OH; y++) {
    const wy = (y - OH / 2 + 0.5) / k + c.y;
    for (let x = x0; x < x1; x++) { const i = (clamp(Math.floor(wy + dy[x]), 0, src.h - 1) * src.w + xs[x]) * 3, o = (y * OW + x) * 3; d[o] = s[i]; d[o + 1] = s[i + 1]; d[o + 2] = s[i + 2]; }
  }
}
const hud = { rect: (x, y, w, h, c, a = 1) => out.rect(Math.round(x) * S, Math.round(y) * S, w * S, h * S, c, a) };
function hline(x0, y0, x1, y1, c) { const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), 1); for (let i = 0; i <= n; i++) { const x = lerp(x0, x1, i / n), y = lerp(y0, y1, i / n); hud.rect(x + 1, y + 1, 1, 1, P.dark, 0.6); hud.rect(x, y, 1, 1, c); } }

function stamp(t, from, label, icon, colour = P.cream) {
  const k = t - from, n = Math.min(label.length, Math.floor(k * 34)), x = 20, y = 44;
  hud.rect(x - 7, y - 6, 34 + textW(label, 2), 26, P.dark, 0.72); hud.rect(x - 7, y + 20, 34 + textW(label, 2), 2, P.amber);
  const tri = (ox) => { for (let i = 0; i < 7; i++) hud.rect(x + ox + i, y + i, 1, 14 - 2 * i, P.amber); };
  if (icon === 'slow') tri(4); else if (icon === 'fast') { tri(0); tri(7); } else for (const o of [2, 9]) hud.rect(x + o, y, 4, 14, P.amber);
  text(hud, label.slice(0, n), x + 21, y, colour, 2);
}
function label(t, a, b, str, tx, ty, lx, ly, tab) {
  if (t < a || t > b) return;
  const g = smooth(a, a + 0.16, t), n = Math.floor((t - a - 0.1) * 30), w = textW(str, 2) + 20, off = t > b - 0.1 ? 1 - (b - t) / 0.1 : 0;
  if (off > 0.5) return;
  const px = clamp(tx, lx + 6, lx + w - 6), up = ty < ly, py = up ? ly - 6 : ly + 20;
  hline(tx, ty, lerp(tx, px, g), lerp(ty, py, g), P.cream);
  hud.rect(tx - 3, ty - 3, 7, 7, P.dark); hud.rect(tx - 2, ty - 2, 5, 5, tab); hud.rect(tx - 1, ty - 1, 2, 2, P.cream);
  if (n < 0) return;
  hud.rect(lx, ly - 6, w, 26, P.dark, 0.86); hud.rect(lx, ly - 6, 4, 26, tab);
  text(hud, str.slice(0, n), lx + 12, ly, P.cream, 2);
  if (n < str.length) hud.rect(lx + 12 + n * 12, ly, 8, 14, P.cream);
}
function brackets(x, y, r, c) { for (const sx of [-1, 1]) for (const sy of [-1, 1]) { const px = x + sx * r, py = y + sy * r; hud.rect((sx < 0 ? px : px - 13) - 1, (sy < 0 ? py : py - 2) - 1, 16, 5, P.dark, 0.7); hud.rect((sx < 0 ? px : px - 2) - 1, (sy < 0 ? py : py - 13) - 1, 5, 16, P.dark, 0.7); hud.rect(sx < 0 ? px : px - 13, sy < 0 ? py : py - 2, 14, 3, c); hud.rect(sx < 0 ? px : px - 2, sy < 0 ? py : py - 13, 3, 14, c); } }

let synT = CUT - 0.8;
const synEv = (t) => ({ rate: t > DROP - 0.02 ? 760 : t > COKE - 0.1 ? 0.001 : 24, coke: t - COKE < -0.6 ? -1 : t - COKE });
function advance(t) { while (synT < t) { syn.step(synT, 1 / FPS, synEv(synT)); synT += 1 / FPS; } }

function frame(t) {
  const c1 = cam(CAM1, t), c2 = cam(CAM2, t);
  const squeeze = smooth(7 * BEAT, 7 * BEAT + 1.0, t), numb = smooth(2.1, 2.9, t);
  if (t < CUT + OPEN) project(nose.draw(t, { squeeze, numb, sniff: 1 - smooth(1.4, 2.6, t) * 0.75 }), c1, t);
  if (t >= CUT) {
    advance(t);
    const hw = Math.round((OW / 2) * smooth(CUT, CUT + OPEN, t));
    project(syn.draw(t, synEv(t)), c2, t, OW / 2 - hw, OW / 2 + hw);
    if (hw < OW / 2 - 6) for (const x of [OW / 2 - hw - 6, OW / 2 + hw]) { out.rect(x - 9, 0, 24, OH, P.ice, 0.3); out.rect(x, 0, 6, OH, P.cream); }
  }
  const N = (x, y) => toScreen(c1, x, y), Y = (x, y) => toScreen(c2, x, y);
  if (t < CUT) {
    if (t < 7 * BEAT) stamp(t, 0, 'SLOW', 'slow'); else stamp(t, 7 * BEAT, '3 MINUTES', 'fast');
    label(t, 0.62, 1.95, 'COCAINE', ...N(206, nose.mt(206) - 18), 40, 168, P.ice);
    label(t, 2.15, 3.2, 'NUMB', ...N(190, 440), 246, 112, P.amber);
    label(t, 3.45, 4.85, 'VESSELS CLAMP', ...N(250, 512), 90, 128, P.red);
    if (t > 4.78) { const k = smooth(4.78, 5.0, t); brackets(...N(252, 520), lerp(110, 52, k) + (t - 4.9) * 60, P.cream); }
  } else {
    if (t < COKE) stamp(t, CUT, 'NORMAL', 'pause'); else stamp(t, COKE, '20 MINUTES', 'fast');
    label(t, 5.95, 7.0, 'DOPAMINE', ...Y(syn.SITE[1] + 2, 398), 196, 128, P.amber);
    label(t, 7.08, 8.3, 'RECYCLING PUMP', ...Y(syn.DATS[1], 366), 128, 128, P.dat[3]);
    label(t, DROP - 0.36, DROP + 0.75, 'PUMPS BLOCKED', ...Y(syn.DATS[2], 383), 128, 128, P.ice);
    label(t, DROP + 1.0, DUR - 0.05, 'DOPAMINE FLOOD', ...Y(240, 416), 146, 128, P.amber);
  }
  return out.d;
}

const args = process.argv.slice(2);
if (args[0] === '--still') {
  for (const s of args[1].split(',').map(Number)) {
    const d = frame(s), f = `${args[2]}${s}.png`;
    await new Promise((r) => { const p = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${OW}x${OH}`, '-i', '-', '-frames:v', '1', f]); p.on('close', r); p.stdin.end(Buffer.from(d)); });
  }
} else {
  const snd = args[1] ? ['-i', args[1], '-c:a', 'aac', '-b:a', '256k', '-shortest'] : [];
  const p = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${OW}x${OH}`, '-r', `${FPS}`, '-i', '-', ...snd, '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-movflags', '+faststart', args[0]], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.round(DUR * FPS);
  for (let f = 0; f < n; f++) if (!p.stdin.write(Buffer.from(frame(f / FPS)))) await new Promise((r) => p.stdin.once('drain', r));
  p.stdin.end(); await new Promise((r) => p.on('close', r)); console.log(`${n} frames, ${DUR.toFixed(2)} s`);
}
