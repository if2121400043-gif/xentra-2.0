import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';

import {ActionSceneStage} from '../components/canvas/ActionSceneStage';
import {EditorialChip} from '../components/canvas/EditorialCard';
import {PaperCanvas} from '../components/canvas/PaperCanvas';
import {SceneHeadline} from '../components/canvas/SceneHeadline';
import {TopicSceneArt} from '../components/canvas/TopicSceneArt';
import {VectorCharacter} from '../components/canvas/VectorCharacter';
import {InfographicCardRenderer} from '../components/infographics/InfographicCardRenderer';
import {EDITORIAL} from '../config/editorial';
import type {CharacterPose, SceneLayoutKind} from '../types/production';
import {springIn, wordRevealDelay} from '../utils/animation';
import type {SceneProps} from './types';

const LEGACY_LAYOUT_MAP: Record<string, SceneLayoutKind> = {
  hero_stage: 'hero_illustration',
  presenter_spotlight: 'character_reaction',
  infographic_focus: 'progressive_diagram',
  split_editorial: 'split_comparison',
  story_panel: 'stat_spotlight',
  quiz_stage: 'interactive_cta',
};

const LEGACY_POSE_MAP: Record<string, CharacterPose> = {
  panicked: 'surprised',
  showing_proof: 'pointing',
};

function resolveLayoutKind(raw: string): SceneLayoutKind {
  return LEGACY_LAYOUT_MAP[raw] ?? (raw as SceneLayoutKind);
}

function resolvePose(raw: string): CharacterPose {
  return LEGACY_POSE_MAP[raw] ?? (raw as CharacterPose);
}

const BeatBadge = ({text}: {text: string}) => (
  <div
    style={{
      alignSelf: 'center',
      padding: '6px 18px',
      borderRadius: 999,
      backgroundColor: EDITORIAL.white,
      border: `2.5px solid ${EDITORIAL.ink}`,
      boxShadow: EDITORIAL.hardShadowSm,
      color: EDITORIAL.blue,
      fontSize: 18,
      fontWeight: 900,
      letterSpacing: 0.8,
      textTransform: 'uppercase',
    }}
  >
    {text}
  </div>
);

