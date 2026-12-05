import {useLayoutEffect, useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';

import {mixHex} from '../../config/theme';
import type {
  DioramaCamera,
  DioramaConfig,
  DioramaLighting,
  Scene,
  Theme,
} from '../../types/production';
import {DioramaEnvironment} from './DioramaEnvironment';
import {DioramaProps} from './DioramaProps';
import {clamp01, smoothstep} from './palette';

interface DioramaWorldProps {
  scene: Scene;
  frame: number;
  theme: Theme;
}

interface Pose {
  position: [number, number, number];
  target: [number, number, number];
  fov: number;
}

const cameraPose = (
  camera: DioramaCamera,
  progress: number,
  frame: number,
): Pose => {
  const ease = smoothstep(progress);
  const swayX = Math.sin(frame / 47) * 0.035;
  const swayY = Math.cos(frame / 61) * 0.025;

  switch (camera) {
    case 'push_in':
      return {
        position: [0.2 + swayX, 4.75 - ease * 0.55 + swayY, 12.9 - ease * 2.4],
        target: [0, 2.55, 0],
        fov: 46,
      };
    case 'orbit': {
      const angle = -0.26 + ease * 0.52;
      return {
        position: [
          Math.sin(angle) * 12.4 + swayX,
          4.7 + swayY,
          Math.cos(angle) * 12.4,
        ],
        target: [0, 2.5, 0],
        fov: 46,
      };
    }
    case 'top_down':
      return {
        position: [0.1 + swayX, 13.4 - ease * 0.7, 5.4],
        target: [0, 0.35, 0.9],
        fov: 44,
      };
    case 'macro':
      return {
        position: [0.35 + swayX, 2.5 + swayY, 6.7 - ease * 0.45],
        target: [0, 1.5, 0],
        fov: 50,
      };
    case 'pan_left':
      return {
        position: [2.5 - ease * 5 + swayX, 4.4 + swayY, 12.4],
        target: [0, 2.45, 0],
        fov: 46,
      };
    case 'pan_right':
      return {
        position: [-2.5 + ease * 5 + swayX, 4.4 + swayY, 12.4],
        target: [0, 2.45, 0],
        fov: 46,
      };
    case 'rise':
      return {
        position: [0.15 + swayX, 2.9 + ease * 4.1 + swayY, 12.6],
        target: [0, 2.5, 0],
        fov: 46,
      };
    case 'static':
    default:
      return {
        position: [0.5 + swayX, 4.5 + swayY, 12.4],
        target: [0, 2.5, 0],
        fov: 46,
      };
  }
};

const CameraRig = ({
  camera,
  environment,
  frame,
  durationInFrames,
}: {
  camera: DioramaCamera;
  environment: DioramaConfig['environment'];
  frame: number;
  durationInFrames: number;
}) => {
  const {camera: threeCamera} = useThree();
  const progress = clamp01(frame / Math.max(1, durationInFrames - 1));
  const pose = cameraPose(camera, progress, frame);

  useLayoutEffect(() => {
    if (environment === 'ocean_floor' && camera !== 'top_down') {
      pose.position[1] = Math.max(1.35, pose.position[1] - 2.15);
      pose.target[1] = 1.15;
    }
    if (environment === 'space') {
      pose.position[1] += 0.4;
    }

    threeCamera.position.set(
      pose.position[0],
      pose.position[1],
      pose.position[2],
    );
    threeCamera.lookAt(pose.target[0], pose.target[1], pose.target[2]);
    if (threeCamera instanceof THREE.PerspectiveCamera) {
      threeCamera.fov = pose.fov;
      threeCamera.updateProjectionMatrix();
    }
  }, [camera, environment, frame, pose, threeCamera]);

  return null;
};

const LightingRig = ({
  lighting,
  theme,
}: {
  lighting: DioramaLighting;
  theme: Theme;
}) => {
  switch (lighting) {
    case 'day':
      return (
        <>
          <ambientLight intensity={0.82} color="#FFF4E2" />
          <hemisphereLight args={['#9FD3D8', '#D5CEC3', 0.95]} />
          <directionalLight position={[7, 12, 6]} intensity={2.1} color="#FFE3B8" />
          <directionalLight position={[-6, 6, -4]} intensity={0.45} color="#9FD3D8" />
        </>
      );
    case 'sunset':
      return (
        <>
          <ambientLight intensity={0.62} color="#FFD7A0" />
          <hemisphereLight args={['#F2C879', '#5A3E33', 0.8]} />
          <directionalLight position={[8, 6, 5]} intensity={2.4} color="#FFB26B" />
          <directionalLight position={[-7, 4, -3]} intensity={0.6} color="#B5533C" />
          <pointLight position={[0, 5, -2]} intensity={0.4} color="#F2C879" />
        </>
      );
    case 'underwater':
      return (
        <>
          <ambientLight intensity={0.72} color="#8FD8E0" />
          <hemisphereLight args={['#8FD8E0', '#0E3A4A', 0.9]} />
          <directionalLight position={[3, 12, 4]} intensity={1.35} color="#BFF4FF" />
          <pointLight position={[0, 5, 3]} intensity={1.2} color={theme.primary} />
        </>
      );
    case 'night':
      return (
        <>
          <ambientLight intensity={0.62} color="#8FB2D8" />
          <hemisphereLight args={['#0A1420', '#0E2230', 0.85]} />
          <directionalLight position={[4, 8, 5]} intensity={1.35} color="#A9C7FF" />
          <pointLight position={[-4, 4, 2]} intensity={0.65} color="#F5B942" />
          <pointLight position={[0, 3.2, 8]} intensity={0.5} color="#FFF1D6" />
        </>
      );
    case 'studio':
    default:
      return (
        <>
          <ambientLight intensity={0.85} color="#FFFFFF" />
          <hemisphereLight args={['#E8F1F2', '#3A4650', 0.9]} />
          <directionalLight position={[5, 10, 6]} intensity={1.75} color="#FFF8EE" />
          <pointLight position={[-6, 5, 3]} intensity={0.6} color={theme.secondary} />
          <pointLight position={[6, 4, 2]} intensity={0.55} color={theme.accent} />
        </>
      );
  }
};

const SkyBackdrop = ({
  diorama,
  theme,
  lighting,
}: {
  diorama: DioramaConfig;
  theme: Theme;
  lighting: DioramaLighting;
}) => {
  const uniforms = useMemo(() => {
    const top =
      lighting === 'night'
        ? mixHex(diorama.sky_color, theme.text, 0.1)
        : mixHex(diorama.sky_color, theme.secondary, 0.18);
    const bottom =
      lighting === 'sunset'
        ? mixHex(diorama.sky_color, '#B5533C', 0.42)
        : lighting === 'night'
          ? mixHex(diorama.sky_color, '#000000', 0.32)
          : mixHex(diorama.sky_color, '#000000', 0.12);
    return {
      topColor: {value: new THREE.Color(top)},
      bottomColor: {value: new THREE.Color(bottom)},
    };
  }, [diorama.sky_color, lighting, theme.secondary, theme.text]);

  return (
    <mesh position={[0, 9, -30]} renderOrder={-1}>
      <planeGeometry args={[140, 90]} />
      <shaderMaterial
        uniforms={uniforms}
        depthWrite={false}
        depthTest={false}
        toneMapped={false}
        vertexShader={`
          varying vec2 vUv;
          void main() {
            vUv = uv;
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
          }
        `}
        fragmentShader={`
          varying vec2 vUv;
          uniform vec3 topColor;
          uniform vec3 bottomColor;
          void main() {
            vec3 color = mix(bottomColor, topColor, smoothstep(0.0, 1.0, vUv.y));
            gl_FragColor = vec4(color, 1.0);
          }
        `}
      />
    </mesh>
  );
};

const SunGlow = ({
  diorama,
  lighting,
}: {
  diorama: DioramaConfig;
  lighting: DioramaLighting;
}) => {
  if (lighting !== 'day' && lighting !== 'sunset') {
    return null;
  }
  const color = lighting === 'sunset' ? '#FFB26B' : diorama.accent_color;
  return (
    <group position={[-7.5, 9.5, -22]}>
      <mesh>
        <circleGeometry args={[2.4, 32]} />
        <meshBasicMaterial color={color} transparent opacity={0.65} />
      </mesh>
      <mesh position={[0, 0, -0.1]}>
        <circleGeometry args={[4.2, 32]} />
        <meshBasicMaterial color={color} transparent opacity={0.14} />
      </mesh>
    </group>
  );
};

export const DioramaWorld = ({scene, frame, theme}: DioramaWorldProps) => {
  const diorama = scene.diorama;
  const fogNear = Math.max(4.5, 9.5 - diorama.fog * 6);
  const fogFar = Math.max(16, 32 - diorama.fog * 15);
  const fogColor =
    diorama.lighting === 'sunset'
      ? mixHex(diorama.sky_color, '#B5533C', 0.42)
      : diorama.lighting === 'night'
        ? mixHex(diorama.sky_color, '#000000', 0.32)
        : mixHex(diorama.sky_color, '#000000', 0.12);

  return (
    <>
      <fog attach="fog" args={[fogColor, fogNear, fogFar]} />
      <SkyBackdrop
        diorama={diorama}
        theme={theme}
        lighting={diorama.lighting}
      />
      <SunGlow diorama={diorama} lighting={diorama.lighting} />
      <CameraRig
        camera={diorama.camera}
        environment={diorama.environment}
        frame={frame}
        durationInFrames={scene.duration_in_frames}
      />
      <LightingRig lighting={diorama.lighting} theme={theme} />
      <DioramaEnvironment diorama={diorama} theme={theme} frame={frame} />
      <DioramaProps diorama={diorama} theme={theme} frame={frame} />
    </>
  );
};
