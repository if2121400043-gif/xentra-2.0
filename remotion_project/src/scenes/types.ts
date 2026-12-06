import type {LayoutConfig, Scene, Theme} from '../types/production';

export interface SceneProps {
  scene: Scene;
  theme: Theme;
  layout: LayoutConfig;
  sceneCount: number;
}
