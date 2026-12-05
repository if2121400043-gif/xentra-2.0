import type {CSSProperties} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';

import type {BackgroundVariant} from '../types/production';
import {mixHex, withAlpha} from '../config/theme';
import {makeSeededPoints} from '../utils/random';

interface Backdrop25DProps {
  variant: BackgroundVariant;
  accent: string;
  secondary: string;
  background: string;
  sceneIndex: number;
}

const gridStyle = (accent: string, frame: number): CSSProperties => {
  const offset = (frame * 1.6) % 88;
  return {
    position: 'absolute',
    left: '-38%',
    right: '-38%',
    bottom: -160,
    height: 1220,
    transform: 'rotateX(64deg)',
    transformOrigin: 'bottom center',
    backgroundImage: `linear-gradient(${withAlpha(
      accent,
      0.42,
    )} 2px, transparent 2px), linear-gradient(90deg, ${withAlpha(
      accent,
      0.42,
    )} 2px, transparent 2px)`,
    backgroundSize: '88px 88px',
    backgroundPosition: `0px ${offset}px`,
    opacity: 0.5,
    maskImage: 'linear-gradient(to top, rgba(0,0,0,1) 15%, transparent 82%)',
    WebkitMaskImage:
      'linear-gradient(to top, rgba(0,0,0,1) 15%, transparent 82%)',
  };
};

