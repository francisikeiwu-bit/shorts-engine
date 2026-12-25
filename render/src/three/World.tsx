import React, {useLayoutEffect, useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import type {CameraMove, Env, TimeOfDay, Track} from '../types';
import {Mat} from './Figure';
import {LIGHT, rng, TRACKS, type TrackStyle} from './style';

// ---------- sky + light ----------
export const Sky: React.FC<{time: TimeOfDay}> = ({time}) => {
  const L = LIGHT[time];
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        side: THREE.BackSide,
        depthWrite: false,
        uniforms: {top: {value: new THREE.Color(L.skyTop)}, bottom: {value: new THREE.Color(L.skyBottom)}},
        vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
        fragmentShader: 'uniform vec3 top; uniform vec3 bottom; varying vec3 vP; void main(){ float h = clamp(vP.y*1.6+0.08,0.0,1.0); gl_FragColor = vec4(mix(bottom, top, pow(h,0.8)),1.0); }',
      }),
    [L.skyTop, L.skyBottom],
  );
  return <mesh material={mat}><sphereGeometry args={[300, 32, 16]} /></mesh>;
};

export const Lights: React.FC<{time: TimeOfDay; track: Track; sunLift?: number; interior?: boolean}> = ({time, track, sunLift = 0, interior = false}) => {
  const L = LIGHT[time];
  const st = TRACKS[track];
  const [x, y, z] = L.sunPos;
  if (interior) {
    // indoors: warm room light from above and a soft fill from the window; no sun shadows through the ceiling
    return (
      <>
        <hemisphereLight args={['#fff4e0', '#8a6a4a', 1.5]} />
        <ambientLight intensity={0.55} />
        <pointLight position={[0, 2.7, 0.2]} intensity={14} distance={12} decay={1.6} color="#ffd8a0" castShadow shadow-mapSize-width={1024} shadow-mapSize-height={1024} shadow-bias={-0.002} />
        <directionalLight position={[2, 4, -6]} intensity={1.4} color={L.sun} />
        <directionalLight position={[-3, 3, 6]} intensity={0.9} color="#ffffff" />
      </>
    );
  }
  return (
    <>
      <hemisphereLight args={[L.skyTop, L.hemiGround, L.ambient * (st.physical ? 1.2 : 1)]} />
      <ambientLight intensity={L.ambient * 0.35} />
      <directionalLight
        position={[x, y + sunLift, z]}
        color={L.sun}
        intensity={L.sunIntensity}
        castShadow
        shadow-mapSize-width={st.shadowSize}
        shadow-mapSize-height={st.shadowSize}
        shadow-camera-left={-30}
        shadow-camera-right={30}
        shadow-camera-top={30}
        shadow-camera-bottom={-30}
        shadow-camera-far={120}
        shadow-bias={-0.0004}
        shadow-radius={st.physical ? 6 : 2}
      />
      <fogExp2 attach="fog" args={[L.skyBottom, st.fog]} />
    </>
  );
};

