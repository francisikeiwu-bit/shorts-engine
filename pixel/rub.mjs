// Why rubbing a bump makes it hurt less: pain and touch share one gate in the spinal cord, and touch shuts it. A 30 second short.
// Sources: PMC4009371 (gate control: thick touch fibres excite cells in the back horn that hold back the thin pain fibres before the signal goes up), PMC4492533.
import './upright.mjs';
import { lerp, smooth, TAU } from './lib.mjs';
import { flat, makeSkin, makeGate } from './touchgate.mjs';
import { makeBody } from './body.mjs';
import { makeSide, SPOT as SIDE } from './mind.mjs';
import { run } from './stage.mjs';
import { tale, E, N, pulse, BAR, TEAL, RED, GOLD } from './tale.mjs';

const LOOK = { baby: 0, size: 1, style: 'lowbun', fem: 1, lash: 1, hair: [0.86, 0.52, 0.28], skin: [0.96, 0.78, 0.66], iris: [0.28, 0.5, 0.42], f: { cheek: 0.5, nose: 0.1 }, wide: 1.16, cloth: [0.36, 0.56, 0.4], legs: [0.34, 0.44, 0.66], shoes: [0.95, 0.95, 0.92], glasses: 1 };
const made = {}, get = (k, f) => (made[k] ??= f()), skin = () => get('skin', makeSkin), gate = () => get('gate', makeGate), body = () => get('body', makeBody), side = () => get('side', makeSide);
const HIT = 0.94, V = 36; // she reaches the table after HIT seconds, V pixels a second
const stroll = (u) => ({ x: 462 - V * Math.max(0, HIT - u), walk: u * TAU / 0.9375 + 1.2, amt: 0.62 }), R = (o) => (u, t) => flat(LOOK, t, o(u, t)), room = (x = 436, y = 214, z = 1.75) => [x, y, z];
const S = (o) => (u, t) => { const s = skin(); return [s.draw(t, { beat: pulse(t), ...o(u, t) }), { red: s.RED, gold: s.GOLD, onion: s.ONION }]; }, G = (o) => (u, t) => { const g = gate(); return [g.draw(t, { beat: pulse(t), ...o(u) }), { door: g.DOOR, guard: g.GUARD, relay: g.RELAY, red: g.RED, gold: g.GOLD }]; };
const LEG = [[190, 478], [194, 400], [200, 330], [216, 300], [220, 262]], climb = (u, t) => { const b = body().draw(t, { beat: pulse(t), phase: t, nerves: 1 }); for (let i = 0; i < 5; i++) { const k = (t * 0.8 + i / 5) % 1, q = k * 4, j = Math.min(3, Math.floor(q)), f = q - j, x = lerp(LEG[j][0], LEG[j + 1][0], f), y = lerp(LEG[j][1], LEG[j + 1][1], f); b.glow(x, y, 18, [255, 70, 50], 0.8, 4); b.rect(Math.round(x) - 2, Math.round(y) - 2, 4, 4, [255, 230, 190]); } b.glow(190, 478, 26, [255, 60, 40], 0.6, 4); b.glow(220, 262, 22, [255, 120, 60], 0.5 + 0.4 * pulse(t), 4); return [b, {}]; };
const mind = (k0, k1) => (u, t) => { const k = lerp(k0, k1, smooth(0.1, 1.4, u)); return [side().draw(t, { on: { touch: ['red', k, 60], others: ['red', 0.6 * k, 34] }, links: [], busy: 0.5, dim: 0.35, beat: pulse(t) }), {}]; };

