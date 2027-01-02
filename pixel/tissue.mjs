// Widescreen close-ups for the life video, each 720 x 420: lungs, wiring, cerebellum, myelin, bone growth, bloodstream.
import { BEAT, Buf, sprite, ball, oval, curve, path, rng, noise, fbm, tone, clamp, lerp, smooth, bayer, ramp, TAU } from './lib.mjs';
import { P } from './palette.mjs';

export const W = 720, H = 420;
const backdrop = (b, rp, f = 0.014, lo = 0.1, hi = 0.85) => { for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) b.set(x, y, tone(rp, lo + fbm(x * f, y * f) * hi - 0.25 * smooth(200, 420, Math.hypot(x - W / 2, (y - H / 2) * 1.3)), x, y, 1)); };
const dot = (b, x, y, r, c, a = 1) => { for (let j = -Math.ceil(r); j <= r; j++) for (let i = -Math.ceil(r); i <= r; i++) if (i * i + j * j <= r * r + 0.3) b.mix(Math.round(x) + i, Math.round(y) + j, c, a); };
const RBC = [0, 1, 2].map((i) => sprite(25, 21, oval(10.5, 8 - i * 2.4, i * 0.5), P.rbc, { base: 0.55, gain: 1.2, cf: (x, y, v) => (Math.hypot(x / 10.5, y / (8 - i * 2.4)) < 0.42 ? tone(P.rbc, v - 0.25, x + 40 | 0, y + 40 | 0) : null) }));
const BLUE = ramp('#1a1238', '#33246a', '#5a3f9e', '#8a68c8', '#c4a8ec'), BRBC = [0, 1, 2].map((i) => sprite(25, 21, oval(10.5, 8 - i * 2.4, i * 0.5), BLUE, { base: 0.55, gain: 1.2 }));

// ---- air sacs: air 0..1 pushes the fluid out from the top left ----
export function makeAir() {
  const b = new Buf(W, H), R = rng(5), sac = []; for (let i = 0; i < 1500 && sac.length < 92; i++) { const c = [R() * (W + 60) - 30, R() * (H + 60) - 30, 27 + R() * 15]; if (sac.every((s) => Math.hypot(s[0] - c[0], s[1] - c[1]) > (s[2] + c[2]) * 0.86)) sac.push(c); }
  const own = new Uint8Array(W * H), D = new Float32Array(W * H); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let m = 9, k = 0; sac.forEach((s, i) => { const d = Math.hypot(x - s[0], y - s[1]) / s[2]; if (d < m) { m = d; k = i; } }); own[y * W + x] = k; D[y * W + x] = m + (noise(x * 0.09, y * 0.09) - 0.5) * 0.12; }
  const WET = ramp('#0f2a4a', '#1c4c78', '#3480a8', '#6cb8cc', '#c0ecec'), AIR = ramp('#2a1030', '#4c1c46', '#7c3058', '#b8566a', '#f0a090'), TIS = ramp('#3a0b2c', '#701c4e', '#b03c66', '#e87a88', '#ffc4b8');
  function draw(t, { air = 0, beat = 0 } = {}) {
    const fill = sac.map((s) => clamp(air * 1.7 - (s[0] / W * 0.5 + s[1] / H * 0.35) + 0.05)), breathe = 0.05 * Math.sin(t * 2.6) * air;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x, k = own[i], f = fill[k], s = sac[k], rr = lerp(0.72, 0.97, smooth(0, 1, f)) + breathe * f + 0.02 * beat, d = D[i] / rr; let c;
      if (d < 1) { const dx = (x - s[0]) / s[2], dy = (y - s[1]) / s[2], lev = lerp(-1.3, 1.25, f), wet = dy + 0.07 * Math.sin(x * 0.12 + t * 4) > lev; const v = 0.45 + (d > 0.8 ? 0.28 * (-dx - dy) : 0) - (1 - d) * 0.18; c = d > 0.93 ? TIS[4] : wet ? tone(WET, v + 0.15 + (noise(x * 0.08, y * 0.1 - t * 0.5) - 0.5) * 0.5 + (Math.abs(dy - lev) < 0.09 && f > 0.02 ? 0.5 : 0), x, y) : tone(AIR, v + 0.05 + 0.5 * Math.exp(-(((dx + 0.4) / 0.2) ** 2) - ((dy + 0.45) / 0.14) ** 2), x, y); }
      else c = tone(TIS, 0.5 - (d - 1) * 0.9 + (noise(x * 0.3, y * 0.3) - 0.5) * 0.35, x, y); b.set(x, y, c); }
    sac.forEach((s, k) => { for (let n = 0; n < 3; n++) { const a = t * (0.5 + 0.7 * fill[k]) * (k & 1 ? 1 : -1) + n * TAU / 3 + k, r = s[2] * lerp(0.86, 1.03, fill[k]), X = s[0] + Math.cos(a) * r, Y = s[1] + Math.sin(a) * r; dot(b, X, Y, 4.6, fill[k] > 0.6 ? P.rbc[1] : BLUE[1]); dot(b, X - 0.6, Y - 0.8, 3.3, fill[k] > 0.6 ? P.rbc[3] : BLUE[3]); if (fill[k] > 0.6 && n === 0) b.glow(X, Y, 10, [255, 90, 60], 0.3, 2); } });
    for (let i = 0; i < 70; i++) { const s = sac[(i * 7) % sac.length], f = fill[(i * 7) % sac.length]; if (f < 0.4) continue; const q = (t * 0.6 + i * 0.37) % 1, a = i * 2.4; b.rect(Math.round(s[0] + Math.cos(a) * q * s[2] * 0.95), Math.round(s[1] + Math.sin(a) * q * s[2] * 0.95), 2, 2, [200, 240, 255], 1 - q * 0.6); }
    return b;
  }
  return { draw, sac };
}

