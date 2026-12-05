import {AbsoluteFill, useCurrentFrame} from 'remotion';

import {withAlpha} from '../config/theme';
import type {ProductionBundle} from '../types/production';
import {findSceneAtFrame, sceneTemplateLabel} from '../utils/text';

interface TopProgressHeaderProps {
  bundle: ProductionBundle;
}

export const TopProgressHeader = ({bundle}: TopProgressHeaderProps) => {
  const frame = useCurrentFrame();
  const scene = findSceneAtFrame(bundle, frame);
  const total = bundle.meta.total_duration_in_frames;
  const progress = Math.min(1, Math.max(0, frame / Math.max(1, total - 1)));
  const accent = scene.accent_color || bundle.theme.accent;
  const seconds = Math.floor(frame / bundle.render.fps);
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = seconds % 60;

  return (
    <AbsoluteFill
      style={{
        pointerEvents: 'none',
        zIndex: 40,
      }}
    >
      <div
        style={{
          position: 'absolute',
          top: 54,
          left: bundle.layout.side_padding,
          right: bundle.layout.side_padding,
        }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: 20,
          }}
        >
          <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
            <div
              style={{
                width: 18,
                height: 18,
                borderRadius: 6,
                background: `linear-gradient(135deg, ${accent}, ${bundle.theme.secondary})`,
                boxShadow: `0 0 24px ${withAlpha(accent, 0.8)}`,
                transform: `rotate(${45 + Math.sin(frame / 26) * 8}deg)`,
              }}
            />
            <div>
              <div
                style={{
                  fontSize: 27,
                  fontWeight: 800,
                  letterSpacing: 8,
                  lineHeight: 1,
                  color: bundle.theme.text,
                }}
              >
                XENTRA
              </div>
              <div
                style={{
                  marginTop: 7,
                  fontSize: 13,
                  fontWeight: 700,
                  letterSpacing: 4.5,
                  color: withAlpha(bundle.theme.muted, 0.9),
                }}
              >
                VIDEO-AS-CODE FACTORY
              </div>
            </div>
          </div>

          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 14,
            }}
          >
            <div
              style={{
                padding: '11px 16px',
                borderRadius: 999,
                border: `1px solid ${withAlpha(accent, 0.32)}`,
                background: withAlpha(bundle.theme.surface, 0.58),
                color: accent,
                fontSize: 15,
                fontWeight: 800,
                letterSpacing: 2.4,
                lineHeight: 1,
              }}
            >
              {sceneTemplateLabel(scene.scene_template)}
            </div>
            <div
              style={{
                padding: '11px 17px',
                borderRadius: 999,
                border: `1px solid ${withAlpha(bundle.theme.text, 0.12)}`,
                background: withAlpha(bundle.theme.surface, 0.58),
                color: bundle.theme.text,
                fontSize: 17,
                fontWeight: 800,
                letterSpacing: 1.6,
                lineHeight: 1,
              }}
            >
              {String(scene.index).padStart(2, '0')}
              <span style={{color: withAlpha(bundle.theme.muted, 0.75)}}>
                {' '}
                / {String(bundle.meta.scene_count).padStart(2, '0')}
              </span>
            </div>
          </div>
        </div>

        <div
          style={{
            marginTop: 22,
            display: 'flex',
            alignItems: 'center',
            gap: 14,
          }}
        >
          <div
            style={{
              flex: 1,
              height: 7,
              borderRadius: 999,
              background: withAlpha(bundle.theme.text, 0.11),
              overflow: 'hidden',
              boxShadow: `inset 0 1px 4px ${withAlpha('#000000', 0.35)}`,
            }}
          >
            <div
              style={{
                width: `${progress * 100}%`,
                height: '100%',
                borderRadius: 999,
                background: `linear-gradient(90deg, ${bundle.theme.primary}, ${accent}, ${bundle.theme.secondary})`,
                boxShadow: `0 0 20px ${withAlpha(accent, 0.7)}`,
              }}
            />
          </div>
          <div
            style={{
              width: 86,
              textAlign: 'right',
              color: withAlpha(bundle.theme.muted, 0.95),
              fontSize: 15,
              fontWeight: 700,
              fontVariantNumeric: 'tabular-nums',
            }}
          >
            {minutes}:{String(remainingSeconds).padStart(2, '0')}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
