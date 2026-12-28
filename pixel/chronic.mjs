// Cocaine, repeated use: the single-use episode, then the same night again and again, faster, until the heart stops.
import { clamp, lerp, smooth, noise } from './lib.mjs';
import { P } from './palette.mjs';
import { frame as once, BAR, BEAT, pulse, scenes } from './cocaine.mjs';
import { makeArtery } from './artery.mjs';
import { FPS, cam, toScreen, project, wipe, stamp, event, tag, brackets, run } from './stage.mjs';

const START = 30 * BAR, TONIGHT = 43 * BAR, HEART = 47 * BAR, FALL = 49 * BAR, DARK = 51 * BAR, DUR = 52 * BAR, W = 0.33;
let artery, simKey = -1, simT = 0;

// [scene, beats]; the shots shrink from a bar to half a beat
const LIST = [['sniff', 4], ['nose', 4], ['syn', 4], ['face', 4], ['sniff', 2], ['nose', 3], ['syn', 3], ['artery', 2], ['face', 2], ['sniff', 1], ['nose', 2], ['syn', 2], ['artery', 2], ['face', 1], ...['sniff', 'nose', 'syn', 'artery', 'face', 'sniff', 'nose', 'artery'].map((s) => [s, 1]), ...Array.from({ length: 16 }, (_, i) => [['sniff', 'nose', 'syn', 'artery', 'face'][i % 5], 0.5])];
const SHOTS = []; { let at = START; for (const [kind, n] of LIST) { SHOTS.push({ kind, at, len: n * BEAT, end: at + n * BEAT }); at += n * BEAT; } }
const ERA = [START, START + 4 * BAR, START + 7 * BAR]; // weeks, months, years
/** 0..1 through the whole montage; damage follows it. */
const age = (t) => clamp((t - START) / (TONIGHT - START));

