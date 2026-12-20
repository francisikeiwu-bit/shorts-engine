import React from 'react';
import {Composition} from 'remotion';
import {Short} from './Short';
import {estimateTimeline} from './timing';
import type {ShortProps} from './types';
import sample from './sample-props.json';

export const Root: React.FC = () => (
  <Composition
    id="Short"
    component={Short}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={30 * 90}
    defaultProps={sample as unknown as ShortProps}
    calculateMetadata={({props}) => {
      const tl = props.timeline ?? estimateTimeline(props.script);
      return {durationInFrames: Math.ceil((tl.duration + 0.5) * 30)};
    }}
  />
);
