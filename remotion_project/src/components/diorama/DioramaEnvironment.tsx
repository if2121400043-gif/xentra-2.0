import {useLayoutEffect, useMemo, useRef} from 'react';
import * as THREE from 'three';

import {mixHex} from '../../config/theme';
import type {DioramaConfig, Theme} from '../../types/production';

interface EnvironmentProps {
  diorama: DioramaConfig;
  theme: Theme;
  frame: number;
}

const GroundDisc = ({
  color,
  radius = 8,
  height = 1.1,
}: {
  color: string;
  radius?: number;
  height?: number;
}) => (
  <group>
    <mesh position={[0, -height / 2, 0]}>
      <cylinderGeometry args={[radius, radius * 1.04, height, 48, 1]} />
      <meshStandardMaterial color={color} roughness={0.95} flatShading />
    </mesh>
    <mesh position={[0, 0.002, 0]} rotation-x={-Math.PI / 2}>
      <circleGeometry args={[radius, 48]} />
      <meshStandardMaterial color={color} roughness={0.92} flatShading />
    </mesh>
  </group>
);

const WaterPlane = ({
  color,
  y = 0,
  frame,
  opacity = 1,
  size = 30,
}: {
  color: string;
  y?: number;
  frame: number;
  opacity?: number;
  size?: number;
}) => {
  const geometry = useRef<THREE.PlaneGeometry>(null);

  useLayoutEffect(() => {
    const positions = geometry.current?.getAttribute('position');
    if (!positions) {
      return;
    }
    for (let index = 0; index < positions.count; index += 1) {
      const x = positions.getX(index);
      const z = positions.getY(index);
      positions.setZ(
        index,
        Math.sin(x * 0.72 + frame * 0.045) * 0.075 +
          Math.cos(z * 0.9 + frame * 0.032) * 0.055,
      );
    }
    positions.needsUpdate = true;
  }, [frame]);

  return (
    <mesh rotation-x={-Math.PI / 2} position={[0, y, 0]}>
      <planeGeometry ref={geometry} args={[size, size, 28, 28]} />
      <meshStandardMaterial
        color={color}
        transparent
        opacity={opacity}
        roughness={0.24}
        metalness={0.12}
        flatShading
      />
    </mesh>
  );
};

const WINDOW_BARS: {
  position: [number, number, number];
  size: [number, number, number];
}[] = [
  {position: [2.2, 6.75, -6.98], size: [5.1, 0.14, 0.12]},
  {position: [2.2, 3.45, -6.98], size: [5.1, 0.14, 0.12]},
  {position: [-0.35, 5.1, -6.98], size: [0.14, 3.4, 0.12]},
  {position: [4.75, 5.1, -6.98], size: [0.14, 3.4, 0.12]},
];

const Room = ({diorama, theme, frame}: EnvironmentProps) => {
  const wall = mixHex(theme.surface, theme.background, 0.42);
  const floor = mergeFloor(diorama.ground_color, theme.background);
  return (
    <group>
      <GroundDisc color={floor} />
      <mesh position={[0, 4.4, -7.2]}>
        <boxGeometry args={[17, 9.2, 0.3]} />
        <meshStandardMaterial color={wall} roughness={0.94} flatShading />
      </mesh>
      <mesh position={[-8.4, 4.2, -1.6]} rotation-y={Math.PI / 2}>
        <boxGeometry args={[11, 8.8, 0.25]} />
        <meshStandardMaterial color={wall} roughness={0.94} flatShading />
      </mesh>
      <mesh position={[2.2, 5.1, -7.02]}>
        <planeGeometry args={[4.8, 3.1]} />
        <meshStandardMaterial
          color={mixHex(theme.secondary, theme.background, 0.22)}
          emissive={mixHex(theme.secondary, theme.background, 0.22)}
          emissiveIntensity={0.3}
          roughness={0.35}
        />
      </mesh>
      {WINDOW_BARS.map((bar, index) => (
        <mesh key={`window-${index}`} position={bar.position}>
          <boxGeometry args={bar.size} />
          <meshStandardMaterial color={theme.surface} roughness={0.8} />
        </mesh>
      ))}
      <mesh position={[-3.4, 1.15, -3.9]}>
        <boxGeometry args={[4.6, 0.14, 1.5]} />
        <meshStandardMaterial color={theme.surface} roughness={0.85} flatShading />
      </mesh>
      {[-5.3, -1.5].map((x) => (
        <mesh key={`leg-${x}`} position={[x, 0.56, -3.9]}>
          <boxGeometry args={[0.12, 1.1, 0.12]} />
          <meshStandardMaterial color={theme.surface} roughness={0.85} />
        </mesh>
      ))}
      <mesh position={[-4.3, 3.4, -6.8]}>
        <boxGeometry args={[2.4, 0.1, 0.7]} />
        <meshStandardMaterial color={theme.surface} roughness={0.85} />
      </mesh>
      {Array.from({length: 3}).map((_, index) => (
        <mesh
          key={`book-${index}`}
          position={[-4.95 + index * 0.42, 3.55, -6.8]}
          rotation-z={0.04 * (index - 1)}
        >
          <boxGeometry args={[0.24, 0.28, 0.18]} />
          <meshStandardMaterial
            color={
              index === 0
                ? diorama.accent_color
                : index === 1
                  ? theme.primary
                  : theme.text
            }
            roughness={0.8}
          />
        </mesh>
      ))}
      <DustMotes frame={frame} color={theme.secondary} />
    </group>
  );
};

