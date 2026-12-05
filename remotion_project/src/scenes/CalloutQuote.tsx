import {useCurrentFrame, useVideoConfig} from 'remotion';

import {textGlow, withAlpha} from '../config/theme';
import {enterOpacity, enterY, springIn} from '../utils/animation';
import type {SceneProps} from './types';

export const CalloutQuote = ({scene, theme}: SceneProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const accent = scene.accent_color || theme.accent;
  const enter = springIn(frame, fps, 0, 30);
  const quote = scene.quote.text || scene.headline;
  const quoteSize = quote.length > 120 ? 48 : quote.length > 80 ? 54 : 62;

  return (
    <div
      style={{
        position: 'relative',
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        gap: 28,
      }}
    >
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 16,
          opacity: enterOpacity(enter, 0.4),
          transform: `translateY(${enterY(enter, 24)}px)`,
        }}
      >
        <div
          style={{
            width: 54,
            height: 6,
            borderRadius: 999,
            background: accent,
            boxShadow: `0 0 22px ${withAlpha(accent, 0.75)}`,
          }}
        />
        <div
          style={{
            color: accent,
            fontSize: 14,
            fontWeight: 800,
            letterSpacing: 4.4,
          }}
        >
          KUTIPAN
        </div>
      </div>

      <div
        style={{
          position: 'relative',
          padding: '38px 34px 32px',
          borderRadius: 34,
          border: `1px solid ${withAlpha(accent, 0.28)}`,
          background: `linear-gradient(150deg, ${withAlpha(
            accent,
            0.13,
          )} 0%, ${withAlpha(theme.surface, 0.84)} 44%, ${withAlpha(
            theme.background,
            0.7,
          )} 100%)`,
          boxShadow: `0 30px 90px ${withAlpha('#000000', 0.32)}, inset 0 1px 0 ${withAlpha(
            '#FFFFFF',
            0.1,
          )}`,
          backdropFilter: 'blur(18px)',
          opacity: enterOpacity(enter, 0.32),
          transform: `translateY(${enterY(enter, 44)}px) scale(${0.97 + enter * 0.03})`,
        }}
      >
        <div
          style={{
            position: 'absolute',
            left: 24,
            top: -34,
            color: withAlpha(accent, 0.85),
            fontSize: 150,
            lineHeight: 1,
            fontWeight: 800,
            textShadow: textGlow(accent, 0.4),
            transform: `scale(${0.8 + enter * 0.2})`,
          }}
        >
          “
        </div>

        <div
          style={{
            position: 'relative',
            color: theme.text,
            fontSize: quoteSize,
            fontWeight: 800,
            lineHeight: 1.2,
            letterSpacing: -1.6,
            textShadow: `0 8px 30px ${withAlpha('#000000', 0.35)}`,
          }}
        >
          {quote}
        </div>

        <div
          style={{
            marginTop: 26,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: 20,
          }}
        >
          <div
            style={{
              color: withAlpha(theme.muted, 0.95),
              fontSize: 21,
              fontWeight: 600,
              lineHeight: 1.3,
            }}
          >
            {scene.quote.attribution}
          </div>
          <div
            style={{
              flexShrink: 0,
              padding: '9px 15px',
              borderRadius: 999,
              border: `1px solid ${withAlpha(accent, 0.38)}`,
              background: withAlpha(accent, 0.12),
              color: accent,
              fontSize: 13,
              fontWeight: 800,
              letterSpacing: 2.6,
            }}
          >
            {scene.quote.stamp}
          </div>
        </div>
      </div>

      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 12,
          paddingLeft: 4,
          opacity: enterOpacity(enter, 0.3),
        }}
      >
        <div
          style={{
            width: 9,
            height: 9,
            borderRadius: '50%',
            background: accent,
            boxShadow: `0 0 18px ${withAlpha(accent, 0.8)}`,
          }}
        />
        <div
          style={{
            color: withAlpha(theme.muted, 0.9),
            fontSize: 14,
            fontWeight: 700,
            letterSpacing: 3.2,
          }}
        >
          CATAT INI
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          right: -40,
          bottom: -30,
          width: 300,
          height: 300,
          borderRadius: '50%',
          border: `1px solid ${withAlpha(accent, 0.14)}`,
          transform: `rotate(${frame * 0.18}deg)`,
          boxShadow: `inset 0 0 80px ${withAlpha(accent, 0.06)}`,
        }}
      />
    </div>
  );
};
