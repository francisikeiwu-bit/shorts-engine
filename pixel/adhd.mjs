// ADHD, part one: one page to read. Desk, eye, brain networks, prefrontal synapse, network, reward, body, back to the person.
import { BEAT, clamp, lerp, smooth, TAU } from './lib.mjs';
import { P } from './palette.mjs';
import { makeStudy, spots } from './study.mjs';
import { makeEye } from './eye.mjs';
import { makeBrain, NAC, PFC, VTA, at as inHead } from './brain.mjs';
import { makeSynapse } from './synapse.mjs';
import { makeNetwork } from './network.mjs';
import { makeBody } from './body.mjs';
import { FPS, card, lean, rig, place, motes, cam, toScreen, project, wipe, stamp, event, tag, brackets, inset, run } from './stage.mjs';

const BAR = 4 * BEAT, DUR = 32 * BAR, W = 0.33, TEAL = [60, 210, 170], ROSE = [240, 100, 190];
const [EYE, BRAIN, SYN, NET, BUZZ, REWARD, BODY, BACK, LOCK, DAWN] = [2, 4, 8, 11, 14.5, 16, 19, 21, 27, 29].map((b) => b * BAR);
const pulse = (t) => Math.exp(-7 * ((((t % BEAT) + BEAT) % BEAT) / BEAT));
const made = {}, get = (k, f) => (made[k] ??= f());
const room = () => get('room', () => makeStudy()), brain = () => get('brain', makeBrain), net = () => get('net', makeNetwork), body = () => get('body', makeBody);

