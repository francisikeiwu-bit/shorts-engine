// Rigged avatars modelled in Blender (blender/avatar.py) and animated here, bone by bone, in three.js.
import React, {useLayoutEffect, useMemo} from 'react';
import {useLoader} from '@react-three/fiber';
import {staticFile} from 'remotion';
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {clone as cloneSkinned} from 'three/examples/jsm/utils/SkeletonUtils.js';
import type {Track} from '../types';
import {rng} from './style';

export type Action =
  | 'idle' | 'walk' | 'talk' | 'point' | 'cover_mouth' | 'shrug' | 'look_camera' | 'sit' | 'read'
  | 'phone' | 'wave' | 'cheer' | 'dance' | 'freeze' | 'arms_crossed' | 'facepalm';
export type Expression = 'neutral' | 'smile' | 'worried' | 'shock';

const SKIN = ['#ffdbb5', '#f1c27d', '#e0ac69', '#c68642', '#a86b3c', '#8d5524', '#6b3e1f'];
const SHIRTS = ['#e63946', '#1d7bf2', '#ffb703', '#2a9d8f', '#8e44ad', '#ff7b00', '#f4f1de', '#264653', '#ef476f', '#06d6a0', '#3d405b', '#90be6d'];
const PANTS = ['#1d3557', '#2b2d42', '#3a5a40', '#6c584c', '#222222', '#495057', '#7f5539', '#1b4965'];
const HAIR = ['#1b1b1b', '#3b2416', '#5a3a22', '#8c5a2b', '#c99a50', '#e8d5a3', '#a63c1c', '#6d6d6d'];
const SHOES = ['#111111', '#f8f9fa', '#5c3d2e', '#283618', '#9d0208'];
const HATS = ['#e63946', '#1d7bf2', '#ffb703', '#111111', '#f8f9fa', '#2a9d8f'];
const HAIR_STYLES = ['hair_short', 'hair_long', 'hair_bun', 'hair_spiky', 'hat_cap', 'hair_short', 'hair_long'];

export type Look = {skin: string; shirt: string; pants: string; hair: string; shoes: string; accent: string; style: string};

export const lookFor = (seed: number): Look => {
  const r = rng(seed + 11);
  const pick = <T,>(a: T[]) => a[Math.floor(r() * a.length) % a.length];
  return {skin: pick(SKIN), shirt: pick(SHIRTS), pants: pick(PANTS), hair: pick(HAIR), shoes: pick(SHOES), accent: pick(HATS), style: pick(HAIR_STYLES)};
};

type Rig = {
  root: THREE.Object3D;
  bones: Record<string, THREE.Bone>;
  rest: Record<string, THREE.Quaternion>; // rest local rotation
  frame: Record<string, THREE.Quaternion>; // rest orientation in character space
  faces: Record<string, THREE.Object3D>;
};

const BONES = ['root', 'hips', 'torso', 'head', 'arm_L', 'forearm_L', 'arm_R', 'forearm_R', 'leg_L', 'shin_L', 'leg_R', 'shin_R'];

const build = (src: THREE.Object3D, look: Look): Rig => {
  const root = cloneSkinned(src);
  const bones: Record<string, THREE.Bone> = {};
  const faces: Record<string, THREE.Object3D> = {};
  root.traverse((o) => {
    if ((o as THREE.Bone).isBone && BONES.includes(o.name)) bones[o.name] = o as THREE.Bone;
    const mesh = o as THREE.Mesh;
    if (mesh.isMesh) {
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      mesh.frustumCulled = false; // skinned bounds don't follow the pose
      const base = o.name.replace(/[._]\d+$/, '');
      if (base.startsWith('face_')) faces[base.slice(5)] = o;
      if (base.startsWith('hair_') || base.startsWith('hat_')) o.visible = base === look.style;
      const recolour = (m: THREE.Material) => {
        const mm = (m as THREE.MeshStandardMaterial).clone();
        const n = m.name.replace(/\.\d+$/, '');
        const c = ({skin: look.skin, shirt: look.shirt, pants: look.pants, hair: look.hair, shoes: look.shoes, accent: look.accent, brow: look.hair} as Record<string, string>)[n];
        if (c) mm.color = new THREE.Color(c);
        mm.roughness = n === 'eye' || n === 'eyewhite' ? 0.3 : 0.6;
        return mm;
      };
      mesh.material = Array.isArray(mesh.material) ? mesh.material.map(recolour) : recolour(mesh.material);
    }
  });
  root.updateMatrixWorld(true);
  const rootInv = new THREE.Matrix4().copy(root.matrixWorld).invert();
  const rest: Record<string, THREE.Quaternion> = {};
  const frame: Record<string, THREE.Quaternion> = {};
  for (const [n, b] of Object.entries(bones)) {
    rest[n] = b.quaternion.clone();
    const m = new THREE.Matrix4().multiplyMatrices(rootInv, b.matrixWorld);
    frame[n] = new THREE.Quaternion().setFromRotationMatrix(m);
  }
  return {root, bones, rest, frame, faces};
};

