import type {ReactNode} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';

import {EDITORIAL, propMoodColors} from '../../config/editorial';
import {lineDrawProgress, springIn} from '../../utils/animation';
import type {
  VectorIllustrationSpec,
  ContextPropKind,
  ContextPropMood,
  VectorLayer,
} from '../../types/production';

interface TopicSceneArtProps {
  prop: VectorIllustrationSpec;
  size?: number;
  showLabel?: boolean;
  variant?: 'card' | 'stage';
}

const OUTLINE = EDITORIAL.ink;
const SW = 4.5;

function renderCustomLayer(layer: VectorLayer, idx: number, _draw: number): ReactNode {
  const common = {
    fill: layer.fill,
    stroke: layer.stroke,
    strokeWidth: layer.stroke_width || SW,
    strokeLinejoin: 'round' as const,
    strokeLinecap: 'round' as const,
  };
  const transform = layer.rotation
    ? `rotate(${layer.rotation} 120 120)`
    : undefined;

  switch (layer.kind) {
    case 'circle':
      return (
        <circle
          key={idx}
          cx={layer.cx}
          cy={layer.cy}
          r={Math.max(2, layer.r)}
          transform={transform}
          {...common}
        />
      );
    case 'ellipse':
      return (
        <ellipse
          key={idx}
          cx={layer.cx}
          cy={layer.cy}
          rx={Math.max(2, layer.rx)}
          ry={Math.max(2, layer.ry)}
          transform={transform}
          {...common}
        />
      );
    case 'polygon':
      return layer.points ? (
        <polygon
          key={idx}
          points={layer.points}
          transform={transform}
          {...common}
        />
      ) : null;
    case 'path':
      return layer.d ? (
        <path key={idx} d={layer.d} transform={transform} {...common} />
      ) : null;
    case 'line':
      return (
        <line
          key={idx}
          x1={layer.x1}
          y1={layer.y1}
          x2={layer.x2}
          y2={layer.y2}
          transform={transform}
          {...common}
        />
      );
    case 'rect':
    default:
      return (
        <rect
          key={idx}
          x={layer.x}
          y={layer.y}
          width={Math.max(4, layer.width)}
          height={Math.max(4, layer.height)}
          rx={layer.rx}
          transform={transform}
          {...common}
        />
      );
  }
}

