// People for the long videos: faces built from their own proportions, real hairstyles, and bodies whose limbs flow into each other.
import { noise, clamp, lerp, smooth, polyField, rng, TAU } from './lib.mjs';
import { PROFILE, spline, SKIN, HAIR, LIP } from './club.mjs';
import { shade, LIGHT } from './people.mjs';

const MX = 180, MY = 215, MS = 2, MW = 430 * MS, MH = 590 * MS, WHITE = 4, IRIS = 5, DARK = 6, GOLD = 7, TOOTH = 8;
const g1 = (y, c, r) => Math.exp(-(((y - c) / r) ** 2)), g2 = (x, y, cx, cy, rx, ry = rx) => Math.exp(-(((x - cx) / rx) ** 2) - ((y - cy) / ry) ** 2);
const field = (p, n = 6) => { const f = polyField(spline(p, n).map(([x, y]) => [(x + MX), (y + MY)]), MW / MS, MH / MS, 3); return (x, y) => f(x + MX, y + MY); };

// ---- hairstyles: closed outlines in head coordinates, each with the way its strands run ----
const fall = (x, y) => (x - 22) / (y < -44 ? Math.sqrt(Math.max(0.06, 1 - ((y + 44) / 132) ** 2)) : 1) * 0.42; // from the parting down
const back = (cx, cy) => (x, y) => Math.atan2(y - cy, x - cx) * 34; // drawn back to one point
const SKULLCAP = [[-66, -132], [-54, -104], [-38, -84], [-22, -60], [-8, -40], [4, -18], [10, 6], [18, 2], [26, -26], [44, -34], [62, -22], [68, 8], [66, 44], [78, 80], [104, 74], [124, 40], [134, -20], [128, -86], [92, -144], [30, -174], [-30, -166]];
const BOB = [[-74, -128], [-58, -96], [-34, -66], [-24, -30], [-22, 14], [-26, 60], [-22, 96], [14, 108], [60, 112], [108, 106], [132, 72], [142, 10], [140, -60], [112, -130], [62, -170], [0, -182], [-50, -166]];
const LONG = [[-72, -130], [-52, -96], [-28, -64], [-16, -24], [-8, 24], [2, 84], [2, 150], [-6, 230], [4, 300], [60, 316], [116, 300], [146, 230], [148, 140], [140, 40], [140, -50], [114, -128], [62, -170], [0, -182], [-50, -166]];
const FRINGE = [[-90, -72], [-60, -60], [-34, -62], [-26, -96], [-30, -140], [-60, -146], [-86, -112]];
export const STYLE = {
  none: [], bob: [[BOB, 54, 20, fall]], bobFringe: [[BOB, 54, 20, fall], [FRINGE, 64, 9, (x, y) => (x + 20) * 0.42 - (y + 100) * 0.1]],
  long: [[LONG, 54, 20, fall]], wavy: [[LONG, 54, 22, (x, y) => fall(x + 9 * Math.sin(y * 0.055) * smooth(-90, -20, y), y)]],
  bun: [[SKULLCAP, 50, 15, back(128, -70)], [[[110, -92], [122, -124], [156, -128], [182, -104], [184, -70], [160, -44], [128, -46], [110, -64]], 40, 30, (x, y) => Math.hypot(x - 146, y + 84) * 0.45 + Math.atan2(y + 84, x - 146) * 3]],
  lowbun: [[SKULLCAP, 50, 15, back(130, 44)], [[[104, 28], [124, 8], [156, 12], [172, 40], [162, 70], [130, 78], [106, 62]], 38, 28, (x, y) => Math.hypot(x - 138, y - 42) * 0.45 + Math.atan2(y - 42, x - 138) * 3]],
  pony: [[SKULLCAP, 50, 15, back(132, -60)], [[[116, -84], [140, -96], [172, -76], [196, -20], [204, 50], [196, 120], [180, 150], [172, 100], [160, 40], [144, -10], [118, -48]], 38, 18, (x, y) => (x - 130 - 60 * Math.sin(clamp((y + 90) / 240) * 1.9)) * 0.5]],
  short: [[[[-66, -122], [-52, -98], [-40, -80], [-20, -66], [-8, -44], [2, -24], [8, 10], [20, 10], [24, -26], [44, -38], [64, -26], [70, 6], [70, 44], [84, 72], [106, 60], [124, 30], [133, -20], [128, -88], [92, -146], [28, -178], [-36, -172], [-74, -150]], 48, 14, (x, y) => (x * 0.35 + y * 0.55) + 6 * noise(x * 0.05, y * 0.05)]],
  crop: [[SKULLCAP, 47, 8, (x, y) => (x * 0.6 + y * 0.6) + 14 * noise(x * 0.14, y * 0.14)]],
  receding: [[[[-10, -112], [-6, -86], [2, -50], [4, -20], [10, 14], [20, 12], [24, -26], [44, -38], [64, -26], [70, 6], [70, 44], [84, 72], [106, 60], [124, 30], [132, -20], [126, -86], [92, -140], [44, -166], [10, -156]], 47, 10, (x, y) => (x * 0.35 + y * 0.55) + 6 * noise(x * 0.05, y * 0.05)]],
  fuzz: [], tuft: [[[[-34, -148], [-20, -126], [10, -120], [40, -116], [74, -110], [108, -92], [124, -60], [128, -86], [98, -138], [40, -170], [-10, -166]], 47, 7, (x, y) => (x * 0.5 + y * 0.35) + 8 * noise(x * 0.07, y * 0.07)]],
  curly: 'curls', cloud: 'curls',
};
const REACH = { curly: { r: 9, puff: 1, n: 520 }, cloud: { r: 11, puff: 1.12, n: 520 } };
const BEARD = [[-92, 64], [-70, 56], [-46, 62], [-20, 44], [6, 14], [16, -10], [26, 0], [26, 40], [12, 86], [-14, 112], [-56, 128], [-92, 124], [-102, 104], [-96, 92], [-82, 88], [-80, 78]];

