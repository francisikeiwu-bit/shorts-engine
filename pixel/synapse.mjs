// A dopamine synapse in cross-section: axon terminal, gap, transporters, receptors and the receiving spine.
import { BEAT, Buf, sprite, ball, oval, amoeba, curve, rng, noise, fbm, tone, clamp, lerp, smooth, bayer, TAU } from './lib.mjs';
import { P } from './palette.mjs';
import { MOL } from './nose.mjs';

export const W = 440, H = 740;
const CX = 220, BOT = 372, TOP = 462; // underside of the terminal, top of the spine
export const PUMPS = [98, 178, 262, 342], SITES = [138, 220, 302], RECS = [62, 101, 140, 180, 220, 260, 300, 339, 378];

// Terminal outline as half-width per row: a neck that swells into a bulb with a flat underside.
const half = (y) => {
  const neck = 50 + 3 * Math.sin(y * 0.05), k = smooth(96, 235, y);
  let w = lerp(neck, 184, k); if (y > 300) { const q = (y - 300) / (BOT - 300); w = 184 - 34 * (1 - Math.sqrt(Math.max(0, 1 - q * q))) * 1.6; }
  return w;
};
const inAxon = (x, y) => y < BOT && Math.abs(x - CX) < half(y);
const spineTop = (x) => { const u = Math.abs(x - CX) / 205; return TOP + 74 * Math.pow(u, 6) + 2 * Math.sin(x * 0.04); };
const spineHalf = (y) => (y < 600 ? 205 : lerp(205, 120, smooth(600, 760, y)));
const inSpine = (x, y) => y > spineTop(x) && Math.abs(x - CX) < spineHalf(y);
const SPINE = Uint8Array.from({ length: W * H }, (_, i) => (inSpine(i % W, Math.floor(i / W)) ? 1 : 0));

function bilayer(b, pts, rp) { // two rows of lipid heads with tails between them
  let acc = 99;
  for (let i = 1; i < pts.length - 1; i++) {
    const [x, y] = pts[i], dx = pts[i + 1][0] - pts[i - 1][0], dy = pts[i + 1][1] - pts[i - 1][1], l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l;
    acc += Math.hypot(x - pts[i - 1][0], y - pts[i - 1][1]);
    for (let k = -6; k <= 6; k++) b.set(Math.round(x + nx * k), Math.round(y + ny * k), rp[Math.abs(k) > 5 ? 0 : 1]);
    if (acc >= 5) { acc = 0; b.heads.push([x, y, nx, ny]); }
  }
  for (const [x, y, nx, ny] of b.heads) {
    for (let k = -3; k <= 3; k++) b.set(Math.round(x + nx * k), Math.round(y + ny * k), rp[2]);
    for (const s of [-5, 5]) { const hx = Math.round(x + nx * s), hy = Math.round(y + ny * s); b.rect(hx - 1, hy - 1, 3, 3, rp[2]); b.set(hx - 1, hy - 1, rp[3]); b.set(hx, hy - 1, rp[3]); b.set(hx - 1, hy, rp[3]); b.set(hx + 1, hy + 1, rp[1]); }
  }
  b.heads.length = 0;
}

function mitochondrion(L, r, rot, seed) {
  const c = Math.cos(rot), s = Math.sin(rot), S = Math.ceil(2 * (L + r)) + 3;
  return sprite(S, S, (x, y) => {
    const u = x * c + y * s, v = -x * s + y * c, d = Math.hypot(Math.max(0, Math.abs(u) - L), v) / r; return d < 1 ? Math.sqrt(1 - d * d) : 0;
  }, P.mito, {
    base: 0.5, gain: 1.7, cf: (x, y, v) => {
      const u = x * c + y * s, w = -x * s + y * c, d = Math.hypot(Math.max(0, Math.abs(u) - L), w) / r;
      if (d > 0.84) return tone(P.mito, v + 0.12, x + 99 | 0, y + 99 | 0); if (d > 0.74) return P.mito[0];
      const f = u + 2.2 * Math.sin(w * 0.35 + seed), cell = ((f / 11) % 1 + 1) % 1, side = Math.floor(f / 11) & 1 ? w > -r * 0.42 : w < r * 0.42; // cristae folding in from alternate sides
      if (side && cell > 0.28 && cell < 0.76) return cell < 0.36 || cell > 0.68 ? P.mito[4] : P.mito[2];
      return P.mito[1];
    },
  });
}

