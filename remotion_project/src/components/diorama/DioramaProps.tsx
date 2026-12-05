import {useMemo} from 'react';
import * as THREE from 'three';

import type {
  DioramaProp,
  DioramaPropKind,
  PrimitiveShape,
} from '../../types/production';
import {
  clamp01,
  degrees,
  easeOutBack,
  propPalette,
  type PropPalette,
} from './palette';
import type {DioramaConfig, Theme} from '../../types/production';

interface DioramaPropsProps {
  diorama: DioramaConfig;
  theme: Theme;
  frame: number;
}

interface PropGroupProps {
  prop: DioramaProp;
  index: number;
  frame: number;
  palette: PropPalette;
}

interface PropMeshProps {
  kind: DioramaPropKind;
  palette: PropPalette;
  frame: number;
  primitives: PrimitiveShape[];
}

const baseMaterial = (
  color: string,
  options: {
    roughness?: number;
    metalness?: number;
    emissive?: string;
    emissiveIntensity?: number;
  } = {},
) => (
  <meshStandardMaterial
    color={color}
    roughness={options.roughness ?? 0.78}
    metalness={options.metalness ?? 0.05}
    emissive={options.emissive ?? '#000000'}
    emissiveIntensity={options.emissiveIntensity ?? 0}
    flatShading
  />
);

const ContactShadow = ({radius = 0.65}: {radius?: number}) => (
  <mesh
    position={[0, 0.008, 0]}
    rotation-x={-Math.PI / 2}
    renderOrder={1}
  >
    <circleGeometry args={[radius, 18]} />
    <meshBasicMaterial
      color="#000000"
      transparent
      opacity={0.16}
      depthWrite={false}
    />
  </mesh>
);

const EmphasisRing = ({
  color,
  frame,
  radius = 0.95,
}: {
  color: string;
  frame: number;
  radius?: number;
}) => {
  const pulse = 1 + Math.sin(frame / 22) * 0.04;
  return (
    <group rotation-x={-Math.PI / 2} position={[0, 0.012, 0]}>
      <mesh scale={pulse}>
        <torusGeometry args={[radius, 0.022, 6, 40]} />
        <meshBasicMaterial color={color} transparent opacity={0.55} />
      </mesh>
      <mesh scale={radius * 1.18} rotation-z={frame * 0.006}>
        <torusGeometry args={[1, 0.01, 5, 40]} />
        <meshBasicMaterial color={color} transparent opacity={0.24} />
      </mesh>
    </group>
  );
};

const Phone = ({palette}: {palette: PropPalette}) => (
  <group rotation-x={-0.12}>
    <mesh position={[0, 0.85, 0]}>
      <boxGeometry args={[0.9, 1.7, 0.12]} />
      {baseMaterial(palette.bodyDark, {roughness: 0.4, metalness: 0.3})}
    </mesh>
    <mesh position={[0, 0.85, 0.07]}>
      <planeGeometry args={[0.78, 1.52]} />
      {baseMaterial(palette.screen, {
        roughness: 0.25,
        emissive: palette.screen,
        emissiveIntensity: 0.45,
      })}
    </mesh>
    <mesh position={[0, 1.62, 0.075]}>
      <boxGeometry args={[0.26, 0.045, 0.02]} />
      {baseMaterial(palette.ink)}
    </mesh>
    <mesh position={[-0.14, 1.12, 0.078]}>
      <planeGeometry args={[0.42, 0.12]} />
      <meshBasicMaterial color={palette.accent} />
    </mesh>
    <mesh position={[0.15, 0.9, 0.078]}>
      <planeGeometry args={[0.34, 0.1]} />
      <meshBasicMaterial color={palette.teal} />
    </mesh>
    <mesh position={[-0.08, 0.68, 0.078]}>
      <planeGeometry args={[0.38, 0.09]} />
      <meshBasicMaterial color={palette.cream} />
    </mesh>
    <mesh position={[0.1, 0.46, 0.078]}>
      <planeGeometry args={[0.28, 0.08]} />
      <meshBasicMaterial color={palette.accent} />
    </mesh>
  </group>
);

const PackageBox = ({
  palette,
  scale = 1,
  position = [0, 0, 0],
  rotation = 0,
}: {
  palette: PropPalette;
  scale?: number;
  position?: [number, number, number];
  rotation?: number;
}) => (
  <group position={position} rotation-y={rotation} scale={scale}>
    <mesh position={[0, 0.4, 0]}>
      <boxGeometry args={[1, 0.8, 1]} />
      {baseMaterial(palette.sand, {roughness: 0.92})}
    </mesh>
    <mesh position={[0, 0.41, 0]}>
      <boxGeometry args={[0.14, 0.82, 1.02]} />
      {baseMaterial(palette.terracotta, {roughness: 0.85})}
    </mesh>
    <mesh position={[0.3, 0.58, 0.51]}>
      <planeGeometry args={[0.3, 0.2]} />
      {baseMaterial(palette.cream, {roughness: 1})}
    </mesh>
  </group>
);