const maps = {};
/** f: how this face is built. nose, bridge, lips, chin, brow, cheek are offsets around 0; heavy fills the jaw. */
function faceMap(look, face) {
  const F = look.f || {}, key = JSON.stringify([F, look.style, look.beard || 0, look.lash || 0, face]); if (maps[key]) return maps[key];
  const smile = face === 'smile', talk = face === 'talk', shut = face === 'shut' || face === 'calm', N = F.nose || 0, lipsize = 1 + (F.lips || 0);
  const pf = PROFILE.map(([x, y]) => { if (x > -50 || y > 126) return [x, y]; const d = N * 9 * g1(y, 18, 15) - (F.bridge || 0) * 9 * g1(y, -18, 20) + (F.brow || 0) * -6 * g1(y, -64, 14) - (F.chin || 0) * 9 * g1(y, 106, 18) - (F.forehead || 0) * 6 * g1(y, -100, 24) + (1 - lipsize) * 7 * g1(y, 70, 16) + (smile ? 3 * g1(y, 70, 14) : 0) + 4 * g1(y, 58, 6) * (1 - lipsize); return [x + d, y]; });
  const pl = field(pf), h = new Float32Array(MW * MH), mat = new Uint8Array(MW * MH), occ = new Float32Array(MW * MH).fill(1), hv = F.heavy || 0;
  const jaw = (x) => (x < 10 ? lerp(124 + 5 * hv, 90 + 14 * hv, (x + 84) / 94) : (90 + 14 * hv) - 62 * smooth(10, 48, x));
  const cap0 = field(SKULLCAP), beard = look.beard ? field(BEARD) : null, my0 = 69, corner = smile ? -66 : -78;
  for (let j = 0; j < MH; j++) for (let i = 0; i < MW; i++) {
    const x = i / MS - MX, y = j / MS - MY, k = j * MW + i, d = pl(x, y); if (d <= 0) continue;
    const u = 1 - Math.min(d, 62) / 62, dome = 62 * Math.sqrt(1 - u * u), s = y - jaw(x), soft = lerp(3, 26, smooth(-60, 34, x)), nk = x > -86 && y > 20 ? smooth(-soft, soft, s) : 0; let m = SKIN;
    let zf = dome + (5 + 3 * (F.cheek || 0)) * g2(x, y, -46, 6, 34, 26) - 12 * g2(x, y, -70, -38, 17, 12) + (5 + 4 * (F.brow || 0)) * g2(x, y, -78, -62, 22, 8) + 8 * g2(x, y, -92 + N * 5, 23, 10, 8) - 4 * g2(x, y, -78 + N * 5, 25, 6, 11) + 5 * g2(x, y, -104 + N * 8, 19, 9, 8) - (0.8 - 3 * hv + 1.4 * (F.hollow || 0)) * g2(x, y, -36, 56, 32, 24) + 7 * g2(x, y, -86, 108, 14) - 4 * g2(x, y, -82, 80, 7, 12) + (4 + 5 * hv) * g2(x, y, -16, 82, 44, 18) - 3 * g2(x, y, -40, -80, 20, 26);
    if (smile) zf += 6 * g2(x, y, -54, 26, 24, 16) - 6 * g2(x, y, -72, 52, 5, 16);
    const zn = dome * 0.8 - 14 + 6 * g2(x, y, 64, 170, 14, 90); let z = lerp(zf, zn, nk);
    if (nk > 0) occ[k] = lerp(1, lerp(0.42, 1, smooth(0, 58, s)), nk * (1 - 0.8 * smooth(-10, 50, x)));
    if (nk < 0.5) {
      const mouth = my0 + (x + 97) * (smile ? -0.3 : 0.05) + (smile ? 6 : 0), lt = clamp((corner - x) / 18), up = mouth - y, dn = y - mouth, U = 9 * lipsize * lt + 0.8, D = 11 * lipsize * lt + 0.8, open = talk ? 7 * lt : 0;
      if (x < corner && ((up >= 0 && up < U) || (dn >= 0 && dn < D + open))) { m = LIP; z += 4.5 * Math.sqrt(lt) * (1 - Math.abs(up >= 0 ? up / U - 0.5 : (dn - open) / D - 0.5)); }
      if (talk && x < corner - 1 && dn > -1 && dn < open) m = dn < 2.2 && lt > 0.25 ? TOOTH : DARK; else if (x < corner + 3 && Math.abs(y - mouth) < 0.9) m = DARK;
      const nx = -100 + N * 7; if (((x - nx) / 5.6) ** 2 + ((y - 28.8 - (x - nx) * 0.1) / 2.3) ** 2 < 1) m = DARK;
      const ex = x + 80, lid = (F.eye || 0) + 6.4, eo = clamp(ex / 21), top = -39 - lid * Math.sin(Math.min(1, eo * 1.7 + 0.35) * Math.PI * 0.62) * (1 - eo * eo * 0.75), bot = -36 + 3.6 * Math.sin(eo * Math.PI * 0.8);
      if (ex > 0 && ex < 21) {
        if (shut) { const ly = -37 + 4.6 * Math.sin(eo * Math.PI * 0.75); if (y > top - 1 && y < ly) z += 4; if (Math.abs(y - ly) < 1.3) m = DARK; }
        else { if (y > top && y < bot) { const q = Math.hypot((ex - 4.8) / 5, (y + 40.5) / 6.8); m = q < 0.5 ? DARK : q < 1 ? IRIS : WHITE; if (Math.hypot(ex - 4, y + 43.6) < 1.5) m = TOOTH; z += 3; } if (y <= top && y > top - 2.2) m = DARK; if (y <= top - 2.6 && y > top - 5) z -= 3; }
      }
      if (look.lash && ex > -7 && ex <= 1 && Math.abs(y - (shut ? -35 - ex * 0.5 : top - 1 + ex * 0.4)) < 1.1) m = DARK;
      const bt = 1 + 0.6 * (F.brow || 0), by = -62 - 4.6 * Math.sin(clamp((x + 88) / 44) * 2.4) + 3 - (smile ? 2 : 0); if (x > -86 && x < -46 && Math.abs(y - by) < lerp(2.6, 1, clamp((x + 84) / 38)) * bt + (noise(x * 0.9, y * 0.4) - 0.5) * 1.4) m = 9;
      const eu = (x - 42) * 0.97 + y * 0.2, ev = y * 0.97 - (x - 42) * 0.2 + 4, er = Math.hypot(eu / 14, ev / 24); if (er < 1) z = Math.max(z, 62) + (7 * Math.exp(-(((er - 0.8) / 0.18) ** 2)) + 4 * g2(eu, ev, -6, 3, 4, 6) - 7 * g2(eu, ev, 1, 1, 5, 8)) * smooth(1, 0.86, er);
      if (look.ring && Math.hypot(x - 36, y - 26) < 3.4) { m = GOLD; z = 78; }
    }
    if (beard && m !== LIP && m !== TOOTH && m !== DARK) { const q = beard(x, y) + (noise(x * 0.35, y * 0.35) - 0.5) * 7; if (q > 0 && (look.beard > 1 || noise(x * 1.1, y * 1.1) > 0.3)) { m = HAIR; z += Math.min(6, q) * 0.7 * look.beard + 1.4 * (noise(x * 0.5 + y * 0.2, y * 0.3) - 0.5) * look.beard; occ[k] *= 0.9; } }
    if (look.style === 'fuzz' && m === SKIN && nk < 0.5) { const q = cap0(x, y); if (q > -6 && smooth(-6, 34, q) * 0.9 + 0.1 > noise(x * 0.7 + y * 0.3, y * 0.5 - x * 0.2)) m = 10; }
    h[k] = z; mat[k] = m;
  }
  const st = STYLE[look.style || 'none'];
  if (st === 'curls') { const C = REACH[look.style], cap = field(SKULLCAP), R = rng(17); for (let j = 0; j < MH; j++) for (let i = 0; i < MW; i++) { const d = cap(i / MS - MX, j / MS - MY); if (d > 3) { const k = j * MW + i; h[k] = 40; mat[k] = HAIR; occ[k] = 0.45; } } for (let n = 0, q = 0; q < 9000 && n < C.n; q++) { const a = R() * TAU, rr = Math.sqrt(R()) * 1.04 * C.puff, cx = 34 + Math.cos(a) * 108 * rr, cy = -50 + Math.sin(a) * 124 * rr; if (cap(cx, cy) < (cx > 60 || cy < -130 ? -16 * C.puff : 1)) continue; n++; const r = C.r * (0.75 + R() * 0.5), z0 = 42 + R() * 16;
      for (let j = Math.floor((cy - r + MY) * MS); j <= (cy + r + MY) * MS; j++) for (let i = Math.floor((cx - r + MX) * MS); i <= (cx + r + MX) * MS; i++) { if (i < 0 || j < 0 || i >= MW || j >= MH) continue; const dx = i / MS - MX - cx, dy = j / MS - MY - cy, w = r * r - dx * dx - dy * dy; if (w <= 0) continue; const z = z0 + Math.sqrt(w) * 0.9 + 0.9 * Math.sin(Math.hypot(dx, dy) * 1.3 + Math.atan2(dy, dx) + n), k = j * MW + i; if (z > h[k]) { h[k] = z; mat[k] = HAIR; occ[k] = 0.42 + 0.58 * clamp(Math.sqrt(w) / r * 1.5); } } }
  } else for (const [poly, z0, th, flow] of st) { const f = field(poly); for (let j = 0; j < MH; j++) for (let i = 0; i < MW; i++) {
      const x = i / MS - MX, y = j / MS - MY; let d = f(x, y); if (d < -4) continue; const u = flow(x, y), a = noise(u * 1.0 + 60, y * 0.012 + x * 0.004), c = noise(u * 2.7 + 90, y * 0.02); d += (a - 0.5) * 8; if (d <= 0) continue;
      const q = clamp(d / 30), k = j * MW + i; h[k] = z0 + th * Math.sqrt(1 - (1 - q) ** 2) + (a * 4.6 + c * 2) * clamp(d / 7); mat[k] = HAIR; occ[k] = 0.5 + 0.5 * clamp(0.25 + a * 1.1) * clamp(0.5 + d / 14); } }
  return (maps[key] = { h, mat, occ });
}