function renderBuiltInProp(
  kind: ContextPropKind,
  mood: ContextPropMood,
  draw: number,
  frame: number,
): ReactNode {
  const colors = propMoodColors(mood);
  const accent = colors.primary;
  const secondary = colors.secondary;
  const cream = EDITORIAL.cardCream;
  const navy = EDITORIAL.headerNavy;

  switch (kind) {
    case 'coin_ledger':
      return (
        <g>
          <rect
            x="40"
            y="148"
            width="160"
            height="46"
            rx="12"
            fill={cream}
            stroke={OUTLINE}
            strokeWidth={SW}
          />
          <line
            x1="58"
            y1="166"
            x2="132"
            y2="166"
            stroke={OUTLINE}
            strokeWidth="5"
            strokeLinecap="round"
          />
          <line
            x1="58"
            y1="180"
            x2="108"
            y2="180"
            stroke={accent}
            strokeWidth="5"
            strokeLinecap="round"
          />
          <circle
            cx="120"
            cy="96"
            r="56"
            fill={secondary}
            stroke={OUTLINE}
            strokeWidth={SW}
          />
          <circle
            cx="120"
            cy="96"
            r="41"
            fill={cream}
            stroke={OUTLINE}
            strokeWidth="3.5"
          />
          <path
            d="M110 74 L110 118 M110 76 L128 76 C138 76 138 94 128 94 L110 94 M110 94 L131 94 C142 94 142 116 131 116 L110 116"
            fill="none"
            stroke={OUTLINE}
            strokeWidth="6"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </g>
      );

    case 'network_nodes': {
      const t = (frame % 36) / 36;
      const sx1 = 54 + (186 - 54) * t;
      const sx2 = 120 + (54 - 120) * t;
      return (
        <g>
          <line
            x1="120"
            y1="52"
            x2="54"
            y2="128"
            stroke={OUTLINE}
            strokeWidth="5"
            strokeDasharray={110}
            strokeDashoffset={110 * (1 - draw)}
          />
          <line
            x1="120"
            y1="52"
            x2="186"
            y2="128"
            stroke={OUTLINE}
            strokeWidth="5"
            strokeDasharray={110}
            strokeDashoffset={110 * (1 - draw)}
          />
          <line
            x1="54"
            y1="128"
            x2="186"
            y2="128"
            stroke={OUTLINE}
            strokeWidth="5"
            strokeDasharray={140}
            strokeDashoffset={140 * (1 - draw)}
          />
          <line
            x1="54"
            y1="128"
            x2="120"
            y2="190"
            stroke={OUTLINE}
            strokeWidth="5"
            strokeDasharray={100}
            strokeDashoffset={100 * (1 - draw)}
          />
          <line
            x1="186"
            y1="128"
            x2="120"
            y2="190"
            stroke={OUTLINE}
            strokeWidth="5"
            strokeDasharray={100}
            strokeDashoffset={100 * (1 - draw)}
          />
          <circle cx={sx1} cy="128" r="6" fill={secondary} stroke={OUTLINE} strokeWidth="2.5" />
          <circle cx={sx2} cy={52 + 76 * t} r="6" fill={cream} stroke={OUTLINE} strokeWidth="2.5" />
          <circle
            cx="120"
            cy="52"
            r="24"
            fill={accent}
            stroke={OUTLINE}
            strokeWidth={SW}
          />
          <circle
            cx="54"
            cy="128"
            r="22"
            fill={secondary}
            stroke={OUTLINE}
            strokeWidth={SW}
          />
          <circle
            cx="186"
            cy="128"
            r="22"
            fill={cream}
            stroke={OUTLINE}
            strokeWidth={SW}
          />
          <circle
            cx="120"
            cy="190"
            r="24"
            fill={accent}
            stroke={OUTLINE}
            strokeWidth={SW}
          />
          <circle cx="120" cy="122" r={13 + Math.sin(frame / 6) * 2.5} fill={navy} stroke={OUTLINE} strokeWidth="3.5" />
        </g>
      );
    }

    case 'train_rail':
      return (
        <g>
          {/* Ballast / ties */}
          <polygon
            points="30,196 210,196 184,154 56,154"
            fill="#C7BEB0"
            stroke={OUTLINE}
            strokeWidth={SW}
            strokeLinejoin="round"
          />
          <line x1="68" y1="186" x2="172" y2="186" stroke={OUTLINE} strokeWidth="6" />
          <line x1="80" y1="168" x2="160" y2="168" stroke={OUTLINE} strokeWidth="5" />
          {/* Steel rails */}
          <rect
            x="66"
            y="142"
            width="108"
            height="14"
            rx="4"
            fill={accent}
            stroke={OUTLINE}
            strokeWidth="4"
          />
          {/* Train carriage */}
          <rect
            x="52"
            y="44"
            width="136"
            height="98"
            rx="22"
            fill={accent}
            stroke={OUTLINE}
            strokeWidth={SW}
          />
          <rect
            x="68"
            y="62"
            width="104"
            height="38"
            rx="10"
            fill={cream}
            stroke={OUTLINE}
            strokeWidth="4"
          />
          <circle cx="84" cy="120" r="9" fill={secondary} stroke={OUTLINE} strokeWidth="3.5" />
          <circle cx="156" cy="120" r="9" fill={secondary} stroke={OUTLINE} strokeWidth="3.5" />
        </g>
      );

    case 'thermometer_heat': {
      const mercH = 44 + 60 * draw + Math.sin(frame / 10) * 4;
      return (
        <g>
          <rect
            x="96"
            y="30"
            width="48"
            height="136"
            rx="24"
            fill={cream}
            stroke={OUTLINE}
            strokeWidth={SW}
          />
          <circle
            cx="120"
            cy="176"
            r="36"
            fill={accent}
            stroke={OUTLINE}
            strokeWidth={SW}
          />
          <rect
            x="109"
            y={172 - mercH}
            width="22"
            height={mercH}
            rx="11"
            fill={accent}
          />
          <circle cx="120" cy="176" r="22" fill={accent} />
          <line x1="154" y1="62" x2="176" y2="62" stroke={OUTLINE} strokeWidth="5" strokeLinecap="round" />
          <line x1="154" y1="92" x2="170" y2="92" stroke={OUTLINE} strokeWidth="5" strokeLinecap="round" />
          <line x1="154" y1="122" x2="176" y2="122" stroke={OUTLINE} strokeWidth="5" strokeLinecap="round" />
        </g>
      );
    }

    case 'brain_sleep': {
      const synapseX = 88 + ((Math.sin(frame / 8) + 1) * 0.5) * 64;
      const synapseX2 = 152 - ((Math.sin(frame / 9) + 1) * 0.5) * 64;
      return (
        <g>
          <path
            d="M72 132 C 44 128, 42 86, 68 78 C 66 50, 100 38, 120 56 C 140 38, 174 50, 172 78 C 198 86, 196 128, 168 132 C 168 158, 140 166, 120 156 C 100 166, 72 158, 72 132 Z"
            fill={accent}
            stroke={OUTLINE}
            strokeWidth={SW}
            strokeLinejoin="round"
          />
          <line x1="120" y1="56" x2="120" y2="154" stroke={OUTLINE} strokeWidth="4" />
          <path
            d="M84 94 Q 100 84 106 98 M156 94 Q 140 84 134 98"
            fill="none"
            stroke={cream}
            strokeWidth="4.5"
            strokeLinecap="round"
          />
          <circle cx={synapseX} cy="96" r="5.5" fill={secondary} stroke={OUTLINE} strokeWidth="2.5" />
          <circle cx={synapseX2} cy="118" r="5.5" fill={cream} stroke={OUTLINE} strokeWidth="2.5" />
          <rect
            x="104"
            y="156"
            width="32"
            height="34"
            rx="10"
            fill={cream}
            stroke={OUTLINE}
            strokeWidth={SW}
          />
        </g>
      );
    }

    case 'bed_night':
      return (
        <g>
          <rect
            x="34"
            y="112"
            width="172"
            height="58"
            rx="12"
            fill={cream}
            stroke={OUTLINE}
            strokeWidth={SW}
          />
          <rect
            x="34"
            y="78"
            width="22"
            height="112"
            rx="8"
            fill={navy}
            stroke={OUTLINE}
            strokeWidth={SW}
          />
          <rect
            x="184"
            y="102"
            width="22"
            height="88"
            rx="8"
            fill={navy}
            stroke={OUTLINE}
            strokeWidth={SW}
          />
          <rect
            x="60"
            y="94"
            width="44"
            height="24"
            rx="10"
            fill={secondary}
            stroke={OUTLINE}
            strokeWidth="4"
          />
          <path
            d="M106 112 L184 112 L184 156 L92 156 C92 132 100 118 106 112 Z"
            fill={accent}
            stroke={OUTLINE}
            strokeWidth={SW}
          />
          <circle cx="176" cy="54" r="18" fill={secondary} stroke={OUTLINE} strokeWidth="4" />
        </g>
      );

    case 'shield_lock':
      return (
        <g>
          <path
            d="M120 32 L188 58 L188 116 C188 160 154 190 120 206 C86 190 52 160 52 116 L52 58 Z"
            fill={accent}
            stroke={OUTLINE}
            strokeWidth={SW}
            strokeLinejoin="round"
          />
          <rect
            x="92"
            y="104"
            width="56"
            height="46"
            rx="10"
            fill={cream}
            stroke={OUTLINE}
            strokeWidth="4"
          />
          <path
            d="M102 104 L102 88 C102 74 138 74 138 88 L138 104"
            fill="none"
            stroke={cream}
            strokeWidth="8"
            strokeLinecap="round"
          />
          <path
            d="M102 104 L102 88 C102 74 138 74 138 88 L138 104"
            fill="none"
            stroke={OUTLINE}
            strokeWidth="4"
            strokeLinecap="round"
          />
          <circle cx="120" cy="126" r="7" fill={navy} />
        </g>
      );

    case 'chart_trend': {
      const b1 = 14 + 30 * draw;
      const b2 = 20 + 50 * draw;
      const b3 = 28 + 74 * draw;
      return (
        <g>
          <rect
            x="38"
            y="42"
            width="164"
            height="152"
            rx="18"
            fill={cream}
            stroke={OUTLINE}
            strokeWidth={SW}
          />
          <rect x="62" y={174 - b1} width="24" height={b1} rx="5" fill={secondary} stroke={OUTLINE} strokeWidth="3.5" />
          <rect x="108" y={174 - b2} width="24" height={b2} rx="5" fill={accent} stroke={OUTLINE} strokeWidth="3.5" />
          <rect x="154" y={174 - b3} width="24" height={b3} rx="5" fill={accent} stroke={OUTLINE} strokeWidth="3.5" />
          <path
            d="M64 114 L116 84 L166 56"
            fill="none"
            stroke={OUTLINE}
            strokeWidth="5"
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeDasharray={140}
            strokeDashoffset={140 * (1 - draw)}
          />
        </g>
      );
    }

    case 'document_receipt':
      return (
        <g>
          <path
            d="M54 36 L186 36 L186 196 L168 182 L150 196 L132 182 L114 196 L96 182 L78 196 L54 182 Z"
            fill={cream}
            stroke={OUTLINE}
            strokeWidth={SW}
            strokeLinejoin="round"
          />
          <rect x="74" y="58" width="92" height="16" rx="6" fill={accent} stroke={OUTLINE} strokeWidth="3.5" />
          <line x1="74" y1="98" x2="164" y2="98" stroke={OUTLINE} strokeWidth="5" strokeLinecap="round" />
          <line x1="74" y1="122" x2="148" y2="122" stroke={OUTLINE} strokeWidth="5" strokeLinecap="round" />
          <line x1="74" y1="146" x2="156" y2="146" stroke={OUTLINE} strokeWidth="5" strokeLinecap="round" />
        </g>
      );

    case 'clock_timer':
      return (
        <g>
          <rect x="102" y="26" width="36" height="14" rx="6" fill={navy} stroke={OUTLINE} strokeWidth="4" />
          <circle cx="120" cy="122" r="72" fill={cream} stroke={OUTLINE} strokeWidth={SW} />
          <circle cx="120" cy="122" r="56" fill={accent} fillOpacity="0.16" stroke={OUTLINE} strokeWidth="3" />
          <line
            x1="120"
            y1="122"
            x2="120"
            y2="82"
            stroke={OUTLINE}
            strokeWidth="6"
            strokeLinecap="round"
            transform={`rotate(${(frame * 4) % 360} 120 122)`}
          />
          <line
            x1="120"
            y1="122"
            x2="150"
            y2="136"
            stroke={accent}
            strokeWidth="6"
            strokeLinecap="round"
            transform={`rotate(${(frame * 0.6) % 360} 120 122)`}
          />
          <circle cx="120" cy="122" r="8" fill={navy} />
        </g>
      );

    case 'scale_balance': {
      const tilt = mood === 'alert' ? -7 : mood === 'success' ? 7 : Math.sin(frame / 10) * 6;
      return (
        <g>
          <rect x="86" y="180" width="68" height="16" rx="8" fill={navy} stroke={OUTLINE} strokeWidth="4" />
          <line x1="120" y1="54" x2="120" y2="180" stroke={OUTLINE} strokeWidth="7" strokeLinecap="round" />
          <g transform={`rotate(${tilt} 120 74)`}>
            <line x1="50" y1="74" x2="190" y2="74" stroke={OUTLINE} strokeWidth="6" strokeLinecap="round" />
            <path d="M54 74 L38 124 L70 124 Z" fill={cream} stroke={OUTLINE} strokeWidth="3.5" />
            <path d="M186 74 L170 124 L202 124 Z" fill={cream} stroke={OUTLINE} strokeWidth="3.5" />
            <path d="M32 124 Q54 148 76 124 Z" fill={accent} stroke={OUTLINE} strokeWidth="4" />
            <path d="M164 124 Q186 148 208 124 Z" fill={secondary} stroke={OUTLINE} strokeWidth="4" />
          </g>
        </g>
      );
    }

    case 'warning_alert':
      return (
        <g>
          <polygon
            points="120,34 206,188 34,188"
            fill={accent}
            stroke={OUTLINE}
            strokeWidth={SW}
            strokeLinejoin="round"
          />
          <rect x="112" y="84" width="16" height="54" rx="8" fill={cream} stroke={OUTLINE} strokeWidth="3.5" />
          <circle cx="120" cy="160" r="10" fill={cream} stroke={OUTLINE} strokeWidth="3.5" />
        </g>
      );

    case 'smartphone_chat':
      return (
        <g>
          <rect x="66" y="28" width="108" height="184" rx="20" fill={navy} stroke={OUTLINE} strokeWidth={SW} />
          <rect x="78" y="46" width="84" height="140" rx="10" fill={cream} stroke={OUTLINE} strokeWidth="3.5" />
          <rect x="88" y="64" width="54" height="24" rx="10" fill={accent} stroke={OUTLINE} strokeWidth="3" />
          <rect x="98" y="102" width="54" height="24" rx="10" fill={secondary} stroke={OUTLINE} strokeWidth="3" />
          <rect x="88" y="140" width="46" height="24" rx="10" fill={accent} stroke={OUTLINE} strokeWidth="3" />
        </g>
      );

    case 'battery_energy': {
      const chargeH = 26 + 56 * draw + Math.sin(frame / 10) * 4;
      return (
        <g>
          <rect x="68" y="54" width="104" height="144" rx="16" fill={cream} stroke={OUTLINE} strokeWidth={SW} />
          <rect x="96" y="38" width="48" height="18" rx="6" fill={navy} stroke={OUTLINE} strokeWidth="4" />
          <rect x="82" y={184 - chargeH} width="76" height={chargeH} rx="10" fill={accent} stroke={OUTLINE} strokeWidth="3.5" />
          <polygon
            points="126,74 102,120 120,120 112,162 142,110 122,110"
            fill={secondary}
            stroke={OUTLINE}
            strokeWidth="3.5"
            strokeLinejoin="round"
          />
        </g>
      );
    }

    case 'server_rack':
      return (
        <g>
          <rect x="46" y="36" width="148" height="48" rx="12" fill={navy} stroke={OUTLINE} strokeWidth={SW} />
          <rect x="46" y="96" width="148" height="48" rx="12" fill={accent} stroke={OUTLINE} strokeWidth={SW} />
          <rect x="46" y="156" width="148" height="48" rx="12" fill={cream} stroke={OUTLINE} strokeWidth={SW} />
          <circle cx="72" cy="60" r="8" fill={secondary} />
          <circle cx="72" cy="120" r="8" fill={cream} />
          <circle cx="72" cy="180" r="8" fill={accent} />
          <line x1="100" y1="60" x2="172" y2="60" stroke={cream} strokeWidth="5" strokeLinecap="round" />
          <line x1="100" y1="120" x2="172" y2="120" stroke={cream} strokeWidth="5" strokeLinecap="round" />
          <line x1="100" y1="180" x2="172" y2="180" stroke={OUTLINE} strokeWidth="5" strokeLinecap="round" />
        </g>
      );

    case 'compass_map':
      return (
        <g>
          <circle cx="120" cy="120" r="76" fill={cream} stroke={OUTLINE} strokeWidth={SW} />
          <circle cx="120" cy="120" r="58" fill={accent} fillOpacity="0.14" stroke={OUTLINE} strokeWidth="3" />
          <polygon points="120,62 138,120 120,108 102,120" fill={accent} stroke={OUTLINE} strokeWidth="3.5" strokeLinejoin="round" />
          <polygon points="120,178 138,120 120,132 102,120" fill={secondary} stroke={OUTLINE} strokeWidth="3.5" strokeLinejoin="round" />
          <circle cx="120" cy="120" r="8" fill={navy} />
        </g>
      );

    case 'megaphone_voice': {
      const arc1 = 0.4 + 0.6 * ((Math.sin(frame / 5) + 1) * 0.5);
      const arc2 = 0.4 + 0.6 * ((Math.sin(frame / 5 - 1.2) + 1) * 0.5);
      return (
        <g>
          <polygon
            points="54,102 168,54 168,176 54,128"
            fill={accent}
            stroke={OUTLINE}
            strokeWidth={SW}
            strokeLinejoin="round"
          />
          <rect x="42" y="96" width="22" height="38" rx="8" fill={navy} stroke={OUTLINE} strokeWidth="4" />
          <rect x="74" y="132" width="18" height="44" rx="8" fill={secondary} stroke={OUTLINE} strokeWidth="4" />
          <path d="M186 86 Q204 115 186 144" fill="none" stroke={OUTLINE} strokeWidth="5" strokeLinecap="round" opacity={arc1} />
          <path d="M202 72 Q226 115 202 158" fill="none" stroke={secondary} strokeWidth="5" strokeLinecap="round" opacity={arc2} />
        </g>
      );
    }

    case 'factory_gear':
      return (
        <g>
          <g transform={`rotate(${(frame * 2.4) % 360} 104 124)`}>
            <circle cx="104" cy="124" r="52" fill={accent} stroke={OUTLINE} strokeWidth={SW} strokeDasharray="18 10" />
            <circle cx="104" cy="124" r="44" fill={accent} stroke={OUTLINE} strokeWidth="3.5" />
            <circle cx="104" cy="124" r="22" fill={cream} stroke={OUTLINE} strokeWidth="4" />
          </g>
          <g transform={`rotate(${-(frame * 3.6) % 360} 168 78)`}>
            <circle cx="168" cy="78" r="34" fill={secondary} stroke={OUTLINE} strokeWidth={SW} strokeDasharray="14 8" />
            <circle cx="168" cy="78" r="28" fill={secondary} stroke={OUTLINE} strokeWidth="3" />
            <circle cx="168" cy="78" r="14" fill={cream} stroke={OUTLINE} strokeWidth="3.5" />
          </g>
        </g>
      );

    case 'globe_earth':
      return (
        <g>
          <circle cx="120" cy="120" r="74" fill={accent} stroke={OUTLINE} strokeWidth={SW} />
          <ellipse cx="120" cy="120" rx="36" ry="74" fill="none" stroke={OUTLINE} strokeWidth="4" />
          <line x1="46" y1="120" x2="194" y2="120" stroke={OUTLINE} strokeWidth="4" />
          <path d="M62 84 Q120 96 178 84" fill="none" stroke={OUTLINE} strokeWidth="3.5" />
          <path d="M62 156 Q120 144 178 156" fill="none" stroke={OUTLINE} strokeWidth="3.5" />
        </g>
      );

    case 'coffee_cup':
      return (
        <g>
          <path d="M90 54 Q84 40 94 28 M120 50 Q114 36 124 24 M150 54 Q144 40 154 28" fill="none" stroke={OUTLINE} strokeWidth="4.5" strokeLinecap="round" />
          <path d="M58 76 L170 76 L158 176 C156 190 144 196 114 196 C84 196 72 190 70 176 Z" fill={cream} stroke={OUTLINE} strokeWidth={SW} strokeLinejoin="round" />
          <path d="M168 96 C194 96 198 144 163 148" fill="none" stroke={OUTLINE} strokeWidth="9" strokeLinecap="round" />
          <rect x="74" y="108" width="80" height="36" rx="8" fill={accent} stroke={OUTLINE} strokeWidth="3.5" />
        </g>
      );

    case 'microscope_lab':
      return (
        <g>
          <rect x="64" y="182" width="112" height="18" rx="8" fill={navy} stroke={OUTLINE} strokeWidth="4" />
          <path d="M148 76 C174 96 174 156 138 182" fill="none" stroke={OUTLINE} strokeWidth="14" strokeLinecap="round" />
          <path d="M148 76 C174 96 174 156 138 182" fill="none" stroke={accent} strokeWidth="7" strokeLinecap="round" />
          <rect x="94" y="42" width="34" height="84" rx="10" transform="rotate(-24 111 84)" fill={cream} stroke={OUTLINE} strokeWidth={SW} />
          <rect x="70" y="144" width="66" height="14" rx="6" fill={secondary} stroke={OUTLINE} strokeWidth="3.5" />
        </g>
      );

    case 'heart_pulse': {
      const beat = 1 + Math.sin(frame * 0.35) * 0.04;
      const ecgOffset = -((frame * 5) % 240);
      return (
        <g transform={`translate(120 118) scale(${beat}) translate(-120 -118)`}>
          <path
            d="M120 194 C60 152 38 112 38 82 C38 56 58 40 82 40 C100 40 112 52 120 64 C128 52 140 40 158 40 C182 40 202 56 202 82 C202 112 180 152 120 194 Z"
            fill={accent}
            stroke={OUTLINE}
            strokeWidth={SW}
            strokeLinejoin="round"
          />
          <polyline
            points="54,108 86,108 100,82 116,134 134,94 148,108 186,108"
            fill="none"
            stroke={cream}
            strokeWidth="6"
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeDasharray="160 60"
            strokeDashoffset={ecgOffset}
          />
        </g>
      );
    }

    case 'volcano_mountain':
      return (
        <g>
          <polygon points="30,194 92,78 148,78 210,194" fill="#8A7665" stroke={OUTLINE} strokeWidth={SW} strokeLinejoin="round" />
          <path d="M96 78 L112 124 L126 102 L144 132 L148 78 Z" fill={accent} stroke={OUTLINE} strokeWidth="3.5" strokeLinejoin="round" />
          <circle cx="110" cy="48" r="16" fill={cream} stroke={OUTLINE} strokeWidth="3.5" />
          <circle cx="134" cy="42" r="20" fill={secondary} stroke={OUTLINE} strokeWidth="3.5" />
        </g>
      );

    case 'sun_solar':
      return (
        <g>
          <circle cx="120" cy="120" r="48" fill={secondary} stroke={OUTLINE} strokeWidth={SW} />
          {[0, 45, 90, 135, 180, 225, 270, 315].map((deg) => (
            <line
              key={deg}
              x1="120"
              y1="38"
              x2="120"
              y2="56"
              stroke={OUTLINE}
              strokeWidth="6"
              strokeLinecap="round"
              transform={`rotate(${deg} 120 120)`}
            />
          ))}
        </g>
      );

    case 'water_wave':
      return (
        <g>
          <path d="M30 106 Q75 70 120 106 T210 106 L210 190 L30 190 Z" fill={accent} stroke={OUTLINE} strokeWidth={SW} strokeLinejoin="round" />
          <path d="M30 144 Q75 112 120 144 T210 144" fill="none" stroke={cream} strokeWidth="5.5" strokeLinecap="round" />
          <path d="M120 34 C138 56 144 74 120 82 C96 74 102 56 120 34 Z" fill={secondary} stroke={OUTLINE} strokeWidth="4" />
        </g>
      );

    case 'leaf_nature':
      return (
        <g>
          <path
            d="M54 182 C54 94 114 44 190 44 C190 122 140 182 54 182 Z"
            fill={accent}
            stroke={OUTLINE}
            strokeWidth={SW}
            strokeLinejoin="round"
          />
          <path d="M44 192 Q112 126 168 68" fill="none" stroke={OUTLINE} strokeWidth="5" strokeLinecap="round" />
          <line x1="98" y1="138" x2="98" y2="98" stroke={OUTLINE} strokeWidth="4" strokeLinecap="round" />
          <line x1="128" y1="108" x2="158" y2="108" stroke={OUTLINE} strokeWidth="4" strokeLinecap="round" />
        </g>
      );

    case 'rocket_launch': {
      const flameH = 200 + Math.sin(frame * 1.4) * 10;
      return (
        <g transform={`translate(0 ${Math.sin(frame / 6) * 3})`}>
          <polygon points="74,140 48,176 84,168" fill={secondary} stroke={OUTLINE} strokeWidth="4" strokeLinejoin="round" />
          <polygon points="166,140 192,176 156,168" fill={secondary} stroke={OUTLINE} strokeWidth="4" strokeLinejoin="round" />
          <path d="M120 30 C152 62 156 122 146 164 L94 164 C84 122 88 62 120 30 Z" fill={cream} stroke={OUTLINE} strokeWidth={SW} strokeLinejoin="round" />
          <circle cx="120" cy="96" r="18" fill={accent} stroke={OUTLINE} strokeWidth="4" />
          <polygon points={`104,164 136,164 120,${flameH}`} fill={secondary} stroke={OUTLINE} strokeWidth="4" strokeLinejoin="round" />
        </g>
      );
    }

    case 'magnifying_glass':
      return (
        <g transform={`translate(${Math.sin(frame / 14) * 7} ${Math.cos(frame / 14) * 4})`}>
          <line x1="146" y1="146" x2="196" y2="196" stroke={navy} strokeWidth="18" strokeLinecap="round" />
          <line x1="146" y1="146" x2="196" y2="196" stroke={OUTLINE} strokeWidth="5" strokeLinecap="round" />
          <circle cx="104" cy="104" r="56" fill={cream} stroke={OUTLINE} strokeWidth={SW} />
          <circle cx="104" cy="104" r="38" fill={accent} fillOpacity="0.22" stroke={OUTLINE} strokeWidth="3.5" />
          <path d="M84 86 Q96 74 114 78" fill="none" stroke={cream} strokeWidth="5" strokeLinecap="round" />
        </g>
      );

    case 'lightbulb_idea':
    default:
      return (
        <g>
          <path
            d="M120 40 C 80 40, 58 70, 58 102 C 58 128, 76 144, 86 160 L 154 160 C 164 144, 182 128, 182 102 C 182 70, 160 40, 120 40 Z"
            fill={secondary}
            stroke={OUTLINE}
            strokeWidth={SW}
            strokeLinejoin="round"
          />
          <rect x="92" y="160" width="56" height="20" rx="6" fill={cream} stroke={OUTLINE} strokeWidth="4" />
          <rect x="98" y="180" width="44" height="16" rx="8" fill={navy} stroke={OUTLINE} strokeWidth="4" />
          <path d="M104 104 L116 118 L138 90" fill="none" stroke={OUTLINE} strokeWidth="5.5" strokeLinecap="round" strokeLinejoin="round" />
        </g>
      );
  }
}