const mergeFloor = (floor: string, background: string): string =>
  mixHex(floor, background, 0.18);

const DustMotes = ({frame, color}: {frame: number; color: string}) => (
  <group>
    {Array.from({length: 14}).map((_, index) => {
      const x = -4 + ((index * 37) % 80) / 10;
      const y = 1 + ((index * 53) % 38) / 10 + Math.sin(frame / 60 + index) * 0.12;
      const z = -2 + ((index * 29) % 50) / 10;
      return (
        <mesh key={`mote-${index}`} position={[x, y, z]}>
          <sphereGeometry args={[0.022, 4, 4]} />
          <meshBasicMaterial color={color} transparent opacity={0.35} />
        </mesh>
      );
    })}
  </group>
);

const Island = ({diorama, theme, frame}: EnvironmentProps) => {
  const water = mixHex(theme.primary, theme.secondary, 0.3);
  const distant = mixHex(theme.primary, theme.background, 0.52);
  return (
    <group>
      <WaterPlane color={water} y={-0.42} frame={frame} opacity={1} size={120} />
      <mesh position={[0, -0.1, 0]}>
        <cylinderGeometry args={[6, 6.5, 0.9, 40, 1]} />
        <meshStandardMaterial
          color={diorama.ground_color}
          roughness={0.96}
          flatShading
        />
      </mesh>
      <mesh position={[0, 0.36, 0]} rotation-x={-Math.PI / 2}>
        <circleGeometry args={[5.5, 40]} />
        <meshStandardMaterial
          color={diorama.ground_color}
          roughness={0.94}
          flatShading
        />
      </mesh>
      <mesh position={[0, 0.4, 0]} rotation-x={-Math.PI / 2}>
        <torusGeometry args={[6.1, 0.09, 5, 48]} />
        <meshStandardMaterial
          color={theme.secondary}
          emissive={theme.secondary}
          emissiveIntensity={0.18}
          transparent
          opacity={0.55}
        />
      </mesh>
      {[
        {position: [-7.5, 0, -10] as const, scale: 2.2},
        {position: [8.5, 0, -13] as const, scale: 1.6},
        {position: [-11, 0, -16] as const, scale: 3.1},
      ].map((island, index) => (
        <mesh
          key={`distant-island-${index}`}
          position={island.position}
          scale={[island.scale, island.scale * 0.55, island.scale]}
        >
          <coneGeometry args={[1, 1.4, 5]} />
          <meshStandardMaterial color={distant} roughness={1} flatShading />
        </mesh>
      ))}
      <Cloud x={-4.5} y={6.4} z={-14} color={theme.text} />
      <Cloud x={5.2} y={7.2} z={-18} color={theme.text} scale={0.8} />
    </group>
  );
};

const Cloud = ({
  x,
  y,
  z,
  color,
  scale = 1,
}: {
  x: number;
  y: number;
  z: number;
  color: string;
  scale?: number;
}) => (
  <group position={[x, y, z]} scale={scale}>
    {[
      [-0.8, 0, 0],
      [0, 0.18, 0],
      [0.8, -0.04, 0],
    ].map((offset, index) => (
      <mesh key={`cloud-${index}`} position={offset as [number, number, number]}>
        <sphereGeometry args={[0.62 - index * 0.06, 8, 6]} />
        <meshStandardMaterial
          color={color}
          transparent
          opacity={0.72}
          roughness={1}
          flatShading
        />
      </mesh>
    ))}
  </group>
);

