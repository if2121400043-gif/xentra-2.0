/**
 * Xentra Project 2.0 — TypeScript mirror of `src/xentra/schemas.py`.
 *
 * Rules:
 * - snake_case is intentional and must match the Python JSON exactly.
 * - Every field in the final bundle is required. Python's normalizer guarantees
 *   these values before the file is written, so Remotion never sees `undefined`.
 * - Enum values are declared once as runtime arrays and re-used as unions.
 */

export const FPS = 60;
export const WIDTH = 1080;
export const HEIGHT = 1920;

export const MIN_DURATION_SECONDS = 110;
export const MAX_DURATION_SECONDS = 120;
export const MIN_TOTAL_FRAMES = MIN_DURATION_SECONDS * FPS;
export const MAX_TOTAL_FRAMES = MAX_DURATION_SECONDS * FPS;

export const MIN_SCENES = 15;
export const MAX_SCENES = 18;
export const MIN_WORDS = 280;
export const MAX_WORDS = 310;
export const TARGET_WORDS = 295;

export const SCHEMA_VERSION = '2.0.0';
export const COMPOSITION_ID = 'XentraShort';

export const SCENE_TEMPLATES = [
  'hook_kinetic',
  'hero_spotlight',
  'data_counter',
  'split_compare',
  'process_flow',
  'callout_quote',
  'discussion_cta',
] as const;

export const TRANSITION_TYPES = [
  'cut',
  'fade',
  'slide_left',
  'slide_up',
  'wipe',
  'zoom',
] as const;

export const SFX_NAMES = ['whoosh', 'pop', 'ding', 'impact'] as const;

export const BGM_MOODS = [
  'curious',
  'energetic',
  'calm',
  'dramatic',
  'warm',
] as const;

export const BACKGROUND_VARIANTS = [
  'aurora',
  'grid',
  'orb',
  'particles',
  'waves',
  'nebula',
  'spotlight',
] as const;

export const DIORAMA_ENVIRONMENTS = [
  'room',
  'island',
  'ocean_surface',
  'ocean_floor',
  'datacenter',
  'space',
  'abstract',
  'mountain',
  'forest',
  'desert',
  'savanna',
  'city',
  'arctic',
  'laboratory',
] as const;

export const DIORAMA_CAMERAS = [
  'push_in',
  'orbit',
  'top_down',
  'macro',
  'pan_left',
  'pan_right',
  'rise',
  'static',
] as const;

export const DIORAMA_LIGHTING = [
  'day',
  'sunset',
  'underwater',
  'studio',
  'night',
] as const;

export const DIORAMA_GROUNDS = [
  'grass',
  'sand',
  'seabed',
  'concrete',
  'water',
  'none',
  'snow',
  'dirt',
  'rock',
  'wood',
] as const;

export const DIORAMA_PROP_KINDS = [
  'phone',
  'package',
  'package_stack',
  'router',
  'tower',
  'building',
  'cable',
  'repeater',
  'satellite',
  'clock',
  'server_rack',
  'pixel_grid',
  'tree',
  'palm',
  'rock',
  'sign',
  'boat',
  'anchor',
  'arrow',
  'data_packet',
  'number_card',
  'heart',
  'dna',
  'custom',
] as const;

export const PRIMITIVE_KINDS = [
  'box',
  'sphere',
  'cone',
  'cylinder',
  'torus',
  'capsule',
] as const;

