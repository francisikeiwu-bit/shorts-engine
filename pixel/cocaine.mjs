// Cocaine, one use: bathroom, nose, whole body, brain, synapse, body-wide effects, back to the person. Cut to 128 BPM bars.
import { BEAT, clamp, lerp, smooth, rng, noise, TAU } from './lib.mjs';
import { P } from './palette.mjs';
import { makeNose } from './nose.mjs';
import { makeSynapse } from './synapse.mjs';
import { makeClub } from './club.mjs';
import { makeBody } from './body.mjs';
import { makeBrain, VTA, NAC, PFC, LC, at as inHead } from './brain.mjs';
import { makeHeart } from './heart.mjs';
import { makeEye } from './eye.mjs';
import { FPS, card, lean, rig, place, motes, cam, toScreen, project, wipe, stamp, event, tag, brackets, inset, run } from './stage.mjs';

const BAR = 240 / 128, DUR = 39 * BAR, W = 0.33;
const [NOSE, POWDER, BODY, BRAIN, SYN, DROP, LIT, SYS, HEART, EYE, BACK, FADE, CRASH] = [2, 4, 9, 11, 14, 17, 19, 22.5, 24.5, 29, 31, 35, 37].map((b) => b * BAR);
const COKE = DROP - 0.8, CLAMP = POWDER + 3 * BAR;
let club, nose, syn, body, brain, heart, eye;
const pulse = (t, every = BEAT) => Math.exp(-((((t % every) + every) % every) * 7));

const LEAN = { x: 252, y: 430, rot: -0.62 };
function pose(t) {
  const k = smooth(-0.25, 0.55, t), inhale = Math.sin(clamp((t - 0.6) / 1.3) * Math.PI) * 5, up = smooth(1.95, 2.5, t);
  return { x: lerp(270, LEAN.x, k) + up * 8, y: lerp(345, LEAN.y, k) - inhale - up * 34, rot: lerp(-0.25, LEAN.rot, k) + up * 0.2 };
}
const R = rng(5), DUST = Array.from({ length: 420 }, () => ({ s: 0.55 + Math.pow(R(), 0.9) * 1.25, d: 0.22 + R() * 0.24, x: 104 + R() * 52, y: R() * 10, a: R() * 6.3, w: 3 + R() * 9, r: R() * 2 }));
const CAM0 = [[0, 206, 400, 1.12], [1.9, 196, 430, 1.28], [2.45, 190, 432, 1.36], [NOSE, 0, 0, 7]];
const CAM1 = [[NOSE - W, 220, 372, 1], [POWDER - 0.5, 220, 376, 1.03], [POWDER, 220, 330, 1.05], [POWDER + 2.2, 220, 372, 1.14], [POWDER + 3.4, 224, 440, 1.26], [POWDER + 5, 204, 436, 1.2], [CLAMP + 1.3, 224, 492, 1.36], [CLAMP + 1.9, 220, 372, 1.12], [BODY - 0.6, 220, 390, 1.2], [BODY, 252, 516, 5]];
const CAM2 = [[SYN - W, 220, 376, 1], [SYN + 2.4, 220, 380, 1.02], [SYN + 3.0, 220, 396, 1.2], [COKE - 0.3, 220, 402, 1.36], [DROP - 0.1, 220, 404, 1.56], [DROP + 0.28, 220, 400, 1.12], [LIT, 220, 384, 1.0]];
const CAM3 = [[BACK - W, 206, 322, 1.0], [FADE, 206, 318, 1.12]];
const CAM4 = [[CRASH - W, 206, 322, 1.1], [CRASH + 1.2, 206, 340, 1.12], [DUR, 206, 400, 1.12]];
const CAMF = [[FADE - W, 220, 384, 1.0], [CRASH, 220, 400, 1.2]];
const CAMB = [[BODY - W, 220, 84, 5.5], [BODY + 1.7, 220, 352, 0.93], [BRAIN - 1.15, 220, 350, 0.95], [BRAIN, 220, 62, 6.5]];
const CAMH = [[BRAIN - W, 214, 330, 1.0], [BRAIN + 2.4, 214, 290, 1.08], [BRAIN + 3.4, 180, 235, 1.55], [SYN - 0.7, 176, 240, 1.65], [SYN, NAC[0], NAC[1], 7]];
const CAML = [[LIT - W, NAC[0], NAC[1], 3.2], [LIT + 1.0, 196, 250, 1.3], [LIT + 2.0, 200, 256, 1.3], [LIT + 2.8, 232, 270, 1.12], [LIT + 3.9, 232, 270, 1.14], [LIT + 4.6, 176, 226, 1.5], [SYS - 0.5, 176, 226, 1.62], [SYS, 214, 330, 1]];
const CAMS = [[SYS - W, 220, 90, 3.2], [SYS + 0.9, 220, 352, 0.93], [HEART - 0.75, 220, 350, 0.96], [HEART, 226, 190, 6.5]];
const CAMP = [[HEART - W, 226, 380, 1.14], [HEART + 2.2, 226, 390, 1.18], [HEART + 4, 226, 372, 1.24], [HEART + 5.4, 232, 430, 1.46], [EYE - 0.4, 276, 460, 1.62], [EYE, 276, 460, 1.7]];
const CAME = [[EYE - W, 220, 372, 1.0], [EYE + 0.6, 220, 372, 1.06], [BACK - 0.4, 219, 362, 1.7], [BACK, 219, 358, 2.2]];

