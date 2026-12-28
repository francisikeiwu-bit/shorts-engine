// Cross-section of the nasal lining: cilia, epithelium, vessels, nerve and septal cartilage.
import { Buf, sprite, ball, oval, amoeba, curve, rng, noise, fbm, tone, clamp, lerp, smooth, bayer, TAU } from './lib.mjs';
import { P } from './palette.mjs';

export const W = 440, H = 740;
export const surf = (x) => 262 + 6 * Math.sin(x * 0.018 + 1) + 3 * Math.sin(x * 0.047);
const base = (x) => surf(x) + 98 + 5 * Math.sin(x * 0.075) + 2 * Math.sin(x * 0.19);
const cart = (x) => 640 + 5 * Math.sin(x * 0.021 + 2);

function columns() {
  const R = rng(11), out = []; let x = -12, i = 0;
  while (x < W + 24) {
    const goblet = i % 5 === 3, w = goblet ? 25 : 16 + R() * 6;
    out.push({ l: x, r: x + w, goblet, nv: [0.44, 0.62, 0.53, 0.7][i % 4] + R() * 0.05, ph: R() * TAU, seed: i });
    x += w; i++;
  }
  return out;
}
const COLS = columns();
const edge = (c, y) => 2.2 * Math.sin(y * 0.055 + c.ph) + Math.sin(y * 0.13 + c.ph * 2);

function epithelium(b) {
  for (let x = 0; x < W; x++) {
    const s = Math.round(surf(x)), e = Math.round(base(x));
    for (let y = s; y < e; y++) {
      let k = 0; while (k < COLS.length - 2 && x >= COLS[k + 1].l + edge(COLS[k + 1], y)) k++;
      const c = COLS[k], n = COLS[k + 1], l = c.l + edge(c, y), r = n.l + edge(n, y), u = ((x + 0.5 - l) / (r - l)) * 2 - 1, v = (y - s) / (e - s);
      if (x - l < 1 || y === s) { b.set(x, y, P.pink[0]); continue; }
      const rp = k % 2 ? P.pink : P.pinkAlt;
      let col;
      const wide = r - l;
      if (c.goblet && v < 0.6) {
        const cu = u, cv = (v - 0.3) / 0.3, q = cu * cu * 1.15 + cv * cv;
        if (q < 0.98) {
          // mucin granules on a jittered hex grid
          const gy = Math.floor(y / 5), gx = Math.floor((x + (gy & 1) * 2.5) / 5), fx = (x + (gy & 1) * 2.5) - gx * 5 - 2, fy = y - gy * 5 - 2, d = Math.hypot(fx, fy);
          col = d < 2.3 ? tone(P.goblet, 0.72 - 0.16 * (fx + fy) * 0.5 - 0.28 * u * 0.6, x, y, 0.2) : P.goblet[1];
          if (q > 0.84) col = P.goblet[0];
          b.set(x, y, col); continue;
        }
      }
      let t = 0.66 - 0.3 * u * Math.abs(u) - 0.16 * v + (noise(x * 0.25, y * 0.12) - 0.5) * 0.22;
      if (x - l < 2.4) t += 0.2; if (r - x < 2.6) t -= 0.16; if (y - s < 4) t += 0.16;
      col = tone(rp, t, x, y);
      // mitochondria and vesicle specks
      if (v < 0.4 && noise(x * 0.6 + 90, y * 0.22) > 0.77 && Math.abs(u) < 0.7) col = P.mito[noise(x, y) > 0.5 ? 3 : 2];
      const cx = (l + r) / 2, ny = s + (c.goblet ? 0.76 : c.nv) * (e - s), rx = wide * 0.33, ry = c.goblet ? 8 : 11.5, q = ((x + 0.5 - cx) / rx) ** 2 + ((y - ny) / ry) ** 2;
      if (q < 1.25 && q >= 1) col = rp[1];
      if (q < 1) {
        const g = Math.sqrt(1 - q);
        col = q > 0.8 ? P.nucleus[0] : tone(P.nucleus, 0.5 - ((x - cx) / rx) * 0.28 - ((y - ny) / ry) * 0.24 + g * 0.12 + (noise(x * 0.7, y * 0.7) - 0.5) * 0.35, x, y);
        if (Math.hypot(x - cx - 1, y - ny - 2) < 2.2) col = P.nucleus[4];
      }
      b.set(x, y, col);
    }
    // basement membrane
    for (let j = 0; j < 5; j++) b.set(x, e + j, j === 0 || j === 4 ? P.membrane[0] : P.membrane[j === 1 ? 2 : 1]);
  }
  const R = rng(5);
  for (let x = 4, i = 0; x < W; x += 13 + R() * 9, i++) {
    const s = sprite(17, 14, amoeba(7.6, i + 40, 0.3, 4, 0.8), P.basal, { cf: (a, c, v) => (Math.hypot(a, c) < 3.1 ? tone(P.nucleus, v * 0.6 + 0.3, a | 0, c | 0) : null) });
    b.blit(s, x, base(x) - 6);
  }
}

