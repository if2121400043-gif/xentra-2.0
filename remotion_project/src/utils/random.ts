export const mulberry32 = (seed: number): (() => number) => {
  let state = seed >>> 0;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let value = state;
    value = Math.imul(value ^ (value >>> 15), value | 1);
    value ^= value + Math.imul(value ^ (value >>> 7), value | 61);
    return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
  };
};

export interface SeededPoint {
  x: number;
  y: number;
  size: number;
  speed: number;
  opacity: number;
}

export const makeSeededPoints = (
  count: number,
  seed: number,
): SeededPoint[] => {
  const random = mulberry32(seed);
  return Array.from({length: count}, () => ({
    x: random(),
    y: random(),
    size: 2 + random() * 7,
    speed: 0.25 + random() * 1.1,
    opacity: 0.18 + random() * 0.55,
  }));
};
