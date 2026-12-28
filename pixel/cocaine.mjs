// Cocaine episode, first 27 seconds: bathroom, nose lining, synapse, bathroom again. Cut to 128 BPM bars.
import { clamp, lerp, smooth, rng } from './lib.mjs';
import { P } from './palette.mjs';
import { makeNose } from './nose.mjs';
import { makeSynapse } from './synapse.mjs';
import { makeClub } from './club.mjs';
import { FPS, cam, toScreen, project, wipe, stamp, event, tag, brackets, run } from './stage.mjs';

const BAR = 240 / 128, DUR = 14 * BAR + 0.4, W = 0.33;
const NOSE = 2 * BAR, POWDER = 4 * BAR, SYN = 7 * BAR, DROP = 10 * BAR, BACK = 12 * BAR, COKE = DROP - 0.8, CLAMP = POWDER + 7 * BAR / 4;
let club, nose, syn;

const LEAN = { x: 252, y: 430, rot: -0.62 };
function pose(t) {
  const k = smooth(-0.25, 0.55, t), inhale = Math.sin(clamp((t - 0.6) / 1.3) * Math.PI) * 5, up = smooth(1.95, 2.5, t);
  return { x: lerp(270, LEAN.x, k) + up * 8, y: lerp(345, LEAN.y, k) - inhale - up * 34, rot: lerp(-0.25, LEAN.rot, k) + up * 0.2 };
}
const R = rng(5), DUST = Array.from({ length: 420 }, () => ({ s: 0.55 + Math.pow(R(), 0.9) * 1.25, d: 0.22 + R() * 0.24, x: 104 + R() * 52, y: R() * 10, a: R() * 6.3, w: 3 + R() * 9, r: R() * 2 }));
const CAM0 = [[0, 206, 400, 1.12], [1.9, 196, 430, 1.28], [2.45, 190, 432, 1.36], [NOSE, 0, 0, 7]];
const CAM1 = [[NOSE - W, 220, 372, 1], [POWDER - 0.5, 220, 376, 1.03], [POWDER, 220, 330, 1.05], [POWDER + 1.7, 220, 352, 1.12], [CLAMP, 220, 430, 1.18], [POWDER + 4.75, 220, 482, 1.42], [SYN, 252, 516, 5]];
const CAM2 = [[SYN - W, 220, 376, 1], [SYN + 2.4, 220, 380, 1.02], [SYN + 3.0, 220, 396, 1.2], [COKE - 0.3, 220, 402, 1.36], [DROP - 0.1, 220, 404, 1.56], [DROP + 0.28, 220, 400, 1.12], [BACK, 220, 384, 1.0]];
const CAM3 = [[BACK - W, 214, 330, 1.02], [DUR, 206, 318, 1.2]];

let synT = SYN - 0.8;
const synEv = (t) => ({ rate: t > DROP - 0.02 ? 760 : t > COKE - 0.1 ? 0.001 : 24, coke: t - COKE < -0.6 ? -1 : t - COKE });

