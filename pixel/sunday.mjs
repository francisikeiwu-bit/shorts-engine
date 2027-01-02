// Why you can't sleep the night before work: the amygdala treats tomorrow as a threat, the brainstem's wake-up centre keeps the sleep switch off, and a long slow breath lets it go. A 30 second short.
// Sources: PMC3026325 (the sleep switch and the locus coeruleus hold each other down; the amygdala drives the waking side), PMC6054324 (worry, the sympathetic system and sleep onset).
import './upright.mjs';
import { lerp, smooth } from './lib.mjs';
import { attic } from './attic.mjs';
import { makeFear, SPOT } from './fear.mjs';
import { makeBody } from './body.mjs';
import { run } from './stage.mjs';
import { tale, E, N, pulse, thump, TEAL, VIO, RED, BLUE, GOLD, ICE, ROSE } from './tale.mjs';

const LOOK = { baby: 0, size: 1, style: 'short', hair: [0.1, 0.08, 0.1], skin: [0.9, 0.7, 0.52], iris: [0.16, 0.1, 0.06], f: { nose: -0.1, cheek: 0.2, brow: 0.3 }, wide: 1, cloth: [0.66, 0.68, 0.74], legs: [0.3, 0.3, 0.44], shoes: [0.9, 0.72, 0.56] };
const made = {}, get = (k, f) => (made[k] ??= f()), fear = () => get('fear', makeFear), body = () => get('body', makeBody), R = (o) => (u, t, k) => attic(LOOK, t, { beat: pulse(t), ...(typeof o === 'function' ? o(u, t, k) : o) }), room = (x = 298, y = 200, z = 1.72) => [x, y, z];
const SW = [SPOT.hypothalamus[0] - 8, SPOT.hypothalamus[1] + 4];
/** The sleep switch: a small lit button deep in the brain. on 0..1 */
const F = (o) => (u, t) => { const e = o(u, t), { sw = -1, ...r } = e, b = fear().draw(t, { beat: pulse(t), hip: 0, dim: 0.45, ...r }); if (sw >= 0) { const c = [lerp(120, 130, sw), lerp(90, 150, sw), lerp(150, 255, sw)]; b.glow(SW[0], SW[1], 26 + 34 * sw, c, 0.3 + 0.7 * sw, 5); for (let j = -9; j <= 9; j++) for (let i = -17; i <= 17; i++) { const d = Math.max(0, Math.abs(i) - 9); if (Math.hypot(d, j) > 9) continue; b.set(SW[0] + i, SW[1] + j, Math.hypot(d, j) > 7.6 ? [20, 14, 40] : Math.hypot(i - lerp(-8, 8, sw), j) < 6.4 ? [245, 245, 255] : c.map((v) => v * 0.8)); } } return [b, {}]; };

