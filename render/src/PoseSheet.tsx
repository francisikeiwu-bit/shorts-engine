// A contact sheet of every avatar pose and expression, for checking the rigs (npx remotion still PoseSheet).
import React, {useLayoutEffect} from 'react';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Avatar, type Action, type Expression} from './three/Avatar';
import type {Track} from './types';

const ACTIONS: Action[] = ['idle', 'walk', 'cover_mouth', 'phone', 'wave', 'cheer', 'point', 'shrug', 'arms_crossed', 'facepalm', 'sit', 'dance'];
const EXPR: Expression[] = ['smile', 'neutral', 'worried', 'shock'];

const Cam: React.FC<{yaw: number}> = ({yaw}) => {
  const {camera} = useThree();
  useLayoutEffect(() => {
    camera.position.set(Math.sin(yaw) * 60, 1.5, Math.cos(yaw) * 60);
    camera.lookAt(0, 0.4, 0);
  }, [camera, yaw]);
  return null;
};

export const PoseSheet: React.FC<{track: Track; yaw: number; only?: Action}> = ({track, yaw, only}) => {
  const t = useCurrentFrame() / 30;
  return (
    <AbsoluteFill style={{background: '#9fc3e8'}}>
      <ThreeCanvas width={1920} height={1080} camera={{fov: 12, near: 0.1, far: 300}}>
        <hemisphereLight args={['#ffffff', '#886644', 1.6]} />
        <directionalLight position={[5, 8, 6]} intensity={2.5} />
        {(only ? [only] : ACTIONS).map((a, i) => (
          <group key={a} position={yaw > 1 ? [0, Math.floor(i / 6) * -2.4 + 1.0, (i % 6 - 2.5) * -2.2] : [(i % 6 - 2.5) * 2.2, Math.floor(i / 6) * -2.4 + 1.0, 0]}>
            <Avatar track={track} seed={i * 17 + 3} action={a} t={t} expression={EXPR[i % 4]} sitDrop={0.16} />
          </group>
        ))}
        <Cam yaw={yaw} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