const OceanSurface = ({theme, frame}: EnvironmentProps) => {
  const water = mixHex(theme.primary, theme.secondary, 0.28);
  return (
    <group>
      <WaterPlane color={water} y={-0.06} frame={frame} opacity={1} size={120} />
      <mesh position={[0, 0.02, 0]} rotation-x={-Math.PI / 2}>
        <torusGeometry args={[10, 0.05, 5, 64]} />
        <meshBasicMaterial color={theme.secondary} transparent opacity={0.22} />
      </mesh>
      <mesh position={[0, 0.015, 0]} rotation-x={-Math.PI / 2}>
        <torusGeometry args={[16, 0.04, 5, 64]} />
        <meshBasicMaterial color={theme.secondary} transparent opacity={0.14} />
      </mesh>
    </group>
  );
};

const OceanFloor = ({diorama, theme, frame}: EnvironmentProps) => {
  const water = mixHex(theme.primary, theme.secondary, 0.24);
  return (
    <group>
      <GroundDisc color={diorama.ground_color} radius={9} height={1.4} />
      <WaterPlane color={water} y={6.2} frame={frame} opacity={0.32} size={100} />      {[
        {position: [-5.2, 0.35, -2.2] as [number, number, number], scale: 0.9},
        {position: [4.8, 0.3, -3.4] as [number, number, number], scale: 1.2},
        {position: [-3.6, 0.25, 2.6] as [number, number, number], scale: 0.7},
        {position: [3.4, 0.28, 2.2] as [number, number, number], scale: 0.8},
        {position: [0.2, 0.2, -5.2] as [number, number, number], scale: 1.1},
      ].map((rock, index) => (
        <mesh
          key={`seabed-rock-${index}`}
          position={rock.position}
          scale={[rock.scale, rock.scale * 0.7, rock.scale * 0.9]}
        >
          <dodecahedronGeometry args={[0.7, 0]} />
          <meshStandardMaterial
            color={mixHex(diorama.ground_color, theme.background, 0.18)}
            roughness={1}
            flatShading
          />
        </mesh>
      ))}
      {Array.from({length: 9}).map((_, index) => {
        const x = -5.6 + ((index * 41) % 112) / 10;
        const z = -4.6 + ((index * 67) % 92) / 10;
        const height = 0.7 + ((index * 13) % 9) / 10;
        const sway = Math.sin(frame / 38 + index) * 0.09;
        return (
          <mesh
            key={`seaweed-${index}`}
            position={[x, height / 2, z]}
            rotation-z={sway}
          >
            <coneGeometry args={[0.09, height, 4]} />
            <meshStandardMaterial
              color={index % 2 === 0 ? theme.success : theme.primary}
              roughness={0.9}
              flatShading
            />
          </mesh>
        );
      })}
      <Bubbles frame={frame} color={theme.secondary} />
      <mesh position={[0, 5.9, -3]} rotation-x={Math.PI / 2}>
        <planeGeometry args={[10, 6]} />
        <meshBasicMaterial
          color={theme.secondary}
          transparent
          opacity={0.08}
          side={THREE.DoubleSide}
        />
      </mesh>
    </group>
  );
};

const Bubbles = ({frame, color}: {frame: number; color: string}) => (
  <group>
    {Array.from({length: 12}).map((_, index) => {
      const x = -4 + ((index * 47) % 80) / 10;
      const z = -3.5 + ((index * 31) % 60) / 10;
      const base = ((index * 23) % 50) / 10;
      const y = 0.6 + ((base + frame * 0.025) % 5.2);
      return (
        <mesh key={`bubble-${index}`} position={[x, y, z]}>
          <sphereGeometry args={[0.035 + (index % 3) * 0.012, 5, 5]} />
          <meshBasicMaterial color={color} transparent opacity={0.35} />
        </mesh>
      );
    })}
  </group>
);

const Datacenter = ({diorama, theme, frame}: EnvironmentProps) => {
  const floor = mergeFloor(diorama.ground_color, theme.background);
  return (
    <group>
      <GroundDisc color={floor} />
      <mesh position={[0, 4.6, -8.2]}>
        <boxGeometry args={[18, 9.2, 0.3]} />
        <meshStandardMaterial
          color={mixHex(theme.background, theme.surface, 0.4)}
          roughness={0.9}
          flatShading
        />
      </mesh>
      {Array.from({length: 9}).map((_, index) => (
        <group key={`floor-line-${index}`}>
          <mesh position={[-6 + index * 1.5, 0.012, 0]}>
            <boxGeometry args={[0.025, 0.01, 13]} />
            <meshStandardMaterial
              color={theme.primary}
              emissive={theme.primary}
              emissiveIntensity={0.22}
              transparent
              opacity={0.4}
            />
          </mesh>
          <mesh position={[0, 0.012, -6 + index * 1.5]}>
            <boxGeometry args={[13, 0.01, 0.025]} />
            <meshStandardMaterial
              color={theme.primary}
              emissive={theme.primary}
              emissiveIntensity={0.22}
              transparent
              opacity={0.4}
            />
          </mesh>
        </group>
      ))}
      {[-6.5, 6.5].map((x) =>
        [0.7, 1.9, 3.1].map((y) => (
          <mesh key={`panel-${x}-${y}`} position={[x, y, -7.9]}>
            <boxGeometry args={[0.7, 0.6, 0.06]} />
            <meshStandardMaterial
              color={theme.primary}
              emissive={theme.primary}
              emissiveIntensity={0.35}
              roughness={0.5}
            />
          </mesh>
        )),
      )}
      <DustMotes frame={frame} color={theme.secondary} />
    </group>
  );
};