const PackageStack = ({palette}: {palette: PropPalette}) => (
  <group>
    <PackageBox palette={palette} position={[0, 0, 0]} scale={0.92} />
    <PackageBox
      palette={palette}
      position={[0.04, 0.74, -0.02]}
      rotation={0.22}
      scale={0.78}
    />
    <PackageBox
      palette={palette}
      position={[-0.02, 1.38, 0.03]}
      rotation={-0.16}
      scale={0.62}
    />
  </group>
);

const Router = ({palette, frame}: {palette: PropPalette; frame: number}) => {
  const blink = 0.35 + Math.abs(Math.sin(frame / 14)) * 0.65;
  return (
    <group>
      <mesh position={[0, 0.13, 0]}>
        <boxGeometry args={[1.35, 0.26, 0.9]} />
        {baseMaterial(palette.bodyDark, {roughness: 0.5, metalness: 0.16})}
      </mesh>
      {[-0.52, 0.52].map((x) => (
        <mesh key={x} position={[x, 0.55, -0.28]} rotation-z={x > 0 ? -0.32 : 0.32}>
          <cylinderGeometry args={[0.035, 0.045, 0.8, 6]} />
          {baseMaterial(palette.metal, {metalness: 0.4})}
        </mesh>
      ))}
      {[-0.36, -0.12, 0.12, 0.36].map((x, index) => (
        <mesh key={x} position={[x, 0.14, 0.46]}>
          <sphereGeometry args={[0.035, 6, 6]} />
          <meshStandardMaterial
            color={index === 0 ? palette.accent : palette.teal}
            emissive={index === 0 ? palette.accent : palette.teal}
            emissiveIntensity={index === 0 ? blink : 0.5}
          />
        </mesh>
      ))}
    </group>
  );
};

const Tower = ({palette}: {palette: PropPalette}) => (
  <group>
    <mesh position={[0, 1.3, 0]}>
      <cylinderGeometry args={[0.1, 0.3, 2.6, 6]} />
      {baseMaterial(palette.metal, {metalness: 0.45, roughness: 0.45})}
    </mesh>
    <mesh position={[0, 2.62, 0]}>
      <boxGeometry args={[0.5, 0.16, 0.5]} />
      {baseMaterial(palette.bodyDark, {metalness: 0.3})}
    </mesh>
    <mesh position={[0, 3.05, 0]}>
      <cylinderGeometry args={[0.025, 0.035, 0.8, 5]} />
      {baseMaterial(palette.metal)}
    </mesh>
    <mesh position={[0, 1.55, 0]}>
      <torusGeometry args={[0.34, 0.035, 5, 18]} />
      <meshStandardMaterial
        color={palette.accent}
        emissive={palette.accent}
        emissiveIntensity={0.55}
        transparent
        opacity={0.9}
      />
    </mesh>
  </group>
);

const Building = ({palette}: {palette: PropPalette}) => (
  <group>
    <mesh position={[0, 1.3, 0]}>
      <boxGeometry args={[1.4, 2.6, 1.2]} />
      {baseMaterial(palette.body, {roughness: 0.85})}
    </mesh>
    {Array.from({length: 12}).map((_, index) => {
      const column = index % 3;
      const row = Math.floor(index / 3);
      return (
        <mesh
          key={`window-${index}`}
          position={[-0.4 + column * 0.4, 0.55 + row * 0.55, 0.61]}
        >
          <planeGeometry args={[0.22, 0.3]} />
          <meshStandardMaterial
            color={palette.foam}
            emissive={palette.foam}
            emissiveIntensity={0.5}
            roughness={0.3}
          />
        </mesh>
      );
    })}
    <mesh position={[0, 2.68, 0]}>
      <boxGeometry args={[1.5, 0.12, 1.3]} />
      {baseMaterial(palette.bodyDark)}
    </mesh>
  </group>
);

