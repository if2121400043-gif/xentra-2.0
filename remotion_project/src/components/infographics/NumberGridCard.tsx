import {useCurrentFrame, useVideoConfig} from 'remotion';

import {EDITORIAL} from '../../config/editorial';
import {speechProgress, springIn} from '../../utils/animation';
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

  const cardEnter = springIn(frame, fps, 1, 18);
  const progress = Math.min(1, Math.max(0, speechProgress(scene, frame) * 1.15));
  const activeFilledCount = Math.round(filledTarget * progress);

  return (
    <div
      style={{
        width: '100%',
        backgroundColor: EDITORIAL.cardCream,
        border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
        borderRadius: 24,
        overflow: 'hidden',
        boxShadow: EDITORIAL.hardShadow,
        opacity: cardEnter,
        transform: `translateY(${(1 - cardEnter) * 24}px)`,
      }}
    >
      <div
        style={{
          backgroundColor: EDITORIAL.emerald,
          borderBottom: `3px solid ${EDITORIAL.ink}`,
          padding: compact ? '10px 18px' : '12px 24px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: 12,
        }}
      >
        <div
          style={{
            color: EDITORIAL.white,
            fontSize: compact ? 20 : 24,
            fontWeight: 900,
            letterSpacing: 0.5,
            textTransform: 'uppercase',
          }}
        >
          {grid.title || scene.headline}
        </div>
        <div
          style={{
            padding: '4px 12px',
            borderRadius: 999,
            backgroundColor: EDITORIAL.white,
            border: `2.5px solid ${EDITORIAL.ink}`,
            color: EDITORIAL.ink,
            fontSize: 16,
            fontWeight: 900,
            fontVariantNumeric: 'tabular-nums',
            whiteSpace: 'nowrap',
          }}
        >
          {activeFilledCount}/{total} {grid.unit_label}
        </div>
      </div>

      <div
        style={{
          padding: compact ? '16px 18px 18px' : '20px 24px 22px',
        }}
      >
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
                  height: compact ? 42 : 52,
                  borderRadius: 12,
                  backgroundColor: isChecked
                    ? '#E3F5EE'
                    : EDITORIAL.white,
                  border: `2.5px solid ${isChecked ? EDITORIAL.emerald : EDITORIAL.ink}`,
                  boxShadow: isChecked ? `2px 2px 0px ${EDITORIAL.ink}` : 'none',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: 4,
                  color: isChecked ? EDITORIAL.emerald : EDITORIAL.mutedInk,
                  fontSize: compact ? 17 : 20,
                  fontWeight: 800,
                  fontVariantNumeric: 'tabular-nums',
                }}
              >
                <span>{num}</span>
                {isChecked ? (
                  <span
                    style={{
                      width: 20,
                      height: 20,
                      borderRadius: '50%',
                      backgroundColor: EDITORIAL.emerald,
                      color: EDITORIAL.white,
                      fontSize: 13,
                      fontWeight: 900,
                      display: 'inline-flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    ✓
                  </span>
                ) : null}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