// ---- a patch of cortex wiring itself: grow, prune and one group of cells that holds the song ----
const HUES = { night: [ramp('#090818', '#110e2a', '#1d163e', '#2a1e50'), ramp('#1a2a5a', '#2f56a4', '#5a9ae0', '#a8dcff', '#f0fcff')], warm: [ramp('#180a1c', '#28102c', '#3e1a3e', '#562650'), ramp('#4a1a4a', '#8a3470', '#d8609a', '#ffa8c0', '#fff0f0')], grey: [ramp('#0a0c12', '#12161e', '#1c222c', '#28303c'), ramp('#22303c', '#3c5262', '#62808e', '#9cb8c0', '#dcecec')], gold: [ramp('#140c18', '#221224', '#351d30', '#4c2c3a'), ramp('#5a3a2a', '#a06a3a', '#e0a850', '#ffdc90', '#fffbe0')] };
const SONG = ramp('#6a2a08', '#cc6a14', '#ffb02e', '#ffe07a', '#fffce0');
export function makeWiring(hue = 'night', seed = 4) {
  const [bg, cl] = HUES[hue], still = new Buf(W, H), b = new Buf(W, H), R = rng(seed), cells = []; backdrop(still, bg);
  for (let i = 0; i < 4000 && cells.length < 30; i++) { const c = { x: 30 + R() * (W - 60), y: 30 + R() * (H - 60), r: 7 + R() * 5 }; if (cells.every((q) => Math.hypot(q.x - c.x, q.y - c.y) > 84)) cells.push(c); }
  cells.sort((p, q) => Math.hypot(p.x - 360, p.y - 210) - Math.hypot(q.x - 360, q.y - 210)); const SOMA = (rp, r) => sprite(2 * Math.ceil(r) + 5, 2 * Math.ceil(r) + 5, (x, y) => { const a = Math.atan2(y, x), rr = r * (1 + 0.16 * Math.cos(a * 3 + 1.6)), q = 1 - Math.hypot(x, y) / rr; return q > 0 ? Math.sqrt(q * (2 - q)) : 0; }, rp, { base: 0.55, gain: 1.5, cf: (x, y, v) => (Math.hypot(x, y) < r * 0.36 ? tone(P.nucleus, v + 0.2, x + 50 | 0, y + 50 | 0) : null) });
  for (const c of cells) { c.pts = []; c.body = SOMA(cl, c.r); c.gold = SOMA(SONG, c.r); const grow = (x, y, a, l, w, s) => { for (let i = 0; i < l; i++) { a += (R() - 0.5) * 0.3; x += Math.cos(a); y += Math.sin(a); s += 1; c.pts.push([x, y, s, w * (1 - i / l / 1.5)]); if (w > 0.7 && (i === Math.floor(l * 0.4) || i === Math.floor(l * 0.75))) grow(x, y, a + (R() < 0.5 ? 0.75 : -0.75), l * 0.6, w * 0.6, s); } }; const n = 5 + Math.floor(R() * 2); for (let q = 0; q < n; q++) { const a = q / n * TAU + R() * 0.7; grow(c.x + Math.cos(a) * c.r * 0.8, c.y + Math.sin(a) * c.r * 0.8, a, 34 + R() * 26, 1.9, 0); } c.max = Math.max(...c.pts.map((p) => p[2])); }
  const links = [], join = (i, j, w) => { const p = cells[i], q = cells[j], m = [(p.x + q.x) / 2 + (R() - 0.5) * 60, (p.y + q.y) / 2 + (R() - 0.5) * 50]; const f = path([[p.x, p.y], m, [q.x, q.y]]), n = Math.round(Math.hypot(p.x - q.x, p.y - q.y) * 1.15); links.push({ i, j, w, ph: R(), pts: Array.from({ length: n }, (_, k) => f(k / n)) }); };
  for (let i = 0; i < cells.length; i++) { const near = cells.map((q, j) => [Math.hypot(q.x - cells[i].x, q.y - cells[i].y), j]).filter(([d, j]) => j !== i).sort((p, q) => p[0] - q[0]).slice(0, 5); for (const [, j] of near) if (!links.some((l) => (l.i === i && l.j === j) || (l.i === j && l.j === i))) join(i, j, R()); }
  const song = [0, 1, 2, 3, 4, 5, 6]; for (let k = 0; k < 6; k++) join(k, k + 1, 2);
  /** grow 0..1 dendrites reach out; link 0..1 connections made; prune 0..1 the weak ones go; gold 0..1 the song cells; fade 0..1 cells going quiet; busy 0..1 traffic */
  function draw(t, { grow = 1, link = 1, prune = 0, gold = 0, fade = 0, busy = 1, beat = 0, shrink = 0 } = {}) {
    b.copy(still); const step = t / BEAT;
    links.forEach((l, n) => { const isS = l.w === 2, born = isS ? smooth(0.1, 0.5, Math.max(gold, 0)) : clamp(link * 1.35 - l.ph * 0.35), gone = isS ? 0 : clamp(prune * 1.6 - l.w * 1.25), off = !isS && (l.ph < fade) ? 0.75 : 0; if (born <= 0 || gone >= 1) return; const N = l.pts.length, end = N * born, strong = isS || prune > 0.3;
      for (let k = 0; k < end; k++) { if (gone > 0 && noise(k * 0.13, n) < gone * 1.1) continue; const [x, y] = l.pts[k], f = (((k / N - step * 0.5 + l.ph) % 1) + 1) % 1, hit = Math.exp(-((Math.min(f, 1 - f) / 0.05) ** 2)) * busy * (1 - off), rp = isS ? SONG : cl; let a = (0.5 + 0.3 * (strong ? 1 : 0) + 0.5 * hit) * (1 - off) * (1 - gone * 0.6); if (born < 1) a = Math.max(a, 0.85); b.mix(x, y, rp[hit > 0.5 ? 4 : hit > 0.15 ? 3 : 2], a); if ((strong || born < 1) && !gone) b.mix(x, y + 1, rp[hit > 0.3 ? 3 : 1], a * 0.9); if (hit > 0.8 && k % 4 === 0) b.glow(x, y, isS ? 11 : 7, isS ? [255, 170, 40] : cl[2], 0.45, 2); }
      if (born < 1 && born > 0.02) { const [x, y] = l.pts[Math.min(N - 1, end | 0)]; b.glow(x, y, 9, cl[3], 0.8, 3); b.rect(Math.round(x) - 1, Math.round(y) - 1, 3, 3, cl[4]); } });
    cells.forEach((c, i) => { const isS = gold > 0 && song.includes(i), rp = isS && gold > 0.3 ? SONG : cl, dead = !isS && ((i * 0.618) % 1) < fade ? 1 : 0, reach = c.max * grow * (1 - shrink * (0.45 + 0.35 * ((i * 0.41) % 1))) * (dead ? 0.5 : 1);
      for (const [x, y, s, w] of c.pts) { if (s > reach) continue; const q = dead ? 0.35 : 0.9; if (w > 1.1) { b.mix(x, y, rp[2], q); b.mix(x + 1, y, rp[1], q); b.mix(x, y + 1, rp[1], q); } else b.mix(x, y, rp[s > reach - 3 && grow < 1 ? 4 : 2], q * 0.85); }
      const hit = dead ? 0 : Math.exp(-5 * (((step + (isS ? -i * 0.25 : i * 0.37)) % 2 + 2) % 2 / 2)) * busy; b.glow(c.x, c.y, 26 + 14 * hit, isS ? [255, 160, 40] : cl[2], (isS ? 0.35 + 0.5 * hit : 0.2 + 0.4 * hit) * (dead ? 0.2 : 1), 4); b.blit(isS && gold > 0.3 ? c.gold : c.body, c.x, c.y - 2 * hit, { to: dead ? [40, 44, 60] : rp[4], lit: dead ? 0.7 : 0.55 * hit }); });
    return b;
  }
  return { draw, cells, song: song.map((i) => [cells[i].x, cells[i].y]) };
}