const Abstract = ({diorama, theme, frame}: EnvironmentProps) => (
  <group>
    {[
      {position: [-4.2, 2.8, -3.5] as const, radius: 0.8, color: theme.primary},
      {position: [4.4, 3.6, -5.2] as const, radius: 1.1, color: theme.secondary},
      {position: [-3.4, 1.4, 2.2] as const, radius: 0.5, color: diorama.accent_color},
      {position: [3.8, 1.1, 2.6] as const, radius: 0.65, color: theme.secondary},
      {position: [0.4, 5.2, -7.5] as const, radius: 1.6, color: theme.primary},
    ].map((shape, index) => (
      <mesh
        key={`abstract-${index}`}
        position={shape.position}
        rotation={[frame * 0.002 * (index + 1), frame * 0.004, 0]}
      >
        <icosahedronGeometry args={[shape.radius, 0]} />
        <meshStandardMaterial
          color={shape.color}
          roughness={0.55}
          metalness={0.1}
          flatShading
          transparent
          opacity={0.88}
        />
      </mesh>
    ))}
    <mesh position={[0, -0.6, 0]} rotation-x={-Math.PI / 2}>
      <torusGeometry args={[2.4, 0.045, 6, 64]} />
      <meshBasicMaterial
        color={diorama.accent_color}
        transparent
        opacity={0.22}
      />
    </mesh>
  </group>
);

const Space = ({diorama, theme}: EnvironmentProps) => {
  const stars = useMemo(() => {
    const positions = new Float32Array(420 * 3);
    let seed = 23;
    const random = (): number => {
      seed = (seed * 16807) % 2147483647;
      return (seed - 1) / 2147483646;
    };
    for (let index = 0; index < 420; index += 1) {
      const radius = 18 + random() * 26;
      const theta = random() * Math.PI * 2;
      const phi = Math.acos(2 * random() - 1);
      positions[index * 3] = radius * Math.sin(phi) * Math.cos(theta);
      positions[index * 3 + 1] = radius * Math.cos(phi) * 0.62 + 4;
      positions[index * 3 + 2] = radius * Math.sin(phi) * Math.sin(theta) - 10;
    }
    return positions;
  }, []);

  const planet = mixHex(theme.primary, theme.secondary, 0.28);
  return (
    <group>
      <points>
        <bufferGeometry>
          <bufferAttribute attach="attributes-position" args={[stars, 3]} />
        </bufferGeometry>
        <pointsMaterial
          color={theme.text}
          size={0.055}
          sizeAttenuation
          transparent
          opacity={0.85}
        />
      </points>
      <mesh position={[-5.4, 6.6, -16]} rotation={[0.2, 0.4, 0.1]}>
        <sphereGeometry args={[3.4, 24, 16]} />
        <meshStandardMaterial
          color={planet}
          emissive={planet}
          emissiveIntensity={0.18}
          roughness={0.88}
          flatShading
        />
      </mesh>
      <mesh position={[-5.4, 6.6, -16]} rotation={[1.18, 0.4, 0.1]}>
        <torusGeometry args={[4.9, 0.16, 6, 64]} />
        <meshStandardMaterial
          color={theme.secondary}
          emissive={theme.secondary}
          emissiveIntensity={0.12}
          transparent
          opacity={0.55}
          roughness={0.6}
        />
      </mesh>
      <mesh position={[5.6, 3.2, -11]}>
        <sphereGeometry args={[0.75, 14, 10]} />
        <meshStandardMaterial
          color={diorama.accent_color}
          emissive={diorama.accent_color}
          emissiveIntensity={0.2}
          roughness={0.8}
          flatShading
        />
      </mesh>
    </group>
  );
};