/** Drawn head to map: a child has a high round forehead, a small low face and a thin neck. */
function warp(b, x, y) {
  if (b <= 0) return [x, y]; const fy = lerp(1, 0.58, b), cut = 122 * fy - 40 * (1 - fy); let Y = y < -40 ? y : y < cut ? -40 + (y + 40) / fy : 122 + (y - cut), X = x;
  if (x < -70 && y > -30) X = -70 + (x + 70) / lerp(1, 0.6, b * smooth(-30, 0, y)); if (y < -48) X = x + 13 * b * g1(y, -92, 34) * smooth(40, -50, x);
  if (Y > 58 && Y < 134 && x < 0) X -= 14 * b * smooth(58, 100, Y) * smooth(134, 118, Y); if (Y > 96) { const k = b * 0.3 * smooth(96, 150, Y); X = 62 + (X - 62) / (1 - k); }
  const e = 0.34 * b * g2(x, y, -72, -38, 24, 18); return [X + (-71 - X) * e, Y + (-39 - Y) * e];
}
const unY = (b, y) => { const fy = lerp(1, 0.58, b); return y < -40 ? y : y < 122 ? -40 + (y + 40) * fy : 122 * fy - 40 * (1 - fy) + y - 122; };
/** Where a point of the face lands on the picture. */
export function headPoint(look, pose, x, y) { const S = look.size * (pose.size || 1), f = pose.flip ? -1 : 1, r = pose.rot || 0, Y = unY(look.baby, y); return [pose.x + f * (x * Math.cos(r) - Y * Math.sin(r)) * S, pose.y + (x * Math.sin(r) + Y * Math.cos(r)) * S]; }

