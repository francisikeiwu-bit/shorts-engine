import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {FONT, HAND, PALETTES, type PaletteName} from '../palette';
import type {Bubble, Panel, ShotText, Word} from '../types';

const pop = (frame: number, fps: number, startFrame: number) =>
  spring({frame: frame - startFrame, fps, config: {damping: 12, stiffness: 180, mass: 0.6}});

export const Phone: React.FC<{bubbles: Bubble[]; title?: string; beatFrames: number}> = ({bubbles, title, beatFrames}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return (
    <div style={{position: 'absolute', left: 140, top: 230, width: 800, height: 1300, borderRadius: 80, background: '#111', padding: 26, boxShadow: '0 40px 90px rgba(0,0,0,0.45)'}}>
      <div style={{width: '100%', height: '100%', borderRadius: 60, background: '#f4f5f9', overflow: 'hidden', display: 'flex', flexDirection: 'column'}}>
        <div style={{height: 130, background: '#fff', borderBottom: '2px solid #e3e5ea', display: 'flex', alignItems: 'center', justifyContent: 'center', font: `700 40px ${FONT}`, color: '#222'}}>{title ?? ''}</div>
        <div style={{flex: 1, padding: 34, display: 'flex', flexDirection: 'column', justifyContent: 'flex-end', gap: 22}}>
          {bubbles.map((b, i) => {
            const start = Math.round((b.at ?? i / Math.max(1, bubbles.length)) * beatFrames);
            if (frame < start) return null;
            const s = pop(frame, fps, start);
            const mine = b.from === 'right';
            return (
              <div key={i} style={{alignSelf: mine ? 'flex-end' : 'flex-start', maxWidth: '82%', transform: `scale(${s})`, transformOrigin: mine ? 'right bottom' : 'left bottom'}}>
                {b.name && <div style={{font: `600 26px ${FONT}`, color: '#777', margin: mine ? '0 12px 6px 0' : '0 0 6px 12px', textAlign: mine ? 'right' : 'left'}}>{b.name}</div>}
                <div style={{background: mine ? '#2f80ed' : '#fff', color: mine ? '#fff' : '#111', padding: '26px 32px', borderRadius: 38, font: `500 42px/1.25 ${FONT}`, boxShadow: '0 4px 10px rgba(0,0,0,0.08)'}}>{b.text}</div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

const TONES = {calm: ['#e8f1ff', '#1d3b72'], alarm: ['#ffe1e1', '#8b1414'], warm: ['#fff1d6', '#7a4a00'], cool: ['#e4f7f1', '#0d5c45']} as const;

export const PanelView: React.FC<{panel: Panel; index: number; children?: React.ReactNode}> = ({panel, index, children}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = pop(frame, fps, index * 8);
  const [bg, ink] = TONES[panel.tone ?? (index ? 'alarm' : 'calm')];
  const shake = panel.tone === 'alarm' ? Math.sin(frame * 1.7) * 4 : 0;
  return (
    <div style={{flex: 1, margin: 18, borderRadius: 40, background: bg, padding: 40, display: 'flex', flexDirection: 'column', transform: `translateY(${(1 - s) * 200}px) translateX(${shake}px)`, opacity: s, position: 'relative', overflow: 'hidden'}}>
      <div style={{font: `900 40px ${FONT}`, letterSpacing: 3, color: ink, opacity: 0.8}}>{panel.title}</div>
      {panel.text && <div style={{font: `800 64px/1.12 ${FONT}`, color: ink, marginTop: 24}}>{panel.text}</div>}
      <div style={{flex: 1, position: 'relative'}}>{children}</div>
    </div>
  );
};

const POS = {top: 220, upper: 480, center: 860, lower: 1180, bottom: 1400};

export const KineticText: React.FC<{t: ShotText; beatFrames: number; palette: PaletteName}> = ({t, beatFrames, palette}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const start = Math.round((t.at ?? 0.1) * beatFrames);
  if (frame < start) return null;
  const s = pop(frame, fps, start);
  const ink = t.color ?? PALETTES[palette].paper;
  const styles: Record<ShotText['style'], React.CSSProperties> = {
    title: {font: `900 92px/1.05 ${FONT}`, color: ink, textShadow: '0 6px 0 rgba(0,0,0,0.25)'},
    big: {font: `900 120px/1 ${FONT}`, color: ink, textShadow: '0 8px 0 rgba(0,0,0,0.3)'},
    stamp: {font: `900 96px/1 ${FONT}`, color: '#e63946', border: '12px solid #e63946', padding: '16px 34px', borderRadius: 18, transform: `rotate(-8deg) scale(${1.4 - 0.4 * Math.min(1, s)})`, background: 'rgba(255,255,255,0.92)'},
    label: {font: `800 54px/1.15 ${FONT}`, color: '#111', background: '#ffd23f', padding: '18px 30px', borderRadius: 16},
    small: {font: `800 56px/1.2 ${FONT}`, color: ink, background: 'rgba(0,0,0,0.38)', padding: '14px 26px', borderRadius: 16},
  };
  const st = styles[t.style];
  return (
    <div style={{position: 'absolute', left: 60, right: 60, top: POS[t.pos ?? 'center'], display: 'flex', justifyContent: 'center', opacity: Math.min(1, s * 1.5)}}>
      <div style={{textAlign: 'center', transform: t.style === 'stamp' ? st.transform : `scale(${0.6 + 0.4 * s})`, ...st}}>{t.text}</div>
    </div>
  );
};

// Kinetic captions: the current phrase, with the spoken word highlighted.
export const Captions: React.FC<{words: Word[]; offset: number}> = ({words, offset}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const now = frame / fps + offset;
  const idx = words.findIndex((w) => now >= w.start && now < w.end + 0.15);
  if (idx < 0) return null;
  // Groups of up to 4 words that never cross a line break (lineId marks each spoken line).
  const line = words[idx].lineId;
  const lineWords = words.map((w, i) => ({w, i})).filter((x) => x.w.lineId === line);
  const pos = lineWords.findIndex((x) => x.i === idx);
  const groupStart = lineWords[pos - (pos % 4)].i;
  const group = lineWords.slice(pos - (pos % 4), pos - (pos % 4) + 4).map((x) => x.w);
  return (
    <div style={{position: 'absolute', left: 50, right: 50, bottom: 250, display: 'flex', justifyContent: 'center', flexWrap: 'wrap', gap: 28}}>
      {group.map((w, i) => {
        const on = groupStart + i === idx;
        return (
          <span key={i} style={{font: `900 70px ${FONT}`, color: on ? '#ffd23f' : '#fff', WebkitTextStroke: '3px #111', textShadow: '0 6px 0 #111', transform: `scale(${on ? 1.12 : 1})`, display: 'inline-block', padding: '0 8px'}}>
            {w.word.replace(/[",]/g, '')}
          </span>
        );
      })}
    </div>
  );
};

export const Overlay: React.FC<{kind: string; beatFrames: number}> = ({kind, beatFrames}) => {
  const frame = useCurrentFrame();
  const p = frame / beatFrames;
  switch (kind) {
    case 'rewind':
      return (
        <div style={{position: 'absolute', inset: 0, background: `repeating-linear-gradient(0deg, rgba(255,255,255,0.06) 0 4px, transparent 4px 12px)`, opacity: interpolate(p, [0, 0.35, 0.5], [1, 1, 0], {extrapolateRight: 'clamp'})}}>
          <div style={{position: 'absolute', top: 120, left: 80, font: `900 90px ${FONT}`, color: '#fff'}}>◀◀</div>
        </div>
      );
    case 'clock_spin':
      return (
        <svg viewBox="0 0 400 400" style={{position: 'absolute', right: 60, top: 120, width: 300, height: 300}}>
          <circle cx={200} cy={200} r={180} fill="#fff" stroke="#111" strokeWidth={14} />
          <line x1={200} y1={200} x2={200} y2={60} stroke="#111" strokeWidth={12} strokeLinecap="round" transform={`rotate(${frame * 40},200,200)`} />
          <line x1={200} y1={200} x2={300} y2={200} stroke="#e63946" strokeWidth={10} strokeLinecap="round" transform={`rotate(${frame * 4},200,200)`} />
        </svg>
      );
    case 'confetti':
      return (
        <svg viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
          {[...Array(40)].map((_, i) => <rect key={i} x={(i * 263) % 1080} y={-40 + ((frame * (8 + (i % 5))) + i * 97) % 2000} width={18} height={30} fill={['#ffd23f', '#e63946', '#2f80ed', '#43aa8b'][i % 4]} transform={`rotate(${frame * 9 + i * 30},${(i * 263) % 1080},${((frame * (8 + (i % 5))) + i * 97) % 2000})`} />)}
        </svg>
      );
    case 'walls_close': {
      const w = interpolate(p, [0, 1], [0, 170]);
      return <><div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: w, background: '#0b0e1a'}} /><div style={{position: 'absolute', right: 0, top: 0, bottom: 0, width: w, background: '#0b0e1a'}} /><div style={{position: 'absolute', left: 0, right: 0, top: 0, height: w * 0.8, background: '#0b0e1a'}} /></>;
    }
    case 'exit_sign':
      return <div style={{position: 'absolute', top: 260, left: 380, padding: '14px 40px', background: '#1db954', color: '#fff', font: `900 70px ${FONT}`, borderRadius: 12, opacity: Math.sin(frame / 3) > -0.3 ? 1 : 0.3}}>EXIT</div>;
    case 'courtroom':
      return (
        <svg viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
          <rect x={290} y={520} width={500} height={200} fill="#6b3e26" />
          <rect x={250} y={500} width={580} height={40} fill="#4a2a19" />
          <g transform={`rotate(${Math.max(0, Math.sin(frame / 4)) * -40},720,470)`}><rect x={700} y={400} width={30} height={140} fill="#3a2414" /><rect x={660} y={380} width={110} height={50} rx={10} fill="#3a2414" /></g>
          {[...Array(6)].map((_, i) => <g key={i} transform={`translate(${190 + i * 140},${1000 + Math.sin(frame / 5 + i) * 6})`}><circle r={38} fill="#f1d3b3" /><rect x={-46} y={-62} width={92} height={40} rx={18} fill="#eee" /><rect x={-40} y={40} width={80} height={110} rx={20} fill="#222" /></g>)}
        </svg>
      );
    case 'ledger':
      return (
        <div style={{position: 'absolute', left: 140, right: 140, top: 300, height: interpolate(p, [0, 0.4], [0, 900], {extrapolateRight: 'clamp'}), overflow: 'hidden', background: '#f3e6b5', border: '8px solid #8a6d3b', borderRadius: 20}} />
      );
    default:
      return null;
  }
};
