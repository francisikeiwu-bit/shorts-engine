// Crowds, speakers and the hero in a Blender-modelled set, animated with three.js.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import type {BeatEvents, Env, Shot, Track} from '../types';
import {Avatar, type Action, type Expression} from './Avatar';
import seats from './seats.json';
import {isInterior, SetModel, setFor, type SetName} from './Set';
import {rng} from './style';
import {CameraRig, Environment, Lights, Sky} from './World';

type Placed = {x: number; y?: number; z: number; rot: number; action: Action; seed: number; scale: number; id?: string};

const SIT = seats.seat_height + 0.17; // hip height when seated
const fromBlender = ([x, y, r]: number[]): {x: number; z: number; rot: number} => ({x, z: -y, rot: r});

// Where extras stand in each set (the hero is at the origin; the camera sits at +z).
const crowdLayout = (set: SetName | undefined, env: Env, count: number, behaviour: string, seed: number, p: number, t: number): Placed[] => {
  const r = rng(seed);
  const out: Placed[] = [];
  const kids = behaviour === 'silent';
  for (let i = 0; i < count; i++) {
    let x: number, z: number, rot: number;
    if (set === 'stage') {
      do { x = (r() - 0.5) * 16; } while (Math.abs(x) < 2.4); // a centre aisle for the camera
      z = 3 + r() * 9; rot = Math.PI + (r() - 0.5) * 0.3;
    } else if (kids) {
      x = ((i % 5) - 2) * 1.5; z = -2 - Math.floor(i / 5) * 1.6; rot = 0;
    } else {
      const zMin = set === 'street' ? -5.2 : -7, zMax = set === 'street' ? 3.4 : 5; // street: stay on the pavement, clear of the shopfronts
      do {
        x = (r() - 0.5) * 22; z = zMin + r() * (zMax - zMin);
      } while ((Math.abs(x) < 2.2 && z > -3.5) || (Math.abs(x) < 5 && z > 1.2)); // keep the hero and the camera's path clear
      rot = (r() - 0.5) * 1.2 + (z > 0 ? Math.PI : 0) * (r() < 0.5 ? 1 : 0);
    }
    let action: Action = 'idle';
    const s0 = Math.floor(r() * 100000);
    switch (behaviour) {
      case 'walk': {
        const dir = r() < 0.5 ? 1 : -1;
        const speed = 1.1 + r() * 0.5;
        x = ((x + dir * speed * t + 33) % 22 + 22) % 22 - 11;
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
      case 'apart': { const k = 1 + 0.9 * p; x *= k; z = z * k - 1; action = r() < 0.4 ? 'arms_crossed' : 'idle'; break; }
      case 'scatter': { const k = 1 + 2.2 * p; x *= k; z *= k; rot = Math.atan2(x, z); action = 'walk'; break; }
      case 'dance': action = 'dance'; rot *= 0.4; break;
      case 'cheer': action = 'cheer'; break;
      case 'freeze': action = 'freeze'; break;
      case 'silent': action = 'freeze'; rot = 0; break;
      default: action = r() < 0.15 ? 'phone' : r() < 0.2 ? 'arms_crossed' : 'idle';
    }
    out.push({x, z, rot, action, seed: s0, scale: kids ? 0.72 : 0.93 + r() * 0.12});
  }
  return out;
};

// A speech bubble over a speaker's head while they talk (block-game style chat bubble).
const Bubble: React.FC<{text: string; y: number; age: number; dur: number}> = ({text, y, age, dur}) => {
  const tex = useMemo(() => {
    const c = document.createElement('canvas');
    const ctx = c.getContext('2d')!;
    const font = 'bold 46px Inter, Arial, sans-serif';
    ctx.font = font;
    // wrap to lines of at most ~16 characters so the bubble stays narrow on a vertical screen
    const lines: string[] = [];
    for (const word of text.split(' ')) {
      const last = lines[lines.length - 1];
      if (last !== undefined && (last + ' ' + word).length <= 16) lines[lines.length - 1] = last + ' ' + word;
      else lines.push(word);
    }
    const w = Math.max(...lines.map((l) => ctx.measureText(l).width)) + 70;
    const boxH = 30 + lines.length * 56;
    c.width = Math.ceil(w); c.height = boxH + 34;
    ctx.font = font;
    ctx.fillStyle = 'rgba(255,255,255,0.96)';
    ctx.beginPath();
    ctx.roundRect(4, 4, c.width - 8, boxH, 34);
    ctx.moveTo(c.width / 2 - 18, boxH + 2); ctx.lineTo(c.width / 2, boxH + 30); ctx.lineTo(c.width / 2 + 18, boxH + 2);
    ctx.fill();
    ctx.fillStyle = '#1b1b1f';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    lines.forEach((l, i) => ctx.fillText(l, c.width / 2, 4 + 15 + 28 + i * 56));
    const tx = new THREE.CanvasTexture(c);
    tx.colorSpace = THREE.SRGBColorSpace;
    return {tx, aspect: c.width / c.height};
  }, [text]);
  if (age < 0 || age > dur + 0.5) return null;
  const pop = Math.min(1, age / 0.12);
  const h = 0.24 * (tex.aspect < 3 ? 2.2 : 1.6) * pop;
  return (
    <sprite position={[0, y + 0.35, 0]} scale={[h * tex.aspect, h, 1]} renderOrder={10}>
      <spriteMaterial map={tex.tx} transparent depthTest={false} opacity={age > dur + 0.3 ? Math.max(0, 1 - (age - dur - 0.3) / 0.2) : 1} />
    </sprite>
  );
};

// Expanding ping rings over a head (the lie sound made visible).
const Ping: React.FC<{age: number; y: number}> = ({age, y}) => {
  if (age < 0 || age > 0.9) return null;
  return (
    <group position={[0, y, 0]} scale={0.6}>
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

export type PingEvent = {who: string; at: number};

type Person = {id: string; x: number; y: number; z: number; rot: number; action: Action; seed: number; scale: number};

export const BeatScene: React.FC<{shot: Shot; track: Track; t: number; local: number; p: number; frame: number; seed: number; events: BeatEvents; castSeed: number}> = ({shot, track, t, local, p, frame, seed, events, castSeed}) => {
  const time = shot.time ?? 'golden';
  const env = shot.env ?? 'coast';
  const set = setFor(env);
  const interior = isInterior(set?.name);
  const heroAction = (shot.hero?.action ?? 'idle') as Action;
  const speakers = [...new Set(events.talk.map((e) => e.who))];
  const onScreen = [...new Set([...speakers, ...(shot.cast ?? [])])];
  // Each named character keeps one look for the whole video (seeded by name), so the family at dinner stays the same family.
  const lookSeed = (id: string) => castSeed + [...id].reduce((a, ch) => a * 31 + ch.charCodeAt(0), 7) % 9973;

  // Who is on screen and where.
  const people: Person[] = [];
  if (set?.name === 'office') {
    const iv = fromBlender(seats.office.interviewer), cd = fromBlender(seats.office.candidate);
    people.push({id: 'interviewer', x: iv.x, y: 0, z: iv.z, rot: iv.rot, action: 'sit', seed: lookSeed('interviewer'), scale: 1});
    const cand = speakers.find((w) => w !== 'interviewer') ?? (shot.hero ? 'hero' : 'candidate');
    people.push({id: cand, x: cd.x, y: 0, z: cd.z, rot: cd.rot, action: 'sit', seed: lookSeed(cand), scale: 1});
  } else if (set?.name === 'dining') {
    // the same family in the same seats in every dinner shot; speakers not in the list take the free seats
    const order = ['aunt', 'dad', 'cousin', 'hero', 'gran', 'kid'];
    for (const w of speakers) if (!order.includes(w)) order[order.findIndex((n) => !speakers.includes(n) && n !== 'hero')] = w;
    // sitcom staging: nobody sits with their back to the camera (the two near seats stay empty)
    seats.dining.slice(0, 4).forEach((s, i) => {
      const pos = fromBlender(s);
      const id = order[i];
      people.push({id, x: pos.x, y: 0, z: pos.z, rot: pos.rot, action: 'sit', seed: lookSeed(id), scale: 1});
    });
  } else {
    const heroPos: [number, number, number] = env === 'stage' ? [0, 1.0, -0.9] : [0, 0, 0];
    if (shot.hero) people.push({id: 'hero', x: heroPos[0], y: heroPos[1], z: heroPos[2], rot: 0, action: heroAction, seed: lookSeed('hero'), scale: 1.04});
    const others = onScreen.filter((w) => w !== 'hero');
    others.forEach((w, i) => {
      const side = i % 2 === 0 ? 1 : -1;
      people.push({id: w, x: side * (1.25 + Math.floor(i / 2) * 1.1), y: 0, z: 0.35, rot: -side * 1.1, action: 'idle', seed: lookSeed(w), scale: 1});
    });
    if (shot.hero && others.length) people[0].rot = 0.55; // the hero turns towards whoever they're talking to
  }
  const crowd = !interior && shot.crowd ? crowdLayout(set?.name, env, Math.min(shot.crowd.count, track === 'C' ? 45 : 60), shot.crowd.behaviour ?? 'idle', seed, p, t) : [];

  const pingAge = (who: string) => {
    const mine = events.pings.filter((e) => e.who === who).map((e) => local - e.at).filter((a) => a >= 0);
    return mine.length ? Math.min(...mine) : -1;
  };
  const anyPing = events.pings.some((e) => local >= e.at);
  const talkNow = (who: string) => events.talk.find((e) => local >= e.start && local <= e.end && e.who === who);
  const expressionFor = (who: string, i: number): Expression => {
    const age = pingAge(who);
    if (age >= 0 && age < 2.5) return 'shock';
    if (talkNow(who)) return 'smile';
    if (anyPing) return i % 3 === 0 ? 'worried' : 'neutral';
    return i % 4 === 0 ? 'neutral' : 'smile';
  };
  // What the camera frames: the whole table indoors, otherwise the hero (or whoever speaks first).
  const lead = people.find((m) => m.id === 'hero') ?? people.find((m) => speakers.includes(m.id)) ?? people[0];
  const target: [number, number, number] =
    set?.name === 'dining' ? [0, 1.1, -0.75]
    : set?.name === 'office' ? [(people[0].x + people[1].x) / 2, 1.15, (people[0].z + people[1].z) / 2]
    : lead ? [lead.x, lead.y + 1.8, lead.z] : [0, 1.8, 0];
  const sunLift = (shot.fx ?? []).includes('sun_rise') ? p * 6 : 0;
  return (
    <>
      <Sky time={time} />
      <Lights time={time} track={track} sunLift={sunLift} interior={interior} />
      {set ? <SetModel name={set.name} offset={set.offset} /> : <Environment env={env} time={time} track={track} t={t} />}
      {crowd.map((c, i) => {
        const id = `crowd${i}`;
        return (
          <group key={id} position={[c.x, 0, c.z]} rotation={[0, c.rot, 0]}>
            <Avatar track={track} seed={c.seed} action={c.action} t={t} scale={c.scale} expression={expressionFor(id, i)} />
          </group>
        );
      })}
      {people.map((m, i) => {
        const talk = talkNow(m.id);
        const ev = events.talk.find((e) => e.who === m.id && local >= e.start - 0.05 && local <= e.end + 0.5);
        const headY = (m.action === 'sit' ? 1.8 - SIT * 0 - 0.33 : 1.85) * m.scale;
        return (
          <group key={m.id} position={[m.x, m.y, m.z]} rotation={[0, m.rot, 0]}>
            <Avatar track={track} seed={m.seed} action={m.action} t={t} talking={talk ? 1 : 0} expression={expressionFor(m.id, i + 1)} scale={m.scale} sitDrop={0.16} />
            <Ping age={pingAge(m.id)} y={headY + 0.5} />
            {ev && <Bubble text={ev.text} y={headY} age={local - ev.start} dur={ev.end - ev.start} />}
            {m.id === 'hero' && (shot.fx ?? []).includes('memory_glow') && <MemoryGlow t={t} />}
          </group>
        );
      })}
      <CameraRig move={shot.camera ?? 'push_in'} p={p} frame={frame} target={target} interior={interior} roomHalf={set?.name === 'dining' ? 1.7 : 3.2} />
    </>
  );
};
