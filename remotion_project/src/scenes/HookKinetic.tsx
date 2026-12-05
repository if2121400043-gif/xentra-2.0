import {useCurrentFrame, useVideoConfig} from 'remotion';

import {IconBadge} from '../components/IconBadge';
import {withAlpha} from '../config/theme';
import {chunkWords} from '../utils/text';
import {enterOpacity, enterY, springIn} from '../utils/animation';
import type {SceneProps} from './types';

export const HookKinetic = ({scene, theme}: SceneProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const accent = scene.accent_color || theme.accent;
  const lines = chunkWords(scene.headline, 3);
  const intro = springIn(frame, fps, 0, 26);

  return (
    <div
      style={{
        position: 'relative',
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        gap: 30,
      }}
    >
      <div
        style={{
          position: 'absolute',
          right: -18,
          bottom: -110,
          fontSize: 420,
          lineHeight: 1,
          fontWeight: 800,
          letterSpacing: -28,
          color: withAlpha(theme.text, 0.035),
          pointerEvents: 'none',
        }}
      >
        {String(scene.index).padStart(2, '0')}
      </div>

      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 16,
          opacity: scene.index === 1 ? 1 : enterOpacity(intro, 0.4),
          transform: `translateY(${enterY(intro, 26)}px)`,
        }}
      >
        <div
          style={{
            width: 54,
            height: 6,
            borderRadius: 999,
            background: accent,
            boxShadow: `0 0 22px ${withAlpha(accent, 0.8)}`,
          }}
        />
        <div
          style={{
            color: accent,
            fontSize: 19,
            fontWeight: 800,
            letterSpacing: 5,
          }}
        >
          FAKTA {String(scene.index).padStart(2, '0')}
        </div>
      </div>

      <div style={{display: 'flex', flexDirection: 'column', gap: 4}}>
        {lines.map((line, index) => {
          const progress = springIn(frame, fps, index * 6, 26);
          const size = line.length > 22 ? 82 : line.length > 16 ? 94 : 108;
          return (
            <div
              key={`${line}-${index}`}
              style={{
                color: theme.text,
                fontSize: size,
                fontWeight: 800,
                lineHeight: 1.02,
                letterSpacing: -4.2,
                textShadow: `0 10px 40px ${withAlpha('#000000', 0.48)}`,
                opacity:
                  scene.index === 1 ? 1 : enterOpacity(progress, 0.34),
                transform: `translateY(${enterY(progress, 58)}px)`,
              }}
            >
              {line}
            </div>
          );
        })}
      </div>

      <div
        style={{
          height: 5,
          width: `${Math.min(100, 22 + intro * 78)}%`,
          maxWidth: 620,
          borderRadius: 999,
          background: `linear-gradient(90deg, ${accent}, ${withAlpha(
            theme.secondary,
            0.15,
          )})`,
          boxShadow: `0 0 28px ${withAlpha(accent, 0.55)}`,
          opacity: scene.index === 1 ? 1 : 0.35 + intro * 0.65,
        }}
      />

      <div
        style={{
          maxWidth: 820,
          color: withAlpha(theme.text, 0.82),
          fontSize: 37,
          fontWeight: 500,
          lineHeight: 1.35,
          opacity: enterOpacity(intro, 0.5),
          transform: `translateY(${enterY(intro, 30)}px)`,
        }}
      >
        {scene.subheadline}
      </div>

      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 24,
          marginTop: 8,
          opacity: enterOpacity(intro, 0.4),
          transform: `translateY(${enterY(intro, 24)}px)`,
        }}
      >
        <IconBadge icon={scene.icon} accent={accent} theme={theme} size={112} />
        <div style={{display: 'flex', flexDirection: 'column', gap: 12}}>
          <div
            style={{
              color: withAlpha(theme.muted, 0.9),
              fontSize: 13,
              fontWeight: 800,
              letterSpacing: 3.6,
            }}
          >
            YANG SERING TERLEWAT
          </div>
          <div style={{display: 'flex', flexWrap: 'wrap', gap: 10}}>
            {scene.bullets.map((bullet, index) => (
              <div
                key={`${bullet}-${index}`}
                style={{
                  padding: '10px 16px',
                  borderRadius: 999,
                  border: `1px solid ${withAlpha(accent, 0.3)}`,
                  background: withAlpha(accent, 0.09),
                  color: withAlpha(theme.text, 0.88),
                  fontSize: 19,
                  fontWeight: 700,
                }}
              >
                {bullet}
              </div>
            ))}
          </div>
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          right: 12,
          top: 12,
          width: 190,
          height: 190,
          borderRadius: '50%',
          border: `1px solid ${withAlpha(accent, 0.18)}`,
          boxShadow: `inset 0 0 60px ${withAlpha(accent, 0.08)}`,
          opacity: 0.8,
          transform: `rotate(${frame * 0.25}deg)`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          right: 58,
          top: 58,
          width: 96,
          height: 96,
          borderRadius: '50%',
          background: `radial-gradient(circle, ${withAlpha(
            accent,
            0.24,
          )} 0%, transparent 70%)`,
          filter: 'blur(4px)',
        }}
      />
    </div>
  );
};
