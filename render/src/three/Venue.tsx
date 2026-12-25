// The election debate venue (blender/stage.py): podium spots, who sits where, the back rows of the audience
// as cheap instanced figures, stage lighting with haze and light beams, and rally confetti.
import {useLoader} from '@react-three/fiber';
import React, {useLayoutEffect, useMemo} from 'react';
import {staticFile} from 'remotion';
import * as THREE from 'three';
import type {Action} from './Avatar';
import {rng} from './style';
import venue from './venue.json';

export const STAGE_TOP = venue.stage_top;
export const SEAT_FWD = 0.12; // hips sit this far in front of the cushion centre, as at the dinner table
export const STAND_FWD = 0.4; // standing up, people step forward out of their seat
const AISLE_X = 0.215;

export type Seat = {x: number; z: number; row: number; y?: number};
// three.js positions (x, z = -y) of every seat, front row first; everyone faces the stage (-z)
export const SEATS: Seat[] = (() => {
  const key = (y: number) => Math.round(y * 10);
  const rows = [...new Set(venue.seats.map((s) => key(s[1])))].sort((a, b) => b - a);
  return venue.seats.map(([x, y]) => ({x, z: -y, row: rows.indexOf(key(y))}));
})();
// Sam's seat: front row, on the aisle, right in front of the leader's podium
export const HERO_SEAT: Seat = SEATS.filter((s) => s.row === 0 && s.x < AISLE_X).sort((a, b) => b.x - a.x)[0];

// Where a named character stands on stage: leader and rival at the podiums, anyone else further out.
export const stageSpot = (id: string, i: number): {x: number; z: number} => {
  const sp = venue.speakers as Record<string, number[]>;
  const s = sp[id];
  if (s) return {x: s[0], z: -s[1]};
  const side = i % 2 === 0 ? -1 : 1;
  return {x: side * (3.6 + Math.floor(i / 2) * 1.2), z: -sp.leader[1] - 0.6};
};

export type Extra = {x: number; z: number; rot: number; action: Action; seed: number; scale: number; seated: boolean};

const STANDING: Partial<Record<string, Action>> = {cheer: 'cheer', dance: 'dance', freeze: 'freeze'};

// Avatars fill the seats the camera sees most (front rows, from the aisle out); the rest of the house gets
// instanced figures. Standing crowds (cheering) step out in front of their seats.
export const venueCrowd = (count: number, behaviour: string, seed: number, heroHere: boolean) => {
  const r = rng(seed);
  const free = SEATS.filter((s) => !(heroHere && s === HERO_SEAT));
  const score = (s: Seat) => s.row * 1.0 + Math.abs(s.x - AISLE_X) * 0.32;
  const order = [...free].sort((a, b) => score(a) - score(b));
  const stand = STANDING[behaviour];
  const people: Extra[] = order.slice(0, count).map((s) => {
    const seated = !stand;
    return {
      x: s.x + (seated ? 0 : (r() - 0.5) * 0.1),
      z: s.z - (seated ? SEAT_FWD : STAND_FWD),
      rot: Math.PI + (r() - 0.5) * (seated ? 0.12 : 0.3),
      action: stand ?? 'sit',
      seed: Math.floor(r() * 100000),
      scale: 0.95 + r() * 0.1,
      seated,
    };
  });
  const rest = order.slice(count).filter(() => r() < 0.9);
  return {people, rest, standing: !!stand};
};

// The rest of the house: simple seated or standing figures, two instanced draw calls in all.
export const CrowdFill: React.FC<{seats: Seat[]; standing: boolean; t: number; seed: number}> = ({seats, standing, t, seed}) => {
  const {body, head} = useMemo(() => {
    const shirts = ['#3b4a6b', '#6b3b3b', '#2f5d50', '#5a4b7a', '#7a6a3b', '#2e2e38', '#8a8f98', '#a0522d', '#35607a', '#704060'];
    const skins = ['#f1c9a5', '#d9a77e', '#b07850', '#8a5a3c', '#5e3b26', '#f5d6bd'];
    const b = new THREE.InstancedMesh(new THREE.CapsuleGeometry(0.21, 0.42, 4, 10), new THREE.MeshStandardMaterial({roughness: 0.85}), Math.max(1, seats.length));
    const h = new THREE.InstancedMesh(new THREE.SphereGeometry(0.17, 12, 10), new THREE.MeshStandardMaterial({roughness: 0.7}), Math.max(1, seats.length));
    const r = rng(seed + 77);
    const c = new THREE.Color();
    seats.forEach((_, i) => {
      b.setColorAt(i, c.set(shirts[Math.floor(r() * shirts.length)]));
      h.setColorAt(i, c.set(skins[Math.floor(r() * skins.length)]));
    });
    b.count = h.count = seats.length;
    return {body: b, head: h};
  }, [seats, seed]);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    const r = rng(seed + 5);
    seats.forEach((s, i) => {
      const ph = r() * 6.28;
      const bob = standing ? Math.max(0, Math.sin(t * 7 + ph)) * 0.12 : 0;
      const by = (standing ? 1.05 + bob : 0.72) + (s.y ?? 0);
      const z = s.z - (standing ? STAND_FWD : 0.05);
      body.setMatrixAt(i, m.makeTranslation(s.x, by, z));
      head.setMatrixAt(i, m.makeTranslation(s.x, by + 0.6, z));
    });
    body.instanceMatrix.needsUpdate = true;
    head.instanceMatrix.needsUpdate = true;
  }, [body, head, seats, standing, t, seed]);
  return (
    <>
      <primitive object={body} />
      <primitive object={head} />
    </>
  );
};