// ---------- props ----------
const Tree: React.FC<{st: TrackStyle; track: Track; pos: [number, number, number]; s?: number; palm?: boolean; seed: number}> = ({st, track, pos, s = 1, palm, seed}) => {
  const r = rng(seed);
  const leaf = palm ? ['#3fae49', '#2f9e44', '#58c15a'][Math.floor(r() * 3)] : ['#4caf50', '#7cc242', '#2e8b57', '#9acd32'][Math.floor(r() * 4)];
  const trunk = palm ? '#a47148' : '#7a5230';
  if (palm) {
    return (
      <group position={pos} scale={s}>
        {[0, 1, 2, 3].map((k) => <mesh key={k} position={[k * 0.12, 0.6 + k * 1.1, 0]} rotation={[0, 0, -0.08]} castShadow>{track === 'A' ? <boxGeometry args={[0.4, 1.15, 0.4]} /> : <cylinderGeometry args={[0.18, 0.24, 1.15, st.segments]} />}<Mat color={trunk} style={st} /></mesh>)}
        {[0, 1, 2, 3, 4, 5].map((k) => (
          <mesh key={k} position={[0.45, 4.6, 0]} rotation={[0, (k / 6) * Math.PI * 2, -0.5]} castShadow>
            {track === 'A' ? <boxGeometry args={[2.4, 0.12, 0.6]} /> : <coneGeometry args={[0.45, 2.6, st.flat ? 3 : 12]} />}
            <Mat color={leaf} style={st} />
          </mesh>
        ))}
      </group>
    );
  }
  return (
    <group position={pos} scale={s}>
      <mesh position={[0, 1, 0]} castShadow>{track === 'A' ? <boxGeometry args={[0.5, 2, 0.5]} /> : <cylinderGeometry args={[0.2, 0.3, 2, st.segments]} />}<Mat color={trunk} style={st} /></mesh>
      {track === 'A' && [[0, 2.6, 0, 2.2], [0.6, 3.4, 0.2, 1.4], [-0.5, 3.3, -0.3, 1.3]].map(([x, y, z, w], k) => <mesh key={k} position={[x, y, z]} castShadow><boxGeometry args={[w, w * 0.8, w]} /><Mat color={leaf} style={st} /></mesh>)}
      {track === 'B' && [0, 1, 2].map((k) => <mesh key={k} position={[0, 2.3 + k * 0.85, 0]} castShadow><coneGeometry args={[1.5 - k * 0.38, 1.6, 7]} /><Mat color={leaf} style={st} /></mesh>)}
      {track === 'C' && [[0, 2.8, 0, 1.25], [0.7, 2.6, 0.3, 0.9], [-0.7, 2.7, -0.2, 0.95], [0.2, 3.5, -0.3, 0.9], [-0.3, 3.3, 0.5, 0.8]].map(([x, y, z, rad], k) => <mesh key={k} position={[x, y, z]} castShadow><sphereGeometry args={[rad, 24, 16]} /><Mat color={leaf} style={st} rough={0.85} /></mesh>)}
    </group>
  );
};

const House: React.FC<{st: TrackStyle; track: Track; pos: [number, number, number]; rot?: number; seed: number}> = ({st, track, pos, rot = 0, seed}) => {
  const r = rng(seed);
  const wall = ['#fff4e0', '#ffd9a0', '#f7b2a1', '#bde0fe', '#cdeac0', '#ffe8a3'][Math.floor(r() * 6)];
  const roof = ['#d1495b', '#3d5a80', '#ee964b', '#6a994e'][Math.floor(r() * 4)];
  const w = 3 + r() * 1.5;
  const h = 2.6 + r() * 2.2;
  return (
    <group position={pos} rotation={[0, rot, 0]}>
      <mesh position={[0, h / 2, 0]} castShadow receiveShadow><boxGeometry args={[w, h, 3]} /><Mat color={wall} style={st} rough={0.8} /></mesh>
      {track === 'A' ? (
        <mesh position={[0, h + 0.25, 0]} castShadow><boxGeometry args={[w + 0.3, 0.5, 3.3]} /><Mat color={roof} style={st} /></mesh>
      ) : (
        <mesh position={[0, h + 0.7, 0]} rotation={[0, Math.PI / 4, 0]} castShadow><coneGeometry args={[w * 0.78, 1.4, 4]} /><Mat color={roof} style={st} /></mesh>
      )}
      {[-0.7, 0.7].map((x) => <mesh key={x} position={[x * (w / 3), h * 0.6, 1.51]}><boxGeometry args={[0.6, 0.7, 0.04]} /><meshStandardMaterial color="#9fd3ff" emissive="#ffd28a" emissiveIntensity={0.25} roughness={0.2} /></mesh>)}
      <mesh position={[0, 0.6, 1.51]}><boxGeometry args={[0.7, 1.2, 0.05]} /><Mat color="#7a4e2d" style={st} /></mesh>
    </group>
  );
};

const Lamp: React.FC<{st: TrackStyle; pos: [number, number, number]; on: boolean}> = ({st, pos, on}) => (
  <group position={pos}>
    <mesh position={[0, 1.6, 0]} castShadow><cylinderGeometry args={[0.06, 0.08, 3.2, st.segments]} /><Mat color="#2d3142" style={st} /></mesh>
    <mesh position={[0, 3.3, 0]}><sphereGeometry args={[0.22, st.segments, st.segments]} /><meshStandardMaterial color="#fff3c4" emissive="#ffd27a" emissiveIntensity={on ? 2 : 0.3} /></mesh>
  </group>
);

