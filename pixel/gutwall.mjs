// The wall of the gut, cut open, 440 x 740: villi reaching into the food, gland cells, blood, two sheets of nerve cells and the muscle that squeezes.
import { Buf, sprite, ball, oval, amoeba, curve, path, rng, noise, fbm, tone, clamp, lerp, smooth, surge, ramp, TAU, BEAT } from './lib.mjs';

export const W = 440, H = 740;
const LUM = ramp('#120a1c', '#241430', '#3c2240', '#5a3650'), EPI = ramp('#4a1430', '#8c2c50', '#c8587a', '#f090a0', '#ffd0cc'), CORE = ramp('#3a0e2c', '#64203e', '#8e3650', '#b85a68'), SUB = ramp('#2c1238', '#4a2254', '#6c3a72', '#96609a'), MUS = ramp('#4a0c1e', '#8a2034', '#c04450', '#e88078', '#ffc0a8'), RED = ramp('#4a0612', '#a01424', '#e03a3a', '#ff8a6c', '#ffd8b8'), NER = ramp('#063a44', '#0e7480', '#30c4be', '#98f4dc', '#f4fffa'), SER = ramp('#5a3004', '#c07a10', '#ffc42c', '#ffec90', '#fffce8');
const FX = [[-8, 34, 250], [80, 36, 214], [172, 37, 236], [264, 37, 206], [354, 36, 230], [444, 34, 220]], BASE = 452, PLEX = [606, 622, 604, 624, 608], NX = [30, 122, 214, 306, 398];
export const VILLUS = [80, 262], MUSCLE = [220, 556], PLEXUS = [NX[2], PLEX[2]], VAGUS = [404, 700];
export function makeGutWall() {
  const still = new Buf(W, H), b = new Buf(W, H), out = new Buf(W, H), D = new Float32Array(W * H), blood = [], R = rng(9);
  const dist = (x, y) => { let m = -99; FX.forEach(([c, w, top], i) => { const cx = c + 7 * Math.sin(y * 0.021 + i * 1.8), d = y < top + w ? w - Math.hypot(x - cx, y - top - w) : w + 10 * smooth(BASE - 50, BASE + 10, y) - Math.abs(x - cx); m = Math.max(m, d); }); return y > BASE - 14 ? Math.max(m, y - BASE + 14) : m; };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) D[y * W + x] = dist(x, y); const at = (x, y) => D[clamp(y | 0, 0, H - 1) * W + clamp(x | 0, 0, W - 1)];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const d = at(x, y), i = y * W + x, gx = at(x + 1, y) - at(x - 1, y), gy = at(x, y + 1) - at(x, y - 1), lit = -(gx * 0.3 + gy * 0.4) * 0; let c;
    if (d <= 0) c = tone(LUM, 0.15 + fbm(x * 0.016, y * 0.016) * 0.7 + 0.5 * Math.exp(d / 9), x, y, 1);
    else if (y < BASE + 24 && d < 15) { const steep = Math.abs(gx) > Math.abs(gy), s = steep ? y : x, cell = s % 10; c = d < 2.4 ? (s % 3 < 1.5 ? EPI[4] : EPI[3]) : cell < 1 ? EPI[0] : Math.hypot(cell - 5.5, (d - 9.5) * 0.8) < 2.7 ? [92, 40, 120] : d > 13.8 ? EPI[0] : tone(EPI, 0.66 - d * 0.02 + gx * 0.09 - gy * 0.05 + (noise(x * 0.3, y * 0.3) - 0.5) * 0.12, x, y); }
    else if (y < BASE + 26) { c = tone(CORE, 0.34 + (fbm(x * 0.06, y * 0.06) - 0.4) * 0.9, x, y); if (d > 17 && d < 22.5 && y < BASE) { c = tone(RED, 0.55 - (d - 20) * 0.14, x, y); blood.push([x, y, y, d, c]); } }
    else if (y < 514) { c = tone(SUB, 0.36 + (fbm(x * 0.03, y * 0.09) - 0.4) * 1.1, x, y); const v = Math.abs(y - 490 - 5 * Math.sin(x * 0.03)); if (v < 6.5) { c = v > 5.3 ? RED[0] : tone(RED, 0.6 - (y - 490) * 0.05, x, y); blood.push([x, y, x, v, c]); } }
    else if (y < 588) { const r = Math.floor((y - 514) / 18.5), u = (x + (r & 1) * 17) % 34 - 17, v = (y - 514) % 18.5 - 9.2, q = Math.hypot(u / 16.5, v / 9); c = q > 1 ? MUS[0] : q > 0.86 ? MUS[1] : tone(MUS, 0.55 - (u * 0.012 + v * 0.03) + (noise(x * 0.5, y * 0.5) - 0.5) * 0.2, x, y); }
    else if (y < 640) c = tone(SUB, 0.2 + (fbm(x * 0.05, y * 0.05) - 0.4) * 0.8, x, y);
    else if (y < 706) { const v = (y + 3 * Math.sin(x * 0.03 + Math.floor(y / 9))) % 9; c = v < 1.2 ? MUS[0] : tone(MUS, 0.62 - v * 0.05 + (noise(x * 0.05, y * 0.6) - 0.5) * 0.35, x, y); }
    else c = tone(LUM, 0.3 - (y - 706) * 0.008 + fbm(x * 0.02, y * 0.02) * 0.3, x, y);
    still.set(x, y, c);
  }
  // nerves: a net between the muscles, a finer one below the villi, one fibre up each villus to the gland cells
  const EC = [], line = (pts) => curve(path(pts), 260, 3, W, H), net = [], fib = [];
  FX.slice(1, 5).forEach(([c, w, top], i) => { for (const [y, s] of [[top + 66, 1], [top + 122, -1]]) EC.push([c + 7 * Math.sin(y * 0.021 + (i + 1) * 1.8) + s * (w - 8), y, s]); const cx = (y) => c + 7 * Math.sin(y * 0.021 + (i + 1) * 1.8); fib.push(line([[NX[i] + 40, 500], [cx(430), 430], [cx(top + 130), top + 130], [cx(top + 50), top + 50]])); for (const [ex, ey, s] of EC.slice(-2)) fib.push(line([[cx(ey + 40), ey + 40], [cx(ey + 14) + s * 6, ey + 14], [ex - s * 9, ey + 2]])); });
  for (let i = 0; i < 4; i++) { net.push(line([[NX[i], PLEX[i]], [NX[i] + 46, PLEX[i] + 9], [NX[i + 1], PLEX[i + 1]]])); net.push(line([[NX[i], PLEX[i]], [NX[i] + 40, PLEX[i] - 14], [NX[i + 1], PLEX[i + 1]]])); }
  NX.forEach((x, i) => { net.push(line([[x, PLEX[i]], [x + 14, 560], [x + (i < 4 ? 40 : -10), 500]])); net.push(line([[x, PLEX[i]], [x + 8, 650], [x + 26, 690]])); });
  const VG = path([[452, 734], [404, 700], [360, 664], [306, PLEX[3]], [214, PLEX[2]], [122, PLEX[1]], [30, PLEX[0]]]), vg = curve(VG, 500, 5, W, H);
  const soma = sprite(41, 37, amoeba(19, 5, 0.42, 5, 0.82), NER, { base: 0.5, gain: 1.6, cf: (x, y) => (Math.hypot(x, y) < 5 ? (Math.hypot(x, y) < 2 ? [240, 255, 250] : [20, 80, 110]) : null) }), small = sprite(21, 19, amoeba(9, 8, 0.4, 4, 0.85), NER, { base: 0.5, gain: 1.3 });
  const ecs = sprite(23, 17, oval(11, 7.6), SER, { base: 0.5, gain: 1.4, cf: (x, y) => (Math.hypot(x + 3, y) < 3 ? [120, 50, 90] : null) }), ser = sprite(9, 9, ball(4.2), SER, { base: 0.6, gain: 0.9 });
  const BUG = [['#0c3a2a', '#1c7a50', '#4cc87c', '#b0f4b0'], ['#3a1450', '#7a34a0', '#c070e0', '#f0c0ff'], ['#4a2408', '#a05a14', '#f0a040', '#ffe0a0'], ['#0c2a5a', '#2460b0', '#5aa4f0', '#c0e4ff']].map((r, i) => sprite(19, 11, i === 2 ? ball(4.6) : oval([8, 7, 0, 9][i], 3.6), ramp(...r), { base: 0.5, gain: 1.2 })), bugs = Array.from({ length: 46 }, (_, i) => ({ x: R() * W, y: R() * 210, k: i % 4, v: 0.5 + R(), p: R() * 9, f: R() < 0.5 })), crumbs = Array.from({ length: 12 }, () => [R() * W, 20 + R() * 160, 5 + R() * 8, R() * 9]);
  const fibre = (c, t, dir, on, w) => { for (const [x, y, s, d] of c.cells) { if (Math.abs(d) > w) continue; const hit = surge(dir * s, t, 80) * on; b.mix(x, y, Math.abs(d) > w - 0.8 ? NER[0] : NER[hit > 0.55 ? 4 : hit > 0.2 ? 3 : 2], 0.55 + 0.45 * on); if (hit > 0.92 && Math.abs(d) < 0.6 && (s | 0) % 6 === 0) b.glow(x, y, 9, NER[2], 0.55, 3); } };
  /** pale 0..1 blood drained away; nerve 0..1 how busy the nets are; squeeze 0..1 depth of the wave, speed: waves per bar; sero 0..1 serotonin leaving the gland cells; vagus -1 up to the brain, 1 down from it, 0 quiet; calm: slow waves */
  function draw(t, { pale = 0, nerve = 0.4, squeeze = 0.25, speed = 1, sero = 0, vagus = 0, beat = 0 } = {}) {
    b.copy(still);
    for (const [x, y, s, d, c] of blood) { const q = surge(s * (y > 470 ? 1 : -1), t * (1 - 0.6 * pale), 60), k = pale * (d > 18.5 && d < 21 && y < 470 ? 0.85 : 1); b.set(x, y, c.map((v, i) => lerp(v * (1 + 0.35 * q), [124, 96, 140][i] * (0.6 + 0.3 * q), k))); if (q > 0.96 && !(x % 5) && !(y % 4) && pale < 0.6) b.glow(x, y, 7, [255, 80, 60], 0.35 * (1 - pale), 2); }
    if (pale > 0) for (let y = 200; y < 510; y++) for (let x = 0; x < W; x++) if (D[y * W + x] > 0) b.mix(x, y, [92, 84, 140], 0.36 * pale);
    crumbs.forEach(([x, y, r, p]) => { const X = ((x + t * 16 * speed) % (W + 40)) - 20, Y = y + 5 * Math.sin(t + p); for (let j = -r | 0; j <= r; j++) for (let i = -r | 0; i <= r; i++) if (Math.hypot(i, j) < r * (0.75 + 0.3 * noise(i * 0.4 + p, j * 0.4))) b.set(X + i, Y + j, tone(ramp('#3a2010', '#7a4a20', '#b88040', '#e8c080'), 0.55 - (i + j) * 0.03, X + i | 0, Y + j | 0)); });
    bugs.forEach((g) => { const X = ((g.x + t * 22 * g.v * speed) % (W + 30)) - 15, Y = g.y + 7 * Math.sin(t * 1.6 * g.v + g.p); if (at(X, Y) < -6) { b.blit(BUG[g.k], X, Y, { flip: g.f }); for (let i = 0; i < 9; i++) b.mix(X + (g.f ? 1 : -1) * (9 + i), Y + 2 * Math.sin(i * 0.9 - t * 16), [210, 220, 230], 0.55); } });
    for (const c of fib) fibre(c, t, vagus < 0 ? -1 : 1, Math.max(nerve * 0.7, sero), 1.5); for (const c of net) fibre(c, t, 1, nerve, 1.7); if (vagus) fibre(vg, t, vagus < 0 ? -1 : 1, 1, 4.4); else fibre(vg, t, 1, 0.2, 4.4);
    NX.forEach((x, i) => { const on = nerve * Math.max(0, Math.sin(t / BEAT * Math.PI + i * 2.1)); b.glow(x, PLEX[i], 34, NER[2], 0.2 + 0.6 * on, 4); b.blit(soma, x, PLEX[i], { to: [240, 255, 250], lit: 0.5 * on }); if (i < 4) { b.blit(small, x + 56, PLEX[i] + 7, { to: [240, 255, 250], lit: 0.4 * on }); b.blit(small, x + 40, 500, { to: [240, 255, 250], lit: 0.5 * on }); } });
    for (const [x, y, s] of EC) { b.glow(x, y, 20 + 8 * beat, SER[2], 0.25 + 0.6 * sero, 4); b.blit(ecs, x, y, { flip: s < 0, to: SER[4], lit: sero * 0.4 * beat }); if (sero > 0) for (let i = 0; i < 9; i++) { const n = Math.floor(t * 0.9 + i / 9), k = (t * 0.9 + i / 9) % 1; if (noise(n * 3 + i, x) > sero * 1.1) continue; const X = x - s * (8 + 26 * k) + 5 * Math.sin(i * 3 + t * 5), Y = y + 4 + 34 * k * k + 9 * (noise(i, n) - 0.5); b.glow(X, Y, 9, SER[2], 0.45 * (1 - k), 3); b.blit(ser, X, Y, { a: Math.min(1, (1 - k) * 3) }); } }
    // the squeeze travels along the wall and lifts everything above it
    for (let x = 0; x < W; x++) { const w = 0.5 + 0.5 * Math.sin(x * 0.0145 * 1.4 - t * TAU / (4 * BEAT) * speed), lift = squeeze * 62 * w ** 3; for (let y = 0; y < H; y++) { const pr = smooth(706, 560, y) * smooth(-40, 260, y), Y = clamp(Math.round(y + lift * pr), 0, H - 1), X = clamp(Math.round(x + squeeze * 14 * Math.cos(x * 0.0203 - t * TAU / (4 * BEAT) * speed) * smooth(480, 220, y)), 0, W - 1), i = (Y * W + X) * 3, o = (y * W + x) * 3; out.d[o] = b.d[i]; out.d[o + 1] = b.d[i + 1]; out.d[o + 2] = b.d[i + 2]; } }
    return out;
  }
  return { draw, EC, NX, PLEX };
}
