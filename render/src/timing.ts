import type {Script, Timeline, Word} from './types';

// Without a voiced timeline, estimate line and word timing from the script's planned beats.
export const estimateTimeline = (script: Script): Timeline => ({
  duration: script.beats[script.beats.length - 1].t[1],
  beats: script.beats.map((b, index) => {
    const [start, end] = b.t;
    const total = b.lines.reduce((n, l) => n + l.text.split(/\s+/).length, 0) || 1;
    const usable = Math.max(0.5, end - start - 0.4);
    let cursor = start + 0.15;
    return {
      index,
      start,
      end,
      lines: b.lines.map((l) => {
        const tokens = l.text.split(/\s+/);
        const duration = (usable * tokens.length) / total;
        const per = duration / tokens.length;
        const words: Word[] = tokens.map((w, i) => ({word: w, start: cursor + i * per, end: cursor + (i + 1) * per - 0.03}));
        const line = {speaker: l.speaker, text: l.text, start: cursor, duration, words};
        cursor += duration + 0.1;
        return line;
      }),
    };
  }),
});

export const allWords = (tl: Timeline, speaker?: string): Word[] =>
  tl.beats.flatMap((b) => b.lines.flatMap((l, li) =>
    speaker && l.speaker !== speaker ? [] : (l.words ?? []).map((w) => ({...w, lineId: `${b.index}-${li}`}))));

// Mouth openness 0..1 for a speaker at absolute time `now`.
export const talkAmount = (tl: Timeline, speaker: string, now: number): number => {
  for (const b of tl.beats) {
    if (now < b.start || now > b.end) continue;
    for (const l of b.lines) {
      if (l.speaker !== speaker || now < l.start || now > l.start + l.duration) continue;
      const w = (l.words ?? []).find((x) => now >= x.start && now <= x.end);
      if (!w) return 0.1;
      const k = (now - w.start) / Math.max(0.05, w.end - w.start);
      return 0.35 + 0.65 * Math.abs(Math.sin(k * Math.PI * Math.max(1, Math.round(w.word.length / 3))));
    }
  }
  return 0;
};