const Ground: React.FC<{color: string; st: TrackStyle; track: Track; size?: number; seed?: number}> = ({color, st, track, size = 140, seed = 3}) => {
  const geo = useMemo(() => {
    const seg = track === 'B' ? 40 : track === 'C' ? 120 : 1;
    const g = new THREE.PlaneGeometry(size, size, seg, seg);
    if (seg > 1) {
      const r = rng(seed);
      const pos = g.attributes.position;
      for (let i = 0; i < pos.count; i++) {
        const x = pos.getX(i);
        const y = pos.getY(i);
        const far = Math.max(0, -y - 20) / 30; // only the distance gets hills, the stage stays flat
        const n = Math.sin(x * 0.12 + seed) * Math.cos(y * 0.1) * 2.5 + (r() - 0.5) * (track === 'B' ? 0.5 : 0.08);
        pos.setZ(i, n * Math.min(1, far));
      }
      g.computeVertexNormals();
    }
    return g;
  }, [size, track, seed]);
  return <mesh geometry={geo} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><Mat color={color} style={st} rough={0.95} /></mesh>;
};

const Water: React.FC<{time: TimeOfDay; st: TrackStyle; z: number; t: number}> = ({time, st, z, t}) => (
  <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.15 + Math.sin(t) * 0.02, z - 60]}>
    <planeGeometry args={[400, 120]} />
    {st.physical ? <meshPhysicalMaterial color={LIGHT[time].water} roughness={0.12} metalness={0.1} clearcoat={1} /> : <meshStandardMaterial color={LIGHT[time].water} roughness={0.25} metalness={0.15} flatShading={st.flat} />}
  </mesh>
);