function tissue(b, pale) {
  const rp = P.tissue.map((c, i) => (pale ? [lerp(c[0], 150, 0.42), lerp(c[1], 128, 0.42), lerp(c[2], 158, 0.42)] : c));
  const R = rng(21);
  for (let x = 0; x < W; x++) for (let y = Math.round(base(x)) + 5; y < H; y++) b.set(x, y, tone(rp, 0.12 + fbm(x * 0.022 + 3, y * 0.075) * 0.52, x, y));
  // collagen bundles: wavy strands with a light top and a dark underside
  for (let i = 0; i < 560; i++) {
    const x0 = R() * (W + 80) - 60, y0 = 340 + R() * 320, n = 26 + R() * 90, k = 2 + Math.floor(R() * 4), ph = R() * TAU, amp = 1.5 + R() * 3, f = 0.05 + R() * 0.05, sl = (R() - 0.5) * 0.12;
    const th = R() < 0.35 ? 2 : 1;
    for (let j = 0; j < n; j++) {
      const x = Math.round(x0 + j), y = Math.round(y0 + sl * j + amp * Math.sin(j * f + ph));
      if (x < 0 || x >= W || y < base(x) + 6) continue;
      const en = Math.min(j, n - j) < 4 ? 1 : 0;
      for (let q = 0; q < th; q++) b.set(x, y + q, rp[Math.max(1, k - en - q)]);
      b.mix(x, y + th, rp[0], 0.55);
    }
  }
  // spindle-shaped fibroblasts
  for (let i = 0; i < 17; i++) {
    const x = R() * W, y = base(x) + 24 + R() * 230, rot = (R() - 0.5) * 0.5, L = 13 + R() * 6;
    const c = Math.cos(rot), s = Math.sin(rot);
    b.blit(sprite(39, 19, (a, d) => { const u = a * c + d * s + 0.0, v = -a * s + d * c, w = 5.2 * Math.pow(Math.max(0, 1 - Math.abs(u) / L), 0.75); return w > 0.5 ? Math.max(0, 1 - Math.abs(v) / w) * 0.8 : 0; }, P.fibro,
      { cf: (a, d, v) => ((a / 4.2) ** 2 + (d / 2.6) ** 2 < 1 ? tone(P.nucleus, v * 0.7 + 0.1, a | 0, d | 0) : null) }), x, y);
  }
  // mucous gland: a ring of wedge cells round a bright lumen
  for (const [gx, gy, gr] of [[92, 432, 25], [128, 452, 19], [345, 583, 21]]) {
    b.blit(sprite(2 * gr + 3, 2 * gr + 3, amoeba(gr, gx, 0.12, 6), P.gland, {
      base: 0.5, gain: 1.4, cf: (a, d, v) => {
        const rr = Math.hypot(a, d), an = ((Math.atan2(d, a) + TAU) / TAU) * 9, fr = an - Math.floor(an);
        if (rr < gr * 0.2) return P.mucus[1]; if (rr < gr * 0.27) return P.gland[0];
        if (fr < 0.09 * (gr / Math.max(rr, 4))) return P.gland[0];
        const ca = ((Math.floor(an) + 0.55) / 9) * TAU, nx = Math.cos(ca) * gr * 0.74, ny = Math.sin(ca) * gr * 0.74, q = Math.hypot(a - nx, d - ny);
        if (q < gr * 0.13) return P.nucleus[q < gr * 0.07 ? 3 : 1];
        return tone(P.gland, v + (noise(a * 0.8 + 50, d * 0.8 + 50) - 0.5) * 0.4, a + 99 | 0, d + 99 | 0);
      },
    }), gx, gy);
  }
}

