// ADHD: one page to read. The night it falls apart, then the medicine followed from the capsule to the synapse, and what it changes by day.
// Biology: prefrontal noradrenaline strengthens the signal and dopamine quietens the noise (PMC2863119, PMC2894421); lisdexamfetamine is cut into
// dexamfetamine by red blood cells (PMC4257105); it lasts into the evening (PMC2908054); a dull task feels worth more (Kay et al., Cell 2025).
import { BEAT, clamp, lerp, smooth } from './lib.mjs';
import { P } from './palette.mjs';
import { makeStudy, spots, capsuleAt } from './study.mjs';
import { makeBrain, NAC, PFC, VTA, at as inHead } from './brain.mjs';
import { makeSynapse } from './synapse.mjs';
import { makeNetwork } from './network.mjs';
import { makeBody } from './body.mjs';
import { makeBlood, CELL, CUT, DEX } from './blood.mjs';
import { FPS, card, lean, rig, place, motes, cam, toScreen, project, wipe, stamp, event, tag, brackets, inset, run } from './stage.mjs';

const BAR = 4 * BEAT, DUR = 37 * BAR, W = 0.33, TEAL = [60, 210, 170], ROSE = [240, 100, 190], MINT = DEX[2];
const [BRAIN, NET, BUZZ, REWARD, FALL, PILL, GUT, BLOOD, SYN, CLEAR, BACK, END] = [2, 5, 8, 9.5, 11, 17, 19, 20.5, 23, 26, 29, 34].map((b) => b * BAR);
const pulse = (t) => Math.exp(-7 * ((((t % BEAT) + BEAT) % BEAT) / BEAT));
const made = {}, get = (k, f) => (made[k] ??= f());
const room = () => get('room', () => makeStudy()), brain = () => get('brain', makeBrain), net = () => get('net', makeNetwork), body = () => get('body', makeBody), blood = () => get('blood', makeBlood);

