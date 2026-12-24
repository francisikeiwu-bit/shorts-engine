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
    <div style={{position: 'absolute', left: 150, top: 200, width: 780, height: 1160, borderRadius: 80, background: '#111', padding: 26, boxShadow: '0 40px 90px rgba(0,0,0,0.45)'}}>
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
                <div style={{position: 'relative', background: mine ? '#2f80ed' : '#fff', color: mine ? '#fff' : '#111', padding: '26px 32px', borderRadius: 38, font: `500 42px/1.25 ${FONT}`, boxShadow: '0 4px 10px rgba(0,0,0,0.08)'}}>
                  {b.typing ? (
                    <div style={{display: 'flex', gap: 12, padding: '6px 4px'}}>{[0, 1, 2].map((k) => <div key={k} style={{width: 20, height: 20, borderRadius: 10, background: mine ? '#fff' : '#999', opacity: 0.35 + 0.65 * Math.max(0, Math.sin(frame / 4 - k))}} />)}</div>
                  ) : b.voice ? (
                    <div style={{display: 'flex', alignItems: 'center', gap: 18}}>
                      <div style={{width: 0, height: 0, borderLeft: `30px solid ${mine ? '#fff' : '#111'}`, borderTop: '18px solid transparent', borderBottom: '18px solid transparent'}} />
                      <div style={{display: 'flex', alignItems: 'center', gap: 6}}>{[...Array(22)].map((_, k) => <div key={k} style={{width: 7, height: 12 + ((k * 37) % 40), borderRadius: 4, background: mine ? 'rgba(255,255,255,0.85)' : '#888'}} />)}</div>
                      <div style={{font: `600 34px ${FONT}`}}>{b.voice}</div>
                    </div>
                  ) : b.clip ? (
                    <div><div style={{maxHeight: 420, overflow: 'hidden', WebkitMaskImage: 'linear-gradient(#000 70%, transparent)'}}>{b.text}</div><div style={{font: `700 34px ${FONT}`, marginTop: 10, opacity: 0.9}}>Read more</div></div>
                  ) : b.text}
                  {b.react && frame >= Math.round((b.reactAt ?? 0.6) * beatFrames) && (
                    <div style={{position: 'absolute', bottom: -26, [mine ? 'left' : 'right']: -10, background: '#fff', borderRadius: 30, padding: '4px 12px', font: `40px ${FONT}`, boxShadow: '0 3px 8px rgba(0,0,0,0.2)', transform: `scale(${pop(frame, fps, Math.round((b.reactAt ?? 0.6) * beatFrames))})`}}>{b.react}</div>
                  )}
                </div>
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
  const shake = 0; // Francis: no shaking
  // Francis: on-screen words live inside a phone. Each panel is a phone screen; its text is a message bubble.
  const b = pop(frame, fps, index * 8 + 10);
  return (
    <div style={{flex: 1, margin: 14, borderRadius: 64, background: '#111', padding: 16, transform: `translateY(${(1 - s) * 200}px) translateX(${shake}px)`, opacity: s, position: 'relative', boxShadow: '0 30px 70px rgba(0,0,0,0.45)'}}>
      <div style={{position: 'absolute', top: 30, left: '50%', width: 120, height: 30, marginLeft: -60, borderRadius: 20, background: '#000', zIndex: 2}} />
      <div style={{width: '100%', height: '100%', borderRadius: 50, background: bg, overflow: 'hidden', display: 'flex', flexDirection: 'column', padding: '84px 28px 28px'}}>
        <div style={{font: `900 34px ${FONT}`, letterSpacing: 3, color: ink, opacity: 0.75, textAlign: 'center'}}>{panel.title}</div>
        {panel.text && (
          <div style={{alignSelf: index ? 'flex-end' : 'flex-start', marginTop: 30, maxWidth: '92%', background: index ? ink : '#fff', color: index ? '#fff' : ink, padding: '24px 28px', borderRadius: 34, font: `700 50px/1.15 ${FONT}`, transform: `scale(${b})`, transformOrigin: index ? 'right top' : 'left top', boxShadow: '0 4px 10px rgba(0,0,0,0.1)'}}>{panel.text}</div>
        )}
        <div style={{flex: 1, position: 'relative'}}>{children}</div>
      </div>
    </div>
  );
};

const POS = {top: 220, upper: 480, center: 860, lower: 1180, bottom: 1400};

