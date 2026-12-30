// The song your brain keeps: a short made from the scenes of the hour film "A whole life in one brain" (night.mjs), upright and cut to the beat.
// It follows one lullaby through one brain, from before birth to eighty, and stops at the question the film answers.
import './upright.mjs';
import { clamp, lerp, smooth, BEAT } from './lib.mjs';
import { P } from './palette.mjs';
import { SC, wires, stream } from './night.mjs';
import { SPOT } from './flesh.mjs';
import { NAC, VTA, at as inHead } from './brain.mjs';
import { LW, LH, OW, OH, S, BX, BY, out, hud, rig, card, lean, cam, toScreen, project, wipe, stamp, place, event, tag, run } from './stage.mjs';

const BAR = 4 * BEAT, W = 0.24, GOLD = P.amber, ICE = P.ice, TEAL = [70, 205, 172], ROSE = [255, 130, 200], VIO = [180, 146, 240], RED = [255, 96, 72], SONG = [255, 206, 92];
export const DUR = 38 * BAR;
const G = () => wires('gold', 7).song, HYP = inHead(-2, -50), PCC = inHead(48, -96);
const E = (a, str, sub, at, ly = 112, col = GOLD, b) => ({ k: 'E', a, b, str, sub, at, ly, col }), N = (a, str, at, sd, ly, b) => ({ k: 'N', a, b, str, at, sd, ly });
/** [bars, scene, camera from, camera to, what the scene's lines do at which second, speed, age, place, labels, where the notes rise from and how strongly, beat punch] */
const LIST = [
  [2, 'hear', [330, 190, 1.85], [300, 176, 2.3], [0, 0.2], 1.6, 'BEFORE BIRTH', 'THE WOMB', [N(0.25, 'UMBILICAL CORD', 'navel', 'l', 440), E(0.6, 'SOMEONE IS SINGING', 'AND THE SOUND GETS IN', 'head', 118)], [[500, 190], 1], 0.012],
  [2, 'climb', [360, 262, 2.2], [360, 190, 1.7], [0, 0.4, 0.8], 2.2, 'BEFORE BIRTH', 'THE GROWING CORTEX', [E(0.15, 'NEW BRAIN CELLS', 'CLIMBING INTO PLACE', [401, 330], 118, ROSE), N(1.3, 'GUIDE FIBRE', [401, 250], 'r', 430)], null, 0.02],
  [2, 'song0', [360, 222, 1.02], [378, 232, 2.1], [0, 0.7], 1.6, 'BEFORE BIRTH', 'THE BRAIN', [N(0.15, 'AUDITORY CORTEX', 'hearing', 'r', 430), E(0.9, 'THE SONG IS KEPT', 'BY A FEW CELLS IN HERE', 'song', 118)], ['song', 1], 0.03],
  [1.5, 'arms', [322, 200, 1.85], [330, 196, 2.3], [0, 0], 1.6, 'DAY ONE', 'HOME', [E(0.15, 'IT WAS GRANDMA', '', 'head', 118)], ['head', 1], 0.012],
  [1, 'step', [500, 270, 1.9], [480, 280, 2.2], [0, -2.4, 9], 1.7, 'AGE 1', 'HOME', [E(0.1, 'FIRST STEPS', 'YOU HUM IT AS YOU WALK', 'head', 118, TEAL)], ['head', 0.7], 0.02],
  [1.5, 'myelin', [334, 214, 1.75], [326, 206, 1.95], [0, -0.6, 0.6], 3, 'AGE 1', 'NERVE TO THE LEGS', [N(0.1, 'OLIGODENDROCYTE', [252, 166], 'l', 430), E(0.5, 'WRAPPED IN MYELIN', 'SIGNALS JUMP FROM GAP TO GAP', [400, 206], 118, TEAL)], null, 0.026],
  [1.5, 'hippo2', [390, 224, 1.7], [400, 210, 1.95], [-0.3, 0, 0.3], 2.4, 'AGE 4', 'HIPPOCAMPUS', [E(0.1, 'YOUR FIRST MEMORY', 'THE SONG WAS THERE BEFORE IT', [429, 150], 118)], null, 0.026],
  [1.5, 'bike', [392, 230, 1.85], [400, 240, 2.1], [0, -3], 2.6, 'AGE 7', 'THE PARK', [E(0.1, 'NOBODY IS HOLDING ON', '', 'head', 118, TEAL)], ['head', 0.8], 0.02],
  [1, 'bikecereb', [400, 210, 1.75], [420, 206, 2.0], [0, -0.8, 0.3], 3, 'AGE 7', 'CEREBELLUM', [E(0.1, 'BALANCE, SAVED', 'PURKINJE CELLS HOLD IT FOR LIFE', [440, 200], 118, TEAL)], null, 0.034],
  [1, 'hypo', [212, 250, 1.6], [206, 262, 2.5], [0], 2.4, 'AGE 13', 'DEEP IN THE BRAIN', [E(0.1, 'HYPOTHALAMUS', 'STARTS TO PULSE', HYP, 118, VIO)], null, 0.034],
  [2, 'prune', [360, 210, 1.7], [330, 206, 2.0], [0, 0], 3, 'AGE 13', 'THE CORTEX', [E(0.1, 'UNUSED LINKS ARE CUT', '', () => { const c = wires('warm', 9).cells[1]; return [c.x, c.y]; }, 118, ROSE, 1.75), E(1.85, 'THE SONG IS NOT', 'WHAT YOU USE STAYS', () => wires('warm', 9).song[0], 118)], [() => wires('warm', 9).song[0], 0.8], 0.034, (c) => ({ prune: 0.9 * smooth(0, 2.4, c.u), gold: 1, busy: 0.7 })],
  [2, 'love', [236, 196, 1.8], [572, 184, 2.0], [0, 0, 0.8], 1.8, 'AGE 17', 'THE SAME PARK', [E(0.1, 'THE SAME OLD FRIEND', '', 'you', 118, GOLD, 1.5), E(1.6, 'TOM', 'SOMETHING IS NEW', 'tom', 118, ROSE)], null, 0.024],
  [1, 'vta', [212, 214, 1.6], [204, 218, 2.1], [-0.3, 0], 2.6, 'AGE 17', 'INSIDE THE BRAIN', [N(0.1, 'VENTRAL TEGMENTAL AREA', VTA, 'r', 440), E(0.25, 'REWARD PATHWAY', '', NAC, 118, ROSE)], null, 0.04],
  [1, 'heart17', [220, 370, 1.1], [222, 380, 1.45], [0, 0], 1, 'AGE 17', 'THE HEART', [N(0.1, 'LEFT VENTRICLE', [290, 470], 'r', 480), N(0.2, 'AORTA', [188, 236], 'l', 190)], null, 0.05, (c) => ({ beat: Math.exp(-(((c.t % BEAT) / 0.13 - 0.7) ** 2)), flow: 0.7 })],
  [1, 'pfc', [330, 210, 1.35], [276, 200, 2.1], [0, 0.4], 2.6, 'AGE 26', 'THE BRAIN', [E(0.1, 'PREFRONTAL CORTEX', 'THE LAST PART TO FINISH', 'pfc', 118, ICE)], null, 0.034],
  [2, 'chair', [390, 210, 1.8], [352, 220, 2.05], [0, 0], 0.8, 'AGE 31', 'HOME', [E(0.4, 'HER CHAIR', 'NO ONE SINGS NOW', 'chair', 118, ICE)], null, 0.004],
  [2, 'grief', [212, 230, 1.55], [214, 200, 1.95], [0, 0], 1.2, 'AGE 31', 'THE BRAIN', [E(0.2, 'IT STILL EXPECTS HER', 'POSTERIOR CINGULATE CORTEX', PCC, 118, ROSE)], null, 0.006],
  [2, 'hum', [330, 206, 1.8], [340, 200, 2.0], [0], 1.4, 'AGE 34', '3 IN THE MORNING', [E(0.3, 'YOU START TO HUM', '', 'head', 118)], [[300, 170], 1], 0.008],
  [2, 'gold', [360, 210, 1.7], [360, 206, 2.15], [0, 0], 3, 'AGE 34', 'AUDITORY CORTEX', [E(0.1, 'THE SONG CELLS', 'STILL HOLDING HER TUNE', () => G()[0], 118), N(1.6, 'NEURON', () => G()[3], 'l', 440)], [() => G()[1], 1], 0.045],
  [1, 'cort', [360, 210, 1.7], [360, 210, 1.85], [0, 0.2], 1.8, 'AGE 47', 'BLOODSTREAM', [E(0.1, 'CORTISOL', 'A STRESS HORMONE, YEAR AFTER YEAR', () => stream().spot(), 118, RED)], null, 0.034],
  [1, 'slow68', [370, 214, 1.75], [360, 210, 1.9], [-0.6, 0.4], 2.4, 'AGE 68', 'LONG RANGE CABLES', [E(0.1, 'THE MYELIN WEARS THIN', 'THOUGHTS TAKE THE LONG WAY', [400, 210], 118, VIO)], null, 0.024],
  [1, 'eighty', [330, 212, 1.85], [326, 206, 2.15], [0], 1.2, 'AGE 80', 'HOME', [E(0.1, 'YOUR CHAIR NOW', '', 'chair', 118)], null, 0.01],
  [1, 'map80', [360, 216, 1.02], [360, 216, 1.16], [0, 0, 9], 1.6, 'AGE 80', 'YOUR BRAIN', [E(0.1, 'WIDER FOLDS', 'FEWER LINKS THAN BEFORE', [320, 100], 118, VIO)], null, 0.024],
  [1, 'ida80', [575, 214, 1.8], [545, 210, 1.95], [0], 3, 'AGE 80', 'HOME', [E(0.1, 'SOMEONE NEW', 'AND HE WANTS A SONG', 'head', 118, ROSE)], null, 0.02, null, 13],
];
let n0 = 0; const SHOTS = LIST.map(([bars, id, from, to, cues, speed, age, where, labels, notes, pump, opt, skip = 0]) => { const s = { at: n0 * BAR, len: bars * BAR, id, from, to, cues, speed, age, where, labels, notes, pump, opt, skip }; n0 += bars; return s; });
SHOTS.push({ at: n0 * BAR, len: DUR - n0 * BAR, id: 'sing80', from: [336, 202, 1.85], to: [336, 188, 2.7], cues: [0, 0], speed: 1.4, age: 'AGE 80', where: 'HOME', labels: [], notes: null, pump: 0.012, skip: 0 });
export const CUES = Object.fromEntries(SHOTS.map((s) => [s.id, s.at])); if (n0 !== 35) throw new Error(`shots add up to ${n0} bars`);

