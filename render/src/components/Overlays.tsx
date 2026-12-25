import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont as loadSerif} from '@remotion/google-fonts/PlayfairDisplay';
import {loadFont as loadSans} from '@remotion/google-fonts/Inter';

export const {fontFamily: SERIF} = loadSerif('normal', {weights: ['600', '800'], subsets: ['latin']});
export const {fontFamily: SANS} = loadSans('normal', {weights: ['600', '800', '900'], subsets: ['latin']});

const TIER_LINE: Record<string, string> = {micro: 'YOU', niche: 'THE WEIRD EDGES', societal: 'EVERYONE'};

const useIn = (delay = 0) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return spring({frame: frame - delay, fps, config: {damping: 16, stiffness: 120}});
};

// Big white serif title (reference image 3): words land one by one in the upper third.
export const Title: React.FC<{text: string}> = ({text}) => {
  const frame = useCurrentFrame();
  const words = text.split(' ');
  return (
    <div style={{position: 'absolute', top: 210, left: 70, right: 70, textAlign: 'center', font: `800 96px/1.08 ${SERIF}`, color: '#fff', textShadow: '0 6px 30px rgba(0,0,0,0.45)'}}>
      {words.map((w, i) => {
        const k = interpolate(frame, [i * 3, i * 3 + 8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
        return <span key={i} style={{display: 'inline-block', marginRight: 22, opacity: k, transform: `translateY(${(1 - k) * 30}px)`}}>{w}</span>;
      })}
    </div>
  );
};

// Timeline stamp (reference image 1): large cream serif with a small-caps line; shrinks to a corner badge.
export const Stamp: React.FC<{text: string; tier?: string; sub?: string; beatFrames: number; first: boolean}> = ({text, tier, sub, beatFrames, first}) => {
  const frame = useCurrentFrame();
  const s = useIn(0);
  const shrink = first ? interpolate(frame, [Math.min(32, beatFrames * 0.5), Math.min(44, beatFrames * 0.7)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 1;
  const big = 150 - shrink * 76;
  return (
    <div style={{position: 'absolute', top: interpolate(shrink, [0, 1], [300, 130]), left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: s}}>
      <div style={{font: `600 ${big}px/1 ${SERIF}`, color: '#fff8e1', textShadow: '0 4px 24px rgba(0,0,0,0.35)', letterSpacing: 2}}>{text}</div>
      {(sub || tier) && <div style={{marginTop: 18 - shrink * 10, font: `800 ${34 - shrink * 12}px ${SANS}`, letterSpacing: 6, color: '#fff3c9', textShadow: '0 2px 12px rgba(0,0,0,0.5)'}}>{sub ?? TIER_LINE[tier ?? ''] ?? ''}</div>}
    </div>
  );
};

export const Question: React.FC<{text: string}> = ({text}) => {
  const s = useIn(4);
  return (
    <div style={{position: 'absolute', top: 260, left: 60, right: 60, display: 'flex', flexDirection: 'column', alignItems: 'center', transform: `scale(${0.8 + 0.2 * s})`, opacity: s}}>
      <div style={{font: `800 92px/1.08 ${SERIF}`, color: '#fff', textAlign: 'center', textShadow: '0 6px 30px rgba(0,0,0,0.5)'}}>{text}</div>
      <div style={{marginTop: 34, padding: '14px 34px', borderRadius: 60, background: '#ffe14d', font: `900 44px ${SANS}`, color: '#111'}}>💬 COMMENT BELOW</div>
    </div>
  );
};

export const Logo: React.FC = () => {
  const s = useIn(2);
  return (
    <div style={{position: 'absolute', top: 720, left: 0, right: 0, textAlign: 'center', opacity: s, transform: `translateY(${(1 - s) * 30}px)`}}>
      <div style={{font: `800 104px/1 ${SERIF}`, color: '#fff8e1', textShadow: '0 6px 30px rgba(0,0,0,0.45)'}}>Reality,</div>
      <div style={{font: `800 104px/1.05 ${SERIF}`, color: '#fff8e1', fontStyle: 'italic', textShadow: '0 6px 30px rgba(0,0,0,0.45)'}}>rewritten.</div>
      <div style={{marginTop: 24, font: `800 30px ${SANS}`, letterSpacing: 6, color: '#fff3c9'}}>WHAT IF EVERYTHING WERE DIFFERENT?</div>
    </div>
  );
};
