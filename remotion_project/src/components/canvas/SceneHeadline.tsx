import {useCurrentFrame, useVideoConfig} from 'remotion';

import {isHighlighted} from '../../config/canvas';
import {EDITORIAL} from '../../config/editorial';
import {highlighterSweep, springIn} from '../../utils/animation';
import type {Scene} from '../../types/production';

interface SceneHeadlineProps {
  scene: Scene;
  align?: 'left' | 'center';
  compact?: boolean;
  maxWidth?: number;
}

export const SceneHeadline = ({
  scene,
  align = 'left',
  compact = false,
  maxWidth,
}: SceneHeadlineProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const words = scene.headline.split(/\s+/).filter(Boolean);
  const baseSize = compact
    ? scene.headline.length > 48
      ? 36
      : 44
    : scene.headline.length > 52
      ? 48
      : scene.headline.length > 36
        ? 56
        : 64;

  const tokens = words.map((word, index) => ({
    word,
    index,
    highlighted: isHighlighted(word, scene.canvas.highlight_words),
  }));

  const groups: (typeof tokens)[] = [];
  for (const token of tokens) {
    const last = groups[groups.length - 1];
    if (last && last[0]?.highlighted === token.highlighted) {
      last.push(token);
    } else {
      groups.push([token]);
    }
  }

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        gap: compact ? 8 : 12,
        alignItems: align === 'center' ? 'center' : 'flex-start',
        maxWidth: maxWidth ?? 960,
      }}
    >
      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          rowGap: 6,
          justifyContent: align === 'center' ? 'center' : 'flex-start',
          color: EDITORIAL.ink,
          fontSize: baseSize,
          fontWeight: 900,
          lineHeight: 1.08,
          letterSpacing: -1.6,
        }}
      >
        {groups.map((group) => {
          const first = group[0];
          if (!first) return null;
          const highlighted = first.highlighted;
          const delay = 1 + first.index;
          const progress = springIn(frame, fps, delay, 16);
          const sweep = highlighterSweep(frame, fps, delay + 3);
          return (
            <span
              key={`group-${first.index}`}
              style={{
                position: 'relative',
                display: 'inline-flex',
                padding: highlighted ? '2px 12px 4px' : 0,
                marginRight: baseSize * 0.22,
                transform: `translateY(${(1 - progress) * 16}px)`,
                opacity: progress,
              }}
            >
              {highlighted ? (
                <span
                  style={{
                    position: 'absolute',
                    inset: 0,
                    borderRadius: 12,
                    backgroundColor: EDITORIAL.gold,
                    border: `3px solid ${EDITORIAL.ink}`,
                    boxShadow: EDITORIAL.hardShadowSm,
                    clipPath: `inset(0 ${(1 - sweep) * 100}% 0 0)`,
                    zIndex: 0,
                  }}
                />
              ) : null}
              {group.map((token, index) => (
                <span
                  key={`${token.word}-${token.index}`}
                  style={{
                    position: 'relative',
                    zIndex: 1,
                    display: 'inline-block',
                    marginRight:
                      index === group.length - 1 ? 0 : baseSize * 0.18,
                  }}
                >
                  {token.word}
                </span>
              ))}
            </span>
          );
        })}
      </div>

      {scene.subheadline ? (
        <div
          style={{
            maxWidth: 880,
            color: EDITORIAL.mutedInk,
            fontSize: compact ? 21 : 25,
            fontWeight: 700,
            lineHeight: 1.28,
            letterSpacing: -0.2,
            textAlign: align,
            opacity: springIn(frame, fps, 5, 16),
          }}
        >
          {scene.subheadline}
        </div>
      ) : null}
    </div>
  );
};
