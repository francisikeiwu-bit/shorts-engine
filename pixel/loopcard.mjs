// Looping title card: the episode's cover, moving, on the front of the video, with the ending running back into it.
// node pixel/loopcard.mjs <trauma|adhd|cocaine|chronic> --head seconds out.mp4       the card, then the episode from 0 to `seconds`
// node pixel/loopcard.mjs <trauma|adhd> --tail seconds out.mp4       the episode from `seconds` to its end, arriving at the card
// node pixel/loopcard.mjs <trauma|adhd> --still -0.93,0,74.9 prefix  negative times are inside the card
import { spawn } from 'node:child_process';
import { clamp, lerp, smooth, BEAT, bayer } from './lib.mjs';
import { FPS, OW, OH, S, BX, BY, LW, LH, FIT, out, card, project, wipe } from './stage.mjs';
import { makeHeart } from './heart.mjs';
import { layer, title, brand, alarm, flood, CREAM, ICE, GOLD, RED } from './cover.mjs';

export const FRAMES = Math.round(2 * BEAT * FPS), C = FRAMES / FPS; // two beats
const EP = {
  trauma: { mod: './trauma.mjs', at: [212, 304, 1], veil: [[8, 8, 26], (y) => 0.93 * smooth(300, 190, y) + 0.75 * smooth(540, 640, y)],
    paint: (s, car, u) => { if (card.k > 0.01) alarm(s, car, card.k, (((u + 10) * 56) % 64)); },
    lines: [() => title('WHY YOUR BRAIN', 118, 4, CREAM), () => title('REPLAYS', 156, 5, CREAM), () => title('TRAUMA', 202, 8, RED)] },
  adhd: { mod: './adhd.mjs', at: [219, 318, 1.25], veil: [[10, 14, 34], (y) => 0.94 * smooth(275, 180, y) + 0.8 * smooth(560, 640, y)],
    lines: [() => title("WHY YOU'VE READ", 122, 3, CREAM), () => title('THIS LINE', 152, 5, CREAM), (n) => title(n === 1 ? '1 TIME' : `${n} TIMES`, 198, 7, GOLD)], count: 6 },
  cocaine: { mod: './cocaine.mjs', at: [238, 392, 1.12], veil: [[26, 6, 44], (y) => 0.92 * smooth(265, 140, y) + 0.8 * smooth(520, 640, y)],
    paint: (s, club, u, pose) => { if (card.k > 0.01) flood(s, club, pose, card.k, Math.floor((u + 10) * 30)); },
    lines: [() => title('YOUR FIRST LINE OF', 124, 3, CREAM), () => title('C*CAINE', 156, 7, ICE), () => title('FROM THE INSIDE', 220, 3, CREAM)], hop: 2 },
  // the card is another place than the opening, so it arrives and leaves with the channel's split wipe
  chronic: { mod: './chronic.mjs', at: [236, 372, 1.12], veil: [[14, 5, 24], (y, x) => 0.95 * smooth(300, 170, y) + 0.85 * smooth(560, 640, y) + 0.5 * smooth(140, 240, Math.hypot(x - 180, (y - 390) * 0.8))],
    scene: (u, opt) => { heart ??= makeHeart(); const b = (((u + C) % BEAT) + BEAT) % BEAT, z = 1.12 * (1 + 0.05 * squeeze(b)); project(heart.draw(u + 20, { beat: squeeze(b), tight: 0.4, clot: 1, dead: 0.72, flow: 0.5 }), { x: 236, y: 372, z }, u, { ...opt, sway: 0 }); },
    lines: [() => title('WHAT YEARS OF', 122, 4, CREAM), () => title('C*CAINE', 162, 7, RED), () => title('DO TO YOUR BODY', 226, 3, CREAM)], hop: 2 },
};
Object.assign(EP, {
  // the card is the opening shot, but the ending is another place: the front blends out of the card, the back wipes open to it
  song: { mod: './song.mjs', at: [304, 136, 1.6], high: true, same: true, veil: [[24, 4, 14], (y) => 0.93 * smooth(300, 190, y) + 0.8 * smooth(540, 640, y)],
    scene: (u) => cover0(u), lines: [() => title('WHAT YOUR BRAIN', 122, 3, CREAM), () => title('KEEPS', 152, 9, GOLD), () => title('FOR 80 YEARS', 224, 4, CREAM)], hop: 2 },
});
let heart; const squeeze = (b) => Math.exp(-((b / 0.13 - 0.7) ** 2)) + 0.4 * Math.exp(-((b / 0.1 - 2.6) ** 2));
EP.chronic2 = { ...EP.chronic, mod: './chronic2.mjs' };
const [name, mode, when, dest] = process.argv.slice(2), RP = { CREAM, ICE, GOLD, RED };
if (!EP[name]) { // episodes made with tale.mjs carry their own card: export const CARD = { at, lines: [[words, y, size, colour]], hop }
  const { CARD } = await import(`./${name}.mjs`);
  EP[name] = { mod: `./${name}.mjs`, high: true, same: true, scene: (u) => cover0(u), veil: [[10, 8, 22], (y) => 0.93 * smooth(300, 190, y) + 0.8 * smooth(560, 640, y)], ...CARD, lines: CARD.lines.map(([w, y, k, c]) => () => title(w, y, k, RP[c])) };
}
const ep = EP[name], { frame, DUR, cover: cover0 } = await import(ep.mod);
const crop = (l) => { let y0 = LH, y1 = 0; for (let i = 0; i < l.a.length; i++) if (l.a[i] > 0) { const y = Math.floor(i / LW); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } return { ...l, y0, y1 }; };
const made = {}, sheet = (k, f) => (made[k] ??= crop(layer(LW, LH, f)));
function lay(l, dy) { const by = BY * S + dy, bx = BX * S; for (let Y = Math.max(0, l.y0 * S + by); Y < Math.min(OH, (l.y1 + 1) * S + by); Y++) for (let X = bx; X < OW - bx; X++) { const i = Math.floor((Y - by) / S) * LW + Math.floor((X - bx) / S), a = l.a[i]; if (a > 0) { const q = (Y * OW + X) * 3; for (let j = 0; j < 3; j++) out.d[q + j] += (l.d[i * 3 + j] - out.d[q + j]) * a; } } }
Object.assign(card, { x: ep.at[0], y: ep.high ? ep.at[1] : Math.max(ep.at[1], 324 / ep.at[2]), z: ep.at[2] });