export const TopicSceneArt = ({
  prop,
  size = 250,
  showLabel = true,
  variant = 'card',
}: TopicSceneArtProps) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = springIn(frame, fps, 2, 16);
  const draw = lineDrawProgress(frame, fps, 4);
  const floatY = Math.sin(frame / 14) * 4;
  const moodColors = propMoodColors(prop.mood);
  const alertPulse =
    prop.mood === 'alert' ? 1 + Math.sin(frame * 0.45) * 0.04 : 1;

  const hasCustomLayers =
    prop.prop_kind === 'custom' && prop.layers && prop.layers.length > 0;

  if (variant === 'stage') {
    return (
      <div
        style={{
          position: 'relative',
          width: size,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'flex-end',
          opacity: enter,
          transform: `scale(${prop.scale * alertPulse * (0.9 + 0.1 * enter)}) rotate(${prop.rotation}deg)`,
          flexShrink: 0,
        }}
      >
        {showLabel && prop.label ? (
          <div
            style={{
              marginBottom: 4,
              zIndex: 3,
              padding: '5px 16px',
              borderRadius: 12,
              backgroundColor: EDITORIAL.white,
              border: `3px solid ${EDITORIAL.ink}`,
              boxShadow: EDITORIAL.hardShadowSm,
              color: EDITORIAL.ink,
              fontSize: 18,
              fontWeight: 900,
              letterSpacing: 0.3,
              maxWidth: size + 24,
              overflow: 'hidden',
              whiteSpace: 'nowrap',
              textOverflow: 'ellipsis',
            }}
          >
            {prop.label}
          </div>
        ) : null}

        <div
          style={{
            position: 'relative',
            width: size * 0.88,
            height: size * 0.88,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            transform: `translateY(${floatY * 0.45}px)`,
          }}
        >
          <svg
            viewBox="0 0 240 240"
            width="100%"
            height="100%"
            style={{overflow: 'visible'}}
          >
            <ellipse
              cx="120"
              cy="226"
              rx="86"
              ry="10"
              fill={EDITORIAL.ink}
              opacity="0.24"
            />
            {hasCustomLayers
              ? prop.layers.map((layer, index) => renderCustomLayer(layer, index, draw))
              : renderBuiltInProp(prop.prop_kind, prop.mood, draw, frame)}
          </svg>

          {prop.mood !== 'normal' ? (
            <div
              style={{
                position: 'absolute',
                top: 4,
                right: 4,
                width: 34,
                height: 34,
                borderRadius: '50%',
                backgroundColor: moodColors.badgeBg,
                border: `3px solid ${EDITORIAL.ink}`,
                boxShadow: EDITORIAL.hardShadowSm,
                color: moodColors.badgeText,
                fontSize: 18,
                fontWeight: 900,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              {prop.mood === 'alert' ? '!' : '✓'}
            </div>
          ) : null}
        </div>
      </div>
    );
  }

  return (
    <div
      style={{
        position: 'relative',
        width: size,
        height: size,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        opacity: enter,
        transform: `scale(${prop.scale * alertPulse * (0.88 + 0.12 * enter)}) translateY(${floatY}px) rotate(${prop.rotation}deg)`,
        flexShrink: 0,
      }}
    >
      <div
        style={{
          position: 'relative',
          width: size * 0.88,
          height: size * 0.88,
          borderRadius: 28,
          backgroundColor: moodColors.tint,
          border: `${EDITORIAL.outlineWidth}px solid ${EDITORIAL.ink}`,
          boxShadow: EDITORIAL.hardShadow,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          padding: 12,
        }}
      >
        <svg viewBox="0 0 240 240" width="100%" height="100%">
          {hasCustomLayers
            ? prop.layers.map((layer, index) => renderCustomLayer(layer, index, draw))
            : renderBuiltInProp(prop.prop_kind, prop.mood, draw, frame)}
        </svg>

        {prop.mood !== 'normal' ? (
          <div
            style={{
              position: 'absolute',
              top: -12,
              right: -12,
              width: 38,
              height: 38,
              borderRadius: '50%',
              backgroundColor: moodColors.badgeBg,
              border: `3px solid ${EDITORIAL.ink}`,
              boxShadow: EDITORIAL.hardShadowSm,
              color: moodColors.badgeText,
              fontSize: 20,
              fontWeight: 900,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            {prop.mood === 'alert' ? '!' : '✓'}
          </div>
        ) : null}
      </div>

      {showLabel && prop.label ? (
        <div
          style={{
            marginTop: -16,
            zIndex: 3,
            padding: '5px 14px',
            borderRadius: 999,
            backgroundColor: EDITORIAL.cardCream,
            border: `3px solid ${EDITORIAL.ink}`,
            boxShadow: EDITORIAL.hardShadowSm,
            color: EDITORIAL.ink,
            fontSize: 18,
            fontWeight: 800,
            maxWidth: size + 20,
            overflow: 'hidden',
            whiteSpace: 'nowrap',
            textOverflow: 'ellipsis',
          }}
        >
          {prop.label}
        </div>
      ) : null}
    </div>
  );
};
