// Tiny software pixel-art toolkit: every sprite, texture and glyph is drawn by code on a small canvas,
// shaded with fixed colour ramps and enlarged with sharp edges. No browser and no image files needed.

import { readFileSync } from 'node:fs';
export const hex = (s) => [parseInt(s.slice(1, 3), 16), parseInt(s.slice(3, 5), 16), parseInt(s.slice(5, 7), 16)];
export const ramp = (...cs) => cs.map(hex);
export const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, t) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
export const TAU = Math.PI * 2;
/** RETIME=file.json re-cuts an episode to another tempo: { bpm, bars: { shot id: bars, or [bars, speed of what happens in it] } } */
export const RETIME = process.env.RETIME ? JSON.parse(readFileSync(process.env.RETIME, 'utf8')) : null;
export const BEAT = 60 / (RETIME?.bpm || 128); // every video is cut to 128 BPM unless it is re-timed
/** 0..1 bulge that runs along a vessel once per beat; s is distance along it, len the spacing between bulges. */
export const surge = (s, t, len) => { const f = (((s / len - t / BEAT) % 1) + 1) % 1, d = Math.min(f, 1 - f); return Math.exp(-((d / 0.15) ** 2)); };

export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const hash = (x, y) => {
  let h = Math.imul(x, 374761393) + Math.imul(y, 668265263);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
};
export function noise(x, y) {
  const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi;
  const u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  return lerp(lerp(hash(xi, yi), hash(xi + 1, yi), u), lerp(hash(xi, yi + 1), hash(xi + 1, yi + 1), u), v);
}
export const fbm = (x, y) => noise(x, y) * 0.55 + noise(x * 2.1 + 7, y * 2.1) * 0.3 + noise(x * 4.3, y * 4.3 + 3) * 0.15;

const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map((v) => (v + 0.5) / 16);
export const bayer = (x, y) => BAYER[((y & 3) << 2) | (x & 3)];
/** Pick a ramp colour for brightness v (0..1), dithering only close to the step between two tones. */
export function tone(rp, v, x, y, dither = 0.45) {
  const f = clamp(v) * (rp.length - 1), i = Math.floor(f), r = f - i;
  return rp[Math.min(rp.length - 1, r > 0.5 + (bayer(x, y) - 0.5) * dither ? i + 1 : i)];
}

export class Buf {
  constructor(w, h) { this.w = w; this.h = h; this.d = new Uint8ClampedArray(w * h * 3); }
  copy(o) { this.d.set(o.d); }
  set(x, y, c) {
    x |= 0; y |= 0;
    if (x < 0 || y < 0 || x >= this.w || y >= this.h) return;
    const i = (y * this.w + x) * 3; this.d[i] = c[0]; this.d[i + 1] = c[1]; this.d[i + 2] = c[2];
  }
  mix(x, y, c, a) {
    x |= 0; y |= 0;
    if (x < 0 || y < 0 || x >= this.w || y >= this.h || a <= 0) return;
    const i = (y * this.w + x) * 3, d = this.d;
    d[i] += (c[0] - d[i]) * a; d[i + 1] += (c[1] - d[i + 1]) * a; d[i + 2] += (c[2] - d[i + 2]) * a;
  }
  add(x, y, c, a) {
    x |= 0; y |= 0;
    if (x < 0 || y < 0 || x >= this.w || y >= this.h || a <= 0) return;
    const i = (y * this.w + x) * 3, d = this.d; d[i] += c[0] * a; d[i + 1] += c[1] * a; d[i + 2] += c[2] * a;
  }
  /** Additive round glow in a few hard steps, so it still reads as pixel art. */
  glow(cx, cy, r, c, a, steps = 4) {
    cx = Math.round(cx); cy = Math.round(cy);
    for (let y = -r | 0; y <= r; y++) for (let x = -r | 0; x <= r; x++) {
      const q = 1 - Math.hypot(x, y) / r;
      if (q > 0) this.add(cx + x, cy + y, c, (Math.ceil(q * steps - bayer(cx + x, cy + y) * 0.6) / steps) * a * q);
    }
  }
  line(x0, y0, x1, y1, c, a = 1) {
    const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), 1);
    for (let i = 0; i <= n; i++) this.mix(Math.round(lerp(x0, x1, i / n)), Math.round(lerp(y0, y1, i / n)), c, a);
  }
  rect(x, y, w, h, c, a = 1) { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) this.mix(x + i, y + j, c, a); }
  /** Blit centred on (cx, cy). lit brightens towards `to`. */
  blit(s, cx, cy, { a = 1, to = null, lit = 0, flip = false } = {}) {
    const x0 = Math.round(cx - s.w / 2), y0 = Math.round(cy - s.h / 2);
    if (x0 > this.w || y0 > this.h || x0 + s.w < 0 || y0 + s.h < 0) return;
    for (let y = 0; y < s.h; y++) for (let x = 0; x < s.w; x++) {
      let c = s.px[y * s.w + (flip ? s.w - 1 - x : x)];
      if (!c) continue;
      if (to && lit > 0) c = [lerp(c[0], to[0], lit), lerp(c[1], to[1], lit), lerp(c[2], to[2], lit)];
      if (a >= 1) this.set(x0 + x, y0 + y, c); else this.mix(x0 + x, y0 + y, c, a);
    }
  }
}

