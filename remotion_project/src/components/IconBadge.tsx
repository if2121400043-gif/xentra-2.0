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
        borderRadius: size * 0.24,
        background: withAlpha(accent, muted ? 0.14 : 0.28),
        border: `3px solid ${theme.text}`,
        boxShadow: `4px 5px 0 ${withAlpha(theme.text, 0.16)}`,
      }}
    >
      <Icon
        size={size * 0.46}
        color={theme.text}
        strokeWidth={1.9}
      />
    </div>
  );
};
