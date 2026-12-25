// Christmas dressing for the dining room (shot props: ['xmas']): a tree behind the back-right seat with baubles,
// twinkling lights and a star, presents under it, and fairy lights swagged along the back wall. Built here in
// three.js rather than in Blender so the lights can twinkle; faceted like the rest of the set. It stands in front
// of blender/dining.py's sideboard (x 0.34-1.32, z -3.75..-3.3) and clear of the back chairs (z > -1.84).
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {rng} from './style';

const TREE: [number, number, number] = [0.95, 0, -2.72]; // right behind the seat facing the camera (Sam's, as a boy)
// tiers of the tree: [base height, height, base radius]
const TIERS: [number, number, number][] = [[0.3, 0.78, 0.6], [0.7, 0.66, 0.49], [1.06, 0.56, 0.38], [1.38, 0.46, 0.27], [1.64, 0.4, 0.16]];
const TOP = 2.04;
const GREENS = ['#1d5a31', '#22663a', '#1a5230', '#246b3d', '#1f5f35'];
const BAUBLES = ['#c8102e', '#e0b23a', '#d8dde3', '#2a5db0', '#b0122a', '#e8c25a'];
const BULBS = ['#fff1c4', '#ffd36b', '#ff6b6b', '#7fd0ff', '#9dff8a', '#fff1c4'];

// radius of the foliage at height y (the widest tier that covers it)
const radiusAt = (y: number) => {
  let r = 0;
  for (const [y0, h, r0] of TIERS) if (y >= y0 && y <= y0 + h) r = Math.max(r, r0 * (1 - (y - y0) / h));
  return r;
};

const star = (() => {
  const s = new THREE.Shape();
  for (let i = 0; i < 10; i++) {
    const a = Math.PI / 2 + (i * Math.PI) / 5;
    const r = i % 2 === 0 ? 0.13 : 0.055;
    if (i === 0) s.moveTo(Math.cos(a) * r, Math.sin(a) * r);
    else s.lineTo(Math.cos(a) * r, Math.sin(a) * r);
  }
  s.closePath();
  return new THREE.ExtrudeGeometry(s, {depth: 0.03, bevelEnabled: true, bevelThickness: 0.008, bevelSize: 0.008, bevelSegments: 1});
})();

const Present: React.FC<{pos: [number, number, number]; size: [number, number, number]; rot: number; color: string; ribbon: string}> = ({pos, size, rot, color, ribbon}) => {
  const [w, h, d] = size;
  return (
    <group position={pos} rotation={[0, rot, 0]}>
      <mesh position={[0, h / 2, 0]} castShadow receiveShadow><boxGeometry args={size} /><meshStandardMaterial color={color} roughness={0.55} /></mesh>
      <mesh position={[0, h / 2, 0]}><boxGeometry args={[w * 0.16, h + 0.006, d + 0.006]} /><meshStandardMaterial color={ribbon} roughness={0.35} metalness={0.3} /></mesh>
      <mesh position={[0, h / 2, 0]}><boxGeometry args={[w + 0.006, h + 0.006, d * 0.16]} /><meshStandardMaterial color={ribbon} roughness={0.35} metalness={0.3} /></mesh>
      {[-1, 1].map((k) => (
        <mesh key={k} position={[k * w * 0.09, h + 0.03, 0]} rotation={[0, 0, k * 0.6]}><torusGeometry args={[0.035, 0.012, 6, 12]} /><meshStandardMaterial color={ribbon} roughness={0.35} metalness={0.3} /></mesh>
      ))}
    </group>
  );
};