function cartilage(b) {
  const R = rng(77), cells = [];
  for (let gy = 0; gy < 6; gy++) for (let gx = 0; gx < 13; gx++) cells.push([gx * 36 + (gy & 1) * 18 + R() * 12 - 6, 672 + gy * 25 + R() * 8, R() * Math.PI, R() < 0.55]);
  for (let x = 0; x < W; x++) {
    const c = Math.round(cart(x));
    for (let y = c - 15; y < H; y++) {
      if (y < c) { // perichondrium: flat layered fibres
        const j = y - c + 15; b.set(x, y, tone(P.membrane.concat([P.cartilage[4]]), 0.25 + 0.5 * noise(x * 0.05 + j * 9, j * 3.1) + (j % 3 === 0 ? -0.25 : 0.05), x, y)); continue;
      }
      let d = 99; for (const q of cells) d = Math.min(d, Math.hypot(x - q[0], (y - q[1]) * 1.15));
      const t = 0.42 + fbm(x * 0.03, y * 0.05) * 0.42 - smooth(22, 12, d) * 0.0 + smooth(19, 13, d) * 0.16 - (y - c < 3 ? 0.25 : 0);
      b.set(x, y, tone(P.cartilage, t, x, y, 0.8));
    }
  }
  for (const [x, y, rot, pair] of cells) {
    const lac = sprite(29, 25, oval(pair ? 12.5 : 9.5, 9, rot * 0.3), P.cartilage, { outline: P.cartilage[5], cf: () => P.cartilage[1] });
    b.blit(lac, x, y);
    for (const o of pair ? [-5, 5.5] : [0]) b.blit(sprite(13, 13, amoeba(5.8, x * 7 | 0, 0.25), P.cartilage.slice(1), { outline: P.cartilage[0], cf: (a, d, v) => (Math.hypot(a, d) < 2.3 ? P.nucleus[a + d < 0 ? 4 : 2] : null) }), x + o * Math.cos(rot * 0.3), y + o * Math.sin(rot * 0.3));
  }
}

function airway(b) {
  for (let x = 0; x < W; x++) for (let y = 0; y < 300; y++) {
    const far = 108 + 16 * Math.sin(x * 0.02) + 7 * Math.sin(x * 0.051 + 2); // the opposite wall, out of focus
    if (y < far) {
      const d = far - y, cell = Math.sin((x + 5 * Math.sin(y * 0.06)) * 0.34) * 0.08;
      b.set(x, y, tone([P.cavity[1], P.cavity[2], P.cavity[3], P.cavity[4], [82, 30, 76], [106, 40, 86]], 0.36 + smooth(0, 8, d) * 0.3 - smooth(10, 95, d) * 0.45 + cell + (noise(x * 0.09, y * 0.09) - 0.5) * 0.2, x, y, 1));
    } else b.set(x, y, tone(P.cavity, 0.42 - smooth(far, far + 60, y) * 0.32 + (noise(x * 0.02, y * 0.03) - 0.5) * 0.2, x, y, 1));
  }
}

export const RBC = [0, 0.4, 0.9, 1.4].map((r, i) => sprite(17, 17, oval(7.6, 7.6 - i * 1.35, r), P.rbc, {
  cf: (a, d, v) => { const q = Math.hypot(a, d * (1 + i * 0.25)); return q < 3 ? tone(P.rbc, 0.62 - v * 0.45, a + 9 | 0, d + 9 | 0) : null; } }));
