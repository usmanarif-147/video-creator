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

interface SingleImageSceneProps {
  imagePath: string;
  durationInFrames: number;
  kenBurns: boolean;
  style: StyleConfig;
}

export const SingleImageScene: React.FC<SingleImageSceneProps> = ({
  imagePath,
  durationInFrames,
  kenBurns,
  style,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  let scale = 1;
  if (kenBurns) {
    scale = interpolate(frame, [0, durationInFrames], [1.0, 1.15], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  }

  return (
    <AbsoluteFill>
      {imagePath && (
        <Img
          src={imagePath}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: `scale(${scale})`,
          }}
        />
      )}
      {/* Vignette overlay */}
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,0.6) 100%)",
        }}
      />
    </AbsoluteFill>
  );
};