export const Backdrop25D = ({
  variant,
  accent,
  secondary,
  background,
  sceneIndex,
}: Backdrop25DProps) => {
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const time = frame / fps;
  const points = makeSeededPoints(44, sceneIndex * 977 + 31);
  const base = `linear-gradient(155deg, ${background} 0%, ${mixHex(
    background,
    '#0B1024',
    0.7,
  )} 46%, ${mixHex(background, accent, 0.1)} 100%)`;

  return (
    <AbsoluteFill style={{backgroundColor: background, overflow: 'hidden'}}>
      <AbsoluteFill style={{background: base}} />

      {variant === 'grid' ? (
        <AbsoluteFill style={{perspective: 1200}}>
          <div style={gridStyle(accent, frame)} />
          <div
            style={{
              position: 'absolute',
              left: '8%',
              right: '8%',
              top: '32%',
              height: 360,
              background: `radial-gradient(ellipse at center, ${withAlpha(
                accent,
                0.3,
              )} 0%, transparent 68%)`,
              filter: 'blur(32px)',
            }}
          />
        </AbsoluteFill>
      ) : null}

      {variant === 'aurora' ? (
        <AbsoluteFill style={{filter: 'blur(46px)'}}>
          {[0, 1, 2].map((index) => {
            const size = 640 + index * 150;
            const x =
              width * (0.18 + index * 0.27) +
              Math.sin(time * 0.34 + index * 1.7) * 120;
            const y =
              height * (0.22 + index * 0.16) +
              Math.cos(time * 0.29 + index) * 90;
            const color = index === 1 ? secondary : accent;
            return (
              <div
                key={index}
                style={{
                  position: 'absolute',
                  left: x - size / 2,
                  top: y - size / 2,
                  width: size,
                  height: size,
                  borderRadius: '50%',
                  background: `radial-gradient(circle, ${withAlpha(
                    color,
                    0.42,
                  )} 0%, ${withAlpha(color, 0.12)} 42%, transparent 72%)`,
                  opacity: 0.9 - index * 0.12,
                }}
              />
            );
          })}
        </AbsoluteFill>
      ) : null}

      {variant === 'orb' ? (
        <AbsoluteFill>
          <div
            style={{
              position: 'absolute',
              left: width / 2 - 310,
              top: height * 0.12,
              width: 620,
              height: 620,
              borderRadius: '50%',
              background: `conic-gradient(from ${frame * 0.35}deg, ${withAlpha(
                accent,
                0.08,
              )}, ${withAlpha(accent, 0.55)}, ${withAlpha(
                secondary,
                0.18,
              )}, ${withAlpha(accent, 0.08)})`,
              maskImage: 'radial-gradient(circle, transparent 58%, black 60%)',
              WebkitMaskImage:
                'radial-gradient(circle, transparent 58%, black 60%)',
              opacity: 0.75,
            }}
          />
          <div
            style={{
              position: 'absolute',
              left: width / 2 - 250,
              top: height * 0.12 + 60,
              width: 500,
              height: 500,
              borderRadius: '50%',
              background: `radial-gradient(circle at 35% 28%, ${withAlpha(
                '#FFFFFF',
                0.28,
              )} 0%, ${withAlpha(accent, 0.34)} 18%, ${withAlpha(
                secondary,
                0.16,
              )} 48%, transparent 70%)`,
              boxShadow: `0 0 140px ${withAlpha(accent, 0.35)}`,
              opacity: 0.8,
            }}
          />
          {[0, 1, 2].map((index) => {
            const angle = time * (0.3 + index * 0.11) + index * 2.1;
            const radius = 330 + index * 24;
            return (
              <div
                key={index}
                style={{
                  position: 'absolute',
                  left: width / 2 + Math.cos(angle) * radius - 8,
                  top:
                    height * 0.12 +
                    310 +
                    Math.sin(angle) * radius * 0.42 -
                    8,
                  width: 16,
                  height: 16,
                  borderRadius: '50%',
                  background: index === 1 ? secondary : accent,
                  boxShadow: `0 0 26px ${withAlpha(accent, 0.8)}`,
                  opacity: 0.8,
                }}
              />
            );
          })}
        </AbsoluteFill>
      ) : null}

      {variant === 'particles' ? (
        <AbsoluteFill>
          {points.map((point, index) => {
            const y =
              (point.y * height + frame * point.speed * 0.65) % (height + 80);
            const x =
              point.x * width +
              Math.sin(frame * 0.012 + index * 0.7) * 34;
            const color = index % 3 === 0 ? secondary : accent;
            return (
              <div
                key={index}
                style={{
                  position: 'absolute',
                  left: x,
                  top: y - 40,
                  width: point.size,
                  height: point.size,
                  borderRadius: '50%',
                  background: color,
                  opacity: point.opacity,
                  boxShadow: `0 0 ${point.size * 4}px ${withAlpha(
                    color,
                    0.5,
                  )}`,
                }}
              />
            );
          })}
        </AbsoluteFill>
      ) : null}

      {variant === 'waves' ? (
        <AbsoluteFill>
          <svg
            width={width}
            height={height}
            viewBox={`0 0 ${width} ${height}`}
            style={{position: 'absolute', inset: 0}}
          >
            {[0, 1, 2].map((index) => {
              const amplitude = 70 + index * 36;
              const baseline = height * (0.42 + index * 0.11);
              const phase = time * (0.45 + index * 0.13) + index * 1.9;
              const color = index === 1 ? secondary : accent;
              const path = `M -80 ${baseline + Math.sin(phase) * amplitude} C ${
                width * 0.22
              } ${baseline + Math.sin(phase + 0.8) * amplitude}, ${
                width * 0.38
              } ${baseline + Math.sin(phase + 2.1) * amplitude}, ${
                width * 0.55
              } ${baseline + Math.sin(phase + 1.2) * amplitude} S ${
                width * 0.86
              } ${baseline + Math.sin(phase + 2.8) * amplitude}, ${
                width + 80
              } ${baseline + Math.sin(phase + 0.5) * amplitude}`;
              return (
                <path
                  key={index}
                  d={path}
                  fill="none"
                  stroke={color}
                  strokeWidth={2 + index}
                  opacity={0.32 - index * 0.07}
                />
              );
            })}
          </svg>
          <div
            style={{
              position: 'absolute',
              left: 0,
              right: 0,
              bottom: 0,
              height: height * 0.55,
              background: `linear-gradient(to top, ${withAlpha(
                accent,
                0.16,
              )} 0%, transparent 70%)`,
            }}
          />
        </AbsoluteFill>
      ) : null}

      {variant === 'nebula' ? (
        <AbsoluteFill style={{filter: 'blur(38px)'}}>
          {[0, 1, 2, 3].map((index) => {
            const size = 500 + index * 120;
            const x =
              width * (0.22 + (index % 2) * 0.48) +
              Math.sin(time * 0.22 + index * 1.4) * 100;
            const y =
              height * (0.16 + Math.floor(index / 2) * 0.28) +
              Math.cos(time * 0.18 + index) * 80;
            const color = index % 2 === 0 ? accent : secondary;
            return (
              <div
                key={index}
                style={{
                  position: 'absolute',
                  left: x - size / 2,
                  top: y - size / 2,
                  width: size,
                  height: size,
                  borderRadius: '50%',
                  background: `radial-gradient(circle, ${withAlpha(
                    color,
                    0.3,
                  )} 0%, ${withAlpha(color, 0.08)} 48%, transparent 72%)`,
                }}
              />
            );
          })}
          {points.slice(0, 28).map((point, index) => (
            <div
              key={index}
              style={{
                position: 'absolute',
                left: point.x * width,
                top: point.y * height,
                width: 3,
                height: 3,
                borderRadius: '50%',
                background: '#FFFFFF',
                opacity: point.opacity * 0.7,
              }}
            />
          ))}
        </AbsoluteFill>
      ) : null}

      {variant === 'spotlight' ? (
        <AbsoluteFill>
          <div
            style={{
              position: 'absolute',
              left: width * 0.16,
              top: -80,
              width: width * 0.68,
              height: 1250,
              background: `linear-gradient(to bottom, ${withAlpha(
                accent,
                0.42,
              )} 0%, ${withAlpha(accent, 0.08)} 56%, transparent 100%)`,
              clipPath: 'polygon(32% 0%, 68% 0%, 100% 100%, 0% 100%)',
              filter: 'blur(8px)',
              opacity: 0.55,
            }}
          />
          <div
            style={{
              position: 'absolute',
              left: width / 2 - 260,
              top: height * 0.16,
              width: 520,
              height: 180,
              borderRadius: '50%',
              background: `radial-gradient(ellipse, ${withAlpha(
                accent,
                0.36,
              )} 0%, transparent 70%)`,
              filter: 'blur(26px)',
            }}
          />
        </AbsoluteFill>
      ) : null}

      <AbsoluteFill style={{perspective: 1200, opacity: 0.7}}>
        {[0, 1, 2].map((index) => {
          const drift = Math.sin(time * 0.26 + index * 1.9);
          const panelWidth = 360 + index * 90;
          const panelHeight = 520 + index * 120;
          const left = index === 1 ? width * 0.68 : width * 0.02;
          const top = height * (0.2 + index * 0.22);
          return (
            <div
              key={index}
              style={{
                position: 'absolute',
                left: left + drift * 26,
                top: top + Math.cos(time * 0.21 + index) * 18,
                width: panelWidth,
                height: panelHeight,
                borderRadius: 42,
                border: `1px solid ${withAlpha(accent, 0.13)}`,
                background: `linear-gradient(145deg, ${withAlpha(
                  '#FFFFFF',
                  0.035,
                )} 0%, transparent 70%)`,
                transform: `translate3d(0,0,${-220 - index * 90}px) rotateY(${
                  index === 1 ? -18 : 16
                }deg) rotateX(8deg)`,
                boxShadow: `0 30px 80px ${withAlpha('#000000', 0.25)}`,
              }}
            />
          );
        })}
      </AbsoluteFill>

      <AbsoluteFill
        style={{
          background: `linear-gradient(180deg, ${withAlpha(
            '#020617',
            0.18,
          )} 0%, ${withAlpha('#020617', 0.04)} 36%, ${withAlpha(
            '#020617',
            0.72,
          )} 100%)`,
        }}
      />
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at 50% 44%, transparent 0%, ${withAlpha(
            '#020617',
            0.34,
          )} 78%, ${withAlpha('#020617', 0.7)} 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};
