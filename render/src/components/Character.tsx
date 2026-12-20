import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import type {Action, Expression, Look} from '../types';

// A flat editorial 2D cut-out character, drawn and animated entirely in code.
// `talk` is 0..1 mouth openness supplied by the lip-sync driver.
type Props = {look: Look; expression?: Expression; action?: Action; holding?: string | null; talk: number; seed?: number; young?: boolean; flip?: boolean; mugText?: string};

// Darken (amt < 0) or lighten (amt > 0) a #rrggbb colour.
const shade = (hex: string, amt: number) => {
  const n = parseInt(hex.replace('#', '').slice(0, 6), 16);
  const f = (c: number) => Math.max(0, Math.min(255, Math.round(amt < 0 ? c * (1 + amt) : c + (255 - c) * amt)));
  return `rgb(${f((n >> 16) & 255)},${f((n >> 8) & 255)},${f(n & 255)})`;
};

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

  const breath = 1 + Math.sin(t * 1.7 + seed) * 0.008;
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
      <ellipse rx={17} ry={19} fill={look.skin} />
      <ellipse cx={-12} cy={-6} rx={7} ry={11} fill={look.skin} stroke={shade(look.skin, -0.2)} strokeWidth={2} transform="rotate(-25,-12,-6)" />
      <path d="M-8 10 Q0 15 9 10" stroke={shade(look.skin, -0.22)} strokeWidth={2.5} fill="none" />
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
        <ellipse cx={150} cy={646} rx={110} ry={14} fill="rgba(0,0,0,0.18)" />
        {/* torso */}
        <g transform={`translate(0,${(1 - breath) * 600}) scale(1,${breath})`}>
          <path d="M60 640 Q58 330 150 320 Q242 330 240 640 Z" fill={look.top} />
          <path d="M150 322 Q242 330 240 640 L190 640 Q205 420 150 322 Z" fill={shade(look.top, -0.18)} />
          <path d="M64 600 Q150 616 236 600" fill="none" stroke={shade(look.top, -0.25)} strokeWidth={5} />
          <path d="M112 326 Q150 392 188 326" fill={shade(look.top, -0.3)} />
          <path d="M116 324 Q150 384 184 324" fill="none" stroke={shade(look.top, 0.25)} strokeWidth={5} />
          <path d="M132 360 L128 440 M168 360 L172 440" stroke={shade(look.top, 0.45)} strokeWidth={4} strokeLinecap="round" />
          <rect x={104} y={500} width={92} height={56} rx={18} fill="none" stroke={shade(look.top, -0.25)} strokeWidth={5} />
        </g>
        {/* arms */}
        <g transform={`rotate(${armL},78,360)`}>
          <path d="M78 360 Q40 460 70 540" stroke={shade(look.top, -0.12)} strokeWidth={40} fill="none" strokeLinecap="round" />
          <path d="M60 520 L84 530" stroke={shade(look.top, -0.35)} strokeWidth={10} strokeLinecap="round" />
          {hand(70, 548, holding === 'map' ? 'map' : null)}
        </g>
        {holding !== 'mug' && <g transform={`rotate(${armR},222,360)`}>
          <path d="M222 360 Q262 460 230 540" stroke={shade(look.top, -0.2)} strokeWidth={40} fill="none" strokeLinecap="round" />
          <path d="M218 530 L242 520" stroke={shade(look.top, -0.4)} strokeWidth={10} strokeLinecap="round" />
          {hand(230, 548, holding === 'map' ? null : holding)}
        </g>}
        {holding === 'mug' && <path d="M222 360 Q250 420 238 470" stroke={look.top} strokeWidth={38} fill="none" strokeLinecap="round" />}
        {/* neck + head */}
        <rect x={124} y={258} width={52} height={70} rx={10} fill={look.skin} />
        <path d="M124 262 L176 262 L176 296 Q150 308 124 290 Z" fill={shade(look.skin, -0.22)} />
        <g transform={`rotate(${headTilt},150,270)`}>
          {look.hairStyle === 'long' && hair()}
          <ellipse cx={72} cy={182} rx={14} ry={22} fill={shade(look.skin, -0.08)} />
          <ellipse cx={228} cy={182} rx={14} ry={22} fill={shade(look.skin, -0.12)} />
          <path d="M70 176 Q76 186 72 194 M230 176 Q224 186 228 194" stroke={shade(look.skin, -0.3)} strokeWidth={3} fill="none" />
          <ellipse cx={150} cy={170} rx={80} ry={98} fill={look.skin} />
          <path d="M190 84 Q232 120 230 170 Q228 250 150 268 Q214 236 214 168 Q214 118 190 84 Z" fill={shade(look.skin, -0.12)} />
          {look.hairStyle !== 'long' && hair()}
          {look.hairStyle !== 'beanie' && <path d="M108 82 Q140 64 178 74" stroke={shade(look.hair, 0.28)} strokeWidth={6} fill="none" strokeLinecap="round" opacity={0.7} />}
          {look.earrings && <><circle cx={70} cy={200} r={9} fill="none" stroke="#f2c14e" strokeWidth={4} /><circle cx={230} cy={200} r={9} fill="none" stroke="#f2c14e" strokeWidth={4} /></>}
          {/* brows */}
          <g stroke="#2a1d14" strokeWidth={7} strokeLinecap="round">
            <line x1={104} y1={138 - brow} x2={134} y2={138 - brow + browTilt * 0.4} />
            <line x1={166} y1={138 - brow + browTilt * 0.4} x2={196} y2={138 - brow} />
          </g>
          {/* eyes */}
          <g transform={`translate(${lookX},0)`}>
            {[119, 181].map((cx) => (
              <g key={cx}>
                <ellipse cx={cx} cy={166} rx={19} ry={17 * blink} fill="#fdfcf8" stroke={shade(look.skin, -0.45)} strokeWidth={2.5} />
                {blink > 0.5 && <>
                  <circle cx={cx + lookX * 0.8} cy={168} r={10} fill={look.accent && look.accent !== look.top ? shade(look.accent, -0.3) : '#5b3a1e'} />
                  <circle cx={cx + lookX * 0.8} cy={168} r={5.5} fill="#111" />
                  <circle cx={cx + lookX * 0.8 + 3.5} cy={164} r={2.6} fill="#fff" />
                </>}
                <path d={`M${cx - 20} ${166 - 4} Q${cx} ${149 - (expression === 'shocked' ? 6 : 0)} ${cx + 20} ${166 - 4}`} stroke="#2a1d14" strokeWidth={4} fill="none" strokeLinecap="round" />
              </g>
            ))}
            {(expression === 'deadpan' || expression === 'annoyed') && <><path d="M98 150 L140 150 L140 162 Q119 156 98 162 Z" fill={shade(look.skin, -0.06)} /><path d="M160 150 L202 150 L202 162 Q181 156 160 162 Z" fill={shade(look.skin, -0.06)} /></>}
            {expression === 'sad' || expression === 'worried' ? <path d="M104 188 Q119 194 134 188 M166 188 Q181 194 196 188" stroke={shade(look.skin, -0.25)} strokeWidth={2.5} fill="none" /> : null}
          </g>
          <path d="M152 176 Q160 198 150 204 Q144 206 140 202" stroke={shade(look.skin, -0.32)} strokeWidth={4} fill="none" strokeLinecap="round" />
          <ellipse cx={156} cy={200} rx={9} ry={5} fill={shade(look.skin, -0.12)} />
          {look.glasses && <g fill="none" stroke="#222" strokeWidth={5}><circle cx={119} cy={166} r={27} /><circle cx={181} cy={166} r={27} /><line x1={143} y1={166} x2={157} y2={166} /></g>}
          {/* mouth */}
          {mouthOpen > 3 ? (
            (() => {
              const v = (Math.sin(t * 17 + seed) + 1) / 2; // cycles wide 'ee' <-> round 'oo' shapes
              const w = 16 + v * 12;
              const h = mouthOpen / 2 + 3;
              return (
                <g>
                  <ellipse cx={150} cy={228} rx={w} ry={h} fill="#4a1518" />
                  <clipPath id={`m${seed}`}><ellipse cx={150} cy={228} rx={w} ry={h} /></clipPath>
                  <g clipPath={`url(#m${seed})`}>
                    <rect x={130} y={228 - h} width={40} height={Math.min(8, h * 0.6)} fill="#fbfbf6" />
                    <ellipse cx={150} cy={228 + h} rx={w * 0.7} ry={h * 0.6} fill="#c4515a" />
                  </g>
                </g>
              );
            })()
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
