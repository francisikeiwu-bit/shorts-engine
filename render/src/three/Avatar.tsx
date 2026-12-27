// Rigged avatars modelled in Blender (blender/avatar.py) and animated here, bone by bone, in three.js.
import React, {useLayoutEffect, useMemo} from 'react';
import {useLoader} from '@react-three/fiber';
import {staticFile} from 'remotion';
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {TextureLoader} from 'three';
import {clone as cloneSkinned} from 'three/examples/jsm/utils/SkeletonUtils.js';
import type {Gear, Track} from '../types';
import {rng} from './style';

export type Action =
  | 'idle' | 'walk' | 'talk' | 'point' | 'cover_mouth' | 'shrug' | 'look_camera' | 'sit' | 'read'
  | 'phone' | 'wave' | 'cheer' | 'dance' | 'freeze' | 'arms_crossed' | 'facepalm' | 'slump' | 'think'
  // seated reactions (the downloaded models keep their painted faces, so feelings show in the body)
  | 'sit_sad' | 'sit_cross' | 'sit_cover' | 'sit_shock' | 'sit_cheer';
export type Expression = 'neutral' | 'smile' | 'happy' | 'shock' | 'worried' | 'smug' | 'angry' | 'crying';
export const EXPRESSIONS: Expression[] = ['neutral', 'smile', 'happy', 'shock', 'worried', 'smug', 'angry', 'crying'];
// Painted outfits from blender/textures.py (torso / sleeve / pants templates).
export const OUTFITS = ['varsity_red', 'hoodie_orange', 'hoodie_grey', 'denim_white', 'tee_blue_star', 'tee_green_stripe', 'hoodie_purple', 'varsity_navy', 'tee_yellow_ring', 'shirt_white_tie', 'hoodie_teal', 'tee_pink_star'];
const TEX_URLS = [
  ...EXPRESSIONS.map((e) => `models/tex/faces/${e}.png`),
  ...OUTFITS.flatMap((o) => ['torso', 'sleeve', 'pants'].map((p) => `models/tex/outfits/${o}-${p}.png`)),
];

const SKIN = ['#f5d6b8', '#f1c9a0', '#e0ac69', '#c68642', '#a86b3c', '#8d5524', '#6b3e1f', '#f2d48a'];
const SHIRTS = ['#e63946', '#1d7bf2', '#ffb703', '#2a9d8f', '#8e44ad', '#ff7b00', '#f4f1de', '#264653', '#ef476f', '#06d6a0', '#3d405b', '#90be6d'];
const PANTS = ['#1d3557', '#2b2d42', '#3a5a40', '#6c584c', '#222222', '#495057', '#7f5539', '#1b4965'];
const HAIR = ['#1b1b1b', '#3b2416', '#5a3a22', '#7a4a24', '#9c5a2b', '#c99a50', '#e8d5a3', '#a63c1c', '#4a2c1a'];
const SHOES = ['#202124', '#f1f3f4', '#f1f3f4', '#5c3d2e', '#9d0208', '#1d3557'];
const HATS = ['#e63946', '#1d7bf2', '#ffb703', '#111111', '#f8f9fa', '#2a9d8f'];
const HAIR_STYLES = ['hair_messy', 'hair_messy', 'hair_spiky', 'hair_long', 'hair_bun', 'hair_curly', 'hair_spiky', 'hair_long'];

export type Look = {skin: string; shirt: string; pants: string; hair: string; shoes: string; accent: string; style: string; outfit: number};

export const lookFor = (seed: number): Look => {
  const r = rng(seed + 11);
  const pick = <T,>(a: T[]) => a[Math.floor(r() * a.length) % a.length];
  return {skin: pick(SKIN), shirt: pick(SHIRTS), pants: pick(PANTS), hair: pick(HAIR), shoes: pick(SHOES), accent: pick(HATS), style: pick(HAIR_STYLES), outfit: Math.floor(r() * OUTFITS.length) % OUTFITS.length};
};

type Rig = {
  root: THREE.Object3D;
  bones: Record<string, THREE.Bone>;
  rest: Record<string, THREE.Quaternion>; // rest local rotation
  frame: Record<string, THREE.Quaternion>; // rest orientation in character space
  faces: Record<string, THREE.Object3D>;
  face?: THREE.MeshStandardMaterial;
  nose?: THREE.Group; // a liar's nose, grown by z scale
};

const BONES = ['root', 'hips', 'torso', 'head', 'arm_L', 'forearm_L', 'arm_R', 'forearm_R', 'leg_L', 'shin_L', 'leg_R', 'shin_R'];

