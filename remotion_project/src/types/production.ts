/**
 * Xentra Project 2.0 — TypeScript mirror of `src/xentra/schemas.py`.
 *
 * Rules:
 * - snake_case is intentional and must match the Python JSON exactly.
 * - Every field in the final bundle is required. Python's normalizer guarantees
 *   these values before the file is written, so Remotion never sees `undefined`.
 * - Enum values are declared once as runtime arrays and re-used as unions.
 */

export const FPS = 30;
export const WIDTH = 1080;
export const HEIGHT = 1920;

export const MIN_DURATION_SECONDS = 110;
export const MAX_DURATION_SECONDS = 120;
export const MIN_TOTAL_FRAMES = MIN_DURATION_SECONDS * FPS;
export const MAX_TOTAL_FRAMES = MAX_DURATION_SECONDS * FPS;

export const MIN_SCENES = 15;
export const MAX_SCENES = 18;
export const MIN_WORDS = 230;
export const MAX_WORDS = 265;
export const TARGET_WORDS = 248;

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

export const INFOGRAPHIC_CARD_KINDS = [
  'receipt_stamp',
  'number_grid',
  'two_column_compare',
  'formula_flow',
  'icon_columns',
  'stat_callout',
  'quiz_cta',
  'social_post',
  'mind_map',
  'timeline_flow',
] as const;

export const SCENE_LAYOUT_KINDS = [
  'hero_illustration',
  'character_reaction',
  'progressive_diagram',
  'split_comparison',
  'stat_spotlight',
  'interactive_cta',
] as const;

export const MOTION_BEATS = [
  'enter_reveal',
  'highlight_sweep',
  'step_stagger',
  'stamp_slam',
  'count_up',
  'line_draw',
] as const;

export const CHARACTER_POSES = [
  'none',
  'neutral',
  'explaining',
  'surprised',
  'confident',
  'pointing',
  'celebrating',
] as const;

export const ACTION_SCENE_KINDS = [
  'none',
  'handshake',
  'greeting_wave',
  'team_discussion',
  'working_desk',
  'teaching_board',
  'doctor_checkup',
  'cashier_payment',
  'phone_scrolling',
  'sleep_bed',
  'thinking_question',
  'walking_together',
  'eating_coffee',
  'reading_study',
  'exercising',
  'helping_hand',
  'listening_empathy',
  'conflict_debate',
  'celebrating_group',
] as const;

export const CONTEXT_PROP_MOODS = ['normal', 'alert', 'success'] as const;

export const COLUMN_TONES = [
  'positive',
  'negative',
  'neutral',
  'warning',
] as const;

