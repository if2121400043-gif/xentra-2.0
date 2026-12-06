import {useMemo} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';

import {EDITORIAL} from '../config/editorial';
import type {Scene, SubtitleStyle, Theme, WordTimestamp} from '../types/production';

interface KaraokeSubtitleProps {
  scene: Scene;
  subtitle: SubtitleStyle;
  theme: Theme;
}

const TRAILING_PUNCT_RE = /^[.,!?;:…\)\]}”’"']+$/;

/**
 * Defensively merge standalone trailing punctuation tokens onto the preceding
 * word so captions render "rel." and "dingin, ini" with zero extra gap.
 */
function mergePunctuationTokens(rawWords: readonly WordTimestamp[]): WordTimestamp[] {
  const merged: WordTimestamp[] = [];
  for (const token of rawWords) {
    const trimmed = token.word.trim();
    if (!trimmed) continue;
    if (merged.length > 0 && TRAILING_PUNCT_RE.test(trimmed)) {
      const prev = merged[merged.length - 1]!;
      merged[merged.length - 1] = {
        word: `${prev.word}${trimmed}`,
        start_ms: prev.start_ms,
        end_ms: Math.max(prev.end_ms, token.end_ms),
        start_frame: prev.start_frame,
        end_frame: Math.max(prev.end_frame, token.end_frame),
      };
    } else {
      merged.push({...token, word: trimmed});
    }
  }
  return merged;
}

export const KaraokeSubtitle = ({
  scene,
  subtitle,
}: KaraokeSubtitleProps) => {
  const frame = useCurrentFrame();
  const words = useMemo(() => mergePunctuationTokens(scene.words), [scene.words]);

  let activeIndex = 0;
  for (let index = 0; index < words.length; index += 1) {
    const word = words[index];
    if (word && frame >= word.start_frame) {
      activeIndex = index;
    }
  }

  const maxPerChunk = Math.max(3, Math.min(5, subtitle.max_words_per_line || 4));
  const chunkStart = Math.floor(activeIndex / maxPerChunk) * maxPerChunk;
  const visible = words.slice(chunkStart, chunkStart + maxPerChunk);
  const highlightBg = subtitle.active_color || EDITORIAL.gold;
  const sourceNote = scene.canvas.source_note?.trim();

  return (
    <AbsoluteFill style={{pointerEvents: 'none', zIndex: 45}}>
      <div
        style={{
          position: 'absolute',
          left: 38,
          right: 38,
          bottom: sourceNote ? 58 : Math.max(44, subtitle.bottom_offset || 52),
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 10,
        }}
      >
        <div
          style={{
            width: 'fit-content',
            minWidth: 260,
            maxWidth: 960,
            padding: '12px 24px',
            borderRadius: 999,
            backgroundColor: EDITORIAL.white,
            border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
            boxShadow: EDITORIAL.hardShadow,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            flexWrap: 'wrap',
            columnGap: 8,
            rowGap: 4,
          }}
        >
          {words.length === 0 ? (
            <span
              style={{
                color: EDITORIAL.ink,
                fontSize: Math.min(40, subtitle.font_size || 40),
                fontWeight: 800,
                lineHeight: 1.2,
                textAlign: 'center',
              }}
            >
              {scene.narration}
            </span>
          ) : (
            visible.map((word, index) => {
              const absoluteIndex = chunkStart + index;
              const active = absoluteIndex === activeIndex;
              return (
                <span
                  key={`${word.start_frame}-${index}-${word.word}`}
                  style={{
                    display: 'inline-block',
                    padding: active ? '2px 10px' : '2px 2px',
                    borderRadius: 10,
                    backgroundColor: active ? highlightBg : 'transparent',
                    color: EDITORIAL.ink,
                    fontSize: Math.min(40, subtitle.font_size || 40),
                    fontWeight: 800,
                    lineHeight: 1.15,
                    letterSpacing: -0.5,
                  }}
                >
                  {word.word}
                </span>
              );
            })
          )}
        </div>
      </div>

      {sourceNote ? (
        <div
          style={{
            position: 'absolute',
            left: 38,
            right: 38,
            bottom: 18,
            display: 'flex',
            justifyContent: 'center',
          }}
        >
          <div
            style={{
              color: EDITORIAL.ink,
              opacity: 0.72,
              fontSize: 15,
              fontWeight: 600,
              letterSpacing: 0.1,
              maxWidth: 980,
              overflow: 'hidden',
              whiteSpace: 'nowrap',
              textOverflow: 'ellipsis',
              textAlign: 'center',
            }}
          >
            Info: {sourceNote}
          </div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