export const ICON_NAMES = [
  'Activity',
  'AlarmClock',
  'Apple',
  'ArrowRight',
  'Atom',
  'Award',
  'Battery',
  'Bike',
  'BookOpen',
  'Brain',
  'Briefcase',
  'Calendar',
  'Camera',
  'Car',
  'CheckCircle2',
  'ChevronRight',
  'Clock',
  'Cloud',
  'Coffee',
  'Coins',
  'Compass',
  'Cpu',
  'CreditCard',
  'Droplets',
  'Dumbbell',
  'Egg',
  'Eye',
  'Flame',
  'FlaskConical',
  'Gauge',
  'Globe',
  'GraduationCap',
  'Heart',
  'HeartPulse',
  'Home',
  'Leaf',
  'Lightbulb',
  'MapPin',
  'MessageCircle',
  'Moon',
  'Music',
  'Package',
  'Pencil',
  'Phone',
  'Pill',
  'Plane',
  'Recycle',
  'Rocket',
  'Scale',
  'Search',
  'ShieldCheck',
  'ShoppingCart',
  'Smartphone',
  'Sparkles',
  'Sun',
  'Target',
  'Thermometer',
  'Timer',
  'TrendingUp',
  'Trophy',
  'Tv',
  'Users',
  'Wallet',
  'Wifi',
  'Wind',
  'Zap',
  'Bird',
  'Fish',
  'Bug',
  'PawPrint',
  'Turtle',
  'Snail',
  'Squirrel',
  'Rabbit',
  'TreePalm',
  'Mountain',
  'Waves',
  'Sprout',
  'Flower2',
  'Shell',
  'Feather',
  'LeafyGreen',
  'Wheat',
  'Droplet',
  'Snowflake',
  'CloudRain',
  'Sunrise',
  'MoonStar',
  'ThermometerSun',
  'Microscope',
  'Dna',
  'Bone',
  'Skull',
  'Stethoscope',
  'Syringe',
  'TestTube',
  'Beaker',
  'Radiation',
  'Orbit',
  'Telescope',
  'CircuitBoard',
  'Database',
  'Server',
  'Bot',
  'Utensils',
  'Beef',
  'CookingPot',
  'EggFried',
  'Pizza',
  'Candy',
  'Milk',
  'Carrot',
  'Cherry',
  'Grape',
  'Banana',
  'Drumstick',
  'Sandwich',
  'Salad',
  'Soup',
  'CakeSlice',
  'IceCreamBowl',
  'CupSoda',
  'Map',
  'Building2',
  'Landmark',
  'Ship',
  'Sailboat',
  'Tent',
  'AlertTriangle',
  'Info',
  'Hand',
  'Footprints',
] as const;

export type SceneTemplate = (typeof SCENE_TEMPLATES)[number];
export type TransitionType = (typeof TRANSITION_TYPES)[number];
export type SfxName = (typeof SFX_NAMES)[number];
export type BgmMood = (typeof BGM_MOODS)[number];
export type BackgroundVariant = (typeof BACKGROUND_VARIANTS)[number];
export type DioramaEnvironment = (typeof DIORAMA_ENVIRONMENTS)[number];
export type DioramaCamera = (typeof DIORAMA_CAMERAS)[number];
export type DioramaLighting = (typeof DIORAMA_LIGHTING)[number];
export type DioramaGround = (typeof DIORAMA_GROUNDS)[number];
export type DioramaPropKind = (typeof DIORAMA_PROP_KINDS)[number];
export type IconName = (typeof ICON_NAMES)[number];

export interface WordTimestamp {
  word: string;
  start_ms: number;
  end_ms: number;
  start_frame: number;
  end_frame: number;
}

export interface SceneSfxCue {
  name: SfxName;
  frame: number;
  volume: number;
}

export interface StatBar {
  label: string;
  value: number;
  display_value: string;
}

export interface StatBlock {
  value: string;
  label: string;
  caption: string;
  bars: StatBar[];
}

export interface ComparisonSide {
  label: string;
  title: string;
  points: string[];
}

export interface ComparisonBlock {
  left: ComparisonSide;
  right: ComparisonSide;
  verdict: string;
}

export interface ProcessStep {
  title: string;
  description: string;
  icon: IconName;
}

export interface ProcessBlock {
  steps: ProcessStep[];
}

export interface QuoteBlock {
  text: string;
  attribution: string;
  stamp: string;
}

export interface CtaBlock {
  question: string;
  prompt: string;
  keywords: string[];
}

export type PrimitiveKind = (typeof PRIMITIVE_KINDS)[number];

