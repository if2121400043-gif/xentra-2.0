import type {ReactNode} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';

import {EDITORIAL} from '../../config/editorial';
import type {ActionSceneKind, ContextPropMood} from '../../types/production';
import {lineDrawProgress, springIn} from '../../utils/animation';

interface ActionSceneStageProps {
  action: ActionSceneKind;
  mood?: ContextPropMood;
  speechBubble?: string;
  isSpeaking?: boolean;
  expanded?: boolean;
  globalFrame?: number;
}

const INK = EDITORIAL.ink;
const SKIN = '#F2C099';
const SKIN_SHADE = '#E1A47A';

interface ActorProps {
  x: number;
  y?: number;
  scale?: number;
  facing?: 'right' | 'left';
  shirt?: string;
  pants?: string;
  hairColor?: string;
  hairStyle?: 'short' | 'bob' | 'parted';
  coat?: boolean;
  expression?: 'smile' | 'happy' | 'talking' | 'worried' | 'surprised' | 'neutral';
  leftArmDeg?: number;
  rightArmDeg?: number;
  stride?: number;
  headTilt?: number;
  isSpeaking?: boolean;
  frame: number;
  handItem?: 'none' | 'phone' | 'cup' | 'card' | 'book' | 'pointer';
}

const Actor2D = ({
  x,
  y = 0,
  scale = 1,
  facing = 'right',
  shirt = EDITORIAL.blue,
  pants = EDITORIAL.headerNavy,
  hairColor = INK,
  hairStyle = 'short',
  coat = false,
  expression = 'smile',
  leftArmDeg = 18,
  rightArmDeg = -18,
  stride = 0,
  headTilt = 0,
  isSpeaking = false,
  frame,
  handItem = 'none',
}: ActorProps) => {
  const flip = facing === 'left' ? -1 : 1;
  const blinkCycle = (frame + Math.round(x)) % 82;
  const isBlinking = expression !== 'surprised' && blinkCycle >= 76 && blinkCycle <= 79;
  const mouthOpen = isSpeaking && frame % 8 < 4;
  const torsoColor = coat ? EDITORIAL.white : shirt;

  return (
    <g transform={`translate(${x}, ${y}) scale(${scale * flip}, ${scale})`}>
      {/* Floor shadow */}
      <ellipse cx="0" cy="390" rx="58" ry="9" fill={INK} opacity="0.22" />

      {/* Back leg & shoe */}
      <g transform={`rotate(${-stride} -14 274)`}>
        <rect
          x="-26"
          y="274"
          width="24"
          height="98"
          rx="12"
          fill={pants}
          stroke={INK}
          strokeWidth="4.5"
        />
        <rect x="-32" y="362" width="38" height="18" rx="9" fill={INK} />
      </g>

      {/* Front leg & shoe */}
      <g transform={`rotate(${stride} 14 274)`}>
        <rect
          x="2"
          y="274"
          width="24"
          height="98"
          rx="12"
          fill={pants}
          stroke={INK}
          strokeWidth="4.5"
        />
        <rect x="-2" y="362" width="38" height="18" rx="9" fill={INK} />
      </g>

      {/* Back arm */}
      <g transform={`rotate(${leftArmDeg} -34 176)`}>
        <rect
          x="-45"
          y="170"
          width="22"
          height="96"
          rx="11"
          fill={torsoColor}
          stroke={INK}
          strokeWidth="4.5"
        />
        <circle cx="-34" cy="268" r="12" fill={SKIN} stroke={INK} strokeWidth="4" />
      </g>

      {/* Torso */}
      <path
        d="M-40 176 C-40 148, -22 138, 0 138 C22 138, 40 148, 40 176 L37 282 C37 292, 24 296, 0 296 C-24 296, -37 292, -37 282 Z"
        fill={torsoColor}
        stroke={INK}
        strokeWidth="5"
        strokeLinejoin="round"
      />
      <path
        d="M-18 140 L0 186 L18 140 Z"
        fill={coat ? EDITORIAL.blue : EDITORIAL.cardCream}
        stroke={INK}
        strokeWidth="4"
        strokeLinejoin="round"
      />
      {coat ? (
        <path
          d="M-16 146 C-22 190, 22 190, 16 146"
          fill="none"
          stroke={INK}
          strokeWidth="4"
          strokeLinecap="round"
        />
      ) : null}

      {/* Head & neck */}
      <g transform={`rotate(${headTilt} 0 132)`}>
        <rect
          x="-11"
          y="114"
          width="22"
          height="28"
          rx="10"
          fill={SKIN_SHADE}
          stroke={INK}
          strokeWidth="4.5"
        />
        <circle cx="-39" cy="84" r="9" fill={SKIN_SHADE} stroke={INK} strokeWidth="4" />
        <circle cx="39" cy="84" r="9" fill={SKIN_SHADE} stroke={INK} strokeWidth="4" />
        <ellipse
          cx="0"
          cy="80"
          rx="39"
          ry="43"
          fill={SKIN}
          stroke={INK}
          strokeWidth="5"
        />

        {/* Hair */}
        {hairStyle === 'bob' ? (
          <path
            d="M-42 96 C-48 44, -22 24, 2 24 C28 24, 48 46, 42 96 C34 72, 20 56, 0 56 C-20 56, -34 72, -42 96 Z"
            fill={hairColor}
            stroke={INK}
            strokeWidth="4"
            strokeLinejoin="round"
          />
        ) : hairStyle === 'parted' ? (
          <path
            d="M-39 74 C-41 36, -18 24, 4 24 C26 24, 42 40, 39 76 C24 56, 8 50, -6 56 C-18 52, -30 62, -39 74 Z"
            fill={hairColor}
            stroke={INK}
            strokeWidth="4"
            strokeLinejoin="round"
          />
        ) : (
          <path
            d="M-40 72 C-40 34, -18 22, 2 22 C24 22, 42 38, 40 74 C26 56, 12 48, 0 50 C-14 48, -28 58, -40 72 Z"
            fill={hairColor}
            stroke={INK}
            strokeWidth="4"
            strokeLinejoin="round"
          />
        )}

        {/* Brows */}
        {expression === 'worried' || expression === 'surprised' ? (
          <>
            <path d="M-24 62 Q-14 55 -6 62" fill="none" stroke={INK} strokeWidth="3.5" strokeLinecap="round" />
            <path d="M6 62 Q14 55 24 62" fill="none" stroke={INK} strokeWidth="3.5" strokeLinecap="round" />
          </>
        ) : (
          <>
            <path d="M-22 65 Q-14 61 -6 65" fill="none" stroke={INK} strokeWidth="3.5" strokeLinecap="round" />
            <path d="M6 65 Q14 61 22 65" fill="none" stroke={INK} strokeWidth="3.5" strokeLinecap="round" />
          </>
        )}

        {/* Eyes */}
        {expression === 'surprised' ? (
          <>
            <circle cx="-15" cy="79" r="8.5" fill={EDITORIAL.white} stroke={INK} strokeWidth="3.5" />
            <circle cx="-15" cy="79" r="3" fill={INK} />
            <circle cx="15" cy="79" r="8.5" fill={EDITORIAL.white} stroke={INK} strokeWidth="3.5" />
            <circle cx="15" cy="79" r="3" fill={INK} />
          </>
        ) : isBlinking ? (
          <>
            <path d="M-21 79 Q-15 84 -9 79" fill="none" stroke={INK} strokeWidth="3.8" strokeLinecap="round" />
            <path d="M9 79 Q15 84 21 79" fill="none" stroke={INK} strokeWidth="3.8" strokeLinecap="round" />
          </>
        ) : (
          <>
            <circle cx="-14" cy="79" r="4.5" fill={INK} />
            <circle cx="14" cy="79" r="4.5" fill={INK} />
            <circle cx="-15.5" cy="77.5" r="1.4" fill={EDITORIAL.white} />
            <circle cx="12.5" cy="77.5" r="1.4" fill={EDITORIAL.white} />
          </>
        )}

        {/* Mouth */}
        {expression === 'surprised' ? (
          <ellipse cx="0" cy="101" rx="8" ry="10" fill={EDITORIAL.coral} stroke={INK} strokeWidth="3.5" />
        ) : expression === 'worried' ? (
          <path d="M-12 104 Q0 96 12 104" fill="none" stroke={INK} strokeWidth="3.8" strokeLinecap="round" />
        ) : expression === 'happy' ? (
          <path d="M-14 96 Q0 110 14 96 Z" fill={EDITORIAL.white} stroke={INK} strokeWidth="3.5" strokeLinejoin="round" />
        ) : mouthOpen ? (
          <ellipse cx="0" cy="100" rx="8" ry="5" fill={EDITORIAL.coral} stroke={INK} strokeWidth="3.2" />
        ) : (
          <path d="M-12 98 Q0 106 12 98" fill="none" stroke={INK} strokeWidth="3.8" strokeLinecap="round" />
        )}
      </g>

      {/* Front arm + optional hand item */}
      <g transform={`rotate(${rightArmDeg} 34 176)`}>
        <rect
          x="23"
          y="170"
          width="22"
          height="96"
          rx="11"
          fill={torsoColor}
          stroke={INK}
          strokeWidth="4.5"
        />
        <circle cx="34" cy="268" r="12" fill={SKIN} stroke={INK} strokeWidth="4" />

        {handItem === 'phone' ? (
          <g transform="translate(26, 224)">
            <rect x="0" y="0" width="32" height="52" rx="7" fill={EDITORIAL.headerNavy} stroke={INK} strokeWidth="3.5" />
            <rect x="5" y="6" width="22" height="36" rx="4" fill={EDITORIAL.cardCream} />
            <rect x="8" y="12" width="16" height="8" rx="3" fill={EDITORIAL.gold} />
          </g>
        ) : null}

        {handItem === 'cup' ? (
          <g transform="translate(24, 248)">
            <rect x="0" y="0" width="26" height="30" rx="6" fill={EDITORIAL.gold} stroke={INK} strokeWidth="3.5" />
            <path d="M26 7 C34 7, 34 22, 26 22" fill="none" stroke={INK} strokeWidth="3.5" />
          </g>
        ) : null}

        {handItem === 'card' ? (
          <g transform="translate(22, 240)">
            <rect x="0" y="0" width="36" height="26" rx="6" fill={EDITORIAL.emerald} stroke={INK} strokeWidth="3.5" />
            <path d="M10 13 L16 19 L27 8" fill="none" stroke={EDITORIAL.white} strokeWidth="4" strokeLinecap="round" strokeLinejoin="round" />
          </g>
        ) : null}

        {handItem === 'book' ? (
          <g transform="translate(18, 242)">
            <rect x="0" y="0" width="44" height="32" rx="5" fill={EDITORIAL.cardCream} stroke={INK} strokeWidth="3.5" />
            <line x1="22" y1="2" x2="22" y2="30" stroke={INK} strokeWidth="3" />
          </g>
        ) : null}

        {handItem === 'pointer' ? (
          <line x1="34" y1="268" x2="96" y2="232" stroke={INK} strokeWidth="5" strokeLinecap="round" />
        ) : null}
      </g>
    </g>
  );
};

