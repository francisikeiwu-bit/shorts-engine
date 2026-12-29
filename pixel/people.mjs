// The family, in profile: one relief head reshaped for every age, from newborn to grandmother, lit by the room it is in.
import { noise, clamp, lerp, smooth, bayer } from './lib.mjs';
import { headMap, MX, MY, MS, SKIN, HAIR, LIP } from './club.mjs';

const MW = 350 * MS, MH = 575 * MS, maps = {};
const g2 = (x, y, cx, cy, rx, ry = rx) => Math.exp(-(((x - cx) / rx) ** 2) - ((y - cy) / ry) ** 2);
const FUZZ = { n: 0, r: 5, z: 0.2, reach: 0.9 }, SHORT = { n: 520, r: 8.5, z: 0.5, reach: 0.95 };
const ALB = { [LIP]: [0.78, 0.32, 0.32], 4: [1, 0.97, 0.95], 6: [0.09, 0.04, 0.09], 7: [1.2, 0.85, 0.3], 8: [1.15, 1.1, 1.05], 9: [1, 1, 1] };
const BROWN = [0.7, 0.44, 0.33], DARKHAIR = [0.3, 0.18, 0.18];
/** look per person: baby 0..1 is how childlike the skull is, size is the head's scale */
export const LOOK = {
  child: (age) => ({ baby: age < 1 ? 1 : lerp(0.86, 0.12, clamp((age - 1) / 12)), size: lerp(0.62, 0.93, Math.pow(clamp(age / 13), 0.6)), hair: age < 0.7 ? 'fuzz' : age < 3 ? 'short' : 'full', skin: BROWN, hairCol: DARKHAIR, iris: [0.5, 0.3, 0.12], cloth: [[0.95, 0.9, 0.78], [0.95, 0.78, 0.4], [0.3, 0.62, 0.62], [0.86, 0.4, 0.34], [0.36, 0.42, 0.72], [0.4, 0.56, 0.36], [0.85, 0.62, 0.28], [0.8, 0.34, 0.36], [0.36, 0.5, 0.74], [0.24, 0.24, 0.32], [0.62, 0.36, 0.5], [0.28, 0.5, 0.52], [0.5, 0.36, 0.7], [0.3, 0.42, 0.5]][Math.min(13, Math.floor(age))] }),
  mum: { baby: 0, size: 1, hair: 'full', skin: BROWN, hairCol: DARKHAIR, iris: [0.5, 0.3, 0.12], cloth: [0.3, 0.5, 0.52] },
  gran: { baby: 0, size: 0.98, hair: 'full', old: 1, skin: [0.68, 0.45, 0.36], hairCol: [0.78, 0.76, 0.8], iris: [0.46, 0.32, 0.2], cloth: [0.56, 0.3, 0.42] },
  /** the same person grown up: greying from the mid-forties, lined from the late fifties */
  you: (age, cloth) => { const g = smooth(42, 74, age); return { baby: 0, size: 0.98, hair: 'full', old: age > 58 ? 1 : 0, skin: BROWN, hairCol: [0, 1, 2].map((i) => lerp(DARKHAIR[i], [0.86, 0.85, 0.88][i], g)), iris: [0.5, 0.3, 0.12], cloth }; },
  partner: (age, cloth) => { const g = smooth(48, 76, age); return { baby: 0, size: 0.98, hair: 'full', old: age > 60 ? 1 : 0, skin: [0.9, 0.66, 0.52], hairCol: [0, 1, 2].map((i) => lerp([0.62, 0.32, 0.14][i], 0.9, g)), iris: [0.2, 0.42, 0.36], cloth }; },
  friend: { baby: 0.16, size: 0.92, hair: 'full', skin: [0.9, 0.66, 0.52], hairCol: [0.62, 0.32, 0.14], iris: [0.2, 0.42, 0.36], cloth: [0.8, 0.52, 0.24] },
};
const getMap = (hair, face) => (maps[hair + face] ??= headMap(face === 'smile' || face === 'talk', face === 'talk', true, { shut: face === 'shut', hair: hair === 'fuzz' ? FUZZ : hair === 'short' ? SHORT : null }));