/** pose { x, y, rot, size, flip, face: rest | shut | smile | talk, tear, body, only: 'hair' redraws hair lying over clothes } */
export function person(b, look, light, t, pose) {
  const { h, mat, occ } = faceMap(look, pose.face || 'rest'), S = look.size * (pose.size || 1), f = pose.flip ? -1 : 1, rot = pose.rot || 0, ca = Math.cos(rot), sa = Math.sin(rot), L = LIGHT[light] || light, only = pose.only === 'hair', bust = pose.body !== false && !only;
  const at = (i, j) => (i < 0 || j < 0 || i >= MW || j >= MH ? 0 : h[j * MW + i]), R = 400 * S, x0 = Math.max(1, Math.floor(pose.x - R)), x1 = Math.min(b.w - 1, Math.ceil(pose.x + R)), y0 = Math.max(1, Math.floor(pose.y - 230 * S)), y1 = Math.min(b.h - 1, Math.ceil(pose.y + R));
  const wd = (look.wide || 1) * lerp(1, 0.72, look.baby), [jx, jy] = [pose.x + f * lerp(74, 66, look.baby) * S, pose.y + unY(look.baby, 150) * S], collar = (x, y) => { const u = (x - jx) * f / S, q = clamp(Math.abs(u) / (176 * wd)); return (y - jy) / S - 34 * smooth(0.2, 0.75, q) - 96 * (1 - Math.sqrt(Math.max(0, 1 - q ** 5))) + 6 * g1(u, 0, 50); };
  const W = x1 - x0 + 2, idx = new Int32Array(W * (y1 - y0 + 2)).fill(-1), id = (x, y) => idx[(y - y0) * W + x - x0];
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
    const dx = (x - pose.x) * f / S, dy = (y - pose.y) / S, lx = dx * ca + dy * sa, ly = -dx * sa + dy * ca, [mx, my] = warp(look.baby, lx, ly), i = Math.round((mx + MX) * MS), j = Math.round((my + MY) * MS);
    if (i < 2 || j < 2 || i >= MW - 2 || j >= MH - 2) continue; const k = j * MW + i, m = mat[k]; if (!m) continue; if (only && m === HAIR && my < 60) { idx[(y - y0) * W + x - x0] = -2; continue; } if (only ? m !== HAIR : m !== HAIR && my > (bust ? 330 : pose.cut || 190)) continue; idx[(y - y0) * W + x - x0] = k;
  }
  const e0 = Math.max(2, Math.round(2 / S)), sr = sa * f, paint = (hairOnly) => { for (let y = y0 + 1; y < y1 - 1; y++) for (let x = x0 + 1; x < x1 - 1; x++) {
    const k = id(x, y); if (k < 0) continue; const m = mat[k]; if (hairOnly && m !== HAIR) continue; const i = k % MW, j = (k - i) / MW;
    if (id(x - 1, y) === -1 || id(x + 1, y) === -1 || id(x, y - 1) === -1 || id(x, y + 1) === -1) { b.set(x, y, [24, 9, 24]); continue; }
    const e = m === HAIR ? Math.max(1, e0 >> 1) : e0 + 1, gx = ((at(i + e, j) - at(i - e, j)) / (e / MS * 2)) * f, gy = (at(i, j + e) - at(i, j - e)) / (e / MS * 2), sx = gx * ca - gy * sr, sy = gx * sr + gy * ca, l = Math.sqrt(sx * sx + sy * sy + 1), nx = -sx / l, ny = -sy / l, nz = 1 / l;
    const o = occ[k], K = pose.keySide ?? -1, km = Math.max(0, nx * 0.74 * K + ny * -0.42 + nz * 0.36), kc = Math.max(0, nx * -0.86 * K + ny * 0.22 + nz * 0.08), kw = Math.max(0, nx * 0.35 * K + ny * -0.5 + nz * 0.72), hx = i / MS - MX, hy = j / MS - MY;
    let al = m === SKIN ? look.skin : m === HAIR ? look.hair : m === IRIS ? look.iris : m === LIP ? look.lip || look.skin.map((v, q) => v * [1.02, 0.66, 0.68][q]) : m === 9 ? look.hair.map((v, q) => lerp(v * 0.8, look.skin[q] * 0.5, look.baby)) : m === 10 ? look.skin.map((v, q) => lerp(v, look.hair[q], 0.5)) : m === GOLD ? [1.2, 0.85, 0.3] : m === DARK ? [0.09, 0.04, 0.09] : [1, 0.97, 0.95], dk = 1;
    if (m === SKIN) { const q = (0.16 + 0.24 * look.baby) * g2(hx, hy, -50, 26, 26, 20); al = [al[0] + 0.22 * q, al[1] - 0.1 * q, al[2] - 0.06 * q]; if (look.freckle && noise(hx * 0.42, hy * 0.42) > 0.78 && g2(hx, hy, -62, 14, 34, 22) > 0.3) dk = 0.82; }
    if (m === SKIN && look.old) { const r = Math.hypot(hx + 58, hy + 38), a = Math.atan2(hy + 38, hx + 58), w = 1 - 0.7 * look.old; if (r > 8 && r < 32 && Math.abs(a) < 0.8 && Math.abs(Math.sin(a * 7)) < 0.18) dk = lerp(1, 0.78, look.old); if (hy < -74 && hx < -44 && Math.abs((hy + 74 + 2 * Math.sin(hx * 0.12)) % 10) < 1.1) dk = Math.min(dk, lerp(1, 0.84, look.old)); if (Math.abs(hx + 76 - (hy - 30) * 0.28) < 1.5 && hy > 30 && hy < 74) dk = Math.min(dk, lerp(1, 0.7, look.old)); if (g2(hx, hy, -68, -26, 14, 5) > 0.4) dk *= lerp(1, 0.86, look.old); }
    if (dk !== 1) al = al.map((v) => v * dk); const spec = m === HAIR ? Math.pow(km, 6) * 0.9 : m === LIP ? Math.pow(kw, 14) * 0.6 : Math.pow(kw, 26) * 0.16;
    b.set(x, y, shade(al, L, (km * 0.72 + spec) * o, kc * 1.0 * o, (kw * 0.95 + 0.1) * 0.62 * o, x, y, 9, 0.35));
  } };
  paint(only);
  if (bust) { for (let y = Math.max(0, Math.floor(jy - 40 * S)); y < b.h; y++) for (let x = Math.max(0, Math.floor(jx - 230 * wd * S)); x < Math.min(b.w, jx + 230 * wd * S); x++) {
      const u = (x - jx) * f / S, side = 176 * wd, d0 = collar(x, y), e = side - Math.abs(u), dd = Math.min(d0, e * 0.9), d = d0 > 0 && e > 0 ? dd : -1; if (d < 0) continue;
      const rib = d0 < 14 && Math.abs(u) < 74, V = (y - jy) / S, fold = Math.sin(u * 0.05 + V * 0.02 + 3 * noise(u * 0.014 + 9, V * 0.012)), n = rib ? ((Math.round(u / 3) & 1) ? 0.3 : -0.1) : fold * 0.4, r = clamp(d / 64), nx = -Math.sign(u) * (1 - r) * f, lit = clamp(0.45 + 0.35 * nx * -(pose.keySide ?? -1) * -1 - n * 0.35 + 0.2 * (1 - clamp(d0 / 80)));
      b.set(x, y, d < 1.5 / S || (Math.abs(d0 - 14) < 0.7 && Math.abs(u) < 74) ? [22, 12, 28] : shade(rib ? look.cloth.map((v) => v * 0.82) : look.cloth, L, lit * 0.72 * lerp(0.6, 1, r), clamp(0.2 + n * 0.3) * (1 - r) * 0.7, 0.26 + lit * 0.2, x, y));
    }
    paint(true); }
  const P = (x, y) => headPoint(look, pose, x, y);
  if (look.glasses && !only) { const c = P(-74, -37), r = 15 * S; for (let a = 0; a < TAU; a += 0.04) { const X = c[0] + Math.cos(a) * r * 0.62, Y = c[1] + Math.sin(a) * r; b.set(X, Y, [150, 110, 70]); if (S > 0.4) b.set(X + 1, Y, [90, 60, 46]); } const e = P(34, -28); b.line(c[0] + f * r * 0.62, c[1] - 2, e[0], e[1], [150, 110, 70]); if (S > 0.4) b.line(c[0] + f * r * 0.62, c[1] - 1, e[0], e[1] + 1, [90, 60, 46]); }
  if (pose.tear > 0) { const [ax, ay] = P(-70, -30), [bx, by] = P(-66, 62), q = (t * 0.16) % 1, l = smooth(0, 1, q), X = lerp(ax, bx, l), Y = lerp(ay, by, l); b.line(ax, ay, X, Y, [170, 210, 240], 0.35 * pose.tear); b.rect(Math.round(X) - 1, Math.round(Y) - 1, 2, 3, [214, 236, 255], pose.tear * (1 - smooth(0.85, 1, q))); }
}