const Spot: React.FC<{pos: [number, number, number]; to: [number, number, number]; color: string; intensity: number; angle: number; shadow?: boolean}> = ({pos, to, color, intensity, angle, shadow = false}) => {
  const target = useMemo(() => new THREE.Object3D(), []);
  target.position.set(to[0], to[1], to[2]);
  return (
    <>
      <primitive object={target} />
      <spotLight position={pos} target={target} color={color} intensity={intensity} angle={angle} penumbra={0.6} decay={1.3} distance={45}
        castShadow={shadow} shadow-mapSize-width={1024} shadow-mapSize-height={1024} shadow-bias={-0.0005} />
    </>
  );
};

// Stage lighting: warm key spots on the podiums, a wash over the front rows, a cool back light and blue haze.
export const VenueLights: React.FC = () => {
  const [lx, lz] = [stageSpot('leader', 0).x, stageSpot('leader', 0).z];
  const [rx, rz] = [stageSpot('rival', 1).x, stageSpot('rival', 1).z];
  return (
    <>
      <color attach="background" args={['#05070d']} />
      <hemisphereLight args={['#9fb2ff', '#2a2232', 0.9]} />
      <ambientLight intensity={0.35} />
      <Spot pos={[lx - 1, 9.5, 5]} to={[lx, STAGE_TOP + 1.4, lz]} color="#fff0d8" intensity={260} angle={0.32} shadow />
      <Spot pos={[rx + 1, 9.5, 5]} to={[rx, STAGE_TOP + 1.4, rz]} color="#fff0d8" intensity={260} angle={0.32} shadow />
      <Spot pos={[0, 8, -3]} to={[HERO_SEAT.x, 0.8, HERO_SEAT.z + 2]} color="#ffe2c0" intensity={180} angle={0.75} />
      <directionalLight position={[0, 7, -16]} intensity={1.3} color="#6f8cff" />
      <fogExp2 attach="fog" args={['#0b1230', 0.016]} />
    </>
  );
};

const beamTexture = (() => {
  let tex: THREE.CanvasTexture | null = null;
  return () => {
    if (tex) return tex;
    const c = document.createElement('canvas');
    c.width = 4; c.height = 256;
    const g = c.getContext('2d')!;
    const grad = g.createLinearGradient(0, 0, 0, 256);
    grad.addColorStop(0, 'rgba(255,255,255,1)');
    grad.addColorStop(0.35, 'rgba(255,255,255,0.45)');
    grad.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = grad;
    g.fillRect(0, 0, 4, 256);
    tex = new THREE.CanvasTexture(c);
    return tex;
  };
})();

const Beam: React.FC<{from: THREE.Vector3; to: THREE.Vector3; color: string; radius: number; opacity: number}> = ({from, to, color, radius, opacity}) => {
  const dir = to.clone().sub(from);
  const len = dir.length();
  const mid = from.clone().add(to).multiplyScalar(0.5);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.clone().negate().normalize());
  return (
    <mesh position={mid} quaternion={q} renderOrder={5}>
      <cylinderGeometry args={[0.07, radius, len, 28, 1, true]} />
      <meshBasicMaterial color={color} map={beamTexture()} transparent opacity={opacity} blending={THREE.AdditiveBlending} depthWrite={false} side={THREE.DoubleSide} fog={false} />
    </mesh>
  );
};

