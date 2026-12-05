import {mixHex} from '../../config/theme';
import type {DioramaConfig, Theme} from '../../types/production';

export interface PropPalette {
  body: string;
  bodyDark: string;
  bodyLight: string;
  accent: string;
  gold: string;
  teal: string;
  foam: string;
  sand: string;
  cream: string;
  ink: string;
  leaf: string;
  trunk: string;
  metal: string;
  rock: string;
  terracotta: string;
  screen: string;
}

export const propPalette = (
  theme: Theme,
  diorama: DioramaConfig,
): PropPalette => ({
  body: theme.surface,
  bodyDark: mixHex(theme.surface, theme.background, 0.42),
  bodyLight: mixHex(theme.surface, theme.text, 0.18),
  accent: diorama.accent_color || theme.accent,
  gold: theme.accent,
  teal: theme.primary,
  foam: theme.secondary,
  sand: diorama.ground === 'sand' ? diorama.ground_color : '#D5CEC3',
  cream: '#EFE8DA',
  ink: '#171414',
  leaf: '#6E8B5A',
  trunk: '#8A6A4F',
  metal: '#9AA7AD',
  rock: '#8B8577',
  terracotta: '#B5533C',
  screen: '#BFE9F0',
});

export const clamp01 = (value: number): number =>
  Math.min(1, Math.max(0, value));

export const smoothstep = (value: number): number => {
  const amount = clamp01(value);
  return amount * amount * (3 - 2 * amount);
};

export const easeOutBack = (value: number): number => {
  const amount = clamp01(value);
  const c1 = 1.70158;
  const c3 = c1 + 1;
  return 1 + c3 * (amount - 1) ** 3 + c1 * (amount - 1) ** 2;
};

export const degrees = (value: number): number => (value * Math.PI) / 180;
