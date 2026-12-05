import {evolvePath} from '@remotion/paths';
import {useCurrentFrame, useVideoConfig} from 'remotion';

import {IconBadge} from '../components/IconBadge';
import {withAlpha} from '../config/theme';
import {enterOpacity, enterY, springIn} from '../utils/animation';
import type {SceneProps} from './types';

const CONNECTOR_PATH =
  'M 46 4 C 46 22, 18 30, 46 44 C 74 58, 46 68, 46 82 C 46 90, 46 94, 46 98';

export const ProcessFlow = ({scene, theme}: SceneProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const accent = scene.accent_color || theme.accent;
  const enter = springIn(frame, fps, 0, 28);
  const lineProgress = springIn(frame, fps, 6, 52);
  const evolve = evolvePath(lineProgress, CONNECTOR_PATH);

  return (
    <div
      style={{
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        gap: 28,
      }}
    >
      <div
        style={{
          opacity: enterOpacity(enter, 0.36),
          transform: `translateY(${enterY(enter, 30)}px)`,
        }}
      >
        <div
          style={{
            color: accent,
            fontSize: 14,
            fontWeight: 800,
            letterSpacing: 4.4,
            marginBottom: 12,
          }}
        >
          LANGKAHNYA
        </div>
        <div
          style={{
            color: theme.text,
            fontSize: scene.headline.length > 32 ? 48 : 58,
            fontWeight: 800,
            lineHeight: 1.12,
            letterSpacing: -1.8,
          }}
        >
          {scene.headline}
        </div>
      </div>

      <div
        style={{
          position: 'relative',
          display: 'flex',
          flexDirection: 'column',
          gap: 18,
          paddingTop: 4,
        }}
      >
        <svg
          viewBox="0 0 100 100"
          preserveAspectRatio="none"
          style={{
            position: 'absolute',
            left: 0,
            top: 0,
            width: 100,
            height: '100%',
            overflow: 'visible',
            opacity: 0.8,
          }}
        >
          <path
            d={CONNECTOR_PATH}
            fill="none"
            stroke={withAlpha(accent, 0.18)}
            strokeWidth={2}
            vectorEffect="non-scaling-stroke"
          />
          <path
            d={CONNECTOR_PATH}
            fill="none"
            stroke={accent}
            strokeWidth={2.4}
            strokeLinecap="round"
            vectorEffect="non-scaling-stroke"
            {...evolve}
            style={{filter: `drop-shadow(0 0 8px ${withAlpha(accent, 0.7)})`}}
          />
        </svg>

        {scene.process.steps.map((step, index) => {
          const progress = springIn(frame, fps, 12 + index * 8, 32);
          return (
            <div
              key={`${step.title}-${index}`}
              style={{
                position: 'relative',
                display: 'flex',
                alignItems: 'flex-start',
                gap: 22,
                opacity: enterOpacity(progress, 0.3),
                transform: `translateX(${34 * (1 - progress)}px)`,
              }}
            >
              <div style={{position: 'relative'}}>
                <IconBadge
                  icon={step.icon}
                  accent={accent}
                  theme={theme}
                  size={92}
                />
                <div
                  style={{
                    position: 'absolute',
                    right: -7,
                    top: -7,
                    width: 27,
                    height: 27,
                    borderRadius: '50%',
                    background: accent,
                    color: '#020617',
                    fontSize: 13,
                    fontWeight: 800,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    boxShadow: `0 0 18px ${withAlpha(accent, 0.6)}`,
                  }}
                >
                  {index + 1}
                </div>
              </div>

              <div
                style={{
                  flex: 1,
                  minWidth: 0,
                  padding: '20px 24px',
                  borderRadius: 24,
                  border: `1px solid ${withAlpha(theme.text, 0.1)}`,
                  background: `linear-gradient(145deg, ${withAlpha(
                    theme.surface,
                    0.82,
                  )} 0%, ${withAlpha(theme.background, 0.6)} 100%)`,
                  boxShadow: `0 16px 44px ${withAlpha('#000000', 0.22)}`,
                  backdropFilter: 'blur(16px)',
                }}
              >
                <div
                  style={{
                    color: theme.text,
                    fontSize: 31,
                    fontWeight: 800,
                    lineHeight: 1.16,
                    letterSpacing: -0.6,
                  }}
                >
                  {step.title}
                </div>
                {step.description ? (
                  <div
                    style={{
                      marginTop: 7,
                      color: withAlpha(theme.muted, 0.94),
                      fontSize: 21,
                      fontWeight: 500,
                      lineHeight: 1.32,
                    }}
                  >
                    {step.description}
                  </div>
                ) : null}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
