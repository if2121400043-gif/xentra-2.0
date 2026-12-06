import {spring} from 'remotion';

import {EDITORIAL_SPRING} from '../config/constants';
import {clamp} from '../config/theme';
import type {Scene} from '../types/production';

export const springIn = (
  frame: number,
  fps: number,
  delay = 0,
  durationInFrames = 18,
): number =>
  clamp(
    spring({
      frame: frame - delay,
      fps,
      config: EDITORIAL_SPRING,
      durationInFrames,
    }),
    0,
    1,
  );

/**
 * Compute staggered delay frame synchronized to the scene's TTS word timestamps.
 * Ensures list items, checkmarks, columns, and options appear smoothly as the
 * narrator progresses across the sentence.
 */
export const wordRevealDelay = (
  scene: Scene,
  itemIndex: number,
  totalItems: number,
  minDelay = 2,
): number => {
  const words = scene.words;
  const count = Math.max(1, totalItems);
  if (words.length >= 2) {
    const firstStart = words[0]?.start_frame ?? minDelay;
    const lastEnd =
      words[words.length - 1]?.start_frame ??
      Math.max(minDelay + 12, scene.duration_in_frames - 14);
    const span = Math.max(8, lastEnd - firstStart);
    const fraction = itemIndex / count;
    return Math.round(firstStart + span * fraction * 0.78);
  }
  const safeSpan = Math.max(10, scene.duration_in_frames - 24);
  return Math.round(minDelay + (itemIndex / count) * safeSpan * 0.72);
};

/**
 * Normalized 0..1 speech progress synced to word timestamps.
 */
export const speechProgress = (scene: Scene, frame: number): number => {
  const words = scene.words;
  if (words.length >= 2) {
    const start = words[0]?.start_frame ?? 0;
    const end = words[words.length - 1]?.end_frame ?? scene.duration_in_frames;
    return clamp((frame - start) / Math.max(1, end - start), 0, 1);
  }
  return clamp(frame / Math.max(1, scene.duration_in_frames - 12), 0, 1);
};

/**
 * Animated 0..1 progress for SVG strokeDashoffset line & arrow drawing.
 */
export const lineDrawProgress = (
  frame: number,
  fps: number,
  delay = 4,
): number =>
  clamp(
    spring({
      frame: frame - delay,
      fps,
      config: {damping: 16, stiffness: 150},
      durationInFrames: 20,
    }),
    0,
    1,
  );

/**
 * Left-to-right sweep progress for the #F4B844 highlighter stroke.
 */
export const highlighterSweep = (
  frame: number,
  fps: number,
  delay = 4,
): number =>
  clamp(
    spring({
      frame: frame - delay,
      fps,
      config: EDITORIAL_SPRING,
      durationInFrames: 16,
    }),
    0,
    1,
  );

/**
 * Stamp slam overshoot: scales from 1.6 down to 1.0 at -8deg rotation.
 */
export const stampSlam = (
  frame: number,
  fps: number,
  delay: number,
): {opacity: number; scale: number; rotationDeg: number} => {
  const progress = clamp(
    spring({
      frame: frame - delay,
      fps,
      config: EDITORIAL_SPRING,
      durationInFrames: 16,
    }),
    0,
    1,
  );
  return {
    opacity: clamp(progress * 1.4, 0, 1),
    scale: 1.6 - 0.6 * progress,
    rotationDeg: -8,
  };
};

export const enterOpacity = (progress: number, floor = 0.32): number =>
  floor + (1 - floor) * progress;

export const enterY = (progress: number, distance = 40): number =>
  distance * (1 - progress);

export const pulse = (frame: number, speed = 0.1): number =>
  1 + Math.sin(frame * speed) * 0.035;
