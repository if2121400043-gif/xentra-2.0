import {useCurrentFrame, useVideoConfig} from 'remotion';

import {withAlpha} from '../config/theme';
import {enterOpacity, enterY, springIn} from '../utils/animation';
import type {SceneProps} from './types';

export const SplitCompare = ({scene, theme}: SceneProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const accent = scene.accent_color || theme.accent;
  const enter = springIn(frame, fps, 0, 28);
  const left = scene.comparison.left;
  const right = scene.comparison.right;
  const leftColor = '#FB7185';
  const rightColor = theme.success;

  const panel = (
    side: typeof left,
    color: string,
    symbol: string,
    delay: number,
    direction: number,
  ) => {
    const progress = springIn(frame, fps, delay, 34);
    return (
      <div
        style={{
          flex: 1,
          minWidth: 0,
          padding: '26px 24px',
          borderRadius: 30,
          border: `1px solid ${withAlpha(color, 0.32)}`,
          background: `linear-gradient(150deg, ${withAlpha(
            color,
            0.12,
          )} 0%, ${withAlpha(theme.surface, 0.76)} 46%, ${withAlpha(
            theme.background,
            0.72,
          )} 100%)`,
          boxShadow: `0 24px 70px ${withAlpha('#000000', 0.26)}, inset 0 1px 0 ${withAlpha(
            '#FFFFFF',
            0.08,
          )}`,
          opacity: enterOpacity(progress, 0.3),
          transform: `translateX(${direction * 80 * (1 - progress)}px) translateY(${enterY(
            progress,
            24,
          )}px)`,
        }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: 10,
            marginBottom: 18,
          }}
        >
          <div
            style={{
              padding: '8px 14px',
              borderRadius: 999,
              background: withAlpha(color, 0.16),
              border: `1px solid ${withAlpha(color, 0.34)}`,
              color,
              fontSize: 14,
              fontWeight: 800,
              letterSpacing: 2.4,
            }}
          >
            {side.label}
          </div>
          <div
            style={{
              width: 34,
              height: 34,
              borderRadius: '50%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              background: withAlpha(color, 0.14),
              color,
              fontSize: 19,
              fontWeight: 800,
            }}
          >
            {symbol}
          </div>
        </div>

        <div
          style={{
            color: theme.text,
            fontSize: 31,
            fontWeight: 800,
            lineHeight: 1.18,
            letterSpacing: -0.7,
            minHeight: 74,
          }}
        >
          {side.title}
        </div>

        <div
          style={{
            display: 'flex',
            flexDirection: 'column',
            gap: 12,
            marginTop: 18,
          }}
        >
          {side.points.map((point, index) => (
            <div
              key={`${point}-${index}`}
              style={{
                display: 'flex',
                alignItems: 'flex-start',
                gap: 10,
                color: withAlpha(theme.text, 0.74),
                fontSize: 21,
                fontWeight: 500,
                lineHeight: 1.32,
              }}
            >
              <span
                style={{
                  marginTop: 8,
                  width: 7,
                  height: 7,
                  flexShrink: 0,
                  borderRadius: '50%',
                  background: color,
                  boxShadow: `0 0 12px ${withAlpha(color, 0.6)}`,
                }}
              />
              {point}
            </div>
          ))}
        </div>
      </div>
    );
  };

  return (
    <div
      style={{
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        gap: 30,
      }}
    >
      <div style={{textAlign: 'center'}}>
        <div
          style={{
            color: accent,
            fontSize: 14,
            fontWeight: 800,
            letterSpacing: 4.4,
            marginBottom: 14,
          }}
        >
          BANDINGKAN
        </div>
        <div
          style={{
            color: theme.text,
            fontSize: scene.headline.length > 32 ? 48 : 57,
            fontWeight: 800,
            lineHeight: 1.12,
            letterSpacing: -1.7,
            opacity: enterOpacity(enter, 0.4),
            transform: `translateY(${enterY(enter, 26)}px)`,
          }}
        >
          {scene.headline}
        </div>
      </div>

      <div style={{display: 'flex', gap: 18, alignItems: 'stretch'}}>
        {panel(left, leftColor, '✕', 8, -1)}
        {panel(right, rightColor, '✓', 14, 1)}
      </div>

      {scene.comparison.verdict ? (
        <div
          style={{
            marginTop: 4,
            padding: '20px 26px',
            borderRadius: 22,
            border: `1px solid ${withAlpha(accent, 0.28)}`,
            background: withAlpha(accent, 0.09),
            color: withAlpha(theme.text, 0.88),
            fontSize: 24,
            fontWeight: 700,
            lineHeight: 1.34,
            textAlign: 'center',
            opacity: enterOpacity(springIn(frame, fps, 24, 30), 0.35),
          }}
        >
          {scene.comparison.verdict}
        </div>
      ) : null}
    </div>
  );
};
