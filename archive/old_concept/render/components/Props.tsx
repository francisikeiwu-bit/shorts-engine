import React from 'react';
import {useCurrentFrame} from 'remotion';
import {HAND} from '../palette';

// The signature prop library, drawn big enough to read on a phone.
const Mug: React.FC<{text: string}> = ({text}) => (
  <svg viewBox="0 0 260 260" style={{width: '100%', height: '100%', overflow: 'visible'}}>
    <rect x={30} y={30} width={170} height={200} rx={18} fill="#fbfbf8" stroke="#1b1b1b" strokeWidth={8} />
    <path d="M200 70 Q250 70 250 125 Q250 180 200 180" fill="none" stroke="#1b1b1b" strokeWidth={14} />
    <foreignObject x={40} y={60} width={150} height={150}>
      <div style={{display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', textAlign: 'center', font: '900 30px Arial Black, Arial', lineHeight: 1.05, color: '#111'}}>{text}</div>
    </foreignObject>
  </svg>
);
const Book: React.FC<{text: string}> = ({text}) => (
  <svg viewBox="0 0 300 380" style={{width: '100%', height: '100%', overflow: 'visible'}}>
    <rect x={20} y={20} width={260} height={340} rx={8} fill="#e94f37" stroke="#2b2b2b" strokeWidth={8} />
    <rect x={20} y={20} width={26} height={340} fill="#b83a27" />
    <foreignObject x={56} y={50} width={210} height={280}>
      <div style={{display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', textAlign: 'center', font: '800 34px Georgia, serif', lineHeight: 1.1, color: '#fff8e7'}}>{text}</div>
    </foreignObject>
  </svg>
);
const Trophy: React.FC<{text: string}> = ({text}) => {
  const f = useCurrentFrame();
  return (
    <svg viewBox="0 0 300 360" style={{width: '100%', height: '100%', overflow: 'visible'}}>
      <circle cx={150} cy={120} r={120} fill="#ffe27a" opacity={0.25 + Math.sin(f / 8) * 0.08} />
      <path d="M80 40 L220 40 L205 150 Q150 200 95 150 Z" fill="#f5c542" stroke="#7a5b00" strokeWidth={6} />
      <rect x={135} y={180} width={30} height={50} fill="#d9a92b" />
      <rect x={60} y={230} width={180} height={110} rx={8} fill="#3b2f2f" />
      <foreignObject x={66} y={238} width={168} height={96}>
        <div style={{display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', textAlign: 'center', font: '900 22px Arial, sans-serif', color: '#f5d77a', lineHeight: 1.1}}>{text}</div>
      </foreignObject>
    </svg>
  );
};
const Whiteboard: React.FC<{text: string}> = ({text}) => (
  <svg viewBox="0 0 520 300" style={{width: '100%', height: '100%', overflow: 'visible'}}>
    <rect x={10} y={10} width={500} height={280} rx={10} fill="#fdfdfd" stroke="#9aa0a6" strokeWidth={12} />
    <foreignObject x={30} y={30} width={460} height={240}>
      <div style={{display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', textAlign: 'center', font: `700 46px ${HAND}`, color: '#1f4fd1', lineHeight: 1.1}}>{text}</div>
    </foreignObject>
  </svg>
);
const Gerald: React.FC<{stage: number}> = ({stage}) => {
  const f = useCurrentFrame();
  const sway = Math.sin(f / 14) * 3;
  const leaves = [2, 6, 12, 14, 16][Math.min(stage, 4)];
  return (
    <svg viewBox="0 0 300 380" style={{width: '100%', height: '100%', overflow: 'visible'}}>
      <ellipse cx={150} cy={210} rx={140} ry={150} fill="#fff7b0" opacity={0.25} />
      <g transform={`rotate(${sway},150,300)`}>
        <line x1={150} y1={300} x2={150} y2={300 - 30 - leaves * 8} stroke="#2f7d32" strokeWidth={8} />
        {[...Array(leaves)].map((_, i) => (
          <ellipse key={i} cx={150 + (i % 2 ? 1 : -1) * (22 + i * 2)} cy={290 - i * 14} rx={24 + i} ry={12} fill={i % 3 ? '#43a047' : '#66bb6a'} transform={`rotate(${(i % 2 ? 1 : -1) * 30},${150 + (i % 2 ? 1 : -1) * (22 + i * 2)},${290 - i * 14})`} />
        ))}
        {stage >= 3 && <path d={`M120 ${300 - leaves * 8} Q150 ${310 - leaves * 8} 180 ${300 - leaves * 8} L176 ${330 - leaves * 8}`} stroke="#d62828" strokeWidth={12} fill="none" />}
        {stage >= 4 && <rect x={128} y={256 - leaves * 8} width={44} height={12} rx={5} fill="#111" />}
      </g>
      <rect x={95} y={290} width={110} height={80} rx={12} fill="#fbfbf8" stroke="#222" strokeWidth={6} />
      <line x1={196} y1={300} x2={196} y2={250} stroke="#7a5b3a" strokeWidth={5} />
      <rect x={160} y={214} width={86} height={40} rx={4} fill="#fff" stroke="#c0392b" strokeWidth={4} />
      <text x={203} y={230} textAnchor="middle" fontSize={12} fontWeight={900} fontFamily="Arial" fill="#c0392b">DO NOT</text>
      <text x={203} y={246} textAnchor="middle" fontSize={12} fontWeight={900} fontFamily="Arial" fill="#c0392b">DISTURB</text>
    </svg>
  );
};

export const PropView: React.FC<{id: string; text?: string; variant?: number}> = ({id, text = '', variant = 0}) => {
  switch (id) {
    case 'mug': return <Mug text={text} />;
    case 'bookshelf': return <Book text={text} />;
    case 'trophy': return <Trophy text={text} />;
    case 'tally': return <Whiteboard text={text} />;
    case 'gerald': return <Gerald stage={variant} />;
    default: return null;
  }
};
