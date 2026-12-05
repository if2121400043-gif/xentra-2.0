import type {CSSProperties, ReactNode} from 'react';
import {
  Easing,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

import {SOFT_SPRING, TRANSITION_FRAMES} from '../config/constants';
import {clamp} from '../config/theme';
import type {TransitionType} from '../types/production';

interface SceneTransitionProps {
  transitionIn: TransitionType;
  transitionOut: TransitionType;
  durationInFrames: number;
  instantEnter: boolean;
  children: ReactNode;
}

export const SceneTransition = ({
  transitionIn,
  transitionOut,
  durationInFrames,
  instantEnter,
  children,
}: SceneTransitionProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const rawEnter = spring({
    frame,
    fps,
    config: SOFT_SPRING,
    durationInFrames: TRANSITION_FRAMES,
  });
  const enter = instantEnter ? 1 : clamp(rawEnter, 0, 1);
  const exit = interpolate(
    frame,
    [Math.max(0, durationInFrames - TRANSITION_FRAMES), durationInFrames - 1],
    [0, 1],
    {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
      easing: Easing.in(Easing.cubic),
    },
  );

  let translateX = 0;
  let translateY = 0;
  let scale = 1;
  let opacity = 1;
  let clipLeft = 0;
  let clipRight = 0;

  if (!instantEnter) {
    switch (transitionIn) {
      case 'fade':
        opacity *= enter;
        break;
      case 'slide_left':
        translateX += 150 * (1 - enter);
        break;
      case 'slide_up':
        translateY += 110 * (1 - enter);
        break;
      case 'zoom':
        scale *= 0.92 + 0.08 * enter;
        opacity *= 0.45 + 0.55 * enter;
        break;
      case 'wipe':
        clipRight = 100 * (1 - enter);
        break;
      case 'cut':
        break;
      default:
        break;
    }
  }

  switch (transitionOut) {
    case 'fade':
      opacity *= 1 - exit;
      break;
    case 'slide_left':
      translateX -= 150 * exit;
      break;
    case 'slide_up':
      translateY -= 110 * exit;
      break;
    case 'zoom':
      scale *= 1 + 0.07 * exit;
      opacity *= 1 - 0.6 * exit;
      break;
    case 'wipe':
      clipLeft = 100 * exit;
      break;
    case 'cut':
      break;
    default:
      break;
  }

  const style: CSSProperties = {
    width: '100%',
    height: '100%',
    opacity: clamp(opacity, 0, 1),
    transform: `translate3d(${translateX}px, ${translateY}px, 0) scale(${scale})`,
    transformOrigin: 'center center',
    willChange: 'transform, opacity, clip-path',
  };

  if (clipLeft > 0 || clipRight > 0) {
    style.clipPath = `inset(0 ${clipRight}% 0 ${clipLeft}%)`;
  }

  return <div style={style}>{children}</div>;
};
