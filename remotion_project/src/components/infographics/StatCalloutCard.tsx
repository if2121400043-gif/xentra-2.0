import {useCurrentFrame, useVideoConfig} from 'remotion';

import {columnToneStyle, EDITORIAL} from '../../config/editorial';
import {getIcon} from '../../config/icons';
import {springIn, wordRevealDelay} from '../../utils/animation';
import type {Scene} from '../../types/production';

interface CardProps {
  scene: Scene;
  compact?: boolean;
}

export const StatCalloutCard = ({scene, compact = false}: CardProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = springIn(frame, fps, 2, 22);
  const stat = scene.stat;
  const tone = columnToneStyle(stat.tone || 'neutral');
  const rawValue = stat.value?.trim() || '';
  const Icon = getIcon(scene.icon);

  if (!rawValue && stat.bars.length === 0) {
    if (scene.canvas.action_scene && scene.canvas.action_scene !== 'none') {
      return null;
    }
    return (
      <div
        style={{
          width: '100%',
          backgroundColor: EDITORIAL.cardCream,
          border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
          borderRadius: 22,
          padding: compact ? '16px 20px' : '22px 26px',
          boxShadow: EDITORIAL.hardShadow,
          display: 'flex',
          alignItems: 'center',
          gap: 14,
          opacity: enter,
          transform: `translateY(${(1 - enter) * 20}px)`,
        }}
      >
        <div
          style={{
            width: 52,
            height: 52,
            borderRadius: 14,
            backgroundColor: EDITORIAL.gold,
            border: `3px solid ${EDITORIAL.ink}`,
            boxShadow: EDITORIAL.hardShadowSm,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            flexShrink: 0,
          }}
        >
          <Icon size={28} color={EDITORIAL.ink} strokeWidth={2.5} />
        </div>
        <div style={{display: 'flex', flexDirection: 'column', gap: 3}}>
          <span
            style={{
              color: EDITORIAL.mutedInk,
              fontSize: 13,
              fontWeight: 800,
              letterSpacing: 1.8,
              textTransform: 'uppercase',
            }}
          >
            POIN KUNCI
          </span>
          <span
            style={{
              color: EDITORIAL.ink,
              fontSize: compact ? 20 : 24,
              fontWeight: 800,
              lineHeight: 1.2,
            }}
          >
            {scene.subheadline || scene.headline}
          </span>
        </div>
      </div>
    );
  }

  // Count-up animation when value starts with an integer/decimal
  const numMatch = /^([^\d.-]*)([\d.,]+)(.*)$/.exec(rawValue.trim());
  let displayValue = rawValue;
  if (numMatch) {
    const prefix = numMatch[1] ?? '';
    const numStr = (numMatch[2] ?? '').replace(/,/g, '');
    const suffix = numMatch[3] ?? '';
    const parsed = Number.parseFloat(numStr);
    if (!Number.isNaN(parsed)) {
      const countProgress = springIn(frame, fps, 3, 24);
      const current = parsed * countProgress;
      const decimals = numStr.includes('.') ? numStr.split('.')[1]!.length : 0;
      displayValue = `${prefix}${current.toFixed(decimals)}${suffix}`;
    }
  }

  const bars = stat.bars.slice(0, 3);
  const valueSize =
    rawValue.length > 10 ? (compact ? 48 : 58) : compact ? 68 : 88;

  return (
    <div
      style={{
        width: '100%',
        backgroundColor: EDITORIAL.cardCream,
        border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
        borderRadius: 24,
        padding: compact ? '18px 22px' : '24px 28px',
        boxShadow: EDITORIAL.hardShadow,
        opacity: enter,
        transform: `translateY(${(1 - enter) * 24}px)`,
      }}
    >
      <div
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: 8,
          padding: '4px 12px',
          borderRadius: 999,
          backgroundColor: tone.tint,
          border: `2.5px solid ${EDITORIAL.ink}`,
          color: EDITORIAL.ink,
          fontSize: 15,
          fontWeight: 800,
          letterSpacing: 1.8,
          textTransform: 'uppercase',
        }}
      >
        <span
          style={{
            width: 10,
            height: 10,
            borderRadius: '50%',
            backgroundColor: tone.accent,
            border: `2px solid ${EDITORIAL.ink}`,
          }}
        />
        DATA UTAMA
      </div>

      <div
        style={{
          marginTop: 10,
          color: tone.accent,
          WebkitTextStroke: `2.5px ${EDITORIAL.ink}`,
          fontSize: valueSize,
          fontWeight: 900,
          lineHeight: 1.0,
          letterSpacing: -2,
          fontVariantNumeric: 'tabular-nums',
        }}
      >
        {displayValue}
      </div>

      <div
        style={{
          marginTop: 8,
          color: EDITORIAL.ink,
          fontSize: compact ? 22 : 26,
          fontWeight: 800,
          lineHeight: 1.18,
        }}
      >
        {stat.label || scene.headline}
      </div>

      {stat.caption ? (
        <div
          style={{
            marginTop: 4,
            color: EDITORIAL.mutedInk,
            fontSize: compact ? 17 : 20,
            fontWeight: 600,
            lineHeight: 1.25,
          }}
        >
          {stat.caption}
        </div>
      ) : null}

      {bars.length > 0 ? (
        <div
          style={{
            display: 'flex',
            flexDirection: 'column',
            gap: 10,
            marginTop: 16,
          }}
        >
          {bars.map((bar, idx) => {
            const barDelay = wordRevealDelay(scene, idx, bars.length, 6);
            const barProgress = springIn(frame, fps, barDelay, 18);
            const widthPct = Math.max(5, Math.min(100, bar.value));
            return (
              <div
                key={`${bar.label}-${idx}`}
                style={{display: 'flex', flexDirection: 'column', gap: 4}}
              >
                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    color: EDITORIAL.ink,
                    fontSize: 17,
                    fontWeight: 700,
                  }}
                >
                  <span>{bar.label}</span>
                  <span>{bar.display_value || `${bar.value}%`}</span>
                </div>
                <div
                  style={{
                    height: 18,
                    borderRadius: 999,
                    backgroundColor: EDITORIAL.white,
                    border: `2.5px solid ${EDITORIAL.ink}`,
                    overflow: 'hidden',
                  }}
                >
                  <div
                    style={{
                      width: `${widthPct * barProgress}%`,
                      height: '100%',
                      backgroundColor: idx === 0 ? EDITORIAL.gold : tone.accent,
                      borderRight: `2.5px solid ${EDITORIAL.ink}`,
                    }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      ) : null}
    </div>
  );
};