/**
 * Sprite from a height field. hf(x, y) > 0 is inside; the slope is lit from the top left.
 * cf(x, y, v) may return a colour that replaces the ramp tone at that pixel.
 */
export function sprite(w, h, hf, rp, { outline = rp[0], cf = null, base = 0.45, gain = 1.1, rim = true } = {}) {
  const px = new Array(w * h).fill(null);
  const H = (x, y) => Math.max(0, hf(x - (w - 1) / 2, y - (h - 1) / 2));
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const c = H(x, y);
    if (c <= 0) continue;
    const edge = !(H(x - 1, y) > 0 && H(x + 1, y) > 0 && H(x, y - 1) > 0 && H(x, y + 1) > 0);
    if (edge && outline) { px[y * w + x] = outline; continue; }
    const v = base + gain * (H(x + 1, y) - H(x - 1, y) + (H(x, y + 1) - H(x, y - 1)) * 1.2) + (rim ? c * 0.15 : 0);
    px[y * w + x] = (cf && cf(x - (w - 1) / 2, y - (h - 1) / 2, v)) || tone(rp, v, x, y);
  }
  return { w, h, px };
}
export const ball = (r) => (x, y) => { const q = 1 - (x * x + y * y) / (r * r); return q > 0 ? Math.sqrt(q) : 0; };
export const oval = (rx, ry, rot = 0) => {
  const c = Math.cos(rot), s = Math.sin(rot);
  return (x, y) => { const u = (x * c + y * s) / rx, v = (-x * s + y * c) / ry, q = 1 - u * u - v * v; return q > 0 ? Math.sqrt(q) : 0; };
};
/** Irregular cell outline: a circle whose radius wanders with the angle. */
export function amoeba(r, seed, wob = 0.25, n = 5, squash = 1) {
  const R = rng(seed), ph = [R() * TAU, R() * TAU, R() * TAU];
  return (x, y) => {
    y /= squash;
    const a = Math.atan2(y, x), rr = r * (1 - wob / 2 + (wob / 2) * (Math.sin(a * n + ph[0]) * 0.6 + Math.sin(a * (n + 2) + ph[1]) * 0.3 + Math.sin(a * 2 + ph[2]) * 0.4));
    const q = 1 - Math.hypot(x, y) / rr; return q > 0 ? Math.sqrt(q * (2 - q)) : 0;
  };
}

