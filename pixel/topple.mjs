// Someone falls: the figure is drawn on its own, turned about a point, and laid into the room.
import { Buf } from './lib.mjs';
const key = new Buf(760, 400);
/** draw(buffer) paints the upright figure; it turns by a about [px, py] and that point moves to [tx, ty]. Returns where any point of the figure went. */
export function topple(b, draw, a, [px, py], [tx, ty]) {
  key.d.fill(0); for (let i = 1; i < key.d.length; i += 3) key.d[i] = 255; const f = draw(key), c = Math.cos(a), n = Math.sin(a);
  for (let y = 0; y < b.h; y++) for (let x = 0; x < b.w; x++) { const dx = x - tx, dy = y - ty, sx = Math.round(px + dx * c + dy * n), sy = Math.round(py - dx * n + dy * c); if (sx < 0 || sy < 0 || sx >= 760 || sy >= 400) continue; const i = (sy * 760 + sx) * 3; if (key.d[i] === 0 && key.d[i + 1] > 250 && key.d[i + 2] === 0) continue; b.set(x, y, [key.d[i], key.d[i + 1], key.d[i + 2]]); }
  return [f, ([x, y]) => [tx + (x - px) * c - (y - py) * n, ty + (x - px) * n + (y - py) * c]];
}
