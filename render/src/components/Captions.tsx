import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {SANS as FONT} from './Overlays';
import type {Word} from '../types';

// Narrator-only kinetic captions: short phrases (max 3 words), the spoken word highlighted, lower third.
export const Captions: React.FC<{words: Word[]}> = ({words}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const now = frame / fps;
  const idx = words.findIndex((w) => now >= w.start && now < w.end + 0.15);
  if (idx < 0) return null;
  const line = words[idx].lineId;
  const lineWords = words.map((w, i) => ({w, i})).filter((x) => x.w.lineId === line);
  const pos = lineWords.findIndex((x) => x.i === idx);
  const g0 = pos - (pos % 3);
  const group = lineWords.slice(g0, g0 + 3);
  return (
    <div style={{position: 'absolute', left: 60, right: 60, bottom: 330, display: 'flex', justifyContent: 'center', flexWrap: 'wrap', gap: 24}}>
      {group.map(({w, i}) => {
        const on = i === idx;
        return (
          <span key={i} style={{font: `900 74px ${FONT}`, color: on ? '#ffe14d' : '#fff', WebkitTextStroke: '3px rgba(0,0,0,0.85)', paintOrder: 'stroke', textShadow: '0 6px 18px rgba(0,0,0,0.45)', transform: `scale(${on ? 1.1 : 1})`, display: 'inline-block', textTransform: 'uppercase'}}>
            {w.word.replace(/[",]/g, '')}
          </span>
        );
      })}
    </div>
  );
};
