import {useCurrentFrame, useVideoConfig} from 'remotion';

import {columnToneStyle, EDITORIAL} from '../../config/editorial';
import {
  speechProgress,
  springIn,
  wordRevealDelay,
} from '../../utils/animation';
import type {Scene} from '../../types/production';

interface CardProps {
  scene: Scene;
  compact?: boolean;
}

export const TimelineFlowCard = ({scene, compact = false}: CardProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const rawEvents = scene.infographic.timeline.events;
  const events =
    rawEvents.length > 0
      ? rawEvents.slice(0, 4)
      : scene.process.steps.slice(0, 4).map((s, idx) => ({
          time_label: `Tahap ${idx + 1}`,
          title: s.title,
          detail: s.description,
          tone: idx === scene.process.steps.length - 1 ? ('positive' as const) : ('neutral' as const),
        }));

  const cardEnter = springIn(frame, fps, 1, 18);
  const spineProgress = Math.min(1, Math.max(0.08, speechProgress(scene, frame) * 1.18));

  return (
    <div
      style={{
        width: '100%',
        backgroundColor: EDITORIAL.cardCream,
        border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
        borderRadius: 24,
        padding: compact ? '16px 20px' : '22px 26px',
        boxShadow: EDITORIAL.hardShadow,
        display: 'flex',
        flexDirection: 'column',
        gap: compact ? 10 : 12,
        opacity: cardEnter,
        transform: `translateY(${(1 - cardEnter) * 20}px)`,
      }}
    >
      <div style={{position: 'relative', display: 'flex', flexDirection: 'column', gap: compact ? 10 : 12}}>
        {/* Animated vertical spine drawing downwards in pace with narration */}
        <div
          style={{
            position: 'absolute',
            left: 16,
            top: 14,
            bottom: 14,
            width: 4,
            borderRadius: 999,
            backgroundColor: 'rgba(30, 36, 43, 0.14)',
          }}
        >
          <div
            style={{
              width: '100%',
              height: `${spineProgress * 100}%`,
              borderRadius: 999,
              backgroundColor: EDITORIAL.ink,
            }}
          />
        </div>

        {events.map((ev, idx) => {
          const delay = wordRevealDelay(scene, idx, events.length, 3);
          const itemEnter = springIn(frame, fps, delay, 16);
          const tone = columnToneStyle(ev.tone);
          const threshold = idx / Math.max(1, events.length);
          const isReached = spineProgress >= threshold;

          return (
            <div
              key={`${ev.time_label}-${idx}`}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 14,
                paddingLeft: 4,
                opacity: itemEnter,
                transform: `translateX(${(1 - itemEnter) * 18}px)`,
              }}
            >
              {/* Timeline dot */}
              <div
                style={{
                  width: 28,
                  height: 28,
                  borderRadius: '50%',
                  backgroundColor: isReached ? tone.accent : EDITORIAL.white,
                  border: `3px solid ${EDITORIAL.ink}`,
                  boxShadow: isReached ? EDITORIAL.hardShadowSm : 'none',
                  color: isReached ? tone.badgeText : EDITORIAL.ink,
                  fontSize: 14,
                  fontWeight: 900,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0,
                  zIndex: 2,
                }}
              >
                {idx + 1}
              </div>

              {/* Event pill card */}
              <div
                style={{
                  flex: 1,
                  backgroundColor: EDITORIAL.white,
                  border: `2.5px solid ${EDITORIAL.ink}`,
                  borderRadius: 14,
                  padding: compact ? '8px 12px' : '10px 14px',
                  boxShadow: EDITORIAL.hardShadowSm,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  gap: 10,
                }}
              >
                <div style={{display: 'flex', flexDirection: 'column', gap: 2, flex: 1}}>
                  <span
                    style={{
                      color: EDITORIAL.ink,
                      fontSize: compact ? 18 : 21,
                      fontWeight: 800,
                      lineHeight: 1.18,
                    }}
                  >
                    {ev.title}
                  </span>
                  {ev.detail ? (
                    <span
                      style={{
                        color: EDITORIAL.mutedInk,
                        fontSize: compact ? 14 : 16,
                        fontWeight: 600,
                        lineHeight: 1.2,
                      }}
                    >
                      {ev.detail}
                    </span>
                  ) : null}
                </div>

                <span
                  style={{
                    padding: '4px 10px',
                    borderRadius: 8,
                    backgroundColor: tone.tint,
                    border: `2px solid ${EDITORIAL.ink}`,
                    color: EDITORIAL.ink,
                    fontSize: 13,
                    fontWeight: 900,
                    letterSpacing: 0.4,
                    whiteSpace: 'nowrap',
                  }}
                >
                  {ev.time_label}
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
