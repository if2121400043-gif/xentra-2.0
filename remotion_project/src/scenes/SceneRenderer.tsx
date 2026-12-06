import {DynamicSceneComposer} from './DynamicSceneComposer';
import type {SceneProps} from './types';

export const SceneRenderer = (props: SceneProps) => {
  return <DynamicSceneComposer {...props} />;
};