const Cable = ({palette}: {palette: PropPalette}) => {
  const curve = useMemo(
    () =>
      new THREE.CatmullRomCurve3([
        new THREE.Vector3(-2.2, 0.1, -0.6),
        new THREE.Vector3(-0.9, 0.05, 0.55),
        new THREE.Vector3(0.5, 0.03, 0.15),
        new THREE.Vector3(2.2, 0.1, 0.8),
      ]),
    [],
  );
  const nodes = useMemo(
    () => [0.16, 0.42, 0.7, 0.9].map((t) => curve.getPoint(t)),
    [curve],
  );
  return (
    <group>
      <mesh>
        <tubeGeometry args={[curve, 32, 0.085, 6, false]} />
        {baseMaterial(palette.ink, {roughness: 0.72})}
      </mesh>
      {nodes.map((node, index) => (
        <mesh
          key={`cable-node-${index}`}
          position={[node.x, node.y + 0.06, node.z]}
        >
          <sphereGeometry args={[0.075, 6, 6]} />
          <meshStandardMaterial
            color={index % 2 === 0 ? palette.accent : palette.teal}
            emissive={index % 2 === 0 ? palette.accent : palette.teal}
            emissiveIntensity={0.8}
          />
        </mesh>
      ))}
    </group>
  );
};

const Repeater = ({palette, frame}: {palette: PropPalette; frame: number}) => {
  const blink = 0.3 + Math.abs(Math.sin(frame / 12)) * 0.7;
  return (
    <group>
      <mesh position={[0, 0.18, 0]}>
        <cylinderGeometry args={[0.34, 0.42, 0.36, 8]} />
        {baseMaterial(palette.bodyDark, {metalness: 0.2})}
      </mesh>
      <mesh position={[0, 0.8, 0]}>
        <cylinderGeometry args={[0.07, 0.1, 0.9, 6]} />
        {baseMaterial(palette.metal, {metalness: 0.4})}
      </mesh>
      <mesh position={[0, 1.3, 0]} rotation-x={Math.PI / 2}>
        <torusGeometry args={[0.4, 0.055, 6, 20]} />
        {baseMaterial(palette.foam, {metalness: 0.3})}
      </mesh>
      <mesh position={[0, 1.82, 0]}>
        <sphereGeometry args={[0.09, 8, 8]} />
        <meshStandardMaterial
          color={palette.accent}
          emissive={palette.accent}
          emissiveIntensity={blink}
        />
      </mesh>
    </group>
  );
};

const Satellite = ({palette}: {palette: PropPalette}) => (
  <group>
    <mesh position={[0, 0.2, 0]}>
      <boxGeometry args={[0.72, 0.72, 0.72]} />
      {baseMaterial(palette.sand, {metalness: 0.25, roughness: 0.55})}
    </mesh>
    {[-1.08, 1.08].map((x) => (
      <group key={x}>
        <mesh position={[x, 0.2, 0]}>
          <boxGeometry args={[1.35, 0.04, 0.58]} />
          {baseMaterial(palette.teal, {metalness: 0.35, roughness: 0.4})}
        </mesh>
        <mesh position={[x, 0.22, 0]}>
          <boxGeometry args={[1.2, 0.012, 0.46]} />
          <meshStandardMaterial color={palette.foam} roughness={0.35} />
        </mesh>
      </group>
    ))}
    <mesh
      position={[0, 0.2, 0.58]}
      rotation-x={Math.PI / 2}
      scale={[1, 1, 0.55]}
    >
      <sphereGeometry args={[0.34, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2]} />
      {baseMaterial(palette.cream, {roughness: 0.5})}
    </mesh>
    <mesh position={[0, 0.82, 0]}>
      <cylinderGeometry args={[0.02, 0.03, 0.55, 5]} />
      {baseMaterial(palette.metal)}
    </mesh>
    <mesh position={[0, 1.12, 0]}>
      <sphereGeometry args={[0.055, 6, 6]} />
      <meshStandardMaterial
        color={palette.accent}
        emissive={palette.accent}
        emissiveIntensity={1.1}
      />
    </mesh>
  </group>
);