export interface PrimitiveShape {
  shape: PrimitiveKind;
  position: [number, number, number];
  scale: [number, number, number];
  rotation: [number, number, number];
  color: string;
  emissive: number;
}

export interface DioramaProp {
  kind: DioramaPropKind;
  object_id: string;
  x: number;
  y: number;
  z: number;
  scale: number;
  rotation_y: number;
  emphasis: boolean;
  primitives: PrimitiveShape[];
}

export interface DioramaConfig {
  environment: DioramaEnvironment;
  camera: DioramaCamera;
  lighting: DioramaLighting;
  ground: DioramaGround;
  fog: number;
  sky_color: string;
  ground_color: string;
  accent_color: string;
  props: DioramaProp[];
}


export const CHARACTER_ARCHETYPES = [
  'educator', 'researcher', 'clinician', 'field_explorer',
  'engineer', 'analyst', 'artisan',
] as const;
export type CharacterArchetype = (typeof CHARACTER_ARCHETYPES)[number];

export const CHARACTER_POSES = [
  'explaining', 'pointing_left', 'pointing_right', 'thinking',
  'surprised', 'walking', 'holding_prop', 'listening', 'celebrating',
] as const;
export type CharacterPose = (typeof CHARACTER_POSES)[number];

export const CHARACTER_EXPRESSIONS = [
  'neutral', 'curious', 'happy', 'concerned', 'surprised', 'focused',
] as const;
export type CharacterExpression = (typeof CHARACTER_EXPRESSIONS)[number];

export const CARTOON_ENVIRONMENTS = [
  'studio', 'classroom', 'laboratory', 'clinic', 'city',
  'forest', 'workshop', 'space', 'abstract',
] as const;

export const CARTOON_MOTION_PRESETS = [
  'idle', 'pop_in', 'float', 'point', 'wave', 'bounce',
] as const;

export interface CartoonCharacterProfile {
  archetype: CharacterArchetype;
  consistency_key: string;
  skin_color: string;
  hair_color: string;
  outfit_primary: string;
  outfit_secondary: string;
  accessory: 'none' | 'glasses' | 'lab_coat' | 'hat' | 'helmet' | 'scarf';
}

export interface CartoonStyle {
  style_id: 'premium_vector_explainer_v1';
  outline_color: string;
  outline_width: number;
  shadow_strength: number;
}

export interface CartoonSceneVisual {
  index: number;
  pose: CharacterPose;
  expression: CharacterExpression;
  environment: (typeof CARTOON_ENVIRONMENTS)[number];
  motion_preset: (typeof CARTOON_MOTION_PRESETS)[number];
  prop_label: string;
  context_anchor: string;
}

export interface Scene {
  id: string;
  index: number;
  scene_template: SceneTemplate;
  start_frame: number;
  duration_in_frames: number;
  narration: string;
  headline: string;
  subheadline: string;
  icon: IconName;
  accent_color: string;
  background_variant: BackgroundVariant;
  transition_in: TransitionType;
  transition_out: TransitionType;
  bullets: string[];
  stat: StatBlock;
  comparison: ComparisonBlock;
  process: ProcessBlock;
  quote: QuoteBlock;
  cta: CtaBlock;
  diorama: DioramaConfig;
  cartoon_visual: CartoonSceneVisual | null;
  sfx: SceneSfxCue[];
  words: WordTimestamp[];
}

export interface Theme {
  background: string;
  surface: string;
  primary: string;
  secondary: string;
  accent: string;
  text: string;
  muted: string;
  success: string;
  gradient_start: string;
  gradient_end: string;
  font_family: string;
}

export interface LayoutConfig {
  safe_area_top: number;
  safe_area_bottom: number;
  side_padding: number;
}

export interface SubtitleStyle {
  style: 'clean' | 'panel';
  active_color: string;
  inactive_color: string;
  stroke_color: string;
  panel_color: string;
  font_size: number;
  max_words_per_line: number;
  bottom_offset: number;
}

