import {ThreeCanvas} from '@remotion/three';
import {useMemo} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';

import type {ProductionBundle} from '../../types/production';
import {DioramaWorld} from './DioramaWorld';

interface DioramaStageProps {
  bundle: ProductionBundle;
}

export const DioramaStage = ({bundle}: DioramaStageProps) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const bufferScale = 0.5;
  const bufferWidth = Math.round(width * bufferScale);
  const bufferHeight = Math.round(height * bufferScale);
  const webglAvailable = useMemo(() => {
    if (typeof document === 'undefined') {
      return false;
    }
    try {
      const probe = document.createElement('canvas');
      const gl = (probe.getContext('webgl2') ??
        probe.getContext('webgl')) as WebGLRenderingContext | null;
      if (!gl) {
        return false;
      }
      gl.getExtension('WEBGL_lose_context')?.loseContext();
      return true;
    } catch {
      return false;
    }
  }, []);

  const active =
    bundle.scenes.find(
      (scene) =>
        frame >= scene.start_frame &&
        frame < scene.start_frame + scene.duration_in_frames,
    ) ?? bundle.scenes[0];

  // No WebGL: keep the 2D backdrop and all scene content as the fallback.
  if (!active || !webglAvailable) {
    return null;
  }

  const localFrame = frame - active.start_frame;

  return (
    <AbsoluteFill style={{backgroundColor: active.diorama.sky_color}}>
      <div
        style={{
          width: bufferWidth,
          height: bufferHeight,
          transform: `scale(${width / bufferWidth})`,
          transformOrigin: 'top left',
        }}
      >
        <ThreeCanvas
          width={bufferWidth}
          height={bufferHeight}
          style={{display: 'block'}}
          dpr={1}
          flat
          shadows={false}
          gl={{
            antialias: true,
            alpha: false,
            powerPreference: 'high-performance',
          }}
          camera={{
            fov: 46,
            near: 0.1,
            far: 140,
            position: [0, 4.7, 12.8],
          }}
        >
          <color attach="background" args={[active.diorama.sky_color]} />
          <DioramaWorld scene={active} frame={localFrame} theme={bundle.theme} />
        </ThreeCanvas>
      </div>

      <AbsoluteFill
        style={{
          pointerEvents: 'none',
          background: `linear-gradient(180deg, ${bundle.theme.background}40 0%, transparent 20%, transparent 60%, #040C1240 84%, #040C1273 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};
