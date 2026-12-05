import type {Scene, Theme} from '../types/production';

export const clamp = (value: number, min: number, max: number): number =>
  Math.min(max, Math.max(min, value));

export const lerp = (from: number, to: number, progress: number): number =>
  from + (to - from) * clamp(progress, 0, 1);

export const sceneProgress = (frame: number, durationInFrames: number): number =>
  clamp(frame / Math.max(1, durationInFrames - 1), 0, 1);

interface Rgb {
  r: number;
  g: number;
  b: number;
}

export const hexToRgb = (hex: string): Rgb => {
  const value = hex.replace('#', '');
  return {
    r: Number.parseInt(value.slice(0, 2), 16),
    g: Number.parseInt(value.slice(2, 4), 16),
    b: Number.parseInt(value.slice(4, 6), 16),
  };
};

export const withAlpha = (hex: string, alpha: number): string => {
  const {r, g, b} = hexToRgb(hex);
  return `rgba(${r}, ${g}, ${b}, ${clamp(alpha, 0, 1)})`;
};

export const mixHex = (from: string, to: string, progress: number): string => {
  const a = hexToRgb(from);
  const b = hexToRgb(to);
  const amount = clamp(progress, 0, 1);
  const channel = (start: number, end: number): string =>
    Math.round(lerp(start, end, amount))
      .toString(16)
      .padStart(2, '0');
  return `#${channel(a.r, b.r)}${channel(a.g, b.g)}${channel(a.b, b.b)}`;
};

export const accentForScene = (scene: Scene, theme: Theme): string =>
  scene.accent_color || theme.accent;

export const sceneGradient = (theme: Theme, accent: string): string =>
  `radial-gradient(circle at 50% 18%, ${withAlpha(accent, 0.18)} 0%, ${withAlpha(
    theme.primary,
    0.1,
  )} 34%, ${theme.background} 72%)`;

export const glassBackground = (theme: Theme, accent: string): string =>
  `linear-gradient(145deg, ${withAlpha(theme.surface, 0.92)} 0%, ${withAlpha(
    theme.background,
    0.72,
  )} 100%), radial-gradient(circle at 18% 0%, ${withAlpha(accent, 0.18)} 0%, transparent 58%)`;

export const textGlow = (color: string, strength = 0.5): string =>
  `0 0 28px ${withAlpha(color, strength)}, 0 6px 24px rgba(0,0,0,0.45)`;
