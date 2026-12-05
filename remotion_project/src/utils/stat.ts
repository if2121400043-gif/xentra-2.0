export interface ParsedStat {
  prefix: string;
  number: number | null;
  suffix: string;
  decimals: number;
  grouped: boolean;
}

const NUMBER_PATTERN = /^([^0-9-]*)(-?\d+(?:[.,]\d+)?)(.*)$/;

export const parseStat = (value: string): ParsedStat => {
  const match = NUMBER_PATTERN.exec(value.trim());
  if (!match) {
    return {prefix: '', number: null, suffix: value, decimals: 0, grouped: false};
  }

  const prefix = match[1] ?? '';
  const rawNumber = match[2] ?? '';
  const suffix = match[3] ?? '';
  const normalized = rawNumber.replace(',', '.');
  const number = Number.parseFloat(normalized);
  if (!Number.isFinite(number)) {
    return {prefix: '', number: null, suffix: value, decimals: 0, grouped: false};
  }

  const fraction = normalized.split('.')[1];
  return {
    prefix,
    number,
    suffix,
    decimals: fraction ? fraction.length : 0,
    grouped: Math.abs(number) >= 1000,
  };
};

export const formatStat = (parsed: ParsedStat, current: number): string => {
  if (parsed.number === null) {
    return parsed.suffix;
  }
  const formatter = new Intl.NumberFormat('id-ID', {
    minimumFractionDigits: parsed.decimals,
    maximumFractionDigits: parsed.decimals,
    useGrouping: parsed.grouped,
  });
  return `${parsed.prefix}${formatter.format(current)}${parsed.suffix}`;
};