export const ActionSceneStage = ({
  action,
  mood = 'normal',
  speechBubble,
  isSpeaking = false,
  expanded = false,
  globalFrame,
}: ActionSceneStageProps) => {
  const localFrame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const frame = globalFrame ?? localFrame;
  const enter = springIn(localFrame, fps, 1, 16);
  const draw = lineDrawProgress(localFrame, fps, 4);

  let content: ReactNode = null;

  switch (action) {
    case 'handshake': {
      const stepIn = springIn(localFrame, fps, 1, 20);
      const shakeY = Math.sin(frame * 0.45) * 9;
      const shakeDeg = Math.sin(frame * 0.45) * 8;
      const leftX = 276 + stepIn * 70;
      const rightX = 604 - stepIn * 70;
      return (
        <StageFrame enter={enter} speechBubble={speechBubble} expanded={expanded}>
          {/* Subtle office doorway backdrop */}
          <rect x="330" y="42" width="220" height="320" rx="14" fill="none" stroke={INK} strokeWidth="3" strokeDasharray="10 8" opacity="0.22" />

          <Actor2D
            x={leftX}
            facing="right"
            shirt={EDITORIAL.blue}
            hairStyle="short"
            expression="happy"
            leftArmDeg={14}
            rightArmDeg={-68 + shakeDeg}
            isSpeaking={isSpeaking}
            frame={frame}
          />
          <Actor2D
            x={rightX}
            facing="left"
            shirt={EDITORIAL.emerald}
            hairStyle="parted"
            hairColor="#3A2D28"
            expression="happy"
            leftArmDeg={14}
            rightArmDeg={-68 - shakeDeg}
            frame={frame}
          />

          {/* Clasped hands zoom badge + kinetic spark arcs */}
          <g transform={`translate(440, ${222 + shakeY})`}>
            <circle cx="0" cy="0" r="24" fill={EDITORIAL.gold} stroke={INK} strokeWidth="4" />
            <path d="M-12 2 Q-4 -8 4 0 L12 -4" fill="none" stroke={INK} strokeWidth="4" strokeLinecap="round" />
            <path d="M-10 8 Q0 14 10 6" fill="none" stroke={INK} strokeWidth="4" strokeLinecap="round" />
            <line x1="-34" y1="-26" x2="-46" y2="-36" stroke={EDITORIAL.gold} strokeWidth="4.5" strokeLinecap="round" />
            <line x1="34" y1="-26" x2="46" y2="-36" stroke={EDITORIAL.gold} strokeWidth="4.5" strokeLinecap="round" />
            <line x1="0" y1="-34" x2="0" y2="-48" stroke={EDITORIAL.emerald} strokeWidth="4.5" strokeLinecap="round" />
          </g>
        </StageFrame>
      );
    }

    case 'greeting_wave': {
      const waveA = -128 + Math.sin(frame * 0.4) * 16;
      const waveB = -124 + Math.cos(frame * 0.4) * 16;
      const bob = Math.sin(frame / 10) * 3;
      content = (
        <>
          <Actor2D
            x={290}
            y={bob}
            facing="right"
            shirt={EDITORIAL.blue}
            hairStyle="short"
            expression="happy"
            leftArmDeg={16}
            rightArmDeg={waveA}
            isSpeaking={isSpeaking}
            frame={frame}
          />
          <Actor2D
            x={590}
            y={-bob}
            facing="left"
            shirt={EDITORIAL.gold}
            hairStyle="bob"
            hairColor="#2D232E"
            expression="happy"
            leftArmDeg={18}
            rightArmDeg={waveB}
            frame={frame}
          />
          {/* Floating warm greeting badge */}
          <g transform={`translate(440, ${90 + Math.sin(frame / 8) * 6})`}>
            <rect x="-56" y="-26" width="112" height="46" rx="23" fill={EDITORIAL.white} stroke={INK} strokeWidth="3.5" />
            <text x="0" y="5" textAnchor="middle" fill={INK} fontSize="22" fontWeight="900">
              HALO!
            </text>
          </g>
        </>
      );
      break;
    }

    case 'team_discussion': {
      const gesture = -75 + Math.sin(frame * 0.35) * 14;
      content = (
        <>
          {/* Meeting table */}
          <rect x="290" y="266" width="300" height="22" rx="10" fill={EDITORIAL.cardCream} stroke={INK} strokeWidth="4" />
          <rect x="330" y="288" width="18" height="96" rx="6" fill={EDITORIAL.headerNavy} stroke={INK} strokeWidth="4" />
          <rect x="532" y="288" width="18" height="96" rx="6" fill={EDITORIAL.headerNavy} stroke={INK} strokeWidth="4" />

          <Actor2D x={220} facing="right" shirt={EDITORIAL.blue} expression="talking" rightArmDeg={gesture} isSpeaking={isSpeaking} frame={frame} />
          <Actor2D x={440} y={-8} scale={0.94} facing="right" shirt={EDITORIAL.emerald} hairStyle="bob" expression="smile" rightArmDeg={-38} frame={frame} />
          <Actor2D x={660} facing="left" shirt={EDITORIAL.gold} hairStyle="parted" expression="happy" rightArmDeg={-62} handItem="card" frame={frame} />

          {/* Floating idea spark */}
          <g transform={`translate(440, ${44 + Math.sin(frame / 7) * 5})`}>
            <circle cx="0" cy="0" r="22" fill={EDITORIAL.gold} stroke={INK} strokeWidth="3.5" />
            <path d="M-8 -2 L0 -12 L8 -2 L4 8 L-4 8 Z" fill={EDITORIAL.white} stroke={INK} strokeWidth="2.5" />
          </g>
        </>
      );
      break;
    }

    case 'working_desk': {
      const typeBounce = Math.sin(frame * 0.9) * 8;
      const steamY = -((frame * 1.4) % 18);
      content = (
        <>
          <Actor2D
            x={330}
            facing="right"
            shirt={EDITORIAL.blue}
            expression="smile"
            leftArmDeg={-48 + typeBounce}
            rightArmDeg={-52 - typeBounce}
            isSpeaking={isSpeaking}
            frame={frame}
          />
          {/* Office desk + laptop + coffee */}
          <g transform="translate(260, 240)">
            <rect x="0" y="18" width="370" height="24" rx="10" fill={EDITORIAL.cardCream} stroke={INK} strokeWidth="4.5" />
            <rect x="26" y="42" width="22" height="106" rx="8" fill={EDITORIAL.headerNavy} stroke={INK} strokeWidth="4" />
            <rect x="322" y="42" width="22" height="106" rx="8" fill={EDITORIAL.headerNavy} stroke={INK} strokeWidth="4" />
            {/* Laptop */}
            <polygon points="150,18 190,-48 286,-48 246,18" fill={EDITORIAL.headerNavy} stroke={INK} strokeWidth="4" strokeLinejoin="round" />
            <polygon points="164,8 195,-38 272,-38 240,8" fill="#E6EFF9" />
            <rect x="128" y="10" width="120" height="10" rx="5" fill={INK} />
            {/* Coffee mug + steam */}
            <rect x="304" y="-14" width="30" height="32" rx="7" fill={EDITORIAL.gold} stroke={INK} strokeWidth="3.5" />
            <path d={`M314 ${-22 + steamY} Q310 ${-32 + steamY} 318 ${-40 + steamY}`} fill="none" stroke={INK} strokeWidth="3" strokeLinecap="round" opacity="0.65" />
          </g>
          {/* Floating check badge */}
          <g transform={`translate(660, ${130 + Math.sin(frame / 9) * 6})`}>
            <rect x="-42" y="-28" width="84" height="56" rx="14" fill={EDITORIAL.white} stroke={INK} strokeWidth="3.5" />
            <circle cx="-18" cy="0" r="10" fill={EDITORIAL.emerald} stroke={INK} strokeWidth="2.5" />
            <line x1="-2" y1="-6" x2="28" y2="-6" stroke={INK} strokeWidth="4" strokeLinecap="round" />
            <line x1="-2" y1="8" x2="22" y2="8" stroke={EDITORIAL.blue} strokeWidth="4" strokeLinecap="round" />
          </g>
        </>
      );
      break;
    }

    case 'teaching_board': {
      const pointArm = -74 + Math.sin(frame * 0.25) * 10;
      content = (
        <>
          <Actor2D
            x={250}
            facing="right"
            shirt={EDITORIAL.blue}
            expression="talking"
            rightArmDeg={pointArm}
            handItem="pointer"
            isSpeaking={isSpeaking}
            frame={frame}
          />
          {/* Whiteboard with rising chart */}
          <g transform="translate(420, 64)">
            <line x1="60" y1="220" x2="36" y2="320" stroke={INK} strokeWidth="7" strokeLinecap="round" />
            <line x1="300" y1="220" x2="324" y2="320" stroke={INK} strokeWidth="7" strokeLinecap="round" />
            <rect x="16" y="0" width="330" height="226" rx="18" fill={EDITORIAL.cardCream} stroke={INK} strokeWidth="4.5" />
            <rect x="44" y="26" width="140" height="18" rx="7" fill={EDITORIAL.gold} stroke={INK} strokeWidth="3" />
            <rect x="52" y={182 - 70 * draw} width="40" height={70 * draw} rx="6" fill={EDITORIAL.blue} stroke={INK} strokeWidth="3.5" />
            <rect x="116" y={182 - 102 * draw} width="40" height={102 * draw} rx="6" fill={EDITORIAL.emerald} stroke={INK} strokeWidth="3.5" />
            <rect x="180" y={182 - 128 * draw} width="40" height={128 * draw} rx="6" fill={EDITORIAL.coral} stroke={INK} strokeWidth="3.5" />
            <path
              d="M58 124 L136 86 L204 54 L290 36"
              fill="none"
              stroke={INK}
              strokeWidth="5"
              strokeLinecap="round"
              strokeDasharray={300}
              strokeDashoffset={300 * (1 - draw)}
            />
          </g>
        </>
      );
      break;
    }

    case 'doctor_checkup': {
      const ecgShift = -((frame * 6) % 180);
      const ecgStroke = mood === 'alert' ? EDITORIAL.coral : EDITORIAL.emerald;
      content = (
        <>
          <Actor2D
            x={250}
            facing="right"
            coat
            hairStyle="parted"
            expression="talking"
            rightArmDeg={-62 + Math.sin(frame / 8) * 6}
            isSpeaking={isSpeaking}
            frame={frame}
          />
          {/* Hospital bed + resting patient + live ECG monitor */}
          <g transform="translate(420, 128)">
            <rect x="16" y="138" width="290" height="32" rx="10" fill={EDITORIAL.white} stroke={INK} strokeWidth="4.5" />
            <rect x="16" y="96" width="18" height="156" rx="7" fill={EDITORIAL.headerNavy} stroke={INK} strokeWidth="4" />
            <rect x="288" y="114" width="18" height="138" rx="7" fill={EDITORIAL.headerNavy} stroke={INK} strokeWidth="4" />
            <ellipse cx="76" cy="126" rx="28" ry="12" fill={EDITORIAL.gold} stroke={INK} strokeWidth="3.5" />
            <circle cx="80" cy="112" r="22" fill={SKIN} stroke={INK} strokeWidth="4" />
            <path d="M110 138 L272 138 L272 110 C220 96, 150 96, 110 118 Z" fill={EDITORIAL.blue} stroke={INK} strokeWidth="4" />
            {/* ECG monitor */}
            <rect x="178" y="-36" width="136" height="84" rx="12" fill={EDITORIAL.headerNavy} stroke={INK} strokeWidth="4" />
            <polyline
              points="192,10 218,10 228,-12 240,28 252,-4 264,10 300,10"
              fill="none"
              stroke={ecgStroke}
              strokeWidth="4.5"
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeDasharray="120 50"
              strokeDashoffset={ecgShift}
            />
          </g>
        </>
      );
      break;
    }

    case 'cashier_payment': {
      const wave = -74 + Math.sin(frame * 0.35) * 10;
      content = (
        <>
          <Actor2D x={250} facing="right" shirt={EDITORIAL.blue} expression="worried" rightArmDeg={wave} handItem="card" isSpeaking={isSpeaking} frame={frame} />
          <Actor2D x={630} facing="left" shirt={EDITORIAL.coral} hairStyle="bob" expression="talking" rightArmDeg={-48} frame={frame} />
          {/* Cashier counter & terminal */}
          <g transform="translate(340, 224)">
            <rect x="0" y="28" width="210" height="132" rx="14" fill={EDITORIAL.cardCream} stroke={INK} strokeWidth="4.5" />
            <rect x="-12" y="18" width="234" height="22" rx="8" fill={EDITORIAL.headerNavy} stroke={INK} strokeWidth="4" />
            <rect x="78" y="-26" width="64" height="44" rx="8" fill={EDITORIAL.gold} stroke={INK} strokeWidth="4" />
            <rect x="92" y="-16" width="36" height="18" rx="4" fill={EDITORIAL.white} />
          </g>
        </>
      );
      break;
    }

    case 'phone_scrolling': {
      const pop1 = Math.sin(frame / 8) * 6;
      const pop2 = Math.cos(frame / 9) * 6;
      content = (
        <>
          <Actor2D
            x={330}
            facing="right"
            shirt={EDITORIAL.blue}
            expression="surprised"
            rightArmDeg={-84}
            handItem="phone"
            isSpeaking={isSpeaking}
            frame={frame}
          />
          {/* Floating notification cards */}
          <g transform={`translate(560, ${134 + pop1})`}>
            <rect x="-110" y="-34" width="220" height="62" rx="16" fill={EDITORIAL.white} stroke={INK} strokeWidth="4" />
            <circle cx="-78" cy="-3" r="14" fill={EDITORIAL.coral} stroke={INK} strokeWidth="3" />
            <rect x="-52" y="-12" width="136" height="12" rx="6" fill={INK} />
            <rect x="-52" y="6" width="96" height="10" rx="5" fill={EDITORIAL.gold} />
          </g>
          <g transform={`translate(600, ${226 + pop2})`}>
            <rect x="-100" y="-28" width="200" height="54" rx="16" fill={EDITORIAL.cardCream} stroke={INK} strokeWidth="4" />
            <circle cx="-70" cy="-1" r="12" fill={EDITORIAL.emerald} stroke={INK} strokeWidth="3" />
            <rect x="-46" y="-8" width="118" height="12" rx="6" fill={EDITORIAL.blue} />
          </g>
        </>
      );
      break;
    }

    case 'sleep_bed': {
      const zShift = (frame % 45) / 45;
      content = (
        <>
          {/* Moon badge */}
          <circle cx="670" cy="96" r="34" fill={EDITORIAL.gold} stroke={INK} strokeWidth="4" />
          {/* Cozy bed & sleeping character */}
          <g transform="translate(220, 186)">
            <rect x="0" y="64" width="26" height="134" rx="10" fill={EDITORIAL.headerNavy} stroke={INK} strokeWidth="4.5" />
            <rect x="414" y="88" width="26" height="110" rx="10" fill={EDITORIAL.headerNavy} stroke={INK} strokeWidth="4.5" />
            <rect x="18" y="132" width="406" height="36" rx="12" fill={EDITORIAL.cardCream} stroke={INK} strokeWidth="4.5" />
            <ellipse cx="86" cy="116" rx="44" ry="16" fill={EDITORIAL.white} stroke={INK} strokeWidth="4" />
            <circle cx="92" cy="94" r="30" fill={SKIN} stroke={INK} strokeWidth="4.5" />
            <path d="M80 94 Q88 100 96 94" fill="none" stroke={INK} strokeWidth="3.5" strokeLinecap="round" />
            <path d="M132 132 L404 132 L404 94 C320 76, 200 76, 132 104 Z" fill={EDITORIAL.blue} stroke={INK} strokeWidth="4.5" />
          </g>
          {/* Floating Zzz */}
          <text
            x={330 + zShift * 36}
            y={210 - zShift * 72}
            fill={INK}
            fontSize="34"
            fontWeight="900"
            opacity={1 - zShift * 0.7}
          >
            Zzz
          </text>
        </>
      );
      break;
    }

    case 'thinking_question': {
      const bob = Math.sin(frame / 9) * 7;
      content = (
        <>
          <Actor2D
            x={380}
            facing="right"
            shirt={EDITORIAL.blue}
            expression="worried"
            headTilt={-6}
            leftArmDeg={18}
            rightArmDeg={-128}
            isSpeaking={isSpeaking}
            frame={frame}
          />
          {[
            {dx: 540, dy: 112 + bob, size: 42, fill: EDITORIAL.gold},
            {dx: 620, dy: 170 - bob, size: 32, fill: EDITORIAL.white},
            {dx: 240, dy: 138 - bob, size: 34, fill: EDITORIAL.emerald},
          ].map((q, idx) => (
            <g key={idx} transform={`translate(${q.dx}, ${q.dy})`}>
              <circle cx="0" cy="0" r={q.size * 0.72} fill={q.fill} stroke={INK} strokeWidth="4" />
              <text x="0" y="11" textAnchor="middle" fill={INK} fontSize={q.size * 0.85} fontWeight="900">
                ?
              </text>
            </g>
          ))}
        </>
      );
      break;
    }

    case 'walking_together': {
      const swing = Math.sin(frame * 0.32) * 20;
      content = (
        <>
          <Actor2D
            x={315}
            facing="right"
            shirt={EDITORIAL.blue}
            expression="happy"
            stride={swing}
            leftArmDeg={swing}
            rightArmDeg={-swing}
            isSpeaking={isSpeaking}
            frame={frame}
          />
          <Actor2D
            x={515}
            facing="right"
            shirt={EDITORIAL.emerald}
            hairStyle="bob"
            expression="smile"
            stride={-swing}
            leftArmDeg={-swing}
            rightArmDeg={swing}
            frame={frame}
          />
        </>
      );
      break;
    }

    case 'eating_coffee': {
      const raise = -66 + Math.sin(frame / 10) * 8;
      content = (
        <>
          <Actor2D x={265} facing="right" shirt={EDITORIAL.blue} expression="happy" rightArmDeg={raise} handItem="cup" isSpeaking={isSpeaking} frame={frame} />
          <Actor2D x={615} facing="left" shirt={EDITORIAL.emerald} hairStyle="bob" expression="happy" rightArmDeg={-62} handItem="cup" frame={frame} />
          <g transform="translate(360, 256)">
            <rect x="0" y="0" width="160" height="20" rx="9" fill={EDITORIAL.cardCream} stroke={INK} strokeWidth="4" />
            <rect x="70" y="20" width="20" height="106" rx="8" fill={EDITORIAL.headerNavy} stroke={INK} strokeWidth="4" />
            <rect x="34" y="118" width="92" height="14" rx="7" fill={INK} />
          </g>
        </>
      );
      break;
    }

    case 'reading_study': {
      const sparkleScale = 0.9 + Math.sin(frame / 6) * 0.14;
      content = (
        <>
          <Actor2D
            x={360}
            facing="right"
            shirt={EDITORIAL.blue}
            expression="smile"
            headTilt={6}
            rightArmDeg={-66}
            handItem="book"
            isSpeaking={isSpeaking}
            frame={frame}
          />
          <g transform={`translate(580, 148) scale(${sparkleScale})`}>
            <circle cx="0" cy="0" r="46" fill={EDITORIAL.gold} stroke={INK} strokeWidth="4" />
            <polygon points="0,-24 8,-6 26,-6 11,5 17,22 0,11 -17,22 -11,5 -26,-6 -8,-6" fill={EDITORIAL.white} stroke={INK} strokeWidth="3" />
          </g>
        </>
      );
      break;
    }

    case 'exercising': {
      const pump = Math.sin(frame * 0.5) * 32;
      content = (
        <>
          <Actor2D
            x={420 + Math.sin(frame / 10) * 14}
            y={-Math.abs(Math.sin(frame * 0.5)) * 12}
            facing="right"
            shirt={EDITORIAL.emerald}
            expression="happy"
            stride={pump}
            leftArmDeg={-65 + pump * 0.8}
            rightArmDeg={-65 - pump * 0.8}
            isSpeaking={isSpeaking}
            frame={frame}
          />
          {/* Motion speed lines */}
          <line x1="210" y1="160" x2="290" y2="160" stroke={EDITORIAL.gold} strokeWidth="6" strokeLinecap="round" />
          <line x1="180" y1="220" x2="280" y2="220" stroke={EDITORIAL.emerald} strokeWidth="6" strokeLinecap="round" />
        </>
      );
      break;
    }

    case 'helping_hand': {
      const reach = -72 + Math.sin(frame / 8) * 6;
      content = (
        <>
          <Actor2D x={300} facing="right" shirt={EDITORIAL.emerald} expression="happy" rightArmDeg={reach} isSpeaking={isSpeaking} frame={frame} />
          <Actor2D x={570} facing="left" shirt={EDITORIAL.blue} hairStyle="bob" expression="smile" rightArmDeg={-58} frame={frame} />
          {/* Warm emerald heart badge above hands */}
          <g transform={`translate(435, ${146 + Math.sin(frame / 7) * 5})`}>
            <circle cx="0" cy="0" r="24" fill={EDITORIAL.white} stroke={INK} strokeWidth="3.5" />
            <path d="M0 10 C-12 0, -14 -10, -6 -10 C-2 -10, 0 -6, 0 -4 C0 -6, 2 -10, 6 -10 C14 -10, 12 0, 0 10 Z" fill={EDITORIAL.coral} stroke={INK} strokeWidth="2.5" />
          </g>
        </>
      );
      break;
    }

    case 'listening_empathy': {
      const nod = Math.sin(frame * 0.25) * 6;
      content = (
        <>
          <Actor2D x={290} facing="right" shirt={EDITORIAL.blue} expression="talking" rightArmDeg={-64 + Math.sin(frame * 0.3) * 10} isSpeaking={isSpeaking} frame={frame} />
          <Actor2D x={590} facing="left" shirt={EDITORIAL.emerald} hairStyle="bob" expression="smile" headTilt={nod} rightArmDeg={-24} frame={frame} />
          <path d="M360 88 Q440 60 520 88" fill="none" stroke={EDITORIAL.emerald} strokeWidth="4" strokeDasharray="8 8" strokeLinecap="round" />
        </>
      );
      break;
    }

    case 'conflict_debate': {
      const jab = Math.sin(frame * 0.5) * 16;
      content = (
        <>
          <Actor2D x={290} facing="right" shirt={EDITORIAL.coral} expression="worried" rightArmDeg={-86 + jab} isSpeaking={isSpeaking} frame={frame} />
          <Actor2D x={590} facing="left" shirt={EDITORIAL.headerNavy} hairStyle="parted" expression="worried" rightArmDeg={-82 - jab} frame={frame} />
          {/* Jagged tension bolt */}
          <polygon
            points="436,92 464,132 442,136 460,184 418,136 440,132"
            fill={EDITORIAL.coral}
            stroke={INK}
            strokeWidth="3.5"
            strokeLinejoin="round"
          />
        </>
      );
      break;
    }

    case 'celebrating_group': {
      const cheer = -142 + Math.sin(frame * 0.5) * 14;
      content = (
        <>
          <Actor2D x={240} scale={0.95} facing="right" shirt={EDITORIAL.blue} expression="happy" leftArmDeg={-cheer} rightArmDeg={cheer} frame={frame} />
          <Actor2D x={440} y={-8} facing="right" shirt={EDITORIAL.gold} hairStyle="bob" expression="happy" leftArmDeg={-cheer} rightArmDeg={cheer} isSpeaking={isSpeaking} frame={frame} />
          <Actor2D x={640} scale={0.95} facing="left" shirt={EDITORIAL.emerald} hairStyle="parted" expression="happy" leftArmDeg={-cheer} rightArmDeg={cheer} frame={frame} />
          <circle cx="330" cy="48" r="9" fill={EDITORIAL.gold} stroke={INK} strokeWidth="3" />
          <circle cx="550" cy="44" r="9" fill={EDITORIAL.emerald} stroke={INK} strokeWidth="3" />
          <polygon points="440,14 446,28 460,30 450,40 452,54 440,46 428,54 430,40 420,30 434,28" fill={EDITORIAL.gold} stroke={INK} strokeWidth="3" />
        </>
      );
      break;
    }

    case 'none':
    default:
      return null;
  }

  return (
    <StageFrame enter={enter} speechBubble={speechBubble} expanded={expanded}>
      {content}
    </StageFrame>
  );
};