export const DynamicSceneComposer = ({scene}: SceneProps) => {
  const localFrame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const globalFrame = scene.start_frame + localFrame;

  const layoutKind = resolveLayoutKind(scene.canvas.layout_mode);
  const pose = resolvePose(scene.canvas.presenter_pose);
  const actionScene = scene.canvas.action_scene || 'none';
  const primaryProp = scene.canvas.props[0];
  const secondaryProp = scene.canvas.props[1];

  const cardKind = scene.infographic.card_kind;
  const hasRealStat =
    Boolean(scene.stat.value?.trim()) || scene.stat.bars.length > 0;
  const cartoonFocus =
    actionScene !== 'none' &&
    layoutKind !== 'interactive_cta' &&
    (layoutKind === 'character_reaction' ||
      layoutKind === 'hero_illustration' ||
      (cardKind === 'stat_callout' && !hasRealStat));

  const showStage =
    actionScene !== 'none' ||
    pose !== 'none' ||
    Boolean(primaryProp) ||
    layoutKind !== 'progressive_diagram';

  // Lip-sync active while localFrame falls within a spoken word window
  const isSpeaking = scene.words.some(
    (w) => localFrame >= w.start_frame && localFrame <= w.end_frame + 1,
  );

  // Unified stage container: cartoon-first scenes give ActionSceneStage hero size,
  // while structured infographic cards sit cleanly in the upper wall zone.
  const upperStageStyle = {
    position: 'absolute' as const,
    top: 204,
    left: 40,
    right: 40,
    bottom: cartoonFocus ? 1050 : showStage ? 488 : 176,
    zIndex: 12,
    display: 'flex',
    flexDirection: 'column' as const,
    justifyContent: 'flex-start',
    gap: 14,
  };

  const floorStageStyle = {
    position: 'absolute' as const,
    left: cartoonFocus ? 28 : 44,
    right: cartoonFocus ? 28 : 44,
    bottom: scene.canvas.source_note?.trim() ? 186 : 168,
    height: cartoonFocus ? 760 : 450,
    zIndex: 14,
    display: 'flex',
    alignItems: 'flex-end',
    justifyContent: 'space-between',
    padding: '0 12px',
    pointerEvents: 'none' as const,
  };

  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <PaperCanvas
        tone={scene.canvas.tone}
        motif={scene.canvas.motif}
        showFloor={showStage}
      />

      {/* UPPER WALL ZONE */}
      <div style={upperStageStyle}>
        {cartoonFocus ? (
          <div
            style={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 12,
              paddingTop: 10,
            }}
          >
            {scene.headline !== scene.canvas.chapter_title ? (
              <BeatBadge text={scene.headline} />
            ) : null}
          </div>
        ) : (
          <>
            {layoutKind === 'hero_illustration' ? (
              <div
                style={{
                  flex: 1,
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: 16,
                }}
              >
                {scene.headline !== scene.canvas.chapter_title ? (
                  <BeatBadge text={scene.headline} />
                ) : (
                  <SceneHeadline scene={scene} align="center" maxWidth={920} compact />
                )}

                {primaryProp ? (
                  <TopicSceneArt prop={primaryProp} size={310} showLabel />
                ) : null}

                {scene.bullets.length > 0 ? (
                  <div
                    style={{
                      display: 'flex',
                      flexWrap: 'wrap',
                      justifyContent: 'center',
                      gap: 10,
                    }}
                  >
                    {scene.bullets.slice(0, 3).map((b, idx) => {
                      const chipDelay = wordRevealDelay(
                        scene,
                        idx,
                        Math.min(scene.bullets.length, 3),
                        4,
                      );
                      const chipEnter = springIn(localFrame, fps, chipDelay, 16);
                      return (
                        <div
                          key={`${b}-${idx}`}
                          style={{
                            opacity: chipEnter,
                            transform: `translateY(${(1 - chipEnter) * 14}px)`,
                          }}
                        >
                          <EditorialChip active={idx === 0} accent={EDITORIAL.gold}>
                            {b}
                          </EditorialChip>
                        </div>
                      );
                    })}
                  </div>
                ) : null}
              </div>
            ) : null}

            {layoutKind === 'character_reaction' ? (
              <div
                style={{
                  flex: 1,
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'center',
                  gap: 12,
                }}
              >
                <InfographicCardRenderer scene={scene} compact />
              </div>
            ) : null}

            {layoutKind === 'progressive_diagram' ? (
              <div
                style={{
                  flex: 1,
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'center',
                  gap: 12,
                }}
              >
                {scene.headline !== scene.canvas.chapter_title ? (
                  <BeatBadge text={scene.headline} />
                ) : null}
                <InfographicCardRenderer scene={scene} compact={pose !== 'none'} />
              </div>
            ) : null}

            {layoutKind === 'split_comparison' ? (
              <div
                style={{
                  flex: 1,
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'center',
                  gap: 12,
                }}
              >
                <InfographicCardRenderer scene={scene} compact />
              </div>
            ) : null}

            {layoutKind === 'stat_spotlight' ? (
              <div
                style={{
                  flex: 1,
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'center',
                  gap: 12,
                }}
              >
                <SceneHeadline scene={scene} compact />
                <InfographicCardRenderer scene={scene} compact />
              </div>
            ) : null}

            {layoutKind === 'interactive_cta' ? (
              <div
                style={{
                  flex: 1,
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'center',
                }}
              >
                <InfographicCardRenderer scene={scene} compact />
              </div>
            ) : null}
          </>
        )}
      </div>

      {/* GROUND STAGE ZONE: Action scene actors OR presenter + physical scene prop */}
      {showStage ? (
        actionScene !== 'none' && layoutKind !== 'interactive_cta' ? (
          <div style={floorStageStyle}>
            <ActionSceneStage
              action={actionScene}
              mood={primaryProp?.mood}
              speechBubble={scene.canvas.speech_bubble}
              isSpeaking={isSpeaking}
              expanded={cartoonFocus}
              globalFrame={globalFrame}
            />
          </div>
        ) : (
          <div
            style={{
              ...floorStageStyle,
              flexDirection:
                layoutKind === 'character_reaction' && scene.index % 2 === 1
                  ? 'row-reverse'
                  : 'row',
            }}
          >
            <div>
              {pose !== 'none' ? (
                <VectorCharacter
                  pose={
                    layoutKind === 'interactive_cta' && pose === 'neutral'
                      ? 'celebrating'
                      : pose
                  }
                  speechBubble={scene.canvas.speech_bubble}
                  height={layoutKind === 'character_reaction' ? 430 : 390}
                  flipHorizontal={
                    layoutKind === 'character_reaction' && scene.index % 2 === 1
                  }
                  isSpeaking={isSpeaking}
                  globalFrame={globalFrame}
                />
              ) : null}
            </div>

            {layoutKind === 'hero_illustration' ? (
              secondaryProp ? (
                <TopicSceneArt
                  prop={secondaryProp}
                  size={270}
                  showLabel
                  variant="stage"
                />
              ) : (
                <div style={{maxWidth: 440, marginBottom: 16}}>
                  <InfographicCardRenderer scene={scene} compact />
                </div>
              )
            ) : primaryProp ? (
              <TopicSceneArt
                prop={primaryProp}
                size={300}
                showLabel
                variant="stage"
              />
            ) : null}
          </div>
        )
      ) : null}
    </AbsoluteFill>
  );
};
