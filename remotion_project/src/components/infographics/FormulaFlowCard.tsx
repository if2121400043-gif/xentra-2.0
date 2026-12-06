import {Fragment} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';

import {columnToneStyle, EDITORIAL} from '../../config/editorial';
import {getIcon} from '../../config/icons';
import {springIn} from '../../utils/animation';
import type {Scene} from '../../types/production';

interface CardProps {
  scene: Scene;
  compact?: boolean;
}

export const FormulaFlowCard = ({scene, compact = false}: CardProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const formula = scene.infographic.formula;
  const steps =
    formula.steps.length > 0
      ? formula.steps
      : scene.process.steps.slice(0, 3).map((s, idx) => ({
          step_number: idx + 1,
          label: s.title,
          badge_text: s.description,
          icon: s.icon,
          tone: 'positive' as const,
        }));

  const cardEnter = springIn(frame, fps, 2, 20);
  const resultTone = columnToneStyle(formula.result_tone || 'positive');
  const resultDelay = Math.min(
    Math.max(30, Math.floor(scene.duration_in_frames * 0.55)),
    scene.duration_in_frames - 24,
  );
  const resultEnter = springIn(frame, fps, resultDelay, 18);

  return (
    <div
      style={{
        width: '100%',
        backgroundColor: EDITORIAL.cardCream,
        border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
        borderRadius: 24,
        padding: compact ? '18px 18px 20px' : '24px 24px 26px',
        boxShadow: EDITORIAL.hardShadow,
        display: 'flex',
        flexDirection: 'column',
        gap: 16,
        opacity: cardEnter,
        transform: `translateY(${(1 - cardEnter) * 24}px)`,
      }}
    >
      <div
        style={{
          display: 'flex',
          alignItems: 'stretch',
          justifyContent: 'center',
          gap: 8,
        }}
      >
        {steps.slice(0, 3).map((step, idx) => {
          const stepEnter = springIn(frame, fps, 6 + idx * 14, 18);
          const tone = columnToneStyle(step.tone);
          const Icon = getIcon(step.icon);
          return (
            <Fragment key={`${step.label}-${idx}`}>
              <div
                style={{
                  flex: 1,
                  backgroundColor: tone.tint,
                  border: `3px solid ${EDITORIAL.ink}`,
                  borderRadius: 18,
                  padding: compact ? '12px 10px' : '16px 14px',
                  boxShadow: EDITORIAL.hardShadowSm,
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  textAlign: 'center',
                  gap: 8,
                  opacity: stepEnter,
                  transform: `translateY(${(1 - stepEnter) * 18}px)`,
                }}
              >
                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: 6,
                  }}
                >
                  <span
                    style={{
                      width: 28,
                      height: 28,
                      borderRadius: 8,
                      backgroundColor: tone.accent,
                      border: `2.5px solid ${EDITORIAL.ink}`,
                      color: tone.badgeText,
                      fontSize: 16,
                      fontWeight: 900,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    {step.step_number}
                  </span>
                  <Icon size={22} color={EDITORIAL.ink} strokeWidth={2.5} />
                </div>

                <div
                  style={{
                    color: EDITORIAL.ink,
                    fontSize: compact ? 18 : 21,
                    fontWeight: 800,
                    lineHeight: 1.18,
                  }}
                >
                  {step.label}
                </div>

                {step.badge_text ? (
                  <div
                    style={{
                      color: EDITORIAL.mutedInk,
                      fontSize: compact ? 14 : 16,
                      fontWeight: 600,
                      lineHeight: 1.2,
                    }}
                  >
                    {step.badge_text}
                  </div>
                ) : null}
              </div>

              {idx < Math.min(steps.length, 3) - 1 ? (
                <div
                  style={{
                    alignSelf: 'center',
                    width: 34,
                    height: 34,
                    borderRadius: '50%',
                    backgroundColor: EDITORIAL.gold,
                    border: `2.5px solid ${EDITORIAL.ink}`,
                    color: EDITORIAL.ink,
                    fontSize: 22,
                    fontWeight: 900,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    flexShrink: 0,
                  }}
                >
                  +
                </div>
              ) : null}
            </Fragment>
          );
        })}
      </div>

      {/* Arrow & Result Badge */}
      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 8,
          opacity: resultEnter,
          transform: `translateY(${(1 - resultEnter) * 14}px)`,
        }}
      >
        <div
          style={{
            color: EDITORIAL.ink,
            fontSize: 24,
            fontWeight: 900,
            lineHeight: 1,
          }}
        >
          ↓
        </div>
        <div
          style={{
            width: '100%',
            padding: compact ? '12px 18px' : '14px 22px',
            borderRadius: 16,
            backgroundColor: resultTone.accent,
            border: `3px solid ${EDITORIAL.ink}`,
            boxShadow: EDITORIAL.hardShadowSm,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: 12,
          }}
        >
          <span
            style={{
              padding: '4px 10px',
              borderRadius: 8,
              backgroundColor: EDITORIAL.white,
              border: `2px solid ${EDITORIAL.ink}`,
              color: EDITORIAL.ink,
              fontSize: 15,
              fontWeight: 900,
              letterSpacing: 1.4,
              textTransform: 'uppercase',
            }}
          >
            {formula.result_label || 'HASIL'}
          </span>
          <span
            style={{
              color: resultTone.badgeText,
              fontSize: compact ? 20 : 24,
              fontWeight: 800,
              lineHeight: 1.2,
              flex: 1,
              textAlign: 'right',
            }}
          >
            {formula.result_value || scene.subheadline || scene.headline}
          </span>
        </div>
      </div>
    </div>
  );
};