const StageFrame = ({
  children,
  enter,
  speechBubble,
  expanded = false,
}: {
  children: ReactNode;
  enter: number;
  speechBubble?: string;
  expanded?: boolean;
}) => (
  <div
    style={{
      position: 'relative',
      width: '100%',
      height: '100%',
      display: 'flex',
      alignItems: 'flex-end',
      justifyContent: 'center',
      opacity: enter,
      transform: `translateY(${(1 - enter) * 18}px)`,
      pointerEvents: 'none',
    }}
  >
    {speechBubble ? (
      <div
        style={{
          position: 'absolute',
          top: expanded ? 12 : 4,
          left: '50%',
          transform: 'translateX(-50%)',
          backgroundColor: EDITORIAL.white,
          border: `3px solid ${EDITORIAL.ink}`,
          borderRadius: 18,
          padding: expanded ? '10px 22px' : '7px 18px',
          boxShadow: EDITORIAL.hardShadowSm,
          color: EDITORIAL.ink,
          fontSize: expanded ? 23 : 19,
          fontWeight: 800,
          lineHeight: 1.15,
          whiteSpace: 'nowrap',
          zIndex: 6,
        }}
      >
        {speechBubble}
      </div>
    ) : null}
    <svg
      viewBox={expanded ? '50 -70 780 480' : '30 0 820 410'}
      width="100%"
      height="100%"
      style={{overflow: 'visible'}}
    >
      {children}
    </svg>
  </div>
);
