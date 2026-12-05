import {spring} from 'remotion';

import {SOFT_SPRING} from '../config/constants';
import {clamp} from '../config/theme';

export const springIn = (
  frame: number,
  fps: number,
  delay = 0,
  durationInFrames = 28,
): number =>
  clamp(
    spring({
      frame: frame - delay,
      fps,
      config: SOFT_SPRING,
      durationInFrames,
    }),
    0,
    1,
  );

export const enterOpacity = (progress: number, floor = 0.32): number =>
  floor + (1 - floor) * progress;

export const enterY = (progress: number, distance = 54): number =>
  distance * (1 - progress);

export const pulse = (frame: number, speed = 0.05): number =>
  1 + Math.sin(frame * speed) * 0.035;
