import React from 'react';
import type {Env, Shot, Track} from '../types';
import {Figure, type FigureAction, Mat} from './Figure';
import {rng, TRACKS} from './style';
import {CameraRig, Environment, Lights, Sky} from './World';

type Placed = {x: number; z: number; rot: number; action: FigureAction; seed: number; scale: number; y?: number};

const crowdLayout = (env: Env, count: number, behaviour: string, seed: number, p: number, t: number): Placed[] => {
  const r = rng(seed);
  const out: Placed[] = [];
  const kids = env === 'town' && behaviour === 'silent';
  for (let i = 0; i < count; i++) {
    let x: number, z: number, rot: number;
    if (env === 'stage') {
      // audience keeps a centre aisle clear: the low and push_in cameras travel down it
      do { x = (r() - 0.5) * 16; } while (Math.abs(x) < 2.4);
      z = 3 + r() * 9; rot = Math.PI + (r() - 0.5) * 0.3;
    } else if (env === 'room' || env === 'classroom') {
      const seats: [number, number, number][] = [[-1.2, -0.3, 0], [1.2, -0.3, 0], [-2.1, -1.4, Math.PI / 2], [2.1, -1.4, -Math.PI / 2], [0, -2.6, 0], [-2.8, 0.6, 0.4], [2.8, 0.6, -0.4], [0, 1.2, Math.PI]];
      const s = seats[i % seats.length];
      x = s[0]; z = s[1]; rot = s[2];
    } else if (kids) {
      x = ((i % 5) - 2) * 1.6; z = -2 - Math.floor(i / 5) * 1.7; rot = 0;
    } else {
      do {
        x = (r() - 0.5) * 20; z = -1 - r() * 13 + (r() < 0.25 ? 5 : 0);
      } while (Math.abs(x) < 1.8 && z > -3.5);
      rot = (r() - 0.5) * 1.2;
    }
    let action: FigureAction = 'idle';
    const s0 = Math.floor(r() * 100000);
    switch (behaviour) {
      case 'walk': {
        const dir = r() < 0.5 ? 1 : -1;
        const speed = 1 + r() * 0.6;
        x = ((x + dir * speed * t + 30) % 20 + 20) % 20 - 10;
        rot = dir * Math.PI / 2;
        action = 'walk';
        break;
      }
      case 'turn': {
        const face = Math.atan2(-x, -z);
        const k = Math.min(1, p / 0.3);
        rot = rot + (face - rot) * k * k;
        action = k < 1 ? 'idle' : 'freeze';
        break;
      }
      case 'apart': {
        const k = 1 + 0.9 * p;
        x *= k; z = z * k - 1;
        action = 'idle';
        break;
      }
      case 'scatter': {
        const k = 1 + 2.2 * p;
        x *= k; z *= k;
        rot = Math.atan2(x, z);
        action = 'walk';
        break;
      }
      case 'dance': action = 'dance'; rot *= 0.4; break;
      case 'cheer': action = 'cheer'; break;
      case 'freeze': action = 'freeze'; break;
      case 'silent': action = 'freeze'; rot = 0; break;
      default: action = 'idle';
    }
    if (env === 'room' && behaviour !== 'walk') action = action === 'freeze' ? 'freeze' : 'sit';
    out.push({x, z, rot, action: env === 'room' ? 'sit' : action, seed: s0, scale: kids ? 0.72 : 0.92 + r() * 0.16});
  }
  return out;
};

// Expanding ping rings over a head (the lie sound made visible).
const Ping: React.FC<{age: number; y: number}> = ({age, y}) => {
  if (age < 0 || age > 0.9) return null;
  return (
    <group position={[0, y, 0]}>
      {[0, 0.12].map((d) => {
        const a = age - d;
        if (a < 0) return null;
        const k = a / 0.78;
        return (
          <mesh key={d} rotation={[Math.PI / 2, 0, 0]} scale={0.3 + k * 1.6}>
            <torusGeometry args={[1, 0.06, 8, 48]} />
            <meshBasicMaterial color="#8ff0ff" transparent opacity={Math.max(0, 1 - k)} />
          </mesh>
        );
      })}
      <mesh scale={Math.max(0, 0.22 * (1 - age / 0.5))}><sphereGeometry args={[1, 16, 12]} /><meshBasicMaterial color="#e9fdff" /></mesh>
    </group>
  );
};