// Light beams through the haze: still and white during the debate, sweeping colour at the rally.
export const StageBeams: React.FC<{t: number; party: boolean}> = ({t, party}) => {
  const L = stageSpot('leader', 0), R = stageSpot('rival', 1);
  const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
  if (!party) {
    return (
      <>
        <Beam from={V(L.x - 2.2, 7.3, -8.5)} to={V(L.x, STAGE_TOP, L.z + 0.2)} color="#dfe9ff" radius={0.9} opacity={0.16} />
        <Beam from={V(R.x + 2.2, 7.3, -8.5)} to={V(R.x, STAGE_TOP, R.z + 0.2)} color="#dfe9ff" radius={0.9} opacity={0.16} />
        <Beam from={V(-7, 7.3, -9)} to={V(-4.5, STAGE_TOP, -4)} color="#9fb8ff" radius={1.1} opacity={0.1} />
        <Beam from={V(7, 7.3, -9)} to={V(4.5, STAGE_TOP, -4)} color="#9fb8ff" radius={1.1} opacity={0.1} />
        <Beam from={V(L.x - 1, 9.5, 5)} to={V(L.x, STAGE_TOP, L.z)} color="#fff2dc" radius={0.7} opacity={0.07} />
        <Beam from={V(R.x + 1, 9.5, 5)} to={V(R.x, STAGE_TOP, R.z)} color="#fff2dc" radius={0.7} opacity={0.07} />
      </>
    );
  }
  const cols = ['#5ad7ff', '#ff5ad1', '#ffd36a', '#8a7dff', '#5ad7ff', '#ff5ad1', '#ffd36a', '#8a7dff'];
  return (
    <>
      {cols.map((c, i) => {
        const x0 = -9 + i * (18 / 7);
        const a = Math.sin(t * 0.9 + i * 1.3) * 0.5;
        const to = V(x0 * 0.6 + Math.sin(a) * 6, 0, 2 + Math.cos(a + i) * 5);
        return <Beam key={i} from={V(x0, 7.4, -8.5)} to={to} color={c} radius={1.0} opacity={0.14} />;
      })}
      <Beam from={V(L.x - 1, 9.5, 5)} to={V(L.x, STAGE_TOP, L.z)} color="#fff2dc" radius={0.7} opacity={0.08} />
    </>
  );
};

// Confetti over the rally: falling, spinning paper, positions from the clock (no state between frames).
export const Confetti: React.FC<{t: number; n?: number}> = ({t, n = 420}) => {
  const mesh = useMemo(() => {
    const m = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.07, 0.12), new THREE.MeshBasicMaterial({side: THREE.DoubleSide, fog: false}), n);
    const r = rng(4242);
    const cols = ['#ffd36a', '#ffffff', '#5ad7ff', '#ff5ad1', '#9dff8a'];
    const c = new THREE.Color();
    for (let i = 0; i < n; i++) m.setColorAt(i, c.set(cols[Math.floor(r() * cols.length)]));
    return m;
  }, [n]);
  useLayoutEffect(() => {
    const r = rng(99);
    const o = new THREE.Object3D();
    for (let i = 0; i < n; i++) {
      const x0 = (r() - 0.5) * 18, z0 = -5 + r() * 16, ph = r(), sp = 0.9 + r() * 0.6;
      const fall = (t * sp * 0.9 + ph * 9) % 9;
      o.position.set(x0 + Math.sin(t * 1.7 + ph * 9) * 0.4, 9 - fall, z0 + Math.cos(t * 1.3 + ph * 7) * 0.3);
      o.rotation.set(t * 3 * sp + ph * 6, t * 2.1 + ph * 3, t * 2.6 * sp);
      o.updateMatrix();
      mesh.setMatrixAt(i, o.matrix);
    }
    mesh.instanceMatrix.needsUpdate = true;
  }, [mesh, t, n]);
  return <primitive object={mesh} />;
};

// The back of the hall, seen behind the audience whenever the camera looks out from the stage: a painted
// back wall (blender/hall_art.py: control booth, banner, house lights, exits), side walls with light strips,
// a packed balcony, TV cameras and follow spots.
const HALL_Z = 25.5; // back wall
const HALL_X = 19; // side walls
const BALCONY = {x0: -14, x1: 14, z0: 21.6, z1: HALL_Z, deck: 4.2};
export const HALL_VERSION = 1; // bump when hall-back.jpg changes