const Clock = ({palette}: {palette: PropPalette}) => (
  <group rotation-x={Math.PI / 2} position={[0, 0.72, 0]}>
    <mesh>
      <cylinderGeometry args={[0.7, 0.7, 0.14, 20]} />
      {baseMaterial(palette.cream, {roughness: 0.7})}
    </mesh>
    <mesh position={[0, 0.075, 0]}>
      <cylinderGeometry args={[0.64, 0.64, 0.01, 20]} />
      {baseMaterial(palette.bodyDark, {roughness: 0.6})}
    </mesh>
    {[0, Math.PI / 2, Math.PI, (Math.PI * 3) / 2].map((angle, index) => (
      <mesh
        key={`tick-${index}`}
        position={[Math.sin(angle) * 0.52, 0.09, Math.cos(angle) * 0.52]}
        rotation-y={angle}
      >
        <boxGeometry args={[0.035, 0.02, 0.11]} />
        {baseMaterial(palette.accent)}
      </mesh>
    ))}
    <mesh position={[0, 0.1, 0]} rotation-y={0.5}>
      <boxGeometry args={[0.045, 0.03, 0.34]} />
      {baseMaterial(palette.accent)}
    </mesh>
    <mesh position={[0, 0.1, 0]} rotation-y={-1.1}>
      <boxGeometry args={[0.035, 0.03, 0.48]} />
      {baseMaterial(palette.cream)}
    </mesh>
    <mesh position={[0, 0.12, 0]}>
      <sphereGeometry args={[0.055, 6, 6]} />
      {baseMaterial(palette.accent)}
    </mesh>
  </group>
);

const ServerRack = ({palette, frame}: {palette: PropPalette; frame: number}) => (
  <group>
    <mesh position={[0, 1.1, 0]}>
      <boxGeometry args={[0.92, 2.2, 0.82]} />
      {baseMaterial(palette.bodyDark, {roughness: 0.5, metalness: 0.18})}
    </mesh>
    <mesh position={[0, 1.1, 0.415]}>
      <boxGeometry args={[0.78, 2, 0.02]} />
      {baseMaterial(palette.ink, {roughness: 0.55})}
    </mesh>
    {Array.from({length: 9}).map((_, index) => {
      const on = (index + Math.floor(frame / 20)) % 3 === 0;
      return (
        <mesh key={`led-${index}`} position={[-0.26, 0.32 + index * 0.19, 0.43]}>
          <boxGeometry args={[0.06, 0.03, 0.02]} />
          <meshStandardMaterial
            color={on ? palette.accent : palette.teal}
            emissive={on ? palette.accent : palette.teal}
            emissiveIntensity={on ? 1.2 : 0.25}
          />
        </mesh>
      );
    })}
    {Array.from({length: 7}).map((_, index) => (
      <mesh key={`slot-${index}`} position={[0.16, 0.38 + index * 0.22, 0.43]}>
        <boxGeometry args={[0.3, 0.09, 0.02]} />
        {baseMaterial(palette.bodyLight, {roughness: 0.8})}
      </mesh>
    ))}
  </group>
);

const PixelGrid = ({palette, frame}: {palette: PropPalette; frame: number}) => (
  <group>
    <mesh position={[0, 0.05, 0]}>
      <boxGeometry args={[1.55, 0.1, 1.55]} />
      {baseMaterial(palette.bodyDark, {roughness: 0.7})}
    </mesh>
    {Array.from({length: 16}).map((_, index) => {
      const column = index % 4;
      const row = Math.floor(index / 4);
      const height = 0.16 + ((index * 7) % 5) * 0.13;
      const active = (index + Math.floor(frame / 24)) % 5 === 0;
      return (
        <mesh
          key={`pixel-${index}`}
          position={[-0.57 + column * 0.38, 0.1 + height / 2, -0.57 + row * 0.38]}
        >
          <boxGeometry args={[0.24, height, 0.24]} />
          <meshStandardMaterial
            color={active ? palette.accent : palette.teal}
            emissive={active ? palette.accent : palette.teal}
            emissiveIntensity={active ? 0.8 : 0.22}
            flatShading
          />
        </mesh>
      );
    })}
  </group>
);

const Tree = ({palette}: {palette: PropPalette}) => (
  <group>
    <mesh position={[0, 0.5, 0]}>
      <cylinderGeometry args={[0.11, 0.16, 1, 6]} />
      {baseMaterial(palette.trunk)}
    </mesh>
    {[0.95, 1.4, 1.82].map((height, index) => (
      <mesh key={`tree-${index}`} position={[0, height, 0]}>
        <coneGeometry args={[0.75 - index * 0.14, 0.85, 7]} />
        {baseMaterial(palette.leaf)}
      </mesh>
    ))}
  </group>
);

