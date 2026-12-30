import React from "react";
import { ThreeCanvas } from "@remotion/three";
import { Audio, staticFile, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export const ThreeDemo: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const rotation = frame * 0.025;
  const bob = Math.sin(frame / 18) * 0.35;
  const glow = interpolate(Math.sin(frame / 24), [-1, 1], [0.45, 1]);

  return (
    <>
      <div style={{ flex: 1, background: "#07111f" }}>
        <ThreeCanvas width={width} height={height}>
          <ambientLight intensity={0.55} />
          <directionalLight position={[4, 6, 5]} intensity={2.2} />
          <pointLight position={[-4, -2, 3]} intensity={glow * 18} color="#36a3ff" />
          <mesh position={[0, bob, 0]} rotation={[rotation * 0.7, rotation, rotation * 0.35]}>
            <icosahedronGeometry args={[2.0, 1]} />
            <meshStandardMaterial color="#37a5ff" metalness={0.72} roughness={0.22} />
          </mesh>
          <mesh position={[0, 0, -3]} rotation={[0, 0, rotation * 0.3]}>
            <torusGeometry args={[3.1, 0.035, 16, 160]} />
            <meshStandardMaterial color="#9be7ff" emissive="#1677bb" emissiveIntensity={1.3} />
          </mesh>
        </ThreeCanvas>
      </div>
      <Audio src={staticFile("narration.mp3")} />
    </>
  );
};
