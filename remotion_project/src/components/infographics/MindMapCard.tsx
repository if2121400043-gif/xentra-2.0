import {useCurrentFrame, useVideoConfig} from 'remotion';

import {columnToneStyle, EDITORIAL} from '../../config/editorial';
import {getIcon} from '../../config/icons';
import {
  lineDrawProgress,
  springIn,
  wordRevealDelay,
} from '../../utils/animation';
import type {Scene} from '../../types/production';

interface CardProps {
  scene: Scene;
  compact?: boolean;
}

const BRANCH_POSITIONS: ReadonlyArray<{
  x1: number;
  y1: number;
  x2: number;
  y2: number;
}> = [
  {x1: 240, y1: 120, x2: 96, y2: 46},
  {x1: 240, y1: 120, x2: 384, y2: 46},
  {x1: 240, y1: 120, x2: 96, y2: 194},
  {x1: 240, y1: 120, x2: 384, y2: 194},
];

export const MindMapCard = ({scene, compact = false}: CardProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const map = scene.infographic.mind_map;
  const centerLabel = map.center_label || scene.headline;
  const branches =
    map.branches.length > 0
      ? map.branches.slice(0, 4)
      : scene.bullets.slice(0, 4).map((b, idx) => ({
          label: b,
          detail: '',
          icon: scene.icon,
          tone: (['neutral', 'positive', 'warning', 'negative'] as const)[idx % 4]!,
        }));

  const cardEnter = springIn(frame, fps, 1, 18);
  const hubEnter = springIn(frame, fps, 3, 16);

  return (
    <div
      style={{
        width: '100%',
        backgroundColor: EDITORIAL.cardCream,
        border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
        borderRadius: 24,
        padding: compact ? '16px 18px' : '20px 24px',
        boxShadow: EDITORIAL.hardShadow,
        display: 'flex',
        flexDirection: 'column',
        gap: 12,
        opacity: cardEnter,
        transform: `translateY(${(1 - cardEnter) * 20}px)`,
      }}
    >
      {/* Center Hub */}
      <div
        style={{
          alignSelf: 'center',
          padding: compact ? '8px 20px' : '10px 26px',
          borderRadius: 999,
          backgroundColor: EDITORIAL.headerNavy,
          border: `3px solid ${EDITORIAL.ink}`,
          boxShadow: EDITORIAL.hardShadowSm,
          color: EDITORIAL.gold,
          fontSize: compact ? 20 : 24,
          fontWeight: 900,
          letterSpacing: -0.3,
          textAlign: 'center',
          transform: `scale(${0.85 + 0.15 * hubEnter})`,
          opacity: hubEnter,
        }}
      >
        {centerLabel}
      </div>

      {/* Animated SVG Neural/Signal Web */}
      <svg
        viewBox="0 0 480 68"
        style={{width: '100%', height: compact ? 42 : 52, overflow: 'visible'}}
      >
        {branches.map((_, idx) => {
          const delay = wordRevealDelay(scene, idx, branches.length, 4);
          const draw = lineDrawProgress(frame, fps, delay);
          const targetX =
            branches.length === 1
              ? 240
              : 60 + (idx / Math.max(1, branches.length - 1)) * 360;
          const d = `M 240 0 C 240 34, ${targetX} 30, ${targetX} 64`;
          const pulseT = ((frame - delay) % 36) / 36;
          const dotX = 240 + (targetX - 240) * Math.max(0, Math.min(1, pulseT));
          const dotY = Math.max(0, Math.min(1, pulseT)) * 64;
          const pos = BRANCH_POSITIONS[idx % BRANCH_POSITIONS.length]!;
          const pathLen = Math.hypot(pos.x2 - pos.x1, pos.y2 - pos.y1) + 40;

          return (
            <g key={`link-${idx}`}>
              <path
                d={d}
                fill="none"
                stroke={EDITORIAL.ink}
                strokeWidth="3.5"
                strokeLinecap="round"
                strokeDasharray={pathLen}
                strokeDashoffset={pathLen * (1 - draw)}
              />
              {draw > 0.85 ? (
                <circle
                  cx={dotX}
                  cy={dotY}
                  r="5"
                  fill={EDITORIAL.gold}
                  stroke={EDITORIAL.ink}
                  strokeWidth="2"
                />
              ) : null}
            </g>
          );
        })}
      </svg>

      {/* Branch Node Grid */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns:
            branches.length >= 2 ? 'repeat(2, minmax(0, 1fr))' : '1fr',
          gap: compact ? 10 : 12,
        }}
      >
        {branches.map((branch, idx) => {
          const delay = wordRevealDelay(scene, idx, branches.length, 4);
          const enter = springIn(frame, fps, delay, 16);
          const tone = columnToneStyle(branch.tone);
          const Icon = getIcon(branch.icon);

          return (
            <div
              key={`${branch.label}-${idx}`}
              style={{
                backgroundColor: tone.tint,
                border: `3px solid ${EDITORIAL.ink}`,
                borderRadius: 16,
                padding: compact ? '10px 12px' : '12px 14px',
                boxShadow: EDITORIAL.hardShadowSm,
                display: 'flex',
                alignItems: 'flex-start',
                gap: 10,
                opacity: enter,
                transform: `translateY(${(1 - enter) * 14}px) scale(${0.92 + 0.08 * enter})`,
              }}
            >
              <div
                style={{
                  width: 34,
                  height: 34,
                  borderRadius: 10,
                  backgroundColor: tone.accent,
                  border: `2.5px solid ${EDITORIAL.ink}`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0,
                }}
              >
                <Icon size={20} color={tone.badgeText} strokeWidth={2.5} />
              </div>
              <div style={{display: 'flex', flexDirection: 'column', gap: 2}}>
                <span
                  style={{
                    color: EDITORIAL.ink,
                    fontSize: compact ? 17 : 19,
                    fontWeight: 800,
                    lineHeight: 1.18,
                  }}
                >
                  {branch.label}
                </span>
                {branch.detail ? (
                  <span
                    style={{
                      color: EDITORIAL.mutedInk,
                      fontSize: compact ? 14 : 15,
                      fontWeight: 600,
                      lineHeight: 1.2,
                    }}
                  >
                    {branch.detail}
                  </span>
                ) : null}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
