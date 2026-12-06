import {EDITORIAL} from './editorial';
import type {CanvasTone, Motif} from '../types/production';

export interface CanvasPalette {
  paper: string;
  paperDeep: string;
  ink: string;
  mutedInk: string;
  card: string;
  yellow: string;
  green: string;
  mint: string;
  coral: string;
  blue: string;
  navy: string;
}

const BASE = {
  ink: EDITORIAL.ink,
  mutedInk: EDITORIAL.mutedInk,
  card: EDITORIAL.cardCream,
  yellow: EDITORIAL.gold,
  green: EDITORIAL.emerald,
  mint: '#D6EFE6',
  coral: EDITORIAL.coral,
  blue: EDITORIAL.blue,
  navy: EDITORIAL.headerNavy,
};

const TONES: Record<CanvasTone, CanvasPalette> = {
  paper: {
    paper: '#EAECE8',
    paperDeep: '#DFE3DC',
    ...BASE,
  },
  cream: {
    paper: '#F3EFE4',
    paperDeep: '#E7E0CE',
    ...BASE,
  },
  mint: {
    paper: '#E3EEE8',
    paperDeep: '#D4E4DC',
    ...BASE,
  },
  sky: {
    paper: '#E2EBF2',
    paperDeep: '#D3E1EC',
    ...BASE,
  },
  sand: {
    paper: '#EFE9DB',
    paperDeep: '#E3DAC6',
    ...BASE,
  },
  blush: {
    paper: '#F1E5E3',
    paperDeep: '#E5D5D2',
    ...BASE,
  },
  sage: {
    paper: '#E5ECE4',
    paperDeep: '#D6E1D5',
    ...BASE,
  },
};

export const canvasPalette = (tone: CanvasTone): CanvasPalette =>
  TONES[tone] ?? TONES.paper;

export const motifOpacity: Record<Motif, number> = {
  none: 0,
  dots: 0.22,
  grid: 0.18,
  rings: 0.22,
  waves: 0.18,
  burst: 0.2,
};

export const normalizeWord = (value: string): string =>
  value
    .toLocaleLowerCase('id-ID')
    .replace(/[^a-z0-9à-ÿ]+/gi, '')
    .trim();

export const isHighlighted = (
  word: string,
  highlights: readonly string[],
): boolean => {
  const normalized = normalizeWord(word);
  if (!normalized) {
    return false;
  }
  return highlights.some((highlight) => {
    const target = normalizeWord(highlight);
    if (!target) {
      return false;
    }
    return normalized === target || normalized.includes(target);
  });
};
