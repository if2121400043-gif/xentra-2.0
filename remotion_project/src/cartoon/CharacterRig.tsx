import React from 'react';

import type {CartoonCharacterProfile, CartoonSceneVisual, CartoonStyle} from '../types/production';

interface CharacterRigProps {
  profile: CartoonCharacterProfile;
  visual: CartoonSceneVisual;
  style: CartoonStyle;
}

export const CharacterRig: React.FC<CharacterRigProps> = ({profile, visual, style}) => {
  const stroke = style.outline_color;
  const width = style.outline_width;
  const pointing = visual.pose === 'pointing_left' || visual.pose === 'pointing_right' || visual.pose === 'explaining';
  const armDirection = visual.pose === 'pointing_left' ? -1 : 1;
  const mouthPath = visual.expression === 'happy' || visual.expression === 'surprised'
    ? 'M 91 113 Q 100 126 109 113'
    : visual.expression === 'concerned'
      ? 'M 91 119 Q 100 111 109 119'
      : 'M 93 115 Q 100 119 107 115';

  return (
    <svg viewBox="0 0 420 560" role="img" aria-label={`Cartoon ${profile.archetype} guide`} style={{width: '100%', height: '100%', overflow: 'visible'}}>
      <defs>
        <linearGradient id="character-shirt" x1="0" x2="1" y1="0" y2="1">
          <stop offset="0%" stopColor={profile.outfit_secondary}/>
          <stop offset="100%" stopColor={profile.outfit_primary}/>
        </linearGradient>
        <filter id="character-shadow" x="-30%" y="-30%" width="160%" height="170%">
          <feDropShadow dx="0" dy="16" stdDeviation="12" floodColor="#17212B" floodOpacity={style.shadow_strength}/>
        </filter>
      </defs>
      <g filter="url(#character-shadow)" stroke={stroke} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round">
        {/* Legs and shoes */}
        <path d="M 166 408 L 158 490 Q 155 510 177 510 L 205 510 L 214 424 Z" fill="#526274"/>
        <path d="M 224 424 L 235 490 Q 236 510 258 510 L 283 510 Q 294 494 272 485 L 266 408 Z" fill="#526274"/>
        <path d="M 157 494 Q 137 492 135 512 Q 137 529 205 527 Q 220 521 204 507 L 177 507" fill="#F5F0E8"/>
        <path d="M 236 505 Q 230 522 249 527 L 293 527 Q 310 516 286 500 L 259 506" fill="#F5F0E8"/>
        {/* Body */}
        <path d="M 137 238 Q 112 250 108 300 L 124 427 Q 205 461 292 427 L 309 300 Q 300 251 267 238 Q 205 218 137 238Z" fill="url(#character-shirt)"/>
        <path d="M 171 240 Q 203 273 236 240" fill="none" stroke="#F8E7CE" strokeWidth="7"/>
        {/* Neck */}
        <path d="M 181 207 L 179 250 Q 205 274 235 250 L 229 207" fill={profile.skin_color}/>
        {/* Arms */}
        <path d={pointing ? `M 133 268 Q 91 276 78 321 L ${armDirection === 1 ? 47 : 76} ${armDirection === 1 ? 260 : 323}` : 'M 133 267 Q 105 315 120 361'} fill="none" stroke={profile.skin_color} strokeWidth="30"/>
        <path d={pointing ? `M 267 268 Q 312 268 326 311 L ${armDirection === 1 ? 377 : 342} ${armDirection === 1 ? 242 : 323}` : 'M 267 267 Q 306 312 294 360'} fill="none" stroke={profile.skin_color} strokeWidth="30"/>
        {/* Head */}
        <path d="M 119 126 Q 118 45 205 42 Q 292 45 291 132 L 278 199 Q 258 236 205 239 Q 152 236 132 199Z" fill={profile.skin_color}/>
        {/* Hair */}
        <path d="M 120 132 Q 103 64 160 38 Q 220 4 272 49 Q 305 75 288 139 Q 272 105 246 91 Q 206 112 151 95 Q 143 122 120 132Z" fill={profile.hair_color}/>
        {/* Ears */}
        <ellipse cx="119" cy="158" rx="15" ry="23" fill={profile.skin_color}/>
        <ellipse cx="291" cy="158" rx="15" ry="23" fill={profile.skin_color}/>
        {/* Eyes / brows */}
        <path d="M 157 144 Q 171 135 184 144 M 226 144 Q 240 135 253 144" fill="none"/>
        <ellipse cx="171" cy="161" rx="6" ry="9" fill={stroke} stroke="none"/>
        <ellipse cx="239" cy="161" rx="6" ry="9" fill={stroke} stroke="none"/>
        <path d={mouthPath} fill="none" strokeWidth="5"/>
        {/* Optional glasses */}
        {profile.accessory === 'glasses' && <g fill="none" stroke={stroke} strokeWidth="5"><circle cx="171" cy="160" r="22"/><circle cx="239" cy="160" r="22"/><path d="M 193 160 L 217 160"/></g>}
        {/* Simple role-specific accessory */}
        {profile.accessory === 'lab_coat' && <path d="M 145 260 L 177 290 L 205 267 L 233 290 L 263 260" fill="none" stroke="#F8F7F2" strokeWidth="12"/>}
        {profile.accessory === 'scarf' && <path d="M 174 244 Q 208 264 240 244 L 235 276 Q 207 292 180 274Z" fill={profile.outfit_secondary}/>}
      </g>
    </svg>
  );
};