let synT = SYN - 0.8, faded = false;
const synEv = (t) => t > FADE - 2.5 ? { rate: t < FADE + 0.2 ? 760 : lerp(200, 9, smooth(FADE + 0.2, FADE + 1.2, t)), coke: 4, leave: smooth(FADE + 0.2, FADE + 2, t), throb: 1 - smooth(FADE, CRASH, t) * 0.6 } : ({ rate: t > DROP - 0.02 ? 760 : t > COKE - 0.1 ? 0.001 : 24, coke: t - COKE < -0.6 ? -1 : t - COKE });
/** Run the synapse up to time t; the wearing-off scene starts from a flood of its own, so parts can render separately. */
function synAt(t) {
  if (t > FADE - W && !faded) { faded = true; syn.reset(); synT = FADE - 2.4; }
  while (synT < t) { syn.step(synT, 1 / FPS, synEv(synT)); synT += 1 / FPS; }
}
/** The heart's squeeze: resting pace for its first bar, then double. */
const thump = (t) => { const p = t % (t >= HEART - W && t < HEART + BAR ? 2 * BEAT : BEAT); return Math.exp(-((p / 0.13 - 0.7) ** 2)) + 0.4 * Math.exp(-((p / 0.1 - 2.6) ** 2)); };

/** The title card's person: head back at the peak, lights up, the brain showing through (card.paint). */
const peak = (p) => (card.k > 0 ? { ...p, x: lerp(p.x, 256, card.k), y: lerp(p.y, 470, card.k), rot: lerp(p.rot, 0.06, card.k), high: card.k > 0.5, talk: false, collar: card.k } : p), lights = (b) => (card.k > 0 ? { vivid: card.k, beat: lerp(b, 0.55 + 0.45 * b, card.k) } : {});
function clubShot(t, opt) {
  club ??= makeClub();
  const beat = pulse(t);
  if (t < NOSE + 0.1) {
    const p = peak(pose(t)), n = club.point(p, -101, 29), c = lean(cam(CAM0.map((k, i) => (i === 3 ? [k[0], n[0], n[1], k[3]] : k)), t)), dust = [];
    for (const g of DUST) { const k = (t - g.s) / g.d; if (k < 0 || k > 1) continue; const e = k * k, y0 = club.COUNTER + 20 + g.y; dust.push({ x: lerp(g.x, n[0], e) + Math.sin(k * 9 + g.a) * g.w * (1 - k) * 0.6, y: lerp(y0, n[1] + 3, k * (0.4 + 0.6 * k)), r: g.r }); }
    const src = club.draw(t, p, { lines: 1 - smooth(0.55, 1.8, t), dust, beat: beat * 0.5, flick: Math.abs(t - 0.21) < 0.035 ? 0.35 : 1, ...lights(beat * 0.5) }); card.paint?.(src, club, t, p); project(src, c, t, { ...opt, sway: 0 });
    if (t > 2.05) brackets(...toScreen(c, ...n), lerp(70, 26, smooth(2.05, 2.3, t)) * (1 + smooth(2.6, NOSE, t) * 5));
  } else {
    const late = t >= CRASH - W, u = t - BACK, k = smooth(-0.3, 0.7, u), down = late ? smooth(CRASH - W, CRASH + 0.9, t) : 0, pound = smooth(BACK + 5.5, BACK + 6, t) * (1 - down), bob = Math.sin(((t / BEAT) % 1) * Math.PI) * 11 * (1 - down) + beat * 5 * pound, sway = Math.sin((t / BAR) * TAU) * 12 * (1 - down), end = smooth(DUR - 1.5, DUR - 0.2, t);
    const p = peak({ x: lerp(262, 268, k) + sway + down * 2, y: lerp(352, 316, k) + bob + down * 34 - end * 5, rot: lerp(lerp(-0.3, 0.1, k) + 0.012 * bob + 0.012 * sway, -0.25, down), high: !late || t < CRASH + 0.3, talk: u > 3.75 && u < 5.6 && noise(t * 8, 3) + 0.25 * Math.sin(t * 31) > 0.5 }), c = lean(cam(late ? CAM4 : CAM3, t)), at = late && card.shift ? t - DUR - card.shift : t;
    const src = club.draw(at, p, { vivid: smooth(0, 0.9, u) * (1 - down), beat: beat * (1 - down * 0.8), flick: 1 - 0.32 * down * (1 - end) - (Math.abs(t - CRASH - 0.5) < 0.04 || Math.abs(t - CRASH - 0.68) < 0.03 ? 0.4 : 0), lines: smooth(DUR - 1.6, DUR - 0.9, t), fade: down * (1 - end), ...lights(beat * (1 - down * 0.8)) }); card.paint?.(src, club, at, p); project(src, c, t, { ...opt, sway: 0 });
    if (opt.x1 !== undefined) return;
    const H = (x, y) => toScreen(c, ...club.point(p, x, y));
    if (late) {
      const v = t - CRASH; syn ??= makeSynapse(); synAt(t);
      inset(v, 0.15, 3.0, syn.draw(t, synEv(t)), [220, 420], 0.36, H(-50, -84));
      event(v, 0.2, 1.65, 'CRASH', ...H(-40, -100), 14, 112, P.vein[3], 'THE DOPAMINE SIGNAL HAS GONE'); event(v, 1.7, 3.0, 'CRAVING MORE', ...H(-40, -100), 14, 112, P.vein[3], 'THE BRAIN CHASES THE RUSH'); return;
    }
    // each reaction with the organ that causes it, still running
    const [e1, e2, e3, e4] = [0.3, 2.0, 3.75, 5.6], z = FADE - BACK - W; brain ??= makeBrain(); heart ??= makeHeart();
    const why = (a, b, o, at, zoom, to) => { if (u >= a && u <= b) inset(u, a, b, brain.draw(t, { path: 1, dim: 0.55, beat, ...o }), at, zoom, to); };
    why(e1, e2 - 0.05, { flood: 1 }, [NAC[0] + 10, NAC[1] - 20], 0.7, H(-50, -84)); why(e2, e3 - 0.05, { alert: 1, path: 0 }, [226, 236], 0.4, H(-74, -40)); why(e3, e4 - 0.05, { fast: 1 }, [PFC[0] + 14, PFC[1]], 0.85, H(-90, 60));
    if (u >= e4) inset(u, e4, z, heart.draw(t, { beat: thump(t), tight: 1, pale: 0.6 }), [228, 400], 0.32, H(-10, 160));
    event(u, e1, e2, 'EUPHORIA', ...H(-60, -92), 14, 112, P.amber, 'DOPAMINE FLOODS THE REWARD PATHWAY');
    event(u, e2, e3, 'WIDE AWAKE', ...H(-74, -40), 14, 112, P.ice, 'NORADRENALINE KEEPS THE CORTEX ALERT');
    event(u, e3, e4, 'TALKING FAST', ...H(-90, 60), 14, 112, P.receptor[3], 'THE FRONT OF THE BRAIN SPEEDS UP');
    event(u, e4, z, 'HEART POUNDING', ...H(-10, 160), 14, 112, P.red, 'NORADRENALINE DRIVES IT HARDER');
    tag(u, e2 + 0.5, e3 - 0.05, 'WIDE PUPIL', H(-76, -42), 'l', 440); tag(u, e4 + 0.45, z, 'OVERHEATING SKIN', H(-60, 20), 'l', 440);
  }
}
function noseShot(t, opt) {
  nose ??= makeNose();
  const u = t - POWDER, c = cam(CAM1, t), A = (x, y) => toScreen(c, x, y), G = nose.goblets, pinch = smooth(CLAMP, CLAMP + 1, t);
  project(nose.draw(t - POWDER, { squeeze: pinch, numb: smooth(4.1, 4.9, u), sniff: u < 0 ? 0.3 : 1 - smooth(1.4, 2.6, u) * 0.6 }), c, t, { sway: 2.4, ...opt });
  if (opt.x1 !== undefined) return;
  motes(t, P.pink[4], smooth(NOSE, NOSE + 0.6, t));
  const a = NOSE, z = POWDER - 0.12, gob = G.reduce((p, q) => (Math.abs(q - 256) < Math.abs(p - 256) ? q : p));
  tag(t, a + 0.1, z, 'NASAL CAVITY', A(300, 190), 'r', 98); tag(t, a + 0.2, z, 'MUCUS', A(118, nose.mt(118) - 20), 'l', 128);
  tag(t, a + 0.35, z, 'CILIA', A(262, nose.mt(262) - 9), 'r', 128); tag(t, a + 0.5, z, 'EPITHELIUM', A(148, nose.mt(148) + 62), 'l', 268);
  tag(t, a + 0.65, z, 'GOBLET CELL', A(gob, nose.mt(gob) + 34), 'r', 262); tag(t, a + 0.8, z, 'NERVE', A(196, 466), 'l', 392);
  tag(t, a + 0.95, z, 'CAPILLARY', A(281, 424), 'r', 336); tag(t, a + 1.1, z, 'MUCOUS GLAND', A(92, 432), 'l', 440);
  tag(t, a + 1.25, z, 'BLOOD VESSEL', A(236, 523), 'r', 510); tag(t, a + 1.4, z, 'SEPTUM CARTILAGE', A(150, 676), 'l', 566);
  if (t < POWDER) stamp(t, NOSE, 'NORMAL', 'pause'); else if (t < CLAMP) stamp(t, POWDER, 'SLOW', 'slow'); else stamp(t, CLAMP, '3 MINUTES', 'fast');
  place(t, NOSE + 0.1, 'INSIDE THE NOSE');
  event(u, 0.62, 2.3, 'C*CAINE LANDS', ...A(206, nose.mt(206) - 18), 24, 118, P.ice, 'DISSOLVES IN THE MUCUS'); tag(u, 0.9, 2.3, 'MUCUS', A(300, nose.mt(300) - 18), 'r', 190);
  event(u, 2.45, 4.0, 'SOAKS INTO BLOOD', ...A(281, 420), 100, 118, P.ice, 'THROUGH THE CAPILLARIES'); tag(u, 2.7, 4.0, 'CAPILLARY', A(159, 420), 'l', 250); tag(u, 2.9, 4.0, 'BLOOD VESSEL', A(236, 523), 'r', 540);
  event(u, 4.15, 5.55, 'NERVE NUMBED', ...A(190, 440), 130, 118, P.amber, 'PAIN SIGNALS BLOCKED'); tag(u, 4.4, 5.55, 'NERVE', A(196, 560), 'l', 520);
  const k = CLAMP - POWDER;
  event(u, k + 0.15, k + 1.65, 'VESSELS CLAMP', ...A(250, 512), 60, 118, P.red, 'BLOOD FLOW DROPS'); tag(u, k + 0.4, k + 1.6, 'RED BLOOD CELL', A(150, 520), 'l', 520); tag(u, k + 0.6, k + 1.6, 'SEPTUM CARTILAGE', A(300, 676), 'r', 566);
  event(u, k + 1.8, k + 3.2, 'LINING TURNS PALE', ...A(206, nose.mt(206) + 50), 60, 118, P.vein[4], 'STARVED OF OXYGEN'); tag(u, k + 2.0, k + 3.2, 'EPITHELIUM', A(310, nose.mt(310) + 60), 'r', 420);
  const e = BODY - POWDER; if (u > e - 0.6) brackets(...A(252, 513), lerp(110, 52, smooth(e - 0.6, e - 0.38, u)) + Math.max(0, u - e + 0.4) * 60);
}
function synShot(t, opt) {
  syn ??= makeSynapse();
  synAt(t);
  const off = t > FADE - W, c = cam(off ? CAMF : CAM2, t), A = (x, y) => toScreen(c, x, y);
  project(syn.draw(t, synEv(t)), c, t, { sway: 2, ...opt });
  if (opt.x1 !== undefined) return;
  motes(t, P.axon[5], smooth(SYN, SYN + 0.6, t)); place(t, (off ? FADE : SYN) + 0.1, 'BETWEEN BRAIN CELLS');
  if (off) {
    stamp(t, FADE, '90 MINUTES', 'fast');
    event(t, FADE + 0.3, FADE + 1.85, 'C*CAINE WEARS OFF', ...A(syn.DATS[2], 366), 60, 118, P.ice, 'THE PUMPS SWITCH BACK ON'); tag(t, FADE + 0.6, FADE + 1.85, 'TRANSPORTER', A(syn.DATS[0], 372), 'l', 260);
    event(t, FADE + 1.95, CRASH - W, 'DOPAMINE DRAINS AWAY', ...A(220, 418), 60, 118, P.vein[4], 'THE RECEPTORS FALL QUIET'); tag(t, FADE + 2.2, CRASH - W, 'DOPAMINE RECEPTOR', A(302, 456), 'r', 500); return;
  }
  const a = SYN, z = SYN + 2.5;
  tag(t, a + 0.1, z, 'AXON TERMINAL', A(82, 205), 'l', 100);
  tag(t, a + 0.25, z, 'VESICLE', A(syn.ves.x, syn.ves.y), 'r', 118);
  tag(t, a + 0.4, z, 'MITOCHONDRION', A(98, 250), 'l', 236);
  tag(t, a + 0.55, z, 'SYNAPTIC CLEFT', A(352, 414), 'r', 312);
  tag(t, a + 0.7, z, 'DOPAMINE RECEPTOR', A(260, 455), 'r', 434);
  tag(t, a + 0.85, z, 'DENDRITIC SPINE', A(170, 560), 'l', 540);
  if (t < COKE) stamp(t, SYN, 'NORMAL', 'pause'); else stamp(t, COKE, '20 MINUTES', 'fast');
  event(t, SYN + 2.6, SYN + 3.45, 'DOPAMINE', ...A(syn.SITE[1] + 2, 398), 150, 118, P.amber, 'THE REWARD MESSENGER');
  event(t, SYN + 3.5, COKE + 0.1, 'TRANSPORTER', ...A(syn.DATS[1], 366), 110, 118, P.dat[3], 'VACUUMS DOPAMINE UP');
  event(t, COKE + 0.42, DROP + 0.75, 'TRANSPORTER BLOCKED', ...A(syn.DATS[2], 383), 60, 118, P.ice, 'C*CAINE JAMS THE PUMP');
  event(t, DROP + 1.0, LIT - W, 'DOPAMINE FLOOD', ...A(240, 416), 120, 118, P.amber, 'NOWHERE LEFT TO GO');
}