const build = (src: THREE.Object3D, look: Look, tex: Record<string, THREE.Texture>, gear?: Gear, model?: number): Rig => {
  const root = cloneSkinned(src);
  const bones: Record<string, THREE.Bone> = {};
  const faces: Record<string, THREE.Object3D> = {};
  let face: THREE.MeshStandardMaterial | undefined;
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
        const o = OUTFITS[look.outfit];
        const c = ({skin: look.skin, hair: look.hair, shoes: look.shoes, accent: look.accent, brow: look.hair} as Record<string, string>)[n];
        if (c) mm.color = new THREE.Color(c);
        if (n === 'torso' || n === 'sleeve' || n === 'pants') {
          mm.map = tex[`models/tex/outfits/${o}-${n}.png`];
          mm.color = new THREE.Color('#ffffff');
        }
        if (n === 'face') {
          mm.map = tex['models/tex/faces/smile.png'];
          mm.transparent = true;
          mm.alphaTest = 0.35;
          mm.depthWrite = false;
          mm.polygonOffset = true;
          mm.polygonOffsetFactor = -2;
          mm.color = new THREE.Color('#ffffff');
          face = mm;
        }
        mm.roughness = n === 'hair' ? 0.55 : n === 'face' ? 0.5 : 0.72;
        if (n === 'skin') mm.roughness = 0.5;
        mm.needsUpdate = true;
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
  const rig: Rig = {root, bones, rest, frame, faces, face};
  if (gear) addGear(rig, gear, model, rootInv);
  rig.nose = addNose(rig, model, rootInv);
  return rig;
};

// A liar's nose (Francis 2026-12-27: lies grow your nose, instead of a ping): a skin-coloured rod out of the middle
// of the face, parented to the head bone, hidden until it has length. Its group's z scale is the length in metres.
const addNose = (rig: Rig, model: number | undefined, rootInv: THREE.Matrix4): THREE.Group | undefined => {
  const head = rig.bones.head;
  if (!head) return undefined;
  const f = HEAD_FIT[model ?? 0] ?? DEFAULT_FIT;
  const g = new THREE.Group();
  const grow = new THREE.Group();
  grow.position.set(0, f.eye - 0.1, f.front - 0.02);
  const mat = new THREE.MeshStandardMaterial({color: '#e9b98c', roughness: 0.75});
  const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.055, 1, 14), mat);
  rod.rotation.x = Math.PI / 2;
  rod.position.z = 0.5;
  rod.castShadow = true;
  const tip = new THREE.Mesh(new THREE.SphereGeometry(0.04, 14, 10), mat);
  tip.position.z = 1;
  grow.add(rod, tip);
  grow.visible = false;
  g.add(grow);
  const m = new THREE.Matrix4().multiplyMatrices(rootInv, head.matrixWorld).invert();
  m.decompose(g.position, g.quaternion, g.scale);
  head.add(g);
  return grow;
};

