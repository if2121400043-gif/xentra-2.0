import {AbsoluteFill, useCurrentFrame} from 'remotion';

import {withAlpha} from '../config/theme';
import type {ProductionBundle} from '../types/production';
import {findSceneAtFrame} from '../utils/text';

interface TopProgressHeaderProps {
  bundle: ProductionBundle;
}

export const TopProgressHeader = ({bundle}: TopProgressHeaderProps) => {
  const frame = useCurrentFrame();
  const scene = findSceneAtFrame(bundle, frame);
  const total = bundle.meta.total_duration_in_frames;
  const progress = Math.min(1, Math.max(0, frame / Math.max(1, total - 1)));
  const accent = scene.accent_color || bundle.theme.accent;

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
          top: 0,
          left: 0,
          right: 0,
          height: 6,
          background: withAlpha(bundle.theme.text, 0.08),
        }}
      >
        <div
          style={{
            width: `${progress * 100}%`,
            height: '100%',
            background: `linear-gradient(90deg, ${bundle.theme.primary}, ${accent}, ${bundle.theme.secondary})`,
            boxShadow: `0 0 18px ${withAlpha(accent, 0.6)}`,
          }}
        />
      </div>

      <div
        style={{
          position: 'absolute',
          top: 34,
          left: 56,
          right: 56,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
        }}
      >
        <div
          style={{
            color: withAlpha(bundle.theme.text, 0.72),
            fontSize: 18,
            fontWeight: 700,
            letterSpacing: 5,
            lineHeight: 1,
            textShadow: '0 2px 12px rgba(0,0,0,0.55)',
          }}
        >
          XENTRA
        </div>
        <div
          style={{
            color: withAlpha(bundle.theme.text, 0.62),
            fontSize: 14,
            fontWeight: 600,
            letterSpacing: 2.4,
            lineHeight: 1,
            fontVariantNumeric: 'tabular-nums',
            textShadow: '0 2px 10px rgba(0,0,0,0.55)',
          }}
        >
          {String(scene.index).padStart(2, '0')} /{' '}
          {String(bundle.meta.scene_count).padStart(2, '0')}
        </div>
      </div>
    </AbsoluteFill>
  );
};