// ---- cerebellum: Purkinje cells, flat fans reading thousands of fibres ----
export function makePurkinje() {
  const still = new Buf(W, H), b = new Buf(W, H), R = rng(9), G = ramp('#0b2a34', '#14606a', '#2aa898', '#7ce8c0', '#eafff0'); backdrop(still, ramp('#0a0a1e', '#121434', '#1c2250', '#28326a'));
  for (let y = 292; y < H; y++) for (let x = 0; x < W; x++) if (y > 296 + 6 * Math.sin(x * 0.03)) still.mix(x, y, [58, 30, 78], 0.4); for (let i = 0; i < 1900; i++) { const x = R() * W, y = 312 + R() * 110; dot(still, x, y, 3.2, P.gland[1]); dot(still, x - 0.5, y - 0.7, 2.2, P.gland[3 + (i & 1)]); }
  const cells = [110, 290, 460, 630].map((x) => ({ x, y: 286, pts: [] })); for (const c of cells) { const br = (x, y, a, l, w, s) => { for (let i = 0; i < l; i++) { a += (R() - 0.5) * 0.16 + (-Math.PI / 2 - a) * 0.004; x += Math.cos(a); y += Math.sin(a); if (y < 16 || Math.abs(x - c.x) > 92) return; s++; c.pts.push([x, y, s, w * (1 - (i / l) * 0.35)]); if (i > 3 && i % Math.max(6, Math.round(l * 0.22)) === 0 && w > 1.0) br(x, y, a + (R() < 0.5 ? 1 : -1) * (0.45 + R() * 0.45), l * 0.72, w * 0.66, s); } }; br(c.x, c.y - 14, -Math.PI / 2 - 0.35, 74, 3.4, 0); br(c.x, c.y - 14, -Math.PI / 2 + 0.35, 74, 3.4, 0); }
  const BODY = sprite(43, 47, (x, y) => { const q = 1 - (x / (y < 0 ? 15 + y * 0.35 : 15)) ** 2 - (y / (y < 0 ? 22 : 17)) ** 2; return q > 0 ? Math.sqrt(q) : 0; }, G, { base: 0.55, gain: 1.6, cf: (x, y, v) => (Math.hypot(x, y - 3) < 6 ? tone(P.nucleus, v + 0.1, x + 50 | 0, y + 50 | 0) : null) }), fib = Array.from({ length: 34 }, (_, i) => ({ y: 22 + i * 7.6 + R() * 3, v: 0.5 + R(), ph: R() }));
  /** error 0..1 red climbing-fibre alarm; learn 0..1 the fans settle into one clean rhythm */
  function draw(t, { error = 0, learn = 0, beat = 0 } = {}) {
    b.copy(still); const step = t / BEAT;
    for (const f of fib) for (let x = 0; x < W; x++) { const y = f.y + 2 * Math.sin(x * 0.02 + f.ph * 9), k = (((x / 260 - t * f.v + f.ph) % 1) + 1) % 1, hit = Math.exp(-((Math.min(k, 1 - k) / 0.04) ** 2)); b.mix(x, y, hit > 0.3 ? [190, 220, 255] : [70, 84, 150], 0.35 + 0.6 * hit); }
    cells.forEach((c, i) => { const f = (((step + (1 - smooth(0, 1, learn)) * i * 0.37) % 1) + 1) % 1, rise = Math.min(1, f / 0.16, (1 - f) / 0.16), pop = (1 - f) * Math.min(1, f / 0.16); for (const [x, y, s, w] of c.pts) { const q = Math.exp(-(((s / 190 - (1 - f) * 1.2) / 0.13) ** 2)) * (0.4 + 0.6 * learn) * rise, rp = G, lv = q > 0.6 ? 4 : q > 0.25 ? 3 : 2; if (w > 1.2) dot(b, x, y, w * 0.8, rp[lv - 1]); b.mix(x, y, rp[lv], 0.95); if (s % 5 === 0) b.mix(x + 1, y - 1, rp[lv], 0.8); if (q > 0.85 && s % 8 === 0) b.glow(x, y, 8, [90, 255, 200], 0.4, 2); }
      if (error > 0) { const lead = c.pts.length * clamp(error * 1.2); c.pts.forEach(([x, y, s], n) => { if (n < lead && n % 2 === 0) { b.mix(x + 2 * Math.sin(s * 0.5), y + 1, [255, 90 + 90 * beat, 70], 0.75 * error); if (n % 60 === 0) b.glow(x, y, 12, [255, 70, 50], 0.4 * error, 3); } }); }
      b.glow(c.x, c.y, 40 + 18 * pop, error > 0.4 ? [255, 90, 70] : [70, 240, 190], 0.4 + 0.3 * pop, 4); b.blit(BODY, c.x, c.y - 2 * pop, { to: error > 0.4 ? [255, 150, 120] : G[4], lit: 0.45 * pop }); for (let y = c.y + 18; y < H; y++) { const x = c.x + 5 * Math.sin(y * 0.04 + i), k = (((y / 90 - step) % 1) + 1) % 1; b.rect(Math.round(x), y, 3, 1, G[k < 0.12 ? 4 : 2]); } });
    return b;
  }
  return { draw, cells };
}