// Gear worn over a cast model, built in character space (y up, +z = the way the model faces) and parented to the head
// bone so it turns and nods with the head. Sizes are measured from each model's head (vertices skinned to 'head').
type HeadFit = {top: number; eye: number; front: number; halfW: number};
const HEAD_FIT: Record<number, HeadFit> = {9: {top: 1.99, eye: 1.62, front: 0.262, halfW: 0.31}};
const DEFAULT_FIT: HeadFit = {top: 1.9, eye: 1.6, front: 0.25, halfW: 0.29};
const addGear = (rig: Rig, gear: Gear, model: number | undefined, rootInv: THREE.Matrix4) => {
  const head = rig.bones.head;
  if (!head || gear !== 'agent') return;
  const f = HEAD_FIT[model ?? 0] ?? DEFAULT_FIT;
  const g = new THREE.Group();
  const mat = (color: string, roughness = 0.6, metalness = 0) => new THREE.MeshStandardMaterial({color, roughness, metalness});
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, pos: [number, number, number], rotX = 0) => {
    const mesh = new THREE.Mesh(geo, m);
    mesh.position.set(...pos);
    mesh.rotation.x = rotX;
    mesh.castShadow = true;
    g.add(mesh);
  };
  const r = f.halfW + 0.03; // the crown sits just outside the hair
  const base = f.top - 0.2;
  add(new THREE.CylinderGeometry(r * 0.94, r, 0.22, 28), mat('#1b2130', 0.7), [0, base + 0.11, -0.01]);
  add(new THREE.CylinderGeometry(r + 0.006, r + 0.006, 0.055, 28, 1, true), mat('#0b0b0d', 0.4), [0, base + 0.03, -0.01]);
  add(new THREE.BoxGeometry(r * 1.25, 0.03, 0.2), mat('#0b0b0d', 0.35), [0, base + 0.005, f.front + 0.08], 0.18); // visor
  add(new THREE.BoxGeometry(0.075, 0.075, 0.02), mat('#d4af37', 0.3, 0.8), [0, base + 0.12, r * 0.97]); // badge
  // black glasses: two lenses, a bridge and the arms back to the ears
  const lens = mat('#050506', 0.12, 0.5);
  for (const side of [-1, 1]) {
    add(new THREE.BoxGeometry(f.halfW * 0.56, 0.095, 0.025), lens, [side * f.halfW * 0.33, f.eye, f.front + 0.016]);
    const arm = new THREE.Mesh(new THREE.BoxGeometry(0.018, 0.022, f.front * 1.4), lens);
    arm.position.set(side * (f.halfW * 0.62), f.eye + 0.03, f.front * 0.35);
    g.add(arm);
  }
  add(new THREE.BoxGeometry(f.halfW * 0.16, 0.022, 0.02), lens, [0, f.eye + 0.03, f.front + 0.016]);
  const m = new THREE.Matrix4().multiplyMatrices(rootInv, head.matrixWorld).invert();
  m.decompose(g.position, g.quaternion, g.scale);
  head.add(g);
  // dark hair under the cap, so an agent never passes for the (blond) president who wears the same suit: the model's
  // texture is copied with its golden-yellow pixels (blond hair; skin is far less saturated) turned near-black
  rig.root.traverse((o) => {
    const sm = o as THREE.Mesh;
    if (!sm.isMesh) return;
    const mats = Array.isArray(sm.material) ? sm.material : [sm.material];
    for (const mm of mats) {
      const std = mm as THREE.MeshStandardMaterial;
      const img = std.map?.image as (CanvasImageSource & {width: number; height: number}) | undefined;
      if (!img || !img.width) continue;
      const c = document.createElement('canvas');
      c.width = img.width;
      c.height = img.height;
      const ctx = c.getContext('2d');
      if (!ctx) continue;
      ctx.drawImage(img, 0, 0);
      const px = ctx.getImageData(0, 0, c.width, c.height);
      const d = px.data;
      for (let i = 0; i < d.length; i += 4) {
        const r = d[i] / 255, gg = d[i + 1] / 255, b = d[i + 2] / 255;
        const mx = Math.max(r, gg, b), mn = Math.min(r, gg, b);
        if (mx < 0.35 || mx - mn < 0.001) continue;
        const sat = (mx - mn) / mx;
        let hue = mx === r ? ((gg - b) / (mx - mn)) * 60 : mx === gg ? (2 + (b - r) / (mx - mn)) * 60 : (4 + (r - gg) / (mx - mn)) * 60;
        if (hue < 0) hue += 360;
        if (hue >= 33 && hue <= 60 && sat > 0.42) {
          const k = 0.16 + 0.1 * (mx - 0.35); // keep a little of the highlights so the hair keeps its shape
          d[i] = Math.round(255 * k * 1.1);
          d[i + 1] = Math.round(255 * k * 0.9);
          d[i + 2] = Math.round(255 * k * 0.75);
        }
      }
      ctx.putImageData(px, 0, 0);
      const t2 = new THREE.CanvasTexture(c);
      t2.flipY = std.map!.flipY;
      t2.colorSpace = std.map!.colorSpace;
      t2.wrapS = std.map!.wrapS;
      t2.wrapT = std.map!.wrapT;
      t2.anisotropy = 4;
      std.map = t2;
      std.needsUpdate = true;
    }
  });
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
  foreInL?: number; foreInR?: number; // forearm swung sideways toward the body's midline (folded arms)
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
    case 'arms_crossed': // upper arms forward, forearms folded across the front (sideways, not up)
      p.armL = [-0.55, -0.12]; p.armR = [-0.55, 0.12]; p.foreL = -0.35; p.foreR = -0.35; p.foreInL = 1.45; p.foreInR = 1.45;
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
    case 'sit_sad': // slumped, head down, hands in the lap
      p.sit = true; p.legL = -1.5; p.legR = -1.5; p.shinL = 1.5; p.shinR = 1.5;
      p.armL = [-0.38, 0.02]; p.armR = [-0.38, -0.02]; p.foreL = -0.35; p.foreR = -0.35; p.headNod = 0.42; p.headYaw = 0; p.torsoLean = 0.22; p.bob = 0;
      break;
    case 'sit_cross': // arms folded, chin up
      p.sit = true; p.legL = -1.5; p.legR = -1.5; p.shinL = 1.5; p.shinR = 1.5;
      p.armL = [-0.55, -0.12]; p.armR = [-0.55, 0.12]; p.foreL = -0.35; p.foreR = -0.35; p.foreInL = 1.45; p.foreInR = 1.45;
      p.headNod = -0.1; p.headTilt = 0.12; p.headYaw *= 0.3;
      break;
    case 'sit_cover': // caught out: a hand to the mouth
      p.sit = true; p.legL = -1.5; p.legR = -1.5; p.shinL = 1.5; p.shinR = 1.5;
      p.armL = [-0.5, 0.05]; p.foreL = -0.6; p.armR = [-2.3, 0.35]; p.foreR = -1.9; p.headNod = 0.12; p.headTilt = 0.08;
      break;
    case 'sit_shock': // rocks back, hands up
      p.sit = true; p.legL = -1.5; p.legR = -1.5; p.shinL = 1.5; p.shinR = 1.5;
      p.armL = [-1.1, 0.55]; p.armR = [-1.1, -0.55]; p.foreL = -1.35; p.foreR = -1.35; p.torsoLean = -0.16; p.headNod = -0.14; p.headYaw = 0;
      break;
    case 'sit_cheer': { // bouncing in the seat, arms up
      const k = Math.abs(Math.sin(t * 5 + ph));
      p.sit = true; p.legL = -1.5; p.legR = -1.5; p.shinL = 1.5; p.shinR = 1.5;
      p.armL = [-0.2, 2.6]; p.armR = [-0.2, -2.6]; p.bob = k * 0.04; p.headNod = -0.1;
      break;
    }
    case 'slump': // standing, crushed: head down, arms hanging
      p.armL = [0.05, 0.03]; p.armR = [-0.05, -0.03]; p.foreL = -0.05; p.foreR = -0.05; p.headNod = 0.42; p.headYaw = 0; p.torsoLean = 0.18; p.bob = 0;
      break;
    case 'think': // hand to the chin, the other arm across the waist
      p.armR = [-1.9, 0.35]; p.foreR = -2.35; p.armL = [-0.7, -0.3]; p.foreL = -1.6; p.headTilt = 0.12; p.headNod = 0.06; p.headYaw *= 0.3;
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
  setBone(rig, 'forearm_L', p.foreL, 0, -(p.foreInL ?? 0));
  setBone(rig, 'forearm_R', p.foreR, 0, p.foreInR ?? 0);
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