// A rotation given in character space (x = the avatar's left, y = up, z = forward) applied at a bone.
const _q = new THREE.Quaternion();
const _e = new THREE.Euler();
const setBone = (rig: Rig, name: string, x = 0, y = 0, z = 0) => {
  const b = rig.bones[name];
  if (!b) return;
  _e.set(x, y, z, 'XZY'); // spread (z) first while the arm hangs, then swing (x) forward
  _q.setFromEuler(_e);
  const f = rig.frame[name];
  const local = f.clone().invert().multiply(_q).multiply(f);
  b.quaternion.copy(rig.rest[name]).multiply(local);
};

type Pose = {
  armL: [number, number]; armR: [number, number]; foreL: number; foreR: number;
  legL: number; legR: number; shinL: number; shinR: number;
  headYaw: number; headTilt: number; headNod: number; torsoYaw: number; torsoLean: number; bob: number; sway: number; sit: boolean;
};

export const poseFor = (action: Action, t: number, seed: number, talking: number): Pose => {
  const ph = (seed % 97) * 0.37;
  const breathe = Math.sin(t * 1.6 + ph);
  const p: Pose = {
    armL: [0.04 * breathe, 0.06], armR: [-0.04 * breathe, -0.06], foreL: -0.12, foreR: -0.12,
    legL: 0, legR: 0, shinL: 0, shinR: 0,
    headYaw: Math.sin(t * 0.5 + ph) * 0.18, headTilt: 0, headNod: 0, torsoYaw: 0, torsoLean: 0, bob: breathe * 0.006, sway: 0, sit: false,
  };
  switch (action) {
    case 'walk': {
      const w = t * 7 + ph;
      const s = Math.sin(w);
      p.legL = s * 0.6; p.legR = -s * 0.6;
      p.shinL = Math.max(0, -Math.cos(w)) * 0.7; p.shinR = Math.max(0, Math.cos(w)) * 0.7;
      p.armL = [-s * 0.55, 0.06]; p.armR = [s * 0.55, -0.06]; p.foreL = -0.35; p.foreR = -0.35;
      p.bob = Math.abs(Math.cos(w)) * 0.05; p.torsoYaw = s * 0.06; p.headYaw = 0;
      break;
    }
    case 'cover_mouth':
      p.armR = [-2.3, 0.35]; p.foreR = -1.9; p.headNod = 0.12; p.headTilt = 0.08;
      break;
    case 'shrug': {
      const k = Math.max(0, Math.sin(t * 3 + ph));
      p.armL = [-0.3, 0.5 * k + 0.1]; p.armR = [-0.3, -0.5 * k - 0.1]; p.foreL = -1.2 * k; p.foreR = -1.2 * k; p.headTilt = 0.18 * k; p.bob = 0.03 * k;
      break;
    }
    case 'point':
      p.armR = [-1.5, -0.15]; p.foreR = -0.05; p.headYaw = -0.2;
      break;
    case 'wave': {
      const s = Math.sin(t * 9 + ph);
      p.armR = [-0.3, -2.6]; p.foreR = 0; p.armR[1] += s * 0.25; p.headTilt = 0.1;
      break;
    }
    case 'cheer': {
      const k = Math.abs(Math.sin(t * 5 + ph));
      p.armL = [-0.2, 2.7]; p.armR = [-0.2, -2.7]; p.bob = k * 0.18; p.legL = -k * 0.2; p.legR = -k * 0.2; p.shinL = k * 0.4; p.shinR = k * 0.4;
      break;
    }
    case 'dance': {
      const s = Math.sin(t * 7 + ph);
      p.armL = [-0.6 + s * 0.6, 1.2]; p.armR = [-0.6 - s * 0.6, -1.2]; p.foreL = -1.2; p.foreR = -1.2; p.sway = s * 0.15; p.bob = Math.abs(s) * 0.1; p.torsoYaw = s * 0.3;
      break;
    }
    case 'freeze':
      p.headYaw = 0; p.bob = 0; p.armL = [0, 0.05]; p.armR = [0, -0.05];
      break;
    case 'arms_crossed':
      p.armL = [-0.75, -0.25]; p.armR = [-0.75, 0.25]; p.foreL = -1.9; p.foreR = -1.9;
      break;
    case 'facepalm':
      p.armR = [-2.2, 0.55]; p.foreR = -2.1; p.headNod = 0.35;
      break;
    case 'phone':
      p.armR = [-1.25, 0.25]; p.foreR = -2.2; p.headYaw = -0.1; p.headTilt = -0.15;
      break;
    case 'sit':
      p.sit = true; p.legL = -1.5; p.legR = -1.5; p.shinL = 1.5; p.shinR = 1.5; p.armL = [-0.5, 0.05]; p.armR = [-0.5, -0.05]; p.foreL = -0.6; p.foreR = -0.6; p.headYaw *= 0.5;
      break;
    case 'read':
      p.armL = [-0.9, 0.2]; p.armR = [-0.9, -0.2]; p.foreL = -1.1; p.foreR = -1.1; p.headNod = 0.3; p.headYaw = 0;
      break;
    case 'look_camera':
      p.headYaw = 0; p.headTilt = 0; p.bob = 0;
      break;
    default:
  }
  if (talking > 0) {
    // speaking: head bobs with the words, one hand gestures
    p.headNod += Math.sin(t * 9 + ph) * 0.06 * talking;
    p.headTilt += Math.sin(t * 4.3 + ph) * 0.07 * talking;
    if (action === 'idle' || action === 'talk' || action === 'sit') {
      const g = Math.sin(t * 3.4 + ph);
      p.armR = [-0.55 - g * 0.25, -0.2]; p.foreR = -1.0 - g * 0.3;
    }
  }
  return p;
};

