import {withAlpha} from '../config/theme';
import {getIcon} from '../config/icons';
import type {IconName, Theme} from '../types/production';

interface IconBadgeProps {
  icon: IconName;
  accent: string;
  theme: Theme;
  size?: number;
  muted?: boolean;
}

export const IconBadge = ({
  icon,
  accent,
  theme,
  size = 132,
  muted = false,
}: IconBadgeProps) => {
  const Icon = getIcon(icon);
  return (
    <div
      style={{
        position: 'relative',
        width: size,
        height: size,
        flexShrink: 0,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        borderRadius: size * 0.28,
        background: `linear-gradient(145deg, ${withAlpha(
          accent,
          muted ? 0.14 : 0.26,
        )} 0%, ${withAlpha(theme.surface, 0.82)} 100%)`,
        border: `1.5px solid ${withAlpha(accent, muted ? 0.24 : 0.52)}`,
        boxShadow: `0 24px 60px ${withAlpha('#000000', 0.32)}, inset 0 1px 0 ${withAlpha(
          '#FFFFFF',
          0.18,
        )}, 0 0 50px ${withAlpha(accent, muted ? 0.12 : 0.28)}`,
        backdropFilter: 'blur(16px)',
      }}
    >
      <div
        style={{
          position: 'absolute',
          inset: size * 0.1,
          borderRadius: size * 0.2,
          border: `1px solid ${withAlpha('#FFFFFF', 0.08)}`,
        }}
      />
      <Icon
        size={size * 0.48}
        color={accent}
        strokeWidth={1.65}
        style={{filter: `drop-shadow(0 0 16px ${withAlpha(accent, 0.7)})`}}
      />
    </div>
  );
};
