import React from 'react';
import type {HeroAction, Track} from '../types';
import {rng, TRACKS, type TrackStyle} from './style';

export type FigureAction = HeroAction | 'dance' | 'cheer' | 'freeze';

// One material switch for every track: standard (A), faceted (B) or physical with clearcoat (C).
export const Mat: React.FC<{color: string; style: TrackStyle; rough?: number; emissive?: string; opacity?: number}> = ({color, style, rough = 0.6, emissive, opacity}) =>
  style.physical ? (
    <meshPhysicalMaterial color={color} roughness={rough * 0.8} clearcoat={0.35} clearcoatRoughness={0.4} sheen={0.2} emissive={emissive ?? '#000'} transparent={opacity !== undefined} opacity={opacity ?? 1} />
  ) : (
    <meshStandardMaterial color={color} roughness={rough} flatShading={style.flat} emissive={emissive ?? '#000'} transparent={opacity !== undefined} opacity={opacity ?? 1} />
  );

type Pose = {legL: number; legR: number; armL: [number, number]; armR: [number, number]; head: number; headTilt: number; bob: number; sway: number; sit: boolean; book: boolean};

const pose = (action: FigureAction, t: number, seed: number): Pose => {
  const ph = seed * 1.7;
  const p: Pose = {legL: 0, legR: 0, armL: [0, 0.08], armR: [0, -0.08], head: Math.sin(t * 0.8 + ph) * 0.12, headTilt: 0, bob: Math.sin(t * 2 + ph) * 0.015, sway: 0, sit: false, book: false};
  switch (action) {
    case 'walk': {
      const s = Math.sin(t * 6.5 + ph);
      p.legL = s * 0.55; p.legR = -s * 0.55; p.armL = [-s * 0.5, 0.08]; p.armR = [s * 0.5, -0.08]; p.bob = Math.abs(Math.cos(t * 6.5 + ph)) * 0.08;
      break;
    }
    case 'talk':
      p.head = Math.sin(t * 5 + ph) * 0.08; p.headTilt = Math.sin(t * 3.1 + ph) * 0.06; p.armR = [-0.7 - Math.sin(t * 4 + ph) * 0.25, -0.35];
      break;
    case 'cover_mouth':
      p.armR = [-2.55, -0.45]; p.head = -0.1; p.headTilt = 0.08;
      break;
    case 'shrug': {
      const k = Math.max(0, Math.sin(t * 3 + ph));
      p.armL = [-0.4 * k, 0.9 * k + 0.1]; p.armR = [-0.4 * k, -0.9 * k - 0.1]; p.headTilt = 0.15 * k; p.bob = 0.05 * k;
      break;
    }
    case 'dance': {
      const s = Math.sin(t * 7 + ph);
      p.armL = [-2.6 + s * 0.4, 0.5]; p.armR = [-2.6 - s * 0.4, -0.5]; p.sway = s * 0.18; p.bob = Math.abs(Math.sin(t * 7 + ph)) * 0.18; p.legL = s * 0.25; p.legR = -s * 0.25;
      break;
    }
    case 'cheer': {
      const k = Math.abs(Math.sin(t * 5 + ph));
      p.armL = [-2.9, 0.3]; p.armR = [-2.9, -0.3]; p.bob = k * 0.3;
      break;
    }
    case 'point':
      p.armR = [-1.5, -0.1]; p.head = 0.15;
      break;
    case 'freeze':
      p.head = 0; p.bob = 0; p.armR = [-0.25, -0.1];
      break;
    case 'sit':
      p.sit = true; p.legL = -1.5; p.legR = -1.5; p.armL = [-0.6, 0.1]; p.armR = [-0.6, -0.1];
      break;
    case 'read':
      p.book = true; p.armL = [-1.1, 0.25]; p.armR = [-1.1, -0.25]; p.head = 0; p.headTilt = 0.25;
      break;
    case 'look_camera':
      p.head = 0; p.headTilt = 0; p.bob = 0;
      break;
    default:
      break;
  }
  return p;
};