// ---- nerve fibres being wrapped in myelin ----
export function makeAxon() {
  const still = new Buf(W, H), b = new Buf(W, H); backdrop(still, ramp('#0c0a1e', '#151232', '#221c4a', '#302862')); const Y = [96, 222, 344], RR = [15, 21, 14], SEG = 168, F = ramp('#5a2408', '#b05a18', '#f0a038', '#ffdc84', '#fffbe0');
  const OL = sprite(67, 61, (x, y) => { const a = Math.atan2(y, x), r = 25 * (1 + 0.18 * Math.cos(a * 5)), q = 1 - Math.hypot(x, y) / r; return q > 0 ? Math.sqrt(q * (2 - q)) : 0; }, P.dat, { base: 0.5, gain: 1.6, cf: (x, y, v) => (Math.hypot(x, y) < 9 ? tone(P.nucleus, v + 0.1, x + 60 | 0, y + 60 | 0) : null) });
  /** wrap 0..1 how much is insulated; worn 0..1 thins it again with age; rate scales the traffic; even keeps its speed the same while wrap or worn changes */
  function draw(t, { wrap = 0, worn = 0, rate = 1, beat = 0, even = 0 } = {}) {
    b.copy(still); const step = (t / BEAT) * rate;
    Y.forEach((cy, n) => { const r = RR[n], off = n * 62 + 40, my = (x) => cy + 5 * Math.sin(x * 0.012 + n * 2 + t * 0.6);
      for (let x = 0; x < W; x++) { const c = my(x); for (let q = -r; q <= r; q++) { const e = q / r; b.set(x, Math.round(c) + q, Math.abs(q) > r - 1.4 ? F[0] : tone(F, 0.52 - e * 0.3 + (Math.sin((q + Math.sin(x * 0.03) * 2) * 1.3) > 0.6 ? -0.12 : 0) + (noise(x * 0.1, q * 0.4 + n * 9) - 0.5) * 0.2, x, q + 50)); } }
      for (let k = -1; k < 5; k++) { const w = clamp(wrap * 1.7 - ((k + 1) * 0.13 + n * 0.1)), x0 = k * SEG + off, x1 = x0 + SEG - 20, len = (x1 - x0) * smooth(0, 0.6, w), m = (x0 + x1) / 2, th = lerp(3, 15, w) * (1 - 0.5 * worn); if (w <= 0) continue;
        for (let x = Math.max(0, Math.round(m - len / 2)); x < Math.min(W, m + len / 2); x++) { const edge = Math.min(x - m + len / 2, m + len / 2 - x), T = th * Math.sqrt(clamp(edge / 14)) * (1 - worn * 0.7 * smooth(0.35, 0.75, noise(x * 0.05, k * 5 + n * 3))), c = my(x); for (let q = -r - T; q <= r + T; q++) { const e = q / (r + T), ring = Math.abs(q) > r ? (Math.floor((Math.abs(q) - r) / 3) & 1 ? 0.1 : -0.06) : 0; b.set(x, Math.round(c + q), Math.abs(q) > r + T - 1.3 ? P.whiteMatter[0] : tone(P.whiteMatter, 0.72 - e * 0.42 + ring + (Math.sin(x * 0.42 + q * 0.12) > 0.86 ? -0.12 : 0) - worn * 0.2, x, q + 90 | 0)); } } }
      const full = clamp(wrap * 1.3 - 0.2) * (1 - worn * 0.7); for (let j = 0; j < 3; j++) { let u = ((step * (even || lerp(0.12, 0.5, full)) + j / 3 + n * 0.21) % 1) * (W + 80) - 40; if (full > 0.4) { const node = (u - off + 10) / SEG, i = Math.floor(node), fr = node - i; u = lerp(u, (i + smooth(0.55, 1, fr)) * SEG + off - 10, smooth(0.4, 0.8, full)); } const c = my(u), sz = 26 + 16 * full; b.glow(u, c, sz + 12, [120, 200, 255], 0.75, 5); dot(b, u, c, 6 + 3 * full, [150, 220, 255], 0.8); dot(b, u, c, 3 + 2 * full, [255, 255, 255]); for (let q = 0; q < 26; q++) b.mix(u - q * 2, c + (q % 3) - 1, [170, 220, 255], 0.5 * (1 - q / 26)); } });
    for (const [x, y, to] of [[250, 160, [[222, 124], [298, 124], [216, 192], [296, 192]]], [544, 286, [[512, 318], [594, 318], [502, 254], [572, 254]]]]) { const g = smooth(0, 0.35, wrap) * (1 - worn * 0.5); for (const [a, c] of to) for (let i = 0; i < 60 * smooth(0, 0.35, wrap); i++) { const k = i / 60; dot(b, lerp(x, a, k), lerp(y, c, k) + 6 * Math.sin(k * 3.1), 3 - k, P.dat[2 + (i & 1)]); } if (g > 0) b.blit(OL, x, y + 2 * Math.sin(t * 2), { to: P.dat[4], lit: beat * 0.3 }); }
    return b;
  }
  return { draw };
}

