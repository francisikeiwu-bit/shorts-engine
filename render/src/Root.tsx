import React from 'react';
import {Composition} from 'remotion';
import {Reality} from './Reality';
import {estimateTimeline} from './timing';
import type {RealityProps} from './types';
import sample from './sample-props.json';

export const Root: React.FC = () => (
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
);
