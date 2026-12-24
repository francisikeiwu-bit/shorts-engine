import React from 'react';
import {Composition} from 'remotion';
import {PoseSheet} from './PoseSheet';
import {Reality} from './Reality';
import {estimateTimeline} from './timing';
import type {RealityProps} from './types';
import sample from './sample-props.json';

export const Root: React.FC = () => (
  <>
  <Composition id="PoseSheet" component={PoseSheet} width={1920} height={1080} fps={30} durationInFrames={60} defaultProps={{track: 'A' as const, yaw: 0.6}} />
  <Composition
    id="Reality"
    component={Reality}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={30 * 60}
    defaultProps={sample as unknown as RealityProps}
    calculateMetadata={({props}) => {
      const tl = props.timeline ?? estimateTimeline(props.script as never);
      return {durationInFrames: Math.ceil((tl.duration + 0.3) * 30)};
    }}
  />
  </>
);
