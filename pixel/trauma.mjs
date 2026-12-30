// Trauma: one night on the road, how it is stored, what a sound does three months later, and how the alarm learns to quieten.
import { BEAT, Buf, sprite, oval, ball, path, noise, ramp, clamp, lerp, smooth, TAU } from './lib.mjs';
import { P } from './palette.mjs';
import { makeCar } from './car.mjs';
import { makeKitchen, spots } from './kitchen.mjs';
import { makeFear, SPOT, at as inHead } from './fear.mjs';
import { makeEye } from './eye.mjs';
import { makeSynapse } from './synapse.mjs';
import { makeBody } from './body.mjs';
import { makeHeart } from './heart.mjs';
import { makeHippo } from './flesh.mjs';
import { FPS, card, lean, rig, place, motes, cam, toScreen, project, wipe, stamp, event, tag, brackets, inset, run } from './stage.mjs';

const BAR = 4 * BEAT, DUR = 40 * BAR, W = 0.33, RED = [255, 96, 72], TEAL = [60, 210, 170], ICE = [120, 206, 255], GOLD = P.amber, GREEN = [130, 236, 120], PINK = [255, 130, 200];
const [EYE, B1, BODY, HEART, B2, SYN, B25, HIP, KIT, B3, STARTLE, CHEST, FLASH, NIGHT, B4, CALM, DRIVE] = [3, 4.5, 8, 10.5, 12, 13.5, 16.5, 17.75, 20, 22, 24.5, 26.5, 28.5, 30.5, 32.5, 35.5, 37.5].map((b) => b * BAR);
const STOP = 2.1 * BAR, SQUEAL = KIT + BAR + 0.1, AGAIN = CALM + 1.0;
export const CUES = { EYE, B1, BODY, HEART, B2, SYN, B25, HIP, KIT, B3, STARTLE, CHEST, FLASH, NIGHT, B4, CALM, DRIVE, STOP, SQUEAL, AGAIN, DUR };
const pulse = (t) => Math.exp(-7 * ((((t % BEAT) + BEAT) % BEAT) / BEAT)), thump = (t) => { const f = (t % BEAT) / BEAT; return Math.exp(-(((f - 0.08) / 0.09) ** 2)) + 0.45 * Math.exp(-(((f - 0.42) / 0.09) ** 2)); };
const made = {}, get = (k, f) => (made[k] ??= f());
const car = () => get('car', makeCar), room = () => get('room', makeKitchen), fear = () => get('fear', makeFear), body = () => get('body', makeBody), heart = () => get('heart', makeHeart);
const hip = () => get('hip', () => { const h = makeHippo(), o = new Buf(420, 720); return { draw(t, a) { const s = h.draw(t, a); for (let y = 0; y < 420; y++) for (let x = 0; x < 720; x++) { const i = (y * 720 + x) * 3, k = (x * 420 + y) * 3; o.d[k] = s.d[i]; o.d[k + 1] = s.d[i + 1]; o.d[k + 2] = s.d[i + 2]; } return o; } }; });
const shards = () => get('shards', () => { const b = new Buf(440, 740); b.copy(car().draw(STOP, { road: STOP, rt: STOP, beam: 0.8, brace: 1, face: 'talk', wide: 1 })); return b; });

