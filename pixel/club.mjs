// Neon club bathroom with a person in profile. The head is a relief map lit per frame, so it can turn and lean.
import { Buf, sprite, ball, rng, noise, fbm, tone, clamp, lerp, smooth, bayer, TAU } from './lib.mjs';
import { P } from './palette.mjs';

export const W = 440, H = 740;
const COUNTER = 588;
let MAG = [1.0, 0.2, 0.66], CYA = [0.16, 0.72, 1.0], WARM = [1.0, 0.8, 0.62]; // the three lamps; each set brings its own colours
const mul = (a, b) => [a[0] * b[0], a[1] * b[1], a[2] * b[2]];

/** Combine light amounts with a surface colour, then snap brightness to a few steps. */
function shade(alb, m, c, w, x, y, steps = 9, dith = 0.5) {
  const l = [0.055 + MAG[0] * m + CYA[0] * c + WARM[0] * w, 0.04 + MAG[1] * m + CYA[1] * c + WARM[1] * w, 0.1 + MAG[2] * m + CYA[2] * c + WARM[2] * w];
  const k = mul(alb, l), L = Math.max(k[0], k[1], k[2], 1e-4), g = Math.pow(Math.min(1.15, L), 0.72) * steps, q = Math.max(0.35, Math.floor(g + 0.5 + (bayer(x, y) - 0.5) * dith)) / steps, s = (Math.pow(q, 1 / 0.72) / L) * 255;
  return [k[0] * s, k[1] * s, k[2] * s];
}

// ---- the head, facing left, as height + material maps at twice the drawing size ----
export const PROFILE = [[-58, -138], [-78, -110], [-86, -84], [-92, -64], [-91, -54], [-85, -43], [-88, -28], [-95, -10], [-105, 7], [-114, 17], [-115, 25], [-108, 31], [-98, 34], [-94, 41], [-100, 52], [-107, 59], [-106, 65], [-97, 68], [-104, 73], [-104, 81], [-94, 87], [-93, 93], [-98, 102], [-96, 114], [-84, 122], [-62, 121], [-30, 112], [-2, 104], [8, 118], [18, 150], [20, 220], [10, 380], [150, 380], [112, 200], [104, 100], [118, 46], [128, -20], [120, -84], [84, -138], [24, -164], [-30, -158]];
export const MX = 175, MY = 205, MS = 2, MW = 350 * MS, MH = 575 * MS;
export function spline(p, n = 6) {
  const out = [], N = p.length;
  for (let i = 0; i < N; i++) { const a = p[(i + N - 1) % N], b = p[i], c = p[(i + 1) % N], d = p[(i + 2) % N]; for (let j = 0; j < n; j++) { const t = j / n, t2 = t * t, t3 = t2 * t; out.push([0, 1].map((k) => 0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t2 + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t3))); } }
  return out;
}
export const SKIN = 1, HAIR = 2, LIP = 3, WHITE = 4, IRIS = 5, DARK = 6, GOLD = 7, TOOTH = 8, GLIT = 9;
const ALB = { [SKIN]: [0.74, 0.5, 0.4], [HAIR]: [0.33, 0.2, 0.27], [LIP]: [0.8, 0.26, 0.32], [WHITE]: [1, 0.97, 0.95], [IRIS]: [0.5, 0.3, 0.1], [DARK]: [0.09, 0.04, 0.09], [GOLD]: [1.2, 0.85, 0.3], [TOOTH]: [1.15, 1.1, 1.05], [GLIT]: [1.6, 1.5, 1.6] };
const g2 = (x, y, cx, cy, rx, ry = rx) => Math.exp(-(((x - cx) / rx) ** 2) - ((y - cy) / ry) ** 2);

