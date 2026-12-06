import type {CSSProperties, ReactNode} from 'react';

import {EDITORIAL} from '../../config/editorial';
import type {CanvasTone} from '../../types/production';

interface CardProps {
  tone?: CanvasTone;
  children: ReactNode;
  style?: CSSProperties;
  accent?: string;
  padding?: number;
  radius?: number;
}

export const EditorialCard = ({
  children,
  style,
  accent,
  padding = 24,
  radius = 24,
}: CardProps) => {
  return (
    <div
      style={{
        position: 'relative',
        backgroundColor: EDITORIAL.cardCream,
        border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
        borderRadius: radius,
        padding,
        boxShadow: EDITORIAL.hardShadow,
        color: EDITORIAL.ink,
        ...style,
      }}
    >
      {accent ? (
        <div
          style={{
            position: 'absolute',
            left: padding,
            top: -2,
            width: 82,
            height: 10,
            borderRadius: '0 0 8px 8px',
            backgroundColor: accent,
            border: `2.5px solid ${EDITORIAL.ink}`,
            borderTop: 'none',
          }}
        />
      ) : null}
      {children}
    </div>
  );
};

interface ChipProps {
  tone?: CanvasTone;
  children: ReactNode;
  active?: boolean;
  accent?: string;
}

export const EditorialChip = ({
  children,
  active = false,
  accent,
}: ChipProps) => {
  return (
    <div
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: 8,
        padding: '9px 18px',
        borderRadius: 999,
        border: `3px solid ${EDITORIAL.ink}`,
        backgroundColor: active ? accent ?? EDITORIAL.gold : EDITORIAL.cardCream,
        color: EDITORIAL.ink,
        fontSize: 21,
        fontWeight: 800,
        lineHeight: 1.1,
        boxShadow: EDITORIAL.hardShadowSm,
        whiteSpace: 'nowrap',
      }}
    >
      {children}
    </div>
  );
};

interface LabelProps {
  tone?: CanvasTone;
  children: ReactNode;
  color?: string;
}

export const SectionLabel = ({children, color}: LabelProps) => {
  const barColor = color ?? EDITORIAL.emerald;
  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        gap: 10,
        color: barColor,
        fontSize: 17,
        fontWeight: 800,
        letterSpacing: 3,
        textTransform: 'uppercase',
        lineHeight: 1,
      }}
    >
      <span
        style={{
          width: 24,
          height: 6,
          borderRadius: 999,
          backgroundColor: barColor,
          border: `1.5px solid ${EDITORIAL.ink}`,
        }}
      />
      {children}
    </div>
  );
};