/** Signed distance (positive inside) to a closed polygon, sampled on a coarse grid and interpolated. */
export function polyField(pts, W, H, Q = 5) {
  const GW = Math.ceil(W / Q) + 2, GH = Math.ceil(H / Q) + 2, g = new Float32Array(GW * GH);
  for (let j = 0; j < GH; j++) for (let i = 0; i < GW; i++) {
    const x = i * Q, y = j * Q; let ins = false, d = 1e9;
    for (let a = 0, c = pts.length - 1; a < pts.length; c = a++) {
      const [ax, ay] = pts[a], [bx, by] = pts[c], vx = bx - ax, vy = by - ay, t = clamp(((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy || 1));
      d = Math.min(d, (x - ax - vx * t) ** 2 + (y - ay - vy * t) ** 2);
      if (ay > y !== by > y && x < ((bx - ax) * (y - ay)) / (by - ay) + ax) ins = !ins;
    }
    g[j * GW + i] = Math.sqrt(d) * (ins ? 1 : -1);
  }
  return (x, y) => {
    x = clamp(x, 0, W); y = clamp(y, 0, H); const i = Math.floor(x / Q), j = Math.floor(y / Q), u = x / Q - i, v = y / Q - j, k = j * GW + i;
    return lerp(lerp(g[k], g[k + 1], u), lerp(g[k + GW], g[k + GW + 1], u), v);
  };
}
/** Open smooth curve through points: returns f(0..1) for curve(). */
export function path(p) {
  const n = p.length - 1;
  return (k) => {
    const f = clamp(k) * n, i = Math.min(n - 1, Math.floor(f)), t = f - i, a = p[Math.max(0, i - 1)], b = p[i], c = p[i + 1], d = p[Math.min(n, i + 2)];
    return [0, 1].map((q) => 0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t * t * t));
  };
}
/** Distance to a capsule that tapers from radius r0 to r1 (negative inside). */
export function capsule(x, y, ax, ay, bx, by, r0, r1) {
  const vx = bx - ax, vy = by - ay, t = clamp(((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy || 1));
  return Math.hypot(x - ax - vx * t, y - ay - vy * t) - lerp(r0, r1, t);
}
export const smin = (a, b, k) => { const h = clamp(0.5 + (0.5 * (b - a)) / k); return lerp(b, a, h) - k * h * (1 - h); };

/** Pixels around a curve with distance along it (s) and signed distance from it (d), for tubes that can change width. */
export function curve(fn, n, maxR, W, H) {
  const pts = []; let len = 0;
  for (let i = 0; i <= n; i++) { const p = fn(i / n); if (i) len += Math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]); pts.push([p[0], p[1], len]); }
  const best = new Map();
  for (let i = 0; i <= n; i++) {
    const [px, py, s] = pts[i], q = pts[Math.min(n, i + 1)], p = pts[Math.max(0, i - 1)];
    const tx = q[0] - p[0], ty = q[1] - p[1], tl = Math.hypot(tx, ty) || 1;
    for (let y = Math.floor(py - maxR); y <= py + maxR; y++) for (let x = Math.floor(px - maxR); x <= px + maxR; x++) {
      if (x < 0 || y < 0 || x >= W || y >= H) continue;
      const dx = x - px, dy = y - py, d = Math.hypot(dx, dy);
      if (d > maxR) continue;
      const k = y * W + x, b = best.get(k);
      if (!b || d < b[3]) best.set(k, [x, y, s, d, Math.sign(tx * dy - ty * dx) || 1, -ty / tl * 0 + (tx * dy - ty * dx >= 0 ? 1 : -1)]);
    }
  }
  const cells = [...best.values()].map((b) => [b[0], b[1], b[2], b[3] * b[4]]);
  return {
    pts, len, cells,
    at(s) {
      s = clamp(s, 0, len); let lo = 0, hi = n;
      while (hi - lo > 1) { const m = (lo + hi) >> 1; if (pts[m][2] <= s) lo = m; else hi = m; }
      const a = pts[lo], b = pts[hi], k = clamp((s - a[2]) / (b[2] - a[2] || 1)), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      return { x: lerp(a[0], b[0], k), y: lerp(a[1], b[1], k), nx: -(b[1] - a[1]) / l, ny: (b[0] - a[0]) / l };
    },
  };
}

// 5x7 capitals and digits, one string per glyph row.
const G = {
  A: '01110100011000111111100011000110001', B: '11110100011000111110100011000111110', C: '01111100001000010000100001000001111',
  D: '11110100011000110001100011000111110', E: '11111100001000011110100001000011111', F: '11111100001000011110100001000010000',
  G: '01111100001000010011100011000101111', H: '10001100011000111111100011000110001', I: '11111001000010000100001000010011111',
  J: '00111000100001000010000101001001100', K: '10001100101010011000101001001010001', L: '10000100001000010000100001000011111',
  M: '10001110111010110101100011000110001', N: '10001110011010110011100011000110001', O: '01110100011000110001100011000101110',
  P: '11110100011000111110100001000010000', Q: '01110100011000110001101011001001101', R: '11110100011000111110101001001010001',
  S: '01111100001000001110000010000111110', T: '11111001000010000100001000010000100', U: '10001100011000110001100011000101110',
  V: '10001100011000110001100010101000100', W: '10001100011000110101101011101110001', X: '10001100010101000100010101000110001',
  Y: '10001100010101000100001000010000100', Z: '11111000010001000100010001000011111', 0: '01110100011001110101110011000101110',
  1: '00100011000010000100001000010001110', 2: '01110100010000100110010001000011111', 3: '11110000010000101110000010000111110',
  4: '00010001100101010010111110001000010', 5: '11111100001111000001000011000101110', 6: '01110100001000011110100011000101110',
  7: '11111000010001000100010000100001000', 8: '01110100011000101110100011000101110', 9: '01110100011000101111000010000101110',
};
Object.assign(G, { '+': '00000001000010011111001000010000000', ':': '00000001100011000000001100011000000', '?': '01110100010000100110001000000000100', '*': '00000101010111011111011101010100000', "'": '00100001000100000000000000000000000', '.': '00000000000000000000000000110001100', ',': '00000000000000000000001100010001000', '-': '00000000000000011111000000000000000' });
export const textW = (s, k) => s.length * 6 * k - k;
export function text(buf, s, x, y, c, k = 1) {
  for (const ch of s) {
    const g = G[ch];
    if (g) for (let i = 0; i < 35; i++) if (g[i] === '1') buf.rect(x + (i % 5) * k, y + Math.floor(i / 5) * k, k, k, c);
    x += 6 * k;
  }
}
