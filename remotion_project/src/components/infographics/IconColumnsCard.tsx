import {useCurrentFrame, useVideoConfig} from 'remotion';

import {columnToneStyle, EDITORIAL} from '../../config/editorial';
import {getIcon} from '../../config/icons';
import {springIn, wordRevealDelay} from '../../utils/animation';
import type {Scene} from '../../types/production';

interface CardProps {
  scene: Scene;
  compact?: boolean;
}

export const IconColumnsCard = ({scene, compact = false}: CardProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const cols =
    scene.infographic.icon_columns.columns.length > 0
      ? scene.infographic.icon_columns.columns
      : [
          {
            title: scene.headline,
            subtitle: scene.subheadline,
            icon: scene.icon,
            tone: 'neutral' as const,
          },
        ];

  return (
    <div
      style={{
        width: '100%',
        display: 'flex',
        gap: 12,
        alignItems: 'stretch',
      }}
    >
      {cols.slice(0, 3).map((col, idx) => {
        const visibleCols = cols.slice(0, 3);
        const colDelay = wordRevealDelay(scene, idx, visibleCols.length, 2);
        const enter = springIn(frame, fps, colDelay, 16);
        const tone = columnToneStyle(col.tone);
        const Icon = getIcon(col.icon);
        return (
          <div
            key={`${col.title}-${idx}`}
            style={{
              flex: 1,
              backgroundColor: EDITORIAL.cardCream,
              border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
              borderRadius: 22,
              padding: compact ? '16px 14px' : '22px 18px',
              boxShadow: EDITORIAL.hardShadow,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              textAlign: 'center',
              gap: 10,
              opacity: enter,
              transform: `translateY(${(1 - enter) * 24}px)`,
            }}
          >
            <div
              style={{
                width: compact ? 58 : 70,
                height: compact ? 58 : 70,
                borderRadius: 18,
                backgroundColor: tone.tint,
                border: `3px solid ${EDITORIAL.ink}`,
                boxShadow: EDITORIAL.hardShadowSm,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Icon
                size={compact ? 30 : 36}
                color={tone.accent}
                strokeWidth={2.4}
              />
            </div>

            <div
              style={{
                color: EDITORIAL.ink,
                fontSize: compact ? 19 : 22,
                fontWeight: 800,
                lineHeight: 1.18,
                letterSpacing: -0.3,
              }}
            >
              {col.title}
            </div>

            {col.subtitle ? (
              <div
                style={{
                  color: EDITORIAL.mutedInk,
                  fontSize: compact ? 16 : 18,
                  fontWeight: 600,
                  lineHeight: 1.25,
                }}
              >
                {col.subtitle}
              </div>
            ) : null}
          </div>
        );
      })}
    </div>
  );
};