const BALCONY_SEATS: Seat[] = (() => {
  const out: Seat[] = [];
  for (let r = 0; r < 3; r++) {
    for (let x = BALCONY.x0 + 0.5; x <= BALCONY.x1 - 0.5; x += 0.56) {
      if (Math.abs(x - AISLE_X) < 0.6) continue;
      out.push({x: x + (r % 2) * 0.28, z: BALCONY.z0 + 0.75 + r * 0.95, row: 20 + r, y: BALCONY.deck + r * 0.38});
    }
  }
  return out;
})();

const TvCamera: React.FC<{pos: [number, number, number]; yaw: number; height?: number}> = ({pos, yaw, height = 1.55}) => {
  const dark = <meshStandardMaterial color="#17181d" roughness={0.6} metalness={0.3} />;
  return (
    <group position={pos} rotation={[0, yaw, 0]}>
      {[0, 2.09, 4.19].map((a) => (
        <mesh key={a} position={[Math.sin(a) * 0.32, height / 2, Math.cos(a) * 0.32]} rotation={[Math.cos(a) * 0.36, 0, -Math.sin(a) * 0.36]}>
          <cylinderGeometry args={[0.025, 0.025, height + 0.1, 6]} />
          {dark}
        </mesh>
      ))}
      <mesh position={[0, height + 0.05, 0]}>
        <boxGeometry args={[0.16, 0.12, 0.16]} />
        {dark}
      </mesh>
      <mesh position={[0, height + 0.28, 0.05]}>
        <boxGeometry args={[0.32, 0.34, 0.62]} />
        <meshStandardMaterial color="#2a2c33" roughness={0.5} metalness={0.4} />
      </mesh>
      <mesh position={[0, height + 0.28, -0.4]} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.11, 0.13, 0.36, 16]} />
        {dark}
      </mesh>
      <mesh position={[0, height + 0.28, -0.585]} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.095, 0.095, 0.01, 16]} />
        <meshBasicMaterial color="#5a7bd8" />
      </mesh>
      <mesh position={[0.2, height + 0.42, 0.25]}>
        <boxGeometry args={[0.1, 0.14, 0.18]} />
        <meshBasicMaterial color="#9fc2ff" />
      </mesh>
      <mesh position={[0, height + 0.48, -0.15]}>
        <sphereGeometry args={[0.035, 10, 8]} />
        <meshBasicMaterial color="#ff2a2a" />
      </mesh>
    </group>
  );
};

// The moderators' desk on the floor between the stage and the front row: a long desk with a glowing
// front, two monitors facing the stage, two empty chairs (the moderators are off camera).
const ModeratorDesk: React.FC = () => {
  // off to the side: on the aisle line its chairs and monitors stood right in front of the reverse shots of Sam
  const x = AISLE_X + 3.9, z = 2.7, w = 3.4;
  return (
    <group position={[x, 0, z]}>
      <mesh position={[0, 0.76, 0]}>
        <boxGeometry args={[w, 0.06, 0.8]} />
        <meshStandardMaterial color="#1c2238" roughness={0.4} metalness={0.3} />
      </mesh>
      <mesh position={[0, 0.38, 0.38]}>
        <boxGeometry args={[w, 0.76, 0.04]} />
        <meshStandardMaterial color="#141a2e" roughness={0.6} />
      </mesh>
      {[0.6, 0.2].map((y, i) => (
        <mesh key={y} position={[0, y, 0.405]}>
          <boxGeometry args={[w - 0.1, i ? 0.03 : 0.05, 0.01]} />
          <meshBasicMaterial color={i ? '#ff4a5e' : '#9fc6ff'} />
        </mesh>
      ))}
      {[-0.8, 0.8].map((dx) => (
        <group key={dx} position={[dx, 0.79, -0.1]}>
          <mesh position={[0, 0.2, 0]} rotation={[-0.15, 0, 0]}>
            <boxGeometry args={[0.6, 0.38, 0.04]} />
            <meshStandardMaterial color="#0d0e12" roughness={0.5} />
          </mesh>
          <mesh position={[0, 0.2, -0.025]} rotation={[-0.15, 0, 0]}>
            <planeGeometry args={[0.54, 0.32]} />
            <meshBasicMaterial color="#6f9cff" side={THREE.BackSide} />
          </mesh>
          <mesh position={[0, 0.5, 0.75]}>
            <boxGeometry args={[0.5, 0.6, 0.08]} />
            <meshStandardMaterial color="#24283a" roughness={0.8} />
          </mesh>
          <mesh position={[0, 0.0, 0.75]}>
            <cylinderGeometry args={[0.04, 0.04, 0.4, 8]} />
            <meshStandardMaterial color="#111" />
          </mesh>
        </group>
      ))}
    </group>
  );
};

