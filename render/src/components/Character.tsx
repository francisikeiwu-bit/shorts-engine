import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import type {Action, Expression, Look} from '../types';

// A flat editorial 2D cut-out character, drawn and animated entirely in code.
// `talk` is 0..1 mouth openness supplied by the lip-sync driver.
type Props = {look: Look; expression?: Expression; action?: Action; holding?: string | null; talk: number; seed?: number; young?: boolean; flip?: boolean; mugText?: string};

const hash = (s: number) => {
  const x = Math.sin(s * 9301 + 49297) * 233280;
  return x - Math.floor(x);
};

export const Character: React.FC<Props> = ({look, expression = 'neutral', action = 'idle', holding = null, talk, seed = 1, young = false, flip = false, mugText}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  // Blink: a 4-frame blink at pseudo-random intervals of 2.5-4.5 s.
  const period = 2.5 + hash(seed) * 2;
  const phase = (t + hash(seed + 1) * period) % period;
  const blink = phase < 0.12 ? 0.1 : 1;

  let bob = Math.sin(t * 2.2 + seed) * 4;
  let rot = Math.sin(t * 1.3 + seed) * 1.2;
  let headTilt = Math.sin(t * 0.9 + seed) * 2;
  let lookX = Math.sin(t * 0.5 + seed) * 3;
  let armL = 0;
  let armR = 0;
  let squash = 1;
  let dx = 0;
  if (action === 'freeze') {bob = 0; rot = 0; headTilt = 0; lookX = 0;}
  if (action === 'type') {armL = Math.sin(t * 22) * 6; armR = Math.cos(t * 22) * 6;}
  const sipLift = action === 'sip' ? Math.max(0, Math.sin(t * 1.6)) : 0;
  if (action === 'sip') {armR = -30 - sipLift * 30;}
  if (holding === 'mug' && action !== 'sip') {armR = -30;}
  if (action === 'slump') {bob = 18; rot = -4; headTilt = 10; squash = 0.96;}
  if (action === 'nod') {headTilt = Math.sin(t * 7) * 7;}
  if (action === 'look_camera') {lookX = 0; headTilt = 0; bob *= 0.3;}
  if (action === 'shrug') {armL = -25 * Math.max(0, Math.sin(t * 3)); armR = armL; bob -= 6 * Math.max(0, Math.sin(t * 3));}
  if (action === 'vibrate') {dx = Math.sin(t * 90) * 3; bob += Math.cos(t * 80) * 2;}
  if (action === 'cringe') {squash = 0.92 + Math.sin(t * 4) * 0.02; headTilt = -8;}
  if (holding === 'phone' && action !== 'type') {armR = -35;}

  const s = young ? 0.78 : 1;
  const brow = {neutral: 0, worried: 8, smug: -4, shocked: 14, happy: -2, deadpan: -6, sad: 10, annoyed: -10}[expression];
  const browTilt = {neutral: 0, worried: -10, smug: 8, shocked: 0, happy: 0, deadpan: 0, sad: -14, annoyed: 14}[expression];
  const mouthOpen = Math.max(talk * 26, expression === 'shocked' ? 18 : 0);
  const smile = {neutral: 2, worried: -6, smug: 10, shocked: 0, happy: 14, deadpan: 0, sad: -10, annoyed: -4}[expression];

  const hair = () => {
    const c = look.hair;
    switch (look.hairStyle) {
      case 'curly':
        return <g fill={c}>{[...Array(9)].map((_, i) => <circle key={i} cx={150 + Math.cos(Math.PI + (i / 8) * Math.PI) * 78} cy={150 + Math.sin(Math.PI + (i / 8) * Math.PI) * 78} r={30} />)}</g>;
      case 'long':
        return <path d="M68 160 Q70 50 150 52 Q232 50 232 160 L240 300 Q200 280 200 200 L100 200 Q100 280 60 300 Z" fill={c} />;
      case 'braids':
        return <g fill={c}><path d="M70 150 Q72 56 150 56 Q228 56 230 150 Z" />{[0, 1, 2, 3].map((i) => <rect key={i} x={i < 2 ? 62 + i * 18 : 206 + (i - 2) * 18} y={140} width={14} height={190} rx={7} />)}</g>;
      case 'beanie':
        return <g><path d="M70 150 Q70 50 150 50 Q230 50 230 150 Z" fill={look.accent ?? '#c44'} /><rect x={64} y={128} width={172} height={28} rx={12} fill={look.accent ?? '#c44'} opacity={0.85} /></g>;
      case 'bun':
        return <g fill={c}><circle cx={150} cy={52} r={34} /><path d="M72 150 Q72 66 150 66 Q228 66 228 150 Q200 110 150 108 Q100 110 72 150 Z" /></g>;
      case 'bob':
        return <path d="M66 210 Q60 58 150 56 Q240 58 234 210 L210 210 Q212 120 150 112 Q88 120 90 210 Z" fill={c} />;
      default:
        return <path d="M74 140 Q76 60 150 58 Q226 60 226 140 Q204 104 150 100 Q96 104 74 140 Z" fill={c} />;
    }
  };

  const hand = (x: number, y: number, item: string | null) => (
    <g transform={`translate(${x},${y})`}>
      <circle r={16} fill={look.skin} />
      {item === 'phone' && <rect x={-14} y={-46} width={30} height={54} rx={6} fill="#1b1b1f" stroke="#555" strokeWidth={3} />}
      {item === 'mug_small' && (
        <g transform="translate(-6,-58)">
          <rect x={-34} y={0} width={70} height={74} rx={8} fill="#fbfbf8" stroke="#222" strokeWidth={4} />
          <path d="M36 14 Q60 14 60 36 Q60 58 36 58" fill="none" stroke="#222" strokeWidth={6} />
          {mugText && <text x={1} y={44} fontSize={13} fontWeight={900} textAnchor="middle" fontFamily="Arial Black, Arial" fill="#111">{mugText.length > 12 ? <><tspan x={1} dy={-8}>{mugText.slice(0, mugText.lastIndexOf(' ', 12) > 0 ? mugText.lastIndexOf(' ', 12) : 12)}</tspan><tspan x={1} dy={16}>{mugText.slice(mugText.lastIndexOf(' ', 12) > 0 ? mugText.lastIndexOf(' ', 12) + 1 : 12)}</tspan></> : mugText}</text>}
        </g>
      )}
      {item === 'card' && <rect x={-20} y={-34} width={44} height={28} rx={4} fill="#ffcf40" stroke="#333" strokeWidth={2} />}
      {item === 'map' && <rect x={-60} y={-90} width={120} height={84} fill="#f3e6b5" stroke="#8a6d3b" strokeWidth={3} />}
    </g>
  );

  return (
    <svg viewBox="0 0 300 700" style={{width: '100%', height: '100%', overflow: 'visible', transform: `${flip ? 'scaleX(-1)' : ''}`}}>
      <g transform={`translate(${dx},${bob}) scale(${s}) translate(${(1 - s) * 150 / s},${(1 - s) * 700 / s}) rotate(${rot},150,600) scale(1,${squash})`}>
        {/* torso */}
        <path d="M60 640 Q58 330 150 320 Q242 330 240 640 Z" fill={look.top} />
        <path d="M120 322 L150 380 L180 322" fill="none" stroke="rgba(0,0,0,0.15)" strokeWidth={6} />
        {/* arms */}
        <g transform={`rotate(${armL},78,360)`}>
          <path d="M78 360 Q40 460 70 540" stroke={look.top} strokeWidth={38} fill="none" strokeLinecap="round" />
          {hand(70, 548, holding === 'map' ? 'map' : null)}
        </g>
        {holding !== 'mug' && <g transform={`rotate(${armR},222,360)`}>
          <path d="M222 360 Q262 460 230 540" stroke={look.top} strokeWidth={38} fill="none" strokeLinecap="round" />
          {hand(230, 548, holding === 'map' ? null : holding)}
        </g>}
        {holding === 'mug' && <path d="M222 360 Q250 420 238 470" stroke={look.top} strokeWidth={38} fill="none" strokeLinecap="round" />}
        {/* neck + head */}
        <rect x={130} y={262} width={40} height={66} fill={look.skin} />
        <g transform={`rotate(${headTilt},150,270)`}>
          {look.hairStyle === 'long' && hair()}
          <ellipse cx={150} cy={170} rx={80} ry={98} fill={look.skin} />
          {look.hairStyle !== 'long' && hair()}
          {look.earrings && <><circle cx={70} cy={200} r={9} fill="none" stroke="#f2c14e" strokeWidth={4} /><circle cx={230} cy={200} r={9} fill="none" stroke="#f2c14e" strokeWidth={4} /></>}
          {/* brows */}
          <g stroke="#2a1d14" strokeWidth={7} strokeLinecap="round">
            <line x1={104} y1={138 - brow} x2={134} y2={138 - brow + browTilt * 0.4} />
            <line x1={166} y1={138 - brow + browTilt * 0.4} x2={196} y2={138 - brow} />
          </g>
          {/* eyes */}
          <g transform={`translate(${lookX},0)`}>
            <ellipse cx={119} cy={166} rx={11} ry={13 * blink} fill="#1d1d1d" />
            <ellipse cx={181} cy={166} rx={11} ry={13 * blink} fill="#1d1d1d" />
            {expression === 'deadpan' && <><rect x={104} y={150} width={30} height={10} fill={look.skin} /><rect x={166} y={150} width={30} height={10} fill={look.skin} /></>}
          </g>
          {look.glasses && <g fill="none" stroke="#222" strokeWidth={5}><circle cx={119} cy={166} r={24} /><circle cx={181} cy={166} r={24} /><line x1={143} y1={166} x2={157} y2={166} /></g>}
          {/* mouth */}
          {mouthOpen > 3 ? (
            <ellipse cx={150} cy={226} rx={20} ry={mouthOpen / 2 + 3} fill="#5a1f1f" />
          ) : (
            <path d={`M126 ${224} Q150 ${224 + smile} 174 ${224}`} stroke="#5a1f1f" strokeWidth={6} fill="none" strokeLinecap="round" />
          )}
          <ellipse cx={95} cy={204} rx={12} ry={7} fill="#e8897d" opacity={0.35} />
          <ellipse cx={205} cy={204} rx={12} ry={7} fill="#e8897d" opacity={0.35} />
        </g>
        {/* signature mug: held upright in front of the chest, big enough to read on a phone */}
        {holding === 'mug' && (
          <g transform={`translate(170,${370 - sipLift * 70}) scale(1.9)`}>
            <rect x={-38} y={0} width={76} height={80} rx={9} fill="#fbfbf8" stroke="#222" strokeWidth={3.5} />
            <path d="M38 16 Q62 16 62 40 Q62 62 38 62" fill="none" stroke="#222" strokeWidth={6} />
            {mugText && (() => {
              const words = mugText.split(' ');
              const rows: string[] = [];
              words.forEach((w) => {const last = rows[rows.length - 1]; if (last && (last + ' ' + w).length <= 9) rows[rows.length - 1] = last + ' ' + w; else rows.push(w);});
              return rows.map((r, i) => <text key={i} x={0} y={40 - (rows.length - 1) * 7.5 + i * 15} fontSize={12.5} fontWeight={900} textAnchor="middle" dominantBaseline="middle" fontFamily="Arial Black, Arial" fill="#111">{r}</text>);
            })()}
            <circle cx={62} cy={44} r={15} fill={look.skin} />
          </g>
        )}
      </g>
    </svg>
  );
};