export const WBC = sprite(23, 23, (x, y) => { const a = Math.atan2(y, x), r = 10 + 0.9 * Math.sin(a * 11), q = 1 - Math.hypot(x, y) / r; return q > 0 ? Math.sqrt(q) : 0; }, P.white, { cf: (a, d, v) => ([[-3, -2], [2, -3], [2, 3]].some(([p, q]) => Math.hypot(a - p, d - q) < 3) ? tone(P.gland, v * 0.8 + 0.1, a + 9 | 0, d + 9 | 0) : null) });
export const PLT = sprite(7, 7, amoeba(3.4, 3, 0.4), P.nerve, { outline: P.nerve[1] });
const CRYST = Array.from({ length: 14 }, (_, i) => {
  const R = rng(300 + i), r = 3 + (i % 7) * 0.95, n = 5 + (i % 3), ph = R() * TAU, vs = Array.from({ length: n }, (_, j) => r * (0.72 + R() * 0.45));
  const rad = (a) => { const f = (((a + ph) / TAU) * n % n + n) % n, j = Math.floor(f); return lerp(vs[j], vs[(j + 1) % n], f - j); };
  const s = Math.ceil(r * 2) + 3;
  return sprite(s, s, (x, y) => (Math.hypot(x, y) < rad(Math.atan2(y, x)) ? 1 : 0), P.cocaine, { cf: (a, d) => { const f = Math.floor((((Math.atan2(d, a) + ph + TAU) / TAU) * n) % n), dir = ((f + 0.5) / n) * TAU - ph; return P.cocaine[clamp(Math.round(2 - 1.3 * (Math.cos(dir) * 0.6 + Math.sin(dir) * 0.8)), 1, 3)]; } });
});
export const MOL = sprite(9, 9, (x, y) => { const q = 1 - (Math.abs(x) + Math.abs(y)) / 4.6; return q > 0 ? q : 0; }, P.cocaine, { base: 0.75, gain: 0.8 });

