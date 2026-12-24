// Detailed 3D sets modelled in Blender (blender/world.py), loaded as GLB.
import React, {useMemo} from 'react';
import {useLoader} from '@react-three/fiber';
import {staticFile} from 'remotion';
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import type {Env} from '../types';

// bump when a set GLB changes (the browser caches them)
export const SET_VERSION = 6;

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

export const SetModel: React.FC<{name: SetName; offset: [number, number, number]}> = ({name, offset}) => {
  const gltf = useLoader(GLTFLoader, `${staticFile(`models/set-${name}.glb`)}?v=${SET_VERSION}`);
  const scene = useMemo(() => {
    const s = gltf.scene.clone(true);
    s.traverse((o) => {
      const m = o as THREE.Mesh;
      if (m.isMesh) {
        m.castShadow = true;
        m.receiveShadow = true;
      }
    });
    return s;
  }, [gltf]);
  return <primitive object={scene} position={offset} />;
};