/** hair { n, r, z, reach } thins and shortens the curls; shut closes the eye. */
export function headMap(high, talk = false, plain = false, { hair = null, shut = false } = {}) {
  let prof = PROFILE.map((p) => p.slice());
  if (high) prof = prof.map(([x, y]) => (y > 50 && y < 66 && x < -94 ? [x + 5, y - 4] : y > 66 && y < 90 && x < -90 ? [x + 3, y + 4] : [x, y])); // lips drawn back in a grin
  const pl = spline(prof), h = new Float32Array(MW * MH), mat = new Uint8Array(MW * MH), occ = new Float32Array(MW * MH).fill(1);
  const jaw = (x) => (x < -20 ? lerp(122, 110, (x + 84) / 64) : 110 - Math.pow((x + 20) / 58, 1.5) * 100);
  const R = rng(17), curls = [];
  for (let i = 0; i < 2400 && curls.length < (hair ? hair.n : 420); i++) {
    const a = R() * TAU, r = Math.sqrt(R()) * 1.04 * (hair ? hair.reach : 1), x = 26 + Math.cos(a) * 112 * r, y = -52 + Math.sin(a) * 124 * r;
    const fr = y < -88 ? -66 + (y + 150) * 0.12 : y < -30 ? -38 + (y + 88) * 0.55 : y < 40 ? 38 : 58;
    if (x < fr || (y > -34 && y < 26 && x < 54)) continue;
    curls.push([x, y, hair ? hair.r * (0.7 + 0.6 * R()) : (plain ? 11 : 7.5) + R() * (plain ? 9 : 6), R() * 16 * (hair ? hair.z : 1), R() * TAU]);
  }
  const Q = 6, GW = Math.ceil(MW / Q) + 2, GH = Math.ceil(MH / Q) + 2, grid = new Float32Array(GW * GH);
  for (let j = 0; j < GH; j++) for (let i = 0; i < GW; i++) {
    const x = (i * Q) / MS - MX, y = (j * Q) / MS - MY; let ins = false, d = 1e9;
    for (let a = 0, c = pl.length - 1; a < pl.length; c = a++) {
      const [ax, ay] = pl[a], [bx, by] = pl[c], vx = bx - ax, vy = by - ay, t = clamp(((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy || 1));
      d = Math.min(d, (x - ax - vx * t) ** 2 + (y - ay - vy * t) ** 2);
      if (ay > y !== by > y && x < ((bx - ax) * (y - ay)) / (by - ay) + ax) ins = !ins;
    }
    grid[j * GW + i] = Math.sqrt(d) * (ins ? 1 : -1);
  }
  const front = (y) => (y < -88 ? -66 + (y + 150) * 0.12 : y < -30 ? -38 + (y + 88) * 0.55 : y < 40 ? 38 : 58);
  for (let j = 0; j < MH; j++) for (let i = 0; i < MW; i++) {
    const x = i / MS - MX, y = j / MS - MY, k = j * MW + i;
    const gi = Math.floor(i / Q), gj = Math.floor(j / Q), fi = i / Q - gi, fj = j / Q - gj, G = (a, c) => grid[(gj + c) * GW + gi + a];
    let d = lerp(lerp(G(0, 0), G(1, 0), fi), lerp(G(0, 1), G(1, 1), fi), fj); const inside = d > 0;
    if (inside) {
      const u = 1 - Math.min(d, 62) / 62; let z = 62 * Math.sqrt(1 - u * u), m = SKIN;
      const neck = x > -84 && y > jaw(Math.min(x, 38)) && x < 200 && (x < 36 || y > 60);
      if (neck) { z = z * 0.8 - 16; occ[k] = lerp(0.3, 1, smooth(0, 62, y - jaw(Math.min(x, 36)))); z += 7 * g2(x, y, 60, 180, 14, 90); } else {
        z += 6 * g2(x, y, -50, 2, 32, 24) - 15 * g2(x, y, -70, -38, 15, 11) + 8 * g2(x, y, -78, -62, 20, 8) + 8 * g2(x, y, -92, 23, 9, 8) - 4 * g2(x, y, -80, 25, 6, 11) + 5 * g2(x, y, -106, 19, 9, 8) - 3.5 * g2(x, y, -40, 50, 34, 26) + 7 * g2(x, y, -86, 108, 12) - 5 * g2(x, y, -82, 78, 7, 14) + 6 * g2(x, y, -10, 84, 40, 14) - 6 * g2(x, y, -46, -78, 18, 26);
        if (high) z += 6 * g2(x, y, -58, 24, 24, 16) - 9 * g2(x, y, -77, 50, 5, 20);
        // lips
        const mx = high ? -70 : -82, my = high ? 58 + (x + 97) * -0.35 + 8 : 68 + (x + 97) * 0.06;
        const lt = clamp((mx - x) / 18), up = my - y, dn = y - my;
        if (x < mx && ((up >= 0 && up < 10 * lt + 1) || (dn >= 0 && dn < (talk ? 17 : 12) * lt + 1))) { m = LIP; z += 5 * Math.sqrt(lt) * (1 - Math.abs(up >= 0 ? up / 10 - 0.5 : dn / 12 - 0.5)); }
        if (high && x < mx - 1 && y > my - 3.5 * lt && y < my + (talk ? 12.5 : 6.5) * lt) m = y < my + 4.2 * lt && (x + 200) % 6 > 0.7 ? TOOTH : DARK;
        else if (x < mx + 3 && Math.abs(y - my) < 1.1) m = DARK;
        // nostril
        if (((x + 100) / 6.5) ** 2 + ((y - 28.8 - (x + 100) * 0.1) / 2.7) ** 2 < 1) m = DARK;
        // eye: a wedge seen from the side
        const ex = x + 80, lid = high ? 9.5 : 4.2, eo = clamp(ex / 21), top = -39 - lid * Math.sin(Math.min(1, eo * 1.7 + 0.35) * Math.PI * 0.62) * (1 - eo * eo * 0.75), bot = -36 + 3.4 * Math.sin(eo * Math.PI * 0.8);
        if (ex > 0 && ex < 21) {
          if (shut) { if (y > top - 1 && y < bot) { z += 4; if (y > bot - 2.4) m = DARK; } } else if (y > top && y < bot) { const q = Math.hypot((ex - 4.5) / (high ? 5.2 : 4.6), (y + 41) / (high ? 7.6 : 6)); m = q < (high ? 0.8 : 0.5) ? DARK : q < 1 ? IRIS : WHITE; if (Math.hypot(ex - 4, y + 44) < 1.4) m = TOOTH; z += 3; }
          if (!shut && y <= top && y > top - 2.6) m = DARK;
          if (y <= top - 2.6 && y > top - 5) z -= 4;
        }
        if (ex > -7 && ex <= 1 && Math.abs(y - (top - 1 + ex * (high ? 0.55 : -0.3))) < 1.2) m = DARK; // lashes
        const by = -61 - (high ? 7 : 0) - 5 * Math.sin(clamp((x + 88) / 44) * 2.4) + 3; if (x > -87 && x < -44 && Math.abs(y - by) < lerp(3.4, 1.2, clamp((x + 84) / 40)) + (noise(x * 0.9, y * 0.4) - 0.5) * 1.6) { m = DARK; }
        // glitter on the cheekbone
        if (!plain && g2(x, y, -46, -10, 20, 9) > 0.35 && noise(Math.floor(x / 1.5) * 3.7, Math.floor(y / 1.5) * 5.1) > 0.8) m = GLIT;
        // ear
        const eu = (x - 42) * 0.97 + y * 0.2, ev = y * 0.97 - (x - 42) * 0.2 + 4, er = Math.hypot(eu / 15, ev / 25);
        if (er < 1) z = 66 + 9 * Math.exp(-(((er - 0.82) / 0.16) ** 2)) + 5 * g2(eu, ev, -6, 3, 4, 6) - 7 * g2(eu, ev, 1, 1, 5, 8) + (ev > 12 ? 3 : 0);
      }
      if (!neck && y < 70 && x > front(y) + 6 && !(y > -34 && y < 30 && x < 58) && m === SKIN) { m = HAIR; occ[k] = 0.3; z = Math.min(z, 50); }
      h[k] = z; mat[k] = m;
    }
    // hoop earring
    const hr = Math.hypot(x - 38, (y - 38) * 0.95); if (!plain && Math.abs(hr - 14) < 1.9) { h[k] = 84 + 3 * Math.cos((hr - 14) * 0.8); mat[k] = GOLD; occ[k] = 1; }
  }
  for (const [cx, cy, r, z0, ph] of curls) for (let j = Math.floor((cy - r + MY) * MS); j <= (cy + r + MY) * MS; j++) for (let i = Math.floor((cx - r + MX) * MS); i <= (cx + r + MX) * MS; i++) {
      if (i < 0 || j < 0 || i >= MW || j >= MH) continue;
      const x = i / MS - MX, y = j / MS - MY, k = j * MW + i;
      const dx = x - cx, dy = y - cy, q = r * r - dx * dx - dy * dy; if (q <= 0) continue;
      const dist = Math.sqrt(dx * dx + dy * dy), z = 46 + z0 + Math.sqrt(q) * 0.9 + (plain ? 1.5 * Math.sin((dx * Math.cos(ph) + dy * Math.sin(ph)) * 0.9) : 0.8 * Math.sin(dist * 1.5 + Math.atan2(dy, dx) + ph));
      if (z > h[k]) { h[k] = z; mat[k] = HAIR; occ[k] = 0.42 + 0.58 * clamp(Math.sqrt(q) / r * 1.5); }
    }
  return { h, mat, occ };
}

const BOTTLE = (w, h, neck, rp) => sprite(w + 3, h + 3, (x, y) => { const t = (y + h / 2) / h, hw = t < neck ? w * 0.18 : lerp(w * 0.2, w / 2, smooth(neck, neck + 0.16, t)); return Math.abs(x) < hw && t >= 0 && t <= 1 ? Math.sqrt(1 - (x / hw) ** 2) * 0.9 : 0; }, rp, { base: 0.4, gain: 0.7, cf: (x, y) => (y / h > 0.05 && y / h < 0.32 && Math.abs(x) < w * 0.42 ? (Math.abs(y / h - 0.18) < 0.03 ? P.red : P.cream) : null) });

/** set 'club' is the neon bathroom; 'desk' is a bedroom at night with a different person. */
export function makeClub(set = 'club') {
  const desk = set === 'desk', lamps = desk ? [[1.0, 0.66, 0.3], [0.3, 0.52, 1.0], [0.8, 0.78, 0.95]] : [[1.0, 0.2, 0.66], [0.16, 0.72, 1.0], [1.0, 0.8, 0.62]];
  const ALBS = desk ? { ...ALB, [SKIN]: [0.92, 0.68, 0.54], [HAIR]: [0.62, 0.3, 0.14], [LIP]: [0.86, 0.42, 0.4], [IRIS]: [0.2, 0.42, 0.36] } : ALB, CLOTH = desk ? [[0.86, 0.72, 0.4], [0.2, 0.46, 0.42]] : [[0.9, 0.32, 0.5], [0.36, 0.3, 0.62]];
  const heads = [headMap(false, false, desk), headMap(true, false, desk), headMap(true, true, desk)], b = new Buf(W, H), layers = [];
  const R = rng(3), tileTone = Array.from({ length: 900 }, () => 0.82 + R() * 0.3);
  // static surface colours and slopes, relit every frame by lamp level
  const alb = new Float32Array(W * H * 3), slope = new Float32Array(W * H), emit = new Float32Array(W * H);
  const put = (x, y, c, s = 0) => { if (x < 0 || y < 0 || x >= W || y >= H) return; const i = y * W + x; alb[i * 3] = c[0]; alb[i * 3 + 1] = c[1]; alb[i * 3 + 2] = c[2]; slope[i] = s; };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const T = 27, row = Math.floor(y / T), ox = x + (row & 1) * 13, tx = Math.floor(ox / T), u = ox - tx * T, v = y - row * T;
    const t = tileTone[(row * 31 + tx) % 900];
    if (u < 2 || v < 2) put(x, y, [0.22, 0.2, 0.27]); else { const e = u < 4 || v < 4 ? 0.34 : u > T - 3 || v > T - 3 ? -0.3 : (noise(x * 0.12, y * 0.12) - 0.5) * 0.12, gl = Math.abs(u - v * 0.7 - 7) < 1.8 && v > 5 && v < 15 ? 0.45 : 0; put(x, y, [0.62 * t, 0.72 * t, 0.78 * t], e + gl); }
  }
  if (desk) paintRoom(put);
  // stickers and marker scrawls
  const stick = [[70, 420, 34, 22, [0.95, 0.75, 0.2]], [40, 330, 26, 30, [0.9, 0.25, 0.4]], [96, 468, 28, 28, [0.3, 0.9, 0.7]], [60, 505, 36, 18, [0.9, 0.9, 0.95]], [158, 520, 24, 24, [0.6, 0.35, 0.95]]];
  if (!desk) stick.forEach(([sx, sy, w, h, c], q) => { for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const X = sx + x + Math.round(y * 0.12 * (q & 1 ? 1 : -1)), Y = sy + y + Math.round(x * 0.1 * (q & 1 ? -1 : 1)); const bd = x < 2 || y < 2 || x > w - 3 || y > h - 3; const mark = q % 3 === 0 ? Math.abs(Math.hypot(x - w / 2, y - h / 2) - 6) < 1.7 : q % 3 === 1 ? Math.abs((x + y) % 8 - 3) < 2 : Math.abs(y - h / 2 + 4 * Math.sin(x * 0.8)) < 1.8; put(X, Y, bd ? [0.95, 0.95, 0.95] : mark ? [0.1, 0.07, 0.14] : c, 0.1); } });
  if (!desk) for (let s = 0; s < 9; s++) { let x = 40 + R() * 130, y = 300 + R() * 250, a = R() * TAU; for (let i = 0; i < 60; i++) { a += Math.sin(i * 0.35 + s) * 0.45; x += Math.cos(a) * 1.1; y += Math.sin(a) * 1.1; put(Math.round(x), Math.round(y), [0.12, 0.08, 0.2]); put(Math.round(x) + 1, Math.round(y), [0.12, 0.08, 0.2]); } }
  // mirror with the club blurred inside it
  const M = [226, 60, 214, 330];
  if (!desk) for (let y = M[1]; y < M[1] + M[3]; y++) for (let x = M[0]; x < W; x++) {
    const e = Math.min(x - M[0], y - M[1], M[1] + M[3] - 1 - y);
    if (e < 9) put(x, y, e < 1 || e === 8 ? [0.1, 0.06, 0.1] : [0.95, 0.68, 0.32], e < 4 ? 0.4 : -0.2); else { const door = Math.floor((x - M[0]) / 52), dv = (x - M[0]) % 52; put(x, y, dv < 3 ? [0.1, 0.1, 0.2] : [0.2 + (door & 1) * 0.06, 0.16, 0.36], (dv < 6 ? 0.25 : 0) + (Math.abs(x * 0.6 + y - 390) < 16 || Math.abs(x * 0.6 + y - 430) < 5 ? 0.6 : 0)); }
  }
  // counter: dark terrazzo with a bright lip
  if (!desk) for (let y = COUNTER; y < H; y++) for (let x = 0; x < W; x++) {
    const d = y - COUNTER, front = d > 78, fl = noise(x * 0.42 + 9, y * 0.55) > 0.79;
    if (front) put(x, y, d < 84 ? [0.85, 0.8, 0.9] : [0.24, 0.2, 0.32], d < 84 ? 0.5 : (x % 62 < 2 ? -0.5 : 0)); else put(x, y, fl ? (noise(x * 0.3, y * 0.3) > 0.5 ? [0.85, 0.75, 0.85] : [0.55, 0.45, 0.65]) : [0.3, 0.26, 0.38], d < 3 ? 0.7 : 0.18);
  }
  const HEART = []; for (let i = 0; i <= 90; i++) { const a = (i / 90) * TAU; HEART.push([112 + 2.7 * 16 * Math.sin(a) ** 3, 168 - 2.7 * (13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a))]); }
  const props = [[BOTTLE(20, 62, 0.34, P.goblet), 62, COUNTER - 26], [BOTTLE(24, 48, 0.2, P.mito), 90, COUNTER - 16], [BOTTLE(17, 70, 0.42, P.axon), 40, COUNTER - 28]];

  const jacket = (x, y) => { const top = 520 - 74 * Math.exp(-(((x - 372) / 74) ** 2)) + Math.pow(Math.max(0, 300 - x) / 60, 2) * 26; return y - top; };

  /** pose: { x, y, rot, high, talk }; mood: { vivid, beat, fade, worn, bleed, neon: 0..1 }; dust: [{x, y, r}]. */
  function draw(t, pose, { vivid = 0, beat = 0, flick = 1, lines = 0, dust = [], fade = 0, worn = 0, neon = 1, bleed = 0, body = true, phone = 0, dawn = 0, page = 0 } = {}) {
    [MAG, CYA, WARM] = lamps; const LX = desk ? 74 : 112, LY = desk ? 330 : 168;
    const mg = (0.8 + 0.35 * beat) * flick * lerp(0.12, 1, neon) * (1 + vivid * 0.32), cy = 0.75 + 0.25 * beat + vivid * 0.4, wa = 0.32 + vivid * 0.12;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const i = y * W + x, dm = Math.hypot(x - LX, (y - LY) * 0.85), dc = Math.hypot(x - 440, (y - 470) * 0.8);
      const s = 1 + slope[i] * 1.1; let m = (1.25 / (1 + (dm / 105) ** 2)) * mg * s, c = (1.0 / (1 + (dc / 135) ** 2)) * cy * s, w = wa * 0.55 * s * smooth(-80, 330, y);
      if (y > COUNTER + 3 && y < COUNTER + 78) { const ry = 2 * COUNTER - y; m += 0.5 * mg * Math.exp(-(((x - LX + 4 * Math.sin(ry * 0.4)) / 34) ** 2)) * smooth(78, 0, y - COUNTER); c += 0.35 * cy * Math.exp(-(((x - 400) / 60) ** 2)); }
      const v = 1 - 0.45 * smooth(230, 430, Math.hypot(x - 220, (y - 370) * 0.62));
      b.set(x, y, shade([alb[i * 3], alb[i * 3 + 1], alb[i * 3 + 2]], m * v, c * v, w * v, x, y));
    }
    if (desk) roomLights(b, t, { beat, phone, dawn, page, mg }); else {
    // blurred club lights moving in the mirror
    for (let i = 0; i < 15; i++) { const x = 250 + ((((i * 47 + t * (34 + (i % 4) * 22)) % 185) + 185) % 185), y = 110 + ((i * 71) % 230) + 14 * Math.sin(t * 3.4 + i), r = 9 + (i % 4) * 5 + Math.round(beat * 4), col = [[255, 60, 170], [60, 190, 255], [255, 170, 60], [170, 90, 255]][i % 4]; for (let q = -r; q <= r; q++) for (let p = -r; p <= r; p++) { const X = Math.round(x + p), Y = Math.round(y + q), d = Math.hypot(p, q); if (d < r && X > M[0] + 9 && X < W && Y > M[1] + 9 && Y < M[1] + M[3] - 9) b.add(X, Y, col, (d > r - 2 ? 0.38 : 0.2) * (0.6 + 0.5 * beat + vivid * 0.5)); } }
    // bulbs round the mirror
    for (let y = M[1] + 26; y < M[1] + M[3]; y += 38) { b.glow(M[0] + 4, y, 22, [255, 170, 80], 0.4 + vivid * 0.2, 4); b.blit(BULB, M[0] + 4, y); }
    // neon heart: glow, coloured tube, white core
    for (let i = 0; i < 90; i += 3) b.glow(HEART[i][0], HEART[i][1], 24, [255, 30, 130], 0.15 * mg * neon, 4);
    for (const [r, c] of [[3.4, [122, 10, 72]], [2.5, [255, 56, 150]], [1.1, [255, 214, 236]]]) for (let i = 0; i < 90; i++) for (let k = 0; k < 3; k++) { const x = lerp(HEART[i][0], HEART[i + 1][0], k / 3), y = lerp(HEART[i][1], HEART[i + 1][1], k / 3); for (let q = -4; q <= 4; q++) for (let p = -4; p <= 4; p++) if (Math.hypot(p, q) <= r) b.mix(Math.round(x) + p, Math.round(y) + q, neon < 1 ? [lerp(58, c[0], neon), lerp(40, c[1], neon), lerp(64, c[2], neon)] : c, flick); }
    }
    if (!desk) for (const [s, x, y] of props) { b.blit(s, x, y); for (let j = 0; j < s.h; j++) for (let i = 0; i < s.w; i++) if (s.px[j * s.w + i] && bayer(i, j) < 0.4) b.mix(Math.round(x - s.w / 2) + i, Math.round(y - s.h / 2) + j, [50, 12, 60], 0.5); }

    // jacket: satin bomber with fold lines and a ribbed collar
    if (body) for (let y = 420; y < H; y++) for (let x = 150; x < W; x++) {
      const dx = pose.x * 0.35 - 95, dd = jacket(x - dx, y - (pose.y - 340) * 0.35); if (dd < 0) continue;
      const col = dd < 24, fold = Math.sin((x - dx) * 0.09 + y * 0.035 + 2.2 * noise(x * 0.018, y * 0.024)) , n = col ? ((x + Math.floor(dd * 0.2)) % 6 < 3 ? 0.55 : -0.15) : fold * 0.55;
      const ed = dd < 1.4 || Math.abs(dd - 24) < 0.8; const lit = clamp(0.38 - n * 0.42), lc = clamp(0.3 + n * 0.5) * smooth(230, 440, x);
      b.set(x, y, ed ? [12, 6, 20] : shade(CLOTH[col ? 0 : 1], (lit * 0.85 * mg * smooth(470, 190, x) + (dd < 4 ? 0.25 : 0)), lc * cy * 0.95, 0.12 * wa + lit * 0.2, x, y));
    }

    // head
    const { h, mat, occ } = heads[pose.talk ? 2 : pose.high ? 1 : 0], ca = Math.cos(pose.rot), sa = Math.sin(pose.rot), at = (i, j) => (i < 0 || j < 0 || i >= MW || j >= MH ? 0 : h[j * MW + i]);
    const idx = new Int32Array(W * H).fill(-1);
    if (body) for (let y = 40; y < H; y++) for (let x = 40; x < W; x++) {
      const dx = x - pose.x, dy = y - pose.y, lx = dx * ca + dy * sa, ly = -dx * sa + dy * ca, i = Math.round((lx + MX) * MS), j = Math.round((ly + MY) * MS);
      if (i < 2 || j < 2 || i >= MW - 2 || j >= MH - 2 || !mat[j * MW + i]) continue;
      if (ly > lerp(126, 40, pose.collar || 0) && jacket(x - (pose.x * 0.35 - 95), y - (pose.y - 340) * 0.35) > 0) continue;
      idx[y * W + x] = j * MW + i;
    }
    for (let y = 41; y < H - 1; y++) for (let x = 41; x < W - 1; x++) {
      const k = idx[y * W + x]; if (k < 0) continue;
      const m = mat[k], i = k % MW, j = (k - i) / MW;
      if (idx[y * W + x - 1] < 0 || idx[y * W + x + 1] < 0 || idx[(y - 1) * W + x] < 0 || idx[(y + 1) * W + x] < 0) { b.set(x, y, [26, 7, 26]); continue; }
      const e = m === HAIR ? 1 : 3, gx = (at(i + e, j) - at(i - e, j)) / (e / MS * 2), gy = (at(i, j + e) - at(i, j - e)) / (e / MS * 2);
      const sx = gx * ca - gy * sa, sy = gx * sa + gy * ca, l = Math.sqrt(sx * sx + sy * sy + 1), nx = -sx / l, ny = -sy / l, nz = 1 / l, o = occ[k];
      const km = Math.max(0, nx * -0.74 + ny * -0.42 + nz * 0.36), kc = Math.max(0, nx * 0.86 + ny * 0.22 + nz * 0.08), kw = Math.max(0, nx * -0.35 + ny * -0.5 + nz * 0.72);
      const spec = m === HAIR ? Math.pow(km, 5) * 1.3 : m === GOLD ? Math.pow(kw, 4) * 1.5 : m === LIP ? Math.pow(kw, 14) * 0.8 : Math.pow(kw, 26) * 0.22;
      let al = ALBS[m], dk = 1;
      if (worn > 0 && (m === SKIN || m === LIP)) { // grey skin, hollow cheek, dark ring under the eye, sweat
        const hx = i / MS - MX, hy = j / MS - MY; al = [lerp(al[0], 0.56, worn * 0.6), lerp(al[1], 0.5, worn * 0.6), lerp(al[2], 0.5, worn * 0.6)];
        dk = 1 - worn * (0.55 * g2(hx, hy, -68, -27, 15, 7) + 0.45 * g2(hx, hy, -44, 52, 26, 20) + 0.3 * g2(hx, hy, -58, -44, 24, 8)); if (hy < 90 && noise(Math.floor(hx / 2) * 5.3, Math.floor(hy / 2) * 3.7) > 1 - 0.05 * worn) dk = 2.1;
        if (bleed > 0 && Math.abs(hx + 95 - 1.5 * Math.sin(hy * 0.3)) < 2.4 && hy > 29 && hy < 29 + 34 * bleed) { al = [0.95, 0.04, 0.07]; dk = 1.25; }
      }
      if (dk !== 1) al = [al[0] * dk, al[1] * dk, al[2] * dk];
      b.set(x, y, shade(al, (km * 0.72 + spec) * mg * o, kc * 1.15 * cy * o + spec * 0.2, (kw * 0.95 + 0.1) * (0.62 + vivid * 0.2) * o, x, y, 8, 0.35));
      if (m === GLIT && (x * 7 + y * 13 + Math.floor(t * 9)) % 5 === 0) b.set(x, y, [255, 244, 255]);
    }
    // powder on the counter, then in the air
    if (lines > 0) for (let i = 0; i < 230 * lines; i++) { const r = noise(i * 7.3, 1), q = noise(i * 3.1, 9); b.set(108 + 46 * noise(i * 1.7, 4), COUNTER + 27 + (r + q - 1) * 7, P.cocaine[2 + (i % 2)]); }
    for (const d of dust) { if (d.r > 1) b.rect(Math.round(d.x), Math.round(d.y), 2, 2, P.cocaine[3]); else b.set(d.x, d.y, P.cocaine[2]); if (d.r > 1.6) b.glow(d.x, d.y, 6, [90, 130, 170], 0.5, 2); }
    // mood: contrast and colour surge
    if (vivid > 0) for (let i = 0; i < b.d.length; i += 3) { const g = b.d[i] * 0.3 + b.d[i + 1] * 0.55 + b.d[i + 2] * 0.15, s = 1 + vivid * 0.3; b.d[i] = g + (b.d[i] - g) * s + vivid * 8; b.d[i + 1] = g + (b.d[i + 1] - g) * s; b.d[i + 2] = g + (b.d[i + 2] - g) * s + vivid * 6; }
    if (fade > 0) for (let i = 0; i < b.d.length; i += 3) { const g = b.d[i] * 0.3 + b.d[i + 1] * 0.55 + b.d[i + 2] * 0.15; b.d[i] += (g * 0.8 - b.d[i]) * fade * 0.8; b.d[i + 1] += (g * 0.92 - b.d[i + 1]) * fade * 0.8; b.d[i + 2] += (g * 1.15 - b.d[i + 2]) * fade * 0.8; }
    return b;
  }
  /** Screen position of a point given in head coordinates. */
  const point = (pose, x, y) => [pose.x + x * Math.cos(pose.rot) - y * Math.sin(pose.rot), pose.y + x * Math.sin(pose.rot) + y * Math.cos(pose.rot)];
  return { W, H, draw, point, COUNTER };
}
const BULB = sprite(13, 13, ball(5.8), P.nerve, { base: 0.75, gain: 0.5, outline: P.nerve[2] });

