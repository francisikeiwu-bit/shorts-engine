// Crowds, speakers and the hero in a Blender-modelled set, animated with three.js.
import {useLoader} from '@react-three/fiber';
import React, {useMemo} from 'react';
import {staticFile} from 'remotion';
import * as THREE from 'three';
import type {BeatEvents, Env, Gear, LieEffect, Shot, Track} from '../types';
import {Avatar, EXTRA_MODELS, type Action, type Expression} from './Avatar';
import seats from './seats.json';
import {isInterior, SetModel, setFor, type SetName} from './Set';
import {rng} from './style';
import {Confetti, CrowdFill, HallBack, HERO_SEAT, SEAT_FWD, STAGE_TOP, STAND_FWD, StageBeams, stageSpot, venueCrowd, VenueLights} from './Venue';
import {CameraRig, Environment, Lights, Sky} from './World';
import {XmasDressing} from './Xmas';

type Placed = {x: number; y?: number; z: number; rot: number; action: Action; seed: number; scale: number; id?: string};

// The city through the interview office's window (blender/window_art.py), laid over the window pane that
// blender/world.py set_office builds on the back wall (5 m x 2 m, centre 1.6 m up, 4.31 m back), and a
// ceiling with light panels at the cornice (the set has walls only, so a level camera saw sky over them).
const OFFICE_VIEW_VERSION = 1;
const OFFICE_LIGHTS: [number, number][] = [[-1.6, -2.6], [1.6, -2.6], [-1.6, 0.6], [1.6, 0.6]];
const OfficeView: React.FC = () => {
  const tex = useLoader(THREE.TextureLoader, `${staticFile('models/tex/office-view.jpg')}?v=${OFFICE_VIEW_VERSION}`);
  tex.colorSpace = THREE.SRGBColorSpace;
  return (
    <>
      <mesh position={[0, 1.6, -4.3]}>
        <planeGeometry args={[5, 2]} />
        <meshBasicMaterial map={tex} toneMapped={false} />
      </mesh>
      <mesh position={[0, 3.05, 0]} rotation={[Math.PI / 2, 0, 0]}>
        <planeGeometry args={[9, 9]} />
        <meshStandardMaterial color="#e6e4df" roughness={0.95} side={THREE.DoubleSide} />
      </mesh>
      {OFFICE_LIGHTS.map(([x, z]) => (
        <mesh key={`${x},${z}`} position={[x, 3.04, z]} rotation={[Math.PI / 2, 0, 0]}>
          <planeGeometry args={[1.2, 0.6]} />
          <meshBasicMaterial color="#fbfaf4" side={THREE.DoubleSide} />
        </mesh>
      ))}
    </>
  );
};

const SIT = seats.seat_height + 0.17; // hip height when seated
// a younger self is the same model, smaller: Sam at five, at sixteen, grown up
const AGE_SCALE: Record<string, number> = {kid: 0.64, teen: 0.92, adult: 1};
// a smaller sitter sinks below the seat unless lifted: hips sit at scale * SIT, the seat stays where it is
const seatLift = (scale: number) => seats.seat_height * (1 - scale);
const fromBlender = ([x, y, r]: number[]): {x: number; z: number; rot: number} => ({x, z: -y, rot: r});

// Where extras stand in each set (the hero is at the origin; the camera sits at +z).
const crowdLayout = (set: SetName | undefined, env: Env, count: number, behaviour: string, seed: number, p: number, t: number, heroHere = true): Placed[] => {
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
      } while (heroHere ? (Math.abs(x) < 2.2 && z > -3.5) || (Math.abs(x) < 5 && z > 1.2) // keep the hero and the camera's path clear
        : Math.abs(x) < 3 && z > 1.6); // no hero: the crowd fills the middle of the street, the camera's path stays clear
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
  if (behaviour === 'turn' && !heroHere) {
    // nobody in the middle to look at: people turn to stare at whoever is nearest them
    const k = Math.min(1, p / 0.3);
    for (const a of out) {
      let best: Placed | undefined, bd = Infinity;
      for (const b of out) {
        const d = (a.x - b.x) ** 2 + (a.z - b.z) ** 2;
        if (b !== a && d < bd) { bd = d; best = b; }
      }
      if (best) {
        let face = Math.atan2(best.x - a.x, best.z - a.z);
        while (face - a.rot > Math.PI) face -= 2 * Math.PI;
        while (face - a.rot < -Math.PI) face += 2 * Math.PI;
        a.rot += (face - a.rot) * k * k;
      }
    }
  }
  return out;
};