const Palm = ({palette}: {palette: PropPalette}) => (
  <group>
    <mesh position={[0.06, 1.15, 0]} rotation-z={0.09}>
      <cylinderGeometry args={[0.09, 0.15, 2.3, 6]} />
      {baseMaterial(palette.trunk)}
    </mesh>
    {Array.from({length: 6}).map((_, index) => (
      <group key={`palm-leaf-${index}`} rotation-y={(index / 6) * Math.PI * 2}>
        <mesh position={[0.48, 2.32, 0]} rotation-z={-1.02} scale={[1, 1, 0.26]}>
          <coneGeometry args={[0.28, 1.55, 4]} />
          {baseMaterial(index % 2 === 0 ? palette.leaf : palette.teal, {
            roughness: 0.85,
          })}
        </mesh>
      </group>
    ))}
    {[0.1, 0.2, 0.3].map((offset, index) => (
      <mesh
        key={`coconut-${index}`}
        position={[0.18 + offset * 0.3, 2.2 - index * 0.08, 0.18]}
      >
        <sphereGeometry args={[0.09, 6, 6]} />
        {baseMaterial(palette.trunk)}
      </mesh>
    ))}
  </group>
);

const Rock = ({palette}: {palette: PropPalette}) => (
  <mesh position={[0, 0.38, 0]} scale={[1, 0.72, 0.86]}>
    <dodecahedronGeometry args={[0.58, 0]} />
    {baseMaterial(palette.rock, {roughness: 0.95})}
  </mesh>
);

const Sign = ({palette}: {palette: PropPalette}) => (
  <group>
    <mesh position={[0, 0.65, 0]}>
      <cylinderGeometry args={[0.05, 0.06, 1.3, 6]} />
      {baseMaterial(palette.trunk)}
    </mesh>
    <mesh position={[0, 1.45, 0]}>
      <boxGeometry args={[1.15, 0.62, 0.12]} />
      {baseMaterial(palette.bodyDark, {roughness: 0.65})}
    </mesh>
    <mesh position={[0, 1.45, 0.065]}>
      <planeGeometry args={[1.02, 0.5]} />
      <meshStandardMaterial
        color={palette.accent}
        emissive={palette.accent}
        emissiveIntensity={0.25}
        roughness={0.6}
      />
    </mesh>
  </group>
);

const Boat = ({palette}: {palette: PropPalette}) => (
  <group>
    <mesh position={[0, 0.2, 0]}>
      <boxGeometry args={[1.7, 0.34, 0.62]} />
      {baseMaterial(palette.terracotta, {roughness: 0.8})}
    </mesh>
    <mesh position={[0.1, 0.46, 0]}>
      <boxGeometry args={[0.6, 0.42, 0.46]} />
      {baseMaterial(palette.cream, {roughness: 0.8})}
    </mesh>
    <mesh position={[-0.35, 1.02, 0]}>
      <cylinderGeometry args={[0.025, 0.035, 1.35, 6]} />
      {baseMaterial(palette.trunk)}
    </mesh>
    <mesh position={[0.12, 1.12, 0]} rotation-z={0.08} scale={[1, 1, 0.14]}>
      <coneGeometry args={[0.56, 1.3, 3]} />
      {baseMaterial(palette.cream, {roughness: 0.7})}
    </mesh>
    <mesh position={[0.5, 0.85, 0]} rotation-z={0.08} scale={[1, 1, 0.12]}>
      <coneGeometry args={[0.3, 0.85, 3]} />
      {baseMaterial(palette.accent, {roughness: 0.7})}
    </mesh>
  </group>
);

const Anchor = ({palette}: {palette: PropPalette}) => (
  <group>
    <mesh position={[0, 0.62, 0]}>
      <cylinderGeometry args={[0.055, 0.07, 1.2, 6]} />
      {baseMaterial(palette.metal, {metalness: 0.45, roughness: 0.5})}
    </mesh>
    <mesh position={[0, 1.24, 0]}>
      <torusGeometry args={[0.2, 0.05, 6, 16]} />
      {baseMaterial(palette.metal, {metalness: 0.45, roughness: 0.5})}
    </mesh>
    <mesh position={[0, 0.95, 0]}>
      <boxGeometry args={[0.72, 0.07, 0.07]} />
      {baseMaterial(palette.accent, {metalness: 0.2})}
    </mesh>
    {[-0.26, 0.26].map((x) => (
      <mesh key={x} position={[x, 0.16, 0]} rotation-z={x > 0 ? -0.5 : 0.5}>
        <cylinderGeometry args={[0.045, 0.055, 0.55, 5]} />
        {baseMaterial(palette.metal, {metalness: 0.45, roughness: 0.5})}
      </mesh>
    ))}
  </group>
);

const Arrow = ({palette}: {palette: PropPalette}) => (
  <group>
    <mesh position={[0, 0.1, 0.32]} rotation-x={Math.PI / 2}>
      <cylinderGeometry args={[0.12, 0.12, 1.05, 8]} />
      {baseMaterial(palette.accent, {roughness: 0.55})}
    </mesh>
    <mesh position={[0, 0.1, 1.05]} rotation-x={Math.PI / 2}>
      <coneGeometry args={[0.32, 0.55, 8]} />
      {baseMaterial(palette.accent, {roughness: 0.55})}
    </mesh>
  </group>
);

