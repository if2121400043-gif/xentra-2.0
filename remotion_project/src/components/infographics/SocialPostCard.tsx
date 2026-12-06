import {useCurrentFrame, useVideoConfig} from 'remotion';

import {columnToneStyle, EDITORIAL} from '../../config/editorial';
import {springIn, stampSlam, wordRevealDelay} from '../../utils/animation';
import type {Scene} from '../../types/production';

interface CardProps {
  scene: Scene;
  compact?: boolean;
}

export const SocialPostCard = ({scene, compact = false}: CardProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const post = scene.infographic.social_post;
  const stampTone = columnToneStyle(post.stamp_tone || 'negative');
  const stampText = post.stamp_text || scene.quote.stamp || 'CEK FAKTA';

  const cardEnter = springIn(frame, fps, 1, 18);
  const stampDelay = Math.min(
    Math.max(16, Math.floor(scene.duration_in_frames * 0.44)),
    Math.max(16, scene.duration_in_frames - 18),
  );
  const slam = stampSlam(frame, fps, stampDelay);
  const noteEnter = springIn(frame, fps, stampDelay + 4, 16);
  const items = scene.infographic.progressive_items.slice(0, 3);

  return (
    <div
      style={{
        position: 'relative',
        width: '100%',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: 10,
        opacity: cardEnter,
        transform: `translateY(${(1 - cardEnter) * 20}px)`,
      }}
    >
      <div
        style={{
          position: 'relative',
          width: '100%',
          backgroundColor: EDITORIAL.cardCream,
          border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
          borderRadius: 22,
          padding: compact ? '16px 20px' : '22px 26px',
          boxShadow: EDITORIAL.hardShadow,
          display: 'flex',
          flexDirection: 'column',
          gap: 12,
        }}
      >
        {/* Social account header */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: 10,
          }}
        >
          <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
            <div
              style={{
                width: 34,
                height: 34,
                borderRadius: '50%',
                backgroundColor: EDITORIAL.headerNavy,
                border: `2.5px solid ${EDITORIAL.ink}`,
                color: EDITORIAL.gold,
                fontSize: 17,
                fontWeight: 900,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              @
            </div>
            <span
              style={{
                color: EDITORIAL.ink,
                fontSize: compact ? 18 : 21,
                fontWeight: 800,
              }}
            >
              {post.handle || '@info_publik'}
            </span>
          </div>

          <span
            style={{
              padding: '4px 12px',
              borderRadius: 999,
              backgroundColor: stampTone.accent,
              border: `2px solid ${EDITORIAL.ink}`,
              color: stampTone.badgeText,
              fontSize: 14,
              fontWeight: 900,
              letterSpacing: 1.2,
              textTransform: 'uppercase',
            }}
          >
            {post.tag || 'KABAR'}
          </span>
        </div>

        {/* Post body panel */}
        <div
          style={{
            backgroundColor: EDITORIAL.white,
            border: `2.5px solid ${EDITORIAL.ink}`,
            borderRadius: 16,
            padding: compact ? '14px 16px' : '18px 20px',
            color: EDITORIAL.ink,
            fontSize: compact ? 22 : 26,
            fontWeight: 800,
            lineHeight: 1.26,
            textAlign: 'center',
          }}
        >
          {post.body || scene.quote.text || scene.headline}
        </div>

        {/* Progressive metric / tag chips */}
        {items.length > 0 ? (
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              flexWrap: 'wrap',
              gap: 10,
            }}
          >
            {items.map((item, idx) => {
              const itemEnter = springIn(
                frame,
                fps,
                wordRevealDelay(scene, idx, items.length, 4),
                14,
              );
              return (
                <div
                  key={`${item}-${idx}`}
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: 6,
                    padding: '4px 12px',
                    borderRadius: 999,
                    backgroundColor: idx === 0 ? '#FDF3DC' : '#E6EFF9',
                    border: `2px solid ${EDITORIAL.ink}`,
                    color: EDITORIAL.ink,
                    fontSize: 15,
                    fontWeight: 800,
                    opacity: itemEnter,
                    transform: `translateY(${(1 - itemEnter) * 10}px)`,
                  }}
                >
                  <span
                    style={{
                      width: 8,
                      height: 8,
                      borderRadius: '50%',
                      backgroundColor: idx === 0 ? EDITORIAL.coral : EDITORIAL.blue,
                    }}
                  />
                  {item}
                </div>
              );
            })}
          </div>
        ) : null}

        {/* Slammed editorial stamp over post */}
        <div
          style={{
            position: 'absolute',
            left: '50%',
            top: '56%',
            marginLeft: -155,
            width: 310,
            padding: '8px 18px',
            borderRadius: 12,
            border: `4px solid ${stampTone.accent}`,
            backgroundColor: EDITORIAL.white,
            boxShadow: EDITORIAL.hardShadowSm,
            color: stampTone.accent,
            fontSize: compact ? 23 : 27,
            fontWeight: 900,
            letterSpacing: 1.8,
            textTransform: 'uppercase',
            textAlign: 'center',
            opacity: slam.opacity,
            transform: `rotate(${slam.rotationDeg}deg) scale(${slam.scale})`,
            zIndex: 5,
          }}
        >
          {stampText}
        </div>
      </div>

      {/* Beat 2 clarification pill under post */}
      {post.footnote ? (
        <div
          style={{
            padding: '7px 18px',
            borderRadius: 999,
            backgroundColor: EDITORIAL.headerNavy,
            border: `2.5px solid ${EDITORIAL.ink}`,
            boxShadow: EDITORIAL.hardShadowSm,
            color: EDITORIAL.white,
            fontSize: compact ? 17 : 19,
            fontWeight: 800,
            textAlign: 'center',
            opacity: noteEnter,
            transform: `translateY(${(1 - noteEnter) * 12}px)`,
          }}
        >
          {post.footnote}
        </div>
      ) : null}
    </div>
  );
};