// A phone notification banner: how every on-screen label appears (Francis: texts live inside a phone).
export const Notification: React.FC<{t: ShotText; beatFrames: number}> = ({t, beatFrames}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const start = Math.round((t.at ?? 0.1) * beatFrames);
  if (frame < start) return null;
  const s = pop(frame, fps, start);
  const top = Math.min(POS[t.pos ?? 'top'], 1180);
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top, transform: `translateY(${(1 - s) * -160}px)`, opacity: Math.min(1, s * 1.4)}}>
      <div style={{display: 'flex', gap: 26, alignItems: 'center', padding: '26px 32px', borderRadius: 44, background: 'rgba(250,250,252,0.94)', boxShadow: '0 18px 50px rgba(0,0,0,0.35)'}}>
        <div style={{width: 92, height: 92, borderRadius: 24, background: t.color ?? '#2f80ed', flexShrink: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', font: `900 48px ${FONT}`, color: '#fff'}}>{(t.app ?? 'Notes')[0]}</div>
        <div style={{flex: 1, minWidth: 0}}>
          <div style={{display: 'flex', justifyContent: 'space-between', font: `600 30px ${FONT}`, color: '#777'}}><span>{t.app ?? 'Notes'}</span><span>now</span></div>
          <div style={{font: `800 48px/1.15 ${FONT}`, color: '#111', marginTop: 6}}>{t.text}</div>
        </div>
      </div>
    </div>
  );
};

