import {useId} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';

import {canvasPalette, motifOpacity} from '../../config/canvas';
import {EDITORIAL} from '../../config/editorial';
import {withAlpha} from '../../config/theme';
import type {CanvasTone, Motif} from '../../types/production';

interface PaperCanvasProps {
  tone: CanvasTone;
  motif: Motif;
  showFloor?: boolean;
}

const MotifLayer = ({motif, ink}: {motif: Motif; ink: string}) => {
  const opacity = motifOpacity[motif];
  if (opacity === 0) {
    return null;
  }

  if (motif === 'dots') {
    return (
      <AbsoluteFill
        style={{
          opacity,
          backgroundImage: `radial-gradient(circle, ${withAlpha(ink, 0.4)} 2px, transparent 2.5px)`,
          backgroundSize: '40px 40px',
        }}
      />
    );
  }

  if (motif === 'grid') {
    return (
      <AbsoluteFill
        style={{
          opacity,
          backgroundImage: `linear-gradient(${withAlpha(ink, 0.16)} 1.5px, transparent 1.5px), linear-gradient(90deg, ${withAlpha(ink, 0.16)} 1.5px, transparent 1.5px)`,
          backgroundSize: '56px 56px',
        }}
      />
    );
  }

  if (motif === 'rings') {
    return (
      <AbsoluteFill style={{opacity}}>
        {[440, 680, 920].map((size, index) => (
          <div
            key={size}
            style={{
              position: 'absolute',
              width: size,
              height: size,
              borderRadius: '50%',
              border: `2px dashed ${withAlpha(ink, 0.22 - index * 0.04)}`,
              top: '44%',
              left: '50%',
              transform: 'translate(-50%, -50%)',
            }}
          />
        ))}
      </AbsoluteFill>
    );
  }

  if (motif === 'waves') {
    return (
      <AbsoluteFill style={{opacity}}>
        <svg
          viewBox="0 0 1080 420"
          preserveAspectRatio="none"
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            bottom: 180,
            width: '100%',
            height: 360,
          }}
        >
          {[0, 1, 2].map((index) => (
            <path
              key={index}
              d={`M0 ${150 + index * 78} C 220 ${60 + index * 78}, 380 ${
                250 + index * 62
              }, 560 ${150 + index * 78} S 900 ${40 + index * 80}, 1080 ${
                140 + index * 74
              }`}
              fill="none"
              stroke={withAlpha(ink, 0.18 - index * 0.03)}
              strokeWidth="3"
            />
          ))}
        </svg>
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill style={{opacity}}>
      <svg
        viewBox="0 0 1080 1080"
        style={{position: 'absolute', inset: 0, width: '100%', height: '100%'}}
      >
        {Array.from({length: 16}, (_, index) => {
          const angle = (index / 16) * Math.PI * 2;
          const inner = 180;
          const outer = index % 2 === 0 ? 520 : 400;
          return (
            <line
              key={index}
              x1={540 + Math.cos(angle) * inner}
              y1={500 + Math.sin(angle) * inner}
              x2={540 + Math.cos(angle) * outer}
              y2={500 + Math.sin(angle) * outer}
              stroke={withAlpha(ink, 0.16)}
              strokeWidth={4}
              strokeDasharray="12 10"
              strokeLinecap="round"
            />
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

export const PaperCanvas = ({
  tone,
  motif,
  showFloor = false,
}: PaperCanvasProps) => {
  const frame = useCurrentFrame();
  const palette = canvasPalette(tone);
  const drift = Math.sin(frame / 110) * 6;
  const rawId = useId();
  const grainId = `paper-grain-${rawId.replace(/[^a-zA-Z0-9_-]/g, '')}`;

  return (
    <AbsoluteFill style={{backgroundColor: palette.paper}}>
      <div
        style={{
          position: 'absolute',
          inset: -24,
          transform: `translate3d(${drift}px, ${-drift * 0.5}px, 0)`,
        }}
      >
        <MotifLayer motif={motif} ink={EDITORIAL.ink} />
      </div>

      {/* Persistent editorial floor stage separating wall canvas from ground */}
      {showFloor ? (
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            bottom: 0,
            height: 456,
            backgroundColor: '#B5BDC4',
            borderTop: `4px solid ${EDITORIAL.ink}`,
            pointerEvents: 'none',
          }}
        >
          <div
            style={{
              position: 'absolute',
              left: 0,
              right: 0,
              top: 0,
              height: 16,
              backgroundColor: 'rgba(30, 36, 43, 0.08)',
            }}
          />
        </div>
      ) : null}

      {/* Subtle SVG feTurbulence paper grain overlay (opacity: 0.04) */}
      <svg
        width="100%"
        height="100%"
        style={{
          position: 'absolute',
          inset: 0,
          opacity: 0.04,
          pointerEvents: 'none',
        }}
      >
        <filter id={grainId}>
          <feTurbulence
            type="fractalNoise"
            baseFrequency="0.82"
            numOctaves="3"
            stitchTiles="stitch"
          />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#${grainId})`} />
      </svg>
    </AbsoluteFill>
  );
};