// One character model for every look (Francis, 2026-12-24: copy the block-game story-animation style).
const URL: Record<Track, string> = {A: 'models/avatar-classic.glb', B: 'models/avatar-classic.glb', C: 'models/avatar-classic.glb'};
// Detailed downloaded characters (Sketchfab, CC BY; credits in models/cast/CREDITS.md), rigged by
// blender/rig_sketchfab.py. Each person in a video gets one by seed; they keep their own clothes and faces.
export const CAST_VERSION = 22; // bump when the models change (the browser caches them)
export const CAST = Array.from({length: 12}, (_, i) => `models/cast/c${i + 1}.glb`);
// Models that may appear on screen: c10 ("ROBLOX" on the jacket) and c12 (an "MB" shirt print) carry brand text, so never.
export const EXTRA_MODELS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 11];

export const Avatar: React.FC<{
  track: Track; seed: number; action: Action; t: number; talking?: number; expression?: Expression; scale?: number; sitDrop?: number;
  model?: number; // 1-based cast model (c<model>.glb); default: picked by seed
  gear?: Gear; // worn over the model (an agent's cap and glasses)
  nose?: number; // a liar's nose, metres beyond the face (0 = none)
}> = ({track, seed, action, t, talking = 0, expression = 'smile', scale = 1, sitDrop = 0.3, model, gear, nose = 0}) => {
  void URL[track];
  const all = useLoader(GLTFLoader, CAST.map((u) => `${staticFile(u)}?v=${CAST_VERSION}`));
  const gltf = all[model ? (model - 1) % all.length : Math.abs(Math.floor(seed)) % all.length];
  const list = useLoader(TextureLoader, TEX_URLS.map((u) => staticFile(u)));
  const tex = useMemo(() => {
    const out: Record<string, THREE.Texture> = {};
    list.forEach((t, i) => {
      t.flipY = false; // glTF UV convention
      t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = 4;
      out[TEX_URLS[i]] = t;
    });
    return out;
  }, [list]);
  const rig = useMemo(() => build(gltf.scene, lookFor(seed), tex, gear, model), [gltf, seed, tex, gear, model]);
  useLayoutEffect(() => {
    applyPose(rig, poseFor(action, t, seed, talking), sitDrop);
    for (const [k, o] of Object.entries(rig.faces)) o.visible = k === expression;
    if (rig.face) rig.face.map = tex[`models/tex/faces/${expression}.png`];
    if (rig.nose) {
      rig.nose.visible = nose > 0.005;
      rig.nose.scale.set(1, 1, Math.max(0.005, nose)); // the rod is 1 m long along z: scale z = length
      // keep the rod's thickness when it is short: x/y stay 1, so only length changes
    }
    rig.root.updateMatrixWorld(true);
  }, [rig, action, t, seed, talking, expression, sitDrop, tex, nose]);
  return <primitive object={rig.root} scale={scale} />;
};
