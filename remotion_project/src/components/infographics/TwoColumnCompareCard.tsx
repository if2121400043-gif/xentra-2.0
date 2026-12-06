import {useCurrentFrame, useVideoConfig} from 'remotion';

import {columnToneStyle, EDITORIAL} from '../../config/editorial';
import {springIn, wordRevealDelay} from '../../utils/animation';
import type {ComparisonColumn, Scene} from '../../types/production';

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
  scene,
}: {
  side: ComparisonColumn;
  delay: number;
  compact: boolean;
  frame: number;
  fps: number;
  scene: Scene;
}) => {
  const tone = columnToneStyle(side.tone);
  const enter = springIn(frame, fps, delay, 18);
  const points = side.points.slice(0, 4);

  return (
    <div
      style={{
        flex: 1,
        backgroundColor: EDITORIAL.cardCream,
        border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
        borderRadius: 22,
        overflow: 'hidden',
        boxShadow: EDITORIAL.hardShadow,
        display: 'flex',
        flexDirection: 'column',
        opacity: enter,
        transform: `translateY(${(1 - enter) * 24}px)`,
      }}
    >
      <div
        style={{
          backgroundColor: tone.accent,
          borderBottom: `3px solid ${EDITORIAL.ink}`,
          padding: compact ? '10px 14px' : '12px 18px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <span
          style={{
            color: tone.badgeText,
            fontSize: compact ? 18 : 21,
            fontWeight: 900,
            letterSpacing: 1.2,
            textTransform: 'uppercase',
            textAlign: 'center',
          }}
        >
          {side.label || side.title}
        </span>
      </div>

      <div
        style={{
          padding: compact ? '14px 14px 16px' : '18px 18px 20px',
          display: 'flex',
          flexDirection: 'column',
          gap: 10,
        }}
      >
        {side.title && side.label && side.title !== side.label ? (
          <div
            style={{
              color: EDITORIAL.ink,
              fontSize: compact ? 20 : 23,
              fontWeight: 800,
              lineHeight: 1.15,
              letterSpacing: -0.4,
            }}
          >
            {side.title}
          </div>
        ) : null}

        <div style={{display: 'flex', flexDirection: 'column', gap: 9}}>
        {points.map((point, idx) => {
          const itemDelay = wordRevealDelay(
            scene,
            idx,
            points.length,
            delay + 4,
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
    </div>
  );
};

export const TwoColumnCompareCard = ({scene, compact = false}: CardProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const verdictEnter = springIn(
    frame,
    fps,
    Math.min(36, Math.floor(scene.duration_in_frames * 0.55)),
    16,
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
          scene={scene}
        />
        <CompareColumn
          side={scene.comparison.right}
          delay={10}
          compact={compact}
          frame={frame}
          fps={fps}
          scene={scene}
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
