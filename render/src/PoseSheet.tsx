// A contact sheet of every avatar pose and expression, for checking the rigs (npx remotion still PoseSheet).
import React, {useLayoutEffect} from 'react';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Avatar, EXPRESSIONS, type Action, type Expression} from './three/Avatar';
import type {Track} from './types';

const ACTIONS: Action[] = ['idle', 'walk', 'cover_mouth', 'phone', 'wave', 'cheer', 'point', 'shrug', 'arms_crossed', 'facepalm', 'sit', 'dance'];
const EXPR: Expression[] = EXPRESSIONS;

const Cam: React.FC<{yaw: number; portrait?: boolean}> = ({yaw, portrait}) => {
  const {camera} = useThree();
  useLayoutEffect(() => {
    if (portrait) {
      camera.position.set(Math.sin(yaw) * 32, 1.7, Math.cos(yaw) * 32);
      camera.lookAt(0, 1.45, 0);
      return;
    }
    camera.position.set(Math.sin(yaw) * 60, 1.5, Math.cos(yaw) * 60);
    camera.lookAt(0, 0.4, 0);
  }, [camera, yaw, portrait]);
  return null;
};

// portrait: one row of heads-and-shoulders, every expression, for checking faces and hair.
export const PoseSheet: React.FC<{track: Track; yaw: number; only?: Action; portrait?: boolean; offset?: number}> = ({track, yaw, only, portrait, offset = 0}) => {
  const t = useCurrentFrame() / 30;
  return (
    <AbsoluteFill style={{background: '#9fc3e8'}}>
      <ThreeCanvas width={1920} height={1080} camera={{fov: 12, near: 0.1, far: 300}}>
        <hemisphereLight args={['#ffffff', '#886644', 1.6]} />
        <directionalLight position={[5, 8, 6]} intensity={2.5} />
        {portrait
          ? EXPR.map((e, i) => (
              <group key={e} position={[(i - 3.5) * 1.45, 0, 0]}>
                <Avatar track={track} seed={i + offset} action="idle" t={0} expression={e} sitDrop={0.16} />
              </group>
            ))
          : (only ? [only] : ACTIONS).map((a, i) => (
          <group key={a} position={yaw > 1 ? [0, Math.floor(i / 6) * -2.4 + 1.0, (i % 6 - 2.5) * -2.2] : [(i % 6 - 2.5) * 2.2, Math.floor(i / 6) * -2.4 + 1.0, 0]}>
            <Avatar track={track} seed={i * 17 + 3} action={a} t={t} expression={EXPR[i % 4]} sitDrop={0.16} />
          </group>
        ))}
        <Cam yaw={yaw} portrait={portrait} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