// ---- whole bodies ----
/** Angles in radians from straight down, positive = the way the person faces. */
export const POSE = {
  stand: (t) => ({ lean: 0.02, thigh: [0.04, -0.05], shin: [0, -0.06], arm: [0.08 + 0.02 * Math.sin(t * 0.9), -0.04], fore: [0.28, 0.2], bob: Math.sin(t * 1.1) * 0.002 }),
  walk: (p, a = 1) => { const s = Math.sin(p), c = Math.cos(p); return { lean: 0.05 * a, thigh: [0.44 * s * a, -0.44 * s * a], shin: [0.44 * s * a - (0.12 + 0.5 * Math.max(0, c)) * a, -0.44 * s * a - (0.12 + 0.5 * Math.max(0, -c)) * a], arm: [-0.38 * s * a, 0.38 * s * a], fore: [-0.38 * s * a + 0.4, 0.38 * s * a + 0.4], bob: 0.01 * Math.abs(c) }; },
  toddle: (p) => { const s = Math.sin(p), c = Math.cos(p); return { lean: 0.08 + 0.05 * Math.sin(p * 0.5), thigh: [0.36 * s + 0.08, -0.36 * s + 0.08], shin: [0.36 * s - 0.2 * Math.max(0, c), -0.36 * s - 0.2 * Math.max(0, -c)], arm: [1.5 + 0.12 * s, 1.3 - 0.12 * s], fore: [2.0 + 0.1 * s, 1.8], bob: 0.01 * Math.abs(c) }; },
  sit: (t) => ({ lean: -0.04 + 0.01 * Math.sin(t * 0.9), thigh: [1.5, 1.44], shin: [0.04, 0.14], arm: [0.42, 0.34], fore: [1.3, 1.22], bob: 0, sit: 1 }),
  cradle: (t) => ({ lean: 0.0, thigh: [1.5, 1.44], shin: [0.04, 0.14], arm: [0.3, 0.5], fore: [1.75, 1.95], bob: 0, sit: 1 }),
  lap: (t) => ({ lean: 0.24, thigh: [0.06, -0.08], shin: [0, -0.1], arm: [0.9, 0.8], fore: [1.5, 1.4], bob: 0 }),
};
/** One solid shape made of overlapping round parts [from, to, r0, r1, colour]; join [point, radius] is where it grows out of the body, so no line is drawn there. */
  export function shape(b, light, parts, { dark = 1, blend = 4, join = null, soleY = null, keySide = -1, mark = null, cf = null } = {}) {
  const L = LIGHT[light] || light;
    const kk = blend; let X0 = 1e9, X1 = 0, Y0 = 1e9, Y1 = 0; for (const [a, c, r, q] of parts) { const m = Math.max(r, q) + 3; X0 = Math.min(X0, a[0] - m, c[0] - m); X1 = Math.max(X1, a[0] + m, c[0] + m); Y0 = Math.min(Y0, a[1] - m, c[1] - m); Y1 = Math.max(Y1, a[1] + m, c[1] + m); }
    const sd = (X, Y) => { let s = 0, near = 9e9, col = parts[0][4]; for (const [a, c, r, q, cl] of parts) { const vx = c[0] - a[0], vy = c[1] - a[1], w = clamp(((X - a[0]) * vx + (Y - a[1]) * vy) / (vx * vx + vy * vy || 1)), d = Math.hypot(X - a[0] - vx * w, Y - a[1] - vy * w) - lerp(r, q, w); if (d < near) { near = d; col = cl; } s += Math.exp(-d / kk * 2.6); } return [-Math.log(s) * kk / 2.6, col]; }, Rm = Math.max(...parts.map((p) => Math.max(p[2], p[3])));
    for (let yy = Math.max(1, Math.floor(Y0)); yy <= Math.min(b.h - 2, Y1); yy++) for (let xx = Math.max(1, Math.floor(X0)); xx <= Math.min(b.w - 2, X1); xx++) {
      if (soleY !== null && yy > soleY) continue; let [d, col] = sd(xx, yy); if (d > 0) continue; if (cf) col = cf(xx, yy, col); const i = yy * b.w + xx, q = join ? Math.hypot(xx - join[0][0], yy - join[0][1]) / join[1] : 9, merge = join && mark && mark[i] ? smooth(1.25, 0.6, q) : 0;
      if (d > -1.15 && merge < 0.4) { b.set(xx, yy, [22, 11, 26]); if (mark) mark[i] = 1; continue; } if (merge > 0.75 && d > -2.5) continue;
      const gx = (sd(xx + 1, yy)[0] - sd(xx - 1, yy)[0]) / 2, gy = (sd(xx, yy + 1)[0] - sd(xx, yy - 1)[0]) / 2, e = clamp(1 + d / Rm) * (1 - 0.6 * merge), nx = gx * e, ny = gy * e, nz = Math.sqrt(Math.max(0, 1 - e * e)), fold = (noise(xx * 0.13, yy * 0.08) - 0.5) * 0.22 * (1 - merge);
      const km = Math.max(0, nx * 0.74 * keySide + ny * -0.42 + nz * 0.42 + fold), kc = Math.max(0, nx * -0.86 * keySide + ny * 0.2 + nz * 0.08), kw = Math.max(0, ny * -0.5 + nz * 0.72); b.set(xx, yy, shade(col, L, km * 0.8 * dark, kc * dark, (kw * 0.95 + 0.1) * 0.62 * dark, xx, yy, 9, 0.35)); if (mark) mark[i] = 1;
    }
  }
