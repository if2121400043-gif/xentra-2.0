import {useCurrentFrame, useVideoConfig} from 'remotion';

import {columnToneStyle, EDITORIAL} from '../../config/editorial';
import {springIn} from '../../utils/animation';
import type {ComparisonSide, Scene} from '../../types/production';

interface CardProps {
  scene: Scene;
  compact?: boolean;
}

const CompareColumn = ({
  side,
  delay,
  compact,
  frame,
  fps,
  durationInFrames,
}: {
  side: ComparisonSide;
  delay: number;
  compact: boolean;
  frame: number;
  fps: number;
  durationInFrames: number;
}) => {
  const tone = columnToneStyle(side.tone);
  const enter = springIn(frame, fps, delay, 20);
  const points = side.points.slice(0, 4);

  return (
    <div
      style={{
        flex: 1,
        backgroundColor: EDITORIAL.cardCream,
        border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
        borderRadius: 22,
        padding: compact ? '16px 16px 18px' : '20px 20px 22px',
        boxShadow: EDITORIAL.hardShadow,
        display: 'flex',
        flexDirection: 'column',
        gap: 12,
        opacity: enter,
        transform: `translateY(${(1 - enter) * 24}px)`,
      }}
    >
      <div
        style={{
          alignSelf: 'flex-start',
          padding: '5px 12px',
          borderRadius: 10,
          backgroundColor: tone.accent,
          border: `2.5px solid ${EDITORIAL.ink}`,
          color: tone.badgeText,
          fontSize: 15,
          fontWeight: 900,
          letterSpacing: 1.6,
          textTransform: 'uppercase',
        }}
      >
        {side.label || side.title}
      </div>

      <div
        style={{
          color: EDITORIAL.ink,
          fontSize: compact ? 23 : 27,
          fontWeight: 800,
          lineHeight: 1.15,
          letterSpacing: -0.4,
        }}
      >
        {side.title}
      </div>

      <div style={{display: 'flex', flexDirection: 'column', gap: 10}}>
        {points.map((point, idx) => {
          const itemDelay = Math.min(
            delay + 8 + idx * Math.max(10, Math.floor(durationInFrames * 0.14)),
            durationInFrames - 20,
          );
          const itemEnter = springIn(frame, fps, itemDelay, 16);
          return (
            <div
              key={`${point}-${idx}`}
              style={{
                display: 'flex',
                alignItems: 'flex-start',
                gap: 8,
                padding: '8px 10px',
                borderRadius: 12,
                backgroundColor: tone.tint,
                border: `2px solid ${EDITORIAL.ink}`,
                opacity: itemEnter,
                transform: `translateY(${(1 - itemEnter) * 12}px)`,
              }}
            >
              <span
                style={{
                  width: 24,
                  height: 24,
                  borderRadius: 7,
                  backgroundColor: tone.accent,
                  border: `2px solid ${EDITORIAL.ink}`,
                  color: tone.badgeText,
                  fontSize: 15,
                  fontWeight: 900,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0,
                  marginTop: 1,
                }}
              >
                {tone.symbol}
              </span>
              <span
                style={{
                  color: EDITORIAL.ink,
                  fontSize: compact ? 18 : 20,
                  fontWeight: 700,
                  lineHeight: 1.25,
                }}
              >
                {point}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export const TwoColumnCompareCard = ({scene, compact = false}: CardProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const verdictEnter = springIn(
    frame,
    fps,
    Math.min(48, Math.floor(scene.duration_in_frames * 0.55)),
    18,
  );

  return (
    <div
      style={{
        width: '100%',
        display: 'flex',
        flexDirection: 'column',
        gap: 14,
      }}
    >
      <div style={{display: 'flex', gap: 14, alignItems: 'stretch'}}>
        <CompareColumn
          side={scene.comparison.left}
          delay={2}
          compact={compact}
          frame={frame}
          fps={fps}
          durationInFrames={scene.duration_in_frames}
        />
        <CompareColumn
          side={scene.comparison.right}
          delay={12}
          compact={compact}
          frame={frame}
          fps={fps}
          durationInFrames={scene.duration_in_frames}
        />
      </div>

      {scene.comparison.verdict ? (
        <div
          style={{
            alignSelf: 'center',
            padding: '10px 22px',
            borderRadius: 999,
            backgroundColor: EDITORIAL.gold,
            border: `3px solid ${EDITORIAL.ink}`,
            boxShadow: EDITORIAL.hardShadowSm,
            color: EDITORIAL.ink,
            fontSize: compact ? 19 : 22,
            fontWeight: 800,
            textAlign: 'center',
            opacity: verdictEnter,
            transform: `translateY(${(1 - verdictEnter) * 14}px)`,
          }}
        >
          {scene.comparison.verdict}
        </div>
      ) : null}
    </div>
  );
};
