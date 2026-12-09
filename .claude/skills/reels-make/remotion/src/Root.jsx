import React from 'react';
import { Composition } from 'remotion';
import { Reel } from './Reel';

// 길이 = 장면 길이 합. 장면은 props.json (build.py 가 만듦)
const total = (p) => Math.max(1, Math.round((p.scenes || []).reduce((s, x) => s + (x.dur || 3), 0) * (p.fps || 30)));

export const Root = () => (
  <Composition
    id="Reel"
    component={Reel}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={90}
    defaultProps={{ fps: 30, scenes: [], brand: {} }}
    calculateMetadata={({ props }) => ({ durationInFrames: total(props), fps: props.fps || 30 })}
  />
);