const T = tale([
  { bars: 1.5, id: 'hit', from: room(430, 206, 1.7), to: room(446, 206, 1.9), time: 'MOVING DAY', icon: 'pause', where: 'THE NEW FLAT', pump: 0.02, draw: R((u) => u < HIT ? { ...stroll(u), face: 'smile' } : { x: 462 - 42 * smooth(HIT + 0.05, HIT + 0.35, u), hit: Math.max(0.01, 1 - (u - HIT) * 1.5), hold: smooth(HIT + 0.25, HIT + 0.8, u), hurt: 1, face: 'talk' }), labels: [E(1.0, 'SHE BANGS HER KNEE', 'ON THE CORNER OF A TABLE', 'knee', RED)] },
  { bars: 1.5, id: 'pain', from: [200, 330, 1.05], to: [180, 400, 1.5], time: 'RIGHT AWAY', where: 'UNDER THE SKIN', area: 'thigh', pump: 0.04, bulge: 0.04, draw: S(() => ({ pain: 1 })), labels: [E(0.1, 'PAIN NERVES FIRE', 'THIN AND SLOW', 'red', RED)] },
  { bars: 1, id: 'climb', from: [200, 430, 1.5], to: [214, 300, 1.8], time: '1 SECOND', where: 'WHOLE BODY', pump: 0.03, draw: climb, labels: [E(0.05, 'UP TO THE SPINE', 'PAIN RUNS FROM KNEE TO BACK', [200, 340], RED)] },
  { bars: 2, id: 'open', from: [220, 420, 1.0], to: [216, 390, 1.5], time: '1 SECOND', where: 'SPINAL CORD', area: 'belly', pump: 0.04, bulge: 0.04, draw: G(() => ({ pain: 1 })), labels: [E(0.1, 'THERE IS A GATE HERE', 'OPEN: PAIN PASSES TO THE BRAIN', 'door', RED), N(0.9, 'PAIN NERVE', 'red', 'l', 560)] },
  { bars: 1, id: 'ouch', from: [380, 200, 1.4], to: [384, 180, 1.8], time: '1 SECOND', where: 'INSIDE THE BRAIN', pump: 0.05, draw: mind(0.5, 1), labels: [E(0.05, 'NOW IT HURTS', 'THE BODY MAP LIGHTS UP', SIDE.touch, RED)] },
  { bars: 1.5, id: 'rub', from: room(446, 208, 1.8), to: room(456, 206, 2.05), time: '5 SECONDS', icon: 'pause', where: 'THE NEW FLAT', pump: 0.03, draw: R((u) => ({ x: 420, hold: 1, rub: u, hurt: 1 - 0.3 * smooth(0, 2.5, u), face: 'rest' })), labels: [E(0.1, 'SO SHE RUBS IT', 'WITHOUT EVEN THINKING', 'knee', GOLD)] },
  { bars: 1.5, id: 'touch', from: [240, 320, 1.1], to: [280, 380, 1.45], time: '5 SECONDS', icon: 'pause', where: 'UNDER THE SKIN', area: 'thigh', pump: 0.04, bulge: 0.04, draw: S((u, t) => ({ pain: 0.7, touch: 1, press: Math.sin(t * TAU / 0.9375) })), labels: [E(0.1, 'TOUCH NERVES FIRE', 'THICK AND MUCH FASTER', 'gold', GOLD)] },
  { bars: 3, id: 'shut', cam: [[-0.3, 230, 430, 1.0], [2.0, 250, 480, 1.45], [2.5, 220, 430, 1.35], [5.6, 216, 410, 1.8]], time: '10 SECONDS', where: 'SPINAL CORD', area: 'belly', pump: 0.045, bulge: 0.05, draw: G((u) => ({ pain: 1, touch: smooth(-0.2, 0.5, u), shut: smooth(2.3, 3.2, u) })), labels: [E(0.1, 'TOUCH WAKES A GUARD', 'A CELL THAT HOLDS THE GATE', 'guard', GOLD, 2.2), E(2.45, 'THE GATE SHUTS', 'PAIN IS STOPPED ON THE WAY UP', 'door', TEAL)] },
  { bars: 1, id: 'calm', from: [384, 180, 1.7], to: [380, 200, 1.4], time: '10 SECONDS', where: 'INSIDE THE BRAIN', pump: 0.03, draw: mind(0.8, 0.12), labels: [E(0.05, 'LESS PAIN ARRIVES', 'THE BUMP IS THE SAME', SIDE.touch, TEAL)] },
  { bars: 2, id: 'ease', from: room(452, 206, 2.0), to: room(442, 210, 1.8), time: '10 SECONDS', icon: 'pause', where: 'THE NEW FLAT', pump: 0.02, draw: R((u) => ({ x: 420, hold: 1, rub: u, hurt: 0.3 * (1 - smooth(0, 1, u)), face: 'smile' })), labels: [E(0.1, 'RUBBING SHUTS THE GATE', 'THAT IS WHY IT HURTS LESS', 'knee', TEAL)] },
  { bars: 1, id: 'back', from: room(396, 210, 1.8), to: room(430, 206, 1.7), time: 'THE NEXT BOX', icon: 'pause', where: 'THE NEW FLAT', pump: 0.02, draw: R((u) => ({ ...stroll(u - BAR - 28 / 30), face: 'smile' })), labels: [] },
]);
export const { DUR, CUES, frame, cover } = T;
export const CARD = { at: [430, 150, 1.6], lines: [['WHY DOES', 122, 3, 'CREAM'], ['RUBBING IT', 153, 6, 'GOLD'], ['MAKE IT HURT LESS?', 209, 3, 'CREAM']], hop: 2, veil: [[10, 8, 22], (y) => 0.97 * smooth(300, 244, y) + 0.8 * smooth(560, 640, y)] };
if (process.argv[1]?.endsWith('rub.mjs')) { await run(frame, DUR, process.argv.slice(2)); }