const Mountain = ({diorama, theme}: EnvironmentProps) => {
  const ground = mixHex(diorama.ground_color, theme.background, 0.12);
  const rock = mixHex(theme.surface, theme.primary, 0.22);
  const snow = mixHex('#F6F1E7', theme.secondary, 0.22);
  const peaks = [
    {x: -4.8, z: -9.5, radius: 2.4, height: 5.2},
    {x: 0.4, z: -12.5, radius: 3.1, height: 6.6},
    {x: 5.0, z: -9.0, radius: 2.0, height: 4.4},
    {x: -7.5, z: -14.0, radius: 3.4, height: 7.2},
  ];
  return (
    <group>
      <GroundDisc color={ground} radius={9} height={1.3} />
      {peaks.map((peak, index) => (
        <group key={`peak-${index}`}>
          <mesh position={[peak.x, peak.height / 2, peak.z]}>
            <coneGeometry args={[peak.radius, peak.height, 5]} />
            <meshStandardMaterial color={rock} roughness={1} flatShading />
          </mesh>
          <mesh
            position={[
              peak.x,
              peak.height * 0.86,
              peak.z,
            ]}
          >
            <coneGeometry
              args={[peak.radius * 0.42, peak.height * 0.28, 5]}
            />
            <meshStandardMaterial color={snow} roughness={0.92} flatShading />
          </mesh>
        </group>
      ))}
      {[-5.8, -3.6, 3.4, 5.6].map((x, index) => (
        <mesh
          key={`mountain-rock-${index}`}
          position={[x, 0.26, 1.7 - index * 0.8]}
          scale={[0.65, 0.45, 0.55]}
        >
          <dodecahedronGeometry args={[1, 0]} />
          <meshStandardMaterial
            color={mixHex(rock, theme.background, 0.2)}
            roughness={1}
            flatShading
          />
        </mesh>
      ))}
      <Cloud x={-4.8} y={7.2} z={-14} color={snow} />
      <Cloud x={5.4} y={8.0} z={-17} color={snow} scale={0.8} />
    </group>
  );
};

const ForestTree = ({
  x,
  z,
  scale,
  trunk,
  leaf,
}: {
  x: number;
  z: number;
  scale: number;
  trunk: string;
  leaf: string;
}) => (
  <group position={[x, 0, z]} scale={scale}>
    <mesh position={[0, 0.7, 0]}>
      <cylinderGeometry args={[0.09, 0.13, 1.4, 6]} />
      <meshStandardMaterial color={trunk} roughness={0.96} flatShading />
    </mesh>
    <mesh position={[0, 1.75, 0]}>
      <coneGeometry args={[0.78, 1.65, 6]} />
      <meshStandardMaterial color={leaf} roughness={0.94} flatShading />
    </mesh>
    <mesh position={[0, 2.35, 0]}>
      <coneGeometry args={[0.56, 1.35, 6]} />
      <meshStandardMaterial
        color={mixHex(leaf, '#FFFFFF', 0.12)}
        roughness={0.94}
        flatShading
      />
    </mesh>
  </group>
);

const Forest = ({diorama, theme, frame}: EnvironmentProps) => {
  const ground = mixHex(diorama.ground_color, theme.background, 0.14);
  const leaf = mixHex(theme.primary, theme.success, 0.42);
  const trunk = mixHex('#5A4030', theme.background, 0.15);
  return (
    <group>
      <GroundDisc color={ground} radius={9} height={1.25} />
      {[
        {x: -5.2, z: -3.4, scale: 1.1},
        {x: -3.0, z: -6.2, scale: 1.35},
        {x: 4.9, z: -3.0, scale: 1.2},
        {x: 2.8, z: -6.8, scale: 1.45},
        {x: -7.2, z: -8.0, scale: 1.5},
        {x: 6.8, z: -8.4, scale: 1.6},
        {x: 0.8, z: -10.2, scale: 1.3},
      ].map((tree, index) => (
        <ForestTree
          key={`tree-${index}`}
          x={tree.x}
          z={tree.z}
          scale={tree.scale}
          trunk={trunk}
          leaf={leaf}
        />
      ))}
      {Array.from({length: 10}).map((_, index) => {
        const x = -5.4 + ((index * 43) % 108) / 10;
        const z = -0.6 + ((index * 29) % 55) / 10;
        return (
          <mesh key={`fern-${index}`} position={[x, 0.18, z]}>
            <coneGeometry args={[0.22, 0.36, 5]} />
            <meshStandardMaterial
              color={mixHex(theme.success, theme.background, 0.2)}
              roughness={0.95}
              flatShading
            />
          </mesh>
        );
      })}
      <DustMotes frame={frame} color={theme.secondary} />
    </group>
  );
};

