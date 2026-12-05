import {AbsoluteFill, useCurrentFrame} from 'remotion';

import {textGlow, withAlpha} from '../config/theme';
import type {Scene, SubtitleStyle, Theme} from '../types/production';

interface KaraokeSubtitleProps {
  scene: Scene;
  subtitle: SubtitleStyle;
  theme: Theme;
}

const CLEAN_SHADOW =
  '0 4px 18px rgba(0,0,0,0.72), 0 2px 4px rgba(0,0,0,0.88)';

export const KaraokeSubtitle = ({
  scene,
  subtitle,
  theme,
}: KaraokeSubtitleProps) => {
  const frame = useCurrentFrame();
  const words = scene.words;

  let activeIndex = 0;
  for (let index = 0; index < words.length; index += 1) {
    const word = words[index];
    if (word && frame >= word.start_frame) {
      activeIndex = index;
    }
  }

  const chunkStart =
    Math.floor(activeIndex / subtitle.max_words_per_line) *
    subtitle.max_words_per_line;
  const visible = words.slice(
    chunkStart,
    chunkStart + subtitle.max_words_per_line,
  );
  const activeColor =
    subtitle.style === 'clean'
      ? subtitle.active_color
      : scene.accent_color || subtitle.active_color;

  if (subtitle.style === 'clean') {
    return (
      <AbsoluteFill style={{pointerEvents: 'none', zIndex: 30}}>
        <div
          style={{
            position: 'absolute',
            left: 54,
            right: 54,
            bottom: subtitle.bottom_offset,
            display: 'flex',
            justifyContent: 'center',
          }}
        >
          <div
            style={{
              maxWidth: 980,
              color: subtitle.inactive_color,
              fontSize: subtitle.font_size,
              fontWeight: 700,
              lineHeight: 1.16,
              letterSpacing: -1.1,
              textAlign: 'center',
              textShadow: CLEAN_SHADOW,
            }}
          >
            {words.length === 0
              ? scene.narration
              : visible.map((word, index) => {
                  const absoluteIndex = chunkStart + index;
                  const active = absoluteIndex === activeIndex;
                  const past = absoluteIndex < activeIndex;
                  return (
                    <span
                      key={`${word.start_frame}-${index}-${word.word}`}
                      style={{
                        display: 'inline-block',
                        margin: '0 8px',
                        color: active
                          ? activeColor
                          : past
                            ? withAlpha(subtitle.inactive_color, 0.58)
                            : subtitle.inactive_color,
                        transform: active ? 'translateY(-2px) scale(1.04)' : 'none',
                        textShadow: active
                          ? `0 0 26px ${withAlpha(activeColor, 0.42)}, ${CLEAN_SHADOW}`
                          : CLEAN_SHADOW,
                      }}
                    >
                      {word.word}
                    </span>
                  );
                })}
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  if (words.length === 0) {
    return (
      <AbsoluteFill style={{pointerEvents: 'none', zIndex: 30}}>
        <div
          style={{
            position: 'absolute',
            left: 56,
            right: 56,
            bottom: subtitle.bottom_offset,
            display: 'flex',
            justifyContent: 'center',
          }}
        >
          <div
            style={{
              maxWidth: 940,
              padding: '24px 34px',
              borderRadius: 28,
              background: subtitle.panel_color,
              border: `1px solid ${withAlpha(theme.text, 0.12)}`,
              color: subtitle.inactive_color,
              fontSize: subtitle.font_size,
              fontWeight: 800,
              lineHeight: 1.2,
              textAlign: 'center',
              WebkitTextStroke: `1.4px ${subtitle.stroke_color}`,
              paintOrder: 'stroke fill',
              backdropFilter: 'blur(18px)',
            }}
          >
            {scene.narration}
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill style={{pointerEvents: 'none', zIndex: 30}}>
      <div
        style={{
          position: 'absolute',
          left: 52,
          right: 52,
          bottom: subtitle.bottom_offset,
          display: 'flex',
          justifyContent: 'center',
        }}
      >
        <div
          style={{
            maxWidth: 960,
            padding: '22px 30px 24px',
            borderRadius: 30,
            background: subtitle.panel_color,
            border: `1px solid ${withAlpha(theme.text, 0.13)}`,
            boxShadow: `0 18px 60px ${withAlpha('#000000', 0.34)}, inset 0 1px 0 ${withAlpha(
              '#FFFFFF',
              0.08,
            )}`,
            backdropFilter: 'blur(20px)',
            textAlign: 'center',
          }}
        >
          <div
            style={{
              marginBottom: 10,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 8,
            }}
          >
            <div
              style={{
                width: 22,
                height: 3,
                borderRadius: 999,
                background: withAlpha(activeColor, 0.8),
              }}
            />
            <div
              style={{
                color: withAlpha(theme.muted, 0.9),
                fontSize: 12,
                fontWeight: 800,
                letterSpacing: 3.2,
              }}
            >
              NARASI
            </div>
            <div
              style={{
                width: 22,
                height: 3,
                borderRadius: 999,
                background: withAlpha(activeColor, 0.8),
              }}
            />
          </div>

          <div
            style={{
              color: subtitle.inactive_color,
              fontSize: subtitle.font_size,
              fontWeight: 800,
              lineHeight: 1.2,
              letterSpacing: -0.6,
              WebkitTextStroke: `1.3px ${subtitle.stroke_color}`,
              paintOrder: 'stroke fill',
            }}
          >
            {visible.map((word, index) => {
              const absoluteIndex = chunkStart + index;
              const active = absoluteIndex === activeIndex;
              const past = absoluteIndex < activeIndex;
              return (
                <span
                  key={`${word.start_frame}-${index}-${word.word}`}
                  style={{
                    display: 'inline-block',
                    margin: '0 7px',
                    color: active
                      ? activeColor
                      : past
                        ? withAlpha(subtitle.inactive_color, 0.62)
                        : subtitle.inactive_color,
                    transform: active ? 'translateY(-3px) scale(1.035)' : 'none',
                    textShadow: active
                      ? textGlow(activeColor, 0.62)
                      : `0 2px 8px ${withAlpha('#000000', 0.45)}`,
                  }}
                >
                  {word.word}
                </span>
              );
            })}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