const T = tale([
  { bars: 1.5, id: 'bed', from: room(), to: room(294, 196, 2.0), time: 'SUNDAY, 11:58 PM', icon: 'pause', where: 'HIS BEDROOM', pump: 0.015, draw: R((u) => ({ think: smooth(0.4, 1.8, u), red: 0.2 })), labels: [E(0.3, 'TIRED, BUT WIDE AWAKE', 'TOMORROW GOES ROUND AND ROUND', 'think', BLUE)] },
  { bars: 2, id: 'alarm', from: [200, 340, 1.1], to: [190, 366, 1.75], time: 'SUNDAY, 11:58 PM', icon: 'pause', where: 'INSIDE THE BRAIN', pump: 0.04, draw: F((u) => ({ alarm: smooth(0, 1, u), fast: 1 - smooth(1.5, 2.4, u) })), labels: [E(0.1, 'THE ALARM GOES OFF', 'IT TREATS MONDAY LIKE A THREAT', SPOT.amygdala, RED), N(0.9, 'AMYGDALA', SPOT.amygdala, 'l', 510)] },
  { bars: 2, id: 'wake', from: [250, 400, 1.5], to: [236, 330, 1.05], time: 'MIDNIGHT', where: 'INSIDE THE BRAIN', pump: 0.05, bulge: 0.04, draw: F((u) => ({ alarm: 1, wake: smooth(0.1, 1.6, u), down: smooth(1, 2, u) })), labels: [E(0.1, 'THE WAKE-UP CENTRE FIRES', 'NORADRENALINE: STAY AWAKE', SPOT.lc, ICE), N(0.9, 'LOCUS COERULEUS', SPOT.lc, 'r', 560)] },
  { bars: 1.5, id: 'race', from: [220, 230, 1.15], to: [226, 200, 1.9], time: 'MIDNIGHT', where: 'WHOLE BODY', pump: 0.05, draw: (u, t) => [body().draw(t, { beat: thump(t), phase: t * 1.5, clamp: 0.6 * smooth(0, 1.4, u) }), {}], labels: [E(0.1, 'THE HEART SPEEDS UP', 'READY TO RUN, LYING DOWN', [228, 190], RED)] },
  { bars: 1.5, id: 'two', from: room(268, 214, 2.1), to: room(290, 196, 1.8), time: '2:07 AM', where: 'HIS BEDROOM', pump: 0.03, draw: R((u, t) => ({ clock: '2:07', think: 1, red: smooth(0, 1.4, u), toss: Math.sin(t * 2.2) })), labels: [E(0.1, 'NOW HE COUNTS THE HOURS', 'WORRY ABOUT SLEEP IS WORRY TOO', 'clock', RED)] },
  ...[0, 1, 2, 3].map((i) => ({ bars: 0.5, id: `m${i}`, area: i % 2 ? 'head' : undefined, from: i % 2 ? [196, 350, 1.3] : room(258, 220, 2.1), to: i % 2 ? [192, 362, 1.6] : room(274, 206, 2.3), time: ['2:40 AM', '2:40 AM', '3:15 AM', '3:15 AM'][i], pump: 0.06, bulge: 0.05, draw: i % 2 ? F(() => ({ alarm: 1, wake: 1, fast: 1 })) : R((u, t) => ({ clock: ['2:40', '', '3:15'][i], think: 1, red: 1, toss: Math.sin(t * 3 + i) })), labels: [E(0, ['5 HOURS LEFT', 'ALARM', '4 HOURS LEFT', 'ALARM'][i], '', i % 2 ? SPOT.amygdala : 'clock', i % 2 ? RED : GOLD)] })),
  { bars: 2, id: 'switch', from: [206, 346, 1.15], to: [194, 350, 1.85], time: '3:20 AM', where: 'INSIDE THE BRAIN', pump: 0.05, draw: F((u, t) => ({ alarm: 1, wake: 1, sw: 0.12 * pulse(t) })), labels: [E(0.1, 'THE SLEEP SWITCH IS STUCK', 'THE ALARM HOLDS IT OFF', SW, VIO), N(0.9, 'HYPOTHALAMUS', SW, 'l', 520)] },
  { bars: 1.5, id: 'breath', from: room(292, 196, 2.1), to: room(298, 198, 1.9), time: '3:25 AM', where: 'HIS BEDROOM', pump: 0.015, draw: R((u) => ({ clock: '3:25', think: 1 - 0.8 * smooth(0.6, 2.6, u), red: 1 - smooth(0, 1.6, u), breath: 1, face: 'shut' })), labels: [E(0.1, 'BREATHE OUT SLOWLY', 'THE HEART SLOWS WITH IT', 'head', TEAL)] },
  { bars: 2, id: 'off', from: [196, 350, 1.8], to: [214, 330, 1.1], time: '3:30 AM', where: 'INSIDE THE BRAIN', pump: 0.02, draw: F((u) => ({ alarm: 1 - smooth(0.2, 1.8, u), wake: 1 - smooth(0.4, 2, u), brake: smooth(0, 1, u), sw: smooth(1.5, 2.2, u), dim: 0.45 + 0.2 * smooth(1.8, 3.4, u) })), labels: [E(0.1, 'THE ALARM LETS GO', 'AND THE SLEEP SWITCH FLIPS ON', SW, TEAL)] },
  { bars: 1, id: 'zzz', from: room(290, 196, 2.0), to: room(298, 198, 1.85), time: '3:40 AM', where: 'HIS BEDROOM', pump: 0.01, draw: R({ clock: '3:40', face: 'shut', zzz: 1, cosy: 1 }), labels: [E(0.05, 'NO THREAT, SO HE SLEEPS', 'THE BRAIN WAS GUARDING HIM', 'head', BLUE)] },
  { bars: 1, id: 'again', from: room(298, 198, 1.85), to: room(), time: 'NEXT SUNDAY', where: 'HIS BEDROOM', pump: 0.015, draw: R({}), labels: [] },
]);
export const { DUR, CUES, frame, cover } = T;
export const CARD = { at: [300, 152, 1.55], lines: [["WHY CAN'T YOU", 122, 3, 'CREAM'], ['SLEEP', 150, 9, 'ICE'], ['BEFORE WORK?', 224, 3, 'CREAM']], hop: 1, veil: [[8, 8, 24], (y) => 0.97 * smooth(310, 250, y) + 0.8 * smooth(560, 640, y)] };
if (process.argv[1]?.endsWith('sunday.mjs')) { await run(frame, DUR, process.argv.slice(2)); }