export const CONTEXT_PROP_KINDS = [
  'custom',
  'coin_ledger',
  'network_nodes',
  'brain_sleep',
  'bed_night',
  'train_rail',
  'thermometer_heat',
  'battery_energy',
  'shield_lock',
  'chart_trend',
  'clock_timer',
  'document_receipt',
  'coffee_cup',
  'microscope_lab',
  'heart_pulse',
  'volcano_mountain',
  'sun_solar',
  'water_wave',
  'leaf_nature',
  'smartphone_chat',
  'lightbulb_idea',
  'scale_balance',
  'server_rack',
  'warning_alert',
  'compass_map',
  'rocket_launch',
  'globe_earth',
  'factory_gear',
  'magnifying_glass',
  'megaphone_voice',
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

export const CANVAS_TONES = [
  'paper',
  'cream',
  'mint',
  'sky',
  'sand',
  'blush',
  'sage',
] as const;

export const MOTIFS = [
  'none',
  'dots',
  'grid',
  'rings',
  'waves',
  'burst',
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
export type InfographicCardKind = (typeof INFOGRAPHIC_CARD_KINDS)[number];
export type SceneLayoutKind = (typeof SCENE_LAYOUT_KINDS)[number];
export type LayoutMode = SceneLayoutKind;
export type MotionBeat = (typeof MOTION_BEATS)[number];
export type CharacterPose = (typeof CHARACTER_POSES)[number];
export type PresenterPose = CharacterPose;
export type ActionSceneKind = (typeof ACTION_SCENE_KINDS)[number];
export type ContextPropMood = (typeof CONTEXT_PROP_MOODS)[number];
export type ColumnTone = (typeof COLUMN_TONES)[number];
export type ContextPropKind = (typeof CONTEXT_PROP_KINDS)[number];
export type TransitionType = (typeof TRANSITION_TYPES)[number];
export type SfxName = (typeof SFX_NAMES)[number];
export type BgmMood = (typeof BGM_MOODS)[number];
export type CanvasTone = (typeof CANVAS_TONES)[number];
export type Motif = (typeof MOTIFS)[number];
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
  tone: ColumnTone;
  bars: StatBar[];
}

export interface ComparisonColumn {
  label: string;
  title: string;
  tone: ColumnTone;
  points: string[];
}

export type ComparisonSide = ComparisonColumn;

export interface ComparisonBlock {
  left: ComparisonColumn;
  right: ComparisonColumn;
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

export interface QuizOption {
  key: 'A' | 'B' | 'C';
  text: string;
  highlight: boolean;
}

export interface CtaBlock {
  question: string;
  prompt: string;
  options: QuizOption[];
  keywords: string[];
}

export interface ReceiptRow {
  label: string;
  value: string;
  highlight: boolean;
}

export interface ReceiptBlock {
  title: string;
  rows: ReceiptRow[];
  total_label: string;
  total_value: string;
  stamp_text: string;
  stamp_tone: ColumnTone;
}

export interface NumberGridBlock {
  title: string;
  total: number;
  filled: number;
  columns: number;
  unit_label: string;
}

export interface FormulaStep {
  step_number: number;
  label: string;
  badge_text: string;
  icon: IconName;
  tone: ColumnTone;
}

export interface FormulaBlock {
  steps: FormulaStep[];
  result_label: string;
  result_value: string;
  result_tone: ColumnTone;
}

export interface IconColumnItem {
  title: string;
  subtitle: string;
  icon: IconName;
  tone: ColumnTone;
}

export interface IconColumnsBlock {
  columns: IconColumnItem[];
}

export interface SocialPostBlock {
  handle: string;
  tag: string;
  body: string;
  footnote: string;
  stamp_text: string;
  stamp_tone: ColumnTone;
}

export interface MindMapBranch {
  label: string;
  detail: string;
  icon: IconName;
  tone: ColumnTone;
}

export interface MindMapBlock {
  center_label: string;
  branches: MindMapBranch[];
}

export interface TimelineEvent {
  time_label: string;
  title: string;
  detail: string;
  tone: ColumnTone;
}

export interface TimelineBlock {
  events: TimelineEvent[];
}

export interface InfographicBlock {
  card_kind: InfographicCardKind;
  progressive_items: string[];
  receipt: ReceiptBlock;
  number_grid: NumberGridBlock;
  formula: FormulaBlock;
  icon_columns: IconColumnsBlock;
  social_post: SocialPostBlock;
  mind_map: MindMapBlock;
  timeline: TimelineBlock;
}

export interface VectorLayer {
  kind: 'rect' | 'circle' | 'ellipse' | 'polygon' | 'path' | 'line';
  fill: string;
  stroke: string;
  stroke_width: number;
  x: number;
  y: number;
  width: number;
  height: number;
  rx: number;
  cx: number;
  cy: number;
  r: number;
  ry: number;
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  points: string;
  d: string;
  rotation: number;
}

export interface VectorIllustrationSpec {
  object_id: string;
  label: string;
  prop_kind: ContextPropKind;
  mood: ContextPropMood;
  scale: number;
  rotation: number;
  emphasis: boolean;
  layers: VectorLayer[];
}

export type ContextProp = VectorIllustrationSpec;

export interface SceneCanvas {
  tone: CanvasTone;
  layout_mode: SceneLayoutKind;
  motion_beat: MotionBeat;
  chapter_kicker: string;
  chapter_title: string;
  highlight_words: string[];
  presenter_pose: CharacterPose;
  action_scene: ActionSceneKind;
  speech_bubble: string;
  motif: Motif;
  source_note: string;
  props: VectorIllustrationSpec[];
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
  transition_in: TransitionType;
  transition_out: TransitionType;
  bullets: string[];
  stat: StatBlock;
  comparison: ComparisonBlock;
  process: ProcessBlock;
  quote: QuoteBlock;
  cta: CtaBlock;
  infographic: InfographicBlock;
  canvas: SceneCanvas;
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
  danger: string;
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
  fps: 30;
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
  fps: 30;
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
  audio: AudioConfig;
  social: SocialMetadata;
}

export function assertProductionBundle(
  value: unknown,
): asserts value is ProductionBundle {
  if (typeof value !== 'object' || value === null) {
    throw new Error('production_bundle.json: root must be an object');
  }

  const bundle = value as Partial<ProductionBundle>;
  if (
    !bundle.meta ||
    !bundle.render ||
    !bundle.theme ||
    !bundle.audio ||
    !bundle.social
  ) {
    throw new Error('production_bundle.json: missing meta/render/theme/audio/social');
  }
  if (!Array.isArray(bundle.scenes)) {
    throw new Error('production_bundle.json: scenes must be an array');
  }
  if (bundle.scenes.length < MIN_SCENES || bundle.scenes.length > MAX_SCENES) {
    throw new Error(
      `production_bundle.json: expected ${MIN_SCENES}-${MAX_SCENES} scenes, got ${bundle.scenes.length}`,
    );
  }
  if (
    bundle.meta.total_duration_in_frames !==
    bundle.scenes.reduce((sum, scene) => sum + scene.duration_in_frames, 0)
  ) {
    throw new Error('production_bundle.json: scene durations do not match meta');
  }

  for (const scene of bundle.scenes) {
    if (!Array.isArray(scene.words) || !Array.isArray(scene.sfx)) {
      throw new Error(
        `production_bundle.json: ${scene.id} is missing words/sfx arrays`,
      );
    }
    if (
      !scene.stat ||
      !scene.comparison ||
      !scene.process ||
      !scene.quote ||
      !scene.cta ||
      !scene.infographic
    ) {
      throw new Error(
        `production_bundle.json: ${scene.id} is missing a content/infographic block`,
      );
    }
    if (!scene.canvas || !Array.isArray(scene.canvas.props)) {
      throw new Error(`production_bundle.json: ${scene.id} is missing its canvas`);
    }
  }
}
