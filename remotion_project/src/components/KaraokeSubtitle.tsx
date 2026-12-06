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

  const maxPerChunk = Math.max(3, Math.min(7, subtitle.max_words_per_line || 6));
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
          bottom: Math.max(32, subtitle.bottom_offset || 56),
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 10,
        }}
      >
        <div
          style={{
            width: '100%',
            maxWidth: 1004,
            padding: '16px 26px',
            borderRadius: 999,
            backgroundColor: EDITORIAL.white,
            border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
            boxShadow: EDITORIAL.hardShadow,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            flexWrap: 'wrap',
            columnGap: 10,
            rowGap: 6,
          }}
        >
          {words.length === 0 ? (
            <span
              style={{
                color: EDITORIAL.ink,
                fontSize: subtitle.font_size || 42,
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
                    padding: active ? '4px 12px' : '4px 2px',
                    borderRadius: 12,
                    backgroundColor: active ? highlightBg : 'transparent',
                    border: active ? `2.5px solid ${EDITORIAL.ink}` : '2.5px solid transparent',
                    color: EDITORIAL.ink,
                    fontSize: subtitle.font_size || 42,
                    fontWeight: 800,
                    lineHeight: 1.15,
                    letterSpacing: -0.6,
                    transform: active ? 'translateY(-2px)' : 'none',
                  }}
                >
                  {word.word}
                </span>
              );
            })
          )}
        </div>

        {sourceNote ? (
          <div
            style={{
              padding: '4px 14px',
              borderRadius: 999,
              backgroundColor: EDITORIAL.cardCream,
              border: `2px solid ${EDITORIAL.ink}`,
              color: EDITORIAL.mutedInk,
              fontSize: 17,
              fontWeight: 700,
              letterSpacing: 0.2,
              maxWidth: 900,
              overflow: 'hidden',
              whiteSpace: 'nowrap',
              textOverflow: 'ellipsis',
            }}
          >
            Sumber: {sourceNote}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};