/** o: x, y = ground under the hips; seat = how high the hips are when sitting; hands: targets for the two hands, or a function of the lips that returns them (props.mjs); carry(b, hand, elbow) draws what the arms hold, between body and near arm. */
export function figure(b, look, light, t, { x, y, H, pose, flip = false, trousers, shoes, face = 'rest', rot = 0, tear = 0, keySide = flip ? 1 : -1, seat = null, headAt = null, hands: grab = null, feet = null, carry = null, skirt = look.skirt || 0 }) {
  const L = LIGHT[light] || light, f = flip ? 1 : -1, bb = look.baby, wd = look.wide || 1, leg = lerp(0.47, 0.33, bb) * H, tor = lerp(0.29, 0.31, bb) * H, headH = lerp(0.15, 0.275, bb) * H, k = lerp(1, 1.16, bb) * H, armL = lerp(0.35, 0.27, bb) * H, TR = trousers || look.legs || [0.3, 0.34, 0.52], SH = shoes || look.shoes || [0.7, 0.62, 0.58];
  const S = headH / 292, hr = rot - pose.lean * 0.5, ny0 = unY(bb, 152), nx0 = 70; pose = { ...pose, arm: [...pose.arm], fore: [...pose.fore], thigh: [...pose.thigh], shin: [...pose.shin] };
  if (headAt) { const a = pose.lean; x = headAt[0] - (f * Math.sin(a) * tor + f * (nx0 * Math.cos(hr) - ny0 * Math.sin(hr)) * S - f * 40 * Math.sin(hr) * S); seat = headAt[1] - (-Math.cos(a) * tor - (nx0 * Math.sin(hr) + ny0 * Math.cos(hr)) * S - 40 * Math.cos(hr) * S); }
  const go = (p, a, l) => [p[0] + f * Math.sin(a) * l, p[1] + Math.cos(a) * l], hip = [x, seat !== null ? seat : y - (pose.sit ? leg * 0.53 : leg * 0.985) - pose.bob * H + (pose.drop || 0) * H], up = (l) => [hip[0] + f * Math.sin(pose.lean) * l, hip[1] - Math.cos(pose.lean) * l], neck = up(tor), mark = new Uint8Array(b.w * b.h);
  const solid = (parts, o = {}) => shape(b, L, parts, { keySide, mark, ...o, blend: (o.blend ?? 0.02) * H });
  // hands and feet that must touch something are solved backwards from the thing they touch
  const bend = (p, to, l1, l2, way) => { const dx = (to[0] - p[0]) * f, dy = to[1] - p[1], d = clamp(Math.hypot(dx, dy), Math.abs(l1 - l2) + 0.5, l1 + l2 - 0.5), a = Math.atan2(dx, dy) + way * Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)), m = [Math.sin(a) * l1, Math.cos(a) * l1]; return [a, Math.atan2(dx - m[0], dy - m[1])]; };
  { const nb = up(tor), hx = nb[0] + f * (nx0 * Math.cos(hr) - ny0 * Math.sin(hr)) * S, hy = nb[1] - (nx0 * Math.sin(hr) + ny0 * Math.cos(hr)) * S, hp = { x: hx, y: hy, rot: hr, size: S / look.size, flip }; if (typeof grab === 'function') grab = grab(headPoint(look, hp, -99, 69), headPoint(look, hp, -106, 30)); } // hands given as a function are told where the lips and the nostrils are
  if (grab) grab.forEach((g, i) => { if (g) [pose.arm[i], pose.fore[i]] = bend(up(tor * 0.86), g, armL * 0.48, armL * 0.43 + 0.02 * k, -1); }); if (feet) feet.forEach((g, i) => { if (g) [pose.thigh[i], pose.shin[i]] = bend(hip, g, leg * 0.5, leg * 0.44, 1); });
  const lw = 1 + (wd - 1) * 0.6, legs = (i, dark) => { const kn = go(hip, pose.thigh[i], leg * 0.5), an = go(kn, pose.shin[i], leg * 0.44), ft = pose.foot ? pose.foot[i] : 0, toe = [an[0] + f * 0.052 * k * Math.cos(ft), an[1] + 0.016 * k + 0.05 * k * Math.sin(ft)]; const sk = look.bare || skirt ? look.skin : TR;
    solid([[[an[0] - f * 0.006 * k, an[1] + 0.012 * k], toe, 0.02 * k, 0.0155 * k, SH]], { dark, soleY: ft ? null : an[1] + 0.03 * k }); solid([[hip, kn, 0.05 * k * lw, 0.035 * k * lw, sk], [kn, an, 0.034 * k * lw, 0.0215 * k, sk]], { dark, blend: 0.012, join: [hip, 0.075 * k] }); return [kn, an]; };
  const sh = up(tor * 0.86), hands = [], elbows = [], arms = (i, dark) => { const el = go(sh, pose.arm[i], armL * 0.48), hn = go(el, pose.fore[i], armL * 0.43), cl = look.cloth, cuff = [lerp(el[0], hn[0], 0.86), lerp(el[1], hn[1], 0.86)], tip = go(hn, pose.fore[i] + 0.12, 0.034 * k), th = go(hn, pose.fore[i] + 0.8, 0.02 * k);
    solid([[cuff, hn, 0.0135 * k, 0.0165 * k, look.skin], [hn, tip, 0.0165 * k, 0.0095 * k, look.skin], [hn, th, 0.008 * k, 0.0065 * k, look.skin]], { dark, blend: 0.006 }); solid([[sh, el, 0.033 * k * lw, 0.024 * k * lw, cl], [el, cuff, 0.024 * k * lw, 0.0185 * k, cl]], { dark, blend: 0.01, join: [sh, 0.05 * k] }); hands[i] = tip; elbows[i] = el; };
  const nb = up(tor * 1.0), hx = nb[0] - (-f) * (nx0 * Math.cos(hr) - ny0 * Math.sin(hr)) * S, hy = nb[1] - (nx0 * Math.sin(hr) + ny0 * Math.cos(hr)) * S, HP = { x: hx, y: hy, rot: hr, size: S / look.size, flip, body: false, face, tear, keySide, cut: 200 };
  if (!pose.oneArm) arms(1, 0.6); legs(1, 0.66); person(b, look, L, t, HP);
  const ln = legs(0, 1);
  if (skirt) { const mid = pose.sit ? [lerp(hip[0], ln[0][0], 0.92), lerp(hip[1], ln[0][1], 0.92)] : [hip[0] + f * 0.006 * H, hip[1] + skirt * H]; solid([[hip, mid, 0.062 * k * wd, pose.sit ? 0.05 * k : 0.078 * k * wd, look.legs || cl]].concat(pose.sit ? [[mid, [mid[0] + f * 0.006 * H, mid[1] + skirt * 0.62 * H], 0.05 * k, 0.052 * k, look.legs || cl]] : []), { blend: 0.012, join: [hip, 0.07 * k] }); }
  const fem = look.fem ? 1 : 0, belly = look.belly || 0, cl = look.cloth;
  solid([[up(tor * 0.06), up(tor * 0.24), (0.056 + 0.004 * fem) * k * wd, 0.055 * k * wd, skirt ? cl : cl], [[up(tor * 0.3)[0] + f * (0.012 * belly) * k, up(tor * 0.3)[1]], up(tor * 0.56), (0.05 + 0.016 * belly - 0.004 * fem) * k * wd, 0.056 * k * wd, cl], [[up(tor * 0.66)[0] + f * 0.01 * k, up(tor * 0.66)[1]], up(tor * 0.8), 0.057 * k * wd, 0.05 * k * wd, cl], [up(tor * 0.86), up(tor * 1.0), 0.044 * k * wd, 0.026 * k, cl]], { blend: 0.03 });
  if (STYLE[look.style] !== 'curls') person(b, look, L, t, { ...HP, only: 'hair' });
  if (carry) { const el = go(sh, pose.arm[0], armL * 0.48), hn = go(el, pose.fore[0], armL * 0.43); carry(b, hn, el, S); }
  arms(0, 1);
  return { hand: hands[0], elbow: elbows[0], hip, neck: nb, head: headPoint(look, HP, 24, -112), pose: HP, S, knee: ln[0], foot: ln[1], shoulder: sh };
}