const DataPacket = ({
  palette,
  frame,
}: {
  palette: PropPalette;
  frame: number;
}) => {
  const glow = 0.7 + Math.sin(frame / 9) * 0.3;
  return (
    <group>
      {[0, 1, 2, 3].map((index) => (
        <mesh key={`packet-${index}`} position={[0, 0.18 + index * 0.03, -index * 0.38]}>
          <boxGeometry args={[0.26 - index * 0.045, 0.26 - index * 0.045, 0.26 - index * 0.045]} />
          <meshStandardMaterial
            color={index === 0 ? palette.accent : palette.teal}
            emissive={index === 0 ? palette.accent : palette.teal}
            emissiveIntensity={index === 0 ? glow : 0.4 - index * 0.08}
            transparent
            opacity={1 - index * 0.2}
            flatShading
          />
        </mesh>
      ))}
    </group>
  );
};

const NumberCard = ({palette}: {palette: PropPalette}) => (
  <group>
    <mesh position={[0, 0.8, 0]}>
      <boxGeometry args={[1.28, 1.62, 0.12]} />
      {baseMaterial(palette.bodyDark, {roughness: 0.55})}
    </mesh>
    <mesh position={[0, 0.8, 0.066]}>
      <planeGeometry args={[1.12, 1.46]} />
      <meshStandardMaterial
        color={palette.foam}
        emissive={palette.foam}
        emissiveIntensity={0.18}
        roughness={0.5}
      />
    </mesh>
    <mesh position={[0, 1.24, 0.07]}>
      <planeGeometry args={[0.86, 0.18]} />
      <meshBasicMaterial color={palette.accent} />
    </mesh>
    <mesh position={[0, 0.86, 0.07]}>
      <planeGeometry args={[0.7, 0.12]} />
      <meshBasicMaterial color={palette.bodyDark} />
    </mesh>
    <mesh position={[0, 0.58, 0.07]}>
      <planeGeometry args={[0.54, 0.1]} />
      <meshBasicMaterial color={palette.bodyDark} />
    </mesh>
    <mesh position={[0, -0.01, 0]}>
      <boxGeometry args={[0.9, 0.08, 0.5]} />
      {baseMaterial(palette.bodyDark)}
    </mesh>
  </group>
);

const Heart = ({palette}: {palette: PropPalette}) => (
  <group>
    <mesh position={[-0.22, 0.62, 0]}>
      <sphereGeometry args={[0.29, 10, 8]} />
      {baseMaterial(palette.terracotta, {roughness: 0.7})}
    </mesh>
    <mesh position={[0.22, 0.62, 0]}>
      <sphereGeometry args={[0.29, 10, 8]} />
      {baseMaterial(palette.terracotta, {roughness: 0.7})}
    </mesh>
    <mesh position={[0, 0.42, 0]} rotation-z={Math.PI}>
      <coneGeometry args={[0.53, 0.78, 6]} />
      {baseMaterial(palette.terracotta, {roughness: 0.7})}
    </mesh>
  </group>
);

interface DnaModel {
  strandA: THREE.CatmullRomCurve3;
  strandB: THREE.CatmullRomCurve3;
  rungs: {position: [number, number, number]; angle: number; length: number}[];
}

const Dna = ({palette}: {palette: PropPalette}) => {
  const model = useMemo<DnaModel>(() => {
    const pointsA: THREE.Vector3[] = [];
    const pointsB: THREE.Vector3[] = [];
    const rungs: DnaModel['rungs'] = [];
    for (let index = 0; index <= 20; index += 1) {
      const t = index / 20;
      const angle = t * Math.PI * 3.2;
      const y = t * 2.3;
      const a = new THREE.Vector3(Math.cos(angle) * 0.36, y, Math.sin(angle) * 0.36);
      const b = new THREE.Vector3(
        Math.cos(angle + Math.PI) * 0.36,
        y,
        Math.sin(angle + Math.PI) * 0.36,
      );
      pointsA.push(a);
      pointsB.push(b);
      if (index % 4 === 2) {
        rungs.push({
          position: [(a.x + b.x) / 2, y, (a.z + b.z) / 2],
          angle: -Math.atan2(b.z - a.z, b.x - a.x),
          length: a.distanceTo(b),
        });
      }
    }
    return {
      strandA: new THREE.CatmullRomCurve3(pointsA),
      strandB: new THREE.CatmullRomCurve3(pointsB),
      rungs,
    };
  }, []);

  return (
    <group>
      <mesh>
        <tubeGeometry args={[model.strandA, 40, 0.07, 6, false]} />
        {baseMaterial(palette.teal, {roughness: 0.5})}
      </mesh>
      <mesh>
        <tubeGeometry args={[model.strandB, 40, 0.07, 6, false]} />
        {baseMaterial(palette.accent, {roughness: 0.5})}
      </mesh>
      {model.rungs.map((rung, index) => (
        <mesh
          key={`rung-${index}`}
          position={rung.position}
          rotation-y={rung.angle}
        >
          <boxGeometry args={[rung.length, 0.045, 0.045]} />
          {baseMaterial(palette.cream, {roughness: 0.6})}
        </mesh>
      ))}
    </group>
  );
};

