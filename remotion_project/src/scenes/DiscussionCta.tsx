import {useCurrentFrame, useVideoConfig} from 'remotion';

import {IconBadge} from '../components/IconBadge';
import {textGlow, withAlpha} from '../config/theme';
import {enterOpacity, enterY, pulse, springIn} from '../utils/animation';
import type {SceneProps} from './types';

export const DiscussionCta = ({scene, theme}: SceneProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const accent = scene.accent_color || theme.accent;
  const enter = springIn(frame, fps, 0, 32);
  const question = scene.cta.question || scene.headline;
  const questionSize = question.length > 64 ? 58 : question.length > 42 ? 66 : 74;

  return (
    <div
      style={{
        position: 'relative',
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        textAlign: 'center',
        gap: 28,
      }}
    >
      <div
        style={{
          position: 'relative',
          width: 300,
          height: 300,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          opacity: enterOpacity(enter, 0.4),
          transform: `scale(${0.9 + enter * 0.1})`,
        }}
      >
        <div
          style={{
            position: 'absolute',
            inset: 0,
            borderRadius: '50%',
            border: `1.5px solid ${withAlpha(accent, 0.3)}`,
            transform: `scale(${pulse(frame, 0.05)})`,
          }}
        />
        <div
          style={{
            position: 'absolute',
            inset: 34,
            borderRadius: '50%',
            border: `1px solid ${withAlpha(theme.secondary, 0.22)}`,
            transform: `rotate(${frame * 0.24}deg)`,
            borderTopColor: withAlpha(accent, 0.7),
          }}
        />
        <div
          style={{
            position: 'absolute',
            inset: 54,
            borderRadius: '50%',
            background: `radial-gradient(circle, ${withAlpha(
              accent,
              0.3,
            )} 0%, transparent 70%)`,
            filter: 'blur(16px)',
          }}
        />
        <IconBadge
          icon="MessageCircle"
          accent={accent}
          theme={theme}
          size={164}
        />
      </div>

      <div
        style={{
          color: accent,
          fontSize: 14,
          fontWeight: 800,
          letterSpacing: 5,
          opacity: enterOpacity(enter, 0.4),
        }}
      >
        GILIRAN KAMU
      </div>

      <div
        style={{
          maxWidth: 900,
          color: theme.text,
          fontSize: questionSize,
          fontWeight: 800,
          lineHeight: 1.12,
          letterSpacing: -2.4,
          textShadow: `0 10px 42px ${withAlpha('#000000', 0.46)}`,
          opacity: enterOpacity(enter, 0.34),
          transform: `translateY(${enterY(enter, 38)}px)`,
        }}
      >
        {question}
      </div>

      {scene.cta.prompt ? (
        <div
          style={{
            maxWidth: 760,
            color: withAlpha(theme.text, 0.74),
            fontSize: 31,
            fontWeight: 500,
            lineHeight: 1.36,
            opacity: enterOpacity(enter, 0.4),
          }}
        >
          {scene.cta.prompt}
        </div>
      ) : null}

      {scene.cta.keywords.length > 0 ? (
        <div
          style={{
            display: 'flex',
            flexWrap: 'wrap',
            justifyContent: 'center',
            gap: 10,
            opacity: enterOpacity(enter, 0.4),
            transform: `translateY(${enterY(enter, 22)}px)`,
          }}
        >
          {scene.cta.keywords.map((keyword, index) => (
            <div
              key={`${keyword}-${index}`}
              style={{
                padding: '10px 16px',
                borderRadius: 999,
                border: `1px solid ${withAlpha(accent, 0.3)}`,
                background: withAlpha(accent, 0.1),
                color: withAlpha(theme.text, 0.86),
                fontSize: 18,
                fontWeight: 700,
              }}
            >
              #{keyword.replace(/^#/, '')}
            </div>
          ))}
        </div>
      ) : null}

      <div
        style={{
          marginTop: 8,
          display: 'flex',
          alignItems: 'center',
          gap: 14,
          padding: '15px 22px',
          borderRadius: 999,
          border: `1px solid ${withAlpha(accent, 0.34)}`,
          background: withAlpha(accent, 0.1),
          color: accent,
          fontSize: 16,
          fontWeight: 800,
          letterSpacing: 2.6,
          boxShadow: `0 0 34px ${withAlpha(accent, 0.14)}`,
          opacity: enterOpacity(enter, 0.4),
        }}
      >
        <span style={{fontSize: 22, lineHeight: 1}}>↓</span>
        TULIS DI KOMENTAR
      </div>

      <div
        style={{
          position: 'absolute',
          left: '50%',
          bottom: 18,
          width: 240,
          height: 5,
          borderRadius: 999,
          transform: 'translateX(-50%)',
          background: `linear-gradient(90deg, transparent, ${accent}, transparent)`,
          boxShadow: textGlow(accent, 0.45),
          opacity: 0.6,
        }}
      />
    </div>
  );
};