/** Small gold notes rising from whoever, or whatever, has the song. */
const HEAD = ['.####', '.#..#', '.#..#', '.#..#', '##.##', '##.##'], ONE = ['..##.', '..#.#', '..#..', '.##..', '###..', '.#...'];
function notes(t, x, y, a) {
  for (let i = 0; i < 7; i++) { const life = 2.2, q = (((t / life + i / 7) % 1) + 1) % 1, k = a * smooth(0, 0.12, q) * (1 - smooth(0.7, 1, q)); if (k < 0.05) continue; const w = Math.floor(t / life + i / 7), dir = ((i * 5 + w * 3) % 7) - 3, px = Math.round(x + dir * 26 * q ** 0.7 + 7 * Math.sin(q * 9 + i)), py = Math.round(y - 150 * q), g = i % 2 ? HEAD : ONE, z = 3;
    for (const [o, c, f] of [[2, P.dark, 0.7], [0, SONG, 1]]) g.forEach((r, j) => [...r].forEach((ch, m) => { if (ch === '#') hud.rect(px + m * z + o, py + j * z + o, z, z, c, k * f); })); }
}
/** Scenes were painted wide, so an upright picture can reach past their top and bottom: fall away into the scene's own dark there. */
function fall(K, h) { const y0 = (0 - K.y) * K.z * S + OH / 2, y1 = (h - K.y) * K.z * S + OH / 2, m = 46 * K.z * S; if (y0 <= 0 && y1 >= OH) return; for (let y = 0; y < OH; y++) { const k = Math.min(y0 > 0 ? smooth(y0, y0 + m, y) : 1, y1 < OH ? 1 - smooth(y1 - m, y1, y) : 1); if (k >= 1) continue; for (let i = y * OW * 3; i < (y + 1) * OW * 3; i++) out.d[i] = lerp([7, 6, 18][i % 3], out.d[i], k); } }
function shot(s, t, o = {}) {
  const u = t - s.at, sc = SC[s.id], c = { k: clamp(u / s.len), u, t, L: (i) => s.cues[i] ?? 99, at: (i, a = 0, b = 1) => { const f = s.cues[i] ?? 99, m = Math.min(1, 1.2 / Math.max(b, 0.01)); return smooth(f + a * m, f + b * m, u); } };
  const [buf, pts] = sc.buf(Math.max(-1, u) * s.speed + s.skip, 40 + t * s.speed, c, s.opt && s.opt(c)), K = lean(cam([[-0.3, ...s.from], [s.len, ...s.to]], u, buf.w, buf.h)); project(buf, K, t, { sway: 0, ...o }); fall(K, buf.h);
  if (o.x0 !== undefined) return;
  const A = (p) => { if (typeof p === 'string') p = pts[p] || SPOT[p]; if (typeof p === 'function') p = p(); return toScreen(K, p[0], p[1]); }, q = card.k > 0.02 ? 0 : 1;
  if (s.notes) notes(t, ...A(s.notes[0]).map((v, i) => clamp(v, 40, i ? 560 : 320)), s.notes[1] * smooth(0, 0.3, u + 0.2));
  if (!q) return;
  stamp(t, SHOTS.find((r) => r.age === s.age).at, s.age, 'fast'); place(t, s.at + 0.05, s.where);
  for (const l of s.labels) { const a = s.at + l.a, b = s.at + (l.b ?? s.len - W + 0.05), [x, y] = A(l.at).map((v, i) => clamp(v, 10, (i ? LH : LW) - 10)), w = Math.max(l.str.length * 12 + 20, l.sub ? l.sub.length * 8 + 20 : 0); if (l.k === 'E') event(t, a, b, l.str, x, y, clamp(x - w / 2, 13, LW - 13 - w), l.ly, l.col, l.sub); else tag(t, a, b, l.str, [x, y], l.sd, l.ly); }
  if (s.id === 'sing80') { const [x, y] = A('head'); event(t, s.at + 0.1, s.at + 1.7, 'EIGHTY YEARS LATER', x, y, 60, 118, GOLD); event(t, s.at + 1.7, DUR, 'IS THE SONG', x, y, 40, 118, GOLD); event(t, s.at + 2.1, DUR, 'STILL IN THERE?', x, y, 40, 146, GOLD, 'A WHOLE LIFE IN ONE BRAIN, 1 HOUR'); }
}
export function frame(t) {
  let i = SHOTS.length - 1; while (i && t < SHOTS[i].at) i--; const s = SHOTS[i], b = (((t % BEAT) + BEAT) % BEAT); rig.pump = s.pump * Math.exp(-b * 7); shot(s, t);
  const next = SHOTS[i + 1]; if (next && t > next.at - W) wipe(smooth(next.at - W, next.at, t), (o) => shot(next, t, o));
}
/** The title card's picture, for the loop: the womb, framed for the cover. */
export function cover(u) { const k = card.k; card.k = 1; rig.pump = SHOTS[0].pump * Math.exp(-((((u % BEAT) + BEAT) % BEAT)) * 7); shot(SHOTS[0], u); card.k = k; }
if (process.argv[1]?.endsWith('song.mjs')) await run(frame, DUR, process.argv.slice(2));
