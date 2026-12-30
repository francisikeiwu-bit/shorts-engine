// The shared machinery of the daily shorts: a list of shots on the beat, each with its own camera, labels, stamp and punch.
import { clamp, lerp, smooth, BEAT } from './lib.mjs';
import { P } from './palette.mjs';
import { LW, LH, OW, OH, S, out, hud, rig, card, lean, cam, toScreen, project, wipe, stamp, place, event, tag, motes } from './stage.mjs';

export const BAR = 4 * BEAT, TEAL = [70, 205, 172], ROSE = [255, 130, 200], VIO = [180, 146, 240], RED = [255, 96, 72], BLUE = [110, 170, 255], GOLD = P.amber, ICE = P.ice;
export const thump = (t) => { const f = (((t % BEAT) + BEAT) % BEAT) / BEAT; return Math.exp(-(((f - 0.08) / 0.09) ** 2)) + 0.45 * Math.exp(-(((f - 0.42) / 0.09) ** 2)); }, pulse = (t) => Math.exp(-7 * ((((t % BEAT) + BEAT) % BEAT) / BEAT));
/** Big label: from second a of the shot (to second b), what happens, what that means, where it points: [x, y] in the scene or the name of a point the scene returns. */
export const E = (a, str, sub, at, col = GOLD, b, ly = 118) => ({ k: 'E', a, b, str, sub, at, ly, col });
/** Small anatomy label pinned to the left or right margin. */
export const N = (a, str, at, sd, ly, b) => ({ k: 'N', a, b, str, at, sd, ly });

/** shots: [{ bars, id, draw(u, t, k) -> [picture, points], from, to: [x, y, zoom] (or cam: [[second, x, y, zoom], ...]), time, icon, where, labels, pump, bulge, sway, dust, over(t, u, toScreenPoint) }] */
export function tale(shots) {
  const W = 0.24; let n = 0; for (const s of shots) { s.at = n * BAR; s.len = s.bars * BAR; n += s.bars; } const DUR = n * BAR;
  /** Scenes painted wide are not tall enough for a phone: fall away into the dark above and below. */
  const fall = (K, h) => { const y0 = (0 - K.y) * K.z * S + OH / 2, y1 = (h - K.y) * K.z * S + OH / 2, m = 46 * K.z * S; if (y0 <= 0 && y1 >= OH) return; for (let y = 0; y < OH; y++) { const k = Math.min(y0 > 0 ? smooth(y0, y0 + m, y) : 1, y1 < OH ? 1 - smooth(y1 - m, y1, y) : 1); if (k >= 1) continue; for (let i = y * OW * 3; i < (y + 1) * OW * 3; i++) out.d[i] = lerp([7, 6, 18][i % 3], out.d[i], k); } };
  function shot(s, t, o = {}) {
    const u = t - s.at, [buf, pts = {}] = s.draw(u, t, clamp(u / s.len)), keys = s.cam || [[-0.3, ...s.from], [s.len, ...s.to]], K = lean(cam(keys, u, buf.w, buf.h));
    project(buf, K, t, { sway: s.sway || 0, ...o }); fall(K, buf.h); if (o.x0 !== undefined) return;
    const A = (p) => { if (typeof p === 'string') p = pts[p]; if (typeof p === 'function') p = p(u, t); return toScreen(K, p[0], p[1]); };
    if (s.dust) motes(t, s.dust, smooth(0, 0.6, u)); if (s.over) s.over(t, u, A); if (card.k > 0.02) return;
    const first = shots.find((r) => r.time === s.time); if (s.time) stamp(t, first.at, s.time, s.icon || 'fast'); if (s.where) place(t, s.at + 0.05, s.where);
    for (const l of s.labels || []) { const a = s.at + l.a, b = s.at + (l.b ?? s.len - W + 0.05), [x, y] = A(l.at).map((v, i) => clamp(v, 10, (i ? LH : LW) - 10)), w = Math.max(l.str.length * 12 + 20, l.sub ? l.sub.length * 8 + 20 : 0); if (w > LW - 26) throw new Error(`too wide: ${l.str} / ${l.sub}`); if (l.k === 'E') event(t, a, b, l.str, x, y, clamp(x - w / 2, 13, LW - 13 - w), l.ly, l.col, l.sub); else tag(t, a, b, l.str, [x, y], l.sd, l.ly); }
  }
  const punch = (s, t) => { rig.pump = (s.pump ?? 0.02) * pulse(t); rig.bulge = (s.bulge || 0) * pulse(t); };
  return { DUR, shots, CUES: Object.fromEntries(shots.map((s) => [s.id, s.at / BAR])),
    frame(t) { let i = shots.length - 1; while (i && t < shots[i].at) i--; const s = shots[i], next = shots[i + 1]; punch(s, t); shot(s, t); if (next && t > next.at - W) wipe(smooth(next.at - W, next.at, t), (o) => shot(next, t, o)); },
    /** The title card's picture, for the loop: the first shot in the cover's framing. */
    cover(u) { const k = card.k; card.k = 1; punch(shots[0], u); shot(shots[0], u); card.k = k; } };
}