// ---- the bedroom ----
const BOOK = { x: 142, y: COUNTER + 34 }, PHONE = { x: 56, y: COUNTER + 40 }, WIN = [250, 70, 190, 250];
export const deskSpots = { book: [BOOK.x, BOOK.y], phone: [PHONE.x, PHONE.y] };
function paintRoom(put) {
  for (let y = 0; y < COUNTER; y++) for (let x = 0; x < W; x++) { const st = x % 34, leaf = Math.hypot((x % 34) - 17, ((y + (Math.floor(x / 34) & 1) * 22) % 44) - 22); put(x, y, leaf < 5 ? [0.5, 0.5, 0.62] : st < 1 ? [0.28, 0.28, 0.42] : [0.36, 0.37, 0.52], leaf < 5 ? 0.25 : (noise(x * 0.3, y * 0.3) - 0.5) * 0.16); }
  // posters, a planner nobody fills in, sticky notes
  const card = (X, Y, w, h, f) => { for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) put(X + x, Y + y, x < 2 || y < 2 || x > w - 3 || y > h - 3 ? [0.92, 0.9, 0.86] : f(x, y), 0.1); };
  card(24, 76, 78, 104, (x, y) => (Math.hypot(x - 39, y - 46) < 25 ? [1, 0.6 + 0.3 * Math.sin(y * 0.4), 0.3] : Math.abs(Math.hypot((x - 39) * 0.55, (y - 46) * 1.7 + (x - 39) * 0.5) - 23) < 3 ? [0.95, 0.85, 0.7] : noise(x * 0.9, y * 0.9) > 0.86 ? [1, 1, 1] : [0.12, 0.12, 0.3]));
  card(128, 92, 88, 76, (x, y) => (y < 13 ? [0.85, 0.3, 0.32] : x % 12 < 1 || (y - 13) % 13 < 1 ? [0.5, 0.5, 0.55] : y < 30 && (x + y) % 5 < 2 && x < 40 ? [0.2, 0.3, 0.7] : [0.94, 0.92, 0.88]));
  [[132, 188, [1, 0.85, 0.3]], [160, 194, [1, 0.5, 0.6]], [188, 186, [0.45, 0.9, 0.7]], [146, 218, [0.5, 0.75, 1]], [178, 222, [1, 0.85, 0.3]], [30, 204, [1, 0.5, 0.6]], [62, 198, [0.45, 0.9, 0.7]]].forEach(([X, Y, c], q) => { for (let y = 0; y < 22; y++) for (let x = 0; x < 23; x++) put(X + x + Math.round(y * 0.08 * (q & 1 ? 1 : -1)), Y + y, (y % 6 === 4 && x > 3 && x < 19 - (y * 5 + q * 3) % 8) ? [0.2, 0.18, 0.25] : c, y > 18 ? -0.25 : 0.08); });
  // shelf of half-read books
  for (let y = 262; y < 270; y++) for (let x = 0; x < 236; x++) put(x, y, [0.5, 0.32, 0.2], y < 264 ? 0.6 : -0.2);
  for (let x = 104, q = 0; x < 226; q++) { const w = 9 + ((q * 7) % 8), h = 24 + ((q * 13) % 16) * 0.6, c = [[0.8, 0.3, 0.3], [0.3, 0.6, 0.75], [0.85, 0.7, 0.35], [0.45, 0.75, 0.5], [0.6, 0.45, 0.8]][q % 5]; for (let j = 0; j < h && 262 - j > 240 - 16; j++) for (let i = 0; i < w - 1 && x + i < 228; i++) put(x + i, 261 - j, j > h - 7 && j < h - 4 ? [0.95, 0.9, 0.8] : c, i < 2 ? 0.45 : i > w - 4 ? -0.35 : 0); x += w; }
  // window frame
  for (let y = WIN[1]; y < WIN[1] + WIN[3]; y++) for (let x = WIN[0]; x < W; x++) { const e = Math.min(x - WIN[0], y - WIN[1], WIN[1] + WIN[3] - 1 - y), bar = Math.abs(x - 352) < 4 || Math.abs(y - 194) < 4; put(x, y, e < 9 || bar ? [0.82, 0.78, 0.76] : [0.05, 0.05, 0.12], e < 3 ? 0.5 : 0); }
  // wooden desk
  for (let y = COUNTER; y < H; y++) for (let x = 0; x < W; x++) { const d = y - COUNTER, g = Math.sin(y * 0.9 + 6 * noise(x * 0.012, y * 0.08)) > 0.55; put(x, y, d > 84 ? [0.34, 0.2, 0.13] : g ? [0.5, 0.31, 0.19] : [0.62, 0.4, 0.25], d < 3 ? 0.7 : d > 78 && d < 85 ? 0.45 : 0.12); }
}
/** Everything in the bedroom that glows or moves: city, lamp, book, phone, mug. phone 0..1 lights the screen, dawn 0..1 brings morning. */
function roomLights(b, t, { beat, phone, dawn, page, mg }) {
  const [wx, wy, , wh] = WIN;
  for (let y = wy + 9; y < wy + wh - 9; y++) for (let x = wx + 9; x < W; x++) {
    if (Math.abs(x - 352) < 4 || Math.abs(y - 194) < 4) continue;
    const k = (y - wy) / wh, col = Math.floor(x / 19), roof = wy + wh - 40 - noise(col * 3.7, 2) * 100; let c = tone([[10, 12, 40], [20, 26, 72], [44, 44, 104]], k + (bayer(x, y) - 0.5) * 0.2, x, y);
    if (dawn > 0) { const d = tone([[86, 78, 150], [214, 120, 140], [255, 190, 130]], k, x, y); c = c.map((v, i) => lerp(v, d[i], dawn)); }
    if (y > roof) { const lit = x % 19 > 3 && x % 19 < 15 && (x % 6) > 1 && y % 9 > 3 && noise(Math.floor(x / 6) * 2.3 + Math.floor(t * 0.4 + col) * 0.01, Math.floor(y / 9) * 3.1) > 0.62 + dawn * 0.3; c = lit ? [255, 206, 120] : [16 + dawn * 40, 14 + dawn * 24, 38 + dawn * 40]; }
    else if (dawn < 0.5 && noise(x * 1.7, y * 1.9) > 0.972) c = [200, 210, 255];
    b.set(x, y, c);
  }
  // lamp
  const lx = 74, ly = 330;
  for (let y = 0; y < 40; y++) { const w = 15 + y * 0.72; for (let x = -w; x <= w; x++) b.set(lx + x, ly - 34 + y, tone([[150, 60, 20], [236, 130, 40], [255, 196, 90], [255, 240, 180]], 0.35 + y / 60 + (1 - Math.abs(x / w)) * 0.3, lx + x | 0, y)); }
  b.rect(lx - 2, ly + 6, 5, COUNTER - ly - 2, [58, 44, 60]); b.rect(lx - 1, ly + 6, 1, COUNTER - ly - 2, [170, 130, 110]); b.rect(lx - 20, COUNTER - 1, 41, 7, [58, 44, 60]); b.glow(lx, ly + 14, 74, [255, 160, 60], 0.32 * mg, 6);
  // open book: lines of type, the one being read lit
  const { x: X, y: Y } = BOOK;
  for (let j = -23; j < 24; j++) for (let i = -62; i <= 62; i++) { const x = X + i + Math.round(j * -0.25 * Math.sign(i || 1)), y = Y + j + Math.round(5 * Math.cos(i * 0.05) - 5), edge = Math.abs(i) > 60 || Math.abs(j) > 21; b.set(x, y, edge ? [130, 92, 70] : Math.abs(i) < 2 ? [168, 138, 112] : tone([[186, 160, 130], [232, 212, 176], [255, 244, 214]], 0.95 - Math.exp(-Math.abs(i) / 7) * 0.6, x, y)); }
  for (let l = 0; l < 7; l++) for (const s of [-1, 1]) for (let i = 7; i < 55; i++) { if (noise(i * 0.42 + l * 9 + s * 40, l) < 0.36) continue; const y = Y - 16 + l * 5 + Math.round(5 * Math.cos(i * 0.05) - 5), hot = s < 0 && l === Math.floor(page) % 7; b.rect(X + s * i, y, 1, 2, hot ? [214, 70, 40] : [96, 74, 80]); }
  // mug, ripples on every beat
  for (let j = 0; j < 30; j++) for (let i = -13; i <= 13; i++) b.set(196 + i, COUNTER - 6 + j, i < -11 || i > 11 ? [20, 40, 50] : tone([[24, 70, 80], [46, 120, 124], [110, 190, 180]], 0.75 - (i + 13) / 34, i + 20, j));
  for (let i = -11; i <= 11; i++) for (let j = -3; j <= 3; j++) if ((i / 11) ** 2 + (j / 3.4) ** 2 < 1) b.set(196 + i, COUNTER - 6 + j, Math.abs(Math.hypot(i, j * 3) - 11 * (1 - beat)) < 1.6 ? [196, 140, 96] : [70, 36, 26]);
  for (let i = 0; i < 22; i++) { const q = (t * 0.4 + i / 22) % 1; b.mix(196 + Math.sin(q * 7 + t * 2) * 5, COUNTER - 12 - q * 46, [255, 240, 220], 0.3 * (1 - q)); }
  // phone, face up beside the book; notifications stack up while it is lit
  const { x: px, y: py } = PHONE, buzz = phone > 0.5 ? Math.round(1.6 * Math.sin(t * 95)) : 0;
  if (phone > 0) b.glow(px, py, 74, [90, 170, 255], 0.75 * phone * (0.8 + 0.4 * beat), 5);
  for (let j = -29; j <= 29; j++) for (let i = -17; i <= 17; i++) { const e = Math.abs(i) > 15 || Math.abs(j) > 27, n = Math.floor((j + 26) / 13), on = phone > 0.05 && !e; b.set(px + i + buzz, py + j, e ? [24, 22, 36] : on ? (Math.abs(i) < 13 && (j + 26) % 13 > 2 && n >= 1 && n < 1 + Math.ceil(phone * 3) ? (i < -7 ? [[255, 90, 120], [255, 196, 70], [90, 220, 160]][n % 3] : (j + 26) % 13 === 6 && i > -5 ? [60, 80, 130] : [236, 244, 255]) : [48, 92, 190]) : (i + j) % 40 === 6 ? [70, 72, 100] : [12, 12, 24]); }
}
