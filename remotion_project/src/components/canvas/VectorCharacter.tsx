import {useCurrentFrame, useVideoConfig} from 'remotion';

import {EDITORIAL} from '../../config/editorial';
import {springIn} from '../../utils/animation';
import type {CharacterPose} from '../../types/production';

interface VectorCharacterProps {
  pose: CharacterPose;
  speechBubble?: string;
  height?: number;
  flipHorizontal?: boolean;
  isSpeaking?: boolean;
  /** Global timeline frame for continuous blinking & subtle breathing at 30 FPS. */
  globalFrame?: number;
}

const SKIN = '#F2C099';
const SKIN_SHADE = '#E1A47A';
const HAIR = '#1E242B';
const SUIT = EDITORIAL.blue;
const SUIT_DARK = '#2B5B8F';

export const VectorCharacter = ({
  pose,
  speechBubble,
  height = 360,
  flipHorizontal = false,
  isSpeaking = false,
  globalFrame,
}: VectorCharacterProps) => {
  const localFrame = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (pose === 'none') {
    return null;
  }

  const animFrame = globalFrame ?? localFrame;
  const enter = springIn(localFrame, fps, 1, 16);
  // Subtle natural breathing motion scaled for 30 FPS
  const bob = Math.sin(animFrame / 12) * 3.5;

  // Periodic natural eye blink every 78 frames (~2.6s at 30 FPS) lasting 4 frames
  const blinkCycle = animFrame % 78;
  const isBlinking =
    pose !== 'surprised' && blinkCycle >= 72 && blinkCycle <= 75;

  const waveOffset = Math.sin(animFrame / 3.5) * 8;
  const jitter = pose === 'surprised' ? Math.sin(animFrame * 1.4) * 2.2 : 0;
  const mouthOpen =
    isSpeaking && animFrame % 8 < 4;

  // Arm paths in 320x380 viewBox
  let leftArm = 'M110 184 C 78 202, 72 238, 76 274';
  let rightArm = 'M210 184 C 242 202, 248 238, 244 274';
  let leftHand = {x: 76, y: 278};
  let rightHand = {x: 244, y: 278};

  switch (pose) {
    case 'confident':
      leftArm = 'M110 184 C 82 206, 76 242, 82 272';
      rightArm = 'M210 184 C 248 176, 266 150, 268 122';
      leftHand = {x: 82, y: 275};
      rightHand = {x: 268, y: 120};
      break;
    case 'surprised':
      leftArm = `M110 184 C 72 158, 56 126, ${58 + jitter} 96`;
      rightArm = `M210 184 C 248 158, 264 126, ${262 - jitter} 96`;
      leftHand = {x: 58 + jitter, y: 94};
      rightHand = {x: 262 - jitter, y: 94};
      break;
    case 'pointing':
      leftArm = 'M110 184 C 82 210, 80 242, 88 272';
      rightArm = 'M210 184 C 248 178, 270 156, 278 134';
      leftHand = {x: 88, y: 275};
      rightHand = {x: 278, y: 132};
      break;
    case 'explaining':
      leftArm = 'M110 184 C 84 212, 82 246, 86 274';
      rightArm = `M210 184 C 246 164, 272 128, ${284 + waveOffset * 0.4} 88`;
      leftHand = {x: 86, y: 276};
      rightHand = {x: 284 + waveOffset * 0.4, y: 84};
      break;
    case 'celebrating':
      leftArm = `M110 184 C 72 154, 54 118, ${56 + waveOffset} 82`;
      rightArm = `M210 184 C 248 154, 266 118, ${264 - waveOffset} 82`;
      leftHand = {x: 56 + waveOffset, y: 80};
      rightHand = {x: 264 - waveOffset, y: 80};
      break;
    case 'neutral':
    default:
      break;
  }

  const width = height * 0.84;

  return (
    <div
      style={{
        position: 'relative',
        width,
        height,
        opacity: enter,
        transform: `translateY(${(1 - enter) * 26 + bob}px) translateX(${jitter}px)`,
        pointerEvents: 'none',
        flexShrink: 0,
      }}
    >
      {speechBubble ? (
        <div
          style={{
            position: 'absolute',
            left: '58%',
            top: 4,
            transform: `translateY(${(1 - enter) * 12}px)`,
            backgroundColor: EDITORIAL.white,
            border: `3px solid ${EDITORIAL.ink}`,
            borderRadius: 18,
            padding: '8px 16px',
            boxShadow: EDITORIAL.hardShadowSm,
            color: EDITORIAL.ink,
            fontSize: 20,
            fontWeight: 800,
            lineHeight: 1.15,
            whiteSpace: 'nowrap',
            zIndex: 6,
          }}
        >
          {speechBubble}
          <div
            style={{
              position: 'absolute',
              left: 16,
              bottom: -10,
              width: 14,
              height: 14,
              backgroundColor: EDITORIAL.white,
              borderRight: `3px solid ${EDITORIAL.ink}`,
              borderBottom: `3px solid ${EDITORIAL.ink}`,
              transform: 'rotate(45deg)',
            }}
          />
        </div>
      ) : null}

      <svg
        viewBox="0 0 320 380"
        width="100%"
        height="100%"
        style={{
          overflow: 'visible',
          transform: flipHorizontal ? 'scaleX(-1)' : undefined,
        }}
      >
        <ellipse
          cx="160"
          cy="362"
          rx="98"
          ry="13"
          fill={EDITORIAL.ink}
          opacity="0.24"
        />

        {/* Legs */}
        <rect
          x="122"
          y="278"
          width="32"
          height="78"
          rx="14"
          fill={EDITORIAL.headerNavy}
          stroke={EDITORIAL.ink}
          strokeWidth="5"
        />
        <rect
          x="166"
          y="278"
          width="32"
          height="78"
          rx="14"
          fill={EDITORIAL.headerNavy}
          stroke={EDITORIAL.ink}
          strokeWidth="5"
        />

        {/* Shoes */}
        <rect x="110" y="342" width="48" height="20" rx="10" fill={EDITORIAL.ink} />
        <rect x="162" y="342" width="48" height="20" rx="10" fill={EDITORIAL.ink} />

        {/* Arms */}
        <path
          d={leftArm}
          fill="none"
          stroke={EDITORIAL.ink}
          strokeWidth="30"
          strokeLinecap="round"
        />
        <path
          d={leftArm}
          fill="none"
          stroke={SUIT_DARK}
          strokeWidth="21"
          strokeLinecap="round"
        />
        <path
          d={rightArm}
          fill="none"
          stroke={EDITORIAL.ink}
          strokeWidth="30"
          strokeLinecap="round"
        />
        <path
          d={rightArm}
          fill="none"
          stroke={SUIT}
          strokeWidth="21"
          strokeLinecap="round"
        />

        {/* Torso */}
        <path
          d="M100 182 C 100 150, 122 138, 160 138 C 198 138, 220 150, 220 182 L 216 286 C 216 298, 200 304, 160 304 C 120 304, 104 298, 104 286 Z"
          fill={SUIT}
          stroke={EDITORIAL.ink}
          strokeWidth="5.5"
          strokeLinejoin="round"
        />
        <path
          d="M134 140 L 160 198 L 186 140 Z"
          fill={EDITORIAL.cardCream}
          stroke={EDITORIAL.ink}
          strokeWidth="4.5"
          strokeLinejoin="round"
        />
        <polygon
          points="154,158 166,158 164,196 160,204 156,196"
          fill={EDITORIAL.gold}
          stroke={EDITORIAL.ink}
          strokeWidth="3.5"
          strokeLinejoin="round"
        />
        <rect
          x="176"
          y="206"
          width="24"
          height="14"
          rx="4"
          fill={EDITORIAL.cardCream}
          stroke={EDITORIAL.ink}
          strokeWidth="3.5"
        />

        {/* Neck & Ears */}
        <rect
          x="146"
          y="116"
          width="28"
          height="32"
          rx="12"
          fill={SKIN_SHADE}
          stroke={EDITORIAL.ink}
          strokeWidth="5"
        />
        <circle
          cx="109"
          cy="86"
          r="11"
          fill={SKIN_SHADE}
          stroke={EDITORIAL.ink}
          strokeWidth="4.5"
        />
        <circle
          cx="211"
          cy="86"
          r="11"
          fill={SKIN_SHADE}
          stroke={EDITORIAL.ink}
          strokeWidth="4.5"
        />

        {/* Head */}
        <ellipse
          cx="160"
          cy="82"
          rx="49"
          ry="52"
          fill={SKIN}
          stroke={EDITORIAL.ink}
          strokeWidth="5.5"
        />
        <path
          d="M110 74 C 108 32, 134 16, 162 16 C 194 16, 214 38, 210 76 C 196 56, 178 48, 158 50 C 138 48, 122 58, 110 74 Z"
          fill={HAIR}
          stroke={EDITORIAL.ink}
          strokeWidth="4"
          strokeLinejoin="round"
        />

        {/* Eyebrows */}
        {pose === 'surprised' ? (
          <>
            <path
              d="M126 62 Q 138 52 148 60"
              fill="none"
              stroke={EDITORIAL.ink}
              strokeWidth="4"
              strokeLinecap="round"
            />
            <path
              d="M172 60 Q 182 52 194 62"
              fill="none"
              stroke={EDITORIAL.ink}
              strokeWidth="4"
              strokeLinecap="round"
            />
          </>
        ) : (
          <>
            <path
              d="M128 66 Q 138 62 148 66"
              fill="none"
              stroke={EDITORIAL.ink}
              strokeWidth="3.8"
              strokeLinecap="round"
            />
            <path
              d="M172 66 Q 182 62 192 66"
              fill="none"
              stroke={EDITORIAL.ink}
              strokeWidth="3.8"
              strokeLinecap="round"
            />
          </>
        )}

        {/* Eyes */}
        {pose === 'surprised' ? (
          <>
            <circle
              cx="138"
              cy="82"
              r="11"
              fill={EDITORIAL.white}
              stroke={EDITORIAL.ink}
              strokeWidth="4"
            />
            <circle cx="138" cy="82" r="4" fill={EDITORIAL.ink} />
            <circle
              cx="182"
              cy="82"
              r="11"
              fill={EDITORIAL.white}
              stroke={EDITORIAL.ink}
              strokeWidth="4"
            />
            <circle cx="182" cy="82" r="4" fill={EDITORIAL.ink} />
            <path
              d="M196 48 C 204 56, 206 66, 196 68 C 188 66, 190 56, 196 48 Z"
              fill={EDITORIAL.blue}
              stroke={EDITORIAL.ink}
              strokeWidth="3.2"
            />
          </>
        ) : isBlinking ? (
          <>
            <path
              d="M129 82 Q 138 88 147 82"
              fill="none"
              stroke={EDITORIAL.ink}
              strokeWidth="4.2"
              strokeLinecap="round"
            />
            <path
              d="M173 82 Q 182 88 191 82"
              fill="none"
              stroke={EDITORIAL.ink}
              strokeWidth="4.2"
              strokeLinecap="round"
            />
          </>
        ) : (
          <>
            <circle cx="138" cy="82" r="5.5" fill={EDITORIAL.ink} />
            <circle cx="182" cy="82" r="5.5" fill={EDITORIAL.ink} />
            <circle cx="136.5" cy="80" r="1.8" fill={EDITORIAL.white} />
            <circle cx="180.5" cy="80" r="1.8" fill={EDITORIAL.white} />
          </>
        )}

        {/* Mouth */}
        {pose === 'surprised' ? (
          <ellipse
            cx="160"
            cy="108"
            rx="11"
            ry="13"
            fill={EDITORIAL.coral}
            stroke={EDITORIAL.ink}
            strokeWidth="4"
          />
        ) : pose === 'confident' || pose === 'celebrating' ? (
          <path
            d="M142 100 Q 160 116 178 100 Z"
            fill={EDITORIAL.white}
            stroke={EDITORIAL.ink}
            strokeWidth="4"
            strokeLinejoin="round"
          />
        ) : mouthOpen ? (
          <ellipse
            cx="160"
            cy="105"
            rx="10"
            ry="6.5"
            fill={EDITORIAL.coral}
            stroke={EDITORIAL.ink}
            strokeWidth="3.8"
          />
        ) : (
          <path
            d="M146 103 Q 160 111 174 103"
            fill="none"
            stroke={EDITORIAL.ink}
            strokeWidth="4.2"
            strokeLinecap="round"
          />
        )}

        {/* Hands */}
        <circle
          cx={leftHand.x}
          cy={leftHand.y}
          r="15"
          fill={SKIN}
          stroke={EDITORIAL.ink}
          strokeWidth="4.5"
        />
        <circle
          cx={rightHand.x}
          cy={rightHand.y}
          r="15"
          fill={SKIN}
          stroke={EDITORIAL.ink}
          strokeWidth="4.5"
        />

        {/* Confident green checkmark card */}
        {pose === 'confident' ? (
          <g transform={`translate(${rightHand.x - 10}, ${rightHand.y - 54})`}>
            <rect
              x="0"
              y="0"
              width="52"
              height="52"
              rx="12"
              fill={EDITORIAL.emerald}
              stroke={EDITORIAL.ink}
              strokeWidth="4.5"
            />
            <path
              d="M14 27 L 23 36 L 39 18"
              fill="none"
              stroke={EDITORIAL.white}
              strokeWidth="6"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </g>
        ) : null}

        {/* Pointing proof/evidence card */}
        {pose === 'pointing' ? (
          <g transform={`translate(${rightHand.x - 16}, ${rightHand.y - 70})`}>
            <rect
              x="0"
              y="0"
              width="54"
              height="74"
              rx="10"
              fill={EDITORIAL.headerNavy}
              stroke={EDITORIAL.ink}
              strokeWidth="4.5"
            />
            <rect
              x="7"
              y="10"
              width="40"
              height="48"
              rx="6"
              fill={EDITORIAL.cardCream}
              stroke={EDITORIAL.ink}
              strokeWidth="2.5"
            />
            <rect x="12" y="17" width="30" height="10" rx="4" fill={EDITORIAL.gold} />
            <line
              x1="12"
              y1="35"
              x2="40"
              y2="35"
              stroke={EDITORIAL.ink}
              strokeWidth="4"
              strokeLinecap="round"
            />
            <line
              x1="12"
              y1="45"
              x2="34"
              y2="45"
              stroke={EDITORIAL.emerald}
              strokeWidth="4"
              strokeLinecap="round"
            />
          </g>
        ) : null}

        {/* Celebrating confetti sparks */}
        {pose === 'celebrating' ? (
          <g>
            <circle
              cx="42"
              cy="40"
              r="7"
              fill={EDITORIAL.gold}
              stroke={EDITORIAL.ink}
              strokeWidth="3"
            />
            <circle
              cx="278"
              cy="44"
              r="7"
              fill={EDITORIAL.emerald}
              stroke={EDITORIAL.ink}
              strokeWidth="3"
            />
            <polygon
              points="232,12 238,24 250,26 241,34 243,46 232,40 221,46 223,34 214,26 226,24"
              fill={EDITORIAL.gold}
              stroke={EDITORIAL.ink}
              strokeWidth="3"
            />
          </g>
        ) : null}
      </svg>
    </div>
  );
};