// The closing question: a big bold card so viewers answer it in the comments.
export const QuestionCard: React.FC<{text: string; left?: string; right?: string; beatFrames: number}> = ({text, left, right}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = pop(frame, fps, 3);
  const vs = pop(frame, fps, 14);
  return (
    <div style={{position: 'absolute', inset: 0, background: 'rgba(10,12,24,0.55)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: 70}}>
      <div style={{background: '#fff', borderRadius: 48, padding: '70px 60px', transform: `scale(${0.7 + 0.3 * s}) rotate(${(1 - s) * -4}deg)`, boxShadow: '0 40px 100px rgba(0,0,0,0.5)', border: '10px solid #111'}}>
        <div style={{font: `900 112px/1.02 ${FONT}`, color: '#111', textAlign: 'center', textTransform: 'uppercase'}}>{text}</div>
      </div>
      {left && right && (
        <div style={{display: 'flex', gap: 28, marginTop: 60, transform: `translateY(${(1 - vs) * 120}px)`, opacity: vs}}>
          <div style={{font: `900 ${left.length > 6 ? 60 : 84}px ${FONT}`, whiteSpace: 'nowrap', background: '#ffd23f', color: '#111', padding: '18px 44px', borderRadius: 24, border: '8px solid #111'}}>{left}</div>
          <div style={{font: `900 60px ${FONT}`, color: '#fff', alignSelf: 'center'}}>or</div>
          <div style={{font: `900 ${right.length > 6 ? 60 : 84}px ${FONT}`, whiteSpace: 'nowrap', background: '#7bdff2', color: '#111', padding: '18px 44px', borderRadius: 24, border: '8px solid #111'}}>{right}</div>
        </div>
      )}
      <div style={{marginTop: 50, font: `800 44px ${FONT}`, color: '#fff', opacity: vs}}>💬 ↓</div>
    </div>
  );
};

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
    notify: {},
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
    case 'courtroom_point': {
      const pointing = kind === 'courtroom_point';
      const gasp = pointing && p > 0.45;
      // A tiny courtroom inside Dev's head: wigged jurors, a judge with a gavel, wood panelling.
      const juror = (x: number, y: number, i: number) => (
        <g key={i} transform={`translate(${x},${y + (gasp && i > 0 ? -18 * Math.abs(Math.sin(frame / 3 + i)) : Math.sin(frame / 5 + i) * 5)})`}>
          <path d="M-58 150 Q-60 40 0 34 Q60 40 58 150 Z" fill="#1d1d24" />
          <path d="M-14 36 L0 70 L14 36" fill="#fff" />
          <circle r={40} fill={['#f1d3b3', '#c68642', '#8d5524', '#e0ac69', '#a86b3c', '#f1c27d'][i % 6]} />
          {[...Array(7)].map((_, k) => <circle key={k} cx={-40 + k * 13.3} cy={-30 + Math.abs(k - 3) * 5} r={13} fill="#f4f4f0" stroke="#d6d6cf" strokeWidth={2} />)}
          <circle cx={-46} cy={0} r={11} fill="#f4f4f0" /><circle cx={46} cy={0} r={11} fill="#f4f4f0" />
          <circle cx={-13} cy={4} r={5} fill="#111" /><circle cx={13} cy={4} r={5} fill="#111" />
          {gasp && i > 0 ? <ellipse cx={0} cy={24} rx={9} ry={12} fill="#5a1f1f" /> : <path d={`M-12 22 Q0 ${18 + (i % 3) * 4} 12 22`} stroke="#5a1f1f" strokeWidth={4} fill="none" strokeLinecap="round" />}
        </g>
      );
      const gavel = Math.max(0, Math.sin(frame / 4)) * -40;
      return (
        <svg viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
          <rect x={0} y={300} width={1080} height={420} fill="#5a3320" />
          {[...Array(6)].map((_, i) => <rect key={i} x={40 + i * 170} y={340} width={140} height={340} rx={8} fill="none" stroke="#3e2213" strokeWidth={8} />)}
          <rect x={360} y={250} width={360} height={70} rx={10} fill="#e8c36a" stroke="#8a6d3b" strokeWidth={6} />
          <text x={540} y={300} textAnchor="middle" fontFamily="Georgia, serif" fontWeight={700} fontSize={40} fill="#5a3320">ORDER</text>
          {juror(540, 560, 0)}
          <rect x={250} y={640} width={580} height={240} fill="#6b3e26" />
          <rect x={230} y={620} width={620} height={40} rx={8} fill="#4a2a19" />
          <rect x={300} y={690} width={480} height={160} rx={8} fill="none" stroke="#4a2a19" strokeWidth={8} />
          <g transform={`rotate(${gavel},720,620)`}><rect x={705} y={500} width={26} height={130} rx={8} fill="#3a2414" /><rect x={660} y={470} width={116} height={52} rx={14} fill="#3a2414" /></g>
          <rect x={0} y={1120} width={1080} height={70} fill="#4a2a19" />
          {[...Array(6)].map((_, i) => juror(110 + i * 172, 1020, i + 1))}
          <rect x={0} y={1180} width={1080} height={200} fill="#6b3e26" />
          {pointing && (
            <g transform={`translate(${interpolate(p, [0, 0.2], [1200, 820], {extrapolateRight: 'clamp'})},1480)`}>
              <path d="M-90 300 Q-92 60 0 50 Q92 60 90 300 Z" fill="#1d1d24" />
              <g transform={`rotate(${interpolate(p, [0.15, 0.3], [20, -55], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})},-60,90)`}>
                <path d="M-60 90 L-260 40" stroke="#1d1d24" strokeWidth={42} strokeLinecap="round" />
                <circle cx={-272} cy={38} r={22} fill="#c68642" /><path d="M-290 36 L-330 30" stroke="#c68642" strokeWidth={12} strokeLinecap="round" />
              </g>
              <circle r={62} fill="#c68642" />
              {[...Array(8)].map((_, k) => <circle key={k} cx={-58 + k * 16.5} cy={-44 + Math.abs(k - 3.5) * 6} r={19} fill="#f4f4f0" stroke="#d6d6cf" strokeWidth={2} />)}
              <circle cx={-66} cy={4} r={16} fill="#f4f4f0" /><circle cx={66} cy={4} r={16} fill="#f4f4f0" />
              <path d="M-34 -6 L-8 2 M34 -6 L8 2" stroke="#2a1d14" strokeWidth={6} strokeLinecap="round" />
              <circle cx={-20} cy={10} r={7} fill="#111" /><circle cx={20} cy={10} r={7} fill="#111" />
              <ellipse cx={0} cy={36} rx={16} ry={10 + Math.abs(Math.sin(frame / 2.5)) * 8} fill="#4a1518" />
            </g>
          )}
        </svg>
      );
    }
    case 'pasta_splat': {
      // Pasta slides off the fork in slow motion and splats at the bottom of the frame.
      const fall = interpolate(p, [0.1, 0.55], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
      const landed = p > 0.55;
      const y = 900 + fall * fall * 800;
      const splat = interpolate(p, [0.55, 0.65], [0.2, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
      return (
        <svg viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
          <ellipse cx={540} cy={1810} rx={330} ry={70} fill="#f6f1e7" stroke="#d9d0bd" strokeWidth={8} />
          {!landed && <g transform={`translate(540,${y}) rotate(${fall * 40})`}>
            {[...Array(6)].map((_, k) => <path key={k} d={`M${-60 + k * 22} -40 Q${-30 + k * 18} 10 ${-50 + k * 20} 60`} stroke="#f2c14e" strokeWidth={12} fill="none" strokeLinecap="round" />)}
            <circle cx={0} cy={0} r={34} fill="#d1495b" opacity={0.8} />
          </g>}
          {landed && <g transform={`translate(540,1800) scale(${splat},${splat * 0.6})`}>
            <path d="M-200 0 Q-160 -70 -60 -40 Q0 -110 80 -40 Q180 -80 210 0 Q170 60 60 40 Q0 90 -80 40 Q-180 70 -200 0 Z" fill="#d1495b" />
            {[...Array(10)].map((_, k) => <path key={k} d={`M${-180 + k * 38} ${-10 + (k % 3) * 12} q30 -30 60 0 t60 0`} stroke="#f2c14e" strokeWidth={11} fill="none" strokeLinecap="round" />)}
          </g>}
          {/* no floating words: Francis wants on-screen text inside a phone */}
        </svg>
      );
    }
    case 'ledger':
      return (
        <div style={{position: 'absolute', left: 140, right: 140, top: 300, height: interpolate(p, [0, 0.4], [0, 900], {extrapolateRight: 'clamp'}), overflow: 'hidden', background: '#f3e6b5', border: '8px solid #8a6d3b', borderRadius: 20}} />
      );
    default:
      return null;
  }
};
