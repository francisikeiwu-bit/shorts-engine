// The sample video of sound_tunes.py: each tune's name, its notes rolling past, and the sound underneath. DATA=out.json (tunes_data.py) node pixel/tunes.mjs --part 0 12 out.mp4
import { readFileSync } from 'node:fs';
import { clamp, lerp, smooth, text, textW, rng } from './lib.mjs';
import { LW, LH, hud, run } from './stage.mjs';

const D = JSON.parse(readFileSync(process.env.DATA, 'utf8')), LEN = 18.75, X0 = 110, SPEED = 74;
const TUNES = [
  { name: ['CAN-CAN'], by: 'OFFENBACH', say: 'A RUSH', hue: [255, 110, 170], sky: [[58, 14, 52], [20, 8, 34]] },
  { name: ['TOCCATA', 'IN D MINOR'], by: 'BACH', say: 'A BAD TRIP', hue: [176, 120, 255], sky: [[34, 12, 66], [10, 6, 26]] },
  { name: ['THE BLUE', 'DANUBE'], by: 'STRAUSS', say: 'LAUGHING GAS', hue: [96, 190, 255], sky: [[12, 40, 78], [8, 12, 36]] },
  { name: ['TURKISH', 'MARCH'], by: 'MOZART', say: 'ONE CAN TOO MANY', hue: [255, 190, 70], sky: [[66, 34, 10], [26, 10, 22]] },
  { name: ['SWAN LAKE'], by: 'TCHAIKOVSKY', say: 'WARM, THEN UNDER', hue: [130, 230, 220], sky: [[10, 46, 58], [6, 10, 30]] },
  { name: ['FUR ELISE'], by: 'BEETHOVEN', say: 'HEARTBREAK', hue: [255, 104, 92], sky: [[62, 14, 26], [20, 8, 28]] },
];
const DUR = TUNES.length * LEN, S = rng(7), stars = Array.from({ length: 60 }, () => [S() * 396, S() * 704, 0.2 + S() * 0.6, S() * 6]);
const mid = (s, y, c, k) => { text(hud, s, Math.round((LW - textW(s, k)) / 2) + 2, y + 2, [6, 4, 16], k); text(hud, s, Math.round((LW - textW(s, k)) / 2), y, c, k); };
function frame(t) {
  const i = Math.min(TUNES.length - 1, Math.floor(t / LEN)), q = TUNES[i], u = t - i * LEN, beat = Math.exp(-7 * ((t / 0.46875) % 1)), [a, b] = q.sky;
  for (let y = -32; y < LH + 32; y += 8) hud.rect(-18, y, LW + 36, 8, a.map((v, n) => lerp(v, b[n], clamp((y + 32) / 560))));
  for (const [x, y, v, p] of stars) hud.rect(Math.round(x - 18), Math.round(y - 32), 2, 2, q.hue, v * (0.5 + 0.5 * Math.sin(t * 1.5 + p)));
  // the tune rolls past a line in the middle
  const [lo, hi] = [58, 99], Y = (m) => Math.round(410 - ((m - lo) / (hi - lo)) * 190);
  hud.rect(X0, 206, 2, 218, q.hue, 0.35 + 0.5 * beat);
  for (const [s, m, d] of D.notes) {
    if (s < i * LEN - 0.01 || s >= (i + 1) * LEN) continue;
    const x = X0 + (s - t) * SPEED, w = Math.max(5, d * SPEED - 3); if (x > LW + 18 || x + w < -18) continue;
    const on = t >= s && t < s + d, gone = t >= s + d; hud.rect(Math.round(x), Y(m) - (on ? 2 : 0), Math.round(w), on ? 11 : 7, on ? [255, 250, 236] : q.hue, gone ? 0.35 : on ? 1 : 0.8);
    if (on) hud.rect(Math.round(x) - 3, Y(m) - 5, Math.round(w) + 6, 17, q.hue, 0.3);
  }
  const B = D.bands[Math.min(D.bands.length - 1, Math.round(t * 30))];
  B.forEach((v, n) => { const h = Math.round(v * 110 / 6) * 6, x = 22 + n * 16; for (let y = 0; y < h; y += 6) hud.rect(x, 560 - y, 12, 4, y > 78 ? [255, 250, 236] : q.hue, 0.9); hud.rect(x, 566, 12, 2, q.hue, 0.5); });
  const k = smooth(0, 0.35, u), top = q.name.length > 1 ? 84 : 102;
  q.name.forEach((s, n) => mid(s, Math.round(top + n * 40 - 14 * (1 - k)), [255, 248, 230], textW(s, 5) > LW - 30 ? 4 : 5));
  mid(q.by, 172, q.hue, 2); mid(q.say, 590, q.hue, 2);
  TUNES.forEach((_, n) => hud.rect(LW / 2 - 45 + n * 16, 56, 10, 6, n === i ? [255, 248, 230] : q.hue, n === i ? 1 : 0.35));
}
await run(frame, DUR, process.argv.slice(2));
