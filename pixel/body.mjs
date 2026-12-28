// Whole body as dark glass: bones, organs and the blood vessel tree, with a pulse and cocaine travelling through it.
import { Buf, sprite, oval, curve, path, capsule, smin, rng, noise, fbm, tone, clamp, lerp, bayer, surge, TAU } from './lib.mjs';
import { P } from './palette.mjs';

export const W = 440, H = 740;
const mir = (pts) => pts.map(([x, y]) => [440 - x, y]);

function bodyDist(x, y) { // negative inside
  const m = x > 220 ? 440 - x : x; let d = Math.hypot((x - 220) / 30, (y - 74) / 39) * 32 - 32;
  d = smin(d, capsule(x, y, 220, 92, 220, 104, 20, 15), 8);
  const c = (...a) => capsule(m, y, ...a);
  let t = c(220, 104, 220, 134, 13, 16);
  t = smin(t, c(212, 138, 178, 152, 11, 17), 14); t = smin(t, c(200, 172, 206, 262, 34, 25), 12); t = smin(t, c(204, 268, 200, 304, 29, 31), 12);
  let arm = smin(c(172, 156, 147, 240, 17, 11.5), c(147, 240, 135, 316, 12.5, 7.5), 5); arm = smin(arm, c(134, 326, 131, 344, 8.5, 6.5), 4); arm = smin(arm, c(139, 326, 143, 341, 4, 3), 2);
  let leg = smin(c(197, 318, 194, 462, 28, 16.5), c(193, 480, 197, 606, 18, 9), 8); leg = smin(leg, c(195, 616, 184, 636, 9, 8), 5);
  t = smin(t, arm, 7); t = smin(t, leg, 6); return smin(d, t, 7);
}

const HEART = [226, 190], LEFT = [[220, 172], [221, 150], [224, 128], [214, 108], [209, 84], [214, 62]];
const MAIN = [ // [points, width, artery?]
  [[[226, 186], [218, 166], [226, 158], [232, 172], [229, 230], [224, 296]], 5, 1], [LEFT, 3, 1], [mir(LEFT), 3, 1],
  [[[222, 160], [196, 146], [170, 156], [150, 236], [138, 310], [133, 340]], 3, 1], [[[230, 160], [246, 146], [270, 156], [290, 236], [302, 310], [307, 340]], 3, 1],
  [[[224, 294], [204, 324], [199, 400], [193, 470], [197, 600], [188, 634]], 3.4, 1], [[[224, 294], [240, 324], [241, 400], [247, 470], [243, 600], [252, 634]], 3.4, 1],
  [[[214, 186], [212, 160], [208, 138], [203, 112], [200, 86], [206, 60]], 3, 0], [[[214, 186], [214, 160], [236, 140], [238, 112], [240, 86], [234, 60]], 3, 0],
  [[[212, 162], [190, 153], [164, 162], [144, 240], [131, 312], [128, 338]], 2.6, 0], [[[214, 158], [252, 152], [276, 162], [296, 240], [309, 312], [312, 338]], 2.6, 0],
  [[[214, 190], [213, 240], [215, 300], [193, 330], [188, 400], [185, 470], [190, 600], [181, 632]], 3.6, 0], [[[214, 296], [246, 330], [252, 400], [255, 470], [250, 600], [259, 632]], 3, 0],
];
const JOURNEY = curve(path([[220, 84], [208, 90], [204, 112], [208, 138], [212, 160], [215, 188], [200, 178], [180, 196], [198, 204], [224, 192], [220, 164], [223, 146], [225, 126], [228, 104], [230, 84], [222, 58]]), 500, 2, W, H);

