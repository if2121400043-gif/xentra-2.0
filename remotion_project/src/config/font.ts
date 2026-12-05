import {loadFont} from '@remotion/google-fonts/PlusJakartaSans';

const loaded = loadFont('normal', {
  weights: ['400', '500', '600', '700', '800'],
  subsets: ['latin'],
});

export const FONT_FAMILY = loaded.fontFamily;
