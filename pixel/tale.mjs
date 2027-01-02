// The shared machinery of the daily shorts: a list of shots on the beat, each with its own camera, labels, stamp and punch.
import { clamp, lerp, smooth, BEAT, RETIME } from './lib.mjs';
import { P } from './palette.mjs';
import { LW, LH, OW, OH, S, out, hud, rig, card, lean, cam, toScreen, project, wipe, iris, bodyMap, stamp, place, event, tag, motes } from './stage.mjs';

export const BAR = 4 * BEAT, TEAL = [70, 205, 172], ROSE = [255, 130, 200], VIO = [180, 146, 240], RED = [255, 96, 72], BLUE = [110, 170, 255], GOLD = P.amber, ICE = P.ice;
export const thump = (t) => { const f = (((t % BEAT) + BEAT) % BEAT) / BEAT; return Math.exp(-(((f - 0.08) / 0.09) ** 2)) + 0.45 * Math.exp(-(((f - 0.42) / 0.09) ** 2)); }, pulse = (t) => Math.exp(-7 * ((((t % BEAT) + BEAT) % BEAT) / BEAT));
/** Big label: from second a of the shot (to second b), what happens, what that means, where it points: [x, y] in the scene or the name of a point the scene returns. */
export const E = (a, str, sub, at, col = GOLD, b, ly = 118) => ({ k: 'E', a, b, str, sub, at, ly, col });
/** Small anatomy label pinned to the left or right margin. */
export const N = (a, str, at, sd, ly, b) => ({ k: 'N', a, b, str, at, sd, ly });

/** Which part of the body an inside shot shows, from its place name (or the shot's own area); null: a shot of the person in a room. */
const AREAS = [[/^WHOLE BODY/, 'all'], [/BRAIN|CORTEX|HIPPOCAMPUS|CEREBELLUM/, 'head'], [/EYE$/, 'eye'], [/NOSE/, 'nose'], [/BLOODSTREAM/, 'blood'], [/HEART$|LUNGS$/, 'chest'], [/CAROTID|THROAT/, 'neck'], [/LIVER/, 'liver'], [/GUT|STOMACH/, 'belly'], [/MUSCLE/, 'thigh'], [/KIDNEY/, 'kidney'], [/BLADDER/, 'bladder']];
const DOT = { head: [0.5, 0.06], eye: [0.42, 0.09], nose: [0.5, 0.11], neck: [0.5, 0.2], chest: [0.56, 0.31], blood: [0.5, 0.4], liver: [0.4, 0.41], belly: [0.5, 0.48], kidney: [0.64, 0.45], bladder: [0.5, 0.57], thigh: [0.36, 0.7] };
/** Where on the person the camera dives in or comes out: a point of the scene, or an offset from the head. */
const DOOR = { head: ['brain'], eye: ['eye'], nose: ['nose'], neck: ['neck', [2, 44]], chest: ['chest', [0, 84]], blood: ['chest', [0, 84]], all: ['chest', [0, 84]], liver: ['belly', [6, 118]], belly: ['belly', [6, 118]], kidney: ['belly', [6, 118]], bladder: ['belly', [6, 130]], thigh: ['belly', [6, 130]] };
export const areaOf = (s) => s.area ?? (AREAS.find(([r]) => r.test(s.where || '')) || [])[1] ?? null;