export function makeNose() {
  const still = new Buf(W, H), pale = new Buf(W, H), b = new Buf(W, H);
  for (const [t, p] of [[still, false], [pale, true]]) { airway(t); tissue(t, p); epithelium(t); cartilage(t); }
  for (let i = 0; i < pale.d.length; i += 3) { // epithelium and vessels blanch as well
    const y = Math.floor(i / 3 / W), x = (i / 3) % W;
    if (y > surf(x) + 1 && y < base(x)) { const g = pale.d[i] * 0.3 + pale.d[i + 1] * 0.5 + pale.d[i + 2] * 0.2; pale.d[i] = lerp(pale.d[i], g * 0.85 + 50, 0.38); pale.d[i + 1] = lerp(pale.d[i + 1], g * 0.85 + 44, 0.38); pale.d[i + 2] = lerp(pale.d[i + 2], g * 0.85 + 68, 0.38); }
  }
  const big = curve((t) => { const x = t * (W + 40) - 20; return [x, 520 + 8 * Math.sin(x * 0.014 + 0.6)]; }, 520, 38, W, H);
  // capillary loops climbing from the big vessel to just under the surface cells
  const caps = [48, 172, 268, 396].map((x, i) => curve((t) => {
    const a = Math.min(1, t * 2), top = base(x) + 22, bot = 522, side = t < 0.5 ? -1 : 1, up = t < 0.5 ? t * 2 : 2 - t * 2;
    const k = smooth(0, 1, up), wob = 6 * Math.sin(up * 7 + i * 2);
    return [x + side * lerp(13, 0, Math.pow(up, 6)) + wob, lerp(bot, top, Math.sin(up * Math.PI / 2))];
  }, 420, 9, W, H));
  const nerve = curve((t) => { const x = 208 + 34 * Math.sin(t * 4.1) - 24 * t; return [x, lerp(640, base(214) + 8, t)]; }, 380, 6, W, H);
  const twigs = [[-1, 0.62, 150], [1, 0.7, 300], [1, 0.45, 330], [-1, 0.4, 24]].map(([s, f, tx], i) => curve((t) => { const p = nerve.at(nerve.len * f); return [lerp(p.x, tx, t) , lerp(p.y, base(tx) + 9, Math.pow(t, 1.5)) + 7 * Math.sin(t * 6 + i)]; }, 260, 3, W, H));

  const R = rng(9), cells = [];
  for (let i = 0; i < 250; i++) cells.push({ s: R() * big.len, n: R() * 1.7 - 0.85, k: Math.floor(R() * 4), rank: R(), v: 0.75 + R() * 0.5, type: i % 37 === 5 ? 1 : i % 12 === 3 ? 2 : 0 });
  cells.sort((a, c) => a.rank * 0 + a.k - c.k);
  const grains = [];
  for (let i = 0; i < 190; i++) {
    const land = 0.42 + Math.pow(R(), 1.35) * 2.0, tx = 24 + R() * (W - 48);
    grains.push({ land, tx, fly: 0.38 + R() * 0.3, bend: R() * 40 - 10, sx: tx + 130 + R() * 90, s: CRYST[Math.floor(R() * 14)], dep: 2 + R() * 9, melt: 0.55 + R() * 0.6, ph: R() * TAU });
  }
  const mols = [];
  for (const g of grains) for (let j = 0; j < 2; j++) mols.push({ x: g.tx + R() * 10 - 5, t0: g.land + 0.35 + R() * g.melt, v: 95 + R() * 75, a: 3 + R() * 7, f: 2 + R() * 4, ph: R() * TAU, end: 500 + R() * 38 });
  const motes = Array.from({ length: 40 }, () => [R() * W, 60 + R() * 170, 0.5 + R()]);

  /** How far the surface has been eaten away at x, for wear 0..1; at 1 it goes right through the septum. */
  const hole = (x, w) => (w <= 0 ? 0 : (600 * Math.pow(w, 1.5) * Math.exp(-(((x - 222) / (52 + 30 * w)) ** 4)) + 30 * w * Math.exp(-(((x - 222) / 190) ** 2))) * (0.86 + 0.28 * noise(x * 0.07, 3)) + 7 * w * noise(x * 0.3, 8));
  const SCAB = [[24, 6, 14], [70, 14, 22], [128, 26, 30], [178, 52, 42]];
  function erode(t, w) {
    for (let x = 0; x < W; x++) {
      const e = hole(x, w), s0 = Math.round(surf(x)), cut = s0 + e, thin = e > 6;
      for (let y = s0 - (thin ? 26 : 0); y < H; y++) {
        const d = y - cut;
        if (d < 0) { if (thin) b.set(x, y, tone(P.cavity, 0.3 + 0.12 * noise(x * 0.05, y * 0.05) + 0.25 * Math.exp(d / 14), x, y, 1)); continue; }
        if (thin && d < 2) b.set(x, y, SCAB[0]); else if (thin && d < 7 + 8 * noise(x * 0.12, y * 0.12)) b.set(x, y, tone(SCAB, 0.35 + 0.6 * noise(x * 0.4, y * 0.4), x, y));
        else if (d < 95) b.mix(x, y, d < 36 && thin ? [86, 62, 92] : [214, 30, 44], (1 - d / 95) * w * (d < 36 && thin ? 0.62 : 0.4));
        else if (d > 130) break;
      }
    }
    // blood wells from the edge, defence cells crowd the wound
    for (let i = 0; i < 26 * w; i++) { const x = 60 + noise(i * 4.1, 2) * 320, y = surf(x) + hole(x, w) + 4, k = (t * 0.7 + noise(i, 5)) % 1; b.rect(Math.round(x), Math.round(y), 2, Math.round(3 + k * 13), P.rbc[2 + (i & 1)]); b.set(x, y + 4 + k * 13, P.rbc[4]); }
    for (let i = 0; i < 20 * w; i++) { const x = 30 + noise(i * 7.7, 6) * 380, y = surf(x) + hole(x, w) + 34 + noise(i * 2.2, 1) * 60; if (y < H + 10) b.blit(WBC, x + 3 * Math.sin(t * 2 + i), y + 2 * Math.cos(t * 1.7 + i)); }
  }

  /** t in seconds. squeeze 0..1 narrows the vessels; wear 0..1 is damage from repeated use. */
  function draw(t, { squeeze = 0, sniff = 1, numb = 0, wear = 0 } = {}) {
    b.copy(still);
    if (squeeze > 0) for (let y = 250; y < 632; y++) for (let x = 0; x < W; x++) {
      if (squeeze * 1.05 > bayer(x, y)) { const i = (y * W + x) * 3; b.d[i] = pale.d[i]; b.d[i + 1] = pale.d[i + 1]; b.d[i + 2] = pale.d[i + 2]; }
    }
    // rushing air
    for (const [x, y, v] of motes) { const px = ((x - t * 520 * v * sniff) % (W + 60) + W + 60) % (W + 60) - 30; b.line(px, y, px + 14 + 16 * v * sniff, y - 2, [120, 96, 160], 0.28 * sniff); }

    // nerve and twigs, with pulses that die once the tissue is numb
    const pulse = (c, r, sp) => {
      for (const [x, y, s, d] of c.cells) {
        if (Math.abs(d) > r) continue;
        const node = s % 17 < 1.6 && r > 3;
        let col = Math.abs(d) > r - 1 ? P.nerve[0] : tone(P.nerve, 0.55 - (d / r) * -0.3 - (node ? 0.4 : 0) - numb * 0.32, x, y);
        const f = ((s / 60 - t * sp) % 1 + 1) % 1;
        if (f > 0.8 && numb < 1 && Math.abs(d) < r - 0.4) { col = f > 0.9 ? P.nerve[4] : P.nerve[3]; if (bayer(x, y) < numb) col = P.nerve[1]; }
        b.set(x, y, col);
      }
    };
    twigs.forEach((c) => pulse(c, 1.7, 2.4)); pulse(nerve, 4.6, 2.4);

    const vessel = (c, r, wt, flow) => {
      for (const [x, y, s, d] of c.cells) {
        const a = Math.abs(d); if (a > r) continue;
        const q = d / r, up = c === big ? q : q;
        if (a > r - 1) { b.set(x, y, P.wall[0]); continue; }
        if (a > r - wt) {
          const seg = (s + (d > 0 ? 9 : 0)) % 19, w = (a - (r - wt)) / wt;
          let v = 0.62 - 0.22 * q + 0.35 * Math.sin(w * Math.PI) - 0.1;
          if (wt > 4 && seg < 1.2 && w > 0.25) v = 0.1; if (wt > 4 && w < 0.22) v = 0.95;
          if (wt > 4 && Math.abs(seg - 10) < 3 && Math.abs(w - 0.58) < 0.2) { b.set(x, y, P.nucleus[1 + (seg < 10)]); continue; }
          b.set(x, y, tone(P.wall, v, x, y)); continue;
        }
        b.set(x, y, tone(P.lumen, 0.4 + 0.5 * noise((s - flow) * 0.05, d * 0.35 + 40) - 0.35 * Math.abs(q), x, y));
      }
    };
    const pulseR = 1 + 0.035 * Math.pow(Math.max(0, Math.sin(t * TAU * 1.07)), 4);
    const capR = lerp(7.4, 2.6, squeeze) * pulseR;
    caps.forEach((c, i) => {
      vessel(c, capR, lerp(2.2, 1.6, squeeze), t * 40);
      const n = Math.round(lerp(24, 8, squeeze));
      if (squeeze < 0.75) for (let j = 0; j < n; j++) { const p = c.at(((j / n) * c.len + (t + 60) * lerp(70, 8, squeeze) + i * 9) % c.len); b.blit(PLTR, p.x, p.y); }
    });
    const bigR = lerp(33, 14, squeeze) * pulseR, wt = lerp(8, 8.5, squeeze), lum = bigR - wt;
    vessel(big, bigR, wt, t * 60);
    const travel = 78 * t - squeeze * 0;
    for (const c of cells) {
      if (c.rank > lerp(1, 0.34, squeeze)) continue;
      const p = big.at(((c.s + travel * lerp(1, 0.82, 0) * 1) % big.len + big.len) % big.len);
      const room = Math.max(0, lum - 6), n = c.n * room + Math.sin(t * 3 + c.s) * 0.8 * (1 - squeeze);
      b.blit(c.type === 1 ? WBC : c.type === 2 ? PLT : RBC[(c.k + Math.floor((t + 60) * 2 + c.s)) % 4], p.x + p.nx * n, p.y + p.ny * n);
    }

    // cilia beat in travelling waves
    for (const c of COLS) {
      if (c.goblet || noise(c.l * 1.7, 4) < wear * 1.7 - 0.05) continue;
      for (let i = 0; i < 6; i++) {
        const x = c.l + 2.5 + i * 2.9; if (x < 1 || x > W - 2) continue;
        const ph = x * 0.055 - t * 9, sw = Math.sin(ph) * 6 * (1 - numb * 0.55), len = 17 + (i % 2) * 2, y0 = surf(x);
        for (let k = 0; k <= len; k++) { const f = k / len; b.set(x + sw * f * f, y0 - k, P.cilia[f > 0.86 ? 3 : f > 0.45 ? 2 : (i % 2)]); }
      }
    }
    if (wear > 0) erode(t, wear);
    if (wear < 0.12) for (const c of COLS) if (c.goblet) { const x = (c.l + c.r) / 2, y = surf(x), r = 5 + 1.5 * Math.sin(t * 2 + c.ph); for (let j = -r | 0; j <= r; j++) for (let k = 0; k < Math.sqrt(r * r - j * j); k++) b.set(x + j, y - k, P.goblet[k > 3 ? 5 : 4]); }

    // mucus sheet on top of the cilia
    const mt = (x) => surf(x) - 22 - 2 * Math.sin(x * 0.05 - t * 3) - 1.5 * Math.sin(x * 0.11 + t * 2);
    for (let x = 0; x < W; x++) {
      if (hole(x, wear) > 6 || noise(x * 0.03, 9) < wear * 1.2) continue;
      const m = Math.round(mt(x));
      for (let y = m; y < m + 11; y++) b.mix(x, y, P.mucus[y - m < 2 ? 1 : 0], y === m ? 0.95 : 0.34 + (bayer(x, y) < 0.35 ? 0.12 : 0));
      if ((x + Math.floor(t * 40)) % 46 < 9) b.set(x, m + 2, P.mucus[2]);
    }

    // powder
    for (const g of grains) {
      const y1 = mt(g.tx) + g.dep + hole(g.tx, wear) + (wear > 0.2 ? 16 : 0); let x, y, sc = 1;
      if (t < g.land - g.fly) continue;
      if (t < g.land) { const k = (t - g.land + g.fly) / g.fly; x = lerp(g.sx, g.tx, k); y = lerp(-20, y1, Math.pow(k, 1.25)) - g.bend * Math.sin(k * Math.PI); for (let q = 1; q < 5; q++) b.mix(x + q * 3, y - q * 5, P.cocaine[2], 0.5 - q * 0.1); } else {
        const k = (t - g.land) / (0.4 + g.melt); if (k > 1) continue;
        x = g.tx - (t - g.land) * 5; y = y1 + k * 3; sc = 1 - k * k;
        if (t - g.land < 0.13) { const r = 3 + (t - g.land) * 70; for (let a = 0; a < 7; a++) b.set(x + Math.cos(-a * 0.52) * r, y1 - Math.abs(Math.sin(a * 0.52)) * r * 0.8, P.mucus[2]); }
      }
      if (sc < 1) shrink(b, g.s, x, y, sc); else b.blit(g.s, x, y);
    }
    // dissolved molecules sink between the cells into the vessels
    for (const m of mols) {
      if (t < m.t0) continue;
      let y = surf(m.x) - 14 + hole(m.x, wear) + (t - m.t0) * m.v; const deep = y > m.end;
      let x = m.x + m.a * Math.sin((t - m.t0) * m.f + m.ph);
      if (deep && m.v < 150 && squeeze > 0.2) continue;
      if (deep) { const late = (y - m.end) / m.v; y = m.end + (520 - m.end) * smooth(14, 5, lum) ; x += late * 78; }
      if (x > W + 5) continue;
      b.glow(x, y, 7, [40, 90, 130], 0.55, 2); b.blit(MOL, x, y);
    }
    return b;
  }
  return { W, H, draw, hole, mt: surf, base, goblets: COLS.filter((c) => c.goblet).map((c) => (c.l + c.r) / 2) };
}
const PLTR = sprite(10, 9, oval(4.6, 3.8, 0.4), P.rbc, { base: 0.55 });
export function shrink(b, s, cx, cy, k) {
  const w = Math.max(1, Math.round(s.w * k)), h = Math.max(1, Math.round(s.h * k)), x0 = Math.round(cx - w / 2), y0 = Math.round(cy - h / 2);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const c = s.px[Math.floor(((y + 0.5) / h) * s.h) * s.w + Math.floor(((x + 0.5) / w) * s.w)]; if (c) b.set(x0 + x, y0 + y, c); }
}
