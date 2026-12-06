import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';

import {ContextPropIllustration} from '../components/canvas/ContextPropIllustration';
import {EditorialChip} from '../components/canvas/EditorialCard';
import {PaperCanvas} from '../components/canvas/PaperCanvas';
import {PresenterCharacter} from '../components/canvas/PresenterCharacter';
import {SceneHeadline} from '../components/canvas/SceneHeadline';
import {InfographicCardRenderer} from '../components/infographics/InfographicCardRenderer';
import {EDITORIAL} from '../config/editorial';
import {springIn} from '../utils/animation';
import type {SceneProps} from './types';

const FloorLine = () => (
  <div
    style={{
      position: 'absolute',
      left: 0,
      right: 0,
      bottom: 18,
      height: 4,
      borderRadius: 999,
      backgroundColor: EDITORIAL.ink,
    }}
  />
);

export const DynamicSceneComposer = ({scene}: SceneProps) => {
  const localFrame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const globalFrame = scene.start_frame + localFrame;

  const layoutMode = scene.canvas.layout_mode;
  const pose = scene.canvas.presenter_pose;
  const primaryProp = scene.canvas.props[0];
  const secondaryProp = scene.canvas.props[1];
  const enter = springIn(localFrame, fps, 0, 20);

  const stageStyle = {
    position: 'absolute' as const,
    top: 208,
    left: 40,
    right: 40,
    bottom: 214,
    zIndex: 10,
    display: 'flex',
    flexDirection: 'column' as const,
    justifyContent: 'space-between',
    gap: 18,
  };

  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <PaperCanvas tone={scene.canvas.tone} motif={scene.canvas.motif} />

      <div style={stageStyle}>
        {/* 1. HERO STAGE: Big kinetic headline + featured 2D prop + presenter anchor */}
        {layoutMode === 'hero_stage' ? (
          <>
            <div style={{paddingTop: 10}}>
              <SceneHeadline scene={scene} align="center" maxWidth={960} />
            </div>

            <div
              style={{
                flex: 1,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                gap: 20,
              }}
            >
              {primaryProp ? (
                <ContextPropIllustration
                  prop={primaryProp}
                  size={360}
                  showLabel
                />
              ) : null}

              {scene.bullets.length > 0 ? (
                <div
                  style={{
                    display: 'flex',
                    flexWrap: 'wrap',
                    justifyContent: 'center',
                    gap: 10,
                    opacity: enter,
                  }}
                >
                  {scene.bullets.slice(0, 3).map((b, idx) => (
                    <EditorialChip
                      key={`${b}-${idx}`}
                      active={idx === 0}
                      accent={EDITORIAL.gold}
                    >
                      {b}
                    </EditorialChip>
                  ))}
                </div>
              ) : null}
            </div>

            <div
              style={{
                position: 'relative',
                height: 360,
                display: 'flex',
                alignItems: 'flex-end',
                justifyContent: 'space-between',
                padding: '0 16px',
              }}
            >
              <FloorLine />
              <div style={{position: 'relative', zIndex: 2}}>
                <PresenterCharacter
                  pose={pose === 'none' ? 'explaining' : pose}
                  speechBubble={scene.canvas.speech_bubble}
                  height={340}
                  globalFrame={globalFrame}
                />
              </div>
              {secondaryProp ? (
                <div style={{position: 'relative', zIndex: 2, marginBottom: 22}}>
                  <ContextPropIllustration
                    prop={secondaryProp}
                    size={220}
                    showLabel
                  />
                </div>
              ) : (
                <div
                  style={{
                    position: 'relative',
                    zIndex: 2,
                    marginBottom: 42,
                    maxWidth: 440,
                  }}
                >
                  <InfographicCardRenderer scene={scene} compact />
                </div>
              )}
            </div>
          </>
        ) : null}

        {/* 2. SPLIT EDITORIAL: Infographic card top + Presenter & Context Prop on floor */}
        {layoutMode === 'split_editorial' ? (
          <>
            <div
              style={{
                flex: 1,
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'center',
                gap: 14,
              }}
            >
              <SceneHeadline scene={scene} compact />
              <InfographicCardRenderer scene={scene} compact />
            </div>

            <div
              style={{
                position: 'relative',
                height: 410,
                display: 'flex',
                alignItems: 'flex-end',
                justifyContent: 'space-between',
                padding: '0 18px',
              }}
            >
              <FloorLine />
              <div style={{position: 'relative', zIndex: 2}}>
                <PresenterCharacter
                  pose={pose === 'none' ? 'neutral' : pose}
                  speechBubble={scene.canvas.speech_bubble}
                  height={375}
                  globalFrame={globalFrame}
                />
              </div>
              {primaryProp ? (
                <div style={{position: 'relative', zIndex: 2, marginBottom: 24}}>
                  <ContextPropIllustration
                    prop={primaryProp}
                    size={295}
                    showLabel
                  />
                </div>
              ) : null}
            </div>
          </>
        ) : null}

        {/* 3. INFOGRAPHIC FOCUS: Dominant center diagram + corner context prop */}
        {layoutMode === 'infographic_focus' ? (
          <>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: 16,
              }}
            >
              <div style={{flex: 1}}>
                <SceneHeadline scene={scene} compact maxWidth={760} />
              </div>
              {primaryProp ? (
                <ContextPropIllustration
                  prop={primaryProp}
                  size={170}
                  showLabel={false}
                />
              ) : null}
            </div>

            <div
              style={{
                flex: 1,
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'center',
              }}
            >
              <InfographicCardRenderer scene={scene} />
            </div>

            {pose !== 'none' ? (
              <div
                style={{
                  position: 'relative',
                  height: 250,
                  display: 'flex',
                  alignItems: 'flex-end',
                  justifyContent: 'space-between',
                  padding: '0 16px',
                }}
              >
                <FloorLine />
                <div style={{position: 'relative', zIndex: 2}}>
                  <PresenterCharacter
                    pose={pose}
                    speechBubble={scene.canvas.speech_bubble}
                    height={238}
                    globalFrame={globalFrame}
                  />
                </div>
                {secondaryProp ? (
                  <div style={{position: 'relative', zIndex: 2, marginBottom: 16}}>
                    <ContextPropIllustration
                      prop={secondaryProp}
                      size={180}
                      showLabel={false}
                    />
                  </div>
                ) : null}
              </div>
            ) : null}
          </>
        ) : null}

        {/* 4. PRESENTER SPOTLIGHT: Big expressive presenter + reacting prop + compact card */}
        {layoutMode === 'presenter_spotlight' ? (
          <>
            <div style={{paddingTop: 6}}>
              <SceneHeadline scene={scene} compact />
            </div>

            <div style={{flex: 0.9, display: 'flex', alignItems: 'center'}}>
              <InfographicCardRenderer scene={scene} compact />
            </div>

            <div
              style={{
                position: 'relative',
                height: 490,
                display: 'flex',
                alignItems: 'flex-end',
                justifyContent: 'space-between',
                padding: '0 12px',
              }}
            >
              <FloorLine />
              <div style={{position: 'relative', zIndex: 2}}>
                <PresenterCharacter
                  pose={pose === 'none' ? 'panicked' : pose}
                  speechBubble={scene.canvas.speech_bubble}
                  height={455}
                  globalFrame={globalFrame}
                />
              </div>
              {primaryProp ? (
                <div style={{position: 'relative', zIndex: 2, marginBottom: 30}}>
                  <ContextPropIllustration
                    prop={primaryProp}
                    size={330}
                    showLabel
                  />
                </div>
              ) : null}
            </div>
          </>
        ) : null}

        {/* 5. STORY PANEL: Asymmetric magazine/comic editorial panel alternating left/right */}
        {layoutMode === 'story_panel' ? (
          <>
            <SceneHeadline scene={scene} />

            <div
              style={{
                flex: 1,
                display: 'flex',
                flexDirection: scene.index % 2 === 0 ? 'row-reverse' : 'row',
                gap: 18,
                alignItems: 'stretch',
              }}
            >
              <div
                style={{
                  flex: 1.35,
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'center',
                }}
              >
                <InfographicCardRenderer scene={scene} compact />
              </div>

              <div
                style={{
                  flex: 0.95,
                  position: 'relative',
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  justifyContent: 'flex-end',
                  gap: 18,
                }}
              >
                <FloorLine />
                {primaryProp ? (
                  <ContextPropIllustration
                    prop={primaryProp}
                    size={250}
                    showLabel
                  />
                ) : null}
                <div style={{position: 'relative', zIndex: 2}}>
                  <PresenterCharacter
                    pose={pose === 'none' ? 'confident' : pose}
                    speechBubble={scene.canvas.speech_bubble}
                    height={330}
                    flipHorizontal={scene.index % 2 === 0}
                    globalFrame={globalFrame}
                  />
                </div>
              </div>
            </div>
          </>
        ) : null}

        {/* 6. QUIZ STAGE: Closing interactive options + celebrating presenter */}
        {layoutMode === 'quiz_stage' ? (
          <>
            <div style={{flex: 1, display: 'flex', alignItems: 'center'}}>
              <InfographicCardRenderer scene={scene} />
            </div>

            <div
              style={{
                position: 'relative',
                height: 395,
                display: 'flex',
                alignItems: 'flex-end',
                justifyContent: 'space-between',
                padding: '0 18px',
              }}
            >
              <FloorLine />
              <div style={{position: 'relative', zIndex: 2}}>
                <PresenterCharacter
                  pose={pose === 'none' ? 'celebrating' : pose}
                  speechBubble={scene.canvas.speech_bubble}
                  height={365}
                  globalFrame={globalFrame}
                />
              </div>
              {primaryProp ? (
                <div style={{position: 'relative', zIndex: 2, marginBottom: 24}}>
                  <ContextPropIllustration
                    prop={primaryProp}
                    size={265}
                    showLabel
                  />
                </div>
              ) : null}
            </div>
          </>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};