// ---- growth plate: stacks of cartilage cells dividing, swelling and turning to bone ----
export function makePlate() {
  const b = new Buf(W, H), CART = ramp('#101c3c', '#1c3260', '#30548a', '#5486b0', '#94c4d8'), CELL = ramp('#3a0b3c', '#7c2464', '#c84c8c', '#f490b0', '#ffdce0');
  const chip = Array.from({ length: 8 }, (_, i) => { const h = lerp(4, 14, i / 7), w = lerp(15, 13.5, i / 7); return sprite(2 * Math.ceil(w) + 3, 2 * Math.ceil(h) + 3, oval(w, h), CELL, { base: 0.55, gain: 1.6, cf: (x, y, v) => (Math.hypot(x / (w * 0.32), y / (h * 0.5)) < 1 ? tone(P.nucleus, v, x + 50 | 0, y + 50 | 0) : null) }); });
  /** rate 0..1 growth speed; hormone 0..1 molecules raining in */
  function draw(t, { rate = 0.3, hormone = 0, beat = 0, shift = t } = {}) {
    const bone = 318; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const e = bone + 9 * Math.sin(x * 0.05) + 14 * (noise(x * 0.06, 3 + shift * 0.4) - 0.5); if (y > e) { const hole = noise(x * 0.045, (y - shift * 9) * 0.05) - 0.5 + 0.2 * Math.sin(x * 0.09); b.set(x, y, hole > 0.16 ? tone(P.wall, 0.25 + noise(x * 0.3, y * 0.3) * 0.5, x, y) : tone(P.bone, 0.62 + (noise(x * 0.12, (y - shift * 9) * 0.12) - 0.5) * 0.6 - hole * 0.6, x, y)); } else b.set(x, y, tone(CART, 0.36 + fbm(x * 0.02, y * 0.02) * 0.4 + 0.1 * Math.sin(x * TAU / 36), x, y)); }
    for (let c = 0; c < 20; c++) { // each cell is born at the top of its stack, moves down, swells, and becomes bone
      const cx = 18 + c * 36, phi = shift * lerp(0.4, 1.4, rate) + c * 0.37, fr = phi - Math.floor(phi); let y = 4, next = y + 13;
      for (let n = 0; n < 40; n++) { const at = lerp(y, next, fr); if (at > bone) break; const id = n - Math.floor(phi), k = smooth(120, 290, at), s = smooth(50, 80, at) * (1 - smooth(150, 180, at)) * smooth(0.75, 1, Math.sin(t * 1.6 + noise(id + 500, c) * 40));
        b.blit(chip[Math.min(7, Math.floor(k * 7.99))], cx + 2 * Math.sin(at * 0.05 + c), at, { to: s > 0 ? [255, 255, 255] : [255, 200, 140], lit: Math.max(0.35 * s, 0.5 * smooth(262, 296, at)) }); if (s > 0) b.glow(cx, at, 18, [255, 160, 210], (0.4 * rate + 0.15) * s, 3); y = next; next = y + lerp(13, 31, smooth(120, 290, y)); } }
    if (hormone > 0) for (let i = 0; i < 90 * hormone; i++) { const y = ((i * 47 + t * 70 * (0.6 + (i % 5) * 0.15)) % 330), x = ((i * 91.7) % W) + 10 * Math.sin(t * 2 + i); b.glow(x, y, 7, [255, 180, 60], 0.45, 2); dot(b, x, y, 2.2, P.dopamine[3]); }
    return b;
  }
  return { draw };
}