// ---------- environments ----------
export const Environment: React.FC<{env: Env; time: TimeOfDay; track: Track; t: number}> = ({env, time, track, t}) => {
  const st = TRACKS[track];
  const lampsOn = time === 'night' || time === 'dusk';
  if (env === 'room' || env === 'classroom') {
    const night = time === 'night';
    return (
      <group>
        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[14, 14]} /><Mat color="#b07d4f" style={st} rough={0.7} /></mesh>
        <mesh position={[0, 3.5, -4]} receiveShadow><boxGeometry args={[14, 7, 0.2]} /><Mat color={night ? '#5b5f97' : '#f2e3c6'} style={st} rough={0.9} /></mesh>
        <mesh position={[-6, 3.5, 1]} rotation={[0, Math.PI / 2, 0]} receiveShadow><boxGeometry args={[14, 7, 0.2]} /><Mat color={night ? '#4e5288' : '#ead7b5'} style={st} rough={0.9} /></mesh>
        <mesh position={[6, 3.5, 1]} rotation={[0, -Math.PI / 2, 0]} receiveShadow><boxGeometry args={[14, 7, 0.2]} /><Mat color={night ? '#4e5288' : '#ead7b5'} style={st} rough={0.9} /></mesh>
        <mesh position={[2.6, 3.4, -3.88]}><boxGeometry args={[2.6, 2.2, 0.05]} /><meshBasicMaterial color={LIGHT[time].skyBottom} /></mesh>
        <mesh position={[2.6, 3.4, -3.85]}><boxGeometry args={[0.1, 2.2, 0.05]} /><Mat color="#fff" style={st} /></mesh>
        {/* table + shelf + lamp */}
        <mesh position={[0, 0.75, -1.4]} castShadow receiveShadow><boxGeometry args={[3.2, 0.12, 1.6]} /><Mat color="#8b5a2b" style={st} /></mesh>
        {[[-1.4, -2], [1.4, -2], [-1.4, -0.8], [1.4, -0.8]].map(([x, z], k) => <mesh key={k} position={[x, 0.37, z]} castShadow><boxGeometry args={[0.1, 0.74, 0.1]} /><Mat color="#6b4423" style={st} /></mesh>)}
        <mesh position={[-3.8, 2.4, -3.7]} castShadow><boxGeometry args={[2.4, 0.1, 0.5]} /><Mat color="#6b4423" style={st} /></mesh>
        {[0, 1, 2, 3, 4].map((k) => <mesh key={k} position={[-4.7 + k * 0.42, 2.75, -3.7]} castShadow><boxGeometry args={[0.3, 0.6, 0.4]} /><Mat color={['#e63946', '#457b9d', '#f4a261', '#2a9d8f', '#e9c46a'][k]} style={st} /></mesh>)}
        <mesh position={[-4.2, 0.5, -2.8]} castShadow><cylinderGeometry args={[0.35, 0.28, 0.7, st.segments]} /><Mat color="#c96f4a" style={st} /></mesh>
        <mesh position={[-4.2, 1.3, -2.8]} castShadow>{track === 'B' ? <icosahedronGeometry args={[0.7, 0]} /> : track === 'A' ? <boxGeometry args={[1.1, 1.1, 1.1]} /> : <sphereGeometry args={[0.7, 24, 16]} />}<Mat color="#4caf50" style={st} rough={0.85} /></mesh>
        <pointLight position={[0, 3.2, -0.5]} intensity={night ? 18 : 6} color="#ffd59a" distance={14} castShadow={false} />
      </group>
    );
  }
  const sand = track === 'B' ? '#f1d9a7' : '#f4dca8';
  const grass = track === 'B' ? '#9fd38a' : track === 'C' ? '#7dbb5a' : '#6cc24a';
  const paving = track === 'A' ? '#d9d4cc' : '#d8cfc4';
  return (
    <group>
      {env === 'coast' && (
        <>
          <Ground color={grass} st={st} track={track} seed={2} />
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, -8]} receiveShadow><planeGeometry args={[140, 22]} /><Mat color={sand} style={st} rough={1} /></mesh>
          <Water time={time} st={st} z={-19} t={t} />
          {[-16, -11, 11, 16, 21].map((x, k) => <House key={k} st={st} track={track} pos={[x, 0, 4 - k * 2.5]} rot={x < 0 ? 0.5 : -0.5} seed={k + 10} />)}
          {[-13, -8, 8, 13, -20, 19].map((x, k) => <Tree key={k} st={st} track={track} pos={[x, 0, -12 + (k % 3) * 1.5]} palm seed={k + 40} s={1.1} />)}
          {[-24, 25].map((x, k) => <Tree key={'t' + k} st={st} track={track} pos={[x, 0, -2]} seed={k + 60} s={1.4} />)}
        </>
      )}
      {env === 'promenade' && (
        <>
          <Ground color={paving} st={st} track={track} seed={5} />
          <Water time={time} st={st} z={-10} t={t} />
          {[...Array(15)].map((_, k) => <mesh key={k} position={[-21 + k * 3, 0.55, -9.6]} castShadow><boxGeometry args={[0.12, 1.1, 0.12]} /><Mat color="#f7f7f7" style={st} /></mesh>)}
          <mesh position={[0, 1.1, -9.6]}><boxGeometry args={[44, 0.1, 0.12]} /><Mat color="#f7f7f7" style={st} /></mesh>
          {[-9, -3, 3, 9].map((x) => <Lamp key={x} st={st} pos={[x, 0, -8.6]} on={lampsOn} />)}
          {[-14, 14].map((x, k) => <Tree key={k} st={st} track={track} pos={[x, 0, -6]} palm seed={k + 80} />)}
          {[-6, 6].map((x) => <mesh key={x} position={[x, 0.4, -7.5]} castShadow><boxGeometry args={[2, 0.15, 0.6]} /><Mat color="#8b5a2b" style={st} /></mesh>)}
        </>
      )}
      {(env === 'town' || env === 'stage' || env === 'void') && (
        <>
          <Ground color={grass} st={st} track={track} seed={7} />
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, -2]} receiveShadow><circleGeometry args={[16, track === 'B' ? 10 : 48]} /><Mat color={paving} style={st} rough={0.9} /></mesh>
          {env !== 'void' && [-14, -8, -2, 4, 10, 16].map((x, k) => <House key={k} st={st} track={track} pos={[x, 0, -20 - (k % 2) * 2]} seed={k + 20} />)}
          {env !== 'void' && [-18, 18].map((x, k) => <House key={'s' + k} st={st} track={track} pos={[x, 0, -6]} rot={x < 0 ? Math.PI / 2 : -Math.PI / 2} seed={k + 30} />)}
          {env !== 'void' && [-11, 11, -16, 15].map((x, k) => <Tree key={k} st={st} track={track} pos={[x, 0, -13 + k]} seed={k + 90} />)}
          {env === 'stage' && (
            <group position={[0, 0, -1.2]}>
              <mesh position={[0, 0.25, 0]} receiveShadow castShadow><boxGeometry args={[8, 0.5, 4]} /><Mat color="#3d405b" style={st} /></mesh>
              <mesh position={[0, 1.05, 1.1]} castShadow><boxGeometry args={[1.2, 1.2, 0.7]} /><Mat color="#8d99ae" style={st} /></mesh>
              {[-3, 3].map((x) => <mesh key={x} position={[x, 3, -1.6]} castShadow><boxGeometry args={[1.6, 5, 0.1]} /><Mat color={x < 0 ? '#e63946' : '#457b9d'} style={st} /></mesh>)}
            </group>
          )}
        </>
      )}
    </group>
  );
};

