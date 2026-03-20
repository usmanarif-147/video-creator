import React from "react";
import {
  AbsoluteFill,
  Img,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
} from "remotion";
import { StyleConfig } from "../types";

interface PanSceneProps {
  imagePath: string;
  durationInFrames: number;
  style: StyleConfig;
}

export const PanScene: React.FC<PanSceneProps> = ({
  imagePath,
  durationInFrames,
  style,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Use spring for smooth start/stop easing
  const springProgress = spring({
    frame,
    fps,
    config: {
      mass: 1,
      damping: 200,
      stiffness: 10,
    },
    durationInFrames,
  });

  const translateX = interpolate(springProgress, [0, 1], [0, -30], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill>
      {imagePath && (
        <Img
          src={imagePath}
          style={{
            width: "130%",
            height: "100%",
            objectFit: "cover",
            transform: `translateX(${translateX}%)`,
          }}
        />
      )}
      {/* Vignette overlay */}
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,0.4) 100%)",
        }}
      />
    </AbsoluteFill>
  );
};