function roadShot(t, opt) {
  const s = Math.min(t, STOP), hit = t >= STOP, u = t - STOP, o = { road: s, rt: s, beam: smooth(1.15 * BAR, STOP, s) ** 1.6, brace: smooth(STOP - 0.3, STOP, s), face: t > STOP - 0.22 ? 'talk' : 'rest', wide: t > STOP - 0.3, beat: pulse(t), sway: 0.008 * Math.sin(s * 5.3) + (s > STOP - 0.5 ? 0.02 * Math.sin(s * 30) : 0), flash: hit ? 0.8 * Math.exp(-u * 7) : 0 };
  if (card.k > 0) Object.assign(o, { beam: Math.max(o.beam, 0.86 * card.k), brace: card.k, wide: card.k > 0.5, sway: o.sway * (1 - card.k) });
  const src = car().draw(s, o), e = car().point(-74, -40), c = lean(cam([[0, 214, 400, 0.88], [STOP, 214, 396, 1.02], [EYE - 0.55, 230, 380, 1.2], [EYE, e[0], e[1], 8]], t)); card.paint?.(src, car(), t);
  project(src, c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined || t < 0) return;
  if (!hit) { stamp(t, 0, '9 PM', 'pause'); event(t, 0.25, 2.1, 'ALMOST HOME', ...toScreen(c, 280, 330), 24, 112, P.amber, 'THE ROAD SHE TAKES EVERY DAY'); event(t, 2.25, STOP, 'HEADLIGHTS', ...toScreen(c, 60, 380), 24, 112, RED, 'WRONG SIDE OF THE ROAD'); }
  else { stamp(t, STOP, '0.1 SECONDS', 'slow'); if (u > 0.35) brackets(...toScreen(c, ...e), lerp(60, 26, smooth(0.35, 0.6, u)) * (1 + 5 * smooth(EYE - STOP - 0.45, EYE - STOP, u))); }
}
function eyeShot(t, opt) {
  const u = t - EYE, eye = get('eye', () => makeEye({ iris: ['#10261c', '#27503a', '#4a8458', '#86b878', '#c4deA0', '#f4ffe0'], brow: [[92, 62, 44], [150, 108, 70], [116, 80, 54]], glitter: false, beams: true })), c = cam([[EYE - W, 220, 372, 1], [B1 - 0.5, 220, 372, 1.1], [B1, 219, 358, 3.4]], t), A = (a) => toScreen(c, ...eye.pupil(...a)), wide = smooth(0.2, 0.9, u);
  project(eye.draw(t * 0.35, { pupil: 0.05 + 0.95 * wide, red: 0.3, beat: pulse(t) }), c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  stamp(t, STOP, '0.1 SECONDS', 'slow'); place(t, EYE + 0.1, 'THE EYE'); tag(u, 0.3, 2.2, 'IRIS', A([66, 0.6]), 'r', 480); tag(u, 0.45, 2.2, 'PUPIL', A([14, 2.4]), 'l', 480);
  event(u, 0.35, B1 - EYE - W, 'PUPIL SNAPS OPEN', ...A([20, -1.2]), 50, 118, P.ice, 'TO TAKE IN EVERYTHING AT ONCE');
}
function alarmShot(t, opt) {
  const u = t - B1, z = BODY - B1 - W, c = cam([[B1 - W, 214, 340, 0.92], [B1 + 1.7, 214, 340, 1.0], [B1 + 2.6, 200, 356, 1.45], [B1 + 3.7, 204, 350, 1.4], [B1 + 4.5, 214, 330, 1.12], [BODY - 0.7, 214, 330, 1.05], [BODY, 214, 400, 0.88]], t), A = (p) => toScreen(c, ...p);
  project(fear().draw(t, { see: smooth(0.1, 0.8, u), hear: smooth(0.3, 1.0, u), fast: smooth(1.3, 1.8, u), slow: smooth(1.7, 3.4, u), alarm: smooth(1.75, 2.1, u), down: smooth(2.8, 4.2, u), wake: smooth(3.6, 4.5, u), dim: 0.35 + 0.4 * smooth(1.6, 2.2, u), beat: pulse(t) }), c, t, { ...opt, sway: 1 }); if (opt.x1 !== undefined) return;
  motes(t, P.pink[4], smooth(0, 0.6, u)); stamp(t, STOP, '0.1 SECONDS', 'slow'); place(t, B1 + 0.1, 'INSIDE THE BRAIN');
  event(u, 0.2, 1.75, 'SIGHT AND SOUND', ...A(inHead(250, 250)), 50, 118, P.ice, 'RACE IN TOGETHER'); tag(u, 0.35, 1.75, 'EYE', A(SPOT.eye), 'l', 480); tag(u, 0.5, 1.75, 'INNER EAR', A(SPOT.ear), 'r', 500); tag(u, 0.65, 1.75, 'THALAMUS', A(SPOT.thalamus), 'r', 170); tag(u, 0.85, 1.75, 'CEREBRAL CORTEX', A(inHead(250, 100)), 'l', 170);
  event(u, 1.9, 3.6, 'AMYGDALA', ...A(SPOT.amygdala), 50, 118, RED, 'RINGS BEFORE SHE KNOWS WHY'); tag(u, 2.4, 3.6, 'VISUAL CORTEX', A(inHead(470, 184)), 'r', 170); tag(u, 2.7, 3.6, 'HIPPOCAMPUS', A(SPOT.hippocampus), 'r', 500);
  event(u, 3.75, z - 0.35, 'NORADRENALINE', ...A(inHead(414, 270)), 50, 118, ICE, 'FLOODS THE WHOLE BRAIN'); tag(u, 4.1, z - 0.35, 'LOCUS COERULEUS', A(SPOT.lc), 'r', 500); tag(u, 4.3, z - 0.35, 'HYPOTHALAMUS', A(SPOT.hypothalamus), 'l', 500);
}
const GLU = ramp('#0f4a1c', '#1f8f3a', '#4fd65a', '#b0ff9a', '#f4ffe8'), NA = sprite(13, 13, ball(5), ramp('#12305a', '#2f7fc4', '#6fd0ff', '#b8ecff', '#f0fcff'), { base: 0.6, gain: 0.7 });
let synT = SYN - 1.4;
function synShot(t, opt) {
  const syn = get('syn', () => makeSynapse({ mol: GLU, hue: [110, 240, 90], pumps: false })), rise = (q) => smooth(2.3, 4.0, q - SYN), ev = (q) => ({ rate: lerp(90, 260, rise(q)), coke: -1, lost: 5, rise: rise(q) }), u = t - SYN, z = B25 - SYN - W;
  while (synT < t) { syn.step(synT, 1 / FPS, ev(synT)); synT += 1 / FPS; }
  const c = cam([[SYN - W, 220, 376, 1], [SYN + 2.2, 220, 400, 1.08], [SYN + 3.4, 220, 450, 1.3], [B25, 220, 440, 1.36]], t), A = (x, y) => toScreen(c, x, y), src = syn.draw(t, ev(t));
  let lead = [60, 430]; for (let i = 0; i < 24; i++) { const side = i & 1 ? 1 : -1, k = ((t - SYN) * 0.42 + noise(i, 3)) % 1, dock = i % 3 === 0 && u > 0.9, x = dock ? 220 + side * (150 - i * 4) : 220 + side * lerp(236, 20, k), y = dock ? syn.spineTop(220 + side * (150 - i * 4)) - 12 : 428 + 14 * Math.sin(k * 9 + i); if (i === 9) lead = [x, y]; src.glow(x, y, 15, [70, 160, 255], 0.55, 3); src.blit(NA, x, y); }
  project(src, c, t, { sway: 2, ...opt }); if (opt.x1 !== undefined) return;
  motes(t, P.axon[5], smooth(0, 0.6, u)); stamp(t, B2, 'THAT NIGHT', 'fast'); place(t, SYN + 0.1, 'AMYGDALA SYNAPSE');
  event(u, 0.25, 2.2, 'GLUTAMATE', ...A(syn.SITE[1], 398), 50, 118, GREEN, 'CARRIES THE LIGHTS AND THE BRAKES'); tag(u, 0.6, 2.2, 'AXON TERMINAL', A(82, 205), 'l', 200); tag(u, 0.8, 2.2, 'NORADRENALINE', A(...lead), 'r', 330); tag(u, 1.0, 2.2, 'RECEPTOR', A(syn.RECS[5], 455), 'r', 500); tag(u, 1.2, 2.2, 'DENDRITIC SPINE', A(170, 560), 'l', 530);
  const k = syn.risen(4, ev(t)); event(u, 2.4, z, 'MORE RECEPTORS', ...A(syn.RECS[4], syn.spineTop(220) + 62 * (1 - k)), 50, 118, PINK, 'THIS CONNECTION IS NOW LOUDER'); tag(u, 3.2, z, 'NEW RECEPTOR', A(syn.RECS[7], syn.spineTop(syn.RECS[7]) + 62 * (1 - syn.risen(7, ev(t)))), 'r', 520);
}
const KID = sprite(19, 27, (x, y) => { const q = 1 - (x / 7) ** 2 - (y / 11) ** 2, n = Math.hypot(x - 7, y) < 3.6; return q > 0 && !n ? Math.sqrt(q) : 0; }, P.organ, { base: 0.62, gain: 1.6 }), ADR = sprite(17, 11, (x, y) => { const q = 1 - (Math.abs(x) + Math.abs(y + 1) * 1.7) / 8; return q > 0 ? q * 1.2 : 0; }, P.fat, { base: 0.6, gain: 1.2 });
const RIVER = [[[202, 232], [212, 226], [213, 206], [214, 190], [228, 196], [226, 170], [222, 150], [210, 100], [214, 66]], [[238, 232], [214, 226], [213, 200], [226, 190], [229, 230], [224, 294], [202, 330], [199, 400], [193, 470], [196, 590]], [[202, 232], [213, 222], [214, 192], [226, 188], [229, 230], [224, 294], [240, 324], [241, 400], [247, 470], [243, 590]], [[238, 232], [214, 220], [226, 186], [232, 160], [252, 146], [270, 156], [290, 236], [302, 310]], [[202, 232], [214, 200], [226, 186], [222, 160], [196, 146], [170, 156], [150, 236], [138, 310]]].map(path);
function bodyDraw(t, go) { // the glass body with kidneys and adrenal glands added, and adrenaline riding the blood
  const b = body().draw(t, { beat: thump(t), phase: t * 1.6, nerves: smooth(0, 0.35, go) * 0.95 }), sh = (y) => Math.sin(t * 1.7) * 3.2 * clamp((640 - y) / 640) + 0.8 * Math.sin(y * 0.02 + t * 2.4), g = smooth(0.2, 0.5, go);
  for (const s of [-1, 1]) { const x = 220 + s * 19 + sh(248); b.blit(KID, x, 250, { flip: s > 0, a: 0.95 }); if (g > 0) b.glow(x - s, 235, 16 + 12 * thump(t), [255, 130, 50], 0.8 * g, 4); b.blit(ADR, x - s, 235 - 2 * thump(t) * g, { to: [255, 240, 190], lit: g * 0.6 * thump(t) }); }
  if (go > 0.3) for (let i = 0; i < 150; i++) { const k = ((t - BODY) * 0.62 + noise(i, 7) * 1.0) % 1; if (k > (go - 0.3) * 1.8) continue; const [x, y] = RIVER[i % 5](k), X = x + sh(y) + (noise(i, 2) - 0.5) * 5, Y = y + (noise(i, 5) - 0.5) * 5; b.glow(X, Y, 6, [255, 110, 40], 0.5, 2); b.rect(Math.round(X) - 1, Math.round(Y) - 1, 2, 2, [255, 226, 170]); }
  return b;
}
function bodyShot(t, opt) {
  const u = t - BODY, c = cam([[BODY - W, 220, 90, 3], [BODY + 1.1, 220, 300, 1.05], [BODY + 2.6, 220, 330, 0.96], [HEART - 0.9, 222, 320, 1.0], [HEART, 226, 192, 7]], t), A = (x, y) => toScreen(c, x, y), z = HEART - BODY - W;
  project(bodyDraw(t, clamp(u / 2.6)), c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  motes(t, P.vein[4], smooth(0, 0.6, u)); stamp(t, BODY, '1 SECOND', 'slow'); place(t, BODY + 0.1, 'WHOLE BODY');
  event(u, 0.95, z - 0.4, 'ADRENAL GLANDS', ...A(240, 235), 40, 118, GOLD, 'POUR ADRENALINE INTO THE BLOOD'); tag(u, 1.3, z - 0.4, 'KIDNEY', A(199, 252), 'l', 330); tag(u, 1.6, z - 0.4, 'LUNGS OPEN WIDER', A(252, 190), 'r', 196); tag(u, 1.9, z - 0.4, 'DIGESTION PAUSES', A(236, 290), 'r', 400); tag(u, 2.2, z - 0.4, 'LEGS READY TO RUN', A(194, 420), 'l', 480); tag(u, 0.4, 1.3, 'SPINAL CORD', A(220, 160), 'l', 240);
}
function heartShot(t, opt) {
  const u = t - HEART, z = B2 - HEART - W, c = cam([[HEART - W, 222, 400, 1.0], [B2, 224, 420, 1.12]], t), A = (x, y) => toScreen(c, x, y);
  project(heart().draw(t, { beat: thump(t) }), c, t, { ...opt, sway: 1 }); if (opt.x1 !== undefined) return;
  motes(t, P.wall[3], smooth(0, 0.6, u)); stamp(t, BODY, '1 SECOND', 'slow'); place(t, HEART + 0.1, 'THE HEART');
  event(u, 0.15, z, 'HEART POUNDS', ...A(240, 460), 50, 118, RED, 'BLOOD RUSHES TO THE MUSCLES'); tag(u, 0.35, z, 'AORTA', A(190, 230), 'l', 190); tag(u, 0.5, z, 'LEFT VENTRICLE', A(318, 500), 'r', 500); tag(u, 0.65, z, 'CORONARY ARTERY', A(157, 430), 'l', 520);
}
function fileShot(t, opt) {
  const two = t > B25 - W, a = two ? B25 : B2, end = two ? HIP : SYN, u = t - a, z = end - a - W, goal = two ? SPOT.hippocampus : SPOT.amygdala, c = cam([[a - W, 214, 340, 0.92], [end - 0.85, 214, 344, 1.12], [end, ...goal, 8]], t), A = (p) => toScreen(c, ...p);
  project(fear().draw(t, { alarm: 1, wake: two ? 0.6 : 1, back: two ? smooth(0.5, 1.1, u) : 0, hip: two ? smooth(0.1, 0.6, u) : 0.15, dim: 0.7, beat: pulse(t) }), c, t, { ...opt, sway: 1 }); if (opt.x1 !== undefined) return;
  motes(t, P.pink[4], smooth(0, 0.6, u)); stamp(t, B2, 'THAT NIGHT', 'fast'); place(t, a + 0.1, 'INSIDE THE BRAIN');
  if (two) { event(u, 0.15, z - 0.2, 'HIPPOCAMPUS', ...A(SPOT.hippocampus), 50, 118, GOLD, 'NORMALLY FILES WHERE AND WHEN'); tag(u, 0.4, z - 0.2, 'AMYGDALA', A(SPOT.amygdala), 'l', 500); }
  else { event(u, 0.2, z - 0.3, 'AMYGDALA', ...A(SPOT.amygdala), 50, 118, RED, 'BURNS THE MOMENT IN'); tag(u, 0.6, z - 0.3, 'NORADRENALINE', A(inHead(414, 270)), 'r', 170); tag(u, 0.9, z - 0.3, 'BRAINSTEM', A(SPOT.lc), 'r', 500); }
}
function hipShot(t, opt) {
  const u = t - HIP, z = KIT - HIP - W, br = smooth(1.2, 2.2, u), c = cam([[HIP - W, 214, 340, 1.02], [KIT, 224, 372, 1.2]], t, 420, 720), A = (x, y) => toScreen(c, x, y);
  project(hip().draw(t, { keep: 0.9 * (1 - br) * smooth(0, 0.6, u), pace: 0.45, run: 1 - 0.75 * br }), c, t, { ...opt, sway: 1.5 }); if (opt.x1 !== undefined) return;
  motes(t, P.axon[5], smooth(0, 0.6, u)); stamp(t, B2, 'THAT NIGHT', 'fast'); place(t, HIP + 0.1, 'HIPPOCAMPUS');
  tag(u, 0.2, 1.5, 'CA1 CELLS', A(356, 470), 'r', 480); tag(u, 0.35, 1.5, 'CA3 CELLS', A(190, 222), 'l', 180); tag(u, 0.5, 1.5, 'DENTATE GYRUS', A(272, 420), 'l', 440);
  event(u, 0.2, 1.5, 'TOO MUCH STRESS', ...A(220, 300), 50, 118, RED, 'THE FILE NEVER COMES TOGETHER');
  event(u, 1.65, z, 'ONLY PIECES ARE KEPT', ...A(230, 330), 50, 118, GOLD, 'WITH NO CLEAR TIME OR PLACE');
  const w = (i) => 5 * Math.sin(t * 1.7 + i * 2), s = shards(); inset(u, 1.75, z, s, [38, 356], 0.9, A(222, 190), 24 + w(0), 190 + w(1), 92); inset(u, 2.1, z, s, [190, 262], 1.5, A(300, 330), 246 + w(2), 290 + w(3), 86); inset(u, 2.45, z, s, [128, 470], 0.9, A(200, 440), 46 + w(4), 420 + w(5), 96);
  tag(u, 1.95, z, 'THE LIGHTS', [70, 240], 'l', 290); tag(u, 2.3, z, 'A SMELL OF PINE', [290, 336], 'r', 386); tag(u, 2.65, z, 'GRIPPING THE WHEEL', [94, 470], 'l', 526);
}
const HP = (c, x, y) => toScreen(c, ...room().point(x, y));
function kitchenShot(t, opt) {
  const u = t - KIT, sq = t >= SQUEAL, o = { car: clamp((t - SQUEAL + 0.75) / 1.5) * 0.36, hour: 8.1, face: 'rest', wide: sq, look: sq ? -0.05 : 0, beat: pulse(t) }, src = room().draw(t, o), e = room().point(-20, -60), c = cam([[KIT - W, 220, 420, 0.88], [SQUEAL, 214, 410, 1.0], [B3 - 0.7, 210, 390, 1.08], [B3, e[0], e[1], 7]], t);
  project(src, c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  stamp(t, KIT, '3 MONTHS LATER', 'fast'); event(u, 0.35, SQUEAL - KIT - 0.05, 'CAR KEYS', ...toScreen(c, ...spots.keys), 24, 112, P.ice, 'NOT TOUCHED SINCE');
  event(t, SQUEAL, B3 - 0.62, 'BRAKES SQUEAL', ...toScreen(c, lerp(-40, 260, o.car), 392), 24, 112, RED, 'SOMEWHERE DOWN THE STREET'); if (t > B3 - 0.62) brackets(...toScreen(c, ...e), 44 * (1 + 4 * smooth(B3 - 0.45, B3, t)));
}
function againShot(t, opt) {
  const u = t - B3, z = STARTLE - B3 - W, c = cam([[B3 - W, 214, 340, 0.92], [B3 + 1.4, 200, 350, 1.3], [B3 + 3, 188, 340, 1.4], [STARTLE, 214, 350, 1.3]], t), A = (p) => toScreen(c, ...p);
  project(fear().draw(t, { hear: smooth(0, 0.4, u), fast: smooth(0.35, 0.6, u), alarm: smooth(0.5, 0.7, u), down: smooth(1.0, 2.0, u), brake: smooth(1.4, 2.0, u), fail: 0.92, hip: 0.25 + 0.25 * smooth(3, 3.4, u) * (0.5 + 0.5 * Math.sin(t * 21)), dim: 0.7, beat: pulse(t) }), c, t, { ...opt, sway: 1 }); if (opt.x1 !== undefined) return;
  motes(t, P.pink[4], smooth(0, 0.6, u)); stamp(t, B3, '0.1 SECONDS', 'slow'); place(t, B3 + 0.1, 'INSIDE THE BRAIN');
  event(u, 0.35, 1.5, 'AMYGDALA', ...A(SPOT.amygdala), 50, 118, RED, 'KNOWS THAT SOUND'); tag(u, 0.55, 1.5, 'INNER EAR', A(SPOT.ear), 'r', 500); tag(u, 0.7, 1.5, 'THALAMUS', A(SPOT.thalamus), 'r', 180);
  event(u, 1.65, 3.0, 'PREFRONTAL CORTEX', ...A(SPOT.vmpfc), 50, 118, TEAL, 'TOO QUIET TO CALL IT OFF');
  event(u, 3.1, z, 'HIPPOCAMPUS', ...A(SPOT.hippocampus), 50, 118, GOLD, 'CANNOT SAY THAT WAS THEN');
}
function reactShot(t, opt) {
  const i = t < CHEST ? 0 : t < FLASH ? 1 : 2, a = [STARTLE, CHEST, FLASH][i], u = t - a, z = i === 2 ? NIGHT - FLASH - W : 2 * BAR, w = STARTLE - W, since = t - STARTLE;
  const o = { hour: 8.1, mug: 'air', fall: Math.max(0, since - 0.05), wide: 1, beat: pulse(t), face: i === 1 ? 'talk' : since > 0.1 ? 'talk' : 'rest', act: i ? 'chest' : 'startle', k: i === 0 ? smooth(0, 0.16, since) * (1 - 0.25 * smooth(0.5, 1.5, since)) : i === 1 ? smooth(0, 0.35, u) : 1, breath: 9, gasp: 1.3, flash: i === 2 ? smooth(0.15, 1.1, u) : 0 };
  if (since < 0.05) { o.mug = 'hand'; o.fall = -1; } const src = room().draw(t, o), c = cam([[[w, 214, 430, 0.96], [CHEST, 210, 420, 1.04]], [[CHEST, 226, 380, 1.18], [FLASH, 228, 372, 1.28]], [[FLASH, 212, 420, 1.0], [NIGHT, 200, 400, 1.12]]][i], t);
  project(src, c, t, { ...opt, sway: i === 2 ? 1.5 : 0 }); if (opt.x1 !== undefined) return;
  stamp(t, STARTLE, '3 MONTHS LATER', 'fast');
  if (i === 0) { inset(u, 0.5, z, fear().draw(t, { hear: 1, fast: 1, alarm: 1, down: 1, dim: 0.7, beat: pulse(t) }), [214, 372], 0.62, HP(c, 0, -70), 14, 172); event(u, 0.15, z, 'STARTLE', ...HP(c, -90, 60), 14, 112, RED, 'HER BODY MOVES BEFORE SHE THINKS'); tag(u, 0.8, z, 'AMYGDALA', [58, 226], 'l', 282); }
  if (i === 1) { inset(u, 0.05, z, heart().draw(t, { beat: thump(t) }), [226, 420], 0.3, toScreen(c, ...room().chest), 14, 300); event(u, 0.1, z, 'HEART RACES', ...toScreen(c, ...room().chest), 14, 112, RED, 'ADRENALINE IS BACK IN THE BLOOD'); tag(u, 0.4, z, 'HEART', [66, 354], 'l', 410); }
  if (i === 2) { event(u, 0.2, z, 'FLASHBACK', ...toScreen(c, 110, 350), 14, 112, GOLD, 'IT IS NOT REMEMBERED, IT IS HAPPENING'); inset(u, 0.9, z, hip().draw(t, { keep: 1, pace: 0.6 }), [214, 330], 0.3, HP(c, 20, -80), 240, 172); tag(u, 1.2, z, 'HIPPOCAMPUS', [292, 226], 'r', 282); }
}
function nightShot(t, opt) {
  const u = t - NIGHT, z = B4 - NIGHT, src = room().draw(t, { night: 1, act: 'watch', mug: 'gone', robe: 1, wide: 1, hour: 3.05, face: Math.abs(u - 1.7) < 0.07 ? 'shut' : 'rest' }), e = room().point(-20, -60), c = cam([[NIGHT - W, 214, 420, 0.92], [B4 - 0.75, 214, 404, 1.08], [B4, e[0], e[1], 7]], t);
  project(src, c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  stamp(t, NIGHT, '3 AM', 'pause'); inset(u, 0.4, z - 0.85, fear().draw(t, { wake: 1, alarm: 0.55, dim: 0.6, beat: pulse(t) }), [220, 330], 0.42, HP(c, 0, -70), 240, 172); tag(u, 0.8, z - 0.85, 'BRAINSTEM', [298, 246], 'r', 282);
  event(u, 0.2, z - 0.85, 'STILL ON GUARD', ...HP(c, -76, -40), 14, 112, ICE, 'THE ALARM NEVER FULLY STANDS DOWN'); if (u > z - 0.8) brackets(...toScreen(c, ...e), 44 * (1 + 4 * smooth(z - 0.45, z, u)));
}
function healShot(t, opt) {
  const u = t - B4, z = CALM - B4 - W, g = smooth(0.8, 3.6, u), c = cam([[B4 - W, 214, 340, 0.92], [B4 + 2, 194, 340, 1.25], [B4 + 4.4, 186, 340, 1.4], [CALM, 214, 340, 1.0]], t), A = (p) => toScreen(c, ...p);
  project(fear().draw(t, { brake: smooth(0.2, 1.4, u), fail: 0.9 * (1 - g), hip: smooth(0.4, 2, u), back: smooth(1.4, 2.4, u), alarm: lerp(0.9, 0.12, g), wake: u < 1.5 ? 1 - smooth(0.2, 1.4, u) : 0, dim: lerp(0.7, 0.25, g), beat: pulse(t) }), c, t, { ...opt, sway: 1 }); if (opt.x1 !== undefined) return;
  motes(t, P.pink[4], smooth(0, 0.6, u)); stamp(t, B4, 'MONTHS OF THERAPY', 'fast'); place(t, B4 + 0.1, 'INSIDE THE BRAIN');
  event(u, 0.4, 2.6, 'NEW SAFE MEMORIES', ...A(inHead(248, 246)), 44, 118, TEAL, 'BUILT EACH TIME NOTHING BAD HAPPENS'); tag(u, 0.9, 2.6, 'PREFRONTAL CORTEX', A(SPOT.pfc), 'l', 180); tag(u, 1.3, 2.6, 'HIPPOCAMPUS', A(SPOT.hippocampus), 'r', 500);
  event(u, 2.8, z, 'AMYGDALA SETTLES', ...A(SPOT.amygdala), 44, 118, TEAL, 'THE OLD ALARM STAYS, BUT QUIETER');
}
function calmShot(t, opt) {
  const u = t - CALM, z = DRIVE - CALM - W, sq = t > AGAIN && t < AGAIN + 0.8, src = room().draw(t, { car: clamp((t - AGAIN + 0.75) / 2.2), hour: 8.1, wide: sq, face: t > AGAIN + 1.3 ? 'smile' : 'rest', look: sq ? -0.05 : 0, keys: 1, breath: 1.4, gasp: 0.8 }), c = cam([[CALM - W, 220, 420, 0.92], [DRIVE, 206, 392, 1.14]], t);
  project(src, c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  stamp(t, CALM, 'ANOTHER MORNING', 'fast'); event(t, AGAIN, AGAIN + 1.25, 'BRAKES SQUEAL', ...toScreen(c, 110, 392), 24, 112, P.ice, 'THE SAME SOUND'); event(t, AGAIN + 1.35, DRIVE - W, 'JUST A CAR', ...HP(c, -76, -40), 24, 112, TEAL, 'SHE KEEPS HOLD OF HER MUG'); if (t > AGAIN + 1.3) return; inset(u, 0.4, z, fear().draw(t, { hear: sq ? 1 : 0, fast: sq ? 1 : 0, alarm: sq ? 0.5 : 0.1, brake: 1, hip: 1, dim: 0.5, beat: pulse(t) }), [196, 340], 0.55, HP(c, 0, -70), 240, 172);
}
function driveShot(t, opt) {
  const u = t - DRIVE, at = t - DUR - card.shift, dusk = smooth(DUR - 0.75, DUR - 0.05, t), src = car().draw(card.shift ? at : t, { beam: 0.86 * card.k, brace: card.k, wide: card.k > 0.5, road: at, rt: at, day: 1 - dusk, face: dusk < 0.3 && u > 0.6 ? 'smile' : 'rest', beat: pulse(t), sway: 0.008 * Math.sin(at * 5.3) * (1 - card.k) }), c = lean(cam([[DRIVE - W, 220, 400, 1.12], [DUR - 0.8, 214, 400, 0.94], [DUR, 214, 400, 0.88]], t)), z = DUR - DRIVE - 0.8;
  card.paint?.(src, car(), at); project(src, c, t, { ...opt, sway: 0 }); if (opt.x1 !== undefined) return;
  if (t < DUR - 0.75) stamp(t, DRIVE, 'ONE DAY', 'fast'); event(u, 0.3, z, 'THE SAME ROAD', ...toScreen(c, 214, 446), 24, 112, TEAL, 'HER HANDS ARE STEADY');
}
const SHOTS = [[0, roadShot], [EYE, eyeShot], [B1, alarmShot], [BODY, bodyShot], [HEART, heartShot], [B2, fileShot], [SYN, synShot], [B25, fileShot], [HIP, hipShot], [KIT, kitchenShot], [B3, againShot], [STARTLE, reactShot], [NIGHT, nightShot], [B4, healShot], [CALM, calmShot], [DRIVE, driveShot]];
const PUNCH = [[0, 0, 0.006], [EYE, 0.04, 0.016], [B1, 0.085, 0.024], [BODY, 0.06, 0.03], [HEART, 0.13, 0.042], [B2, 0.085, 0.024], [SYN, 0.1, 0.03], [B25, 0.085, 0.024], [HIP, 0.08, 0.024], [KIT, 0, 0.005], [B3, 0.1, 0.03], [STARTLE, 0.02, 0.016], [CHEST, 0.04, 0.026], [FLASH, 0.05, 0.03], [NIGHT, 0.01, 0.008], [B4, 0.05, 0.014], [CALM, 0, 0.004], [DRIVE, 0, 0.004]]; // bulge, camera
export { DUR };
export function frame(t) {
  const [, bulge, pump] = PUNCH.findLast(([at]) => Math.max(t, 0) >= at); rig.bulge = bulge * pulse(t); rig.pump = pump * pulse(t);
  let i = SHOTS.length - 1; while (i && t < SHOTS[i][0]) i--; SHOTS[i][1](t, {});
  if (i < SHOTS.length - 1) { const [at, next] = SHOTS[i + 1]; if (t > at - W) wipe(smooth(at - W, at, t), (o) => next(t, o)); }
}
if (process.argv[1]?.endsWith('trauma.mjs')) await run(frame, DUR, process.argv.slice(2));
