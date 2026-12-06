import type {ColumnTone, ContextPropMood} from '../types/production';

/**
 * Flat 2D Editorial Vector Infographic design tokens.
 * Warm textured light paper, bold dark ink outlines, hard comic-editorial shadows,
 * and semantic accent colors — zero soft blur or neon glow.
 */
export const EDITORIAL = {
  canvasBg: '#EAECE8',
  ink: '#1E242B',
  mutedInk: '#545F6B',
  headerNavy: '#1D2B36',
  cardCream: '#FAF7F0',
  white: '#FFFFFF',
  emerald: '#1A9E75',
  coral: '#E05246',
  gold: '#F4B844',
  blue: '#3B78B8',
  outlineWidth: 3.5,
  hardShadow: '4px 4px 0px #1E242B',
  hardShadowLg: '6px 6px 0px #1E242B',
  hardShadowSm: '3px 3px 0px #1E242B',
} as const;

export interface ToneStyle {
  accent: string;
  tint: string;
  badgeText: string;
  symbol: '✓' | '✕' | '•' | '!';
}

export const columnToneStyle = (tone: ColumnTone): ToneStyle => {
  switch (tone) {
    case 'positive':
      return {
        accent: EDITORIAL.emerald,
        tint: '#E3F5EE',
        badgeText: '#FFFFFF',
        symbol: '✓',
      };
    case 'negative':
      return {
        accent: EDITORIAL.coral,
        tint: '#FCEAE8',
        badgeText: '#FFFFFF',
        symbol: '✕',
      };
    case 'warning':
      return {
        accent: EDITORIAL.gold,
        tint: '#FDF3DC',
        badgeText: EDITORIAL.ink,
        symbol: '!',
      };
    case 'neutral':
    default:
      return {
        accent: EDITORIAL.blue,
        tint: '#E6EFF9',
        badgeText: '#FFFFFF',
        symbol: '•',
      };
  }
};

export interface MoodColors {
  primary: string;
  secondary: string;
  tint: string;
  badgeBg: string;
  badgeText: string;
}

export const propMoodColors = (mood: ContextPropMood): MoodColors => {
  switch (mood) {
    case 'alert':
      return {
        primary: EDITORIAL.coral,
        secondary: EDITORIAL.gold,
        tint: '#FCEAE8',
        badgeBg: EDITORIAL.coral,
        badgeText: '#FFFFFF',
      };
    case 'success':
      return {
        primary: EDITORIAL.emerald,
        secondary: EDITORIAL.gold,
        tint: '#E3F5EE',
        badgeBg: EDITORIAL.emerald,
        badgeText: '#FFFFFF',
      };
    case 'normal':
    default:
      return {
        primary: EDITORIAL.blue,
        secondary: EDITORIAL.gold,
        tint: '#E6EFF9',
        badgeBg: EDITORIAL.blue,
        badgeText: '#FFFFFF',
      };
  }
};