// ---------- camera ----------
export const CameraRig: React.FC<{
  move: CameraMove; p: number; frame: number; target?: [number, number, number]; interior?: boolean; roomHalf?: number;
  near?: number; // indoors the camera stays between `near` and 5 m in front of its target
  reverse?: boolean; // look back along +z (at someone facing away from the usual camera side)
  bounds?: {yMax: number; zMin: number; zMax: number}; // stay inside an enclosed set
  profile?: 'venue'; // the debate hall: wide shots sit low in the audience, framing centre stage over their heads
}> = ({move, p, frame, target = [0, 1.7, 0], interior = false, roomHalf = 3.2, near = 3.2, reverse = false, bounds, profile}) => {
  const {camera} = useThree();
  useLayoutEffect(() => {
    const e = p * p * (3 - 2 * p); // ease in-out
    const [tx, ty, tz] = target;
    let pos: [number, number, number];
    let look: [number, number, number] = [tx, ty, tz];
    switch (move) {
      case 'wide':
        if (profile === 'venue') { pos = [tx * 0.3 + 1.6, 4.4 - e * 0.5, tz + 17 - e * 2]; look = [tx * 0.3, 2.3, tz - 3]; break; }
        pos = [tx + 2.4, 6 - e * 0.8, tz + 13 - e * 1.5]; look = [tx, 1.5, tz - 4]; break;
      case 'push_in': pos = [tx + 1.0, ty + 1.4 - e * 0.8, tz + 8 - e * 3.4]; look = [tx, ty - 0.2, tz]; break;
      case 'pull_out': pos = [tx + 0.5, ty + 1.5 + e * 8, tz + 9.5 + e * 12]; look = [tx, ty - 0.4 - e * 0.6, tz - 2 * e]; break;
      case 'orbit': { const a = -0.7 + e * 1.0; pos = [tx + Math.sin(a) * 6.5, ty + 1.2, tz + Math.cos(a) * 6.5]; look = [tx, ty - 0.25, tz]; break; }
      case 'low': pos = [tx + 0.6, 0.8, tz + 6 - e * 1.5]; look = [tx, ty + 0.6, tz]; break;
      case 'top_down': pos = [tx, 28 - e * 4, tz + 9 + e]; look = [tx, 0, tz - 2]; break;
      case 'close': pos = [tx + 0.35, ty + 0.5, tz + 3.6 - e * 0.6]; look = [tx, ty + 0.42, tz]; break;
      default: pos = [tx, ty + 2, tz + 11];
    }
    if (reverse) {
      pos = [pos[0], pos[1], 2 * tz - pos[2]];
      look = [look[0], look[1], 2 * tz - look[2]];
    }
    if (bounds) pos = [pos[0], Math.min(bounds.yMax, pos[1]), Math.max(bounds.zMin, Math.min(bounds.zMax, pos[2]))];
    if (interior) {
      // stay inside the room's open front and under the wall tops
      pos = [Math.max(-roomHalf, Math.min(roomHalf, pos[0])), Math.max(1.2, Math.min(2.3, pos[1])), Math.min(tz + 5.0, Math.max(tz + near, pos[2]))];
    }
    camera.position.set(pos[0], pos[1] + Math.sin(frame / 40) * 0.03, pos[2]);
    camera.lookAt(look[0], look[1], look[2]);
    camera.updateProjectionMatrix();
  }, [camera, move, p, frame, target, interior, roomHalf, near, reverse, bounds, profile]);
  return null;
};
