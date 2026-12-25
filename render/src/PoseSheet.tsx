// A contact sheet of every avatar pose and expression, for checking the rigs (npx remotion still PoseSheet).
import React, {useLayoutEffect} from 'react';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Avatar, CAST, EXPRESSIONS, type Action, type Expression} from './three/Avatar';
import type {Track} from './types';

const ACTIONS: Action[] = ['idle', 'walk', 'cover_mouth', 'phone', 'wave', 'cheer', 'point', 'shrug', 'arms_crossed', 'facepalm', 'sit', 'dance'];
const EXPR: Expression[] = EXPRESSIONS;

const Cam: React.FC<{yaw: number; portrait?: boolean; dist?: number}> = ({yaw, portrait, dist = 60}) => {
  const {camera} = useThree();
  useLayoutEffect(() => {
    if (portrait) {
      camera.position.set(Math.sin(yaw) * 32, 1.7, Math.cos(yaw) * 32);
      camera.lookAt(0, 1.45, 0);
      return;
    }
    camera.position.set(Math.sin(yaw) * dist, 1.5, Math.cos(yaw) * dist);
    camera.lookAt(0, 0.4, 0);
  }, [camera, yaw, portrait, dist]);
  return null;
};

// portrait: one row of heads-and-shoulders, every expression, for checking faces and hair.
// cast: every cast model side by side, labelled with its number (c1..c12). model: one model in every action.
export const PoseSheet: React.FC<{track: Track; yaw: number; only?: Action; portrait?: boolean; offset?: number; cast?: boolean; model?: number; action?: Action; actions?: Action[]; dist?: number}> = ({track, yaw, only, portrait, offset = 0, cast, model, action = 'idle', actions, dist}) => {
  const t = useCurrentFrame() / 30;
  if (actions) {
    // a close row of chosen actions for one model, to inspect how its clothes follow the body
    return (
      <AbsoluteFill style={{background: '#9fc3e8'}}>
        <ThreeCanvas width={1920} height={1080} camera={{fov: 12, near: 0.1, far: 300}}>
          <hemisphereLight args={['#ffffff', '#886644', 1.6]} />
          <directionalLight position={[5, 8, 6]} intensity={2.5} />
          {actions.map((a, i) => (
            <group key={a + i} position={[(i - (actions.length - 1) / 2) * 2.2, 0.2, 0]}>
              <Avatar track={track} seed={i * 17 + 3} model={model} action={a} t={t} expression="smile" sitDrop={0.16} />
            </group>
          ))}
          <Cam yaw={yaw} dist={dist ?? 26} />
        </ThreeCanvas>
      </AbsoluteFill>
    );
  }
  if (cast) {
    const span = 2 * 32 * Math.tan((12 / 2) * Math.PI / 180) * (1920 / 1080); // visible width at the subject
    return (
      <AbsoluteFill style={{background: '#9fc3e8'}}>
        <ThreeCanvas width={1920} height={1080} camera={{fov: 12, near: 0.1, far: 300}}>
          <hemisphereLight args={['#ffffff', '#886644', 1.6]} />
          <directionalLight position={[5, 8, 6]} intensity={2.5} />
          {CAST.map((_, i) => (
            <group key={i} position={[(i - 5.5) * 0.98, 0, 0]} rotation={[0, -yaw * 0.0, 0]}>
              <Avatar track={track} seed={i} model={i + 1} action={action} t={t} expression="smile" sitDrop={0.16} />
            </group>
          ))}
          <Cam yaw={0} portrait />
        </ThreeCanvas>
        {CAST.map((_, i) => (
          <div key={i} style={{position: 'absolute', top: 40, left: 960 + (i - 5.5) * 0.98 * (1920 / span) - 40, width: 80, textAlign: 'center', font: 'bold 44px Inter, Arial', color: '#14213d'}}>{i + 1}</div>
        ))}
      </AbsoluteFill>
    );
  }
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
            <Avatar track={track} seed={i * 17 + 3} model={model} action={a} t={t} expression={EXPR[i % 4]} sitDrop={0.16} />
          </group>
        ))}
        <Cam yaw={yaw} portrait={portrait} dist={model ? 40 : 60} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