// A speech bubble over a speaker's head while they talk (block-game style chat bubble).
// x, z: a lean toward the middle of the shot (in the speaker's own frame) so the bubble stays on screen when
// the speaker stands near the edge; tail: which side its pointer sits (-1 left, 0 middle, 1 right).
const Bubble: React.FC<{text: string; y: number; age: number; dur: number; x?: number; z?: number; tail?: number; think?: boolean}> = ({text, y, age, dur, x = 0, z = 0, tail = 0, think = false}) => {
  const tex = useMemo(() => {
    const c = document.createElement('canvas');
    const ctx = c.getContext('2d')!;
    const font = think ? 'italic bold 46px Inter, Arial, sans-serif' : 'bold 46px Inter, Arial, sans-serif';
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
    const tx0 = c.width / 2 + tail * (c.width / 2 - 70);
    if (think) {
      // a thought, heard out loud: a lilac cloud with a trail of dots instead of a pointer
      ctx.fillStyle = 'rgba(226,214,255,0.96)';
      ctx.beginPath(); ctx.roundRect(4, 4, c.width - 8, boxH, boxH / 2); ctx.fill();
      ctx.beginPath(); ctx.arc(tx0, boxH + 12, 10, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(tx0 + tail * 14, boxH + 27, 6, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#3a2a6a';
    } else {
      ctx.fillStyle = 'rgba(255,255,255,0.96)';
      ctx.beginPath();
      ctx.roundRect(4, 4, c.width - 8, boxH, 34);
      ctx.moveTo(tx0 - 18, boxH + 2); ctx.lineTo(tx0 + tail * 12, boxH + 30); ctx.lineTo(tx0 + 18, boxH + 2);
      ctx.fill();
      ctx.fillStyle = '#1b1b1f';
    }
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    lines.forEach((l, i) => ctx.fillText(l, c.width / 2, 4 + 15 + 28 + i * 56));
    const tx = new THREE.CanvasTexture(c);
    tx.colorSpace = THREE.SRGBColorSpace;
    return {tx, aspect: c.width / c.height};
  }, [text, tail, think]);
  if (age < 0 || age > dur + 0.5) return null;
  const pop = Math.min(1, age / 0.12);
  const h = 0.24 * (tex.aspect < 3 ? 2.2 : 1.6) * pop;
  return (
    <sprite position={[x, y + 0.35, z]} scale={[h * tex.aspect, h, 1]} renderOrder={10}>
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

// Days left, floating over a head: white digits on a dark tag, red and pulsing at zero.
const CountTag: React.FC<{value: number; y: number; t: number}> = ({value, y, t}) => {
  const label = value.toLocaleString('en-GB');
  const zero = value === 0;
  const tex = useMemo(() => {
    const c = document.createElement('canvas');
    const ctx = c.getContext('2d')!;
    const font = 'bold 64px Inter, Arial, sans-serif';
    ctx.font = font;
    c.width = Math.ceil(ctx.measureText(label).width + 56); c.height = 92;
    ctx.font = font;
    ctx.fillStyle = zero ? 'rgba(200,16,30,0.92)' : 'rgba(10,12,20,0.72)';
    ctx.beginPath(); ctx.roundRect(2, 2, c.width - 4, c.height - 4, 22); ctx.fill();
    ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(label, c.width / 2, c.height / 2 + 3);
    const tx = new THREE.CanvasTexture(c);
    tx.colorSpace = THREE.SRGBColorSpace;
    return {tx, aspect: c.width / c.height};
  }, [label, zero]);
  const h = (zero ? 0.3 : 0.22) * (zero ? 1 + 0.08 * Math.sin(t * 9) : 1);
  return (
    <sprite position={[0, y, 0]} scale={[h * tex.aspect, h, 1]} renderOrder={9}>
      <spriteMaterial map={tex.tx} transparent depthTest={false} />
    </sprite>
  );
};

const daysFor = (seed: number) => 400 + (Math.abs(Math.floor(seed * 7919)) % 23000);
const countNow = (v: number | string | undefined, seed: number, p: number): number | null => {
  if (v === undefined) return null;
  if (typeof v === 'number') return v;
  const base = daysFor(seed);
  if (v === 'zero') return 0;
  if (v === 'random') return base;
  const k = Math.min(1, Math.max(0, (p - 0.15) / 0.6));
  if (v === 'drop') return Math.round(base * (1 - k) ** 2);
  if (v === 'rise') return p < 0.3 ? 0 : Math.round(base * Math.min(1, (p - 0.3) / 0.25)) + (p < 0.55 ? Math.floor((p * 977) % 9) : 0);
  return null;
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

export const BeatScene: React.FC<{shot: Shot; track: Track; t: number; local: number; p: number; frame: number; seed: number; events: BeatEvents; castSeed: number; models?: Record<string, number>; gear?: Record<string, Gear>; lieFx?: LieEffect}> = ({shot, track, t, local, p, frame, seed, events, castSeed, models = {}, gear = {}, lieFx = 'ping'}) => {
  const time = shot.time ?? 'golden';
  const env = shot.env ?? 'coast';
  const set = setFor(env);
  const interior = isInterior(set?.name);
  const heroAction = (shot.hero?.action ?? 'idle') as Action;
  const speakers = [...new Set(events.talk.map((e) => e.who))];
  const onScreen = [...new Set([...speakers, ...(shot.cast ?? [])])];
  // Each named character keeps one look for the whole video (seeded by name), so the family at dinner stays the same family.
  const lookSeed = (id: string) => castSeed + [...id].reduce((a, ch) => a * 31 + ch.charCodeAt(0), 7) % 9973;
  const ageScale = (id: string) => AGE_SCALE[shot.ages?.[id] ?? 'adult'] ?? 1;

  // Who is on screen and where.
  const people: Person[] = [];
  if (set?.name === 'office') {
    const iv = fromBlender(seats.office.interviewer), cd = fromBlender(seats.office.candidate);
    people.push({id: 'interviewer', x: iv.x, y: 0, z: iv.z, rot: iv.rot, action: 'sit', seed: lookSeed('interviewer'), scale: 1});
    const cand = speakers.find((w) => w !== 'interviewer') ?? (shot.hero ? 'hero' : 'candidate');
    people.push({id: cand, x: cd.x, y: 0, z: cd.z, rot: cd.rot, action: 'sit', seed: lookSeed(cand), scale: 1});
  } else if (set?.name === 'dining') {
    // the same family in the same seats in every dinner shot; speakers not in the list take the free seats.
    // Sam faces the camera (back right), Mum sits at the end beside him, so a lie and her face share a shot.
    // A shot can seat people itself (years later, Sam sits where Mum sat and his daughter where he did).
    const order: (string | null)[] = shot.seats ? [...shot.seats] : ['dad', 'hero', 'cousin', 'mum', 'aunt', 'kid'];
    if (!shot.seats) for (const w of speakers) if (!order.includes(w)) order[order.findIndex((n) => !!n && !speakers.includes(n) && n !== 'hero')] = w;
    // sitcom staging: nobody sits with their back to the camera (the two near seats stay empty)
    seats.dining.slice(0, 4).forEach((s, i) => {
      const pos = fromBlender(s);
      const id = order[i];
      if (!id) return;
      const scale = ageScale(id);
      // the two end seats turn a little toward the camera (a sitcom cheat), so their faces read
      const rot = pos.rot + (i === 2 ? -0.6 : i === 3 ? 0.6 : 0);
      const act = (id === 'hero' ? shot.hero?.action : shot.acts?.[id]) ?? 'sit';
      people.push({id, x: pos.x, y: seatLift(scale), z: pos.z, rot, action: (act.startsWith('sit') ? act : 'sit') as Action, seed: lookSeed(id), scale});
    });
    // someone standing over the table (the agent) looms behind it, between the two back chairs, so nobody seated
    // hides them from the camera
    (shot.standing ?? []).forEach((id, i) => {
      const a = fromBlender(seats.dining[0]), b = fromBlender(seats.dining[1]);
      people.push({id, x: (a.x + b.x) / 2 + i * 0.7, y: 0, z: a.z - 0.75, rot: 0, action: (shot.acts?.[id] ?? 'idle') as Action, seed: lookSeed(id), scale: 1});
    });
  } else if (set?.name === 'stage') {
    // the debate venue: Sam in the front row (seated unless he's on his feet), candidates at the podiums
    if (shot.hero) {
      const seated = heroAction === 'idle' || heroAction === 'sit';
      people.push({id: 'hero', x: HERO_SEAT.x, y: 0, z: HERO_SEAT.z - (seated ? SEAT_FWD : STAND_FWD), rot: Math.PI, action: seated ? 'sit' : heroAction, seed: lookSeed('hero'), scale: 1.04 * ageScale('hero')});
    }
    onScreen.filter((w) => w !== 'hero').forEach((w, i) => {
      const spot = stageSpot(w, i);
      people.push({id: w, x: spot.x, y: STAGE_TOP, z: spot.z, rot: 0, action: (shot.acts?.[w] ?? 'idle') as Action, seed: lookSeed(w), scale: 1});
    });
  } else {
    const heroPos: [number, number, number] = [0, 0, 0];
    if (shot.hero) people.push({id: 'hero', x: heroPos[0], y: heroPos[1], z: heroPos[2], rot: 0, action: heroAction, seed: lookSeed('hero'), scale: 1.04 * ageScale('hero')});
    const others = onScreen.filter((w) => w !== 'hero');
    others.forEach((w, i) => {
      const side = i % 2 === 0 ? 1 : -1;
      // a single partner stands close and the two face each other, both cheated toward the camera
      const x = others.length === 1 ? 1.05 : side * (1.25 + Math.floor(i / 2) * 1.1);
      people.push({id: w, x, y: 0, z: 0.3, rot: -side * (others.length === 1 ? 0.95 : 1.1), action: (shot.acts?.[w] ?? 'idle') as Action, seed: lookSeed(w), scale: ageScale(w)});
    });
    if (shot.hero && others.length) people[0].rot = others.length === 1 ? 0.75 : 0.55; // the hero turns towards whoever they're talking to
  }
  // extras never wear a lead's model, so nobody in a crowd is mistaken for Sam or a candidate
  const leads = new Set(['hero', 'leader', 'rival'].map((k) => models[k]).filter(Boolean));
  const pool = EXTRA_MODELS.filter((m) => !leads.has(m));
  const extraModel = (s: number) => pool[Math.abs(Math.floor(s)) % pool.length];
  const crowdN = shot.crowd ? Math.min(shot.crowd.count, track === 'C' ? 45 : 60) : 0;
  const house = set?.name === 'stage' ? venueCrowd(crowdN, shot.crowd?.behaviour ?? 'idle', seed, !!shot.hero) : null;
  const crowd: (Placed & {seated?: boolean})[] = house ? house.people
    : !interior && shot.crowd ? crowdLayout(set?.name, env, crowdN, shot.crowd.behaviour ?? 'idle', seed, p, t, !!shot.hero) : [];

  // a ping with no named speaker ("crowd") pops over someone in the crowd near the middle of the shot, a
  // different person each time; "crowdN" names the person
  const nearMiddle = crowd.map((c, i) => ({i, d: Math.hypot(c.x, c.z * 1.4)})).sort((a, b) => a.d - b.d).map((o) => o.i).slice(0, 14);
  const crowdPings = new Map<string, number[]>();
  let nth = 0;
  for (const e of events.pings) {
    if (!e.who.startsWith('crowd') || !crowd.length) continue;
    const i = e.who === 'crowd' ? nearMiddle[(nth++ * 5 + 2) % nearMiddle.length] : Number(e.who.slice(5)) % crowd.length;
    crowdPings.set(`crowd${i}`, [...(crowdPings.get(`crowd${i}`) ?? []), e.at]);
  }
  const pingAge = (who: string) => {
    if (who.startsWith('crowd')) {
      const ages = (crowdPings.get(who) ?? []).map((at) => local - at).filter((a) => a >= 0);
      return ages.length ? Math.min(...ages) : -1;
    }
    const mine = events.pings.filter((e) => e.who === who).map((e) => local - e.at).filter((a) => a >= 0);
    return mine.length ? Math.min(...mine) : -1;
  };
  const anyPing = events.pings.some((e) => local >= e.at);
  // lie_effect 'nose': each lie adds 0.45 m of nose, shooting out over 0.4 s with a little overshoot
  const noseFor = (who: string) => {
    if (lieFx !== 'nose') return 0;
    const already = shot.noses?.[who] ?? 0;
    const ats = who.startsWith('crowd') ? crowdPings.get(who) ?? [] : events.pings.filter((e) => e.who === who).map((e) => e.at);
    return ats.reduce((len, at) => {
      const a = local - at;
      if (a < 0) return len;
      const k = Math.min(1, a / 0.4);
      return len + 0.45 * (1 - (1 - k) ** 3) * (1 + 0.12 * Math.sin(Math.min(a, 0.9) * 14) * Math.exp(-a * 5));
    }, already);
  };
  const talkNow = (who: string) => events.talk.find((e) => local >= e.start && local <= e.end && e.who === who);
  const expressionFor = (who: string, i: number): Expression => {
    const age = pingAge(who);
    if (age >= 0 && age < 2.5) return 'shock';
    const set_ = shot.faces?.[who.startsWith('crowd') ? 'crowd' : who];
    if (set_ && !(talkNow(who) && set_ === 'neutral')) return set_ as Expression;
    if (talkNow(who)) return 'smile';
    if (anyPing) return i % 3 === 0 ? 'worried' : 'neutral';
    return i % 4 === 0 ? 'neutral' : 'smile';
  };
  // What the camera frames: the whole table indoors, otherwise the hero (or whoever speaks first).
  const lead = (shot.focus ? people.find((m) => m.id === shot.focus) : undefined) ?? people.find((m) => m.id === 'hero') ?? people.find((m) => speakers.includes(m.id)) ?? people[0];
  // at dinner, close shots frame the lead with whoever they're talking to (Mum if nobody speaks); wide shots
  // take in the whole table
  // at dinner a line said alone is framed alone; nobody speaking frames the lead with Mum
  const soloLine = !!lead && speakers.length === 1 && speakers[0] === lead.id;
  const partner = people.find((m) => m.id !== lead?.id && speakers.includes(m.id))
    ?? (set?.name === 'dining' ? (soloLine ? undefined : people.find((m) => m.id === 'mum' && m.id !== lead?.id))
      : people.find((m) => m.id !== lead?.id && shot.cast?.includes(m.id)));
  const headAt = (m: Person) => m.y + (m.action.startsWith('sit') ? 1.45 : 1.8) * m.scale;
  const tight = ['close', 'push_in', 'low'].includes(shot.camera ?? 'push_in');
  const target: [number, number, number] =
    set?.name === 'dining' ? (tight && lead
      ? (partner ? [(lead.x + partner.x) / 2, [lead, partner].some((m) => !m.action.startsWith('sit')) ? 1.3 : 1.1, (lead.z + partner.z) / 2] : [lead.x, 1.1, lead.z])
      : [0, 1.1, -0.75])
    : set?.name === 'office' ? [(people[0].x + people[1].x) / 2, 1.15, (people[0].z + people[1].z) / 2]
    : set?.name !== 'stage' && tight && lead && partner ? [(lead.x + partner.x) / 2, headAt(lead) * 0.5 + headAt(partner) * 0.5 - 0.15, (lead.z + partner.z) / 2]
    : lead ? [lead.x, headAt(lead), lead.z] : [0, 1.8, 0];
  // in the venue the camera turns round to face whoever it frames in the audience
  const reverse = set?.name === 'stage' && !!lead && lead.y < STAGE_TOP * 0.5 && Math.cos(lead.rot) < 0;
  const fx = shot.fx ?? [];
  const party = set?.name === 'stage' && (shot.crowd?.behaviour === 'cheer' || fx.includes('confetti'));
  const sunLift = (shot.fx ?? []).includes('sun_rise') ? p * 6 : 0;
  return (
    <>
      {set?.name === 'stage' ? <VenueLights /> : <><Sky time={time} /><Lights time={time} track={track} sunLift={sunLift} interior={interior} /></>}
      {set?.name === 'stage' && <StageBeams t={t} party={party} />}
      {set?.name === 'stage' && fx.includes('confetti') && <Confetti t={t} />}
      {house && <CrowdFill seats={house.rest} standing={house.standing} t={t} seed={seed} />}
      {house && <HallBack standing={house.standing} t={t} seed={seed} />}
      {set ? <SetModel name={set.name} offset={set.offset} /> : <Environment env={env} time={time} track={track} t={t} />}
      {set?.name === 'office' && <OfficeView />}
      {set?.name === 'dining' && shot.props?.includes('xmas') && <XmasDressing t={t} />}
      {crowd.map((c, i) => {
        const id = `crowd${i}`;
        return (
          <group key={id} position={[c.x, 0, c.z]} rotation={[0, c.rot, 0]}>
            <Avatar track={track} seed={c.seed} action={c.action} t={t} scale={c.scale} expression={expressionFor(id, i)} sitDrop={c.seated ? 0.16 : undefined} model={extraModel(c.seed)} nose={noseFor(id)} />
            {crowdPings.has(id) && lieFx === 'ping' && <Ping age={pingAge(id)} y={(c.seated ? 1.5 : 1.85) * c.scale + 0.5} />}
            {countNow(shot.counts?.crowd, c.seed, p) !== null && <CountTag value={countNow(shot.counts?.crowd, c.seed, p)!} y={(c.seated ? 1.5 : 1.85) * c.scale + 0.45} t={t} />}
          </group>
        );
      })}
      {people.map((m0, i) => {
        const caught = pingAge(m0.id);
        const m = caught >= 0 && caught < 1.8 ? {...m0, action: (m0.action.startsWith('sit') ? 'sit_cover' : 'cover_mouth') as Action} : m0;
        const talk = talkNow(m.id);
        const ev = events.talk.find((e) => e.who === m.id && local >= e.start - 0.05 && local <= e.end + 0.5);
        const headY = (m.action.startsWith('sit') ? 1.8 - 0.33 : 1.85) * m.scale;
        // the bubble leans up to 0.5 m toward the shot's centre, turned into the speaker's own frame
        const wx = target[0] - m.x, wz = target[2] - m.z, wd = Math.hypot(wx, wz);
        const lean = wd > 0 ? Math.min(0.5, wd * 0.6) / wd : 0;
        const bx = wx * lean, bz = wz * lean;
        const sx = reverse ? -bx : bx; // screen right is world +x unless the camera looks back along +z
        const tail = Math.abs(sx) < 0.15 ? 0 : sx > 0 ? -1 : 1;
        return (
          <group key={m.id} position={[m.x, m.y, m.z]} rotation={[0, m.rot, 0]}>
            <Avatar track={track} seed={m.seed} action={m.action} t={t} talking={talk && !talk.think ? 1 : 0} expression={expressionFor(m.id, i + 1)} scale={m.scale} sitDrop={0.16} model={models[m.id] ?? extraModel(m.seed)} gear={gear[m.id]} nose={noseFor(m.id)} />
            {lieFx === 'ping' && <Ping age={pingAge(m.id)} y={headY + 0.5} />}
            {countNow(shot.counts?.[m.id], m.seed, p) !== null && <CountTag value={countNow(shot.counts?.[m.id], m.seed, p)!} y={headY + 0.45} t={t} />}
            {ev && <Bubble text={ev.text} y={headY} age={local - ev.start} dur={ev.end - ev.start} tail={tail} think={!!ev.think}
              x={Math.cos(m.rot) * bx - Math.sin(m.rot) * bz} z={Math.sin(m.rot) * bx + Math.cos(m.rot) * bz} />}
            {m.id === 'hero' && (shot.fx ?? []).includes('memory_glow') && <MemoryGlow t={t} />}
          </group>
        );
      })}
      <CameraRig move={shot.camera ?? 'push_in'} p={p} frame={frame} target={target} interior={interior} roomHalf={set?.name === 'dining' ? 1.7 : 3.2} near={set?.name === 'office' ? 4.4 : 3.2}
        reverse={reverse} bounds={set?.name === 'stage' ? {yMax: 8.6, zMin: -12, zMax: 24} : undefined} profile={set?.name === 'stage' ? 'venue' : undefined} />
    </>
  );
};