/** What the title card changes in the room: phone lit and picked up, a smile at it. */
const toCover = (slump, tilt) => (card.k > 0 ? { phone: card.k, look: card.k, reach: card.k, slump: slump * (1 - card.k), tilt: tilt * (1 - card.k), face: card.k > 0.5 ? 'smile' : 'rest' } : {});
function deskShot(t, opt) {
  const o = { page: t / BEAT + 30, beat: pulse(t) * 0.3, hour: 23, tilt: 0.03 * Math.sin(t * 1.6), slump: 1 - smooth(0, 1.2, t), ...toCover(1 - smooth(0, 1.2, t), 0.03 * Math.sin(t * 1.6)) }, e = room().point(o, -74, -40), c = lean(cam([[0, 220, 390, 0.86], [2.3, 214, 390, 0.98], [EYE, e[0], e[1], 9]], t));
  project(room().draw(t, o), c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined || t < 0) return;
  stamp(t, 0, '11 PM', 'pause'); event(t, 0.25, 2.3, 'ONE PAGE TO READ', ...toScreen(c, ...spots.book), 24, 112, P.amber, 'THE EXAM IS NEXT WEEK');
  if (t > 2.3) brackets(...toScreen(c, ...e), lerp(60, 26, smooth(2.3, 2.6, t)) * (1 + 5 * smooth(2.9, EYE, t)));
}
function eyeShot(t, opt) {
  const u = t - EYE, eye = get('eye', () => makeEye({ iris: ['#0d2420', '#1d4d42', '#35806a', '#69b591', '#aee0b8', '#ecffe0'], brow: [[24, 18, 26], [58, 42, 50], [36, 26, 34]] })), c = cam([[EYE - W, 220, 372, 1], [BRAIN - 0.5, 220, 372, 1.12], [BRAIN, 219, 358, 2.4]], t), A = (a) => toScreen(c, ...eye.pupil(...a));
  project(eye.draw(t, { read: t / BAR, pupil: 0.15, beat: pulse(t), shut: Math.exp(-(((u - 2.15) / 0.06) ** 2)) }), c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  stamp(t, 0, '11 PM', 'pause'); place(t, EYE + 0.1, 'THE EYE'); tag(u, 0.15, 3.2, 'IRIS', A([60, 0.6]), 'r', 480); tag(u, 0.3, 3.2, 'PUPIL', A([8, 2.4]), 'l', 480);
  event(u, 0.5, BRAIN - EYE - W, 'THE WORDS GO IN', ...A([30, -1.4]), 40, 118, P.ice, 'THE EYES ARE NOT THE PROBLEM');
}
function brainShot(t, opt) {
  const u = t - BRAIN, slip = smooth(4.3, 5.2, u), c = cam([[BRAIN - W, 214, 330, 1], [BRAIN + 1.9, 214, 300, 1.08], [BRAIN + 2.8, 204, 232, 1.3], [SYN - 0.6, 196, 228, 1.4], [SYN, PFC[0], PFC[1], 7]], t), A = (p) => toScreen(c, ...p), { task, drift } = brain().web;
  project(brain().draw(t, { eyes: smooth(0, 1.4, u), task: smooth(1.9, 2.5, u) * (1 - 0.7 * slip), drift: lerp(smooth(1.9, 2.5, u) * 0.12, 1, slip), dim: smooth(1.7, 2.4, u) * 0.6, beat: pulse(t) }), c, t, { ...opt, sway: 1.5 }); if (opt.x1 !== undefined) return;
  motes(t, P.pink[4], smooth(0, 0.6, u)); stamp(t, BRAIN, 'LINE ONE', 'slow'); place(t, BRAIN + 0.1, 'INSIDE THE BRAIN');
  tag(u, 0.15, 1.75, 'OPTIC PATHWAY', A(inHead(-60, -43)), 'l', 470); tag(u, 0.4, 1.75, 'THALAMUS', A(inHead(24, -62)), 'r', 470); tag(u, 0.65, 1.75, 'VISUAL CORTEX', A(inHead(96, -62)), 'r', 130); tag(u, 0.9, 1.75, 'PREFRONTAL CORTEX', A(PFC), 'l', 110);
  event(u, 2.0, 4.1, 'TASK NETWORK', ...A(task.q[1]), 60, 118, TEAL, 'HOLDS THE PAGE IN MIND'); tag(u, 2.6, 4.1, 'DAYDREAM NETWORK', A(drift.q[2]), 'r', 440);
  event(u, 4.3, SYN - BRAIN - W, 'DAYDREAM NETWORK', ...A(drift.q[1]), 60, 118, ROSE, 'STAYS ON WHEN IT SHOULD GO QUIET'); tag(u, 4.9, SYN - BRAIN - W, 'POSTERIOR CINGULATE', A(drift.q[2]), 'r', 440); tag(u, 5.3, SYN - BRAIN - W, 'MEDIAL PREFRONTAL CORTEX', A(drift.q[0]), 'l', 470);
}
let synT = SYN - 1.2; const rate = (t) => lerp(60, 1.5, smooth(SYN + 1.9, SYN + 2.5, t));
function synShot(t, opt) {
  const syn = get('syn', makeSynapse), ev = () => ({ rate: rate(synT), coke: -1, leave: smooth(SYN + 2.0, SYN + 2.7, synT) }), u = t - SYN;
  while (synT < t) { syn.step(synT, 1 / FPS, ev()); synT += 1 / FPS; }
  const c = cam([[SYN - W, 220, 376, 1], [SYN + 2.6, 220, 392, 1.12], [NET, 220, 410, 1.34]], t), A = (x, y) => toScreen(c, x, y), z = NET - SYN - W;
  project(syn.draw(t, ev()), c, t, { sway: 2, ...opt }); if (opt.x1 !== undefined) return;
  motes(t, P.axon[5], smooth(0, 0.6, u)); stamp(t, BRAIN, 'LINE ONE', 'slow'); place(t, SYN + 0.1, 'PREFRONTAL CORTEX');
  event(u, 0.25, 2.3, 'DOPAMINE', ...A(syn.SITE[1], 398), 60, 118, P.amber, 'TURNS THE BACKGROUND NOISE DOWN'); tag(u, 0.6, 2.3, 'AXON TERMINAL', A(82, 205), 'l', 200); tag(u, 0.8, 2.3, 'DOPAMINE RECEPTOR', A(260, 455), 'r', 470); tag(u, 1.0, 2.3, 'DENDRITIC SPINE', A(170, 560), 'l', 530);
  event(u, 2.5, z, 'SIGNAL RUNS LOW', ...A(220, 418), 60, 118, P.vein[4], 'TOO LITTLE CROSSES THE GAP'); tag(u, 3.1, z, 'EMPTY RECEPTORS', A(220, 455), 'l', 480);
}
function netShot(t, opt) {
  const lock = t > LOCK - W, a = lock ? LOCK : NET, u = t - a, z = (lock ? DAWN : BUZZ) - a - W, c = cam([[a - W, 220, 370, 1], [a + z + W, 220, 360, lock ? 1.22 : 1.3]], t), A = (p) => toScreen(c, ...p), N = net();
  project(N.draw(t, { tune: lock ? smooth(0.5, 1.7, u) : 0.75 * (1 - smooth(1.6, 2.8, u)), beat: pulse(t) }), c, t, { ...opt, sway: 1.5 }); if (opt.x1 !== undefined) return;
  motes(t, P.axon[5], smooth(0, 0.6, u)); stamp(t, lock ? LOCK : BRAIN, lock ? 'THEN' : 'LINE ONE', lock ? 'fast' : 'slow'); place(t, a + 0.1, 'PREFRONTAL CORTEX');
  if (lock) { event(u, 0.4, z, 'SOMETHING INTERESTING', ...A(N.CHAIN[2]), 50, 118, P.amber, 'THE NOISE FALLS AWAY'); return; }
  event(u, 0.2, 2.1, 'ONE THOUGHT HELD', ...A(N.CHAIN[2]), 60, 118, P.amber, 'CELL BY CELL THE SENTENCE BUILDS'); tag(u, 0.7, 2.1, 'PYRAMIDAL NEURON', A(N.CHAIN[3]), 'r', 420); tag(u, 1.0, 2.1, 'DENDRITES', A([N.CHAIN[4][0], N.CHAIN[4][1] - 50]), 'l', 440);
  event(u, 2.35, 4.4, 'NOISE GETS IN', ...A(N.CROWD[1]), 40, 118, ROSE, 'EVERY OTHER CELL TALKS AT ONCE'); event(u, 4.45, z, 'THOUGHT LOST', ...A(N.CHAIN[3]), 90, 118, P.vein[4], 'THE CHAIN BREAKS MID SENTENCE');
}
function buzzShot(t, opt) {
  const u = t - BUZZ, turn = smooth(0.75, 1.3, u), o = { page: 0, phone: smooth(0.4, 0.55, u), look: turn, tilt: 0.1 * turn, face: u > 1.15 ? 'smile' : 'rest', beat: pulse(t) * 0.4, hour: 23 + 4 / 60, slump: 0.5 * turn }, h = room().point(o, 0, -60), c = cam([[BUZZ - W, 240, 420, 1.0], [BUZZ + 0.7, 300, 430, 1.25], [REWARD - 0.7, 280, 420, 1.3], [REWARD, h[0], h[1], 7]], t);
  project(room().draw(t, o), c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  stamp(t, BUZZ, '4 MINUTES', 'fast'); event(u, 0.5, REWARD - BUZZ - W, 'BUZZ', ...toScreen(c, spots.phone[0], spots.phone[1] - 22), 60, 470, P.ice, 'THREE NEW MESSAGES');
}
function rewardShot(t, opt) {
  const u = t - REWARD, hit = smooth(2.7, 3.3, u), c = cam([[REWARD - W, 200, 260, 1.15], [REWARD + 2.4, 196, 254, 1.3], [REWARD + 3.2, 190, 250, 1.5], [BODY - 0.5, 186, 246, 1.58], [BODY, 230, 330, 1]], t), A = (p) => toScreen(c, ...p), z = BODY - REWARD - W;
  project(brain().draw(t, { path: hit > 0 ? 1 : 0.3, flood: hit * 0.9, dim: 0.55, beat: pulse(t) * lerp(0.35, 1, hit) }), c, t, { ...opt, sway: 1.5 }); if (opt.x1 !== undefined) return;
  motes(t, P.pink[4], smooth(0, 0.6, u)); stamp(t, BUZZ, '4 MINUTES', 'fast'); place(t, REWARD + 0.1, 'REWARD PATHWAY');
  event(u, 0.25, 2.5, 'EXAM NEXT WEEK', ...A(NAC), 60, 118, P.vein[4], 'A FAR OFF REWARD BARELY REGISTERS'); tag(u, 0.7, 2.5, 'NUCLEUS ACCUMBENS', A(NAC), 'l', 450); tag(u, 1.0, 2.5, 'VENTRAL TEGMENTAL AREA', A(VTA), 'r', 480);
  event(u, 2.75, z, 'MESSAGE RIGHT NOW', ...A(NAC), 60, 118, P.amber, 'THIS ONE LIGHTS IT UP'); tag(u, 3.4, z, 'PREFRONTAL CORTEX', A(PFC), 'l', 450);
}
function bodyShot(t, opt) {
  const u = t - BODY, c = cam([[BODY - W, 220, 90, 3], [BODY + 0.9, 220, 350, 0.95], [BODY + 1.8, 220, 420, 1.15], [BACK - 0.4, 220, 480, 1.4], [BACK, 220, 480, 1.5]], t), A = (x, y) => toScreen(c, x, y), z = BACK - BODY - W;
  project(body().draw(t, { beat: pulse(t), phase: t, nerves: smooth(0, 1.2, u) }), c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  motes(t, P.vein[4], smooth(0, 0.6, u)); stamp(t, BUZZ, '4 MINUTES', 'fast'); place(t, BODY + 0.1, 'WHOLE BODY'); tag(u, 0.4, 1.6, 'SPINAL CORD', A(220, 230), 'r', 200);
  event(u, 1.2, z, 'LEG STARTS BOUNCING', ...A(196, 450), 40, 118, TEAL, 'MOVEMENT CLIMBS WITH THE EFFORT'); tag(u, 1.7, z, 'MOTOR NERVE', A(247, 470), 'r', 480);
}
function backShot(t, opt) {
  const u = t - BACK, L = 2 * BAR, i = Math.min(2, Math.max(0, Math.floor(u / L))), v = u - i * L, drift = i === 0 ? smooth(0.9, 1.9, v) : 0, grab = i === 2 ? smooth(0.2, 0.9, v) : 0;
  const p = { page: 1, beat: pulse(t) * 0.4, hour: 23 + 20 / 60, slump: drift, tilt: 0.16 * drift + 0.1 * grab, look: grab, reach: grab, jig: i === 1 ? Math.sin((t / BEAT) * Math.PI * 4) : 0, phone: i === 2 ? 1 : 0.35, face: i === 2 && v > 0.8 ? 'smile' : 'rest' };
  const c = cam([[[BACK - W, 210, 390, 0.94], [BACK + L, 200, 380, 1.12]], [[BACK + L, 220, 440, 0.96], [BACK + 2 * L, 226, 500, 1.12]], [[BACK + 2 * L, 230, 400, 1.02], [LOCK, 262, 400, 1.2]]][i], t);
  project(room().draw(t, p), c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  stamp(t, BACK, '20 MINUTES', 'fast'); const H = (x, y) => toScreen(c, ...room().point(p, x, y)), z = i === 2 ? L - W : L;
  if (i === 0) inset(v, 0.25, z, brain().draw(t, { task: 0.3, drift: 1, dim: 0.6, beat: pulse(t) }), [214, 200], 0.42, H(-60, -90), 240);
  if (i === 1) inset(v, 0.05, z, body().draw(t, { beat: pulse(t), phase: t, nerves: 1 }), [220, 470], 0.36, toScreen(c, ...spots.knee), 240);
  if (i === 2) inset(v, 0.05, z, brain().draw(t, { path: 1, flood: 1, dim: 0.55, beat: pulse(t) }), [NAC[0] + 10, NAC[1] - 20], 0.7, H(-60, -90), 240);
  if (i === 0) event(v, 0.3, z, 'SAME LINE AGAIN', ...toScreen(c, ...spots.book), 14, 112, ROSE, 'THE DAYDREAM NETWORK CUT ACROSS IT');
  if (i === 1) event(v, 0.05, z, 'CANNOT SIT STILL', ...toScreen(c, ...spots.knee), 14, 112, TEAL, 'MOVEMENT RISES WHEN FOCUS IS HARD');
  if (i === 2) event(v, 0.05, z, 'CHECKS THE PHONE', ...toScreen(c, 322, 440), 14, 112, P.amber, 'REWARD NOW BEATS REWARD LATER');
}
function dawnShot(t, opt) {
  const u = t - DAWN, sun = smooth(0.2, 2.4, u), up = smooth(3.2, 3.8, u), end = smooth(DUR - 0.8, DUR - 0.1, t), p = { page: 0, phone: 1 - smooth(3.2, 3.5, u), dawn: sun * (1 - end), beat: pulse(t) * 0.3, reach: 1 - up, look: 1 - up, face: u < 3.3 ? 'smile' : 'rest', slump: up * (1 - end), hour: end > 0.5 ? 23 : 5, ...toCover(up * (1 - end), 0) };
  const c = lean(cam([[DAWN - W, 262, 400, 1.2], [DAWN + 3, 240, 390, 1.06], [DUR - 0.8, 220, 390, 0.9], [DUR, 220, 390, 0.86]], t));
  project(room().draw(card.shift ? t - DUR - card.shift : t, p), c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  if (t < DUR - 0.7) stamp(t, DAWN, '5 AM', 'fast'); const H = (x, y) => toScreen(c, ...room().point(p, x, y));
  if (u < 3.0) inset(u, 0.2, 3.0, net().draw(t, { tune: 1, beat: pulse(t) }), [220, 330], 0.3, H(-60, -90), 240);
  event(u, 0.2, 3.0, 'HYPERFOCUS', ...H(-74, -40), 14, 112, P.amber, 'EVERYTHING ELSE DISAPPEARED'); event(u, 3.3, DUR - DAWN - 0.6, 'STILL ON PAGE ONE', ...toScreen(c, ...spots.book), 14, 112, P.ice);
}

const SHOTS = [[0, deskShot], [EYE, eyeShot], [BRAIN, brainShot], [SYN, synShot], [NET, netShot], [BUZZ, buzzShot], [REWARD, rewardShot], [BODY, bodyShot], [BACK, backShot], [LOCK, netShot], [DAWN, dawnShot]];
const PUNCH = [[0, 0.015, 0.006], [EYE, 0.04, 0.016], [BRAIN, 0.085, 0.024], [SYN, 0.1, 0.03], [NET, 0.12, 0.036], [BUZZ, 0.03, 0.014], [REWARD, 0.11, 0.034], [BODY, 0.06, 0.03], [BACK, 0.03, 0.02], [LOCK, 0.13, 0.04], [DAWN, 0.015, 0.008]]; // bulge, camera
export { DUR };
export function frame(t) {
  const [, bulge, pump] = PUNCH.findLast(([at]) => Math.max(t, 0) >= at); rig.bulge = bulge * pulse(t); rig.pump = pump * pulse(t);
  let i = SHOTS.length - 1; while (i && t < SHOTS[i][0]) i--; SHOTS[i][1](t, {});
  if (i < SHOTS.length - 1) { const [at, next] = SHOTS[i + 1]; if (t > at - W) wipe(smooth(at - W, at, t), (o) => next(t, o)); }
}
if (process.argv[1]?.endsWith('adhd.mjs')) await run(frame, DUR, process.argv.slice(2));
