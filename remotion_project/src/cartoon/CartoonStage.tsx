import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

import type {CartoonCharacterProfile, CartoonSceneVisual, CartoonStyle, Theme} from '../types/production';
import {CharacterRig} from './CharacterRig';

interface CartoonStageProps {
  profile: CartoonCharacterProfile | null;
  style: CartoonStyle;
  visual: CartoonSceneVisual | null;
  theme: Theme;
}

const DEFAULT_PROFILE: CartoonCharacterProfile = {
  archetype: 'educator',
  consistency_key: 'xentra-guide',
  skin_color: '#D99B72',
  hair_color: '#342B2A',
  outfit_primary: '#356B78',
  outfit_secondary: '#F2B65D',
  accessory: 'none',
};

const DEFAULT_VISUAL: CartoonSceneVisual = {
  index: 1,
  pose: 'explaining',
  expression: 'curious',
  environment: 'studio',
  motion_preset: 'idle',
  prop_label: '',
  context_anchor: '',
};

export const CartoonStage: React.FC<CartoonStageProps> = ({profile, style, visual, theme}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const activeProfile = profile ?? DEFAULT_PROFILE;
  const activeVisual = visual ?? DEFAULT_VISUAL;
  const entrance = spring({frame, fps, config: {damping: 14, stiffness: 90}});
  const floatY = activeVisual.motion_preset === 'float' || activeVisual.motion_preset === 'idle'
    ? Math.sin(frame / 18) * 7
    : 0;
  const popScale = activeVisual.motion_preset === 'pop_in' || activeVisual.motion_preset === 'bounce'
    ? interpolate(entrance, [0, 1], [0.82, 1])
    : 1;
  const background = activeVisual.environment === 'forest' ? '#DDEBD7'
    : activeVisual.environment === 'space' ? '#202A50'
      : activeVisual.environment === 'laboratory' || activeVisual.environment === 'clinic' ? '#E2EFF1'
        : activeVisual.environment === 'classroom' ? '#F3E8D5'
          : theme.background;

  return (
    <AbsoluteFill style={{overflow: 'hidden', background}}>
      <AbsoluteFill style={{background: `radial-gradient(circle at 76% 20%, ${theme.accent}33, transparent 36%), linear-gradient(145deg, ${background}, ${theme.surface})`}}/>
      <div style={{position: 'absolute', width: 760, height: 760, borderRadius: '50%', background: theme.primary, opacity: 0.12, right: -230, top: 210}}/>
      <div style={{position: 'absolute', width: 520, height: 520, borderRadius: '50%', background: theme.accent, opacity: 0.10, left: -190, bottom: 160}}/>
      <div style={{position: 'absolute', width: '76%', height: 10, borderRadius: 99, background: theme.text, opacity: 0.12, left: '12%', bottom: 370}}/>
      <div style={{position: 'absolute', width: '72%', height: '62%', left: '14%', bottom: 340, transform: `translateY(${floatY}px) scale(${popScale})`, transformOrigin: '50% 100%'}}>
        <CharacterRig profile={activeProfile} visual={activeVisual} style={style}/>
      </div>
      {activeVisual.prop_label ? (
        <div style={{position: 'absolute', right: 90, top: '31%', padding: '20px 30px', borderRadius: 28, background: theme.surface, color: theme.text, border: `4px solid ${style.outline_color}`, fontSize: 38, fontWeight: 800, boxShadow: '0 18px 0 rgba(20,30,40,.12)'}}>
          {activeVisual.prop_label}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