/** shots: [{ bars, id, draw(u, t, k) -> [picture, points], from, to: [x, y, zoom] (or cam: [[second, x, y, zoom], ...]), time, icon, where, area, labels, pump, bulge, sway, dust, over(t, u, toScreenPoint) }] */
export function tale(shots) {
  const W = 0.24, DIVE = 0.42; let n = 0; for (const s of shots) {
    const old = s.bars * 1.875, q = RETIME?.bars[s.id]; if (RETIME && !q) throw new Error(`no new length for ${s.id}`);
    if (q) { s.bars = Array.isArray(q) ? q[0] : q; } s.at = n * BAR; s.len = s.bars * BAR; n += s.bars; s.pace = q ? (Array.isArray(q) ? q[1] : old / s.len) : 1; // what happens in a shot keeps its proportions when the shot gets a new length
    if (q) for (const l of s.labels || []) { l.a /= s.pace; if (l.b) l.b /= s.pace; }
  } const DUR = n * BAR;
  /** Cuts between a person and their inside travel: into the part that is shown next, and back out of the part that was shown. */
  shots.forEach((s, i) => { s.body = areaOf(s); s.prev = shots[i - 1]; s.next = shots[i + 1]; }); for (const s of shots) { const q = s.next; s.dive = q && !s.body && q.body && s.len > BAR * 0.7 ? q.body : null; if (q) q.rise = s.body && !q.body && q.len > BAR * 0.7 ? s.body : null; }
  const door = (area, pts) => { const [name, off] = DOOR[area]; if (pts[name]) return typeof pts[name] === 'function' ? pts[name]() : pts[name]; const h = pts.head || [420, 170]; return off && !pts.lying ? [h[0] + off[0], h[1] + off[1]] : h; };
  let gate = [LW / 2, LH / 2];
  /** Scenes painted wide are not tall enough for a phone: fall away into the dark above and below. */
  const fall = (K, h) => { const y0 = (0 - K.y) * K.z * S + OH / 2, y1 = (h - K.y) * K.z * S + OH / 2, m = 46 * K.z * S; if (y0 <= 0 && y1 >= OH) return; for (let y = 0; y < OH; y++) { const k = Math.min(y0 > 0 ? smooth(y0, y0 + m, y) : 1, y1 < OH ? 1 - smooth(y1 - m, y1, y) : 1); if (k >= 1) continue; for (let i = y * OW * 3; i < (y + 1) * OW * 3; i++) out.d[i] = lerp([7, 6, 18][i % 3], out.d[i], k); } };
  function shot(s, t, o = {}) {
    const u = t - s.at, v = u * s.pace, [buf, pts = {}] = s.draw(v, t, clamp(u / s.len)), keys = s.cam || [[-0.3, ...s.from], [s.len * s.pace, ...s.to]], K0 = lean(cam(keys, v, buf.w, buf.h)), into = s.dive ? smooth(s.len - DIVE, s.len + 0.04, u) ** 1.5 : 0, from = s.rise ? 1 - smooth(-W, 0.36, u) : 0, near = Math.max(into, from), K = { ...K0 };
    if (near > 0) { const d = door(into > 0 ? s.dive : s.rise, pts); K.z = K0.z * 3.4 ** near; const f = near ** 0.6; K.x = lerp(K0.x, d[0], f); K.y = lerp(K0.y, d[1], f); gate = toScreen(K, d[0], d[1]); }
    project(buf, K, t, { sway: s.sway || 0, ...o }); fall(K, buf.h); if (o.x0 !== undefined) return;
    const raw = (p) => { if (typeof p === 'string') p = pts[p]; if (typeof p === 'function') p = p(v, t); return p; }, A = (p) => toScreen(K, ...raw(p));
    if (s.dust) motes(t, s.dust, smooth(0, 0.6, u)); if (s.over) s.over(t, v, A); if (card.k > 0.02) return;
    const first = shots.find((r) => r.time === s.time); if (s.time) stamp(t, first.at, s.time, s.icon || 'fast'); if (s.where) place(t, s.at + 0.05, s.where);
    if (DOT[s.body]) { const g = smooth(0, 0.5, u), a = DOT[s.prev?.body] || DOT[s.body], b = DOT[s.body], up = s.body === 'blood' && s.next?.body === 'head' ? smooth(0.3, s.len - 0.2, u) : 0; bodyMap(t, [lerp(lerp(a[0], b[0], g), 0.5, up), lerp(lerp(a[1], b[1], g), 0.08, up)]); }
    for (const l of s.labels || []) { const a = s.at + l.a, b = s.at + Math.min(l.b ?? 99, s.len - (s.dive ? DIVE - 0.12 : W) + 0.05), X0 = toScreen(K0, ...raw(l.at))[0], [x, y] = A(l.at).map((v, i) => clamp(v, 10, (i ? LH : LW) - 10)), w = Math.max(l.str.length * 12 + 20, l.sub ? l.sub.length * 8 + 20 : 0); if (w > LW - 26) throw new Error(`too wide: ${l.str} / ${l.sub}`); if (l.k === 'E') event(t, a, b, l.str, x, y, clamp(clamp(X0, 10, LW - 10) - w / 2, 13, LW - 13 - w), l.ly, l.col, l.sub); else tag(t, a, b, l.str, [x, y], l.sd, l.ly); }
  }
  const punch = (s, t) => { rig.pump = (s.pump ?? 0.02) * pulse(t); rig.bulge = (s.bulge || 0) * pulse(t); };
  return { DUR, shots, CUES: Object.fromEntries(shots.map((s) => [s.id, s.at / BAR])),
    frame(t) { let i = shots.length - 1; while (i && t < shots[i].at) i--; const s = shots[i], next = shots[i + 1]; punch(s, t); shot(s, t); if (next && t > next.at - W) { const k = smooth(next.at - W, next.at, t), draw = (o) => shot(next, t, o); if (s.dive) iris(k, gate, true, draw); else if (next.rise) iris(k, [LW / 2, LH / 2], false, draw); else wipe(k, draw); } },
    /** The title card's picture, for the loop: the first shot in the cover's framing. */
    cover(u) { const k = card.k; card.k = 1; punch(shots[0], u); shot(shots[0], u); card.k = k; } };
}