const PrimitiveGeometry = ({shape}: {shape: PrimitiveShape['shape']}) => {
  switch (shape) {
    case 'sphere':
      return <sphereGeometry args={[0.5, 12, 8]} />;
    case 'cone':
      return <coneGeometry args={[0.5, 1, 7]} />;
    case 'cylinder':
      return <cylinderGeometry args={[0.5, 0.5, 1, 9]} />;
    case 'torus':
      return <torusGeometry args={[0.35, 0.15, 6, 18]} />;
    case 'capsule':
      return <capsuleGeometry args={[0.5, 0.5, 3, 8]} />;
    case 'box':
    default:
      return <boxGeometry args={[1, 1, 1]} />;
  }
};

const PrimitiveMesh = ({primitive}: {primitive: PrimitiveShape}) => {
  const [x, y, z] = primitive.position;
  const [sx, sy, sz] = primitive.scale;
  const [rx, ry, rz] = primitive.rotation;
  const capsuleLift = primitive.shape === 'capsule' ? 1.5 : 1;
  return (
    <mesh
      position={[x, y, z]}
      rotation={[degrees(rx), degrees(ry), degrees(rz)]}
      scale={[sx, sy / capsuleLift, sz]}
    >
      <PrimitiveGeometry shape={primitive.shape} />
      {baseMaterial(primitive.color, {
        roughness: 0.72,
        emissive: primitive.color,
        // A small self-lit floor keeps topic colors readable in dark or
        // strongly tinted scenes without flattening the low-poly shading.
        emissiveIntensity: 0.08 + primitive.emissive * 0.92,
      })}
    </mesh>
  );
};

const primitiveHalfExtents = (
  primitive: PrimitiveShape,
): [number, number, number] => {
  // The torus geometry is hollow: its vertical extent is the tube diameter
  // (0.3) before scaling, not the full unit height. Every other primitive is
  // modelled at unit height inside PrimitiveGeometry/PrimitiveMesh.
  const yFactor = primitive.shape === 'torus' ? 0.3 : 1;
  let [hx, hy, hz] = [
    primitive.scale[0] / 2,
    (primitive.scale[1] * yFactor) / 2,
    primitive.scale[2] / 2,
  ];
  const rx = Math.round((primitive.rotation[0] ?? 0) / 90) * 90;
  const ry = Math.round((primitive.rotation[1] ?? 0) / 90) * 90;
  const rz = Math.round((primitive.rotation[2] ?? 0) / 90) * 90;
  if (Math.abs(rx) % 180 === 90) {
    [hy, hz] = [hz, hy];
  }
  if (Math.abs(ry) % 180 === 90) {
    [hx, hz] = [hz, hx];
  }
  if (Math.abs(rz) % 180 === 90) {
    [hx, hy] = [hy, hx];
  }
  return [hx, hy, hz];
};

const MAX_CUSTOM_SPAN = 3;

interface CustomObjectMetrics {
  baseY: number;
  fitScale: number;
  footprint: number;
}

const customObjectMetrics = (
  primitives: PrimitiveShape[],
): CustomObjectMetrics => {
  if (primitives.length === 0) {
    return {baseY: 0, fitScale: 1, footprint: 0};
  }
  let minX = Infinity;
  let maxX = -Infinity;
  let minY = Infinity;
  let maxY = -Infinity;
  let minZ = Infinity;
  let maxZ = -Infinity;
  let footprint = 0;
  for (const primitive of primitives) {
    const [hx, hy, hz] = primitiveHalfExtents(primitive);
    const [x, y, z] = primitive.position;
    minX = Math.min(minX, x - hx);
    maxX = Math.max(maxX, x + hx);
    minY = Math.min(minY, y - hy);
    maxY = Math.max(maxY, y + hy);
    minZ = Math.min(minZ, z - hz);
    maxZ = Math.max(maxZ, z + hz);
    footprint = Math.max(
      footprint,
      Math.hypot(x, z) + Math.max(hx, hz),
    );
  }
  const span = Math.max(maxX - minX, maxY - minY, maxZ - minZ, 0.001);
  return {
    baseY: minY,
    fitScale: Math.min(1, MAX_CUSTOM_SPAN / span),
    footprint: footprint * Math.min(1, MAX_CUSTOM_SPAN / span),
  };
};