const makeMol = (rp) => [0, 1, 2].map((i) => sprite(10, 10, (x, y) => { const q = 1 - (x * x + y * y) / 17; return q > 0 ? Math.sqrt(q) : 0; }, rp, { base: 0.5 + i * 0.05, gain: 0.6, outline: rp[1] }));
const makeVes = (rp) => [0, 1, 2, 3].map((i) => { const R = rng(i + 60), dots = Array.from({ length: 7 }, (_, j) => { const a = (j / 6) * TAU + i, r = j === 6 ? 0 : 5.2; return [Math.cos(a) * r + R() - 0.5, Math.sin(a) * r + R() - 0.5]; });
  return sprite(27, 27, ball(12.6), P.vesicle, { base: 0.5, gain: 1.5, cf: (x, y, v) => { const d = Math.hypot(x, y); if (d > 9.6) return tone(P.vesicle, v + 0.2, x + 50 | 0, y + 50 | 0); for (const [p, q] of dots) { const e = Math.hypot(x - p, y - q); if (e < 2.5) return rp[e < 1.2 ? 4 : x - p + y - q > 1 ? 2 : 3]; } return P.vesicle[d > 8.6 ? 0 : 1]; } }); });

/** Transporter: two thick lobes round a channel that opens to the gap or into the cell. */
const datSprite = (openDown) => sprite(33, 41, (x, y) => {
  const lobe = 1 - ((Math.abs(x) - 9.5) / 6.6) ** 2 - (y / 19) ** 4, gap = openDown ? lerp(1.5, 7.5, clamp((y + 4) / 20)) : lerp(7, 1.5, clamp((y + 18) / 22));
  return Math.abs(x) > gap && lobe > 0 ? Math.sqrt(lobe) * 1.1 : 0;
}, P.dat, { base: 0.48, gain: 0.8, cf: (x, y, v) => (Math.abs((Math.abs(x) * 0.6 + y + 40) % 7) < 1.1 ? tone(P.dat, v - 0.3, x + 50 | 0, y + 50 | 0) : null) });
const DAT = [datSprite(true), datSprite(false)];
/** Receptor: a bundle of helices with a cup on top. */
const REC = sprite(29, 39, (x, y) => {
  if (y > 9 && y < 18) return Math.abs(x + 3 * Math.sin(y * 0.7)) < 2.3 ? 0.5 : 0; // tail inside the cell
  if (y >= 10 || y < -17) return 0; if (y < -9 && Math.hypot(x, y + 18) < 6.4) return 0;
  const f = ((x + 12.5) % 5) - 2.5, w = Math.abs(x) < 12.4 ? 1 : 0; return w * Math.sqrt(Math.max(0.05, 1 - (f / 2.7) ** 2)) * (y < -9 ? 0.9 : 1);
}, P.receptor, { base: 0.52, gain: 0.5 });

function backdrop(b) { // packed neighbouring fibres and glia, dark and out of focus
  const R = rng(4), seeds = Array.from({ length: 190 }, () => [R() * (W + 60) - 30, R() * (H + 60) - 30, R()]);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const wx = x + 9 * noise(x * 0.04, y * 0.04), wy = y + 9 * noise(x * 0.04 + 9, y * 0.04); let a = 1e9, c = 1e9, id = 0;
    for (const s of seeds) { const d = (wx - s[0]) ** 2 + (wy - s[1]) ** 2; if (d < a) { c = a; a = d; id = s[2]; } else if (d < c) c = d; }
    const e = Math.sqrt(c) - Math.sqrt(a);
    b.set(x, y, tone([[8, 9, 24], [13, 15, 38], [20, 23, 54], [31, 33, 72], [45, 44, 90]], e < 3.5 ? 0.02 : 0.24 + id * 0.3 + smooth(4, 12, e) * 0.14 - Math.sqrt(a) * 0.007 + (noise(x * 0.12, y * 0.12) - 0.5) * 0.14, x, y, 1));
  }
}

