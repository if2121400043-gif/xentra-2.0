import type {ComponentType} from 'react';
import {Composition} from 'remotion';

import rawBundle from './production_bundle.json';
import {assertProductionBundle} from './types/production';
import type {ProductionBundle} from './types/production';
import {XentraVideo} from './Video';

assertProductionBundle(rawBundle);
const bundle: ProductionBundle = rawBundle;

export const RemotionRoot = () => {
  return (
    <Composition
      id={bundle.render.composition_id}
      component={
        XentraVideo as unknown as ComponentType<Record<string, unknown>>
      }
      durationInFrames={bundle.meta.total_duration_in_frames}
      fps={bundle.render.fps}
      width={bundle.render.width}
      height={bundle.render.height}
      defaultProps={{bundle}}
    />
  );
};
