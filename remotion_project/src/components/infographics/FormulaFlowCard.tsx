import {Fragment} from 'react';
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

  const cardEnter = springIn(frame, fps, 1, 18);
  const resultTone = columnToneStyle(formula.result_tone || 'positive');
  const resultDelay = Math.min(
    Math.max(16, Math.floor(scene.duration_in_frames * 0.40)),
    Math.max(16, scene.duration_in_frames - 16),
  );
  const resultEnter = springIn(frame, fps, resultDelay, 16);
  const arrowDraw = lineDrawProgress(frame, fps, Math.max(4, resultDelay - 6));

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
          const visibleSteps = steps.slice(0, 3);
          const stepDelay = wordRevealDelay(scene, idx, visibleSteps.length, 3);
          const stepEnter = springIn(frame, fps, stepDelay, 16);
          const connectorDraw = lineDrawProgress(frame, fps, stepDelay + 4);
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
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    gap: 3,
                    flexShrink: 0,
                  }}
                >
                  <div
                    style={{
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
                      transform: `scale(${0.6 + 0.4 * connectorDraw})`,
                      opacity: connectorDraw,
                    }}
                  >
                    +
                  </div>
                  <svg width="24" height="10" viewBox="0 0 24 10">
                    <path
                      d="M2 5 H18 M14 1 L20 5 L14 9"
                      fill="none"
                      stroke={EDITORIAL.ink}
                      strokeWidth="2.5"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeDasharray={32}
                      strokeDashoffset={32 * (1 - connectorDraw)}
                    />
                  </svg>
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
        <svg width="28" height="28" viewBox="0 0 28 28">
          <path
            d="M14 2 V22 M7 16 L14 23 L21 16"
            fill="none"
            stroke={EDITORIAL.ink}
            strokeWidth="3.2"
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeDasharray={44}
            strokeDashoffset={44 * (1 - arrowDraw)}
          />
        </svg>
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