const MemoryGlow: React.FC<{t: number}> = ({t}) => (
  <group position={[0, 2.4, 0]}>
    {[...Array(9)].map((_, i) => {
      const a = t * 0.5 + (i / 9) * Math.PI * 2;
      const rad = 1.4 + (i % 3) * 0.35;
      return (
        <mesh key={i} position={[Math.cos(a) * rad, Math.sin(t * 1.3 + i) * 0.4 + (i % 3) * 0.3, Math.sin(a) * rad]} rotation={[0, -a, 0]}>
          <planeGeometry args={[0.55, 0.38]} />
          <meshBasicMaterial color={['#ffd27a', '#8fd3ff', '#ff9ec7', '#b8ff9e'][i % 4]} transparent opacity={0.75} side={2} />
        </mesh>
      );
    })}
  </group>
);

export type PingEvent = {who: 'hero' | number; at: number};

export const BeatScene: React.FC<{shot: Shot; track: Track; t: number; p: number; frame: number; seed: number; pings: PingEvent[]}> = ({shot, track, t, p, frame, seed, pings}) => {
  const time = shot.time ?? 'golden';
  const env = shot.env ?? 'coast';
  const crowd = shot.crowd ? crowdLayout(env, Math.min(shot.crowd.count, track === 'C' ? 50 : 70), shot.crowd.behaviour ?? 'idle', seed, p, t) : [];
  const heroAction = (shot.hero?.action ?? 'idle') as FigureAction;
  const heroPos: [number, number, number] = env === 'stage' ? [0, 0.5, -0.9] : env === 'room' ? [0, 0, heroAction === 'sit' ? -0.4 : 0.8] : [0, 0, 0];
  const st = TRACKS[track];
  const ageFor = (who: 'hero' | number) => {
    const mine = pings.filter((e) => e.who === who).map((e) => t - e.at).filter((a) => a >= 0);
    return mine.length ? Math.min(...mine) : -1;
  };
  const sunLift = (shot.fx ?? []).includes('sun_rise') ? p * 6 : 0;
  return (
    <>
      <Sky time={time} />
      <Lights time={time} track={track} sunLift={sunLift} />
      <Environment env={env} time={time} track={track} t={t} />
      {crowd.map((c, i) => (
        <group key={i} position={[c.x, c.y ?? 0, c.z]} rotation={[0, c.rot, 0]}>
          <Figure track={track} seed={c.seed} action={c.action} t={t} scale={c.scale} />
          {env === 'room' && <mesh position={[0, 0.25, -0.1]} castShadow><boxGeometry args={[0.9, 0.5, 0.9]} /><Mat color="#6b4423" style={st} /></mesh>}
          <Ping age={ageFor(i)} y={2.9 * c.scale + 0.4} />
        </group>
      ))}
      {shot.hero && (
        <group position={heroPos}>
          <Figure track={track} seed={seed * 7 + 3} action={heroAction} t={t} scale={1.05} talk={heroAction === 'talk' ? Math.abs(Math.sin(t * 11)) : 0} />
          {heroAction === 'sit' && <mesh position={[0, 0.25, -0.1]} castShadow><boxGeometry args={[0.9, 0.5, 0.9]} /><Mat color="#6b4423" style={st} /></mesh>}
          <Ping age={ageFor('hero')} y={3.4} />
          {(shot.fx ?? []).includes('memory_glow') && <MemoryGlow t={t} />}
        </group>
      )}
      <CameraRig move={shot.camera ?? 'push_in'} p={p} frame={frame} target={[heroPos[0], heroPos[1] + 1.8, heroPos[2]]} />
    </>
  );
};