/** What the title card changes in the room: phone lit and picked up, a smile at it. */
const toCover = (slump, tilt) => (card.k > 0 ? { phone: card.k, look: card.k, reach: card.k, slump: slump * (1 - card.k), tilt: tilt * (1 - card.k), face: card.k > 0.5 ? 'smile' : 'rest' } : {});
function deskShot(t, opt) {
  const o = { page: t / BEAT + 30, beat: pulse(t) * 0.3, hour: 23, tilt: 0.03 * Math.sin(t * 1.6), slump: 1 - smooth(0, 1.2, t), ...toCover(1 - smooth(0, 1.2, t), 0.03 * Math.sin(t * 1.6)) }, e = room().point(o, 10, -60), c = lean(cam([[0, 220, 390, 0.92], [2.5, 214, 390, 1.0], [BRAIN, e[0], e[1], 7]], t));
  project(room().draw(t, o), c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined || t < 0) return;
  stamp(t, 0, '11 PM', 'pause'); event(t, 0.25, 2.6, 'ONE PAGE TO READ', ...toScreen(c, ...spots.book), 24, 112, P.amber, 'THE EXAM IS IN TWO DAYS');
  if (t > 2.5) brackets(...toScreen(c, ...e), lerp(70, 34, smooth(2.5, 2.8, t)) * (1 + 4 * smooth(3.1, BRAIN, t)));
}
function brainShot(t, opt) {
  const u = t - BRAIN, slip = smooth(3.1, 3.9, u), c = cam([[BRAIN - W, 214, 330, 1], [BRAIN + 1.0, 214, 290, 1.1], [BRAIN + 1.8, 204, 232, 1.3], [NET - 0.6, 196, 228, 1.42], [NET, PFC[0], PFC[1], 7]], t), A = (p) => toScreen(c, ...p), { task, drift } = brain().web;
  project(brain().draw(t, { eyes: 1, task: smooth(0.9, 1.4, u) * (1 - 0.7 * slip), drift: lerp(smooth(0.9, 1.4, u) * 0.12, 1, slip), dim: smooth(0.6, 1.2, u) * 0.6, beat: pulse(t) }), c, t, { ...opt, sway: 1.5 }); if (opt.x1 !== undefined) return;
  motes(t, P.pink[4], smooth(0, 0.6, u)); stamp(t, BRAIN, 'LINE ONE', 'slow'); place(t, BRAIN + 0.1, 'INSIDE THE BRAIN');
  event(u, 0.5, 2.95, 'TASK NETWORK', ...A(task.q[1]), 60, 118, TEAL, 'HOLDS THE PAGE IN MIND'); tag(u, 1.0, 2.95, 'PREFRONTAL CORTEX', A(PFC), 'l', 450);
  event(u, 3.1, NET - BRAIN - W, 'DAYDREAM NETWORK', ...A(drift.q[1]), 60, 118, ROSE, 'STAYS ON WHEN IT SHOULD GO QUIET'); tag(u, 3.7, NET - BRAIN - W, 'POSTERIOR CINGULATE', A(drift.q[2]), 'r', 440);
}
function netShot(t, opt) {
  const u = t - NET, z = BUZZ - NET - W, c = cam([[NET - W, 220, 370, 1], [BUZZ, 220, 360, 1.3]], t), A = (p) => toScreen(c, ...p), N = net();
  project(N.draw(t, { tune: 0.75 * (1 - smooth(1.5, 2.6, u)), beat: pulse(t) }), c, t, { ...opt, sway: 1.5 }); if (opt.x1 !== undefined) return;
  motes(t, P.axon[5], smooth(0, 0.6, u)); stamp(t, BRAIN, 'LINE ONE', 'slow'); place(t, NET + 0.1, 'PREFRONTAL CORTEX');
  event(u, 0.2, 1.95, 'ONE THOUGHT HELD', ...A(N.CHAIN[2]), 60, 118, P.amber, 'CELL BY CELL IT BUILDS'); tag(u, 0.6, 1.95, 'PYRAMIDAL NEURON', A(N.CHAIN[3]), 'r', 420);
  event(u, 2.1, 3.8, 'NOISE GETS IN', ...A(N.CROWD[1]), 40, 118, ROSE, 'EVERY OTHER CELL TALKS AT ONCE'); event(u, 3.85, z, 'THOUGHT LOST', ...A(N.CHAIN[3]), 90, 118, P.vein[4], 'BACK TO LINE ONE');
}
function buzzShot(t, opt) {
  const u = t - BUZZ, turn = smooth(0.7, 1.2, u), grab = smooth(1.2, 1.8, u), o = { page: 0, phone: smooth(0.35, 0.5, u), look: turn, reach: grab, tilt: 0.1 * turn, face: u > 1.3 ? 'smile' : 'rest', beat: pulse(t) * 0.4, hour: 23 + 4 / 60, slump: 0.4 * turn }, h = room().point(o, 10, -60), c = cam([[BUZZ - W, 240, 420, 1.0], [BUZZ + 0.7, 262, 426, 1.15], [REWARD - 0.6, 250, 420, 1.2], [REWARD, h[0], h[1], 7]], t);
  project(room().draw(t, o), c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  stamp(t, BUZZ, '4 MINUTES', 'fast'); event(u, 0.4, REWARD - BUZZ - W, 'BUZZ', ...toScreen(c, spots.phone[0] - 18 * grab, spots.phone[1] - 16 - 24 * grab), 60, 118, P.ice, 'THREE NEW MESSAGES');
}
function rewardShot(t, opt) {
  const u = t - REWARD, hit = smooth(0.1, 0.6, u), c = cam([[REWARD - W, 200, 260, 1.2], [REWARD + 2.0, 192, 252, 1.5], [FALL, 190, 250, 1.6]], t), A = (p) => toScreen(c, ...p), z = FALL - REWARD - W;
  project(brain().draw(t, { path: 1, flood: hit * 0.9, dim: 0.55, beat: pulse(t) }), c, t, { ...opt, sway: 1.5 }); if (opt.x1 !== undefined) return;
  motes(t, P.pink[4], smooth(0, 0.6, u)); stamp(t, BUZZ, '4 MINUTES', 'fast'); place(t, REWARD + 0.1, 'REWARD PATHWAY');
  event(u, 0.2, z, 'REWARD RIGHT NOW', ...A(NAC), 60, 118, P.amber, 'THE EXAM BARELY REGISTERS'); tag(u, 0.6, z, 'NUCLEUS ACCUMBENS', A(NAC), 'l', 450); tag(u, 0.9, z, 'VENTRAL TEGMENTAL AREA', A(VTA), 'r', 480);
}
// The night comes apart: line, leg, phone, each round shorter than the last, until the page itself lets go.
const CUTS = [[0, 'line'], [4, 'leg'], [8, 'phone'], [10, 'line'], [11, 'leg'], [12, 'phone'], [12.5, 'noise'], [13, 'line'], [13.5, 'noise'], [14, 'storm']], HOURS = ['12 AM', '1 AM', '2 AM', '2 AM', '3 AM', '3 AM', '3 AM', '4 AM', '4 AM', '4 AM'];
function fallShot(t, opt) {
  const u = t - FALL, q = u / BEAT; let i = CUTS.length - 1; while (i && q < CUTS[i][0]) i--; const [from, kind] = CUTS[i], v = u - from * BEAT, len = ((CUTS[i + 1]?.[0] ?? 24) - from) * BEAT, wild = clamp(q / 14);
  if (kind === 'noise') { const c = cam([[0, 220, 360, 1.3], [1, 220, 360, 1.8]], v); project(net().draw(t * 1.6, { tune: 0, beat: pulse(t) }), c, t, { ...opt, sway: 2 }); if (opt.x1 === undefined) { stamp(t, FALL, HOURS[i], 'fast'); place(t, FALL - 9, 'PREFRONTAL CORTEX'); } return; }
  const drop = kind === 'storm' ? smooth(7 * BEAT, 7.7 * BEAT, v) : 0, down = kind === 'storm' ? smooth(0, 0.35, v) : 0, hour = 24 + Math.min(1, q / 21) * 4.6;
  const p = { page: Math.floor(t / BEAT) % 2, beat: pulse(t) * 0.5, hour, slump: kind === 'line' ? 0.7 : 0.3, tilt: kind === 'line' ? 0.08 * Math.sin(t * 5) : 0, jig: kind === 'leg' ? Math.sin((t / BEAT) * Math.PI * 4) : kind === 'storm' && !drop ? Math.sin((t / BEAT) * Math.PI * 8) : 0, phone: kind === 'phone' ? 1 : kind === 'storm' ? (1 - drop) * (Math.floor(t * 9) % 2) : 0, look: kind === 'phone' ? 1 : 0, reach: kind === 'phone' ? 1 : 0, face: kind === 'storm' ? 'shut' : 'rest', down: down * (1 - drop), flop: drop, chaos: kind === 'storm' ? lerp(0.5, 1, smooth(0, 6 * BEAT, v)) : wild * 0.5, fall: kind === 'storm' ? smooth(6.9 * BEAT, 8.6 * BEAT, v) : 0 };
  const H = room().point(p, 10, -60), shake = kind === 'storm' ? (1 - drop) * 3 : 0, c = kind === 'storm' ? cam([[0, 206, 400, 1.3], [6.8 * BEAT, 212, 392, 1.5], [8 * BEAT, 236, 430, 1.05], [10 * BEAT, 236, 430, 1.1]], v) : cam({ line: [[0, 208, 388, 1.06 + wild * 0.3], [len, 214, 392, 1.18 + wild * 0.34]], leg: [[0, 226, 500, 1.02 + wild * 0.2], [len, 236, 540, 1.16 + wild * 0.3]], phone: [[0, 250, 410, 1.1 + wild * 0.2], [len, 270, 412, 1.22 + wild * 0.3]] }[kind], v);
  c.x += shake * Math.sin(t * 71); c.y += shake * Math.cos(t * 83); project(room().draw(t, p), c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  stamp(t, FALL, HOURS[i], 'fast'); const z = i === CUTS.length - 1 ? len - W : len, G = [H[0], H[1]];
  if (i === 0) { inset(v, 0.2, z, brain().draw(t, { task: 0.3, drift: 1, dim: 0.6, beat: pulse(t) }), [214, 200], 0.42, toScreen(c, ...G), 240, 160); event(v, 0.15, z, 'SAME LINE AGAIN', ...toScreen(c, ...spots.book), 14, 112, ROSE, 'THE DAYDREAM CUT ACROSS IT'); }
  if (i === 1) { inset(v, 0.1, z, body().draw(t, { beat: pulse(t), phase: t, nerves: 1 }), [220, 470], 0.36, toScreen(c, ...spots.knee), 240, 160); event(v, 0.05, z, 'CANNOT SIT STILL', ...toScreen(c, ...spots.knee), 14, 112, TEAL, 'MOVEMENT RISES WITH THE EFFORT'); }
  if (i === 2) event(v, 0.02, z, 'PHONE AGAIN', ...toScreen(c, 390, 444), 14, 112, P.amber);
  if (kind === 'storm') {
    const e = 6.95 * BEAT; inset(v, BEAT, e, brain().draw(t, { task: 0.2, drift: 1, dim: 0.6, beat: pulse(t) }), [214, 200], 0.36, toScreen(c, ...G), 264, 158, 88);
    inset(v, 2 * BEAT, e, brain().draw(t, { path: 1, flood: 1, dim: 0.55, beat: pulse(t) }), [NAC[0] + 10, NAC[1] - 20], 0.6, toScreen(c, ...G), 16, 262, 88); inset(v, 3 * BEAT, e, net().draw(t * 1.6, { tune: 0, beat: pulse(t) }), [220, 330], 0.28, toScreen(c, ...G), 16, 158, 88);
    event(v, 0.1, e, 'STILL ON LINE ONE', ...toScreen(c, ...G), 60, 112, P.vein[4], 'EVERY SIGNAL AT FULL VOLUME'); event(v, 7.9 * BEAT, z, 'NOTHING WENT IN', ...toScreen(c, ...spots.book), 60, 112, P.ice);
  }
}
function pillShot(t, opt) {
  const u = t - PILL, sip = smooth(1.0, 1.7, u), gone = smooth(2.1, 2.3, u), p = { page: 0, dawn: 1, noon: 0.45, hour: 8, beat: pulse(t) * 0.2, glass: 1, capsule: 1 - gone, sip: sip * (1 - 0.25 * smooth(2.5, 3.0, u)), slump: 0.3, face: 'rest' }, m = room().point({ ...p, sip: 1 }, -90, 74), c = cam([[PILL - W, 220, 400, 0.96], [PILL + 1.0, 214, 392, 1.1], [PILL + 2.0, m[0], m[1] + 10, 2.3], [GUT - 0.5, m[0], m[1] + 16, 2.5], [GUT, m[0] - 20, m[1] + 60, 5]], t);
  project(room().draw(t, p), c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  stamp(t, PILL, '8 AM', 'fast'); const r = room().point(p, -96, 74), hand = sip > 0.8 ? r : [lerp(304, r[0], sip), lerp(474, r[1], sip)];
  event(u, 0.2, GUT - PILL - W, 'LISDEXAMFETAMINE', ...toScreen(c, hand[0] + 4, hand[1] - 4), 60, 112, MINT, 'TAKEN AS PRESCRIBED');
}
function gutShot(t, opt) {
  const u = t - GUT, k = smooth(0.1, 1.5, u), pts = [[220, 96], [221, 150], [226, 215], [240, 252], [218, 280]], f = k * (pts.length - 1), i = Math.min(pts.length - 2, Math.floor(f)), q = [lerp(pts[i][0], pts[i + 1][0], f - i), lerp(pts[i][1], pts[i + 1][1], f - i)], c = cam([[GUT - W, 220, 130, 2.2], [GUT + 1.5, 220, 270, 2.0], [BLOOD - 0.5, 220, 284, 2.5], [BLOOD, 218, 284, 9]], t), A = (x, y) => toScreen(c, x, y), b = body().draw(t, { beat: pulse(t), phase: t }), open = smooth(1.5, 1.9, u);
  b.glow(q[0], q[1], 16, MINT, 0.8 * (1 - open), 4); if (open < 1) capsuleAt(b, q[0], q[1], 0.7, 1 - open);
  if (open > 0) for (let j = 0; j < 46; j++) { const a = j * 2.4, d = open * (6 + (j % 9) * 3.2), x = 218 + Math.cos(a) * d * 1.2, y = 284 + Math.sin(a) * d * 0.8; b.glow(x, y, 5, MINT, 0.5, 2); b.rect(Math.round(x), Math.round(y), 2, 2, DEX[3]); }
  project(b, c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  motes(t, P.vein[4], smooth(0, 0.6, u)); stamp(t, PILL, '8 AM', 'fast'); place(t, GUT + 0.1, 'SMALL INTESTINE'); event(u, 0.3, BLOOD - GUT - W, 'NOT ACTIVE YET', ...A(...q), 60, 118, MINT, 'ABSORBED INTO THE BLOOD FIRST');
}
function bloodShot(t, opt) {
  const u = t - BLOOD, m = blood().mol(0, u + 0.35), c = cam([[BLOOD - W, 220, 372, 0.92], [BLOOD + 1.6, 222, 372, 1.25], [BLOOD + 3.2, 222, 380, 1.16], [SYN, 220, 380, 1.0]], t), A = (p) => toScreen(c, ...p);
  project(blood().draw(t, u + 0.35, { beat: pulse(t) }), c, t, { ...opt, sway: 1 }); if (opt.x1 !== undefined) return;
  motes(t, P.vein[4], smooth(0, 0.6, u)); stamp(t, BLOOD, '1 HOUR', 'fast'); place(t, BLOOD + 0.1, 'BLOODSTREAM'); tag(u, 0.4, 1.9, 'RED BLOOD CELL', A([CELL[0] - 120, CELL[1] + 70]), 'l', 510); tag(u, 0.8, 1.9, 'ENZYME', A([CUT[0] + 96, CUT[1]]), 'r', 500);
  if (m) event(u, 0.2, 1.95, 'AN ENZYME CUTS IT', ...A(m.at), 60, 118, P.amber, 'THE LYSINE HALF COMES OFF');
  const live = [2, 1].map((i) => blood().mol(i, u + 0.35)).find((x) => x && x.split > 0.9 && x.k < 1.7) || m; event(u, 2.05, SYN - BLOOD - W, 'DEXAMFETAMINE', ...A([live.dex[0] + 13, live.dex[1]]), 60, 118, MINT, 'NOW IT CAN WORK'); if (m) tag(u, 2.4, 3.6, 'LYSINE', A([m.lys[0] - 17, m.lys[1]]), 'l', 500);
}
let synT = SYN - 1.0;
const synEv = (t) => ({ rate: lerp(4, 95, smooth(SYN + 1.6, SYN + 2.6, t)), coke: t > SYN - 0.1 ? t - SYN - 0.55 : -1, leave: 0 });
function synShot(t, opt) {
  const syn = get('syn', () => makeSynapse({ drug: DEX })), u = t - SYN; while (synT < t) { syn.step(synT, 1 / FPS, synEv(synT)); synT += 1 / FPS; }
  const c = cam([[SYN - W, 220, 376, 1], [SYN + 2.2, 220, 400, 1.2], [CLEAR, 220, 420, 1.3]], t), A = (x, y) => toScreen(c, x, y), z = CLEAR - SYN - W;
  project(syn.draw(t, synEv(t)), c, t, { sway: 2, ...opt }); if (opt.x1 !== undefined) return;
  motes(t, P.axon[5], smooth(0, 0.6, u)); stamp(t, SYN, '2 HOURS', 'fast'); place(t, SYN + 0.1, 'PREFRONTAL CORTEX');
  event(u, 0.25, 2.3, 'DEXAMFETAMINE', ...A(syn.DATS[1], 392), 60, 118, MINT, 'HOLDS THE TRANSPORTERS BACK'); tag(u, 0.9, 2.3, 'TRANSPORTER', A(syn.DATS[2], 372), 'r', 480); tag(u, 0.6, 2.3, 'EMPTY RECEPTOR', A(180, 455), 'l', 500);
  event(u, 2.45, z, 'DOPAMINE RISES', ...A(220, 418), 60, 118, P.amber, 'ENOUGH CROSSES THE GAP AT LAST'); tag(u, 2.9, z, 'RECEPTORS FILL', A(260, 455), 'r', 480);
}
function clearShot(t, opt) {
  const u = t - CLEAR, z = BACK - CLEAR - W, c = cam([[CLEAR - W, 220, 370, 1], [BACK, 220, 372, 1.18]], t), A = (p) => toScreen(c, ...p), N = net();
  project(N.draw(t, { tune: smooth(0.5, 3.4, u), beat: pulse(t) }), c, t, { ...opt, sway: 1.5 }); if (opt.x1 !== undefined) return;
  motes(t, P.axon[5], smooth(0, 0.6, u)); stamp(t, SYN, '2 HOURS', 'fast'); place(t, CLEAR + 0.1, 'PREFRONTAL CORTEX');
  event(u, 0.25, 2.0, 'NORADRENALINE', ...A(N.CHAIN[2]), 60, 118, P.amber, 'TURNS THE SIGNAL UP'); event(u, 2.05, 3.75, 'DOPAMINE', ...A(N.CROWD[1]), 40, 118, ROSE, 'TURNS THE NOISE DOWN'); event(u, 3.8, z, 'THE THOUGHT HOLDS', ...A(N.CHAIN[4]), 60, 118, MINT, 'ALL THE WAY TO THE END');
}
function backShot(t, opt) {
  const u = t - BACK, at = [0, 2 * BAR, 3.75 * BAR, 5 * BAR], i = u < at[1] ? 0 : u < at[2] ? 1 : 2, v = u - Math.max(0, at[i]), L = at[i + 1] - at[i], buzz = i === 1 ? smooth(0.15, 0.3, v) * (1 - smooth(1.9, 2.4, v)) : 0, glance = i === 1 ? smooth(0.4, 0.7, v) * (1 - smooth(1.2, 1.6, v)) : 0;
  const p = { page: t / BEAT, dawn: 1, noon: 1, beat: pulse(t) * 0.3, hour: 10 + u / 40, phone: buzz, look: glance, tilt: 0.02 * Math.sin(t * 1.6) + 0.1 * glance, slump: 0, face: i === 2 ? 'smile' : 'rest', glass: 1 };
  const c = cam([[[BACK - W, 214, 390, 0.96], [BACK + at[1], 214, 392, 1.16]], [[BACK + at[1], 246, 410, 1.02], [BACK + at[2], 256, 412, 1.16]], [[BACK + at[2], 226, 470, 0.96], [END, 232, 500, 1.1]]][i], t);
  project(room().draw(t, p), c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  stamp(t, BACK, '10 AM', 'fast'); const H = toScreen(c, ...room().point(p, 10, -60)), z = i === 2 ? L - W : L;
  if (i === 0) { inset(v, 0.25, z, net().draw(t, { tune: 1, beat: pulse(t) }), [220, 330], 0.3, H, 240, 160); event(v, 0.2, z, 'LINE TWO', ...toScreen(c, ...spots.book), 14, 112, P.amber, 'SAME PAGE BUT THIS TIME IT STAYS'); }
  if (i === 1) { inset(v, 0.5, z, brain().draw(t, { path: 1, flood: 0.45, task: 1, dim: 0.55, beat: pulse(t) }), [NAC[0] + 10, NAC[1] - 20], 0.7, H, 240, 160); event(v, 0.15, z, 'THE PHONE CAN WAIT', ...toScreen(c, spots.phone[0], spots.phone[1] - 22), 14, 112, P.ice, 'THE PAGE FEELS WORTH IT NOW'); }
  if (i === 2) { inset(v, 0.1, z, body().draw(t, { beat: pulse(t) * 0.4, phase: t }), [220, 470], 0.36, toScreen(c, ...spots.knee), 240, 160); event(v, 0.05, z, 'THE LEG IS STILL', ...toScreen(c, ...spots.knee), 14, 112, TEAL, 'NO MORE FIGHTING TO FOCUS'); }
}
function endShot(t, opt) {
  const u = t - END, dusk = smooth(0.1, 1.5, u), end = smooth(DUR - 0.8, DUR - 0.1, t), slump = smooth(2.6, 3.4, u) * (1 - end), p = { page: 2, dawn: 1 - dusk, noon: 1 - smooth(0, 0.9, u), beat: pulse(t) * 0.3, hour: end > 0.5 ? 23 : lerp(17, 22, smooth(0, 1.5, u)), slump: Math.max(slump, end), face: u > 0.4 && u < 3 ? 'smile' : 'rest', ...toCover(1, 0) };
  const c = lean(cam([[END - W, 232, 420, 1.06], [END + 3, 224, 392, 1.0], [DUR - 0.8, 220, 390, 0.94], [DUR, 220, 390, 0.92]], t));
  project(room().draw(card.shift ? t - DUR - card.shift : t, p), c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  if (t < DUR - 0.7) stamp(t, END, '10 PM', 'fast'); const H = toScreen(c, ...room().point(p, 10, -60));
  event(u, 0.2, 2.3, 'LAST PAGE DONE', ...toScreen(c, ...spots.book), 14, 112, P.amber, 'READY FOR THE EXAM');
  if (u > 2.4 && t < DUR - 0.65) inset(u, 2.4, DUR - END - 0.65, net().draw(t, { tune: 1 - smooth(2.8, 4.4, u), beat: pulse(t) }), [220, 330], 0.3, H, 240, 160);
  event(u, 2.4, DUR - END - 0.6, 'IT WEARS OFF', ...H, 14, 112, MINT, 'THE NOISE COMES BACK BY NIGHT');
}

const SHOTS = [[0, deskShot], [BRAIN, brainShot], [NET, netShot], [BUZZ, buzzShot], [REWARD, rewardShot], [FALL, fallShot], [PILL, pillShot], [GUT, gutShot], [BLOOD, bloodShot], [SYN, synShot], [CLEAR, clearShot], [BACK, backShot], [END, endShot]];
const PUNCH = [[0, 0.015, 0.006], [BRAIN, 0.085, 0.024], [NET, 0.12, 0.036], [BUZZ, 0.03, 0.014], [REWARD, 0.11, 0.034], [FALL, 0.03, 0.03], [FALL + 14 * BEAT, 0.1, 0.05], [FALL + 20.8 * BEAT, 0, 0], [PILL, 0.01, 0.006], [GUT, 0.06, 0.02], [BLOOD, 0.08, 0.024], [SYN, 0.1, 0.03], [CLEAR, 0.13, 0.04], [BACK, 0.03, 0.016], [END, 0.015, 0.008]]; // bulge, camera
export { DUR };
export function frame(t) {
  const [, bulge, pump] = PUNCH.findLast(([at]) => Math.max(t, 0) >= at); rig.bulge = bulge * pulse(t); rig.pump = pump * pulse(t);
  let i = SHOTS.length - 1; while (i && t < SHOTS[i][0]) i--; SHOTS[i][1](t, {});
  if (i < SHOTS.length - 1) { const [at, next] = SHOTS[i + 1]; if (t > at - W) wipe(smooth(at - W, at, t), (o) => next(t, o)); }
}
if (process.argv[1]?.endsWith('adhd.mjs')) await run(frame, DUR, process.argv.slice(2));
