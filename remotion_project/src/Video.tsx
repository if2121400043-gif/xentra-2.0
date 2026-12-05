import {AbsoluteFill, Sequence} from 'remotion';

import {AudioMixer} from './components/AudioMixer';
import {KaraokeSubtitle} from './components/KaraokeSubtitle';
import {SceneTransition} from './components/SceneTransition';
import {TopProgressHeader} from './components/TopProgressHeader';
import {DioramaStage} from './components/diorama/DioramaStage';
import {CartoonStage} from './cartoon/CartoonStage';
import {FONT_FAMILY} from './config/font';
import {withAlpha} from './config/theme';
import {SceneRenderer} from './scenes/SceneRenderer';
import type {ProductionBundle} from './types/production';

interface XentraVideoProps {
  bundle: ProductionBundle;
}

export const XentraVideo = ({bundle}: XentraVideoProps) => {
  return (
    <AbsoluteFill
      style={{
        backgroundColor: bundle.theme.background,
        color: bundle.theme.text,
        fontFamily: FONT_FAMILY,
        overflow: 'hidden',
      }}
    >
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at 50% 16%, ${withAlpha(
            bundle.theme.primary,
            0.14,
          )} 0%, transparent 42%), linear-gradient(165deg, ${bundle.theme.background} 0%, ${bundle.theme.gradient_start} 52%, ${bundle.theme.gradient_end} 100%)`,
        }}
      />

      <AudioMixer bundle={bundle} />

      {bundle.visual_mode === 'legacy_diorama' ? <DioramaStage bundle={bundle} /> : null}

      {bundle.scenes.map((scene) => (
        <Sequence
          key={scene.id}
          name={`${scene.id} · ${scene.scene_template}`}
          from={scene.start_frame}
          durationInFrames={scene.duration_in_frames}
        >
          <SceneTransition
            transitionIn={scene.transition_in}
            transitionOut={scene.transition_out}
            durationInFrames={scene.duration_in_frames}
            instantEnter={scene.index === 1}
          >
            <AbsoluteFill>
              {bundle.visual_mode === 'cartoon_2d' ? (
                <CartoonStage
                  profile={bundle.cartoon_character!}
                  style={bundle.cartoon_style}
                  visual={scene.cartoon_visual!}
                  theme={bundle.theme}
                />
              ) : null}
              <AbsoluteFill
                style={{
                  paddingTop: bundle.layout.safe_area_top + 86,
                  paddingBottom: bundle.layout.safe_area_bottom + 240,
                  paddingLeft: bundle.layout.side_padding,
                  paddingRight: bundle.layout.side_padding,
                }}
              >
              <SceneRenderer
                scene={scene}
                theme={bundle.theme}
                layout={bundle.layout}
              />
              </AbsoluteFill>
            </AbsoluteFill>
          </SceneTransition>

          <KaraokeSubtitle
            scene={scene}
            subtitle={bundle.subtitle}
            theme={bundle.theme}
          />
        </Sequence>
      ))}

      <TopProgressHeader bundle={bundle} />

      <AbsoluteFill
        style={{
          pointerEvents: 'none',
          background: `radial-gradient(circle at 50% 50%, transparent 58%, ${withAlpha(
            '#020617',
            0.3,
          )} 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};