function bodyShot(t, opt) {
  body ??= makeBody();
  const sys = t > LIT, c = cam(sys ? CAMS : CAMB, t), A = (x, y) => toScreen(c, x, y), dose = clamp((t - BODY + 0.1) / (BRAIN - BODY - 0.45));
  project(body.draw(t, sys ? { beat: pulse(t), clamp: smooth(SYS + 1.0, SYS + 1.6, t), heat: smooth(SYS + 1.5, SYS + 2.6, t), phase: t * 1.6 } : { beat: pulse(t, 2 * BEAT), dose, spread: smooth(0.72, 1, dose), phase: t * 0.8 }), c, t, { ...opt, sway: 0 });
  if (opt.x1 !== undefined) return;
  motes(t, P.vein[4], smooth(0, 0.6, t - (sys ? SYS : BODY))); place(t, (sys ? SYS : BODY) + 0.1, 'WHOLE BODY');
  if (sys) {
    stamp(t, COKE, '20 MINUTES', 'fast');
    event(t, SYS + 0.55, SYS + 1.75, 'ARTERIES TIGHTEN', ...A(290, 236), 130, 118, P.red, 'BLOOD PRESSURE CLIMBS'); tag(t, SYS + 0.9, HEART - 0.6, 'FEMORAL ARTERY', A(199, 400), 'l', 420);
    event(t, SYS + 1.85, HEART - 0.6, 'BODY HEATS UP', ...A(214, 300), 24, 118, P.amber, 'SKIN TRAPS THE HEAT');
  } else {
    const z = BRAIN - 0.95; stamp(t, CLAMP, '3 MINUTES', 'fast');
    event(t, BODY + 0.35, z, 'INTO THE BLOOD', ...A(...body.lead(dose)), 24, 118, P.ice, 'HEART TO LUNGS TO BRAIN');
    tag(t, BODY + 1.0, z, 'LUNG', A(188, 206), 'l', 196); tag(t, BODY + 1.2, z, 'HEART', A(230, 192), 'r', 196);
    tag(t, BODY + 1.4, z, 'VEIN', A(143, 240), 'l', 268); tag(t, BODY + 1.55, z, 'ARTERY', A(290, 236), 'r', 268); tag(t, BODY + 1.7, z, 'BRAIN', A(232, 54), 'r', 60);
  }
}
function brainShot(t, opt) {
  brain ??= makeBrain();
  const lit = t > DROP, c = cam(lit ? CAML : CAMH, t), A = (p) => toScreen(c, ...p), u = t - BRAIN;
  project(brain.draw(t, lit ? { path: 1, flood: smooth(LIT - W, LIT + 1.4, t) * (1 - 0.75 * smooth(LIT + 2.0, LIT + 2.6, t)), alert: smooth(LIT + 2.1, LIT + 3.1, t), fast: smooth(LIT + 4.2, LIT + 4.7, t), dim: 0.55, ice: 1, beat: pulse(t) } : { ice: smooth(-0.3, 2.2, u), path: smooth(2.75, 4.7, u), dim: smooth(2.4, 3.1, u) * 0.55, beat: pulse(t) }), c, t, { ...opt, sway: 1.5 });
  if (opt.x1 !== undefined) return;
  motes(t, P.pink[4], smooth(0, 0.6, t - (lit ? LIT : BRAIN))); place(t, (lit ? LIT : BRAIN) + 0.1, 'INSIDE THE BRAIN');
  if (lit) {
    const v = t - LIT; stamp(t, COKE, '20 MINUTES', 'fast');
    event(v, 0.4, 2.2, 'REWARD SURGE', ...A(NAC), 60, 118, P.amber, 'THIS IS WHERE EUPHORIA STARTS'); tag(v, 0.8, 2.2, 'NUCLEUS ACCUMBENS', A(NAC), 'l', 440);
    event(v, 2.35, 4.2, 'ALERT SYSTEM ON', ...A(LC), 60, 118, P.ice, 'NORADRENALINE SHUTS OUT SLEEP'); tag(v, 2.7, 4.2, 'LOCUS COERULEUS', A(LC), 'r', 470); tag(v, 3.0, 4.2, 'CEREBRAL CORTEX', A(inHead(-4, -138)), 'l', 176);
    event(v, 4.35, SYS - LIT - W, 'THINKING SPEEDS UP', ...A(PFC), 60, 118, P.receptor[3], 'SPEECH RACES TO KEEP UP'); tag(v, 4.8, SYS - LIT - W, 'PREFRONTAL CORTEX', A([PFC[0] - 6, PFC[1] + 16]), 'l', 440); return;
  }
  stamp(t, BRAIN, '5 MINUTES', 'fast'); const z = 2.45;
  tag(u, 0.1, z, 'SKULL', A(inHead(-52, -140)), 'l', 100); tag(u, 0.25, z, 'CEREBRAL CORTEX', A(inHead(60, -122)), 'r', 98);
  tag(u, 0.4, z, 'CORPUS CALLOSUM', A(inHead(20, -98)), 'l', 128); tag(u, 0.55, z, 'ARTERY', A(inHead(18, 66)), 'l', 520);
  tag(u, 0.7, z, 'CEREBELLUM', A(inHead(84, 4)), 'r', 420); tag(u, 0.85, z, 'BRAINSTEM', A(inHead(30, 0)), 'r', 470);
  event(u, 2.6, SYN - BRAIN - 0.45, 'REWARD PATHWAY', ...A(inHead(-4, -51)), 90, 500, P.amber, 'RUNS ON DOPAMINE');
  tag(u, 2.95, SYN - BRAIN - 0.4, 'VENTRAL TEGMENTAL AREA', A(VTA), 'r', 440); tag(u, 3.7, SYN - BRAIN - 0.4, 'NUCLEUS ACCUMBENS', A(NAC), 'l', 400); tag(u, 4.4, SYN - BRAIN - 0.4, 'PREFRONTAL CORTEX', A(PFC), 'l', 108);
}
function heartShot(t, opt) {
  heart ??= makeHeart();
  const c = cam(CAMP, t), A = (x, y) => toScreen(c, x, y), u = t - HEART;
  project(heart.draw(t, { beat: thump(t), tight: smooth(4.2, 5.2, u), pale: smooth(5.6, 7.6, u) }), c, t, { ...opt, sway: 1 });
  if (opt.x1 !== undefined) return;
  motes(t, P.wall[3], smooth(0, 0.6, u)); stamp(t, COKE, '20 MINUTES', 'fast'); place(t, HEART + 0.1, 'THE HEART');
  const z = 2.25;
  tag(u, 0.1, z, 'VENA CAVA', A(146, 262), 'l', 150); tag(u, 0.2, z, 'AORTA', A(262, 162), 'r', 60); tag(u, 0.3, z, 'PULMONARY ARTERY', A(320, 242), 'r', 126);
  tag(u, 0.45, z, 'RIGHT ATRIUM', A(118, 380), 'l', 420); tag(u, 0.6, z, 'LEFT ATRIUM', A(322, 340), 'r', 214); tag(u, 0.75, z, 'RIGHT VENTRICLE', A(200, 470), 'l', 470); tag(u, 0.9, z, 'LEFT VENTRICLE', A(318, 500), 'r', 480);
  event(u, BAR + 0.05, 4.05, 'HEART RATE UP', ...A(230, 450), 60, 548, P.red, 'NORADRENALINE BUILDS UP'); tag(u, 2.4, 4.05, 'VENTRICLES PUMP HARDER', A(280, 470), 'r', 500); tag(u, 2.7, 4.05, 'AORTA', A(176, 262), 'l', 140);
  event(u, 4.2, 6.05, 'CORONARY ARTERIES TIGHTEN', ...A(262, 450), 20, 548, P.red, 'LESS BLOOD FOR THE HEART ITSELF'); tag(u, 4.4, 6.05, 'LEFT CORONARY ARTERY', A(256, 400), 'r', 210); tag(u, 4.6, 6.05, 'RIGHT CORONARY ARTERY', A(158, 420), 'l', 240);
  event(u, 6.2, EYE - HEART - W, 'HEART UNDER STRAIN', ...A(300, 505), 60, 548, P.red, 'MORE WORK ON LESS OXYGEN'); tag(u, 6.5, EYE - HEART - W, 'STARVED MUSCLE', A(318, 480), 'r', 300);
}
function eyeShot(t, opt) {
  eye ??= makeEye();
  const c = cam(CAME, t), u = t - EYE, open = smooth(0.7, 2.1, u);
  project(eye.draw(t, { pupil: open, red: open, beat: pulse(t), shut: Math.exp(-(((u - 1.64) / 0.06) ** 2)) + Math.exp(-(((u - 2.85) / 0.05) ** 2)) }), c, t, { ...opt, sway: 0 });
  if (opt.x1 !== undefined) return;
  stamp(t, COKE, '20 MINUTES', 'fast'); place(t, EYE + 0.1, 'THE EYE');
  tag(u, 0.1, 1.5, 'IRIS', toScreen(c, ...eye.pupil(63, 0.5)), 'r', 470); tag(u, 0.25, 1.5, 'PUPIL', toScreen(c, ...eye.pupil(10, 2.4)), 'l', 470);
  event(u, 0.75, BACK - EYE - W, 'PUPILS WIDEN', ...toScreen(c, ...eye.pupil(lerp(21, 55, open), -1.2)), 150, 118, P.amber, 'LIGHT POURS IN');
}