export const HallBack: React.FC<{standing: boolean; t: number; seed: number}> = ({standing, t, seed}) => {
  const tex = useLoader(THREE.TextureLoader, `${staticFile('models/tex/hall-back.jpg')}?v=${HALL_VERSION}`);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  const L = stageSpot('leader', 0), R = stageSpot('rival', 1);
  const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
  const strips = [-1, 1].flatMap((side) => [3, 8, 13, 18, 23].map((z) => ({side, z})));
  const bw = BALCONY.x1 - BALCONY.x0;
  return (
    <>
      <mesh position={[0, 7.5, HALL_Z]} rotation={[0, Math.PI, 0]}>
        <planeGeometry args={[40, 15]} />
        <meshBasicMaterial map={tex} color="#dfe3ff" />
      </mesh>
      {[-1, 1].map((side) => (
        <mesh key={side} position={[side * HALL_X, 7.5, HALL_Z / 2 + 1]} rotation={[0, -side * Math.PI / 2, 0]}>
          <planeGeometry args={[HALL_Z + 2, 15]} />
          <meshStandardMaterial color="#0f1529" roughness={0.9} />
        </mesh>
      ))}
      {strips.map(({side, z}) => (
        <mesh key={`${side}${z}`} position={[side * (HALL_X - 0.05), 6.8, z]} rotation={[0, -side * Math.PI / 2, 0]}>
          <planeGeometry args={[0.08, 12.6]} />
          <meshBasicMaterial color="#8fc4ff" />
        </mesh>
      ))}
      {/* balcony: deck, parapet with two light lines, and its own crowd */}
      <mesh position={[0, BALCONY.deck - 0.15, (BALCONY.z0 + BALCONY.z1) / 2]}>
        <boxGeometry args={[bw, 0.3, BALCONY.z1 - BALCONY.z0]} />
        <meshStandardMaterial color="#141a2c" roughness={0.85} />
      </mesh>
      <mesh position={[0, BALCONY.deck + 0.2, BALCONY.z0]}>
        <boxGeometry args={[bw, 1.6, 0.14]} />
        <meshStandardMaterial color="#1b2340" roughness={0.6} metalness={0.2} />
      </mesh>
      {[BALCONY.deck + 0.95, BALCONY.deck - 0.5].map((y) => (
        <mesh key={y} position={[0, y, BALCONY.z0 - 0.08]}>
          <boxGeometry args={[bw, 0.05, 0.02]} />
          <meshBasicMaterial color={y > BALCONY.deck ? '#cfe2ff' : '#ff4a5e'} />
        </mesh>
      ))}
      <CrowdFill seats={BALCONY_SEATS} standing={standing} t={t} seed={seed + 900} />
      {/* TV cameras: one on a riser at the back of the aisle, one beside the stage */}
      <mesh position={[AISLE_X, 0.3, 22.4]}>
        <boxGeometry args={[1.6, 0.6, 1.6]} />
        <meshStandardMaterial color="#20242e" roughness={0.8} />
      </mesh>
      <TvCamera pos={[AISLE_X, 0.6, 22.4]} yaw={0} />
      <TvCamera pos={[-3.6, 0, 4.4]} yaw={-0.35} height={1.35} />
      <TvCamera pos={[4.0, 0, 4.6]} yaw={0.4} height={1.35} />
      <ModeratorDesk />
      {/* floor monitors at the stage edge, one in front of each podium */}
      {[L, R].map((p, i) => (
        <mesh key={i} position={[p.x, 0.22, -0.2]} rotation={[-0.5, 0, 0]}>
          <boxGeometry args={[0.7, 0.32, 0.42]} />
          <meshStandardMaterial color="#121318" roughness={0.7} />
        </mesh>
      ))}
      {/* follow spots from the balcony onto the speakers */}
      {[[-6, L], [6, R]].map(([x, to]) => {
        const p = to as {x: number; z: number};
        return (
          <group key={x as number}>
            <mesh position={[x as number, BALCONY.deck + 1.25, BALCONY.z0 + 0.3]} rotation={[Math.PI / 2 - 0.2, 0, 0]}>
              <cylinderGeometry args={[0.16, 0.2, 0.7, 12]} />
              <meshStandardMaterial color="#22252c" roughness={0.5} metalness={0.5} />
            </mesh>
            <Beam from={V(x as number, BALCONY.deck + 1.25, BALCONY.z0 - 0.1)} to={V(p.x, STAGE_TOP + 1.2, p.z + 0.3)} color="#fff4e0" radius={0.75} opacity={0.05} />
          </group>
        );
      })}
    </>
  );
};