/** u: seconds from the start of the episode, so the card is -C..0. The tail passes u - C - DUR. */
const cover = (u) => smooth(-C - 0.5, -C, u) * (1 - smooth(-0.24, 0.3, u));
/** Each line drops in one after the other just before the loop, bottom one first, and leaves upwards, top one first. */
const place = (u, n) => { const i = clamp((u + C + 0.52 - n * 0.1) / 0.24), o = clamp((u + 0.2 - (3 - n) * 0.05) / 0.2); return i <= 0 || o >= 1 ? null : -Math.round(lerp(0, 760, (1 - i) ** 3 + o ** 3)); };
const stage = new Float32Array(OW * OH * 3);
/** Split wipe from the picture on show to whatever `next` paints. */
function openTo(q, paint) { stage.set(out.d); paint(); const next = out.d.slice(); out.d.set(stage); wipe(q, ({ x0, x1 }) => { for (let y = 0; y < OH; y++) out.d.set(next.subarray((y * OW + x0) * 3, (y * OW + x1) * 3), (y * OW + x0) * 3); }); }
function shade(k) { const [col, f] = ep.veil; for (let y = 0; y < OH; y++) for (let x = 0; x < OW; x++) { const X = Math.floor(x / S) - BX, Y = Math.floor(y / S) - BY, v = clamp(f(Y, X)) * k; if (v <= 0) continue; const q = Math.min(1, Math.floor(v * 10 + bayer(X + BX, Y + BY)) / 10), i = (y * OW + x) * 3; for (let j = 0; j < 3; j++) out.d[i + j] += (col[j] - out.d[i + j]) * q; } }
export function draw(t, tail) {
  const u = tail ? t - DUR - C : t, k = cover(u); card.shift = tail ? C : 0;
  if (!ep.scene || (ep.same && !tail)) { card.k = k; card.paint = ep.paint; frame(t); if (k > 0) shade(k); }
  else if (tail) { card.k = 0; frame(t); const q = smooth(-C - 0.5, -C - 0.12, u); if (q > 0) openTo(q, () => { ep.scene(u, {}); shade(1); }); }
  else if (u < 0) { ep.scene(u, {}); shade(1); const q = smooth(-0.3, 0, u); if (q > 0) { openTo(q, () => frame(t)); } }
  else frame(t);
  const beat = (((u + C) % BEAT) + BEAT) % BEAT, hop = u < -C ? 0 : Math.round(-8 * Math.exp(-9 * beat) * smooth(0, 0.05, beat)), n = ep.count ? clamp(Math.ceil((u + C + 0.36) / 0.07), 1, ep.count) : 0;
  const all = [['brand', () => brand(88)], ...ep.lines.map((f, i) => [`${i}${i === 2 ? n : ''}`, () => f(n)])];
  all.forEach(([id, f], i) => { const dy = place(u, 3 - i); if (dy !== null) lay(sheet(id, f), dy + (i === (ep.hop ?? 3) ? hop : 0)); });
}
const enc = (args) => spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${OW}x${OH}`, '-r', `${FPS}`, '-i', '-', ...args], { stdio: ['pipe', 'inherit', 'inherit'] }), closed = (p) => new Promise((r) => p.on('close', r));
if (mode === '--still') for (const s of when.split(',').map(Number)) { const p = enc(['-vf', FIT, '-frames:v', '1', `${dest}${s}.png`]); draw(s, s > DUR / 2); p.stdin.end(Buffer.from(out.d)); await closed(p); }
else {
  const tail = mode === '--tail', a = tail ? Math.round(when * FPS) : -FRAMES, b = tail ? Math.round(DUR * FPS) : Math.round(when * FPS);
  const p = enc(['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-threads', '2', '-vf', FIT, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', dest]);
  for (let f = a; f < b; f++) { draw(f / FPS, tail); if (!p.stdin.write(Buffer.from(out.d))) await new Promise((r) => p.stdin.once('drain', r)); } p.stdin.end(); await closed(p);
}