function sniff(t, s, a) {
  const club = scenes.club(), u = t - s.at, k = s.len > 1.5 ? smooth(0, 0.45, u) : 1, f = u / s.len, dip = Math.sin(clamp(f * 1.1) * Math.PI) * 6;
  const p = { x: lerp(270, 252, k), y: lerp(345, 430, k) - dip, rot: lerp(-0.25, -0.62, k) }, n = club.point(p, -101, 29), dust = [], from = s.len > 1.5 ? 0.35 : 0, span = s.len > 1.5 ? 1.3 : s.len;
  for (let i = 0; i < 300; i++) { const q = (u - from) / span * 1.5 - noise(i * 3.1, 4) * 0.75; if (q < 0 || q > 1) continue; const x0 = 104 + noise(i * 1.7, 2) * 52; dust.push({ x: lerp(x0, n[0], q * q) + Math.sin(q * 9 + i) * 6 * (1 - q), y: lerp(club.COUNTER + 24, n[1] + 3, q * (0.4 + 0.6 * q)), r: noise(i * 5.3, 1) * 2 }); }
  const c = cam([[s.at, 200, 418, 1.16 + a * 0.1], [s.end, 196, 430, 1.3 + a * 0.2]], t);
  project(club.draw(t, p, { lines: 1 - clamp((u - from) / span), dust, beat: pulse(t) * 0.6, worn: a, bleed: smooth(0.62, 0.8, a) }), c, t, { sway: 0 });
}
function noseShot(t, s, a) {
  const nose = scenes.nose(), wear = a < 0.35 ? lerp(0.08, 0.42, a / 0.35) : a < 0.56 ? lerp(0.42, 0.95, (a - 0.35) / 0.21) : lerp(0.95, 1, (a - 0.56) / 0.44), far = clamp(a * 1.8), c = cam([[s.at, 222, lerp(330, 410, far), lerp(1.3, 1, far)], [s.end, 222, lerp(345, 420, far), lerp(1.42, 1.03, far)]], t), A = (x, y) => toScreen(c, x, y), u = t - s.at;
  project(nose.draw(1.0 + u * 1.2, { wear: Math.min(1, wear + 0.03 * u), squeeze: lerp(0.3, 0.8, a), numb: a }), c, t, { sway: 1 });
  const edge = (x) => A(x, nose.mt(x) + nose.hole(x, wear) + 6);
  if (s.len > 1.7) { event(u, 0.12, s.len, 'LINING INFLAMED', ...edge(222), 150, 100, P.red); tag(u, 0.7, s.len, 'EPITHELIUM', A(128, nose.mt(128) + 62), 'l', 200); tag(u, 0.95, s.len, 'BLOOD VESSEL', A(260, 520), 'r', 520); }
  else if (s.len > 1.3) { event(u, 0.08, s.len, 'LINING BREAKS DOWN', ...edge(222), 110, 100, P.red); tag(u, 0.55, s.len, 'CARTILAGE', A(130, 690), 'l', 560); }
  else if (s.len > 0.9) event(u, 0.02, s.len + 0.05, 'HOLE IN SEPTUM', ...A(222, 690), 150, 112, P.red);
}
function synShot(t, s, a, key) {
  const syn = scenes.syn(), ev = { rate: lerp(520, 70, Math.pow(a, 0.6)), coke: 3, lost: Math.round(lerp(1, 6.4, a)) };
  if (simKey !== key || t < simT - 0.5) { syn.reset(); simKey = key; simT = s.at - 1.1; }
  while (simT < t) { syn.step(simT, 1 / FPS, ev); simT += 1 / FPS; }
  const c = cam([[s.at, 220, 412, 1.14], [s.end, 220, 420, 1.3]], t), A = (x, y) => toScreen(c, x, y), u = t - s.at;
  project(syn.draw(t, ev), c, t, {});
  if (s.len > 1.7) { event(u, 0.12, s.len, 'WEAKER RUSH', ...A(240, 416), 170, 100, P.amber); tag(u, 0.7, s.len, 'DOPAMINE RECEPTOR', A(302, 456), 'r', 470); }
  else if (s.len > 1.3) event(u, 0.08, s.len, 'FEWER RECEPTORS', ...A(syn.RECS[4], 470), 120, 480, P.receptor[3]);
  else if (s.len > 0.9) event(u, 0.02, s.len + 0.05, 'REWARD FADES', ...A(syn.RECS[4], 440), 150, 480, P.receptor[3]);
}
function arteryShot(t, s, a) {
  artery ??= makeArtery();
  const p = lerp(0.05, 0.8, smooth(0.3, 1, a)) + (t - s.at) * 0.05, c = cam([[s.at, 226, 390, 1.12], [s.end, 230, 400, 1.24]], t), A = (x, y) => toScreen(c, x, y), u = t - s.at;
  project(artery.draw(t, { plaque: p, beat: pulse(t) }), c, t, { sway: 1 });
  if (s.at < ERA[2] && s.len > 0.9) { event(u, 0.02, s.len + 0.05, 'PLAQUE BUILDS', ...A(artery.XP, artery.bot(artery.XP, p) + 10), 150, 500, P.amber); tag(u, 0.2, s.len, 'CORONARY ARTERY', A(120, 236), 'l', 110); }
  else if (s.len > 0.9) event(u, 0.02, s.len + 0.05, 'ARTERY NARROWS', ...A(artery.XP, artery.bot(artery.XP, p)), 150, 500, P.red);
}
function face(t, s, a) {
  const club = scenes.club(), u = t - s.at, high = a < 0.45, bob = Math.sin(((t / BEAT) % 1) * Math.PI) * 3 * (1 - a);
  const p = { x: 266, y: lerp(320, 350, a) + bob, rot: lerp(0.08, -0.18, a), high: high && u < s.len * lerp(0.75, 0.5, a) }, c = cam([[s.at, 200, 322, 1.2 + a * 0.3], [s.end, 196, 326, 1.3 + a * 0.4]], t);
  project(club.draw(t, p, { vivid: 0.55 * (1 - a) * (p.high ? 1 : 0.2), beat: pulse(t) * 0.7, worn: a, bleed: smooth(0.55, 0.7, a), fade: p.high ? 0.1 : 0.5 }), c, t, { sway: 0 });
  const H = (x, y) => toScreen(c, ...club.point(p, x, y));
  if (s.len > 1.7) event(u, 0.15, s.len, 'SHORTER HIGH', ...H(-20, -110), 36, 100, P.amber); else if (s.len > 0.9) event(u, 0.02, s.len + 0.05, 'NEEDING IT', ...H(-20, -110), 36, 100, P.vein[3]);
}

