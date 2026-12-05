import type {ProductionBundle, Scene, SceneTemplate} from '../types/production';

export const chunkWords = (text: string, maxWords: number): string[] => {
  const words = text.split(/\s+/).filter(Boolean);
  if (words.length === 0) {
    return [''];
  }
  const lines: string[] = [];
  for (let index = 0; index < words.length; index += maxWords) {
    lines.push(words.slice(index, index + maxWords).join(' '));
  }
  return lines;
};

export const headlineSize = (text: string): number => {
  if (text.length > 42) {
    return 74;
  }
  if (text.length > 28) {
    return 88;
  }
  return 104;
};

export const sceneTemplateLabel = (template: SceneTemplate): string => {
  const labels: Record<SceneTemplate, string> = {
    hook_kinetic: 'PEMBUKA',
    hero_spotlight: 'SOROTAN',
    data_counter: 'DATA',
    split_compare: 'BANDINGKAN',
    process_flow: 'LANGKAH',
    callout_quote: 'KUTIPAN',
    discussion_cta: 'DISKUSI',
  };
  return labels[template];
};

export const findSceneAtFrame = (
  bundle: ProductionBundle,
  frame: number,
): Scene => {
  for (const scene of bundle.scenes) {
    if (
      frame >= scene.start_frame &&
      frame < scene.start_frame + scene.duration_in_frames
    ) {
      return scene;
    }
  }
  const last = bundle.scenes[bundle.scenes.length - 1];
  if (!last) {
    throw new Error('production bundle has no scenes');
  }
  return last;
};

export const initials = (text: string): string =>
  text
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((word) => word.charAt(0).toUpperCase())
    .join('');