const scenes = { club: () => (club ??= makeClub()), nose: () => (nose ??= makeNose()), syn: () => (syn ??= makeSynapse()), heart: () => (heart ??= makeHeart()), body: () => (body ??= makeBody()) };
const SHOTS = [[0, clubShot], [NOSE, noseShot], [BODY, bodyShot], [BRAIN, brainShot], [SYN, synShot], [LIT, brainShot], [SYS, bodyShot], [HEART, heartShot], [EYE, eyeShot], [BACK, clubShot], [FADE, synShot], [CRASH, clubShot]];
// how hard the picture swells and leans in on the beat: more in the brain, more again at the synapse, most in the heart
const PUNCH = [[0, 0.02, 0.008], [NOSE, 0.03, 0.01], [BODY, 0.04, 0.02], [BRAIN, 0.085, 0.026], [SYN, 0.05, 0.016], [DROP - 0.1, 0.125, 0.042], [LIT, 0.11, 0.034], [SYS, 0.05, 0.026], [HEART, 0.15, 0.06], [EYE, 0.05, 0.026], [BACK, 0.03, 0.034], [FADE, 0.07, 0.02], [CRASH, 0, 0]];
/** cut: leave out the wipe into the next shot, for a recap that jumps elsewhere. */
function frame(t, cut) {
  const [, bulge, pump] = PUNCH.findLast(([at]) => Math.max(t, 0) >= at), hit = t >= HEART && t < EYE ? thump(t) : pulse(t); rig.bulge = bulge * hit; rig.pump = pump * hit;
  let i = SHOTS.length - 1; while (i && t < SHOTS[i][0]) i--;
  SHOTS[i][1](t, {});
  if (i === SHOTS.length - 1) { if (t < DUR - 0.75) stamp(t, FADE, '90 MINUTES', 'fast'); return; }
  if (t >= BACK && t < FADE) stamp(t, COKE, '20 MINUTES', 'fast');
  const [at, next] = SHOTS[i + 1]; if (!cut && t > at - W) wipe(smooth(at - W, at, t), (o) => next(t, o)); // finishes exactly on the bar
}
if (process.argv[1]?.endsWith('cocaine.mjs')) await run(frame, DUR, process.argv.slice(2));
const shotAt = (t) => SHOTS.findLast(([at]) => t >= at)[1];
export { frame, shotAt, BAR, BEAT, DUR, pulse, scenes };
