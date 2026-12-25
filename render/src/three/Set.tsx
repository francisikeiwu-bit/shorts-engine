// Detailed 3D sets modelled in Blender (blender/world.py), loaded as GLB.
import React, {useMemo} from 'react';
import {useLoader} from '@react-three/fiber';
import {staticFile} from 'remotion';
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import type {Env} from '../types';

// bump when a set GLB or ground texture changes (the browser caches them)
export const SET_VERSION = 9;

export type SetName = 'street' | 'coast' | 'town' | 'stage' | 'office' | 'dining';

export const setFor = (env: Env): {name: SetName; offset: [number, number, number]} | null => {
  switch (env) {
    // every outdoor scene plays on the detailed city street (blender/street.py), at different spots along it
    case 'coast': return {name: 'street', offset: [0, 0, 0]};
    case 'promenade': return {name: 'street', offset: [-14, 0, 0]};
    case 'town': return {name: 'street', offset: [12, 0, 0]};
    case 'classroom': return {name: 'street', offset: [-26, 0, 0]};
    case 'stage': return {name: 'stage', offset: [0, 0, 0]};
    case 'office': return {name: 'office', offset: [0, 0, 0]};
    case 'room':
    case 'dining': return {name: 'dining', offset: [0, 0, 0]};
    default: return null;
  }
};

export const isInterior = (name: SetName | undefined) => name === 'office' || name === 'dining';

const useSetScene = (name: SetName, dress?: (s: THREE.Object3D) => void) => {
  const gltf = useLoader(GLTFLoader, `${staticFile(`models/set-${name}.glb`)}?v=${SET_VERSION}`);
  return useMemo(() => {
    const s = gltf.scene.clone(true);
    s.traverse((o) => {
      const m = o as THREE.Mesh;
      if (m.isMesh) {
        m.castShadow = true;
        m.receiveShadow = true;
      }
    });
    dress?.(s);
    return s;
  }, [gltf, dress]);
};

// The dining room's camera-side wall was removed in Blender (blender/dining.py), so the side walls and the
// ceiling stop where it stood, and a camera that pulls back or turns toward a wall saw past their ends.
// A mirror image of the walls and ceiling, reflected about that line, carries the room on behind the camera.
const extendRoom = (s: THREE.Object3D) => {
  s.updateMatrixWorld(true);
  const shell: THREE.Mesh[] = [];
  s.traverse((o) => {
    const m = o as THREE.Mesh;
    if (m.isMesh && /^(walls|ceiling)/.test(m.name)) shell.push(m);
  });
  if (!shell.length) return;
  const front = Math.max(...shell.map((m) => new THREE.Box3().setFromObject(m).max.z));
  const mirror = new THREE.Group();
  mirror.position.z = 2 * front;
  mirror.scale.z = -1; // three.js flips the face winding for mirrored objects, so the copies still face inwards
  for (const m of shell) {
    const c = m.clone();
    m.matrixWorld.decompose(c.position, c.quaternion, c.scale);
    mirror.add(c);
  }
  s.add(mirror);
};

// The street's pavement and road are flat-coloured planes (blender/street.py ground()); paving slabs and
// tarmac painted by blender/ground_art.py tile across them, mapped from world position.
const GROUND: Record<string, {tex: 0 | 1; tile: number}> = {
  pavement: {tex: 0, tile: 3.6},
  pavement_far: {tex: 0, tile: 3.6},
  road: {tex: 1, tile: 6},
};

const StreetModel: React.FC<{offset: [number, number, number]}> = ({offset}) => {
  const maps = useLoader(THREE.TextureLoader, ['paving', 'asphalt'].map((f) => `${staticFile(`models/tex/${f}.jpg`)}?v=${SET_VERSION}`));
  const dress = useMemo(() => (s: THREE.Object3D) => {
    for (const t of maps) {
      t.wrapS = t.wrapT = THREE.RepeatWrapping;
      t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = 8;
    }
    s.traverse((o) => {
      const m = o as THREE.Mesh;
      const g = m.isMesh ? GROUND[m.name] : undefined;
      if (!g) return;
      const pos = m.geometry.attributes.position;
      const uv = new Float32Array(pos.count * 2);
      for (let i = 0; i < pos.count; i++) {
        uv[i * 2] = pos.getX(i) / g.tile;
        uv[i * 2 + 1] = pos.getZ(i) / g.tile;
      }
      m.geometry = m.geometry.clone();
      m.geometry.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
      m.material = new THREE.MeshStandardMaterial({map: maps[g.tex], roughness: 0.92});
    });
  }, [maps]);
  const scene = useSetScene('street', dress);
  return <primitive object={scene} position={offset} />;
};

const PlainSet: React.FC<{name: SetName; offset: [number, number, number]}> = ({name, offset}) => {
  const scene = useSetScene(name, name === 'dining' ? extendRoom : undefined);
  return <primitive object={scene} position={offset} />;
};

export const SetModel: React.FC<{name: SetName; offset: [number, number, number]}> = ({name, offset}) =>
  name === 'street' ? <StreetModel offset={offset} /> : <PlainSet name={name} offset={offset} />;
