import React from 'react';
import {ThreeCanvas} from '@remotion/three';
import {AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Captions} from './components/Captions';
import {Logo, Question, Stamp, Title} from './components/Overlays';
import {BeatScene, type PingEvent} from './three/Scene';
import {allWords, estimateTimeline} from './timing';
import type {Beat, RealityProps, TimedBeat, Track} from './types';

// When lies "ping": on each spoken "Ping", else from the beat's fx (matches engine/sound.py timing).
const pingsFor = (beat: Beat, tb: TimedBeat): PingEvent[] => {
  const fx = beat.shot.fx ?? [];
  const words = tb.lines.flatMap((l) => l.words ?? []);
  const dur = tb.end - tb.start;
  const spoken = words.filter((w) => /^ping/i.test(w.word)).map((w) => ({who: 'hero' as const, at: w.start - tb.start}));
  if (spoken.length) return spoken;
  const out: PingEvent[] = [];
  if (fx.includes('ping')) out.push({who: 'hero', at: dur * 0.55});
  if (fx.includes('ping_many')) {
    const ends = words.filter((w) => /[.?!]$/.test(w.word)).map((w) => w.end - tb.start);
    (ends.length >= 2 ? ends : [0.25, 0.55, 0.7, 0.85].map((k) => k * dur)).forEach((at) => out.push({who: 'hero', at}));
  }
  if (fx.includes('ping_few')) [0.3, 0.5, 0.72].forEach((k, i) => out.push({who: i * 7 + 2, at: k * dur}));
  return out;
};

const BeatView: React.FC<{beat: Beat; tb: TimedBeat; track: Track; index: number; frames: number; firstStamp: boolean}> = ({beat, tb, track, index, frames, firstStamp}) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const t = frame / fps;
  const p = frame / frames;
  const fade = interpolate(frame, [0, 4], [0.4, 1], {extrapolateRight: 'clamp'});
  const ov = beat.shot.overlay;
  return (
    <AbsoluteFill style={{opacity: fade}}>
      <ThreeCanvas width={width} height={height} shadows camera={{fov: 50, near: 0.1, far: 600, position: [0, 3, 10]}} gl={{antialias: true}}>
        <BeatScene shot={beat.shot} track={track} t={t + index * 0.37} p={p} frame={frame} seed={index * 13 + 5} pings={pingsFor(beat, tb).map((e) => ({...e, at: e.at + index * 0.37}))} />
      </ThreeCanvas>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.28) 0%, rgba(0,0,0,0) 28%, rgba(0,0,0,0) 70%, rgba(0,0,0,0.3) 100%)'}} />
      {ov?.kind === 'title' && <Title text={ov.text} />}
      {beat.stamp && <Stamp text={beat.stamp} tier={beat.tier} beatFrames={frames} first={firstStamp} />}
      {ov?.kind === 'question' && <Question text={ov.text} />}
      {ov?.kind === 'logo' && <Logo />}
    </AbsoluteFill>
  );
};

export const Reality: React.FC<RealityProps> = ({script, timeline, audioSrc, track}) => {
  const {fps} = useVideoConfig();
  const tl = timeline ?? estimateTimeline(script as never);
  const words = allWords(tl, 'narrator');
  const logoBeats = tl.beats.filter((_, i) => script.beats[i]?.shot.overlay?.kind === 'logo' || script.beats[i]?.shot.overlay?.kind === 'question');
  const shown = words.filter((w) => !logoBeats.some((b) => w.start >= b.start && w.start < b.end));
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {tl.beats.map((b, i) => {
        const from = Math.round(b.start * fps);
        const frames = Math.max(1, Math.round(b.end * fps) - from);
        const beat = script.beats[i];
        const firstStamp = !!beat.stamp && script.beats[i - 1]?.stamp !== beat.stamp;
        return (
          <Sequence key={i} from={from} durationInFrames={frames}>
            <BeatView beat={beat} tb={b} track={track} index={i} frames={frames} firstStamp={firstStamp} />
          </Sequence>
        );
      })}
      <Captions words={shown} />
      {audioSrc ? <Audio src={staticFile(audioSrc)} /> : null}
    </AbsoluteFill>
  );
};
