import {AbsoluteFill, Sequence, useCurrentFrame} from 'remotion';

import {AudioMixer} from './components/AudioMixer';
import {ChapterHeader} from './components/canvas/ChapterHeader';
import {KaraokeSubtitle} from './components/KaraokeSubtitle';
import {SceneTransition} from './components/SceneTransition';
import {EDITORIAL} from './config/editorial';
import {FONT_FAMILY} from './config/font';
import {SceneRenderer} from './scenes/SceneRenderer';
import {findSceneAtFrame} from './utils/text';
import type {ProductionBundle} from './types/production';

interface XentraVideoProps {
  bundle: ProductionBundle;
}

export const XentraVideo = ({bundle}: XentraVideoProps) => {
  const globalFrame = useCurrentFrame();
  const activeScene = findSceneAtFrame(bundle, globalFrame);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: EDITORIAL.canvasBg,
        color: EDITORIAL.ink,
        fontFamily: FONT_FAMILY,
        overflow: 'hidden',
      }}
    >
      <AudioMixer bundle={bundle} />

      {bundle.scenes.map((scene) => (
        <Sequence
          key={scene.id}
          name={`${scene.id} · ${scene.canvas.layout_mode} · ${scene.infographic.card_kind}`}
          from={scene.start_frame}
          durationInFrames={scene.duration_in_frames}
        >
          <SceneTransition
            transitionIn={scene.transition_in}
            transitionOut={scene.transition_out}
            durationInFrames={scene.duration_in_frames}
            instantEnter={scene.index === 1}
          >
            <SceneRenderer
              scene={scene}
              theme={bundle.theme}
              layout={bundle.layout}
              sceneCount={bundle.meta.scene_count}
            />
          </SceneTransition>

          <KaraokeSubtitle
            scene={scene}
            subtitle={bundle.subtitle}
            theme={bundle.theme}
          />
        </Sequence>
      ))}

      {/* Persistent Top Chapter Header (only swaps text when chapter changes) */}
      <ChapterHeader
        scenes={bundle.scenes}
        activeScene={activeScene}
        globalFrame={globalFrame}
      />
    </AbsoluteFill>
  );
};