// ---- inside a blood vessel: whatever the body is sending this year goes past ----
export const MOLECULE = { cortisol: ramp('#5a1408', '#c03a14', '#ff7a2a', '#ffc070', '#fff0d0'), oxytocin: ramp('#5a0c3c', '#b82a74', '#ff6aa8', '#ffb4d0', '#fff0f6'), hormone: ramp('#5a3a08', '#c08414', '#ffc82e', '#ffec90', '#fffbe0'), caffeine: ramp('#3a1c08', '#8a4a18', '#d08a3c', '#f6cf8c', '#fff6dc'), alcohol: ramp('#123a4a', '#2a8a9a', '#6fe0d8', '#c4fff0', '#ffffff'), thc: ramp('#123a0c', '#3a8a1c', '#7ce03a', '#c8ff8c', '#f8ffe8'), mdma: ramp('#4a0c4a', '#a01c9a', '#ff50d8', '#ffaef0', '#fff0fc'), nicotine: ramp('#4a2a06', '#a06414', '#f0a830', '#ffdc90', '#fff8e4'), psilocin: ramp('#0c1c5a', '#2a48c0', '#6a8cff', '#b4c8ff', '#f2f6ff'), ketamine: ramp('#1c2a3a', '#4c6e8c', '#94c4dc', '#d4f0fa', '#ffffff'), cocaethylene: ramp('#3a0a5a', '#8424c0', '#c86cff', '#eab8ff', '#fff4ff'), ammonia: ramp('#2a0c4a', '#6a24a8', '#b45cff', '#deb4ff', '#faf2ff'), adrenaline: ramp('#0c3a5a', '#1a7ab8', '#48c0ff', '#aae8ff', '#f0fcff') };
export function makeStream() {
  const b = new Buf(W, H), wallR = P.wall, BIGR = [0, 1, 2].map((i) => sprite(41, 35, oval(18, 14 - i * 4.2, i * 0.5), P.rbc, { base: 0.55, gain: 1.7, cf: (x, y, v) => (Math.hypot(x / 18, y / (14 - i * 4.2)) < 0.42 ? tone(P.rbc, v - 0.25, x + 40 | 0, y + 40 | 0) : null) })), cells = Array.from({ length: 84 }, (_, i) => ({ x: noise(i * 3.1, 1) * 900, y: 92 + noise(i * 7.7, 2) * 236, z: 0.5 + noise(i, 4) * 0.8, k: i % 3 })).sort((p, q) => p.z - q.z), WH = sprite(53, 51, (x, y) => { const q = 1 - Math.hypot(x, y) / (22 + 1.6 * Math.sin(Math.atan2(y, x) * 9)); return q > 0 ? Math.sqrt(q * (2 - q)) : 0; }, P.white, { base: 0.5, gain: 1.6, cf: (x, y, v) => (Math.hypot(x + 4, y - 2) < 9 || Math.hypot(x - 7, y + 4) < 6 ? tone(P.vesicle, v, x + 60 | 0, y + 60 | 0) : null) }), mols = Object.fromEntries(Object.entries(MOLECULE).map(([k, rp]) => [k, sprite(17, 17, (x, y) => { const q = Math.max(1 - Math.hypot(x + 3, y) / 4.6, 1 - Math.hypot(x - 3.4, y - 1.6) / 4.2, 1 - Math.hypot(x + 0.5, y - 4) / 3.4); return q > 0 ? Math.sqrt(q) : 0; }, rp, { base: 0.65, gain: 1.1 })]));
  let spot = [360, 210]; // one molecule stays near the middle so that a label can follow it
  /** kind: which molecule; amount 0..1; speed; tight 0..1 squeezes the walls */
  function draw(t, { kind = 'cortisol', amount = 1, speed = 1, tight = 0, beat = 0 } = {}) {
    const top = (x) => 58 + tight * 46 - 9 * beat + 6 * Math.sin(x * 0.016 + t) , bot = (x) => 362 - tight * 46 + 9 * beat + 6 * Math.sin(x * 0.014 + 2 + t), rp = MOLECULE[kind];
    for (let x = 0; x < W; x++) { const T = top(x), B = bot(x); for (let y = 0; y < H; y++) { const d = y < H / 2 ? T - y : y - B; let c; if (d > 0) { const cell = ((x + (d > 16 ? 28 : 0)) % 56) / 56, band = d % 16; c = d < 3 ? wallR[4] : tone(wallR, 0.62 - d * 0.006 + (band < 1.6 || cell < 0.035 ? -0.32 : 0) + 0.12 * Math.sin(cell * Math.PI) + (d < 16 && Math.hypot((cell - 0.5) * 56 / 9, (d - 8) / 4) < 1 ? -0.28 : 0), x, y); } else { const k = clamp(-d / 60), w = noise(x * 0.012 - t * speed * 1.3, y * 0.05); c = tone([[42, 6, 20], [74, 12, 30], [116, 26, 42], [160, 48, 54]], 0.72 - k * 0.5 + (w - 0.5) * 0.7, x, y); } b.set(x, y, c); } }
    cells.forEach((c, i) => { const x = ((c.x + t * speed * 170 * c.z) % 900) - 60, m = (top(x) + bot(x)) / 2, y = m + (c.y - 210) * (1 - 0.45 * tight) + 6 * Math.sin(t * 2 + i); if (i === 40) b.blit(WH, x, y); else b.blit((c.z > 0.8 ? BIGR : RBC)[(c.k + Math.floor(t * 3 + i * 0.381)) % 3], x, y, { to: [60, 8, 24], lit: c.z < 0.8 ? 0.45 : 0 }); });
    for (let i = 0; i < 64 * amount; i++) { const v = 110 + (i % 7) * 26, x = i ? ((i * 83.3 + t * speed * v) % 820) - 50 : 350 + 60 * Math.sin(t * 0.35), m = (top(x) + bot(x)) / 2, y = m + (noise(i * 5.3, 8) - 0.5) * 230 * (1 - 0.4 * tight) + 9 * Math.sin((i ? 3 : 1.2) * t + i); if (!i) spot = [x, y]; b.glow(x, y, 15, rp[2], 0.5, 3); b.blit(mols[kind], x, y); }
    for (let i = 0; i < 9; i++) { const x = 44 + i * 80, up = i & 1, y = up ? top(x) + 3 : bot(x) - 3, g = amount > 0.25 ? smooth(-0.1, 0.5, Math.sin(t * 2.2 + i * 1.7)) : 0, on = g > 0.5; for (const s of [-6, 6]) b.rect(Math.round(x + s) - 2, Math.round(y) - 7, 4, 14, P.receptor[on ? 4 : 2]); if (on) { b.blit(mols[kind], x, y + (up ? 6 : -6)); } if (g > 0) b.glow(x, y, 24, rp[2], 0.55 * g, 4); }
    return b;
  }
  return { draw, spot: () => spot };
}