const Desert = ({diorama, theme}: EnvironmentProps) => {
  const ground = mixHex(diorama.ground_color, theme.accent, 0.12);
  const dune = mixHex(diorama.ground_color, theme.surface, 0.18);
  const cactus = mixHex(theme.success, theme.background, 0.18);
  return (
    <group>
      <GroundDisc color={ground} radius={9} height={1.2} />
      {[
        {x: -5.6, z: -8.5, scale: [3.2, 0.75, 1.5]},
        {x: 0.4, z: -11.5, scale: [4.2, 0.95, 1.9]},
        {x: 5.8, z: -8.0, scale: [2.7, 0.65, 1.3]},
      ].map((item, index) => (
        <mesh
          key={`dune-${index}`}
          position={[item.x, -0.12, item.z]}
          scale={item.scale as [number, number, number]}
        >
          <sphereGeometry args={[1, 12, 7]} />
          <meshStandardMaterial color={dune} roughness={1} flatShading />
        </mesh>
      ))}
      {[-3.8, 4.1].map((x, index) => (
        <group key={`cactus-${index}`} position={[x, 0, -2.4 - index * 0.7]}>
          <mesh position={[0, 1.3, 0]}>
            <cylinderGeometry args={[0.26, 0.32, 2.6, 7]} />
            <meshStandardMaterial color={cactus} roughness={0.9} flatShading />
          </mesh>
          <mesh position={[-0.52, 1.55, 0]} rotation-z={Math.PI / 2}>
            <cylinderGeometry args={[0.15, 0.18, 0.7, 6]} />
            <meshStandardMaterial color={cactus} roughness={0.9} flatShading />
          </mesh>
          <mesh position={[0.48, 1.12, 0]} rotation-z={Math.PI / 2}>
            <cylinderGeometry args={[0.13, 0.16, 0.62, 6]} />
            <meshStandardMaterial color={cactus} roughness={0.9} flatShading />
          </mesh>
        </group>
      ))}
      {[-6.2, -1.7, 2.6, 6.0].map((x, index) => (
        <mesh
          key={`desert-rock-${index}`}
          position={[x, 0.16, 0.8 - index * 0.9]}
          scale={[0.5, 0.32, 0.42]}
        >
          <dodecahedronGeometry args={[1, 0]} />
          <meshStandardMaterial color={dune} roughness={1} flatShading />
        </mesh>
      ))}
    </group>
  );
};

const Acacia = ({
  x,
  z,
  scale,
  trunk,
  canopy,
}: {
  x: number;
  z: number;
  scale: number;
  trunk: string;
  canopy: string;
}) => (
  <group position={[x, 0, z]} scale={scale}>
    <mesh position={[0, 1.25, 0]}>
      <cylinderGeometry args={[0.11, 0.18, 2.5, 6]} />
      <meshStandardMaterial color={trunk} roughness={0.96} flatShading />
    </mesh>
    <mesh position={[0, 2.65, 0]} scale={[2.0, 0.32, 2.0]}>
      <sphereGeometry args={[1, 10, 6]} />
      <meshStandardMaterial color={canopy} roughness={0.94} flatShading />
    </mesh>
    <mesh position={[0.9, 2.4, 0.4]} scale={[0.85, 0.24, 0.85]}>
      <sphereGeometry args={[1, 9, 5]} />
      <meshStandardMaterial
        color={mixHex(canopy, '#FFFFFF', 0.1)}
        roughness={0.94}
        flatShading
      />
    </mesh>
  </group>
);

const Savanna = ({diorama, theme}: EnvironmentProps) => {
  const ground = mixHex(diorama.ground_color, theme.accent, 0.2);
  const canopy = mixHex(theme.primary, theme.success, 0.35);
  const trunk = mixHex('#6B543C', theme.background, 0.1);
  return (
    <group>
      <GroundDisc color={ground} radius={9} height={1.2} />
      {[
        {x: -4.8, z: -4.4, scale: 1.05},
        {x: 4.6, z: -5.6, scale: 1.2},
        {x: -7.2, z: -8.6, scale: 1.4},
      ].map((tree, index) => (
        <Acacia
          key={`acacia-${index}`}
          x={tree.x}
          z={tree.z}
          scale={tree.scale}
          trunk={trunk}
          canopy={canopy}
        />
      ))}
      <mesh position={[-8.4, 1.8, -13.5]} scale={[4.4, 2.6, 2.2]}>
        <cylinderGeometry args={[1, 1.25, 1, 5]} />
        <meshStandardMaterial
          color={mixHex(theme.surface, theme.background, 0.4)}
          roughness={1}
          flatShading
        />
      </mesh>
      {[-5.8, -2.4, 2.0, 5.4].map((x, index) => (
        <mesh
          key={`termite-${index}`}
          position={[x, 0.4, 1.0 - index * 0.8]}
          scale={[0.38, 0.8, 0.38]}
        >
          <coneGeometry args={[1, 1, 6]} />
          <meshStandardMaterial
            color={mixHex('#8A6A45', theme.background, 0.12)}
            roughness={1}
            flatShading
          />
        </mesh>
      ))}
      {Array.from({length: 14}).map((_, index) => {
        const x = -5.8 + ((index * 37) % 116) / 10;
        const z = -0.4 + ((index * 53) % 52) / 10;
        const height = 0.28 + ((index * 11) % 5) / 20;
        return (
          <mesh key={`grass-${index}`} position={[x, height / 2, z]}>
            <coneGeometry args={[0.06, height, 4]} />
            <meshStandardMaterial
              color={mixHex(theme.accent, theme.success, 0.35)}
              roughness={1}
              flatShading
            />
          </mesh>
        );
      })}
    </group>
  );
};

