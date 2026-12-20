import React from 'react';
import {Img, staticFile, useCurrentFrame} from 'remotion';
import {PALETTES, type PaletteName} from '../palette';

// Flat editorial rooms drawn in SVG (1080x1920). Generated art can replace these later.
export const Background: React.FC<{bg: string; palette: PaletteName; image?: string | null}> = ({bg, palette, image}) => {
  const p = PALETTES[palette];
  const frame = useCurrentFrame();
  if (image) {
    // Generated room art with a slow drift so the background never sits still.
    return (
      <div style={{position: 'absolute', inset: 0, overflow: 'hidden'}}>
        <Img src={staticFile(image)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${1.06 + frame * 0.0004}) translateX(${Math.sin(frame / 90) * 10}px)`, filter: palette === 'sepia' ? 'sepia(0.6) saturate(0.8)' : 'none'}} />
        <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 45%, transparent 60%, rgba(0,0,0,0.3))'}} />
      </div>
    );
  }
  const W = 1080, H = 1920;
  const windowEl = (x: number, y: number, w: number, h: number) => (
    <g>
      <rect x={x} y={y} width={w} height={h} fill={p.sky} stroke={p.ink} strokeWidth={10} />
      <line x1={x + w / 2} y1={y} x2={x + w / 2} y2={y + h} stroke={p.ink} strokeWidth={8} />
      <line x1={x} y1={y + h / 2} x2={x + w} y2={y + h / 2} stroke={p.ink} strokeWidth={8} />
      {palette === 'evening' || palette === 'night' ? <circle cx={x + w * 0.75} cy={y + h * 0.25} r={26} fill="#fff6d5" opacity={0.9} /> : null}
    </g>
  );
  const rooms: Record<string, React.ReactNode> = {
    kitchen: (
      <g>
        {windowEl(620, 300, 320, 380)}
        <rect x={0} y={1180} width={W} height={60} fill={p.accent} opacity={0.9} />
        <rect x={0} y={1240} width={W} height={420} fill={p.ink} opacity={0.55} />
        {[0, 1, 2].map((i) => <rect key={i} x={60 + i * 180} y={260} width={160} height={300} rx={10} fill={p.paper} opacity={0.18} />)}
      </g>
    ),
    living: (
      <g>
        {windowEl(120, 280, 360, 440)}
        <rect x={700} y={420} width={16} height={700} fill={p.ink} />
        <path d="M640 420 L780 420 L740 320 L680 320 Z" fill={p.accent} />
        <rect x={60} y={1060} width={960} height={300} rx={60} fill={p.accent} opacity={0.75} />
        <rect x={60} y={980} width={960} height={140} rx={50} fill={p.accent} opacity={0.55} />
      </g>
    ),
    office: (
      <g>
        {windowEl(140, 260, 800, 520)}
        <rect x={0} y={1220} width={W} height={50} fill={p.paper} opacity={0.85} />
        <rect x={0} y={1270} width={W} height={60} fill={p.ink} opacity={0.4} />
      </g>
    ),
    bedroom: (
      <g>
        {windowEl(650, 300, 300, 360)}
        <rect x={40} y={980} width={1000} height={360} rx={40} fill={p.paper} opacity={0.6} />
        <rect x={40} y={780} width={420} height={260} rx={30} fill={p.accent} opacity={0.6} />
      </g>
    ),
    restaurant: (
      <g>
        {[220, 540, 860].map((x) => <g key={x}><line x1={x} y1={0} x2={x} y2={300} stroke={p.ink} strokeWidth={5} /><path d={`M${x - 70} 380 L${x + 70} 380 L${x + 40} 300 L${x - 40} 300 Z`} fill={p.accent} /><circle cx={x} cy={390} r={30} fill="#fff3b0" opacity={0.6 + Math.sin(frame / 9 + x) * 0.1} /></g>)}
        <ellipse cx={540} cy={1270} rx={520} ry={90} fill={p.paper} opacity={0.9} />
      </g>
    ),
    memory: (
      <g>
        <circle cx={540} cy={820} r={700} fill={p.paper} opacity={0.35} />
        {windowEl(380, 300, 320, 360)}
        <rect x={140} y={1180} width={800} height={40} rx={10} fill={p.ink} opacity={0.5} />
      </g>
    ),
    mind: (
      <g opacity={0.5}>
        {[...Array(12)].map((_, i) => <line key={i} x1={0} y1={i * 170 + ((frame * 2) % 170)} x2={W} y2={i * 170 + ((frame * 2) % 170)} stroke={p.accent} strokeWidth={2} />)}
        {[...Array(7)].map((_, i) => <line key={'v' + i} x1={i * 180} y1={0} x2={i * 180} y2={H} stroke={p.accent} strokeWidth={2} />)}
      </g>
    ),
    plain: null,
  };
  return (
    <svg viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0, width: '100%', height: '100%'}}>
      <defs>
        <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={p.wall} />
          <stop offset="1" stopColor={p.floor} />
        </linearGradient>
        <radialGradient id="vig" cx="0.5" cy="0.45" r="0.75">
          <stop offset="0.6" stopColor="#000" stopOpacity={0} />
          <stop offset="1" stopColor="#000" stopOpacity={palette === 'sepia' ? 0.45 : 0.3} />
        </radialGradient>
      </defs>
      <rect width={W} height={H} fill="url(#wall)" />
      {rooms[bg] ?? null}
      <rect width={W} height={H} fill="url(#vig)" />
    </svg>
  );
};
