import {useCurrentFrame, useVideoConfig} from 'remotion';

import {EDITORIAL} from '../../config/editorial';
import {springIn, wordRevealDelay} from '../../utils/animation';
import type {Scene} from '../../types/production';

interface CardProps {
  scene: Scene;
  compact?: boolean;
}

export const QuizCtaCard = ({scene, compact = false}: CardProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = springIn(frame, fps, 2, 20);

  const options =
    scene.cta.options.length > 0
      ? scene.cta.options
      : scene.cta.keywords.slice(0, 3).map((kw, idx) => ({
          key: (['A', 'B', 'C'] as const)[idx] ?? 'A',
          text: kw,
          highlight: idx === 0,
        }));

  return (
    <div
      style={{
        width: '100%',
        backgroundColor: EDITORIAL.cardCream,
        border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
        borderRadius: 24,
        padding: compact ? '18px 20px' : '24px 26px',
        boxShadow: EDITORIAL.hardShadow,
        display: 'flex',
        flexDirection: 'column',
        gap: 14,
        opacity: enter,
        transform: `translateY(${(1 - enter) * 24}px)`,
      }}
    >
      <div
        style={{
          alignSelf: 'flex-start',
          padding: '5px 14px',
          borderRadius: 999,
          backgroundColor: EDITORIAL.gold,
          border: `2.5px solid ${EDITORIAL.ink}`,
          color: EDITORIAL.ink,
          fontSize: 15,
          fontWeight: 900,
          letterSpacing: 2,
          textTransform: 'uppercase',
        }}
      >
        GILIRAN KAMU
      </div>

      <div
        style={{
          color: EDITORIAL.ink,
          fontSize: compact ? 24 : 30,
          fontWeight: 800,
          lineHeight: 1.2,
          letterSpacing: -0.5,
        }}
      >
        {scene.cta.question || scene.headline}
      </div>

      {options.length > 0 ? (
        <div style={{display: 'flex', flexDirection: 'column', gap: 10}}>
          {options.slice(0, 3).map((opt, idx) => {
            const visibleOpts = options.slice(0, 3);
            const optDelay = wordRevealDelay(scene, idx, visibleOpts.length, 6);
            const optEnter = springIn(frame, fps, optDelay, 16);
            return (
              <div
                key={`${opt.key}-${idx}`}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 12,
                  padding: compact ? '10px 14px' : '12px 16px',
                  borderRadius: 16,
                  backgroundColor: opt.highlight
                    ? '#E3F5EE'
                    : EDITORIAL.white,
                  border: `3px solid ${EDITORIAL.ink}`,
                  boxShadow: EDITORIAL.hardShadowSm,
                  opacity: optEnter,
                  transform: `translateX(${(1 - optEnter) * 20}px)`,
                }}
              >
                <span
                  style={{
                    width: 34,
                    height: 34,
                    borderRadius: '50%',
                    backgroundColor: opt.highlight
                      ? EDITORIAL.emerald
                      : EDITORIAL.blue,
                    border: `2.5px solid ${EDITORIAL.ink}`,
                    color: EDITORIAL.white,
                    fontSize: 18,
                    fontWeight: 900,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    flexShrink: 0,
                  }}
                >
                  {opt.key}
                </span>
                <span
                  style={{
                    color: EDITORIAL.ink,
                    fontSize: compact ? 19 : 22,
                    fontWeight: 700,
                    lineHeight: 1.2,
                  }}
                >
                  {opt.text}
                </span>
              </div>
            );
          })}
        </div>
      ) : null}

      {scene.cta.prompt ? (
        <div
          style={{
            color: EDITORIAL.mutedInk,
            fontSize: 18,
            fontWeight: 700,
            textAlign: 'center',
            paddingTop: 2,
          }}
        >
          {scene.cta.prompt}
        </div>
      ) : null}
    </div>
  );
};