const City = ({diorama, theme, frame}: EnvironmentProps) => {
  const ground = mixHex(diorama.ground_color, theme.background, 0.2);
  const building = mixHex(theme.surface, theme.background, 0.42);
  const glow = mixHex(theme.secondary, theme.accent, 0.2);
  const buildings = [
    {x: -6.2, z: -8.2, width: 2.2, height: 5.6},
    {x: -3.4, z: -9.4, width: 2.0, height: 7.4},
    {x: -0.7, z: -10.6, width: 2.6, height: 6.2},
    {x: 2.1, z: -9.0, width: 2.1, height: 8.2},
    {x: 4.7, z: -8.0, width: 2.4, height: 5.2},
    {x: 7.1, z: -10.0, width: 2.2, height: 6.8},
  ];
  return (
    <group>
      <GroundDisc color={ground} radius={9} height={1.2} />
      {buildings.map((item, index) => (
        <group key={`building-${index}`} position={[item.x, 0, item.z]}>
          <mesh position={[0, item.height / 2, 0]}>
            <boxGeometry args={[item.width, item.height, 1.8]} />
            <meshStandardMaterial color={building} roughness={0.92} flatShading />
          </mesh>
          {[0.32, 0.58, 0.8].map((level, row) => (
            <mesh
              key={`window-${row}`}
              position={[0, item.height * level, 0.93]}
            >
              <planeGeometry args={[item.width * 0.62, 0.16]} />
              <meshStandardMaterial
                color={glow}
                emissive={glow}
                emissiveIntensity={0.35 + ((index + row) % 3) * 0.08}
                roughness={0.4}
              />
            </mesh>
          ))}
        </group>
      ))}
      {[-4.2, -2.1, 0, 2.1, 4.2].map((x) => (
        <mesh key={`lane-${x}`} position={[x, 0.012, 0.6]}>
          <boxGeometry args={[0.05, 0.01, 12]} />
          <meshBasicMaterial color={theme.secondary} transparent opacity={0.26} />
        </mesh>
      ))}
      <DustMotes frame={frame} color={theme.secondary} />
    </group>
  );
};

const Arctic = ({diorama, theme, frame}: EnvironmentProps) => {
  const ground = mixHex(diorama.ground_color, theme.secondary, 0.1);
  const ice = mixHex('#CFE8F2', theme.secondary, 0.25);
  const snow = mixHex('#FFFFFF', theme.secondary, 0.1);
  return (
    <group>
      <GroundDisc color={ground} radius={9} height={1.3} />
      {[
        {x: -5.4, z: -6.4, height: 4.2, radius: 1.0},
        {x: -2.8, z: -9.2, height: 5.6, radius: 1.2},
        {x: 2.2, z: -8.4, height: 4.8, radius: 1.1},
        {x: 5.8, z: -6.0, height: 3.6, radius: 0.9},
      ].map((shard, index) => (
        <mesh
          key={`ice-${index}`}
          position={[shard.x, shard.height / 2, shard.z]}
          rotation-y={index * 0.4}
        >
          <coneGeometry args={[shard.radius, shard.height, 5]} />
          <meshStandardMaterial
            color={ice}
            roughness={0.35}
            metalness={0.08}
            flatShading
            transparent
            opacity={0.92}
          />
        </mesh>
      ))}
      {[-6.6, -4.2, 4.4, 6.4].map((x, index) => (
        <mesh
          key={`iceberg-${index}`}
          position={[x, 0.3, 1.2 - index * 0.7]}
          scale={[0.8, 0.5, 0.6]}
        >
          <dodecahedronGeometry args={[1, 0]} />
          <meshStandardMaterial color={snow} roughness={0.55} flatShading />
        </mesh>
      ))}
      {Array.from({length: 34}).map((_, index) => {
        const x = -6.4 + ((index * 47) % 128) / 10;
        const z = -3.2 + ((index * 31) % 62) / 10;
        const y = 0.8 + ((index * 19) % 47) / 10 + ((frame * 0.006 + index) % 1.2);
        return (
          <mesh key={`snow-${index}`} position={[x, y, z]}>
            <sphereGeometry args={[0.028, 4, 4]} />
            <meshBasicMaterial color={snow} transparent opacity={0.6} />
          </mesh>
        );
      })}
    </group>
  );
};