// ---- the family in "A whole life in one brain" ----
const mix = (a, b, k) => a.map((v, i) => lerp(v, b[i], k)), INK = [0.15, 0.12, 0.17], SNOW = [0.9, 0.89, 0.92], PEACH = [0.98, 0.76, 0.62], EB = [0.24, 0.15, 0.11];
const MEI = { nose: 0.9, bridge: 0.55, lips: -0.18, chin: -0.25, forehead: 0.4, brow: -0.35, cheek: 0.5, eye: -1.2 };
const TINY = { nose: 1.7, bridge: 0.7, lips: -0.25, chin: -1.1, forehead: 0.7, brow: -1, cheek: 1.2, eye: 0 };
const base = { baby: 0, size: 1, iris: EB, skin: PEACH, hair: INK, f: MEI, lash: 1, fem: 1, wide: 0.9, legs: [0.32, 0.36, 0.56] };
const DRESS = [[0.96, 0.92, 0.8], [0.98, 0.8, 0.42], [0.98, 0.8, 0.42], [0.4, 0.7, 0.66], [0.94, 0.5, 0.42], [0.42, 0.6, 0.86], [0.56, 0.72, 0.42], [0.96, 0.7, 0.3]];
export const CAST = {
  /** the person whose brain this is: straight dark hair that greys, a small nose, warm pale skin */
  you: (age, cloth) => {
    if (age < 13) return { ...base, baby: age < 1 ? 1 : lerp(0.88, 0.14, clamp((age - 1) / 12)), size: lerp(0.62, 0.93, Math.pow(clamp(age / 13), 0.6)), style: age < 0.8 ? 'fuzz' : age < 3 ? 'crop' : age < 6 ? 'bobFringe' : 'pony', f: age < 1 ? TINY : MEI, cloth: cloth || DRESS[Math.min(7, Math.floor(age))], lash: age > 2 ? 1 : 0, wide: age < 4 ? 1.05 : 0.95 };
    const g = smooth(44, 72, age); return { ...base, style: age < 16 ? 'pony' : age < 24 ? 'long' : age < 33 ? 'wavy' : age < 40 ? 'lowbun' : age < 60 ? 'bob' : 'lowbun', hair: mix(INK, SNOW, g), old: smooth(48, 74, age), glasses: age > 60, cloth: cloth || [0.3, 0.4, 0.6], wide: lerp(0.88, 1.02, smooth(20, 60, age)), ring: age > 16 };
  },
  gran: { ...base, style: 'bun', hair: [0.8, 0.79, 0.84], old: 1, glasses: true, cloth: [0.62, 0.36, 0.5], legs: [0.38, 0.3, 0.42], skirt: 0.3, wide: 1.08, f: { ...MEI, chin: 0.1, heavy: 0.4 }, skin: [0.94, 0.72, 0.58] },
  mum: { ...base, style: 'bob', cloth: [0.34, 0.56, 0.5], legs: [0.5, 0.44, 0.4], wide: 0.95 },
  mumOld: { ...base, style: 'bob', hair: mix(INK, SNOW, 0.75), old: 0.8, cloth: [0.34, 0.56, 0.5], legs: [0.5, 0.44, 0.4], wide: 1.04 },
  /** best friend, later partner: big build, red hair, freckles, a beard once grown */
  tom: (age, cloth) => { const g = smooth(48, 74, age), kid = age < 13; return { baby: kid ? 0.42 : age < 18 ? 0.06 : 0, size: kid ? 0.88 : 1.02, style: kid ? 'short' : age < 24 ? 'curly' : age < 60 ? 'short' : 'receding', hair: mix([0.86, 0.4, 0.16], SNOW, g), skin: [1.0, 0.76, 0.66], freckle: 1, iris: [0.3, 0.56, 0.6], beard: age < 22 ? 0 : 2, old: smooth(50, 74, age), wide: kid ? 1 : 1.18, belly: smooth(30, 60, age), cloth: cloth || [0.36, 0.52, 0.42], legs: [0.5, 0.42, 0.34], f: { nose: -0.15, bridge: -0.1, lips: -0.35, chin: 0.5, brow: 0.35, heavy: 0.5 } }; },
  /** their daughter: mother's face, father's colouring */
  ida: (age, cloth) => ({ ...base, baby: age < 1 ? 1 : age < 13 ? lerp(0.86, 0.14, clamp((age - 1) / 12)) : 0, size: age < 1 ? 0.62 : 0.94, style: age < 1 ? 'fuzz' : age < 20 ? 'wavy' : 'pony', hair: [0.5, 0.24, 0.14], skin: [1.0, 0.78, 0.66], freckle: age > 2, iris: [0.34, 0.5, 0.36], cloth: cloth || [0.86, 0.5, 0.36], f: age < 1 ? TINY : { ...MEI, nose: 0.5, bridge: 0.2, chin: 0.1 } }),
  /** city friends: each their own person */
  amara: { ...base, style: 'cloud', hair: [0.2, 0.12, 0.12], skin: [0.5, 0.3, 0.22], f: { lips: 0.12, chin: 0.1, cheek: 0.6 }, cloth: [0.95, 0.74, 0.26], wide: 0.95, ring: true },
  ravi: { baby: 0, size: 1, style: 'short', hair: [0.16, 0.12, 0.14], skin: [0.74, 0.5, 0.36], iris: EB, beard: 1, f: { nose: -0.35, bridge: -0.4, brow: 0.6, lips: -0.1, chin: 0.2 }, cloth: [0.3, 0.6, 0.66], wide: 1.02, glasses: true },
  lena: { ...base, style: 'bob', hair: [0.92, 0.78, 0.5], skin: [1.0, 0.8, 0.7], iris: [0.34, 0.5, 0.72], f: { nose: 0.1, lips: -0.2, chin: 0.2 }, cloth: [0.72, 0.4, 0.62] },
};