export interface AudioConfig {
  voiceover_src: string;
  voiceover_volume: number;
  bgm_src: string;
  bgm_volume: number;
  bgm_ducked_volume: number;
  duck_fade_frames: number;
  duration_ms: number;
}

export interface RenderConfig {
  composition_id: string;
  fps: 60;
  width: 1080;
  height: 1920;
  codec: 'h264';
  crf: number;
}

export interface BundleMeta {
  schema_version: '2.0.0';
  pipeline_version: string;
  topic: string;
  title: string;
  slug: string;
  language: 'id-ID';
  fps: 60;
  width: 1080;
  height: 1920;
  total_duration_in_frames: number;
  total_duration_seconds: number;
  scene_count: number;
  word_count: number;
  generated_at: string;
}

export interface PlatformMetadata {
  title: string;
  caption: string;
  hashtags: string[];
}

export interface SocialMetadata {
  youtube_shorts: PlatformMetadata;
  tiktok: PlatformMetadata;
  instagram_reels: PlatformMetadata;
  thumbnail_text: string;
  pinned_comment: string;
}

export interface ProductionBundle {
  meta: BundleMeta;
  render: RenderConfig;
  theme: Theme;
  layout: LayoutConfig;
  subtitle: SubtitleStyle;
  scenes: Scene[];
  visual_mode: 'legacy_diorama' | 'cartoon_2d';
  cartoon_character: CartoonCharacterProfile | null;
  cartoon_style: CartoonStyle;
  audio: AudioConfig;
  social: SocialMetadata;
}

/**
 * Small runtime guard for the few invariants that would otherwise crash
 * Remotion at frame 0. Python performs the exhaustive validation; this guard
 * turns a bad hand-edited JSON file into a clear error instead of `undefined`.
 */
export function assertProductionBundle(value: unknown): asserts value is ProductionBundle {
  if (typeof value !== 'object' || value === null) {
    throw new Error('production_bundle.json: root must be an object');
  }

  const bundle = value as Partial<ProductionBundle>;
  if (!bundle.meta || !bundle.render || !bundle.theme || !bundle.audio || !bundle.social) {
    throw new Error('production_bundle.json: missing meta/render/theme/audio/social');
  }
  if (bundle.visual_mode === 'cartoon_2d') {
    if (!bundle.cartoon_character || !bundle.cartoon_style) {
      throw new Error('production_bundle.json: cartoon_2d requires character and style');
    }
    if (!Array.isArray(bundle.scenes) || bundle.scenes.some((scene) => !scene.cartoon_visual || !Number.isInteger(scene.cartoon_visual.index) || scene.cartoon_visual.index !== scene.index)) {
      throw new Error('production_bundle.json: cartoon_2d requires cartoon_visual for every scene');
    }
  }
  if (!Array.isArray(bundle.scenes)) {
    throw new Error('production_bundle.json: scenes must be an array');
  }
  if (bundle.scenes.length < MIN_SCENES || bundle.scenes.length > MAX_SCENES) {
    throw new Error(
      `production_bundle.json: expected ${MIN_SCENES}-${MAX_SCENES} scenes, got ${bundle.scenes.length}`,
    );
  }
  if (bundle.meta.total_duration_in_frames !== bundle.scenes.reduce((sum, scene) => sum + scene.duration_in_frames, 0)) {
    throw new Error('production_bundle.json: scene durations do not match meta');
  }

  for (const scene of bundle.scenes) {
    if (!Array.isArray(scene.words) || !Array.isArray(scene.sfx)) {
      throw new Error(`production_bundle.json: ${scene.id} is missing words/sfx arrays`);
    }
    if (!scene.stat || !scene.comparison || !scene.process || !scene.quote || !scene.cta) {
      throw new Error(`production_bundle.json: ${scene.id} is missing a content block`);
    }
    if (!scene.diorama || !Array.isArray(scene.diorama.props)) {
      throw new Error(`production_bundle.json: ${scene.id} is missing its diorama`);
    }
  }
}