/** Head coordinates (drawn) to map coordinates: a child has a high round forehead, a small low face and a thin neck. */
function warp(b, x, y) {
  if (b <= 0) return [x, y];
  const fy = lerp(1, 0.58, b); let Y = y < -40 ? -40 + (y + 40) * lerp(1, 1.0, b) : y < 122 * fy - 40 * (1 - fy) ? -40 + (y + 40) / fy : 122 + (y - (122 * fy - 40 * (1 - fy))), X = x;
  if (x < -70 && y > -30) X = -70 + (x + 70) / lerp(1, 0.62, b * smooth(-30, 0, y)); // small nose and lips
  if (y < -48) X = x + 13 * b * Math.exp(-(((y + 92) / 34) ** 2)) * smooth(40, -50, x); // round forehead
  if (Y > 58 && Y < 134 && x < 0) X -= 16 * b * smooth(58, 100, Y) * smooth(134, 118, Y); // chin tucked back
  if (Y > 96) { const k = b * 0.34 * smooth(96, 150, Y); X = 58 + (X - 58) / (1 - k); } // thin neck
  const e = 0.36 * b * g2(x, y, -72, -38, 24, 18); X += (-71 - X) * e; Y += (-39 - Y) * e; // big eyes
  return [X, Y];
}
export function shade(alb, L, m, c, w, x, y, steps = 9, dith = 0.4) {
  const l = [0, 1, 2].map((i) => L.amb[i] + L.key[i] * m + L.rim[i] * c + L.fill[i] * w), k = [alb[0] * l[0], alb[1] * l[1], alb[2] * l[2]], M = Math.max(k[0], k[1], k[2], 1e-4);
  const g = Math.pow(Math.min(1.15, M), 0.72) * steps, q = Math.max(0.35, Math.floor(g + 0.5 + (bayer(x, y) - 0.5) * dith)) / steps, s = (Math.pow(q, 1 / 0.72) / M) * 255; return [k[0] * s, k[1] * s, k[2] * s];
}
export const LIGHT = {
  lamp: { amb: [0.07, 0.05, 0.1], key: [1.0, 0.68, 0.36], rim: [0.3, 0.44, 0.85], fill: [0.8, 0.7, 0.72] },
  day: { amb: [0.12, 0.12, 0.14], key: [1.05, 0.95, 0.78], rim: [0.4, 0.6, 0.85], fill: [0.75, 0.75, 0.8] },
  night: { amb: [0.03, 0.03, 0.08], key: [0.25, 0.36, 0.8], rim: [0.6, 0.34, 0.2], fill: [0.22, 0.26, 0.5] },
  grey: { amb: [0.1, 0.1, 0.13], key: [0.62, 0.68, 0.8], rim: [0.34, 0.36, 0.5], fill: [0.5, 0.52, 0.6] },
  phone: { amb: [0.04, 0.03, 0.08], key: [0.36, 0.62, 1.05], rim: [0.75, 0.25, 0.6], fill: [0.3, 0.36, 0.6] },
  dusk: { amb: [0.08, 0.05, 0.12], key: [1.1, 0.56, 0.34], rim: [0.45, 0.3, 0.8], fill: [0.66, 0.5, 0.62] },
};