/** mol, hue: colours of the transmitter; pumps: false for a synapse that is cleared by the cells around it instead of by its own transporters. */
export function makeSynapse({ mol = P.dopamine, hue = null, pumps = true } = {}) {
  const DOPA = makeMol(mol), VES = makeVes(mol), DATS = pumps ? PUMPS : [], HUE = (c) => hue || c;
  const still = new Buf(W, H), b = new Buf(W, H); still.heads = [];
  backdrop(still);
  const R = rng(31);
  // terminal interior
  for (let y = 0; y < BOT; y++) for (let x = 0; x < W; x++) if (inAxon(x, y)) {
    const u = (x - CX) / half(y);
    still.set(x, y, tone(P.axon, 0.44 - 0.2 * u * Math.abs(u) - smooth(0.82, 1, Math.abs(u)) * 0.14 + (fbm(x * 0.035, y * 0.035) - 0.5) * 0.5, x, y));
  }
  // fine cytoplasm filaments
  for (let i = 0; i < 230; i++) { const x0 = R() * W, y0 = R() * BOT, a = R() * TAU, n = 8 + R() * 22; for (let j = 0; j < n; j++) { const x = x0 + Math.cos(a) * j + Math.sin(j * 0.4), y = y0 + Math.sin(a) * j; if (inAxon(x, y + 8) && inAxon(x - 8, y) && inAxon(x + 8, y)) still.mix(x, y, P.axon[4], 0.42); } }
  // microtubules running down the neck
  for (const o of [-27, -9, 11, 28]) for (let y = 0; y < 205 - Math.abs(o); y++) { const x = Math.round(CX + o * (1 + smooth(90, 230, y) * 1.4) + 2 * Math.sin(y * 0.03 + o)); const v = (y >> 2) & 1; still.set(x - 2, y, P.axonLipid[0]); still.set(x - 1, y, P.axonLipid[v ? 2 : 1]); still.set(x, y, P.axonLipid[v ? 3 : 2]); still.set(x + 1, y, P.axonLipid[v ? 1 : 2]); still.set(x + 2, y, P.axonLipid[0]); }
  still.blit(mitochondrion(34, 21, 0.35, 1), 104, 246); still.blit(mitochondrion(27, 19, -0.5, 4), 338, 232);
  // spine interior
  for (let y = 440; y < H; y++) for (let x = 0; x < W; x++) if (inSpine(x, y)) {
    const u = (x - CX) / spineHalf(y), d = y - spineTop(x);
    still.set(x, y, tone(P.spine, 0.44 - 0.16 * u + smooth(60, 0, d) * 0.12 + (fbm(x * 0.03 + 40, y * 0.04) - 0.5) * 0.52, x, y));
  }
  // actin mesh
  for (let i = 0; i < 210; i++) { const x0 = 20 + R() * 400, y0 = 500 + R() * 240, a = (R() - 0.5) * 2.4 + Math.PI / 2, n = 16 + R() * 40, k = 3 + Math.floor(R() * 2); for (let j = 0; j < n; j++) { const x = x0 + Math.cos(a) * j, y = y0 + Math.sin(a) * j; if (inSpine(x, y - 14)) { still.set(x, y, P.spine[(j >> 1) & 1 ? k : k - 1]); still.mix(x + 1, y + 1, P.spine[0], 0.5); } } }
  // folded membrane store
  for (let q = 0; q < 5; q++) { const c = curve((t) => [282 + t * 96, 606 + q * 13 + 4 * Math.sin(t * 7 + q)], 120, 5, W, H); for (const [x, y, s, d] of c.cells) if (Math.abs(d) < 4.4) still.set(x, y, Math.abs(d) > 3.4 ? P.spine[0] : Math.abs(d) > 1.6 ? P.spineLipid[2] : P.spineLipid[1]); }
  still.blit(mitochondrion(30, 20, 1.1, 7), 98, 640);
  for (const [x, y, r] of [[196, 566, 15], [232, 640, 19], [148, 575, 10], [262, 574, 9], [206, 704, 13], [318, 566, 11]]) still.blit(sprite(2 * r + 3, 2 * r + 3, amoeba(r, x, 0.14, 4), P.spineLipid, { base: 0.55, gain: 1.6, cf: (a, d) => { const q = Math.hypot(a, d) / r; return q > 0.8 ? null : q > 0.7 ? P.spine[0] : noise(a * 0.5 + 40, d * 0.5 + 40) > 0.62 ? P.gland[3] : P.gland[1]; } }), x, y);
  for (let i = 0; i < 90; i++) { const x = 40 + R() * 360, y = 520 + R() * 210; if (inSpine(x, y)) still.blit(sprite(9, 9, amoeba(4, i, 0.3), P.gland), x, y); }
  // dense protein layer under the receptors
  for (let x = 40; x < 400; x++) { const y0 = spineTop(x) + 8, h = 15 + 5 * noise(x * 0.2, 1); for (let j = 0; j < h; j++) if (noise(x * 0.35, j * 0.4 + 60) > 0.2 + j / h * 0.42) still.set(x, y0 + j, P.receptor[noise(x * 0.5, j * 0.5) > 0.55 ? 1 : 0]); }

  const outline = [];
  for (let y = -10; y < 300; y += 0.7) outline.push([CX - half(y), y]);
  const side = []; for (let y = 300; y < BOT - 0.5; y += 0.35) side.push([CX - half(y), y]);
  const left = outline.concat(side), wBot = half(BOT - 0.5), bottom = [];
  for (let x = CX - wBot; x <= CX + wBot; x += 1) bottom.push([x, BOT - 0.5]);
  const all = left.concat(bottom, left.slice().reverse().map(([x, y]) => [2 * CX - x, y]));
  bilayer(still, all, P.axonLipid);
  const sp = []; for (let y = H + 8; y > spineTop(CX - 204); y -= 0.8) sp.push([CX - spineHalf(y), y]);
  for (let x = CX - 204; x <= CX + 204; x += 0.6) sp.push([x, spineTop(x)]);
  for (let y = spineTop(CX + 204); y < H + 8; y += 0.8) sp.push([CX + spineHalf(y), y]);
  bilayer(still, sp, P.spineLipid);
  for (let i = 0; i < 60; i++) { const x = 60 + R() * 320; for (let y = BOT + 8; y < spineTop(x) - 8; y++) if (y % 3) still.mix(x + 2 * Math.sin(y * 0.2 + i), y, [70, 74, 140], 0.4); }

  const ves = [];
  for (let k = 0; ves.length < 58 && k < 4000; k++) {
    const x = 50 + R() * 340, y = 150 + R() * 195;
    if (!inAxon(x - 20, y) || !inAxon(x + 20, y) || y > 346 || Math.hypot((x - 104) / 62, (y - 246) / 40) < 1 || Math.hypot((x - 338) / 55, (y - 232) / 42) < 1) continue;
    if (ves.every((v) => Math.hypot(v.x - x, v.y - y) > 21)) ves.push({ x, y, ph: R() * TAU, k: ves.length % 4 });
  }
  const dopa = [], S = rng(99), recLit = RECS.map(() => 0), datBusy = DATS.map(() => 0), msgs = [], coke = [];
  for (let i = 0; i < 26; i++) coke.push({ x0: -20 - S() * 160, y0: 398 + S() * 44, d: i < 4 ? i : -1, v: 230 + S() * 120, ph: S() * TAU });
  let glow = 0;

  /** Receptors the cell has pulled in after repeated flooding: ev.lost = how many of the nine. */
  const order = (i) => [4, 1, 7, 2, 6, 0, 8, 3, 5].indexOf(i), risen = (i, ev) => smooth(0, 1, (ev.rise || 0) * 2.2 - order(i) * 0.3), lost = (i, ev) => order(i) < (ev.lost || 0) && risen(i, ev) < 0.98; // ev.rise 0..1 brings them up again
  const plugged = (i, ev) => (ev.plug || 0) * 10 > order(i) + 1; // ev.plug 0..1: another molecule (ev.plugMol, a sprite) sits in the receptors, one after the other
  const reset = () => { dopa.length = 0; msgs.length = 0; owed = 0; glow = 0; recLit.fill(0); datBusy.fill(0); };

  /** Advance the chemistry by dt. ev: { rate: molecules per second, coke: seconds since cocaine arrived (or -1) }. */
  function step(t, dt, ev) {
    const blocked = (i) => ev.coke > 0.42 + i * 0.09 && !(ev.leave > 0.25 + i * 0.12), kick = ev.rate > 200 && Math.floor(t / BEAT) !== Math.floor((t - dt) / BEAT);
    ev.acc = 0;
    fuse.t = t; fuse.rate = ev.rate;
    owed += ev.rate * dt * 3.41 * Math.exp(-7 * ((t % BEAT) / BEAT)); // released in bursts, on the beat
    while (owed >= 1 && dopa.length < 2600) { owed--; const s = SITES[Math.floor(S() * 3)]; dopa.push({ x: s + S() * 12 - 6, y: BOT + 8, vx: S() * 90 - 45, vy: 40 + S() * 90, k: Math.floor(S() * 3), rec: -1, up: -1, age: 0 }); }
    const grid = new Map(), key = (x, y) => Math.floor(x / 8) * 1000 + Math.floor(y / 8);
    for (const p of dopa) { const k = key(p.x, p.y); if (!grid.has(k)) grid.set(k, []); grid.get(k).push(p); }
    const taken = RECS.map(() => null); for (const p of dopa) if (p.rec >= 0) taken[p.rec] = p;
    for (const p of dopa) {
      p.age += dt; if (ev.leave > 0.4 && p.rec < 0 && p.up < 0 && S() < dt * 1.1) p.up = Math.floor(S() * 4); if (!pumps && p.rec < 0 && p.age > 0.9 && S() < dt * 2.4) { p.dead = true; continue; } // the pumps catch up
      if (kick) { p.vy += 110; p.vx += (p.x - CX) * 0.9; }
      if (p.up >= 0) { p.y -= 62 * dt; p.x = lerp(p.x, DATS[p.up], 0.3); if (p.y < BOT - 30) p.dead = true; continue; }
      if (p.rec >= 0 && plugged(p.rec, ev)) { taken[p.rec] = null; p.rec = -1; p.vy = -170; p.vx = S() * 160 - 80; p.age = 0.3; }
      if (p.rec >= 0) { const rx = RECS[p.rec]; p.x = lerp(p.x, rx, 0.35); p.y = lerp(p.y, spineTop(rx) - 19, 0.35); if (S() < dt * (ev.rate > 200 ? 0.7 : 1.5)) { taken[p.rec] = null; p.rec = -1; p.vy = -70; p.age = 0.2; } continue; }
      const jig = 1500 * dt * Math.sqrt(1 / 30 / dt); p.vx += (S() - 0.5) * jig; p.vy += (S() - 0.5) * jig;
      p.vx *= 1 - 2.2 * dt; p.vy *= 1 - 2.2 * dt;
      for (let gx = -1; gx <= 1; gx++) for (let gy = -1; gy <= 1; gy++) for (const q of grid.get(key(p.x + gx * 8, p.y + gy * 8)) || []) {
        if (q === p) continue; const dx = p.x - q.x, dy = p.y - q.y, d = Math.hypot(dx, dy); if (d < 7.6) { const f = (7.6 - d) * 0.28, ux = d > 0.01 ? dx / d : S() - 0.5, uy = d > 0.01 ? dy / d : S() - 0.5; p.x += ux * f; p.y += uy * f; p.vx += ux * f * 5; p.vy += uy * f * 5; }
      }
      if (p.age > 0.25) for (let i = 0; i < RECS.length; i++) if (!taken[i] && !lost(i, ev) && !plugged(i, ev) && Math.hypot(p.x - RECS[i], p.y - spineTop(RECS[i]) + 19) < 13) { p.rec = i; taken[i] = p; recLit[i] = 1; msgs.push({ x: RECS[i], y: spineTop(RECS[i]) + 14, v: 60 + S() * 60, ph: S() * TAU, t: 0 }); break; }
      if (p.rec < 0 && p.age > 0.85) for (let i = 0; i < DATS.length; i++) { if (blocked(i)) continue; const dx = DATS[i] - p.x, dy = BOT + 12 - p.y, d = Math.hypot(dx, dy); if (d < 110) { p.vx += (dx / d) * 900 * dt; p.vy += (dy / d) * 900 * dt; } if (d < 11 && datBusy[i] <= 0) { p.up = i; datBusy[i] = 0.2; break; } }
      p.x += p.vx * dt; p.y += p.vy * dt;
      if (p.x < 5) { p.x = 5; p.vx *= -0.4; p.vy -= 30 * dt * 30; } else if (p.x > W - 5) { p.x = W - 5; p.vx *= -0.4; p.vy -= 30 * dt * 30; }
      // stay in the space between the cells
      for (let g = 0; g < 14 && inAxon(p.x + (p.x < CX ? 9 : -9), p.y - 9); g++) { if (p.y > 330) { p.y += 1.2; p.vy = Math.abs(p.vy) * 0.4; } else { p.x += p.x < CX ? -1.5 : 1.5; p.vx *= 0.4; } }
      for (let g = 0; g < 14 && p.y > spineTop(p.x) - 10 && Math.abs(p.x - CX) < 212; g++) { p.y -= 1.2; p.vy = -Math.abs(p.vy) * 0.4; }
    }
    for (let i = dopa.length - 1; i >= 0; i--) if (dopa[i].dead || dopa[i].x < -30 || dopa[i].x > W + 30 || dopa[i].y > H + 20) dopa.splice(i, 1);
    recLit.forEach((v, i) => { recLit[i] = taken[i] ? Math.min(1, v + dt * 6) : Math.max(0, v - dt * 2.2); });
    datBusy.forEach((v, i) => { datBusy[i] = Math.max(0, v - dt); });
    if (ev.rate > 200) for (let i = 0; i < 9; i++) if (recLit[i] > 0.5 && S() < dt * 9) msgs.push({ x: RECS[i], y: spineTop(RECS[i]) + 14, v: 90 + S() * 90, ph: S() * TAU, t: 0 });
    for (let i = msgs.length - 1; i >= 0; i--) { const m = msgs[i]; m.t += dt; m.y += m.v * dt; m.x += Math.sin(m.t * 6 + m.ph) * 40 * dt; if (m.y > H) msgs.splice(i, 1); }
    glow = lerp(glow, clamp(dopa.length / 620), dt * 3);
  }
  let owed = 0; const fuse = { t: 0, rate: 0 };

  function draw(t, ev) {
    b.copy(still);
    const hot = glow, bt = Math.exp(-7 * ((t % BEAT) / BEAT)) * (ev.throb ?? 1);
    // the gap and the receiving cell warm up as dopamine builds
    if (hot > 0.02) for (let y = 300; y < H; y++) for (let x = 0; x < W; x++) {
      if (y < BOT && inAxon(x, y)) continue;
      const i = (y * W + x) * 3, a = SPINE[y * W + x] ? hot * smooth(H + 40, TOP, y) * (0.26 + 0.42 * Math.exp(-((((y - TOP) / 230 - (t % BEAT) / BEAT) / 0.16) ** 2)) + 0.12 * bt) : hot * 0.42 * clamp(1 - Math.hypot(Math.max(0, Math.abs(x - CX) - 170) / 75, (y - 417) / 130));
      const k = Math.ceil(a * 10 - bayer(x, y)) / 10; if (k <= 0) continue;
      if (hue) { for (let q = 0; q < 3; q++) b.d[i + q] += (hue[q] * 0.8 - b.d[i + q]) * k * 0.6; continue; }
      b.d[i] += (255 - b.d[i]) * k; b.d[i + 1] += (140 - b.d[i + 1]) * k * 0.8; b.d[i + 2] += (40 - b.d[i + 2]) * k * 0.35;
    }
    const busy = clamp(fuse.rate / 260);
    for (const v of ves) b.blit(VES[v.k], v.x + 3.4 * Math.sin(t * 2.6 + v.ph) + (v.x - CX) * 0.03 * bt, v.y + 3 * Math.cos(t * 2.2 + v.ph) + 7 * bt);
    // vesicles riding down the tracks
    for (let i = 0; i < 4; i++) { const y = ((t * 46 + i * 61) % 215) - 14, o = [-27, -9, 11, 28][i], x = CX + o * (1 + smooth(90, 230, y) * 1.4) + 8; b.blit(VES[i], x, y); }
    // vesicles docking, opening and flattening into the membrane
    if (fuse.rate > 0) SITES.forEach((s, i) => {
      const per = busy > 0.5 ? BEAT : 2 * BEAT, k = ((t / per + 0.52 + i * 0.05) % 1), open = smooth(0.4, 0.8, k), y = lerp(BOT - 34, BOT - 9, smooth(0, 0.42, k)), r = 12.6;
      if (k < 0.42) { b.blit(VES[i], s, y); return; }
      const rx = lerp(r, 17, open), ry = lerp(r, 5, open);
      for (let yy = -16; yy <= 14; yy++) for (let xx = -19; xx <= 19; xx++) {
        const q = Math.hypot(xx / rx, yy / ry), Y = Math.round(BOT - 5 + yy); if (Y > BOT + 6) continue;
        if (q < 1) { const rim = q > 1 - 3.2 / Math.min(rx, ry) && yy < 3; b.set(s + xx, Y, rim ? P.vesicle[q > 0.92 ? 1 : 3] : [38, 30, 78]); }
      }
      for (let j = 0; j < 6; j++) { const a = j * 1.05 + i; if (open < 0.85) b.blit(DOPA[j % 3], s + Math.cos(a) * 5 * (1 - open * 0.3), BOT - 6 + Math.sin(a) * 4 * (1 - open) + open * 9); }
    });
    // transporters
    DATS.forEach((x, i) => { if (i >= (ev.have ?? 9)) return; // ev.have: how many pumps are left
      const block = ev.coke > 0.42 + i * 0.09 && !(ev.leave > 0.25 + i * 0.12), since = ev.coke - 0.42 - i * 0.09, hit = block ? Math.max(0, 1 - since * 3) : 0;
      b.rect(x - 15, BOT - 8, 31, 15, P.axonLipid[0]);
      b.blit(DAT[datBusy[i] > 0.1 && !block ? 1 : 0], x, BOT - 1 + 3 * bt, { to: block ? (hit > 0 ? [255, 255, 255] : [58, 62, 92]) : null, lit: block ? (hit > 0 ? hit : 0.55) : 0 });
    });
    RECS.forEach((x, i) => { const y = spineTop(x); if (lost(i, ev)) { const k = risen(i, ev); if (k > 0) b.glow(x, y + 62 * (1 - k), 22, [255, 120, 200], 0.5, 3); b.blit(REC, x, y + 62 * (1 - k) + 3 * Math.sin(t * 2 + i) * (1 - k), { a: lerp(0.5, 1, k), to: [40, 14, 50], lit: 0.6 * (1 - k) }); return; } b.rect(x - 11, Math.round(y) - 7, 23, 14, P.spineLipid[0]); b.blit(REC, x, y - 1 + 4 * bt * recLit[i], { to: hue ? mol[4] : [255, 224, 150], lit: recLit[i] * (0.35 + 0.5 * bt) }); if (recLit[i] > 0.1) b.glow(x, y - 4, 25 + 13 * bt, HUE([255, 150, 50]), recLit[i] * (0.34 + 0.4 * bt), 4); });
    if (ev.plugMol) RECS.forEach((x, i) => { const k = clamp((ev.plug || 0) * 10 - order(i)), y = spineTop(x) - 19 + 4 * bt; if (k <= 0) return; const X = lerp(x + (order(i) & 1 ? 150 : -150), x, 1 - (1 - k) ** 2), Y = lerp(400 + 12 * Math.sin(t * 5 + i), y, k ** 3); b.glow(X, Y, 20 + 8 * bt, ev.plugHue || [255, 220, 150], 0.5, 3); b.blit(ev.plugMol, X, Y); });
    for (const m of msgs) { const a = clamp(1.6 - m.t); b.glow(m.x, m.y, 8, HUE([255, 130, 40]), 0.5 * a, 3); b.rect(Math.round(m.x) - 1, Math.round(m.y) - 1, 3, 3, mol[3], a); }
    for (const p of dopa) b.blit(DOPA[p.k], p.x, p.y);
    if (hot > 0.35) for (let i = 0; i < 26; i++) { const p = dopa[(i * 37 + Math.floor(t * 7)) % dopa.length]; if (p) { b.set(p.x - 1, p.y - 6, P.cream); b.line(p.x - 4, p.y - 2, p.x + 2, p.y - 2, P.cream); b.line(p.x - 1, p.y - 5, p.x - 1, p.y + 1, P.cream); } }
    // cocaine drifts in along the gap; four molecules lodge in the transporters
    if (ev.coke > -0.6) for (const c of coke) {
      const e = ev.coke + 0.6; let x, y;
      if (c.d >= 0) { const at = 1.0 + c.d * 0.09, k = clamp(e / at); x = lerp(-30 - c.d * 25, DATS[c.d], Math.sin(k * Math.PI / 2)); y = lerp(424, BOT + 9, Math.pow(k, 5)) + Math.sin(e * 9 + c.ph) * 7 * (1 - k); const q = clamp((ev.leave || 0) * 1.5 - 0.3 - c.d * 0.18); x += q * q * 420; y += Math.sin(q * 3) * 40; if (x > W + 20) continue; } else { x = c.x0 + c.v * e; y = c.y0 + Math.sin(e * 5 + c.ph) * 7; if (x > W + 10) continue; }
      b.glow(x, y, c.d >= 0 ? 17 : 11, ev.cokeHue || [70, 140, 190], 0.6, 3); b.blit(ev.cokeSpr || (c.d >= 0 ? BIG : MOL), x, y);
    }
    return b;
  }
  return { W, H, step, draw, reset, dopa, SITE: SITES, risen, ves: ves.reduce((p, q) => (Math.hypot(q.x - 300, q.y - 180) < Math.hypot(p.x - 300, p.y - 180) ? q : p)), DATS, RECS, BOT, spineTop, still };
}
const BIG = sprite(17, 17, (x, y) => { const q = 1 - (Math.abs(x) + Math.abs(y)) / 8.4; return q > 0 ? q * 1.4 : 0; }, P.cocaine, { base: 0.7, gain: 0.9, outline: P.cocaine[0] });
