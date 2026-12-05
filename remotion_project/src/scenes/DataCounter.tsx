import {useCurrentFrame, useVideoConfig} from 'remotion';

import {IconBadge} from '../components/IconBadge';
import {textGlow, withAlpha} from '../config/theme';
import {enterOpacity, enterY, springIn} from '../utils/animation';
import {formatStat, parseStat} from '../utils/stat';
import type {SceneProps} from './types';

export const DataCounter = ({scene, theme}: SceneProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const accent = scene.accent_color || theme.accent;
  const enter = springIn(frame, fps, 0, 28);
  const parsed = parseStat(scene.stat.value || '0');
  const countProgress = springIn(frame, fps, 8, 56);
  const current = (parsed.number ?? 0) * countProgress;
  const displayValue = formatStat(parsed, current);

  return (
    <div
      style={{
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        gap: 30,
      }}
    >
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 24,
          opacity: enterOpacity(enter, 0.36),
          transform: `translateY(${enterY(enter, 34)}px)`,
        }}
      >
        <IconBadge icon={scene.icon} accent={accent} theme={theme} size={118} />
        <div style={{display: 'flex', flexDirection: 'column', gap: 8}}>
          <div
            style={{
              color: accent,
              fontSize: 14,
              fontWeight: 800,
              letterSpacing: 4.4,
            }}
          >
            ANGKA YANG BICARA
          </div>
          <div
            style={{
              color: theme.text,
              fontSize: 45,
              fontWeight: 800,
              lineHeight: 1.12,
              letterSpacing: -1.2,
            }}
          >
            {scene.headline}
          </div>
        </div>
      </div>

      <div
        style={{
          marginTop: 8,
          color: accent,
          fontSize: parsed.suffix.length > 5 ? 132 : 188,
          fontWeight: 800,
          lineHeight: 0.95,
          letterSpacing: -9,
          fontVariantNumeric: 'tabular-nums',
          textShadow: textGlow(accent, 0.42),
          opacity: enterOpacity(enter, 0.4),
          transform: `translateY(${enterY(enter, 50)}px) scale(${0.96 + enter * 0.04})`,
        }}
      >
        {displayValue}
      </div>

      <div
        style={{
          maxWidth: 880,
          color: theme.text,
          fontSize: 40,
          fontWeight: 700,
          lineHeight: 1.28,
          opacity: enterOpacity(enter, 0.4),
        }}
      >
        {scene.stat.label}
      </div>

      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          gap: 22,
          marginTop: 6,
          padding: '28px 30px',
          borderRadius: 30,
          border: `1px solid ${withAlpha(accent, 0.2)}`,
          background: `linear-gradient(145deg, ${withAlpha(
            theme.surface,
            0.82,
          )} 0%, ${withAlpha(theme.background, 0.56)} 100%)`,
          boxShadow: `0 24px 70px ${withAlpha('#000000', 0.28)}`,
          backdropFilter: 'blur(18px)',
        }}
      >
        {scene.stat.bars.map((bar, index) => {
          const progress = springIn(frame, fps, 18 + index * 7, 42);
          const width = Math.max(0, Math.min(100, bar.value)) * progress;
          const display = bar.display_value || `${Math.round(bar.value)}%`;
          return (
            <div
              key={`${bar.label}-${index}`}
              style={{
                display: 'flex',
                flexDirection: 'column',
                gap: 9,
                opacity: 0.35 + progress * 0.65,
              }}
            >
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'baseline',
                  color: withAlpha(theme.text, 0.84),
                  fontSize: 20,
                  fontWeight: 700,
                }}
              >
                <span>{bar.label}</span>
                <span style={{color: accent, fontVariantNumeric: 'tabular-nums'}}>
                  {display}
                </span>
              </div>
              <div
                style={{
                  height: 12,
                  borderRadius: 999,
                  background: withAlpha(theme.text, 0.1),
                  overflow: 'hidden',
                }}
              >
                <div
                  style={{
                    width: `${width}%`,
                    height: '100%',
                    borderRadius: 999,
                    background: `linear-gradient(90deg, ${withAlpha(
                      accent,
                      0.55,
                    )}, ${accent})`,
                    boxShadow: `0 0 18px ${withAlpha(accent, 0.55)}`,
                  }}
                />
              </div>
            </div>
          );
        })}
      </div>

      {scene.stat.caption ? (
        <div
          style={{
            color: withAlpha(theme.muted, 0.88),
            fontSize: 20,
            lineHeight: 1.35,
            opacity: enterOpacity(enter, 0.4),
          }}
        >
          {scene.stat.caption}
        </div>
      ) : null}
    </div>
  );
};
