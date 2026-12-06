import {useCurrentFrame, useVideoConfig} from 'remotion';

import {EDITORIAL} from '../../config/editorial';
import {springIn} from '../../utils/animation';
import type {Scene} from '../../types/production';

interface CardProps {
  scene: Scene;
  compact?: boolean;
}

export const NumberGridCard = ({scene, compact = false}: CardProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const grid = scene.infographic.number_grid;
  const total = Math.max(4, Math.min(35, grid.total || 28));
  const filledTarget = Math.max(0, Math.min(total, grid.filled ?? 20));
  const columns = Math.max(3, Math.min(7, grid.columns || 7));

  const cardEnter = springIn(frame, fps, 2, 20);
  const progress = Math.min(
    1,
    Math.max(0, (frame - 8) / Math.max(1, scene.duration_in_frames * 0.68)),
  );
  const activeFilledCount = Math.round(filledTarget * progress);

  return (
    <div
      style={{
        width: '100%',
        backgroundColor: EDITORIAL.cardCream,
        border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
        borderRadius: 24,
        padding: compact ? '18px 20px' : '24px 26px',
        boxShadow: EDITORIAL.hardShadow,
        opacity: cardEnter,
        transform: `translateY(${(1 - cardEnter) * 24}px)`,
      }}
    >
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          marginBottom: 14,
          gap: 12,
        }}
      >
        <div
          style={{
            color: EDITORIAL.ink,
            fontSize: compact ? 22 : 27,
            fontWeight: 800,
            letterSpacing: -0.4,
          }}
        >
          {grid.title || scene.headline}
        </div>
        <div
          style={{
            padding: '5px 14px',
            borderRadius: 999,
            backgroundColor: EDITORIAL.emerald,
            border: `2.5px solid ${EDITORIAL.ink}`,
            color: EDITORIAL.white,
            fontSize: 18,
            fontWeight: 800,
            fontVariantNumeric: 'tabular-nums',
            whiteSpace: 'nowrap',
          }}
        >
          {activeFilledCount}/{total} {grid.unit_label}
        </div>
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: `repeat(${columns}, minmax(0, 1fr))`,
          gap: compact ? 8 : 10,
        }}
      >
        {Array.from({length: total}, (_, idx) => {
          const num = idx + 1;
          const isChecked = num <= activeFilledCount;
          return (
            <div
              key={num}
              style={{
                height: compact ? 44 : 56,
                borderRadius: 12,
                backgroundColor: isChecked
                  ? EDITORIAL.emerald
                  : EDITORIAL.white,
                border: `2.5px solid ${EDITORIAL.ink}`,
                boxShadow: isChecked ? '2px 2px 0px #1E242B' : 'none',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: isChecked ? EDITORIAL.white : EDITORIAL.mutedInk,
                fontSize: compact ? 18 : 21,
                fontWeight: 800,
                fontVariantNumeric: 'tabular-nums',
              }}
            >
              {isChecked ? '✓' : num}
            </div>
          );
        })}
      </div>
    </div>
  );
};