function clubShot(t, opt) {
  club ??= makeClub();
  const beat = Math.exp(-((((t % (BAR / 4)) + BAR / 4) % (BAR / 4)) * 7));
  if (t < NOSE + 0.1) {
    const p = pose(t), n = club.point(p, -101, 29), c = cam(CAM0.map((k, i) => (i === 3 ? [k[0], n[0], n[1], k[3]] : k)), t), dust = [];
    for (const g of DUST) { const k = (t - g.s) / g.d; if (k < 0 || k > 1) continue; const e = k * k, y0 = club.COUNTER + 20 + g.y; dust.push({ x: lerp(g.x, n[0], e) + Math.sin(k * 9 + g.a) * g.w * (1 - k) * 0.6, y: lerp(y0, n[1] + 3, k * (0.4 + 0.6 * k)), r: g.r }); }
    project(club.draw(t, p, { lines: 1 - smooth(0.55, 1.8, t), dust, beat: beat * 0.5, flick: Math.abs(t - 0.21) < 0.035 ? 0.35 : 1 }), c, t, { ...opt, sway: 0 });
    if (t > 2.05) brackets(...toScreen(c, ...n), lerp(70, 26, smooth(2.05, 2.3, t)) * (1 + smooth(2.6, NOSE, t) * 5));
  } else {
    const u = t - BACK, k = smooth(-0.3, 0.7, u), bob = Math.sin(((t / (BAR / 4)) % 1) * Math.PI) * 3;
    project(club.draw(t, { x: lerp(262, 268, k), y: lerp(352, 316, k) + bob, rot: lerp(-0.3, 0.1, k) + 0.012 * bob, high: true }, { vivid: smooth(0, 0.9, u), beat }), cam(CAM3, t), t, { ...opt, sway: 0 });
  }
}
function noseShot(t, opt) {
  nose ??= makeNose();
  const u = t - POWDER, c = cam(CAM1, t), A = (x, y) => toScreen(c, x, y), G = nose.goblets;
  project(nose.draw(u, { squeeze: smooth(CLAMP, CLAMP + 1, t), numb: smooth(2.1, 2.9, u), sniff: u < 0 ? 0.12 : 1 - smooth(1.4, 2.6, u) * 0.75 }), c, t, opt);
  if (opt.x1 !== undefined) return;
  const a = NOSE, z = POWDER - 0.12, gob = G.reduce((p, q) => (Math.abs(q - 256) < Math.abs(p - 256) ? q : p));
  tag(t, a + 0.1, z, 'MUCUS', A(118, nose.mt(118) - 20), 'l', 122);
  tag(t, a + 0.3, z, 'CILIA', A(262, nose.mt(262) - 9), 'r', 122);
  tag(t, a + 0.5, z, 'EPITHELIUM', A(148, nose.mt(148) + 62), 'l', 268);
  tag(t, a + 0.7, z, 'GOBLET CELL', A(gob, nose.mt(gob) + 34), 'r', 262);
  tag(t, a + 0.9, z, 'NERVE', A(196, 466), 'l', 392);
  tag(t, a + 1.1, z, 'CAPILLARY', A(281, 424), 'r', 336);
  tag(t, a + 1.3, z, 'BLOOD VESSEL', A(236, 523), 'r', 510);
  tag(t, a + 1.5, z, 'CARTILAGE', A(150, 676), 'l', 566);
  if (t < POWDER) stamp(t, NOSE, 'NORMAL', 'pause'); else if (t < CLAMP) stamp(t, POWDER, 'SLOW', 'slow'); else stamp(t, CLAMP, '3 MINUTES', 'fast');
  event(u, 0.62, 1.95, 'COCAINE', ...A(206, nose.mt(206) - 18), 40, 150, P.ice);
  event(u, 2.15, 3.2, 'NERVE NUMBED', ...A(190, 440), 160, 100, P.amber);
  event(u, 3.45, 4.85, 'VESSELS CLAMP', ...A(250, 512), 90, 128, P.red);
  tag(u, 3.7, 4.8, 'CARTILAGE', A(150, 672), 'l', 540);
  if (u > 4.78) brackets(...A(252, 513), lerp(110, 52, smooth(4.78, 5.0, u)) + (u - 4.9) * 60);
}
function synShot(t, opt) {
  syn ??= makeSynapse();
  while (synT < t) { syn.step(synT, 1 / FPS, synEv(synT)); synT += 1 / FPS; }
  const c = cam(CAM2, t), A = (x, y) => toScreen(c, x, y);
  project(syn.draw(t, synEv(t)), c, t, opt);
  if (opt.x1 !== undefined) return;
  const a = SYN, z = SYN + 2.5;
  tag(t, a + 0.1, z, 'AXON TERMINAL', A(82, 205), 'l', 100);
  tag(t, a + 0.25, z, 'VESICLE', A(syn.ves.x, syn.ves.y), 'r', 118);
  tag(t, a + 0.4, z, 'MITOCHONDRION', A(98, 250), 'l', 236);
  tag(t, a + 0.55, z, 'SYNAPTIC CLEFT', A(352, 414), 'r', 312);
  tag(t, a + 0.7, z, 'DOPAMINE RECEPTOR', A(260, 455), 'r', 434);
  tag(t, a + 0.85, z, 'DENDRITIC SPINE', A(170, 560), 'l', 540);
  if (t < COKE) stamp(t, SYN, 'NORMAL', 'pause'); else stamp(t, COKE, '20 MINUTES', 'fast');
  event(t, SYN + 2.6, SYN + 3.45, 'DOPAMINE', ...A(syn.SITE[1] + 2, 398), 196, 112, P.amber);
  event(t, SYN + 3.5, COKE + 0.1, 'TRANSPORTER', ...A(syn.DATS[1], 366), 128, 112, P.dat[3]);
  event(t, COKE + 0.42, DROP + 0.75, 'TRANSPORTER BLOCKED', ...A(syn.DATS[2], 383), 70, 112, P.ice);
  event(t, DROP + 1.0, BACK - W, 'DOPAMINE FLOOD', ...A(240, 416), 146, 112, P.amber);
}

function frame(t) {
  const shots = [[0, clubShot], [NOSE, noseShot], [SYN, synShot], [BACK, clubShot]]; let i = 0;
  while (i < 3 && t >= shots[i + 1][0]) i++;
  if (i < 3 && t > shots[i + 1][0] - W) { // the wipe finishes exactly on the bar
    if (i === 2) synShot(t, {}); else shots[i][1](t, {});
    wipe(smooth(shots[i + 1][0] - W, shots[i + 1][0], t), (o) => (i === 2 ? clubBack(t, o) : shots[i + 1][1](t, o)));
  } else if (i === 3) { clubBack(t, {}); stamp(t, COKE, '20 MINUTES', 'fast'); } else shots[i][1](t, {});
}
const clubBack = (t, o) => clubShot(t, o);
await run(frame, DUR, process.argv.slice(2));
