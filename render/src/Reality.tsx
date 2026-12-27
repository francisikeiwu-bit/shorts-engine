import React from 'react';
import {ThreeCanvas} from '@remotion/three';
import {AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Captions} from './components/Captions';
import {Logo, Question, Stamp, Title} from './components/Overlays';
import {BeatScene, type PingEvent} from './three/Scene';
import {allWords, estimateTimeline} from './timing';
import type {Beat, BeatEvents, Gear, LieEffect, RealityProps, TimedBeat, Track} from './types';

// Fallback when the props carry no events: same rule as engine/pings.py (a lie pings just after it's said).
const eventsFor = (beat: Beat, tb: TimedBeat): BeatEvents => {
  const talk = tb.lines.filter((l) => l.speaker !== 'narrator').map((l) => ({who: l.speaker, start: l.start - tb.start, end: l.start + l.duration - tb.start, text: l.text, lie: l.lie, think: l.think}));
  const lies = talk.filter((l) => l.lie).map((l) => ({at: l.end + 0.08, who: l.who}));
  if (lies.length) return {pings: lies, talk};
  const fx = beat.shot.fx ?? [];
  const dur = tb.end - tb.start;
  const pings: BeatEvents['pings'] = [];
  const who = beat.shot.hero ? 'hero' : 'crowd';
  if (fx.includes('ping')) pings.push({at: dur * 0.55, who});
  if (fx.includes('ping_many')) (beat.shot.hero ? [0.25, 0.45, 0.7, 0.85] : [0.05, 0.13, 0.2, 0.28, 0.36, 0.45]).forEach((k) => pings.push({at: dur * k, who}));
  if (fx.includes('ping_few')) [0.3, 0.5, 0.72].forEach((k, i) => pings.push({at: dur * k, who: `crowd${i * 7 + 2}`}));
  return {pings, talk};
};

const BeatView: React.FC<{beat: Beat; tb: TimedBeat; track: Track; index: number; frames: number; firstStamp: boolean; stampSub?: string; events: BeatEvents; castSeed: number; models: Record<string, number>; gear: Record<string, Gear>; lieFx: LieEffect}> = ({beat, tb, track, index, frames, firstStamp, stampSub, events, castSeed, models, gear, lieFx}) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const t = frame / fps;
  const p = frame / frames;
  const fade = interpolate(frame, [0, 4], [0.4, 1], {extrapolateRight: 'clamp'});
  const ov = beat.shot.overlay;
  return (
    <AbsoluteFill style={{opacity: fade}}>
      <ThreeCanvas width={width} height={height} shadows camera={{fov: 50, near: 0.1, far: 600, position: [0, 3, 10]}} gl={{antialias: true}}>
        <BeatScene shot={beat.shot} track={track} t={t + index * 0.37} local={t} p={p} frame={frame} seed={index * 13 + 5} events={events} castSeed={castSeed} models={models} gear={gear} lieFx={lieFx} />
      </ThreeCanvas>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.28) 0%, rgba(0,0,0,0) 28%, rgba(0,0,0,0) 70%, rgba(0,0,0,0.3) 100%)'}} />
      {ov?.kind === 'title' && <Title text={ov.text} />}
      {beat.stamp && <Stamp text={beat.stamp} tier={beat.tier} sub={stampSub} beatFrames={frames} first={firstStamp} />}
      {ov?.kind === 'question' && <Question text={ov.text} />}
      {ov?.kind === 'logo' && <Logo />}
    </AbsoluteFill>
  );
};

export const Reality: React.FC<RealityProps> = ({script, timeline, audioSrc, track, events}) => {
  const {fps} = useVideoConfig();
  // each named character keeps one cast model for the whole video (script cast entries carry it)
  const models: Record<string, number> = Object.fromEntries((script.cast ?? []).filter((c) => c.model).map((c) => [c.id, c.model as number]));
  const gear: Record<string, Gear> = Object.fromEntries((script.cast ?? []).filter((c) => c.gear).map((c) => [c.id, c.gear as Gear]));
  const tl = timeline ?? estimateTimeline(script as never);
  const words = allWords(tl, 'narrator');
  const logoBeats = tl.beats.filter((_, i) => script.beats[i]?.shot.overlay?.kind === 'logo' || script.beats[i]?.shot.overlay?.kind === 'question');
  const shown = words.filter((w) => !logoBeats.some((b) => w.start >= b.start && w.start < b.end));
  // a stamp's small line comes from the overlay that introduces it ("AGE 16" / "FIRST LOVE"), else its tier
  const stampSubs: Record<string, string> = {};
  for (const b of script.beats) if (b.stamp && b.shot.overlay?.kind === 'stamp' && b.shot.overlay.sub) stampSubs[b.stamp] ??= b.shot.overlay.sub;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {tl.beats.map((b, i) => {
        const from = Math.round(b.start * fps);
        const frames = Math.max(1, Math.round(b.end * fps) - from);
        const beat = script.beats[i];
        const firstStamp = !!beat.stamp && script.beats[i - 1]?.stamp !== beat.stamp;
        return (
          <Sequence key={i} from={from} durationInFrames={frames}>
            <BeatView beat={beat} tb={b} track={track} index={i} frames={frames} firstStamp={firstStamp} stampSub={beat.stamp ? stampSubs[beat.stamp] : undefined} events={events?.[i] ?? eventsFor(beat, b)} castSeed={[...script.id].reduce((a, c) => a + c.charCodeAt(0), 0)} models={models} gear={gear} lieFx={(script as {lie_effect?: LieEffect}).lie_effect ?? 'ping'} />
          </Sequence>
        );
      })}
      <Captions words={shown} />
      {audioSrc ? <Audio src={staticFile(audioSrc)} /> : null}
    </AbsoluteFill>
  );
};