const Laboratory = ({diorama, theme}: EnvironmentProps) => {
  const ground = mixHex(diorama.ground_color, theme.text, 0.08);
  const bench = mixHex(theme.surface, theme.text, 0.12);
  const glass = mixHex(theme.secondary, theme.text, 0.2);
  return (
    <group>
      <GroundDisc color={ground} radius={9} height={1.2} />
      <mesh position={[0, 4.6, -8.4]}>
        <boxGeometry args={[18, 9.2, 0.28]} />
        <meshStandardMaterial
          color={mixHex(theme.background, theme.surface, 0.4)}
          roughness={0.9}
          flatShading
        />
      </mesh>
      {[-6.4, 6.4].map((x) => (
        <group key={`bench-${x}`} position={[x, 0, -2.5]}>
          <mesh position={[0, 1.15, 0]}>
            <boxGeometry args={[3.2, 0.16, 1.1]} />
            <meshStandardMaterial color={bench} roughness={0.7} flatShading />
          </mesh>
          {[-1.25, 1.25].map((legX) => (
            <mesh key={`leg-${legX}`} position={[legX, 0.56, 0]}>
              <boxGeometry args={[0.12, 1.12, 0.12]} />
              <meshStandardMaterial color={theme.surface} roughness={0.8} />
            </mesh>
          ))}
          {[-0.85, 0, 0.85].map((offset, index) => (
            <mesh
              key={`flask-${offset}`}
              position={[offset, 1.55 + (index % 2) * 0.1, 0]}
            >
              <cylinderGeometry args={[0.16, 0.22, 0.62, 8]} />
              <meshStandardMaterial
                color={glass}
                emissive={glass}
                emissiveIntensity={0.18}
                roughness={0.24}
                metalness={0.15}
                transparent
                opacity={0.82}
              />
            </mesh>
          ))}
        </group>
      ))}
      {[-3.4, -1.7, 0, 1.7, 3.4].map((x) => (
        <mesh key={`tile-${x}`} position={[x, 0.012, 0.8]}>
          <boxGeometry args={[0.025, 0.01, 12]} />
          <meshBasicMaterial color={theme.secondary} transparent opacity={0.18} />
        </mesh>
      ))}
      <mesh position={[0, 6.9, -4.0]}>
        <boxGeometry args={[7.5, 0.12, 0.5]} />
        <meshStandardMaterial
          color={theme.text}
          emissive={theme.text}
          emissiveIntensity={0.65}
          roughness={0.4}
        />
      </mesh>
    </group>
  );
};

export const DioramaEnvironment = ({
  diorama,
  theme,
  frame,
}: EnvironmentProps) => {
  switch (diorama.environment) {
    case 'island':
      return <Island diorama={diorama} theme={theme} frame={frame} />;
    case 'ocean_surface':
      return <OceanSurface diorama={diorama} theme={theme} frame={frame} />;
    case 'ocean_floor':
      return <OceanFloor diorama={diorama} theme={theme} frame={frame} />;
    case 'datacenter':
      return <Datacenter diorama={diorama} theme={theme} frame={frame} />;
    case 'space':
      return <Space diorama={diorama} theme={theme} frame={frame} />;
    case 'abstract':
      return <Abstract diorama={diorama} theme={theme} frame={frame} />;
    case 'mountain':
      return <Mountain diorama={diorama} theme={theme} frame={frame} />;
    case 'forest':
      return <Forest diorama={diorama} theme={theme} frame={frame} />;
    case 'desert':
      return <Desert diorama={diorama} theme={theme} frame={frame} />;
    case 'savanna':
      return <Savanna diorama={diorama} theme={theme} frame={frame} />;
    case 'city':
      return <City diorama={diorama} theme={theme} frame={frame} />;
    case 'arctic':
      return <Arctic diorama={diorama} theme={theme} frame={frame} />;
    case 'laboratory':
      return <Laboratory diorama={diorama} theme={theme} frame={frame} />;
    case 'room':
    default:
      return <Room diorama={diorama} theme={theme} frame={frame} />;
  }
};
