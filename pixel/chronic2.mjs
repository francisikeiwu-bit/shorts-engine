// Repeated use, the short cut Francis asked for on 2026-12-30: the first hit is a 15-second recap, then the chronic part as he approved it.
import { smooth } from './lib.mjs';
import { frame as once, shotAt, BAR } from './cocaine.mjs';
import { frame as full, mapShot, MAP, DUR as FULL } from './chronic.mjs';
import { rig, wipe, stamp, run } from './stage.mjs';

// [first bar in the single-use video, bars]: the line, landing in the nose, pumps jammed and flood, euphoria, crash. The same cuts are in sound_chronic2.py.
const CUTS = [[0, 2], [4, 1], [16.5, 2], [31, 2], [37, 1]], W = 0.24; let n = 0;
const REC = CUTS.map(([from, bars]) => { const r = { at: n * BAR, end: (n + bars) * BAR, src: from * BAR }; n += bars; return r; });
export const R = n * BAR, DUR = R + FULL - MAP;
export function frame(t) {
  if (t >= R) { rig.stamp = null; return full(t - R + MAP); }
  let i = REC.length - 1; while (i && t < REC[i].at) i--; const s = REC[i], next = REC[i + 1];
  rig.stamp = [0.2, 'THE FIRST TIME', 'pause']; once(s.src + t - s.at, true); if (t > 0) stamp(t);
  if (t > s.end - W) wipe(smooth(s.end - W, s.end, t), (o) => { if (!next) return mapShot(t - R + MAP, o); const u = next.src + t - next.at; shotAt(next.src)(u, o); });
  rig.stamp = null;
}
if (process.argv[1]?.endsWith('chronic2.mjs')) await run(frame, DUR, process.argv.slice(2));