export const Figure: React.FC<{track: Track; seed: number; action?: FigureAction; t: number; scale?: number; talk?: number}> = ({track, seed, action = 'idle', t, scale = 1, talk = 0}) => {
  const st = TRACKS[track];
  const r = rng(seed);
  const skin = st.skin[Math.floor(r() * st.skin.length)];
  const shirt = st.shirts[Math.floor(r() * st.shirts.length)];
  const legs = st.legs[Math.floor(r() * st.legs.length)];
  const hair = ['#1b1b1b', '#3b2416', '#6b4423', '#c9a45c', '#8a3b1f'][Math.floor(r() * 5)];
  const ps = pose(action, t, seed);
  const mouth = 0.04 + talk * 0.09;
  const y0 = ps.sit ? -0.45 : 0;
  const seg = st.segments;

  const limb = (len: number, w: number, color: string) =>
    track === 'A' ? (
      <mesh position={[0, -len / 2, 0]} castShadow><boxGeometry args={[w, len, w]} /><Mat color={color} style={st} /></mesh>
    ) : track === 'B' ? (
      <mesh position={[0, -len / 2, 0]} castShadow><cylinderGeometry args={[w * 0.55, w * 0.42, len, seg]} /><Mat color={color} style={st} /></mesh>
    ) : (
      <mesh position={[0, -len / 2, 0]} castShadow><capsuleGeometry args={[w * 0.48, len - w, 8, 16]} /><Mat color={color} style={st} rough={0.5} /></mesh>
    );

  return (
    <group scale={scale} position={[0, ps.bob + y0, 0]} rotation={[0, 0, ps.sway]}>
      {/* legs */}
      <group position={[-0.24, 0.95, 0]} rotation={[ps.legL, 0, 0]}>{limb(0.95, 0.42, legs)}</group>
      <group position={[0.24, 0.95, 0]} rotation={[ps.legR, 0, 0]}>{limb(0.95, 0.42, legs)}</group>
      {/* torso */}
      {track === 'A' && <mesh position={[0, 1.42, 0]} castShadow><boxGeometry args={[0.98, 0.95, 0.5]} /><Mat color={shirt} style={st} /></mesh>}
      {track === 'B' && <mesh position={[0, 1.42, 0]} castShadow><cylinderGeometry args={[0.5, 0.38, 0.98, seg]} /><Mat color={shirt} style={st} /></mesh>}
      {track === 'C' && <mesh position={[0, 1.42, 0]} castShadow><capsuleGeometry args={[0.38, 0.45, 12, 24]} /><Mat color={shirt} style={st} rough={0.7} /></mesh>}
      {/* arms */}
      <group position={[-0.68, 1.85, 0]} rotation={[ps.armL[0], 0, ps.armL[1]]}>{limb(0.9, 0.36, track === 'A' ? skin : shirt)}{track !== 'A' && <mesh position={[0, -0.95, 0]}><sphereGeometry args={[0.15, seg, Math.max(4, seg / 2)]} /><Mat color={skin} style={st} /></mesh>}</group>
      <group position={[0.68, 1.85, 0]} rotation={[ps.armR[0], 0, ps.armR[1]]}>{limb(0.9, 0.36, track === 'A' ? skin : shirt)}{track !== 'A' && <mesh position={[0, -0.95, 0]}><sphereGeometry args={[0.15, seg, Math.max(4, seg / 2)]} /><Mat color={skin} style={st} /></mesh>}</group>
      {ps.book && <mesh position={[0, 1.45, 0.62]} rotation={[-0.5, 0, 0]} castShadow><boxGeometry args={[0.6, 0.45, 0.08]} /><Mat color="#c0392b" style={st} /></mesh>}
      {/* head */}
      <group position={[0, 2.22, 0]} rotation={[ps.headTilt, ps.head, 0]}>
        {track === 'A' && (
          <>
            <mesh position={[0, 0.18, 0]} castShadow><boxGeometry args={[0.72, 0.68, 0.68]} /><Mat color={skin} style={st} /></mesh>
            <mesh position={[0, 0.55, -0.02]}><boxGeometry args={[0.76, 0.12, 0.72]} /><Mat color={hair} style={st} /></mesh>
            <mesh position={[-0.15, 0.24, 0.345]}><boxGeometry args={[0.09, 0.13, 0.02]} /><meshBasicMaterial color="#111" /></mesh>
            <mesh position={[0.15, 0.24, 0.345]}><boxGeometry args={[0.09, 0.13, 0.02]} /><meshBasicMaterial color="#111" /></mesh>
            <mesh position={[0, 0.03, 0.345]}><boxGeometry args={[0.26, mouth, 0.02]} /><meshBasicMaterial color="#3a1010" /></mesh>
          </>
        )}
        {track === 'B' && (
          <>
            <mesh position={[0, 0.2, 0]} castShadow><icosahedronGeometry args={[0.4, 0]} /><Mat color={skin} style={st} /></mesh>
            <mesh position={[0, 0.42, -0.05]} rotation={[0.2, 0, 0]}><icosahedronGeometry args={[0.36, 0]} /><Mat color={hair} style={st} /></mesh>
            <mesh position={[-0.14, 0.24, 0.34]}><boxGeometry args={[0.07, 0.07, 0.04]} /><meshBasicMaterial color="#1a1a1a" /></mesh>
            <mesh position={[0.14, 0.24, 0.34]}><boxGeometry args={[0.07, 0.07, 0.04]} /><meshBasicMaterial color="#1a1a1a" /></mesh>
            <mesh position={[0, 0.06, 0.35]}><boxGeometry args={[0.16, mouth * 0.8, 0.03]} /><meshBasicMaterial color="#5a2020" /></mesh>
          </>
        )}
        {track === 'C' && (
          <>
            <mesh position={[0, 0.2, 0]} castShadow><sphereGeometry args={[0.38, 32, 24]} /><Mat color={skin} style={st} rough={0.55} /></mesh>
            <mesh position={[0, 0.3, -0.04]} scale={[1.04, 0.85, 1.04]}><sphereGeometry args={[0.39, 32, 16, 0, Math.PI * 2, 0, Math.PI * 0.55]} /><Mat color={hair} style={st} rough={0.8} /></mesh>
            {[-0.13, 0.13].map((x) => (
              <group key={x} position={[x, 0.24, 0.33]}>
                <mesh><sphereGeometry args={[0.065, 16, 12]} /><meshPhysicalMaterial color="#ffffff" roughness={0.2} clearcoat={1} /></mesh>
                <mesh position={[0, 0, 0.045]}><sphereGeometry args={[0.035, 12, 8]} /><meshStandardMaterial color="#2a1a10" /></mesh>
              </group>
            ))}
            <mesh position={[0, 0.06, 0.355]} scale={[1, Math.max(0.3, mouth * 6), 1]}><sphereGeometry args={[0.06, 16, 8]} /><meshStandardMaterial color="#6a2525" /></mesh>
            <mesh position={[0, 0.15, 0.37]}><sphereGeometry args={[0.04, 12, 8]} /><Mat color={skin} style={st} /></mesh>
          </>
        )}
      </group>
    </group>
  );
};