const CAMA = [[TONIGHT + BAR - W, 226, 380, 1.1], [TONIGHT + 2 * BAR, 214, 380, 1.3], [HEART - 0.6, 214, 370, 1.42], [HEART, 206, 330, 5]];
function clotShot(t, opt) {
  artery ??= makeArtery();
  const u = t - TONIGHT - BAR, tear = smooth(0.7, 1.1, u), clot = smooth(1.2, 4.3, u), c = cam(CAMA, t), A = (x, y) => toScreen(c, x, y), X = artery.XP - 24;
  project(artery.draw(t, { plaque: 0.9, tear, clot, flow: t - smooth(2.6, 4.6, u) * Math.max(0, u - 2.6) * 0.92, beat: pulse(t) * (1 - clot) }), c, t, { ...opt, sway: 1 });
  if (opt.x1 !== undefined) return;
  stamp(t, TONIGHT, 'TONIGHT', 'slow');
  tag(u, 0.1, 1.9, 'PLAQUE', A(270, 440), 'r', 520); tag(u, 0.25, 1.9, 'RED BLOOD CELL', A(110, 372), 'l', 200);
  event(u, 0.85, 2.0, 'PLAQUE TEARS', ...A(X, artery.bot(X, 0.9)), 40, 112, P.amber);
  tag(u, 2.15, 4.2, 'PLATELETS', A(X - 30, 300), 'l', 190); event(u, 2.1, 3.7, 'CLOT FORMS', ...A(X + 8, 290), 40, 112, P.red);
  event(u, 3.8, HEART - TONIGHT - BAR - W, 'ARTERY BLOCKED', ...A(X + 30, 284), 40, 112, P.red);
}
/** The heartbeat stumbles, races, then stops at DARK. */
const BEATS = [0, 1, 2, 2.5, 4, 5, 5.4, 6.8, 8, 8.4, 9.1, 11, 11.4, 13].map((b) => HEART + b * BEAT);
const thump = (t) => BEATS.reduce((m, b, i) => Math.max(m, Math.exp(-(((t - b) / 0.13 - 0.7) ** 2)) * (1 - i * 0.055)), 0);
function heartShot(t, opt) {
  const c = cam([[HEART - W, 226, 380, 1.14], [HEART + 1.6, 240, 410, 1.3], [FALL, 262, 440, 1.5]], t), A = (x, y) => toScreen(c, x, y), u = t - HEART;
  project(scenes.heart().draw(t, { beat: thump(t), tight: 0.7, clot: 1, dead: smooth(0.5, 3.6, u) }), c, t, { ...opt, sway: 0.6 });
  if (opt.x1 !== undefined) return;
  stamp(t, TONIGHT, 'TONIGHT', 'slow');
  tag(u, 0.1, 2.0, 'CLOT', A(259, 424), 'l', 250); event(u, 0.35, 1.95, 'MUSCLE STARVES', ...A(300, 505), 130, 548, P.vein[3]);
  event(u, 2.05, FALL - HEART - W, 'HEART ATTACK', ...A(286, 500), 130, 548, P.red);
}
function fallShot(t, opt) {
  const club = scenes.club(), u = t - FALL, th = thump(t), grip = smooth(0.2, 0.5, u), drop = Math.pow(clamp((u - 1.9) / 0.75), 2), gone = u > 2.7, c = cam([[FALL - W, 206, 326, 1.22], [FALL + 1.8, 200, 330, 1.34], [DARK, 200, 340, 1.1], [DUR, 170, 300, 1.16]], t);
  const p = { x: 264 - grip * 8 + drop * 26 + 1.5 * Math.sin(u * 37) * grip, y: 330 + grip * 26 + th * 5 + drop * 520, rot: lerp(0, -0.32, grip) - drop * 0.5, high: u < 0.25, talk: u >= 0.25 };
  const flick = t < DARK - 0.4 ? 1 - 0.25 * grip : 0.75, neon = t < DARK ? 1 : (t < DARK + 0.12 || (t > DARK + 0.35 && t < DARK + 0.5) ? 0.75 : 0);
  project(club.draw(t, p, { worn: 1, bleed: 1, body: !gone, fade: 0.35 + 0.4 * smooth(1.8, 3.4, u), beat: th * 0.6, flick, neon }), c, t, { ...opt, sway: 0 });
  if (opt.x1 !== undefined) return;
  if (t < DARK) stamp(t, TONIGHT, 'TONIGHT', 'slow');
  if (!gone) event(u, 0.35, 1.85, 'CHEST PAIN', ...toScreen(c, 300, 560), 24, 552, P.red);
}
function lastSniff(t) {
  const s = { at: TONIGHT, len: BAR, end: TONIGHT + BAR }; sniff(t, s, 1); stamp(t, TONIGHT, 'TONIGHT', 'slow');
  if (t > TONIGHT + 0.95) brackets(286, 556, lerp(80, 40, smooth(0.95, 1.25, t - TONIGHT))); // the chest this time, not the nose
}

function frame(t) {
  if (t < START) return once(t);
  if (t < TONIGHT) {
    const i = SHOTS.findIndex((s) => t < s.end - 1e-6), s = SHOTS[i], a = age(t);
    ({ sniff, nose: noseShot, syn: synShot, artery: arteryShot, face })[s.kind](t, s, a, i);
    const e = t >= ERA[2] ? 2 : t >= ERA[1] ? 1 : 0; stamp(t, ERA[e], ['WEEKS', 'MONTHS', 'YEARS'][e], 'fast'); return;
  }
  const next = [[TONIGHT, lastSniff], [TONIGHT + BAR, clotShot], [HEART, heartShot], [FALL, fallShot], [1e9]]; let i = 0; while (t >= next[i + 1][0]) i++;
  next[i][1](t, {}); const at = next[i + 1][0]; if (t > at - W) wipe(smooth(at - W, at, t), (o) => next[i + 1][1](t, o));
}
if (process.argv[1].endsWith('chronic.mjs')) await run(frame, DUR, process.argv.slice(2));
