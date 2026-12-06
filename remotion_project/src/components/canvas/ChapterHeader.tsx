import {useVideoConfig} from 'remotion';

import {isHighlighted} from '../../config/canvas';
import {EDITORIAL} from '../../config/editorial';
import {withAlpha} from '../../config/theme';
import {springIn} from '../../utils/animation';
import type {Scene} from '../../types/production';

interface ChapterHeaderProps {
  scenes: Scene[];
  activeScene: Scene;
  globalFrame: number;
}

/**
 * Persistent top header banner rendered at the timeline root.
 * Only transitions its label when moving into a new sub-chapter rather than
 * flickering or resetting at every single sentence cut.
 */
export const ChapterHeader = ({
  scenes,
  activeScene,
  globalFrame,
}: ChapterHeaderProps) => {
  const {fps} = useVideoConfig();

  const kicker =
    activeScene.canvas.chapter_kicker ||
    `BAB ${String(activeScene.index).padStart(2, '0')}`;
  const title = activeScene.canvas.chapter_title || activeScene.headline;

  // Find the first scene in the contiguous chapter block matching title+kicker
  let chapterStartFrame = activeScene.start_frame;
  const activeIdx = scenes.findIndex((s) => s.index === activeScene.index);
  for (let i = activeIdx - 1; i >= 0; i -= 1) {
    const prev = scenes[i];
    if (!prev) break;
    const prevKicker =
      prev.canvas.chapter_kicker || `BAB ${String(prev.index).padStart(2, '0')}`;
    const prevTitle = prev.canvas.chapter_title || prev.headline;
    if (prevKicker === kicker && prevTitle === title) {
      chapterStartFrame = prev.start_frame;
    } else {
      break;
    }
  }

  const chapterLocalFrame = Math.max(0, globalFrame - chapterStartFrame);
  const textSwap =
    chapterStartFrame === 0 ? 1 : springIn(chapterLocalFrame, fps, 0, 18);

  const totalFrames = scenes.reduce(
    (sum, s) => sum + s.duration_in_frames,
    0,
  );
  const totalProgress = Math.min(
    1,
    Math.max(0, globalFrame / Math.max(1, totalFrames - 1)),
  );

  const titleWords = title.split(/\s+/).filter(Boolean);
  const highlights = activeScene.canvas.highlight_words;

  return (
    <div
      style={{
        position: 'absolute',
        top: 38,
        left: 40,
        right: 40,
        height: 146,
        borderRadius: 22,
        backgroundColor: EDITORIAL.headerNavy,
        border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
        boxShadow: EDITORIAL.hardShadow,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        padding: '16px 26px 18px',
        overflow: 'hidden',
        zIndex: 40,
      }}
    >
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          marginBottom: 6,
        }}
      >
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 8,
            opacity: textSwap,
            transform: `translateY(${(1 - textSwap) * 8}px)`,
          }}
        >
          <span
            style={{
              width: 10,
              height: 10,
              borderRadius: 3,
              backgroundColor: EDITORIAL.gold,
              border: `2px solid ${EDITORIAL.ink}`,
            }}
          />
          <span
            style={{
              color: EDITORIAL.gold,
              fontSize: 18,
              fontWeight: 800,
              letterSpacing: 3.2,
              textTransform: 'uppercase',
              lineHeight: 1,
            }}
          >
            {kicker}
          </span>
        </div>

        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 10,
          }}
        >
          <span
            style={{
              color: withAlpha('#FFFFFF', 0.65),
              fontSize: 14,
              fontWeight: 800,
              letterSpacing: 2.8,
              textTransform: 'uppercase',
            }}
          >
            XENTRA
          </span>
          <span
            style={{
              padding: '3px 10px',
              borderRadius: 8,
              backgroundColor: withAlpha('#FFFFFF', 0.12),
              color: '#FFFFFF',
              fontSize: 15,
              fontWeight: 700,
              fontVariantNumeric: 'tabular-nums',
            }}
          >
            {String(activeScene.index).padStart(2, '0')}/
            {String(scenes.length).padStart(2, '0')}
          </span>
        </div>
      </div>

      <div
        style={{
          color: '#FFFFFF',
          fontSize: title.length > 38 ? 29 : 34,
          fontWeight: 800,
          letterSpacing: -0.6,
          lineHeight: 1.15,
          overflow: 'hidden',
          whiteSpace: 'nowrap',
          textOverflow: 'ellipsis',
          opacity: textSwap,
          transform: `translateY(${(1 - textSwap) * 10}px)`,
        }}
      >
        {titleWords.map((word, idx) => {
          const hit = isHighlighted(word, highlights);
          return (
            <span
              key={`${word}-${idx}`}
              style={{
                color: hit ? EDITORIAL.gold : '#FFFFFF',
                marginRight: idx === titleWords.length - 1 ? 0 : 8,
              }}
            >
              {word}
            </span>
          );
        })}
      </div>

      {/* Persistent progress track along bottom of banner */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: 0,
          height: 6,
          backgroundColor: withAlpha('#FFFFFF', 0.14),
        }}
      >
        <div
          style={{
            width: `${totalProgress * 100}%`,
            height: '100%',
            backgroundColor: EDITORIAL.gold,
          }}
        />
      </div>
    </div>
  );
};