const applyPose = (rig: Rig, p: Pose, sitHeight: number) => {
  setBone(rig, 'arm_L', p.armL[0], 0, p.armL[1]);
  setBone(rig, 'arm_R', p.armR[0], 0, p.armR[1]);
  setBone(rig, 'forearm_L', p.foreL, 0, 0);
  setBone(rig, 'forearm_R', p.foreR, 0, 0);
  setBone(rig, 'leg_L', p.legL, 0, 0);
  setBone(rig, 'leg_R', p.legR, 0, 0);
  setBone(rig, 'shin_L', p.shinL, 0, 0);
  setBone(rig, 'shin_R', p.shinR, 0, 0);
  setBone(rig, 'head', p.headNod, p.headYaw, p.headTilt);
  setBone(rig, 'torso', p.torsoLean, p.torsoYaw, 0);
  setBone(rig, 'hips', 0, 0, p.sway);
  const hips = rig.bones.hips;
  if (hips) hips.position.y = (hips.userData.y0 ??= hips.position.y) + p.bob - (p.sit ? sitHeight : 0);
};

const URL: Record<Track, string> = {A: 'models/avatar-A.glb', B: 'models/avatar-B.glb', C: 'models/avatar-C.glb'};

export const Avatar: React.FC<{
  track: Track; seed: number; action: Action; t: number; talking?: number; expression?: Expression; scale?: number; sitDrop?: number;
}> = ({track, seed, action, t, talking = 0, expression = 'smile', scale = 1, sitDrop = 0.3}) => {
  const gltf = useLoader(GLTFLoader, staticFile(URL[track]));
  const rig = useMemo(() => build(gltf.scene, lookFor(seed)), [gltf, seed]);
  useLayoutEffect(() => {
    applyPose(rig, poseFor(action, t, seed, talking), sitDrop);
    for (const [k, o] of Object.entries(rig.faces)) o.visible = k === expression;
    rig.root.updateMatrixWorld(true);
  }, [rig, action, t, seed, talking, expression, sitDrop]);
  return <primitive object={rig.root} scale={scale} />;
};