/** pose { x, y, rot, size, flip, face: rest | shut | smile | talk, tear 0..1, body } ; x, y is the point behind the cheekbone. flip faces right. */
export function person(b, look, light, t, pose) {
  const { h, mat, occ } = getMap(look.hair, pose.face || 'rest'), S = look.size * (pose.size || 1), f = pose.flip ? -1 : 1, rot = pose.rot || 0, ca = Math.cos(rot), sa = Math.sin(rot), L = LIGHT[light] || light;
  const at = (i, j) => (i < 0 || j < 0 || i >= MW || j >= MH ? 0 : h[j * MW + i]), R = 235 * S, x0 = Math.max(1, Math.floor(pose.x - R)), x1 = Math.min(b.w - 1, Math.ceil(pose.x + R)), y0 = Math.max(1, Math.floor(pose.y - 215 * S)), y1 = b.h - 1;
  const bw = lerp(1, 0.7, look.baby), jx = pose.x + f * (78 - 6 * look.baby) * S, jy = pose.y + lerp(150, 84, look.baby) * S, jag = (x, y) => { const u = (x - jx) * f / S; return (y - jy) / S - (u < 0 ? Math.pow(-u / (92 * bw), 2) * 74 : Math.pow(u / (120 * bw), 2.2) * 40) + 16 * Math.exp(-((u / 46) ** 2)); };
  if (pose.body !== false) for (let y = Math.max(0, y0); y < b.h; y++) for (let x = Math.max(0, Math.floor(jx - 260 * S)); x < Math.min(b.w, jx + 260 * S); x++) {
    const d = jag(x, y); if (d < 0) continue; const u = (x - jx) * f / S; if (Math.abs(u) > 185 * bw) continue;
    const e = 185 * bw - Math.abs(u), col = d < 13, fold = Math.sin(u * 0.07 + y / S * 0.03 + 2.4 * noise(u * 0.02 + 9, y / S * 0.02)), n = col ? ((x + (d | 0)) % 5 < 2 ? 0.5 : -0.1) : fold * 0.5, round = clamp(e / 70), lit = clamp(0.5 - n * 0.4) * (0.45 + 0.55 * round) * smooth(-190, 120, -u + 60);
    b.set(x, y, d < 1.4 / S || Math.abs(d - 13) < 0.7 || e < 1.6 ? [14, 8, 22] : shade(col ? look.cloth.map((v) => v * 0.8) : look.cloth, L, lit * 0.8, clamp(0.25 + n * 0.4) * smooth(-40, 170, u) * 0.8, 0.22 + lit * 0.2, x, y));
  }
  const W = x1 - x0 + 2, idx = new Int32Array(W * (y1 - y0 + 2)).fill(-1), id = (x, y) => idx[(y - y0) * W + x - x0];
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
    const dx = (x - pose.x) * f / S, dy = (y - pose.y) / S, lx = dx * ca + dy * sa, ly = -dx * sa + dy * ca; let [mx, my] = warp(look.baby, lx, ly);
    const i = Math.round((mx + MX) * MS), j = Math.round((my + MY) * MS); if (i < 2 || j < 2 || i >= MW - 2 || j >= MH - 2 || !mat[j * MW + i]) continue;
    if (my > 118 && jag(x, y) > 0) continue; if (my > 320) continue; idx[(y - y0) * W + x - x0] = j * MW + i;
  }
  const e0 = Math.max(2, Math.round(2 / S));
  for (let y = y0 + 1; y < y1 - 1; y++) for (let x = x0 + 1; x < x1 - 1; x++) {
    const k = id(x, y); if (k < 0) continue; const m = mat[k], i = k % MW, j = (k - i) / MW;
    if (id(x - 1, y) < 0 || id(x + 1, y) < 0 || id(x, y - 1) < 0 || id(x, y + 1) < 0) { b.set(x, y, [24, 9, 24]); continue; }
    const fuzz = m === HAIR && look.hair === 'fuzz', e = m === HAIR && !fuzz ? 1 : e0 + 1, gx = ((at(i + e, j) - at(i - e, j)) / (e / MS * 2)) * f, gy = (at(i, j + e) - at(i, j - e)) / (e / MS * 2), sr = sa * f, sx = gx * ca - gy * sr, sy = gx * sr + gy * ca, l = Math.sqrt(sx * sx + sy * sy + 1), nx = -sx / l, ny = -sy / l, nz = 1 / l;
    const o = fuzz ? 0.95 : occ[k], K = pose.keySide ?? -1, km = Math.max(0, nx * 0.74 * K + ny * -0.42 + nz * 0.36), kc = Math.max(0, nx * -0.86 * K + ny * 0.22 + nz * 0.08), kw = Math.max(0, nx * 0.35 * K + ny * -0.5 + nz * 0.72);
    const hx = i / MS - MX, hy = j / MS - MY; let al = m === SKIN ? look.skin : m === HAIR ? look.hairCol : m === 5 ? look.iris : ALB[m], dk = 1;
    if (fuzz) { const n = noise(hx * 0.55 + hy * 0.2, hy * 0.5 - hx * 0.1); al = look.skin.map((v, q) => lerp(v, look.hairCol[q], n > 0.42 ? 0.75 : 0.4) * 1); { const q = smooth(-78, -8, hy + 30 * n + 26 * smooth(0, -50, hx)); al = al.map((v, c) => lerp(v, look.skin[c], q)); } }
    if (m === SKIN && look.baby > 0.3) { const q = 0.35 * look.baby * g2(hx, hy, -52, 28, 26, 20); al = [al[0] + 0.16 * q * 2, al[1] - 0.05 * q, al[2] - 0.01 * q]; } // warm cheeks
    if (m === SKIN && look.old) { // lines round the eye, brow and mouth
      const r = Math.hypot(hx + 58, hy + 38), a = Math.atan2(hy + 38, hx + 58); if (r > 8 && r < 34 && Math.abs(a) < 0.9 && Math.abs(Math.sin(a * 7)) < 0.2) dk = 0.72; if (hy < -72 && hx < -40 && Math.abs((hy + 72 + 2 * Math.sin(hx * 0.12)) % 9) < 1.3) dk = 0.8;
      if (Math.abs(hx + 78 - (hy - 30) * 0.28) < 1.6 && hy > 28 && hy < 76) dk = 0.62; if (hx > -66 && hx < -20 && hy > 40 && hy < 100 && Math.abs(Math.sin((hx - hy * 0.4) * 0.28)) < 0.12) dk = 0.8; if (g2(hx, hy, -68, -26, 14, 5) > 0.4) dk *= 0.78;
    }
    if (m === 6 && look.baby > 0.6 && hy < -54) al = look.skin.map((v) => v * 0.6); // soft brows
    if (dk !== 1) al = al.map((v) => v * dk);
    const spec = m === HAIR ? Math.pow(km, 5) * 1.2 : m === LIP ? Math.pow(kw, 14) * 0.7 : Math.pow(kw, 26) * 0.2;
    b.set(x, y, shade(al, L, (km * 0.72 + spec) * o, kc * 1.1 * o, (kw * 0.95 + 0.1) * 0.62 * o, x, y, 8, 0.35));
  }
  const P = (x, y) => headPoint(look, pose, x, y);
  if (look.old) { // glasses
    const c = P(-74, -36), r = 15 * S; for (let a = 0; a < 6.283; a += 0.04) { const X = c[0] + Math.cos(a) * r * 0.62, Y = c[1] + Math.sin(a) * r; b.set(X, Y, [196, 160, 90]); b.set(X + 1, Y, [110, 80, 50]); } const e = P(34, -26), s = [c[0] - f * -r * 0.62, c[1] - 2]; for (let q = -1; q < 1; q++) b.line(s[0], s[1] + q, e[0], e[1] + q, q ? [196, 160, 90] : [100, 72, 46]); b.rect(Math.round(c[0] - 3), Math.round(c[1] - r * 0.6), 2, 5, [255, 255, 255], 0.7);
  }
  if (pose.tear > 0) { const [ax, ay] = P(-74, -30), [bx, by] = P(-70, 70); for (let n = 0; n < 3; n++) { const q = ((t * 0.42 + n / 3) % 1), l = smooth(0, 1, q); if (n / 3 > pose.tear) continue; const X = lerp(ax, bx, l) + Math.sin(l * 6) * 2 * S, Y = lerp(ay, by, l * l); b.line(ax, ay, X, Y, [150, 200, 240], 0.28); b.rect(Math.round(X) - 1, Math.round(Y) - 2, 3, 4, [190, 228, 255]); b.rect(Math.round(X), Math.round(Y) - 2, 1, 2, [255, 255, 255]); } }
}
/** Drawn position of a point on the face; (x, y) are the drawn head's own coordinates. */
export function headPoint(look, pose, x, y) { const S = look.size * (pose.size || 1), f = pose.flip ? -1 : 1, r = pose.rot || 0, fy = lerp(1, 0.58, look.baby), Y = y < -40 ? y : -40 + (y + 40) * fy; return [pose.x + f * (x * Math.cos(r) - Y * Math.sin(r)) * S, pose.y + (x * Math.sin(r) + Y * Math.cos(r)) * S]; }
