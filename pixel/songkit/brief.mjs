// The story of a short, written down for the music: node pixel/songkit/brief.mjs NAME [brief.json] [--mood club]
// Times come from the short's own CUES, feeling from its labels and from how hard each shot pumps. A short may export
// MUSIC = { mood: 'club', scenes: { shotId: 'calm', ... } } to say it itself. Reads the short, changes nothing in it.
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2), pick = (k) => { const i = args.indexOf(k); return i < 0 ? null : args.splice(i, 2)[1]; };
const mood = pick('--mood'), [name, out] = args, file = join(resolve(dirname(fileURLToPath(import.meta.url)), '..'), `${name}.mjs`);
process.argv.splice(1, process.argv.length, 'x');
const m = await import(file), { BAR } = await import(join(dirname(file), 'tale.mjs')), src = readFileSync(file, 'utf8');
const CARD = 28 / 30; // the title card runs first, so everything in the story comes this much later in the finished video
const say = m.MUSIC ?? {}, ids = Object.entries(m.CUES).sort((a, b) => a[1] - b[1]);
const shots = ids.map(([id, bar], i) => {
  const a = src.indexOf(`id: '${id}'`), z = i + 1 < ids.length ? src.indexOf(`id: '${ids[i + 1][0]}'`) : src.indexOf(']);', a), t = src.slice(a, z > a ? z : a + 1500);
  return { id, at: bar * BAR, pump: +(t.match(/pump: ([\d.]+)/)?.[1] ?? 0.02), slow: /icon: 'slow'/.test(t), text: [...t.matchAll(/'([A-Z0-9][A-Z0-9 ,.*'%-]{3,})'/g)].map((v) => v[1]).join(' ') };
});
const CRISIS = /ARREST|STROKE|PSYCHOSIS|COMA|COLLAPS|FAILURE|ATTACK|SEIZURE|RUPTURE|ARRHYTHMIA|HAEMORRHAGE|HEMORRHAGE|OVERHEAT|HEATSTROKE|CANNOT BREATHE|STOPS BREATHING|PASSES OUT|SYNDROME/;
const CALM = /SLEEP|REST\b|HEAL|RECOVER|REPAIR|WASH|CLEAR|HOSPITAL|DOCTOR|SETTLE|WEARS OFF|TREAT|BACK TO NORMAL|FRESH/;
const DARK = /DAMAGE|SCAR|TOXI|POISON|CRASH|MONTHS|YEARS|CRAVING|FADES|DIE|DEATH|INFLAM|STARV|SHRINK|NUMB|DRY|CLOT|LOSS|WEAK|STILL TIRED|AGAIN/;
const pumps = shots.map((s) => s.pump).sort((a, b) => a - b), high = pumps[Math.floor(pumps.length * 0.8)], mid = pumps[Math.floor(pumps.length * 0.5)];
let scenes = shots.map((s, i) => ({ at: +(i ? s.at + CARD : 0).toFixed(3), id: s.id, mood: say.scenes?.[s.id] ?? (i === 0 ? 'groove' : i === shots.length - 1 ? 'end' : CRISIS.test(s.text) ? 'crisis' : CALM.test(s.text) && i > shots.length / 2 ? 'calm' : DARK.test(s.text) ? 'dark' : s.pump >= high ? 'drop' : s.pump >= mid ? 'build' : 'groove') }));
// one mood per stretch: join neighbours that feel the same, and let no stretch be shorter than about two bars
scenes = scenes.filter((s, i) => i === 0 || s.mood !== scenes[i - 1].mood);
const end = m.DUR + CARD, rank = { crisis: 5, drop: 4, calm: 3, dark: 2, build: 1, groove: 0, end: 3 };
for (let k = 0; k < scenes.length && scenes.length > 3;) {
  const len = (scenes[k + 1]?.at ?? end) - scenes[k].at;
  if (len >= 3.6 || scenes[k].mood === 'crisis' && len >= 2) { k++; continue; }
  const p = scenes[k - 1], n = scenes[k + 1];
  if (!n || p && rank[p.mood] >= rank[n.mood]) scenes.splice(k, 1); else { n.at = scenes[k].at; scenes.splice(k, 1); }
  scenes = scenes.filter((s, i) => i === 0 || s.mood !== scenes[i - 1].mood); k = Math.max(0, k - 1);
}
const words = `${name} ${shots.map((s) => s.text).join(' ')} ${(m.CARD?.lines ?? []).map((l) => l[0]).join(' ')}`;
const guess = /CLUB|PARTY|RAVE|BAR\b|DANCE|DRINK|COCKTAIL/.test(words) ? 'club' : /GYM|WORKOUT|STEROID/.test(words) ? 'gym' : /GRIEF|DEPRESS|LONEL|HEARTBREAK|TRAUMA/.test(words) ? 'sad' : /PANIC|FEAR|STRESS|ANXI/.test(words) ? 'tense' : /SLEEP|DREAM|LULL/.test(words) && !/CRASH|CAFE/.test(words) ? 'calm' : 'curious';
const brief = { short: name, length: +end.toFixed(3), mood: mood ?? say.mood ?? guess, energy: +Math.min(1, 0.35 + high * 8).toFixed(2), credit_room: say.credit_room ?? 60, words: [...new Set(words.split(/\s+/))].slice(0, 200), scenes };
if (out) writeFileSync(out, JSON.stringify(brief, null, 1)); else console.log(JSON.stringify(brief, null, 1));