export const XmasDressing: React.FC<{t: number}> = ({t}) => {
  const {baubles, bulbs, wall} = useMemo(() => {
    const r = rng(1225);
    const baubles: {p: [number, number, number]; s: number; c: string}[] = [];
    for (let i = 0; i < 34; i++) {
      const y = 0.42 + r() * 1.42;
      const a = r() * Math.PI * 2;
      const rad = radiusAt(y) * (0.92 + r() * 0.06) + 0.02;
      baubles.push({p: [Math.sin(a) * rad, y, Math.cos(a) * rad], s: 0.038 + r() * 0.026, c: BAUBLES[i % BAUBLES.length]});
    }
    // a string of lights spiralling up the tree
    const bulbs: {p: [number, number, number]; c: string; k: number}[] = [];
    const N = 120;
    for (let k = 0; k < N; k++) {
      const u = k / N;
      const y = 0.38 + u * 1.58;
      const a = u * Math.PI * 2 * 5.5;
      const rad = radiusAt(y) + 0.025;
      bulbs.push({p: [Math.sin(a) * rad, y, Math.cos(a) * rad], c: BULBS[k % BULBS.length], k});
    }
    // fairy lights swagged along the back wall under the ceiling, three dips between x -2.1 and 2.1
    const wall: [number, number, number][] = [];
    for (let i = 0; i <= 60; i++) {
      const x = -2.1 + (4.2 * i) / 60;
      const sw = ((x + 2.1) / 1.4) % 1;
      wall.push([x, 2.72 - Math.sin(sw * Math.PI) * 0.22, -3.74]);
    }
    return {baubles, bulbs, wall};
  }, []);
  const twinkle = (k: number) => 0.55 + 0.45 * Math.max(0, Math.sin(t * 2.2 + k * 1.7)) ** 2;
  return (
    <group>
      <group position={TREE}>
        {/* stand and trunk */}
        <mesh position={[0, 0.12, 0]} castShadow receiveShadow><cylinderGeometry args={[0.2, 0.17, 0.24, 10]} /><meshStandardMaterial color="#9c1d24" roughness={0.6} /></mesh>
        <mesh position={[0, 0.3, 0]} castShadow><cylinderGeometry args={[0.06, 0.07, 0.24, 8]} /><meshStandardMaterial color="#5a3a22" roughness={0.9} /></mesh>
        {/* foliage: faceted tiers, each a little twisted, with a darker core so the gaps read as depth */}
        {TIERS.map(([y0, h, r0], i) => (
          <group key={i}>
            <mesh position={[0, y0 + h / 2, 0]} rotation={[0, i * 0.7, 0]} castShadow receiveShadow>
              <coneGeometry args={[r0, h, 11, 1]} />
              <meshStandardMaterial color={GREENS[i]} roughness={0.85} flatShading />
            </mesh>
            <mesh position={[0, y0 + h * 0.42, 0]} rotation={[0, i * 0.7 + 0.29, 0]}>
              <coneGeometry args={[r0 * 0.9, h * 0.84, 7, 1]} />
              <meshStandardMaterial color="#123d22" roughness={0.9} flatShading />
            </mesh>
          </group>
        ))}
        {baubles.map((b, i) => (
          <mesh key={i} position={b.p} castShadow><sphereGeometry args={[b.s, 12, 10]} /><meshStandardMaterial color={b.c} roughness={0.22} metalness={0.65} /></mesh>
        ))}
        {bulbs.map((b) => (
          <mesh key={b.k} position={b.p}><sphereGeometry args={[0.017, 8, 6]} /><meshBasicMaterial color={new THREE.Color(b.c).multiplyScalar(0.6 + twinkle(b.k) * 1.1)} toneMapped={false} /></mesh>
        ))}
        <mesh geometry={star} position={[0, TOP + 0.02, 0.0]} rotation={[0, 0, 0]}>
          <meshStandardMaterial color="#ffd54a" emissive="#ffb300" emissiveIntensity={1.6} roughness={0.3} metalness={0.5} toneMapped={false} />
        </mesh>
        <pointLight position={[0, 1.2, 0.5]} intensity={2.2 + 0.4 * twinkle(3)} distance={3.2} decay={1.6} color="#ffcf7a" />
        {/* presents round the foot of the tree, mostly on the room side */}
        <Present pos={[-0.42, 0, 0.42]} size={[0.38, 0.26, 0.3]} rot={0.3} color="#b3152b" ribbon="#f2d16b" />
        <Present pos={[0.05, 0, 0.62]} size={[0.3, 0.2, 0.3]} rot={-0.4} color="#1f6b45" ribbon="#e8e8e8" />
        <Present pos={[0.36, 0, 0.36]} size={[0.24, 0.34, 0.24]} rot={0.15} color="#2a5db0" ribbon="#f2d16b" />
        <Present pos={[-0.55, 0, 0.0]} size={[0.26, 0.18, 0.4]} rot={-0.2} color="#e0b23a" ribbon="#b3152b" />
        <Present pos={[-0.15, 0.26, 0.47]} size={[0.18, 0.14, 0.18]} rot={0.6} color="#f4f0e6" ribbon="#c8102e" />
      </group>
      {wall.map((p, i) => (
        <mesh key={i} position={p}><sphereGeometry args={[0.016, 8, 6]} /><meshBasicMaterial color={new THREE.Color(BULBS[i % 3 === 0 ? 1 : 0]).multiplyScalar(0.7 + twinkle(i + 40) * 0.9)} toneMapped={false} /></mesh>
      ))}
      <mesh position={[0, 0, 0]}>
        <tubeGeometry args={[new THREE.CatmullRomCurve3(wall.map((p) => new THREE.Vector3(p[0], p[1] + 0.012, p[2] + 0.005))), 120, 0.004, 4, false]} />
        <meshStandardMaterial color="#2c3a2c" roughness={0.8} />
      </mesh>
    </group>
  );
};