const CustomObject = ({primitives}: {primitives: PrimitiveShape[]}) => {
  const {baseY, fitScale} = useMemo(
    () => customObjectMetrics(primitives),
    [primitives],
  );

  return (
    <group position={[0, -baseY * fitScale, 0]} scale={fitScale}>
      {primitives.map((primitive, index) => (
        <PrimitiveMesh
          key={`primitive-${index}-${primitive.shape}`}
          primitive={primitive}
        />
      ))}
    </group>
  );
};

const PropMesh = ({kind, palette, frame, primitives}: PropMeshProps) => {
  switch (kind) {
    case 'custom':
      return <CustomObject primitives={primitives} />;
    case 'phone':
      return <Phone palette={palette} />;
    case 'package':
      return <PackageBox palette={palette} />;
    case 'package_stack':
      return <PackageStack palette={palette} />;
    case 'router':
      return <Router palette={palette} frame={frame} />;
    case 'tower':
      return <Tower palette={palette} />;
    case 'building':
      return <Building palette={palette} />;
    case 'cable':
      return <Cable palette={palette} />;
    case 'repeater':
      return <Repeater palette={palette} frame={frame} />;
    case 'satellite':
      return <Satellite palette={palette} />;
    case 'clock':
      return <Clock palette={palette} />;
    case 'server_rack':
      return <ServerRack palette={palette} frame={frame} />;
    case 'pixel_grid':
      return <PixelGrid palette={palette} frame={frame} />;
    case 'tree':
      return <Tree palette={palette} />;
    case 'palm':
      return <Palm palette={palette} />;
    case 'rock':
      return <Rock palette={palette} />;
    case 'sign':
      return <Sign palette={palette} />;
    case 'boat':
      return <Boat palette={palette} />;
    case 'anchor':
      return <Anchor palette={palette} />;
    case 'arrow':
      return <Arrow palette={palette} />;
    case 'data_packet':
      return <DataPacket palette={palette} frame={frame} />;
    case 'number_card':
      return <NumberCard palette={palette} />;
    case 'heart':
      return <Heart palette={palette} />;
    case 'dna':
      return <Dna palette={palette} />;
    default:
      return <Rock palette={palette} />;
  }
};

const PropGroup = ({prop, index, frame, palette}: PropGroupProps) => {
  const rawEnter = clamp01((frame + 16 - index * 4) / 26);
  const enter = easeOutBack(rawEnter);
  const bob = Math.sin((frame + index * 23) / 54) * 0.035;

  const footprint = useMemo(
    () =>
      prop.kind === 'custom'
        ? customObjectMetrics(prop.primitives).footprint
        : 0,
    [prop.kind, prop.primitives],
  );

  const shadowRadius =
    footprint > 0 ? Math.max(0.5, footprint * 0.9) : 0.4 + prop.scale * 0.32;

  return (
    <group
      position={[prop.x, prop.y + bob, prop.z]}
      rotation-y={degrees(prop.rotation_y)}
      scale={Math.max(0.001, prop.scale * enter)}
    >
      <group position={[0, -prop.y, 0]}>
        <ContactShadow radius={shadowRadius} />
      </group>
      {prop.emphasis ? (
        <EmphasisRing
          color={palette.accent}
          frame={frame + index * 9}
          radius={footprint > 0 ? Math.max(0.7, footprint * 1.05) : 0.95}
        />
      ) : null}
      <PropMesh
        kind={prop.kind}
        palette={palette}
        frame={frame + index * 11}
        primitives={prop.primitives}
      />
    </group>
  );
};

export const DioramaProps = ({diorama, theme, frame}: DioramaPropsProps) => {
  const palette = propPalette(theme, diorama);
  return (
    <group>
      {diorama.props.map((prop, index) => (
        <PropGroup
          key={`${prop.kind}-${index}`}
          prop={prop}
          index={index}
          frame={frame}
          palette={palette}
        />
      ))}
    </group>
  );
};