export function makeBody() {
  const still = new Buf(W, H), b = new Buf(W, H), moved = new Buf(W, H), D = new Float32Array(W * H), R = rng(12);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) D[y * W + x] = -bodyDist(x, y);
  const at = (x, y) => (x < 0 || y < 0 || x >= W || y >= H ? -99 : D[(y | 0) * W + (x | 0)]);
  const z = (x, y) => { const d = clamp(at(x, y) / 26); return Math.sqrt(1 - (1 - d) ** 2) * 26; };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const d = at(x, y);
    if (d <= 0) { // background: faint grid and drifting haze
      const g = x % 24 === 4 || y % 24 === 8 ? 0.16 : 0; still.set(x, y, tone(P.ink, 0.12 + g + fbm(x * 0.012, y * 0.012) * 0.42 - Math.hypot(x - 220, (y - 340) * 0.6) * 0.0011 + 0.25 * Math.exp(d / 12), x, y, 1)); continue;
    }
    const nx = z(x - 1, y) - z(x + 1, y), ny = z(x, y - 1) - z(x, y + 1);
    still.set(x, y, d < 1.2 ? P.glass[5] : tone(P.glass, 0.2 + 0.5 * Math.exp(-d / 3.4) + (-nx * 0.35 - ny * 0.4) * 0.16 + (fbm(x * 0.05, y * 0.03) - 0.5) * 0.12, x, y));
  }
  // bones: height-shaded capsules, seen through the glass
  const bone = (list, a = 0.62) => {
    const f = (x, y) => { let m = -99; for (const c of list) m = Math.max(m, -capsule(x, y, ...c)); return m; };
    let x0 = 1e9, x1 = 0, y0 = 1e9, y1 = 0; for (const [p, q, r, s, m, n] of list) { x0 = Math.min(x0, p - m, r - n); x1 = Math.max(x1, p + m, r + n); y0 = Math.min(y0, q - m, s - n); y1 = Math.max(y1, q + m, s + n); }
    for (let y = y0 | 0; y <= y1 + 1; y++) for (let x = x0 | 0; x <= x1 + 1; x++) { const d = f(x, y); if (d <= 0) continue; const v = 0.52 + (f(x + 1, y) - f(x - 1, y)) * 0.13 + (f(x, y + 1) - f(x, y - 1)) * 0.13 + Math.min(d, 3) * 0.05; still.mix(x, y, d < 1 ? P.bone[0] : tone(P.bone, v, x, y), a); }
  };
  const both = (l) => [l, l.map(([a, c, d, e, f, g]) => [440 - a, c, 440 - d, e, f, g])];
  for (const l of [[[172, 160, 151, 234, 3.4, 2.8], [170, 156, 173, 160, 6, 5], [148, 236, 154, 236, 4, 4]], [[147, 246, 134, 308, 2.3, 1.8]], [[153, 246, 140, 308, 2.1, 1.9]], [[186, 316, 195, 452, 4.4, 3.8], [196, 306, 186, 314, 5, 6], [189, 458, 201, 458, 6, 6]], [[193, 472, 197, 600, 4.6, 3], [188, 472, 200, 472, 4.5, 4.5]], [[186, 478, 190, 600, 1.8, 2]], [[196, 612, 184, 632, 4.5, 3]], [[208, 141, 174, 148, 2.4, 2.8]], [[176, 166, 194, 168, 4, 2], [180, 170, 192, 206, 4, 2]]]) for (const s of both(l)) bone(s);
  for (const s of both([[136, 320, 131, 330, 3, 2.4]])) bone(s);
  for (let q = 0; q < 4; q++) for (const s of both([[131 + q * 3 - 3, 330, 126 + q * 4, 343 + (q === 1 || q === 2 ? 4 : 0), 1.3, 1]])) bone(s);
  for (const s of both([[178, 292, 190, 280, 5, 7], [190, 280, 206, 296, 7, 5], [182, 300, 198, 316, 6, 4], [198, 316, 216, 320, 4, 4], [214, 296, 206, 292, 6, 6]])) bone(s, 0.55);
  for (let y = 108; y < 302; y += 8.4) { const w = lerp(4, 7.5, (y - 108) / 194); bone([[220 - w + 2, y, 220 + w - 2, y, 3.1, 3.1]], 0.7); bone([[220 - w - 3, y + 1, 220 + w + 3, y + 1, 1.3, 1.3]], 0.6); }
  bone([[220, 150, 220, 200, 3.6, 2.6]], 0.5);
  const lung = (side) => { const pts = side < 0 ? [[206, 156], [196, 158], [180, 180], [174, 216], [180, 236], [202, 226], [209, 200]] : [[234, 156], [244, 158], [260, 180], [266, 216], [260, 236], [244, 226], [246, 204], [236, 190]];
    const c = [pts.reduce((s, p) => s + p[0], 0) / pts.length, pts.reduce((s, p) => s + p[1], 0) / pts.length], f = path([...pts, pts[0]]), poly = Array.from({ length: 60 }, (_, i) => f(i / 60));
    for (let y = 150; y < 242; y++) for (let x = 168; x < 272; x++) { let ins = false, d = 1e9; for (let a = 0, q = 59; a < 60; q = a++) { const [ax, ay] = poly[a], [bx, by] = poly[q]; d = Math.min(d, Math.hypot(x - ax, y - ay)); if (ay > y !== by > y && x < ((bx - ax) * (y - ay)) / (by - ay) + ax) ins = !ins; } if (ins) still.mix(x, y, d < 1.4 ? P.lung[0] : tone(P.lung, 0.42 + (noise(x * 0.5, y * 0.5) - 0.5) * 0.6 + (c[0] - x + c[1] - y) * 0.006, x, y), 0.8); } };
  lung(-1); lung(1);
  const org = (hf, rp, x, y, s, o = {}) => still.blit(sprite(s, s, hf, rp, { base: 0.5, gain: 1.8, ...o }), x, y, { a: 0.86 });
  org(oval(33, 13, 0.16), P.organ, 206, 244, 71); org(oval(19, 10, -0.7), P.pink, 244, 252, 43); org(oval(9, 5, 0.7), P.gland, 262, 246, 21);
  const gut = curve(path(Array.from({ length: 26 }, (_, i) => [220 + (i & 1 ? 21 : -21) * (i % 4 < 2 ? 1 : 0.75), 266 + i * 1.7])), 700, 4.4, W, H); for (const [x, y, s, d] of gut.cells) if (Math.abs(d) < 3.8) still.mix(x, y, Math.abs(d) > 2.8 ? P.pink[0] : tone(P.pink, 0.55 - d * 0.1 + (s % 7 < 1 ? -0.15 : 0), x, y), 0.8);
  const colon = curve(path([[190, 308], [187, 288], [190, 268], [205, 263], [235, 263], [250, 268], [253, 288], [249, 306], [234, 314]]), 300, 6, W, H); for (const [x, y, s, d] of colon.cells) { const w = 4 + Math.abs(Math.sin(s * 0.4)) * 1.6; if (Math.abs(d) < w) still.mix(x, y, Math.abs(d) > w - 1 ? P.organ[0] : tone(P.organ, 0.62 - d * 0.08, x, y), 0.85); }
  // skull and brain
  for (const s of [[[220, 66, 220, 72, 27, 25], [220, 92, 220, 98, 14, 10]]]) bone(s, 0.42);
  for (const x of [209, 231]) still.blit(sprite(17, 15, oval(6.6, 5.4), P.ink), x, 82, { a: 0.75 }); still.blit(sprite(9, 11, oval(3, 4.4), P.ink), 220, 92, { a: 0.7 });
  for (let x = 211; x < 230; x += 3) for (let y = 100; y < 105; y++) still.mix(x, y, P.bone[0], 0.7);
  const cer = sprite(53, 41, (x, y) => { const q = 1 - (x / 24.5) ** 2 - (y / 18) ** 2; return q > 0 ? Math.sqrt(q) : 0; }, P.brain, { base: 0.55, gain: 1.5, cf: (x, y) => (Math.abs(x) < 0.8 ? P.brain[0] : Math.abs(Math.sin(x * 0.42 + 1.5 * Math.sin(y * 0.36 + (x > 0 ? 1 : 0)))) < 0.2 ? P.brain[1] : null) });
  still.blit(cer, 220, 58, { a: 0.93 });

  // vessels: main trunks plus random side branches that stay inside the body
  const vess = [];
  for (const [pts, w, art] of MAIN) {
    const c = curve(path(pts), 420, Math.ceil(w + 1), W, H); vess.push([c.cells, w, art, 0, c.len]);
    for (let s = 18; s < c.len; s += 7 + R() * 6) {
      const p = c.at(s); let x = p.x, y = p.y, a = Math.atan2(p.ny, p.nx) + (R() < 0.5 ? Math.PI : 0) + (R() - 0.5) * 1.2; const pt = [[x, y]], n = 9 + R() * 26;
      for (let i = 0; i < n; i++) { a += (R() - 0.5) * 0.7 + (y > 210 ? Math.sin(Math.PI / 2 - a) * 0.09 : 0); const X = x + Math.cos(a) * 1.4, Y = y + Math.sin(a) * 1.4; if (at(X, Y) < 3) { a += 1.2; continue; } x = X; y = Y; pt.push([x, y]); }
      if (pt.length > 4) vess.push([pt.map(([X, Y], i) => [Math.round(X), Math.round(Y), i * 1.4, 0, i / pt.length]), 0.9, art, s, 0]);
    }
  }
  const hs = sprite(33, 35, (x, y) => { const q = Math.max(1 - ((x + 3) / 11) ** 2 - ((y + 3) / 11) ** 2, 1 - ((x * 0.8 + y * -0.55 - 0) / 9) ** 2 - ((x * 0.55 + y * 0.8 - 3) / 13) ** 2); return q > 0 ? Math.sqrt(q) : 0; }, P.heart, { base: 0.55, gain: 1.6, cf: (x, y) => (Math.abs(x + 1 - y * 0.35) < 0.8 && y > -5 ? P.fat[2] : null) });

  /** o: beat 0..1, clamp 0..1 narrows vessels, heat 0..1, dose 0..1 how far along the journey, spread 0..1 brain fills with ice */
  function draw(t, { beat = 0, clamp: cl = 0, heat = 0, dose = -1, spread = 0, phase = t, nerves = 0 } = {}) {
    b.copy(still);
    if (heat > 0) for (let y = 34; y < 650; y++) for (let x = 110; x < 330; x++) { const d = at(x, y); if (d <= 0) continue; const core = Math.exp(-Math.hypot((x - 220) / 90, (y - 200) / 210)), k = heat * (0.25 + 0.75 * core) * (0.8 + 0.2 * Math.sin(y * 0.09 - t * 6)); b.mix(x, y, d < 1.4 ? [255, 220, 130] : tone([[70, 8, 30], [150, 24, 36], [230, 84, 40], [255, 176, 70]], core * 1.05 + (bayer(x, y) - 0.5) * 0.15, x, y), k * 0.62); }
    for (const [cells, w, art, s0] of vess) {
      const rp = art ? P.wall : P.vein, w1 = w * (1 - 0.42 * cl * (art ? 1 : 0.4)) + (art && w > 1 ? beat * 0.4 : 0);
      for (const [x, y, s, d] of cells) {
        const hit = surge(s + s0, t, 130), ww = w1 * (1 + (art ? 0.34 : 0.16) * hit); if (w > 1 && Math.abs(d) > ww) continue;
        const wave = Math.max(hit * 0.9, 0.6 * Math.pow(0.5 + 0.5 * Math.sin((s + s0) * 0.075 * (art ? -1 : 1) + phase * TAU), 6));
        if (w > 1) b.set(x, y, Math.abs(d) > ww - 0.9 ? rp[0] : tone(rp, 0.48 - d * 0.1 + wave * 0.5, x, y)); else b.mix(x, y, rp[wave > 0.5 ? 4 : 2], (cl > 0.5 && (x + y) & 1 ? 0.35 : 0.8) * (0.55 + wave * 0.45));
      }
    }
    if (nerves > 0) for (const pts of [[[220, 70], [220, 180], [220, 300], [200, 330], [194, 450], [190, 610]], [[220, 70], [220, 180], [220, 300], [240, 330], [246, 450], [250, 610]], [[220, 130], [176, 160], [150, 236], [136, 320]], [[220, 130], [264, 160], [290, 236], [304, 320]]]) { const f = path(pts); for (let i = 0; i < 260; i++) { const k = i / 260; if (k > nerves) break; const [x, y] = f(k), hit = surge(k * 300, t, 100); b.mix(x, y, [120, 240, 200], 0.7); b.mix(x + 1, y, [40, 150, 130], 0.7); if (hit > 0.6 && i % 5 === 0) { b.glow(x, y, 9, [90, 255, 200], 0.55, 2); b.rect(Math.round(x) - 1, Math.round(y) - 1, 3, 3, [230, 255, 244]); } } }
    b.glow(...HEART, 26, [255, 60, 50], 0.35 * beat + heat * 0.2);
    b.blit(hs, HEART[0], HEART[1], { to: [255, 200, 160], lit: beat * 0.35 }); if (beat > 0.55) b.blit(hs, HEART[0] + 1, HEART[1] + 1, { a: 0.5, to: [255, 200, 160], lit: 0.3 });
    if (dose >= 0) for (let i = 0; i < 70; i++) {
      const k = dose * 1.25 - noise(i * 3.7, 2) * 0.25; if (k <= 0 || k >= 1) continue; const p = JOURNEY.at(k * JOURNEY.len), o = (noise(i * 1.9, 8) - 0.5) * 5;
      const x = Math.round(p.x + p.nx * o), y = Math.round(p.y + p.ny * o); b.glow(x, y, 6, [90, 150, 190], 0.4, 2); b.rect(x - 1, y - 1, 2, 2, P.cocaine[3]);
    }
    if (spread > 0) { b.glow(220, 58, 40, [90, 170, 220], spread * 0.55); for (let i = 0; i < 90 * spread; i++) { const a = noise(i * 5.1, 3) * TAU * 2, r = Math.sqrt(noise(i * 2.3, 7)); b.set(220 + Math.cos(a) * r * 23 + Math.sin(t * 5 + i), 58 + Math.sin(a) * r * 16, P.cocaine[2 + (i & 1)]); } }
    // the chest breathes and the weight shifts from foot to foot
    const breath = 0.5 + 0.5 * Math.sin(t * 3.3), lean = Math.sin(t * 1.7) * 3.2;
    for (let y = 0; y < H; y++) { const chest = Math.exp(-(((y - 195) / 60) ** 2)), k = 1 - 0.06 * breath * chest, sh = lean * clamp((640 - y) / 640) + 0.8 * Math.sin(y * 0.02 + t * 2.4), yy = clamp(Math.round(y + breath * 2 * clamp((330 - y) / 120)), 0, H - 1); for (let x = 0; x < W; x++) { const X = clamp(Math.round(220 + (x - 220 - sh) * k), 0, W - 1), i = (yy * W + X) * 3, o = (y * W + x) * 3; moved.d[o] = b.d[i]; moved.d[o + 1] = b.d[i + 1]; moved.d[o + 2] = b.d[i + 2]; } }
    return moved;
  }
  const lead = (dose) => { const p = JOURNEY.at(clamp(dose * 1.25 - 0.12) * JOURNEY.len); return [p.x, p.y]; };
  return { draw, lead, HEART };
}
