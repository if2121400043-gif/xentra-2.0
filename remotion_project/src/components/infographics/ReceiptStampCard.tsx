import {useCurrentFrame, useVideoConfig} from 'remotion';

import {columnToneStyle, EDITORIAL} from '../../config/editorial';
import {springIn} from '../../utils/animation';
import type {Scene} from '../../types/production';

interface CardProps {
  scene: Scene;
  compact?: boolean;
}

export const ReceiptStampCard = ({scene, compact = false}: CardProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const receipt = scene.infographic.receipt;
  const rows =
    receipt.rows.length > 0
      ? receipt.rows
      : [
          {
            label: scene.quote.text || scene.headline,
            value: '',
            highlight: true,
          },
        ];

  const stampTone = columnToneStyle(receipt.stamp_tone || 'negative');
  const stampText = receipt.stamp_text || scene.quote.stamp || 'TERCATAT';

  const cardEnter = springIn(frame, fps, 2, 20);
  const stampDelay = Math.min(
    Math.max(24, Math.floor(scene.duration_in_frames * 0.56)),
    scene.duration_in_frames - 24,
  );
  const stampEnter = springIn(frame, fps, stampDelay, 16);

  const visibleSteps = Math.max(
    1,
    Math.min(
      rows.length,
      Math.ceil(
        ((frame + 12) / Math.max(1, scene.duration_in_frames * 0.52)) *
          rows.length,
      ),
    ),
  );

  // Sawtooth jagged bottom path
  const teeth = 16;
  const toothW = 600 / teeth;
  let sawtooth = 'M0 0 L600 0 L600 14 ';
  for (let i = teeth - 1; i >= 0; i -= 1) {
    const midX = i * toothW + toothW / 2;
    const endX = i * toothW;
    sawtooth += `L${midX} 2 L${endX} 14 `;
  }
  sawtooth += 'Z';

  return (
    <div
      style={{
        position: 'relative',
        width: '100%',
        opacity: cardEnter,
        transform: `translateY(${(1 - cardEnter) * 24}px)`,
      }}
    >
      <div
        style={{
          backgroundColor: EDITORIAL.cardCream,
          border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
          borderBottom: 'none',
          borderRadius: '20px 20px 0 0',
          padding: compact ? '20px 24px 32px' : '26px 30px 36px',
          boxShadow: '4px 0px 0px #1E242B',
        }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            borderBottom: `3px dashed ${EDITORIAL.ink}`,
            paddingBottom: 12,
            marginBottom: 14,
          }}
        >
          <span
            style={{
              color: EDITORIAL.ink,
              fontSize: compact ? 22 : 26,
              fontWeight: 800,
              letterSpacing: -0.4,
            }}
          >
            {receipt.title || scene.headline}
          </span>
          <span
            style={{
              padding: '4px 10px',
              borderRadius: 8,
              backgroundColor: EDITORIAL.gold,
              border: `2.5px solid ${EDITORIAL.ink}`,
              color: EDITORIAL.ink,
              fontSize: 15,
              fontWeight: 800,
              letterSpacing: 1.5,
            }}
          >
            CATATAN
          </span>
        </div>

        <div style={{display: 'flex', flexDirection: 'column', gap: compact ? 10 : 14}}>
          {rows.slice(0, visibleSteps).map((row, idx) => {
            const rowEnter = springIn(frame, fps, 6 + idx * 14, 18);
            return (
              <div
                key={`${row.label}-${idx}`}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  gap: 14,
                  padding: row.highlight ? '8px 12px' : '2px 0',
                  borderRadius: 10,
                  backgroundColor: row.highlight ? stampTone.tint : 'transparent',
                  border: row.highlight
                    ? `2px solid ${EDITORIAL.ink}`
                    : 'none',
                  opacity: rowEnter,
                  transform: `translateX(${(1 - rowEnter) * 18}px)`,
                }}
              >
                <span
                  style={{
                    color: EDITORIAL.ink,
                    fontSize: compact ? 20 : 24,
                    fontWeight: row.highlight ? 800 : 600,
                    lineHeight: 1.25,
                    flex: 1,
                  }}
                >
                  {row.label}
                </span>
                {row.value ? (
                  <span
                    style={{
                      color: row.highlight ? stampTone.accent : EDITORIAL.ink,
                      fontSize: compact ? 20 : 24,
                      fontWeight: 800,
                      fontVariantNumeric: 'tabular-nums',
                      whiteSpace: 'nowrap',
                    }}
                  >
                    {row.value}
                  </span>
                ) : null}
              </div>
            );
          })}
        </div>

        {receipt.total_label || receipt.total_value ? (
          <div
            style={{
              marginTop: 14,
              paddingTop: 12,
              paddingRight: 175,
              borderTop: `3px solid ${EDITORIAL.ink}`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              gap: 12,
            }}
          >
            <span
              style={{
                color: EDITORIAL.mutedInk,
                fontSize: compact ? 18 : 20,
                fontWeight: 800,
                textTransform: 'uppercase',
                letterSpacing: 1.5,
              }}
            >
              {receipt.total_label}
            </span>
            <span
              style={{
                color: EDITORIAL.ink,
                fontSize: compact ? 22 : 26,
                fontWeight: 900,
              }}
            >
              {receipt.total_value}
            </span>
          </div>
        ) : null}
      </div>

      {/* Jagged receipt bottom edge */}
      <svg
        viewBox="0 0 600 18"
        preserveAspectRatio="none"
        style={{display: 'block', width: '100%', height: 18}}
      >
        <path
          d={sawtooth}
          fill={EDITORIAL.cardCream}
          stroke={EDITORIAL.ink}
          strokeWidth="3.5"
          strokeLinejoin="round"
        />
      </svg>

      {/* Bold angled editorial stamp */}
      <div
        style={{
          position: 'absolute',
          right: 24,
          bottom: 24,
          padding: '8px 20px',
          borderRadius: 12,
          border: `4px solid ${stampTone.accent}`,
          backgroundColor: EDITORIAL.white,
          boxShadow: EDITORIAL.hardShadowSm,
          color: stampTone.accent,
          fontSize: compact ? 24 : 30,
          fontWeight: 900,
          letterSpacing: 2.4,
          textTransform: 'uppercase',
          opacity: stampEnter,
          transform: `rotate(-10deg) scale(${1.4 - 0.4 * stampEnter})`,
          zIndex: 4,
        }}
      >
        {stampText}
      </div>
    </div>
  );
};