/** A newborn wrapped in a blanket: head at (x, y), feet along angle dir (0 = to the right); S scales the head. It faces up. */
export function swaddle(b, look, light, t, { x, y, dir = 0.12, S = 0.6, face = 'shut', left = false }) {
  const f = left ? -1 : 1, c = Math.cos(dir), s = Math.sin(dir), at = (a, d) => [x + f * (a * c - d * s) * S, y + (a * s + d * c) * S], B = look.cloth, D = B.map((v) => v * 0.86);
  shape(b, light, [[at(-34, 26), at(20, 34), 74 * S, 74 * S, D]], { blend: 6 * S });
  person(b, look, light, t, { x, y, rot: Math.PI / 2 - dir - 0.12, size: S / look.size, flip: !left, body: false, face, cut: 150 });
  const br = 2 * Math.sin(t * 1.5); shape(b, light, [[at(104, 14), at(190, 18), (60 + br) * S, (64 + br) * S, B], [at(190, 18), at(330, 22), (62 + br) * S, 34 * S, B]], { blend: 16 * S, cf: (X, Y, col) => { const u = ((X - x) * f * c + (Y - y) * s) / S, v = (-(X - x) * f * s + (Y - y) * c) / S, q = Math.abs(((u * 0.8 + v) % 74 + 74) % 74 - 37); return q < 2.4 ? col.map((k) => k * 0.72) : col; } });
}
/** A sleepy tabby. mode: 'walk' | 'sit' | 'loaf'; x, y is the floor under it. */
export function cat(b, light, x, y, t, { flip = false, size = 1, mode = 'sit', shut = false } = {}) {
  const f = flip ? 1 : -1, C = [0.86, 0.56, 0.3], DK = [0.62, 0.36, 0.2], W = [0.98, 0.92, 0.84], p = (u, v) => [x + f * u * size, y - v * size], mark = new Uint8Array(b.w * b.h), stripe = (X, Y, col) => (col === W ? col : Math.sin((X - x) * 0.55 / size + Math.sin(Y * 0.2) * 0.8) > 0.55 ? DK : col), o = { blend: 2.4 * size, mark, cf: stripe }, tw = Math.sin(t * 0.8) * 5, br = Math.sin(t * 1.4) * 0.5;
  let hd; if (mode === 'walk') { const g = (q) => 7 * Math.sin(t * 3 + q); for (const [u, q] of [[-16, 0], [15, 2]]) shape(b, light, [[p(u, 20), p(u + g(q), 3), 4 * size, 2.6 * size, DK]], o); shape(b, light, [[p(-24, 26), p(-42, 34), 3 * size, 2.6 * size, C], [p(-42, 34), p(-46 + tw, 52), 2.6 * size, 2 * size, C]], o); shape(b, light, [[p(-20, 25), p(18, 26), 10 * size, 9.5 * size, C]], o); for (const [u, q] of [[-20, 3.1], [19, 5]]) shape(b, light, [[p(u, 22), p(u + g(q), 3), 5 * size, 3 * size, C]], { ...o, join: [p(u, 22), 9 * size] }); hd = p(31, 38); shape(b, light, [[p(18, 28), hd, 8 * size, 8 * size, C]], { ...o, join: [p(18, 28), 14 * size] }); }
  else if (mode === 'loaf') { shape(b, light, [[p(-18, 9), p(16, 9), (11 + br) * size, 9 * size, C]], o); shape(b, light, [[p(-24, 5), p(8, 3), 3 * size, 2.4 * size, C]], o); hd = p(24, 16); }
  else { shape(b, light, [[p(-12, 4), p(-30, 4), 3 * size, 2.6 * size, C], [p(-30, 4), p(-38, 12 + tw), 2.6 * size, 2 * size, C]], o); shape(b, light, [[p(-6, 12), p(0, 20), (13 + br) * size, 10 * size, C], [p(2, 22), p(7, 36), 9 * size, 7 * size, C]], o); shape(b, light, [[p(9, 28), p(10, 3), 5 * size, 3 * size, W]], { ...o, join: [p(9, 28), 10 * size] }); hd = p(12, 47); }
  const q = (u, v) => [hd[0] + f * u * size, hd[1] - v * size]; for (const u of [-5, 5]) shape(b, light, [[q(u, 7), q(u * 1.3, 15), 4 * size, 1 * size, C]], { blend: 1, mark }); shape(b, light, [[q(-2, 1), q(3, 0), 9.5 * size, 8.5 * size, C], [q(7, -3), q(9, -3), 4.5 * size, 3.5 * size, W]], { blend: 2 * size });
  const e = q(4, 2); if (shut) b.rect(Math.round(e[0] - 2), Math.round(e[1]), 4, 1, [50, 26, 24]); else { b.rect(Math.round(e[0] - 1), Math.round(e[1] - 2), Math.max(2, 3 * size | 0), Math.max(3, 4 * size | 0), [40, 60, 40]); b.rect(Math.round(e[0]), Math.round(e[1] - 1), 1, 2, [220, 240, 160]); } b.rect(Math.round(q(12, -2)[0]) - 1, Math.round(q(12, -2)[1]), 2, 2, [200, 100, 100]);
  return { head: hd };
}
