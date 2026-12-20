import React from 'react';
import {AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Background} from './components/Background';
import {Character} from './components/Character';
import {Captions, KineticText, Notification, Overlay, PanelView, Phone, QuestionCard} from './components/Pieces';
import {PropView} from './components/Props';
import {allWords, estimateTimeline, talkAmount} from './timing';
import type {Look, Shot, ShotCharacter, ShortProps, Timeline} from './types';

const DEFAULT_LOOK: Look = {skin: '#e0ac69', hair: '#2b1d14', hairStyle: 'short', top: '#5b7db1'};

const CharacterSlot: React.FC<{c: ShotCharacter; look: Look; tl: Timeline; offset: number; mugText?: string; seed: number; height?: number; bottom?: number}> = ({c, look, tl, offset, mugText, seed, height = 1250, bottom = 0}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const talk = talkAmount(tl, c.id, frame / fps + offset);
  const h = height * (c.scale ?? 1);
  const w = h * (300 / 700);
  return (
    <div style={{position: 'absolute', left: `calc(${c.x * 100}% - ${w / 2}px)`, bottom, width: w, height: h}}>
      <Character look={look} expression={c.expression} action={c.action} holding={c.holding} talk={talk} seed={seed} young={c.young} flip={c.flip} mugText={mugText} />
    </div>
  );
};

const camera = (move: Shot['camera'], p: number, frame: number) => {
  switch (move) {
    case 'push_in': return `scale(${interpolate(p, [0, 1], [1, 1.12])})`;
    case 'pull_out': return `scale(${interpolate(p, [0, 1], [1.14, 1])})`;
    case 'pan_left': return `scale(1.1) translateX(${interpolate(p, [0, 1], [40, -40])}px)`;
    case 'pan_right': return `scale(1.1) translateX(${interpolate(p, [0, 1], [-40, 40])}px)`;
    case 'zoom_in_fast': return `scale(${interpolate(p, [0, 0.3, 1], [1, 1.22, 1.26], {extrapolateRight: 'clamp'})})`;
    case 'shake': return `scale(${interpolate(p, [0, 1], [1, 1.06])})`; // Francis: no shaking; treated as a gentle push
    default: return `scale(${interpolate(p, [0, 1], [1, 1.03])})`;
  }
};

const BeatView: React.FC<{shot: Shot; props: ShortProps; tl: Timeline; offset: number; frames: number; index: number}> = ({shot, props, tl, offset, frames, index}) => {
  const frame = useCurrentFrame();
  const p = frame / frames;
  const palette = shot.palette ?? 'evening';
  const looks = props.looks;
  const hook = props.script.signature_hook;
  const mugText = hook.prop === 'mug' ? hook.stage_text : undefined;
  const enter = interpolate(frame, [0, 6], [0, 1], {extrapolateRight: 'clamp'});
  const layout = shot.layout ?? 'full';

  return (
    <AbsoluteFill style={{opacity: enter, transform: `translateY(${(1 - enter) * 40}px)`}}>
      <AbsoluteFill style={{transform: camera(shot.camera, p, frame), transformOrigin: '50% 55%'}}>
        <Background bg={shot.bg ?? 'plain'} palette={palette} image={props.bgImages?.[`${shot.bg ?? 'plain'}_${palette === 'night' ? 'evening' : palette === 'sepia' ? 'day' : palette}`] ?? null} />
        {(layout === 'full' || layout === 'question') && (shot.characters ?? []).map((c, i) => (
          <CharacterSlot key={c.id + i} c={c} look={looks[c.id] ?? DEFAULT_LOOK} tl={tl} offset={offset} mugText={mugText} seed={index * 7 + i + 1} />
        ))}
        {(shot.props ?? []).map((pr, i) => (
          <div key={i} style={{position: 'absolute', left: `${pr.x * 100}%`, top: `${pr.y * 100}%`, width: 300 * (pr.scale ?? 1), height: 340 * (pr.scale ?? 1), transform: 'translate(-50%,-50%)'}}>
            <PropView id={pr.id} text={pr.text} variant={pr.variant} />
          </div>
        ))}
        {layout === 'split' && (
          <AbsoluteFill style={{display: 'flex', flexDirection: 'row', padding: '160px 20px 380px'}}>
            {(shot.panels ?? []).map((pn, i) => (
              <PanelView key={i} panel={pn} index={i}>
                {pn.character && <CharacterSlot c={{...pn.character, x: 0.5}} look={looks[pn.character.id] ?? DEFAULT_LOOK} tl={tl} offset={offset} seed={index * 7 + i + 3} height={760} />}
              </PanelView>
            ))}
          </AbsoluteFill>
        )}
        {layout === 'phone' && <Phone bubbles={shot.bubbles ?? []} title={shot.phoneTitle} beatFrames={frames} />}
      </AbsoluteFill>
      {shot.overlay && <Overlay kind={shot.overlay} beatFrames={frames} />}
      {(shot.texts ?? []).map((t, i) => t.style === 'notify'
        ? <Notification key={i} t={t} beatFrames={frames} />
        : <KineticText key={i} t={t} beatFrames={frames} palette={palette} />)}
      {layout === 'question' && shot.question && <QuestionCard {...shot.question} beatFrames={frames} />}
    </AbsoluteFill>
  );
};

export const Short: React.FC<ShortProps> = (props) => {
  const {fps} = useVideoConfig();
  const tl = props.timeline ?? estimateTimeline(props.script);
  // Narrator-only captions, hidden while the bold question card is up (the card already says it).
  const quiet = tl.beats.filter((b, i) => props.shots.beats[i]?.layout === 'question');
  const words = allWords(tl, 'narrator').filter((w) => !quiet.some((b) => w.start >= b.start && w.start < b.end));
  return (
    <AbsoluteFill style={{background: '#111'}}>
      {tl.beats.map((b, i) => {
        const from = Math.round(b.start * fps);
        const frames = Math.max(1, Math.round(b.end * fps) - from);
        return (
          <Sequence key={i} from={from} durationInFrames={frames}>
            <BeatView shot={props.shots.beats[i] ?? {}} props={props} tl={tl} offset={b.start} frames={frames} index={i} />
          </Sequence>
        );
      })}
      <Captions words={words} offset={0} />
      {props.audioSrc ? <Audio src={staticFile(props.audioSrc)} /> : null}
    </AbsoluteFill>
  );
};
