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
  const leftArm = visual.pose === 'pointing_left'
    ? 'M 137 270 Q 105 260 78 228 L 38 202'
    : visual.pose === 'celebrating'
      ? 'M 137 270 Q 100 245 92 195 L 78 158'
      : visual.pose === 'thinking'
        ? 'M 137 270 Q 110 290 145 330 L 166 298'
        : 'M 137 270 Q 104 300 120 356';
  const rightArm = visual.pose === 'pointing_right'
    ? 'M 267 270 Q 310 260 340 228 L 382 202'
    : visual.pose === 'celebrating'
      ? 'M 267 270 Q 305 245 315 195 L 333 158'
      : visual.pose === 'thinking'
        ? 'M 267 270 Q 295 286 260 330 L 238 298'
        : visual.pose === 'holding_prop'
          ? 'M 267 270 Q 310 300 306 344'
          : 'M 267 270 Q 306 300 292 356';
  const mouthPath = visual.expression === 'happy' || visual.expression === 'surprised'
    ? 'M 89 113 Q 100 132 111 113'
    : visual.expression === 'concerned'
      ? 'M 90 122 Q 100 112 110 122'
      : visual.expression === 'focused'
        ? 'M 91 117 L 109 117'
        : 'M 92 115 Q 100 121 108 115';
  const browPath = visual.expression === 'surprised'
    ? 'M 154 133 Q 171 120 186 133 M 224 133 Q 239 120 256 133'
    : visual.expression === 'concerned'
      ? 'M 155 140 Q 171 130 185 140 M 225 140 Q 239 130 255 140'
      : 'M 157 143 Q 171 136 184 143 M 226 143 Q 240 136 253 143';
  const headTilt = visual.pose === 'thinking' ? 'rotate(-5 205 160)' : undefined;
  const leftHand = visual.pose === 'pointing_left' ? [38, 202]
    : visual.pose === 'celebrating' ? [78, 158]
      : [120, 356];
  const rightHand = visual.pose === 'pointing_right' ? [382, 202]
    : visual.pose === 'celebrating' ? [333, 158]
      : visual.pose === 'holding_prop' ? [306, 344]
        : [292, 356];
  const legLeft = visual.pose === 'walking'
    ? 'M 166 408 L 132 480 Q 124 501 148 508 L 182 516 L 220 432 Z'
    : 'M 166 408 L 158 490 Q 155 510 177 510 L 205 510 L 214 424 Z';
  const legRight = visual.pose === 'walking'
    ? 'M 224 424 L 252 474 Q 263 493 282 481 L 307 461 Q 312 443 286 439 L 266 408 Z'
    : 'M 224 424 L 235 490 Q 236 510 258 510 L 283 510 Q 294 494 272 485 L 266 408 Z';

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
        <path d={legLeft} fill="#526274"/>
        <path d={legRight} fill="#526274"/>
        <path d="M 157 494 Q 137 492 135 512 Q 137 529 205 527 Q 220 521 204 507 L 177 507" fill="#F5F0E8"/>
        <path d="M 236 505 Q 230 522 249 527 L 293 527 Q 310 516 286 500 L 259 506" fill="#F5F0E8"/>
        {/* Body */}
        <path d="M 137 238 Q 112 250 108 300 L 124 427 Q 205 461 292 427 L 309 300 Q 300 251 267 238 Q 205 218 137 238Z" fill="url(#character-shirt)"/>
        <path d="M 171 240 Q 203 273 236 240" fill="none" stroke="#F8E7CE" strokeWidth="7"/>
        {/* Neck */}
        <path d="M 181 207 L 179 250 Q 205 274 235 250 L 229 207" fill={profile.skin_color}/>
        {/* Arms and hands */}
        <path d={leftArm} fill="none" stroke={profile.skin_color} strokeWidth="30"/>
        <path d={rightArm} fill="none" stroke={profile.skin_color} strokeWidth="30"/>
        <circle cx={leftHand[0]} cy={leftHand[1]} r="16" fill={profile.skin_color}/>
        <circle cx={rightHand[0]} cy={rightHand[1]} r="16" fill={profile.skin_color}/>
        {/* Head */}
        <g transform={headTilt}>
          <path d="M 119 126 Q 118 45 205 42 Q 292 45 291 132 L 278 199 Q 258 236 205 239 Q 152 236 132 199Z" fill={profile.skin_color}/>
          <path d="M 120 132 Q 103 64 160 38 Q 220 4 272 49 Q 305 75 288 139 Q 272 105 246 91 Q 206 112 151 95 Q 143 122 120 132Z" fill={profile.hair_color}/>
          <ellipse cx="119" cy="158" rx="15" ry="23" fill={profile.skin_color}/>
          <ellipse cx="291" cy="158" rx="15" ry="23" fill={profile.skin_color}/>
          <path d={browPath} fill="none"/>
          <ellipse cx="171" cy="161" rx="6" ry={visual.expression === 'surprised' ? 12 : 9} fill={stroke} stroke="none"/>
          <ellipse cx="239" cy="161" rx="6" ry={visual.expression === 'surprised' ? 12 : 9} fill={stroke} stroke="none"/>
          <path d={mouthPath} fill="none" strokeWidth="5"/>
          {profile.accessory === 'glasses' && <g fill="none" stroke={stroke} strokeWidth="5"><circle cx="171" cy="160" r="22"/><circle cx="239" cy="160" r="22"/><path d="M 193 160 L 217 160"/></g>}
        </g>
        {/* Role-specific accessories */}
        {profile.accessory === 'lab_coat' && <path d="M 145 260 L 177 290 L 205 267 L 233 290 L 263 260" fill="none" stroke="#F8F7F2" strokeWidth="12"/>}
        {profile.accessory === 'scarf' && <path d="M 174 244 Q 208 264 240 244 L 235 276 Q 207 292 180 274Z" fill={profile.outfit_secondary}/>}
        {profile.accessory === 'hat' && <path d="M 126 78 Q 205 24 284 78 L 294 91 L 116 91Z" fill={profile.outfit_secondary}/>}
        {profile.accessory === 'helmet' && <path d="M 116 113 Q 112 38 205 32 Q 298 38 294 113 L 278 124 L 132 124Z" fill={profile.outfit_secondary}/>}
      </g>
    </svg>
  );
};
