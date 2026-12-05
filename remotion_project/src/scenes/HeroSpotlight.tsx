import {useCurrentFrame, useVideoConfig} from 'remotion';

import {IconBadge} from '../components/IconBadge';
import {textGlow, withAlpha} from '../config/theme';
import {enterOpacity, enterY, pulse, springIn} from '../utils/animation';
import type {SceneProps} from './types';

export const HeroSpotlight = ({scene, theme}: SceneProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const accent = scene.accent_color || theme.accent;
  const enter = springIn(frame, fps, 0, 30);
  const headlineScale = scene.headline.length > 34 ? 62 : 76;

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
        gap: 34,
      }}
    >
      <div
        style={{
          position: 'relative',
          width: 430,
          height: 430,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          opacity: enterOpacity(enter, 0.38),
          transform: `translateY(${enterY(enter, 42)}px) scale(${0.92 + enter * 0.08})`,
        }}
      >
        <div
          style={{
            position: 'absolute',
            inset: 6,
            borderRadius: '50%',
            background: `radial-gradient(circle, ${withAlpha(
              accent,
              0.38,
            )} 0%, ${withAlpha(accent, 0.08)} 48%, transparent 70%)`,
            filter: 'blur(18px)',
            transform: `scale(${pulse(frame, 0.045)})`,
          }}
        />
        <div
          style={{
            position: 'absolute',
            inset: 34,
            borderRadius: '50%',
            border: `1.5px solid ${withAlpha(accent, 0.36)}`,
            transform: `rotate(${frame * 0.32}deg)`,
            borderTopColor: withAlpha(accent, 0.82),
            borderRightColor: withAlpha(theme.secondary, 0.42),
          }}
        />
        <div
          style={{
            position: 'absolute',
            inset: 66,
            borderRadius: '50%',
            border: `1px dashed ${withAlpha(theme.text, 0.14)}`,
            transform: `rotate(${-frame * 0.22}deg)`,
          }}
        />
        <IconBadge icon={scene.icon} accent={accent} theme={theme} size={228} />
      </div>

      <div
        style={{
          color: withAlpha(theme.muted, 0.92),
          fontSize: 14,
          fontWeight: 800,
          letterSpacing: 5,
          opacity: enterOpacity(enter, 0.4),
        }}
      >
        SOROTAN
      </div>

      <div
        style={{
          maxWidth: 900,
          color: theme.text,
          fontSize: headlineScale,
          fontWeight: 800,
          lineHeight: 1.06,
          letterSpacing: -3,
          textShadow: `0 10px 44px ${withAlpha('#000000', 0.5)}`,
          opacity: enterOpacity(enter, 0.32),
          transform: `translateY(${enterY(enter, 46)}px)`,
        }}
      >
        {scene.headline}
      </div>

      {scene.subheadline ? (
        <div
          style={{
            maxWidth: 760,
            color: withAlpha(theme.text, 0.78),
            fontSize: 34,
            fontWeight: 500,
            lineHeight: 1.36,
            opacity: enterOpacity(enter, 0.4),
          }}
        >
          {scene.subheadline}
        </div>
      ) : null}

      {scene.bullets.length > 0 ? (
        <div
          style={{
            display: 'flex',
            flexWrap: 'wrap',
            justifyContent: 'center',
            gap: 12,
            opacity: enterOpacity(enter, 0.4),
            transform: `translateY(${enterY(enter, 22)}px)`,
          }}
        >
          {scene.bullets.map((bullet, index) => (
            <div
              key={`${bullet}-${index}`}
              style={{
                padding: '13px 20px',
                borderRadius: 999,
                border: `1px solid ${withAlpha(accent, 0.3)}`,
                background: withAlpha(accent, 0.09),
                color: withAlpha(theme.text, 0.9),
                fontSize: 21,
                fontWeight: 700,
                boxShadow: `0 8px 30px ${withAlpha('#000000', 0.2)}`,
              }}
            >
              {bullet}
            </div>
          ))}
        </div>
      ) : null}

      <div
        style={{
          position: 'absolute',
          left: '50%',
          bottom: 34,
          width: 210,
          height: 5,
          borderRadius: 999,
          transform: 'translateX(-50%)',
          background: `linear-gradient(90deg, transparent, ${accent}, transparent)`,
          boxShadow: textGlow(accent, 0.5),
          opacity: 0.65,
        }}
      />
    </div>
  );
};
